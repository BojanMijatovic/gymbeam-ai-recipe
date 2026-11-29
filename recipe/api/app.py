"""The web app's server (docs/15_web_app.md §4–5): the API under /api and the built UI (web/out) at /, on 127.0.0.1.

A thin layer. A run is the CLI's `recipe run` in a background job; the gates call the same functions as
`recipe approve`; every page reads the run folder. Nothing here changes how the recipe works.
"""

from __future__ import annotations

import asyncio
import io
import json
import os
import shutil
import subprocess
import threading
import zipfile
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any, Literal

import httpx
import yaml
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.middleware.trustedhost import TrustedHostMiddleware

from recipe import gates, pipeline
from recipe.api import competitors, docs, insights, projects, reuse, views
from recipe.api.jobs import DEMO_SOURCE, Job, JobBusy, Jobs
from recipe.fetch import Fetcher, FetchRefused
from recipe.settings import REPO_ROOT, load_settings
from recipe.util import write_json_atomic

WEB_DIR = REPO_ROOT / "web"
WEB_OUT = WEB_DIR / "out"
INPUTS = REPO_ROOT / "inputs"
DEMO_PLAN = REPO_ROOT / DEMO_SOURCE / "04_plan.approved.json"  # the author's Gate A edit in the delivered run
# `next dev` runs on port 3000 and calls the API directly (a static export has no rewrites).
DEV_ORIGINS = ["http://localhost:3000", "http://127.0.0.1:3000"]
# Raised when the API changes; the UI compares it with its own, so a server older than the UI is reported.
API_VERSION = 4  # 1: the run screens (D58) · 2: the tabs, reuse, schedule (D59) · 3: a project's evidence in /api/brands
# · 4: terminal runs read-only, gate actions only at their step, a run's model


def build_ui() -> str | None:
    """Build web/out with pnpm (or npm) when it is missing. Returns why it could not, or None."""
    tool = shutil.which("pnpm") or shutil.which("npm")
    if not tool:
        return "Node.js with pnpm or npm is needed once to build the UI: cd web && pnpm install && pnpm build"
    install = [tool, "install", "--frozen-lockfile"] if tool.endswith("pnpm") else [tool, "install"]
    for cmd in (install, [tool, "run", "build"]):
        if subprocess.run(cmd, cwd=WEB_DIR, check=False).returncode != 0:
            return f"`{' '.join(cmd)}` failed in web/"
    return None


class StartRun(BaseModel):
    brand: str = "gymbeam-hr"
    mode: Literal["auto", "gates"] = "gates"
    demo: bool = False
    model: Literal["opus", "sonnet"] | None = None  # the CLI's --model for the whole run; None keeps recipe.yaml


class Reuse(BaseModel):
    mode: Literal["auto", "gates"] = "gates"
    demo: bool | None = None  # None: the same as the run it reuses
    model: Literal["opus", "sonnet"] | None = None


class BrandFit(BaseModel):
    website_url: str
    product_url: str


class GateA(BaseModel):
    action: Literal["approve"] = "approve"
    plan: dict[str, Any] | None = None  # the plan JSON as the author edited it; None approves it as it is


class GateB(BaseModel):
    action: Literal["approve", "caption"]
    post: str | None = None
    text: str | None = None


def _brands() -> list[dict[str, Any]]:
    out = []
    for brief in sorted(INPUTS.glob("*/brief.yaml")):
        d = yaml.safe_load(brief.read_text(encoding="utf-8")) or {}
        out.append({"slug": brief.parent.name, "name": d.get("brand_name"), "instagram": d.get("instagram_handle"),
                    "website": d.get("website_url"), "products": d.get("products") or [], "goals": d.get("goals") or [],
                    "audience": d.get("audience"), "formats": d.get("formats_allowed") or [],
                    "demo": brief.parent.name == "gymbeam-hr",  # the demo replays this brand's delivered run
                    # without it the engine goes on with the feed findings UNAVAILABLE; the start screen says so first
                    "evidence": projects.evidence(brief.parent / "instagram")})
    return out


def create_app() -> FastAPI:
    app = FastAPI(title="AI recept — GymBeam HR", docs_url="/api/docs", openapi_url="/api/openapi.json",
                  redoc_url=None)
    app.add_middleware(CORSMiddleware, allow_origins=DEV_ORIGINS, allow_methods=["*"], allow_headers=["*"])
    # Only requests to this machine by name: a page that rebinds its own domain to 127.0.0.1 is refused (400).
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
    jobs = Jobs(views.RUNS_DIR)  # also adopts jobs a previous server started that are still working

    def run_dir(run_id: str) -> Path:
        try:
            return views.run_dir_of(run_id)
        except views.NotFound:
            raise HTTPException(404, f"Pokretanje {run_id} ne postoji") from None

    def status(d: Path) -> dict[str, Any]:
        job = jobs.get(d.name)
        return views.status(d, running=jobs.running(d.name), exit_code=job.exit_code if job else None)

    def settings_for(d: Path) -> Any:
        return load_settings(provider_override="stub" if views.mode_of(d).get("demo") else None)

    def continue_run(d: Path) -> None:
        mode = views.mode_of(d)
        demo, auto = bool(mode.get("demo")), mode.get("mode") == "auto"
        # The demo's recorded AI drafts were written for the plan the author approved, so its Gate A always takes
        # the author's recorded edit (as the end-to-end test does), never the AI plan as it is.
        hold_at_a = demo and not views.read(d / "manifest.json")["gates"]["A_plan"].get("decision")
        try:
            job = jobs.start(d, auto_approve=auto and not hold_at_a, demo=demo, model=mode.get("model"))
        except JobBusy as busy:
            raise HTTPException(409, f"Već radi drugo pokretanje: {busy.run_id}") from None
        if demo and auto and hold_at_a:
            threading.Thread(target=demo_autopilot, args=(d, job), daemon=True).start()

    def demo_autopilot(d: Path, job: Job) -> None:
        """Automatic demo: once the run waits at Gate A, apply the author's edit and continue unattended."""
        job.proc.wait()
        if status(d)["step"] != "gate_a":
            return
        try:
            gates.approve_plan(pipeline.open_run(d, settings_for(d), auto_approve=False), edit=False,
                               edited=views.read(DEMO_PLAN))
            continue_run(d)
        except (gates.GateError, HTTPException, OSError) as exc:  # the run waits at Gate A; the log says why
            with (d / "app.log").open("a", encoding="utf-8") as log:
                log.write(f"✗ demo autopilot at Gate A: {exc}\n")

    start_lock = threading.Lock()  # two requests at once must not both pass the busy check

    def idle(d: Path) -> None:
        if jobs.running(d.name):
            raise HTTPException(409, "Pokretanje još radi; pričekajte da stane na provjeri")

    step_names = {"running": "radi", "gate_a": "čeka plan", "gate_b": "čeka objave", "done": "isporučeno",
                  "error": "greška", "stopped": "zaustavljeno"}

    def actionable(d: Path, *steps: str) -> None:
        """The app changes only runs it started, and only at the step an action belongs to. A delivered run, or one
        started from the terminal (the delivered and the benchmark run), is shown, never changed."""
        idle(d)
        if not (d / views.APP_FILE).is_file():
            raise HTTPException(409, "Ovo pokretanje je pokrenuto iz terminala: aplikacija ga samo prikazuje")
        step = status(d)["step"]
        if step not in steps:
            raise HTTPException(409, f"Pokretanje nije na tom koraku (sada: {step_names.get(step, step)})")

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        return {
            "api_version": API_VERSION,
            "provider": load_settings().llm_provider,
            "claude_on_path": shutil.which("claude") is not None,
            # Claude Code refuses nested sessions: started from inside one, real AI runs stop at the first call.
            "nested_session": "CLAUDECODE" in os.environ,
            "ui_built": (WEB_OUT / "index.html").exists(),
            "demo_available": (REPO_ROOT / DEMO_SOURCE / "02_sources" / "index.json").is_file(),
            "active_run": jobs.active_id(),
        }

    @app.get("/api/brands")
    def brands() -> list[dict[str, Any]]:
        return _brands()

    @app.get("/api/runs")
    def list_runs() -> list[dict[str, Any]]:
        active = jobs.active_id()
        return views.runs({active} if active else set())

    @app.post("/api/runs", status_code=201)
    def start_run(body: StartRun) -> dict[str, Any]:
        brief = INPUTS / body.brand / "brief.yaml"
        if not views.RUN_ID.match(f"20000101-0000_{body.brand}") or not brief.is_file():
            raise HTTPException(404, f"Projekt {body.brand} nema brif")
        if body.demo and body.brand != "gymbeam-hr":
            raise HTTPException(400, "Demo ponavlja samo isporučeno pokretanje GymBeama")
        with start_lock:
            active = jobs.active_id()
            if active:
                raise HTTPException(409, f"Već radi drugo pokretanje: {active}")
            ctx = pipeline.new_run(brief, load_settings(provider_override="stub" if body.demo else None),
                                   auto_approve=body.mode == "auto")
            write_json_atomic(ctx.run_dir / views.APP_FILE,
                              {"mode": body.mode, "demo": body.demo, "brand": body.brand, "model": body.model})
            continue_run(ctx.run_dir)
        return status(ctx.run_dir)

    @app.get("/api/runs/{run_id}")
    def get_run(run_id: str) -> dict[str, Any]:
        return status(run_dir(run_id))

    @app.get("/api/runs/{run_id}/events")
    async def events(run_id: str, request: Request) -> StreamingResponse:
        d = run_dir(run_id)
        stopping = getattr(request.app.state, "stopping", lambda: False)  # set by `recipe app`: the server is stopping

        async def stream() -> AsyncIterator[str]:
            last, quiet = "", 0
            while not stopping() and not await request.is_disconnected():
                body = json.dumps({"status": status(d), "feed": insights.feed(d)}, ensure_ascii=False)
                if body != last:
                    last, quiet = body, 0
                    yield f"data: {body}\n\n"
                elif (quiet := quiet + 1) % 15 == 0:
                    yield ": still here\n\n"
                await asyncio.sleep(1)

        return StreamingResponse(stream(), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

    @app.post("/api/runs/{run_id}/cancel")
    def cancel(run_id: str) -> dict[str, Any]:
        d = run_dir(run_id)
        jobs.cancel(d.name)
        return status(d)

    @app.post("/api/runs/{run_id}/resume")
    def resume(run_id: str) -> dict[str, Any]:
        d = run_dir(run_id)
        actionable(d, "stopped", "error")
        continue_run(d)
        return status(d)

    @app.get("/api/runs/{run_id}/plan")
    def get_plan(run_id: str) -> dict[str, Any]:
        d = run_dir(run_id)
        if not (d / "04_plan.json").is_file():
            raise HTTPException(404, "Plana još nema")
        return views.plan(d)

    @app.post("/api/runs/{run_id}/gate-a")
    def gate_a(run_id: str, body: GateA) -> dict[str, Any]:
        d = run_dir(run_id)
        actionable(d, "gate_a")
        ctx = pipeline.open_run(d, settings_for(d), auto_approve=False)
        edited = body.plan
        if edited is None and views.mode_of(d).get("demo"):
            edited = views.read(DEMO_PLAN)  # the demo replays the author's Gate A edit (see continue_run)
        try:
            decision = gates.approve_plan(ctx, edit=False, edited=edited)
        except gates.GateError as exc:  # the engine's message, shared with the CLI, after a Croatian lead
            raise HTTPException(400, f"Plan nije prihvaćen: {exc}") from None
        continue_run(d)
        return {"decision": decision, "status": status(d)}

    @app.get("/api/runs/{run_id}/posts")
    def get_posts(run_id: str) -> dict[str, Any]:
        return views.posts(run_dir(run_id))

    @app.post("/api/runs/{run_id}/gate-b")
    def gate_b(run_id: str, body: GateB) -> dict[str, Any]:
        d = run_dir(run_id)
        actionable(d, "gate_b")
        ctx = pipeline.open_run(d, settings_for(d), auto_approve=False)
        try:
            if body.action == "caption":
                if not body.post or body.text is None:
                    raise HTTPException(400, "Izmjena opisa treba objavu i tekst")
                return {"decision": gates.approve_posts(ctx, body.post, caption_text=body.text), "status": status(d)}
            # An edit already approves with edits; approving again would replace the gate record and drop them.
            decision = ctx.manifest.data["gates"]["B_posts"].get("decision")
            if decision not in ("edited", "approved", "auto"):
                decision = gates.approve_posts(ctx, None)
        except gates.GateError as exc:  # the engine's message, shared with the CLI, after a Croatian lead
            raise HTTPException(400, f"Objave nisu prihvaćene: {exc}") from None
        continue_run(d)
        return {"decision": decision, "status": status(d)}

    @app.post("/api/runs/{run_id}/reuse", status_code=201)
    def reuse_run(run_id: str, body: Reuse) -> dict[str, Any]:
        """New posts from the same analysis (D59): a new run that starts at the plan."""
        source = run_dir(run_id)
        active = jobs.active_id()
        if active:
            raise HTTPException(409, f"Već radi drugo pokretanje: {active}")
        source_mode = views.mode_of(source)
        demo = source_mode.get("demo", False) if body.demo is None else body.demo
        try:
            ctx = reuse.new_run_from(source, load_settings(provider_override="stub" if demo else None))
        except reuse.ReuseError as exc:
            raise HTTPException(400, str(exc)) from None
        write_json_atomic(ctx.run_dir / views.APP_FILE,
                          {"mode": body.mode, "demo": demo, "brand": source_mode.get("brand") or
                           Path(views.read(source / "manifest.json")["brief"]).parent.name,
                           "model": body.model, "reused_from": source.name})
        continue_run(ctx.run_dir)
        return status(ctx.run_dir)

    @app.get("/api/projects")
    def get_projects() -> list[dict[str, Any]]:
        active = jobs.active_id()
        return projects.projects(views.runs({active} if active else set()))

    @app.post("/api/projects", status_code=201)
    def new_project(body: dict[str, Any]) -> dict[str, Any]:
        try:
            return projects.create_project(body)
        except projects.ProjectError as exc:
            raise HTTPException(400, str(exc)) from None

    @app.post("/api/projects/check")
    def check_brand(body: BrandFit) -> dict[str, Any]:
        settings = load_settings()
        fetcher = Fetcher(settings.get("fetch", "user_agent"), min_interval_s=0.5, timeout_s=15, retries=1)
        try:
            return projects.brand_fit(body.website_url, body.product_url, fetcher)
        except (FetchRefused, httpx.HTTPError) as exc:
            raise HTTPException(400, f"Provjera nije mogla pročitati stranice: {exc}") from None

    @app.get("/api/competitors")
    def get_competitors() -> dict[str, Any] | None:
        return competitors.benchmark(views.RUNS_DIR)

    @app.get("/api/settings")
    def get_settings() -> dict[str, Any]:
        recipe_yaml = yaml.safe_load((REPO_ROOT / "recipe.yaml").read_text(encoding="utf-8")) or {}
        return {"recipe_yaml": recipe_yaml, "provider": load_settings().llm_provider,
                "goals": projects.GOALS, "formats": projects.FORMATS}

    @app.get("/api/documents")
    def list_docs() -> list[dict[str, str]]:
        return docs.listing()

    @app.get("/api/documents/{name}")
    def get_doc(name: str) -> dict[str, str]:
        try:
            return docs.page(name)
        except docs.DocNotFound:
            raise HTTPException(404, f"Dokument {name} ne postoji") from None

    @app.get("/api/document-assets/{name}")
    def get_doc_asset(name: str) -> FileResponse:
        try:
            return FileResponse(docs.asset(name))
        except docs.DocNotFound:
            raise HTTPException(404, f"Slika {name} ne postoji") from None

    @app.get("/api/runs/{run_id}/insights")
    def get_insights(run_id: str) -> dict[str, Any]:
        d = run_dir(run_id)
        return {"feed": insights.feed(d), "dna": insights.brand_dna(d)}

    @app.get("/api/runs/{run_id}/edits")
    def get_edits(run_id: str) -> list[dict[str, Any]]:
        return insights.human_edits(run_dir(run_id))

    @app.get("/api/runs/{run_id}/proof/{fact_id}")
    def get_proof(run_id: str, fact_id: str) -> dict[str, Any]:
        try:
            return insights.proof(run_dir(run_id), fact_id)
        except views.NotFound:
            raise HTTPException(404, f"Činjenica {fact_id} ne postoji") from None

    @app.get("/api/runs/{run_id}/files/{rel:path}")
    def get_file(run_id: str, rel: str) -> FileResponse:
        try:
            return FileResponse(views.file_in_run(run_dir(run_id), rel))
        except views.NotFound:
            raise HTTPException(404, "Te datoteke nema u ovom pokretanju") from None

    @app.get("/api/runs/{run_id}/delivery.zip")
    def delivery_zip(run_id: str) -> Response:
        d = run_dir(run_id)
        delivery = d / "delivery"
        if not (delivery / "index.html").is_file():
            raise HTTPException(404, "Isporuke još nema")
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(delivery.rglob("*")):
                if f.is_file():
                    z.write(f, f"{d.name}/delivery/{f.relative_to(delivery)}")
        return Response(buf.getvalue(), media_type="application/zip",
                        headers={"Content-Disposition": f'attachment; filename="{d.name}_delivery.zip"'})

    if WEB_OUT.exists():  # mounted last, so /api/* is matched first
        app.mount("/", StaticFiles(directory=WEB_OUT, html=True), name="ui")
    return app
