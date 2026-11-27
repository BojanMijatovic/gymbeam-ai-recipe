"""Run context shared by all phases: run folder, manifest, settings, provider."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from recipe.manifest import Manifest
from recipe.providers.base import LLMProvider, get_provider
from recipe.settings import REPO_ROOT, Settings


@dataclass
class RunContext:
    run_dir: Path
    manifest: Manifest
    settings: Settings
    auto_approve: bool = False
    _provider: LLMProvider | None = field(default=None, repr=False)

    @property
    def provider(self) -> LLMProvider:
        # created lazily: phases without AI (brief, rendering) work without Claude available
        if self._provider is None:
            self._provider = get_provider(self.settings)
        return self._provider

    def path(self, *parts: str) -> Path:
        return self.run_dir.joinpath(*parts)

    @property
    def brief_path(self) -> Path:
        return REPO_ROOT / self.manifest.data["brief"]

    def load_json(self, *parts: str) -> Any:
        from recipe.util import read_json

        return read_json(self.path(*parts))
