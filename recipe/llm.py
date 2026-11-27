"""Prompt loading/rendering and the single entry point for LLM calls.

Every call: render prompt (Jinja2) → save rendered prompt in the run (R-22) → provider →
save structured response (re-usable as a stub fixture) → log to manifest (S00 §5).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, TypeVar

import yaml
from jinja2 import Environment, StrictUndefined
from pydantic import BaseModel

from recipe.providers.base import TaskSpec
from recipe.settings import PROMPTS_DIR
from recipe.util import now_iso, write_text_atomic

if TYPE_CHECKING:
    from recipe.context import RunContext

T = TypeVar("T", bound=BaseModel)
_JINJA = Environment(undefined=StrictUndefined, keep_trailing_newline=True, autoescape=False)


@dataclass
class PromptFile:
    task_id: str
    version: str
    phase: str
    model: str | None
    effort: str | None
    system: str
    body: str


def load_prompt(task_id: str) -> PromptFile:
    phase, task = task_id.split(".", 1)
    path = PROMPTS_DIR / phase / f"{task}.md"
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        raise ValueError(f"{path}: missing front matter")
    _, fm, body = text.split("---", 2)
    meta = yaml.safe_load(fm)
    if meta.get("id") != task_id:
        raise ValueError(f"{path}: front matter id {meta.get('id')!r} != {task_id!r}")
    return PromptFile(
        task_id=task_id,
        version=str(meta["version"]),
        phase=meta["phase"],
        model=meta.get("model"),
        effort=meta.get("effort"),
        system=meta["system"].strip(),
        body=body.lstrip("\n"),
    )


def call_llm(ctx: "RunContext", phase: str, task_id: str, variables: dict[str, Any], schema: type[T],
             key: str = "default", images: list[Path] | None = None) -> T:
    pf = load_prompt(task_id)
    rendered = _JINJA.from_string(pf.body).render(**variables)
    task = TaskSpec(
        task_id=task_id,
        prompt_version=pf.version,
        model=ctx.settings.task_model(task_id, pf.model),
        effort=ctx.settings.task_effort(task_id, pf.effort),
        system=pf.system,
    )
    slug = f"{task_id}__{key}"
    write_text_atomic(ctx.run_dir / "prompts" / f"{slug}.md",
                      f"<!-- {task_id}@{pf.version} model={task.model} effort={task.effort} -->\n"
                      f"## System\n\n{task.system}\n\n## User\n\n{rendered}")
    started = now_iso()
    result = ctx.provider.run(task, rendered, schema, images=images, run_dir=ctx.run_dir, fixture_key=key)
    write_text_atomic(ctx.run_dir / "llm_responses" / task_id / f"{key}.json",
                      result.parsed.model_dump_json(indent=2) + "\n")
    usage = result.usage or {}
    ctx.manifest.log_llm_call(phase, {
        "task": task_id,
        "key": key,
        "prompt": f"{task_id}@{pf.version}",
        "provider": ctx.provider.name,
        "model_requested": task.model,
        "model_resolved": result.model_resolved,
        "effort": task.effort,
        "attempts": result.attempts,
        "started_at": started,
        "duration_ms": result.duration_ms,
        "duration_api_ms": result.duration_api_ms,
        "input_tokens": (usage.get("input_tokens") or 0) + (usage.get("cache_creation_input_tokens") or 0)
        + (usage.get("cache_read_input_tokens") or 0),
        "output_tokens": usage.get("output_tokens"),
        "cost_usd_estimate": result.cost_usd_estimate,
        "images": len(images or []),
    })
    return result.parsed  # type: ignore[return-value]
