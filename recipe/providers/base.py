"""Provider interface (S07 §1). Phases never call a provider-specific API directly."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

from pydantic import BaseModel


class ProviderError(RuntimeError):
    """Raised when a provider cannot produce a valid result."""


@dataclass
class TaskSpec:
    task_id: str
    prompt_version: str
    model: str
    effort: str
    system: str


@dataclass
class LLMResult:
    parsed: BaseModel
    raw_text: str
    model_resolved: str | None
    usage: dict[str, Any] = field(default_factory=dict)
    duration_ms: int | None = None
    duration_api_ms: int | None = None
    cost_usd_estimate: float | None = None
    attempts: int = 1


class LLMProvider(Protocol):
    name: str

    def run(
        self,
        task: TaskSpec,
        prompt: str,
        schema: type[BaseModel],
        images: list[Path] | None = None,
        run_dir: Path | None = None,
        fixture_key: str = "default",
    ) -> LLMResult: ...


def get_provider(settings: Any) -> LLMProvider:
    name = settings.llm_provider
    if name == "claude_cli":
        from recipe.providers.claude_cli import ClaudeCliProvider

        return ClaudeCliProvider(settings)
    if name == "stub":
        from recipe.providers.stub import StubProvider

        return StubProvider()
    if name == "anthropic_api":
        raise ProviderError(
            "anthropic_api is experimental and not built in this version (D17). "
            "Use LLM_PROVIDER=claude_cli (Claude Code login) instead."
        )
    raise ProviderError(f"Unknown provider {name!r}")
