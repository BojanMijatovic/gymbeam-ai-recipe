"""New posts from the same analysis (D59): a new run reuses a finished run's brief, research and analysis and starts at
the plan. In the real run from the app those three phases took 7.5 of 18.3 minutes and 8 of 18 AI calls.

The phases are not changed. The new run folder gets copies of the files those phases wrote and their manifest
records, without their AI calls (this run did not make them, so its feed and cost stay its own); `recipe run`
then does what it always does: it runs the first phase that is not done.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from recipe import pipeline
from recipe.context import RunContext
from recipe.settings import REPO_ROOT, Settings
from recipe.util import now_iso

REUSED_PHASES = ("brief", "research", "analysis")
REUSED_FILES = ("01_brief.json", "facts.json", "instagram_posts.json", "competitor_posts.json",
                "palette_candidates.json", "font_candidates.json", "03_stats.json", "03_analysis.json",
                "03_brand_analysis.md", "brand_tokens.json")
REUSED_DIRS = ("02_sources", "assets", "inputs", "rules_snapshot")


class ReuseError(ValueError):
    pass


def new_run_from(source: Path, settings: Settings) -> RunContext:
    import json

    manifest = json.loads((source / "manifest.json").read_text(encoding="utf-8"))
    missing = [p for p in REUSED_PHASES if manifest["phases"][p].get("status") != "done"]
    if missing:
        raise ReuseError(f"{source.name} nije završio {', '.join(missing)}, pa nema analize za ponovnu upotrebu")
    brief = REPO_ROOT / manifest["brief"]
    if not brief.is_file():
        raise ReuseError(f"Brif {manifest['brief']} više ne postoji")
    ctx = pipeline.new_run(brief, settings, auto_approve=False)
    for name in REUSED_FILES:
        if (source / name).is_file():
            shutil.copy2(source / name, ctx.path(name))
    for name in REUSED_DIRS:
        if (source / name).is_dir():
            shutil.copytree(source / name, ctx.path(name), dirs_exist_ok=True)
    for phase in REUSED_PHASES:
        record = {**manifest["phases"][phase], "llm_calls": [], "reused_from": source.name}
        ctx.manifest.data["phases"][phase] = record
    ctx.manifest.data.setdefault("warnings", []).append(
        {"at": now_iso(), "message": f"brief, research and analysis reused from {source.name} (D59)"})
    ctx.manifest.save()
    return ctx
