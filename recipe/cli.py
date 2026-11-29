"""Command-line interface (S00 §11)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import typer
import yaml

from recipe import pipeline
from recipe.manifest import PHASES
from recipe.settings import REPO_ROOT, load_settings, shown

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
    brief: Path | None = typer.Option(None, "--brief", help="inputs/<slug>/brief.yaml — starts a new run"),
    run_dir: Path | None = typer.Option(None, "--run", help="Existing run folder to resume"),
    from_phase: str | None = typer.Option(None, "--from", help=f"Re-run from phase: {', '.join(PHASES)}"),
    until: str | None = typer.Option(None, "--until", help="Stop after this phase"),
    auto_approve: bool = typer.Option(False, "--auto-approve", help="Pass gates automatically (recorded as 'auto')"),
    model: str | None = typer.Option(None, "--model", help="Override the model for the whole run, e.g. sonnet"),
    provider: str | None = typer.Option(None, "--provider", help="Override LLM_PROVIDER (claude_cli | stub)"),
) -> None:
    """Run the pipeline (new run with --brief, or resume with --run)."""
    if bool(brief) == bool(run_dir):
        typer.echo("Give exactly one of --brief (new run) or --run (resume).")
        raise typer.Exit(1)
    if from_phase and from_phase not in PHASES:
        typer.echo(f"--from must be one of {PHASES}")
        raise typer.Exit(1)
    settings = load_settings(model_override=model, provider_override=provider)
    from recipe import replay

    if replay.install_from_env():  # demo: a run's saved pages instead of the live site (docs/15_web_app.md)
        typer.echo(f"Replaying the saved pages of {replay.source_label()}")
    if brief:
        ctx = pipeline.new_run(brief, settings, auto_approve)
        typer.echo(f"Run: {shown(ctx.run_dir)}")
    else:
        assert run_dir is not None  # exactly one of the two, checked above
        ctx = pipeline.open_run(run_dir.resolve(), settings, auto_approve)
    try:
        code = pipeline.execute(ctx, start=from_phase, stop_after=until)
    except Exception as exc:  # top level: report and exit non-zero
        typer.echo(f"✗ {type(exc).__name__}: {exc}", err=True)
        typer.echo(f"  Details: {shown(ctx.run_dir)}/manifest.json", err=True)
        raise typer.Exit(pipeline.EXIT_ERROR) from exc
    raise typer.Exit(code)


@app.command()
def approve(
    run_dir: Path = typer.Option(..., "--run"),
    gate: str = typer.Option(..., "--gate", help="plan (Gate A) or posts (Gate B)"),
    edit: bool = typer.Option(False, "--edit", help="Gate A: edit the plan in $EDITOR before approving"),
    edit_post: str | None = typer.Option(None, "--edit-post", help="Gate B: edit one caption, e.g. P2"),
    edit_slides: str | None = typer.Option(None, "--edit-slides",
                                          help="Gate B: edit the text on one post's images, e.g. P2 "
                                               "(re-rendered, re-checked, AI review repeated)"),
    rerender: str | None = typer.Option(None, "--rerender",
                                       help="Gate B: re-render one post with the current templates, text "
                                            "unchanged (re-checked, AI review repeated), e.g. after a template fix"),
) -> None:
    """Record a human gate decision (edits are stored as diffs)."""
    from recipe import gates

    settings = load_settings()
    ctx = pipeline.open_run(run_dir.resolve(), settings, auto_approve=False)
    try:
        if gate == "plan":
            result = gates.approve_plan(ctx, edit)
        elif gate == "posts":
            result = gates.approve_posts(ctx, edit_post, edit_slides, rerender)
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


@app.command()
def deliver(run_dir: Path = typer.Option(..., "--run")) -> None:
    """Rebuild delivery/ of a run that passed Gate B (no AI), e.g. after a later Gate B edit or a learning session."""
    from recipe.phases.qa import deliver as _deliver

    settings = load_settings()
    ctx = pipeline.open_run(run_dir.resolve(), settings, auto_approve=False)
    if ctx.manifest.data["gates"]["B_posts"].get("decision") not in ("approved", "edited", "auto"):
        typer.echo("✗ Gate B is not passed yet: approve the posts first.")
        raise typer.Exit(1)
    outputs = _deliver(ctx)
    typer.echo(f"Rebuilt {shown(ctx.run_dir)}/delivery/ ({len(outputs)} files)")


@app.command("add-fact")
def add_fact(
    run_dir: Path = typer.Option(..., "--run"),
    product: str = typer.Option(..., "--product", help="product slug, e.g. kreatin1-monohidrat-gymbeam"),
    attribute: str = typer.Option(..., "--attribute", help="a fact attribute from rules/fact_attributes.yaml"),
    quote: str = typer.Option(..., "--quote", help="the exact sentence on the product page"),
    value: str | None = typer.Option(None, "--value", help="short value (may only say what the quote says)"),
    source: str | None = typer.Option(None, "--source", help="source ID (default: the product's page)"),
) -> None:
    """Add a fact the extraction missed (human research correction, D47). Code verifies the quote on the saved page."""
    from recipe.phases.research import add_human_fact

    settings = load_settings()
    ctx = pipeline.open_run(run_dir.resolve(), settings, auto_approve=False)
    try:
        fact = add_human_fact(ctx.run_dir, product, attribute, quote, value, source)
    except ValueError as exc:
        typer.echo(f"✗ {exc}", err=True)
        raise typer.Exit(1) from exc
    ctx.manifest.add_human_action("add_fact", fact=fact["id"], attribute=attribute, quote=fact["quote"])
    typer.echo(f"Added {fact['id']} ({attribute}): {fact['value']}")


@app.command("app")
def web_app(
    port: int = typer.Option(8000, "--port", help="Port on 127.0.0.1"),
    open_browser: bool = typer.Option(True, "--open/--no-open", help="Open the browser"),
) -> None:
    """The web app (docs/15_web_app.md): the same recipe in the browser. Start it from a normal terminal."""
    import threading
    import webbrowser

    import uvicorn

    from recipe.api.app import WEB_OUT, build_ui, create_app

    if not (WEB_OUT / "index.html").exists():
        typer.echo("Building the UI once (web/out) …")
        problem = build_ui()
        if problem:
            typer.echo(f"✗ {problem}. The API still runs: http://127.0.0.1:{port}/api/docs")
    url = f"http://127.0.0.1:{port}/"
    typer.echo(f"AI recept: {url}  (Ctrl+C stops it)")
    if open_browser:
        threading.Timer(1.0, webbrowser.open, [url]).start()
    # An open run page keeps its event stream open, and Python 3.12's Server.wait_closed() waits for every connection:
    # Ctrl+C never stopped the server. Now the streams end when it stops (app.state.stopping), and after 2 s any other
    # open request is cancelled. A job runs on in its own process group; a restarted server adopts it (app.pid).
    import signal
    import time
    from types import FrameType

    class Server(uvicorn.Server):
        """One Ctrl+C arrives twice under `uv run` (from the terminal and forwarded by uv). uvicorn reads a second
        SIGINT as "force quit" and skips waiting for the open requests, which then log tracebacks. A second SIGINT
        within a second is the same keypress; a deliberate second Ctrl+C still forces the exit."""
        first_sigint = 0.0

        def handle_exit(self, sig: int, frame: FrameType | None) -> None:
            if sig == signal.SIGINT and self.should_exit and time.monotonic() - self.first_sigint < 1.0:
                return
            if sig == signal.SIGINT and not self.should_exit:
                self.first_sigint = time.monotonic()
            super().handle_exit(sig, frame)

    api = create_app()
    server = Server(uvicorn.Config(api, host="127.0.0.1", port=port, log_level="warning", timeout_graceful_shutdown=2))
    api.state.stopping = lambda: server.should_exit
    try:
        server.run()
    except KeyboardInterrupt:  # Ctrl+C reaches uv and the app, and uvicorn re-raises it after a clean shutdown
        raise typer.Exit(130) from None
    if not server.started:
        raise typer.Exit(3)  # as uvicorn.run: the server did not start


learn_app = typer.Typer(help="Learning loop: signals from finished runs → validated proposals → human-approved changes.")
app.add_typer(learn_app, name="learn")


@learn_app.command("propose")
def learn_propose(
    runs: list[Path] | None = typer.Option(None, "--run", help="Run folders to learn from (default: all real runs)"),
    include_stub: bool = typer.Option(False, "--include-stub", help="Also use stub runs (development)"),
    no_ai: bool = typer.Option(False, "--no-ai", help="Signals and code-only proposals, no AI call"),
    model: str | None = typer.Option(None, "--model"),
    provider: str | None = typer.Option(None, "--provider", help="Override LLM_PROVIDER (claude_cli | stub)"),
) -> None:
    """Collect signals, ask for at most six proposals, validate them in code → learning/<session>/proposals.md."""
    from recipe import learn

    settings = load_settings(model_override=model, provider_override=provider)
    selected = [r.resolve() for r in runs] if runs else learn.find_runs(include_stub=include_stub)
    if not selected:
        typer.echo("No finished runs (with 06_qa_report.json) to learn from.")
        raise typer.Exit(1)
    sdir = learn.propose(settings, selected, use_ai=not no_ai)
    data = json.loads((sdir / "proposals.json").read_text(encoding="utf-8"))
    for p in data["proposals"]:
        typer.echo(f"  {p['id']}  {p['status']:9}  {p['kind']:16}  {p['title']}")
    typer.echo(f"Report: {sdir.relative_to(REPO_ROOT)}/proposals.md — apply one with: recipe learn apply <ID>")


@learn_app.command("apply")
def learn_apply(
    proposal_id: str = typer.Argument(..., help="e.g. L-20261127-1530-02"),
    done: str | None = typer.Option(None, "--done", help="Manual proposals: what the developer changed"),
) -> None:
    """Apply one validated proposal to rules/ or prompts/, verify it through QA, record it in learning/ledger.yaml."""
    from recipe import learn

    try:
        entry = learn.apply(proposal_id, manual_done=done)
    except learn.LearnError as exc:
        typer.echo(f"✗ {exc}", err=True)
        raise typer.Exit(1) from exc
    typer.echo(f"Applied {entry['id']}: {entry['target']} ({entry['change']}, version {entry['version']}). "
               "Re-run from the affected phase to measure the effect, e.g. recipe run --run <id> --from production")


@learn_app.command("revalidate")
def learn_revalidate(session: str = typer.Argument(..., help="Session folder name, e.g. 20261127-1500")) -> None:
    """Re-check a session's open proposals against the current rules (no AI call), e.g. after a code fix."""
    from recipe import learn

    try:
        data = learn.revalidate(session)
    except learn.LearnError as exc:
        typer.echo(f"✗ {exc}", err=True)
        raise typer.Exit(1) from exc
    for p in data["proposals"]:
        typer.echo(f"  {p['id']}  {p['status']:9}  {'; '.join(p.get('validation') or [])}")


def main() -> None:  # pragma: no cover
    sys.exit(app())


if __name__ == "__main__":  # pragma: no cover
    main()
