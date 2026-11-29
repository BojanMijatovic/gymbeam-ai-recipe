"""Run manifest (S00 §5): the single record of what happened in a run."""

from __future__ import annotations

import platform
import shutil
import subprocess
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from recipe import __version__
from recipe.settings import REPO_ROOT
from recipe.util import now_iso, read_json, sha256_file, write_json_atomic

PHASES = ["brief", "research", "analysis", "plan", "production", "qa"]
SCHEMA_VERSION = "1.0.0"


def _tool_version(cmd: list[str]) -> str | None:
    if not shutil.which(cmd[0]):
        return None
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=20).stdout.strip()
        return out.splitlines()[0] if out else None
    except Exception:  # noqa: BLE001 — informational only
        return None


def _rules_versions() -> dict[str, str]:
    """Version of every rules file at run start (bumped by `recipe learn apply`)."""
    import re as _re

    out = {}
    for f in sorted((REPO_ROOT / "rules").glob("*.yaml")):
        m = _re.search(r"(?m)^rules_version:\s*(\S+)", f.read_text(encoding="utf-8"))
        if m:
            out[f.stem] = m.group(1)
    return out


class Manifest:
    def __init__(self, run_dir: Path, data: dict[str, Any]):
        self.run_dir = run_dir
        self.path = run_dir / "manifest.json"
        self.data = data

    # ---------- lifecycle ----------
    @classmethod
    def create(cls, run_dir: Path, run_id: str, brief_path: str, llm_provider: str) -> Manifest:
        data = {
            "schema": "manifest",
            "schema_version": SCHEMA_VERSION,
            "run_id": run_id,
            "recipe_version": __version__,
            "created_at": now_iso(),
            "brief": brief_path,
            "settings": "recipe.yaml",
            "rules_version": _rules_versions(),
            "providers": {"llm": llm_provider, "image": "none"},
            "environment": {
                "python": platform.python_version(),
                "claude_cli_version": _tool_version(["claude", "--version"]),
                "ffmpeg": _tool_version(["ffmpeg", "-version"]),
            },
            "phases": {p: {"status": "pending"} for p in PHASES},
            "gates": {"A_plan": {"decision": None}, "B_posts": {"decision": None}},
            "human_actions": [],
            "warnings": [],
        }
        m = cls(run_dir, data)
        m.save()
        return m

    @classmethod
    def load(cls, run_dir: Path) -> Manifest:
        return cls(run_dir, read_json(run_dir / "manifest.json"))

    def save(self) -> None:
        write_json_atomic(self.path, self.data)

    # ---------- phases ----------
    def phase(self, name: str) -> dict[str, Any]:
        return self.data["phases"][name]

    @contextmanager
    def running(self, name: str, inputs: list[Path] | None = None) -> Iterator[dict[str, Any]]:
        """Mark a phase running; on success the caller records outputs via `finish`."""
        ph: dict[str, Any] = {
            "status": "running",
            "started_at": now_iso(),
            "inputs": {self._rel(p): sha256_file(p) for p in (inputs or []) if p.exists()},
            "outputs": {},
            "llm_calls": [],
            "error": None,
        }
        self.data["phases"][name] = ph
        self.save()
        try:
            yield ph
        except BaseException as exc:
            ph["status"] = "failed"
            ph["ended_at"] = now_iso()
            ph["error"] = f"{type(exc).__name__}: {exc}"
            self.save()
            raise

    def finish(self, name: str, outputs: list[Path]) -> None:
        ph = self.data["phases"][name]
        ph["outputs"] = {self._rel(p): sha256_file(p) for p in outputs if p.exists() and p.is_file()}
        ph["status"] = "done"
        ph["ended_at"] = now_iso()
        self.save()

    def reset_from(self, name: str) -> None:
        """`--from <phase>`: that phase and everything downstream become pending (S00 §6, MVP)."""
        start = PHASES.index(name)
        for p in PHASES[start:]:
            self.data["phases"][p] = {"status": "pending"}
        if start <= PHASES.index("plan"):
            self.data["gates"]["A_plan"] = {"decision": None}
        if start <= PHASES.index("qa"):
            self.data["gates"]["B_posts"] = {"decision": None}
        self.save()

    def is_done(self, name: str) -> bool:
        return self.data["phases"][name].get("status") == "done"

    # ---------- records ----------
    def log_llm_call(self, phase: str, record: dict[str, Any]) -> None:
        self.data["phases"][phase].setdefault("llm_calls", []).append(record)
        self.save()

    def record_gate(self, gate: str, decision: str, **extra: Any) -> None:
        self.data["gates"][gate] = {"decision": decision, "at": now_iso(), **extra}
        self.save()

    def add_human_action(self, action: str, **extra: Any) -> None:
        self.data["human_actions"].append({"action": action, "at": now_iso(), **extra})
        self.save()

    def warn(self, message: str) -> None:
        self.data["warnings"].append({"at": now_iso(), "message": message})
        self.save()

    def _rel(self, p: Path) -> str:
        """Paths relative to the run, else to the repository, so a manifest never carries a machine's home path."""
        for base in (self.run_dir, REPO_ROOT):
            try:
                return str(p.resolve().relative_to(base.resolve()))
            except ValueError:
                continue
        return str(p)
