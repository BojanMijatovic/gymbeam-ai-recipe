"""Phase orchestration: new run, resume with --from, gates (S00 §6, §11)."""

from __future__ import annotations

import importlib
from pathlib import Path

from recipe.context import RunContext
from recipe.manifest import PHASES, Manifest
from recipe.settings import REPO_ROOT, RUNS_DIR, Settings
from recipe.util import run_id_now

# Phase modules are imported lazily so unfinished phases don't break earlier ones.
PHASE_MODULES = {p: f"recipe.phases.{p}" for p in PHASES}

EXIT_DONE, EXIT_ERROR, EXIT_GATE, EXIT_HUMAN = 0, 1, 2, 3


class WaitingAtGate(Exception):
    def __init__(self, gate: str, message: str):
        super().__init__(message)
        self.gate = gate


def new_run(brief_file: Path, settings: Settings, auto_approve: bool) -> RunContext:
    brief_file = brief_file.resolve()
    slug = brief_file.parent.name
    run_id = run_id_now(slug)
    run_dir = RUNS_DIR / run_id
    suffix = 1
    while run_dir.exists():
        suffix += 1
        run_dir = RUNS_DIR / f"{run_id}-{suffix}"
    run_dir.mkdir(parents=True)
    manifest = Manifest.create(run_dir, run_dir.name, str(brief_file.relative_to(REPO_ROOT)), settings.llm_provider)
    return RunContext(run_dir=run_dir, manifest=manifest, settings=settings, auto_approve=auto_approve)


def open_run(run_dir: Path, settings: Settings, auto_approve: bool) -> RunContext:
    return RunContext(run_dir=run_dir, manifest=Manifest.load(run_dir), settings=settings, auto_approve=auto_approve)


def execute(ctx: RunContext, start: str | None = None, stop_after: str | None = None) -> int:
    """Run phases in order from `start` (default: first not-done phase)."""
    if start:
        ctx.manifest.reset_from(start)
    from recipe import gates

    for phase in PHASES:
        if ctx.manifest.is_done(phase):
            continue
        if phase == "production" and not gates.ensure_gate_a(ctx):
            print(f"\n⏸  Gate A: review {ctx.run_dir.relative_to(REPO_ROOT)}/04_plan.md, then:")
            print(f"   recipe approve --run {ctx.run_dir.relative_to(REPO_ROOT)} --gate plan [--edit]")
            print(f"   recipe run --run {ctx.run_dir.relative_to(REPO_ROOT)}")
            return EXIT_GATE
        module = importlib.import_module(PHASE_MODULES[phase])
        try:
            if phase == "brief":
                module.run(ctx, ctx.brief_path)
            else:
                module.run(ctx)
        except WaitingAtGate as wait:
            print(f"\n⏸  Waiting at gate {wait.gate}: {wait}")
            print(f"   Review, then: recipe approve --run {ctx.run_dir.relative_to(REPO_ROOT)} --gate "
                  f"{'plan' if wait.gate == 'A_plan' else 'posts'}")
            return EXIT_GATE
        print(f"✓ {phase}")
        if stop_after == phase:
            break
    return EXIT_DONE
