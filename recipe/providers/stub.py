"""Development provider: replays recorded responses, makes no AI calls.

Fixtures live in tests/fixtures/llm/<task_id>/<fixture_key>.json (falls back to default.json).
Real runs save every response to runs/<id>/llm_responses/, so fixtures can be refreshed from them.
"""

from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel

from recipe.providers.base import LLMResult, ProviderError, TaskSpec
from recipe.settings import FIXTURES_DIR


class StubProvider:
    name = "stub"

    def __init__(self, fixtures_dir: Path | None = None):
        self.fixtures_dir = fixtures_dir or (FIXTURES_DIR / "llm")

    def run(self, task: TaskSpec, prompt: str, schema: type[BaseModel], images: list[Path] | None = None,
            run_dir: Path | None = None, fixture_key: str = "default") -> LLMResult:
        folder = self.fixtures_dir / task.task_id
        path = folder / f"{fixture_key}.json"
        if not path.exists():  # retries/repairs (P1_qa1, P1_repair) replay the base fixture
            path = folder / f"{fixture_key.split('_')[0]}.json"
        if not path.exists():
            path = folder / "default.json"
        if not path.exists():
            raise ProviderError(f"stub: no fixture for {task.task_id} ({fixture_key}) in {folder}")
        data = json.loads(path.read_text(encoding="utf-8"))
        return LLMResult(
            parsed=schema.model_validate(data),
            raw_text=json.dumps(data, ensure_ascii=False),
            model_resolved="stub",
            usage={},
            duration_ms=0,
            duration_api_ms=0,
            cost_usd_estimate=0.0,
        )
