"""Default provider: Claude Code headless (`claude -p`) with the user's subscription login (S07 §2).

Never uses --bare (it ignores the subscription login). Slim flags cut per-call overhead
from ~22.8K to ~834 tokens, and `--restricted` to ~577 (D23). The working directory is the run
folder, so the model cannot see repository files such as `.env`.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ValidationError

from recipe.providers.base import LLMResult, ProviderError, TaskSpec

# --restricted: ignores user/project/local settings (hooks etc.) so a reviewer's setup does not change the calls,
# and cut overhead from 834 to 577 tokens (spike 2026-11-27). Read stays available for vision tasks.
SLIM_FLAGS = ["--restricted", "--strict-mcp-config", "--no-session-persistence"]
FENCE_RE = re.compile(r"^```(?:json)?\s*(.*?)\s*```$", re.DOTALL)


class ClaudeCliProvider:
    name = "claude_cli"

    def __init__(self, settings: Any):
        self.settings = settings
        self.timeout_s = int(settings.get("llm", "timeout_s", default=600))
        self.retries = int(settings.get("llm", "retries", default=2))
        self.schema_repairs = int(settings.get("llm", "schema_repairs", default=1))
        if "CLAUDECODE" in os.environ:
            raise ProviderError(
                "Claude Code refuses nested sessions, so the recipe cannot call `claude -p` from inside "
                "a Claude Code session. Run the command from a normal terminal (see RUN_IN_CLAUDE_CODE.md)."
            )
        if not shutil.which("claude"):
            raise ProviderError("`claude` CLI not found. Install Claude Code and log in, or see README.")

    # ------------------------------------------------------------------
    def build_command(self, task: TaskSpec, schema: type[BaseModel], vision_dir: Path | None) -> list[str]:
        cmd = [
            "claude", "-p",
            "--output-format", "json",
            "--model", task.model,
            "--effort", task.effort,
            "--system-prompt", task.system,
            "--json-schema", json.dumps(schema.model_json_schema()),
        ]
        if vision_dir is not None:
            cmd += ["--tools", "Read", "--allowedTools", "Read",
                    "--add-dir", str(vision_dir), "--permission-mode", "dontAsk"]
        else:
            cmd += ["--tools", ""]
        return cmd + SLIM_FLAGS

    # ------------------------------------------------------------------
    def run(self, task: TaskSpec, prompt: str, schema: type[BaseModel], images: list[Path] | None = None,
            run_dir: Path | None = None, fixture_key: str = "default") -> LLMResult:
        images = images or []
        cwd = run_dir if run_dir is not None else Path.cwd()
        if images:
            listing = "\n".join(f"- {p.resolve()}" for p in images)
            prompt = (f"{prompt}\n\nImages to inspect (open each with the Read tool before answering):\n{listing}")
        cmd = self.build_command(task, schema, vision_dir=cwd if images else None)

        attempt, repairs = 0, 0
        current_prompt = prompt
        last_error = ""
        while True:
            attempt += 1
            envelope, raw_stdout, elapsed_ms = self._invoke(cmd, current_prompt, cwd)
            if envelope is not None and envelope.get("stop_reason") == "refusal":
                raise ProviderError(f"{task.task_id}: the model declined the request (refusal) — "
                                    f"{envelope.get('safety_stops') or envelope.get('result')}")
            if envelope is None or envelope.get("is_error"):
                last_error = (envelope or {}).get("result") or raw_stdout[-500:]
                if attempt <= self.retries:
                    time.sleep(2 * attempt)
                    continue
                raise ProviderError(f"{task.task_id}: claude -p failed after {attempt} attempts: {last_error}")

            candidate = extract_structured(envelope)
            try:
                parsed = schema.model_validate(candidate)
            except ValidationError as exc:
                if repairs < self.schema_repairs:
                    repairs += 1
                    current_prompt = (f"{prompt}\n\n<validation_error>\nYour previous answer did not match the "
                                      f"required schema:\n{exc}\nReturn a corrected answer.\n</validation_error>")
                    continue
                raise ProviderError(f"{task.task_id}: output failed schema validation: {exc}") from exc

            usage = envelope.get("usage") or {}
            models = list((envelope.get("modelUsage") or {}).keys())
            return LLMResult(
                parsed=parsed,
                raw_text=json.dumps(candidate, ensure_ascii=False),
                model_resolved=models[0] if models else None,
                usage=usage,
                duration_ms=envelope.get("duration_ms") or elapsed_ms,
                duration_api_ms=envelope.get("duration_api_ms"),
                cost_usd_estimate=envelope.get("total_cost_usd"),
                attempts=attempt,
            )

    # ------------------------------------------------------------------
    def _invoke(self, cmd: list[str], prompt: str, cwd: Path) -> tuple[dict | None, str, int]:
        started = time.monotonic()
        try:
            proc = subprocess.run(cmd, input=prompt, capture_output=True, text=True,
                                  timeout=self.timeout_s, cwd=cwd)
        except subprocess.TimeoutExpired:
            return None, f"timeout after {self.timeout_s}s", int((time.monotonic() - started) * 1000)
        elapsed_ms = int((time.monotonic() - started) * 1000)
        try:
            return json.loads(proc.stdout), proc.stdout, elapsed_ms
        except json.JSONDecodeError:
            return None, (proc.stdout + "\n" + proc.stderr), elapsed_ms


def extract_structured(envelope: dict) -> Any:
    """Return the structured answer from a `claude -p --output-format json` envelope.

    Prefers a dedicated `structured_output` field; falls back to parsing `result` as JSON
    (optionally inside a ``` fence). Exact location confirmed by the provider spike.
    """
    if envelope.get("structured_output") is not None:
        return envelope["structured_output"]
    result = envelope.get("result")
    if isinstance(result, (dict, list)):
        return result
    if isinstance(result, str):
        text = result.strip()
        m = FENCE_RE.match(text)
        if m:
            text = m.group(1)
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass
    raise ProviderError("No structured output found in the claude -p response")
