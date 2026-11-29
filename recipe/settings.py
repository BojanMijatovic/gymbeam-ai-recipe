"""Run settings: `.env` (secrets, provider switch) + `recipe.yaml` (non-secret settings).

Precedence for model/effort (S00 §4): CLI --model > recipe.yaml > prompt front matter.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from recipe.util import read_yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
PROMPTS_DIR = REPO_ROOT / "prompts"
TEMPLATES_DIR = REPO_ROOT / "templates"
RULES_DIR = REPO_ROOT / "rules"


def run_rules(run_dir: Path, name: str) -> Path:
    """A rules file as the run saw it: the run's snapshot (taken in research), else the repository's current file
    (runs made before the language rules were snapshotted)."""
    snap = run_dir / "rules_snapshot" / name
    return snap if snap.exists() else RULES_DIR / name
RUNS_DIR = REPO_ROOT / "runs"


def shown(path: Path) -> Path:
    """A path for messages: relative to the repository when it lies inside it, else as it is (a run may live
    elsewhere, e.g. the end-to-end test's temporary folder)."""
    try:
        return path.relative_to(REPO_ROOT)
    except ValueError:
        return path


FIXTURES_DIR = REPO_ROOT / "tests" / "fixtures"

VALID_PROVIDERS = {"claude_cli", "anthropic_api", "stub"}


@dataclass
class Settings:
    llm_provider: str
    raw: dict[str, Any]
    model_override: str | None = None
    anthropic_api_key: str | None = field(default=None, repr=False)  # never printed

    def task_model(self, task_id: str, front_matter_model: str | None) -> str:
        if self.model_override:
            return self.model_override
        task_cfg = (self.raw.get("tasks") or {}).get(task_id) or {}
        return task_cfg.get("model") or front_matter_model or self.raw["defaults"]["model"]

    def task_effort(self, task_id: str, front_matter_effort: str | None) -> str:
        task_cfg = (self.raw.get("tasks") or {}).get(task_id) or {}
        return task_cfg.get("effort") or front_matter_effort or "medium"

    def get(self, *keys: str, default: Any = None) -> Any:
        node: Any = self.raw
        for k in keys:
            if not isinstance(node, dict) or k not in node:
                return default
            node = node[k]
        return node


def load_settings(model_override: str | None = None, provider_override: str | None = None) -> Settings:
    load_dotenv(REPO_ROOT / ".env", override=False)
    raw = read_yaml(REPO_ROOT / "recipe.yaml")
    provider = provider_override or os.environ.get("LLM_PROVIDER", "claude_cli")
    if provider not in VALID_PROVIDERS:
        raise ValueError(f"LLM_PROVIDER must be one of {sorted(VALID_PROVIDERS)}, got {provider!r}")
    return Settings(
        llm_provider=provider,
        raw=raw,
        model_override=model_override,
        anthropic_api_key=os.environ.get("ANTHROPIC_API_KEY") or None,
    )
