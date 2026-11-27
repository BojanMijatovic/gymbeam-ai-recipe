"""Command-line interface (S00 §11)."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

import typer
import yaml

from recipe import pipeline
from recipe.manifest import PHASES
from recipe.settings import REPO_ROOT, load_settings

app = typer.Typer(add_completion=False, help="GymBeam HR AI recipe — Instagram brand → three finished posts.")


@app.command()
def brief(
    interactive: bool = typer.Option(True, "--interactive/--no-interactive", help="Ask the questions"),
    brand_slug: str = typer.Option(..., "--brand-slug", help="Folder name under inputs/, e.g. gymbeam-hr"),
) -> None:
    """Phase 1 questionnaire → inputs/<slug>/brief.yaml (required fields; edit the file for the rest)."""
    target = REPO_ROOT / "inputs" / brand_slug / "brief.yaml"
    if target.exists() and not typer.confirm(f"{target.relative_to(REPO_ROOT)} exists. Overwrite?", default=False):
        raise typer.Exit(1)
    data = {
        "brand_name": typer.prompt("Brand name"),
        "instagram_handle": typer.prompt("Exact Instagram profile (handle)"),
        "website_url": typer.prompt("Official website / webshop URL"),
        "locale": "hr-HR",
        "products": [u.strip() for u in typer.prompt("Product page URLs to promote (comma-separated)").split(",")],
        "audience": typer.prompt("Audience (empty = derive from analysis)", default="", show_default=False) or None,
        "goals": [g.strip() for g in typer.prompt(
            "Goals, up to 3 (education, saves, comments, reactions, product_presentation, purchase_interest)",
            default="purchase_interest, saves, comments").split(",")],
        "formats_allowed": [f.strip() for f in typer.prompt("Formats (image, carousel, reel)",
                                                             default="reel, carousel, image").split(",")],
        "post_count": int(typer.prompt("Number of posts", default="3")),
        "inspirations": [i.strip() for i in typer.prompt("Inspirations (comma-separated, optional)",
                                                         default="", show_default=False).split(",") if i.strip()],
        "must_avoid": [m.strip() for m in typer.prompt("Anything to avoid (comma-separated, optional)",
                                                       default="", show_default=False).split(",") if m.strip()],
        "assets": {
            "logo": typer.prompt("Logo file path (optional)", default="", show_default=False) or None,
            "product_images": [],
            "instagram_screenshots_dir": f"inputs/{brand_slug}/instagram/",
        },
    }
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")
    typer.echo(f"Wrote {target.relative_to(REPO_ROOT)} — next: recipe run --brief {target.relative_to(REPO_ROOT)}")


@app.command()
def run(
    brief: Optional[Path] = typer.Option(None, "--brief", help="inputs/<slug>/brief.yaml — starts a new run"),
    run_dir: Optional[Path] = typer.Option(None, "--run", help="Existing run folder to resume"),
    from_phase: Optional[str] = typer.Option(None, "--from", help=f"Re-run from phase: {', '.join(PHASES)}"),
    until: Optional[str] = typer.Option(None, "--until", help="Stop after this phase"),
    auto_approve: bool = typer.Option(False, "--auto-approve", help="Pass gates automatically (recorded as 'auto')"),
    model: Optional[str] = typer.Option(None, "--model", help="Override the model for the whole run, e.g. sonnet"),
    provider: Optional[str] = typer.Option(None, "--provider", help="Override LLM_PROVIDER (claude_cli | stub)"),
) -> None:
    """Run the pipeline (new run with --brief, or resume with --run)."""
    if bool(brief) == bool(run_dir):
        typer.echo("Give exactly one of --brief (new run) or --run (resume).")
        raise typer.Exit(1)
    if from_phase and from_phase not in PHASES:
        typer.echo(f"--from must be one of {PHASES}")
        raise typer.Exit(1)
    settings = load_settings(model_override=model, provider_override=provider)
    if brief:
        ctx = pipeline.new_run(brief, settings, auto_approve)
        typer.echo(f"Run: {ctx.run_dir.relative_to(REPO_ROOT)}")
    else:
        ctx = pipeline.open_run(run_dir.resolve(), settings, auto_approve)
    try:
        code = pipeline.execute(ctx, start=from_phase, stop_after=until)
    except Exception as exc:  # noqa: BLE001 — top-level: report and exit non-zero
        typer.echo(f"✗ {type(exc).__name__}: {exc}", err=True)
        typer.echo(f"  Details: {ctx.run_dir.relative_to(REPO_ROOT)}/manifest.json", err=True)
        raise typer.Exit(pipeline.EXIT_ERROR) from exc
    raise typer.Exit(code)


@app.command()
def approve(
    run_dir: Path = typer.Option(..., "--run"),
    gate: str = typer.Option(..., "--gate", help="plan (Gate A) or posts (Gate B)"),
    edit: bool = typer.Option(False, "--edit", help="Gate A: edit the plan in $EDITOR before approving"),
    edit_post: Optional[str] = typer.Option(None, "--edit-post", help="Gate B: edit one caption, e.g. P2"),
) -> None:
    """Record a human gate decision (edits are stored as diffs)."""
    from recipe import gates

    settings = load_settings()
    ctx = pipeline.open_run(run_dir.resolve(), settings, auto_approve=False)
    try:
        if gate == "plan":
            result = gates.approve_plan(ctx, edit)
        elif gate == "posts":
            result = gates.approve_posts(ctx, edit_post)
        else:
            typer.echo("--gate must be plan or posts")
            raise typer.Exit(1)
    except gates.GateError as exc:
        typer.echo(f"✗ {exc}", err=True)
        raise typer.Exit(1) from exc
    typer.echo(f"Gate {gate}: {result}. Continue with: recipe run --run {run_dir}")


@app.command()
def status(run_dir: Path = typer.Option(..., "--run")) -> None:
    """Show phase and gate status of a run."""
    settings = load_settings()
    ctx = pipeline.open_run(run_dir.resolve(), settings, auto_approve=False)
    for p in PHASES:
        ph = ctx.manifest.phase(p)
        typer.echo(f"  {p:11} {ph.get('status'):8} {ph.get('error') or ''}")
    for g, v in ctx.manifest.data["gates"].items():
        typer.echo(f"  gate {g:8} {v.get('decision')}")
    for w in ctx.manifest.data.get("warnings", []):
        typer.echo(f"  ! {w['message']}")


def main() -> None:  # pragma: no cover
    sys.exit(app())


if __name__ == "__main__":  # pragma: no cover
    main()
