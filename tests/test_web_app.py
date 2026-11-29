"""The web app's two engine changes and its API (docs/15_web_app.md).

- gate actions without an editor: the plan and a caption can arrive as data, with the same validation, diff and gate
  record as the CLI's $EDITOR path;
- the replay of a run's saved pages (recipe/replay.py), which the demo mode and the end-to-end test share.
"""

from __future__ import annotations

import json
import os
import shutil
import time
from pathlib import Path

import pytest

from recipe import gates
from recipe.context import RunContext
from recipe.manifest import Manifest
from recipe.replay import ReplayWeb
from recipe.settings import REPO_ROOT, load_settings

DELIVERED = REPO_ROOT / "runs" / "20261128-2123_gymbeam-hr"


@pytest.fixture
def ctx(tmp_path: Path) -> RunContext:
    """A run folder with the delivered run's AI plan and P2's caption, waiting at the gates."""
    run_dir = tmp_path / "20261129-1500_gymbeam-hr"
    run_dir.mkdir()
    shutil.copy2(DELIVERED / "04_plan.json", run_dir / "04_plan.json")
    (run_dir / "05_posts" / "P2").mkdir(parents=True)
    shutil.copy2(DELIVERED / "05_posts" / "P2" / "caption.ai.txt", run_dir / "05_posts" / "P2" / "caption.txt")
    manifest = Manifest.create(run_dir, run_dir.name, "inputs/gymbeam-hr/brief.yaml", "stub")
    return RunContext(run_dir=run_dir, manifest=manifest, settings=load_settings(provider_override="stub"),
                      auto_approve=False)


def test_plan_edited_as_data_is_validated_diffed_and_recorded_like_the_editor_path(ctx):
    plan = json.loads(ctx.path("04_plan.json").read_text(encoding="utf-8"))
    plan["posts"][0]["concept_title_hr"] = "Četiri provjere prije kupnje"
    assert gates.approve_plan(ctx, edit=False, edited=plan) == "edited"
    assert json.loads(ctx.path("04_plan.approved.json").read_text(encoding="utf-8")) == plan
    diff = ctx.path("04_plan.edits.diff").read_text(encoding="utf-8")
    assert "+" in diff and "Četiri provjere prije kupnje" in diff
    gate = ctx.manifest.data["gates"]["A_plan"]
    assert gate["decision"] == "edited" and gate["changed_lines"] == 2 and gate["edits_diff"] == "04_plan.edits.diff"
    assert not ctx.path("04_plan.edit.json").exists()


def test_plan_returned_unchanged_counts_as_approved(ctx):
    plan = json.loads(ctx.path("04_plan.json").read_text(encoding="utf-8"))
    assert gates.approve_plan(ctx, edit=False, edited=plan) == "approved"
    assert ctx.manifest.data["gates"]["A_plan"]["decision"] == "approved"


def test_an_invalid_plan_from_the_form_approves_nothing(ctx):
    plan = json.loads(ctx.path("04_plan.json").read_text(encoding="utf-8"))
    del plan["posts"][0]["goal"]
    with pytest.raises(gates.GateError, match="not valid"):
        gates.approve_plan(ctx, edit=False, edited=plan)
    assert not ctx.path("04_plan.approved.json").exists()
    assert ctx.manifest.data["gates"]["A_plan"].get("decision") is None


def test_caption_edited_as_text_keeps_the_ai_caption_and_records_the_diff(ctx):
    ai_caption = ctx.path("05_posts", "P2", "caption.txt").read_text(encoding="utf-8")
    assert gates.approve_posts(ctx, "P2", caption_text="Devet opcija. Jedno pitanje.\n\n#gymbeamhr  ") == "edited"
    assert ctx.path("05_posts", "P2", "caption.txt").read_text(encoding="utf-8") == \
        "Devet opcija. Jedno pitanje.\n\n#gymbeamhr\n"
    assert ctx.path("05_posts", "P2", "caption.ai.txt").read_text(encoding="utf-8") == ai_caption
    assert "+Devet opcija. Jedno pitanje." in ctx.path("05_posts", "P2", "caption.edits.diff").read_text(encoding="utf-8")
    gate = ctx.manifest.data["gates"]["B_posts"]
    assert gate["decision"] == "edited" and gate["edits"] == [{"post": "P2", "diff": "05_posts/P2/caption.edits.diff"}]


def test_an_empty_caption_is_refused(ctx):
    with pytest.raises(gates.GateError, match="empty"):
        gates.approve_posts(ctx, "P2", caption_text="  \n ")
    assert ctx.manifest.data["gates"]["B_posts"].get("decision") is None


def _tools_missing() -> str | None:
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        return "ffmpeg is not on PATH"
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            if not Path(p.chromium.executable_path).exists():
                return "Chromium for Playwright is not installed"
    except Exception:  # noqa: BLE001 — any failure means Playwright cannot render here
        return "Chromium for Playwright is not installed"
    return None


def _wait(client, run_id: str, steps: set[str], timeout: float = 240) -> dict:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        s = client.get(f"/api/runs/{run_id}").json()
        if s["step"] in steps:
            return s
        if s["step"] in ("error", "stopped") and not s["job"]["running"]:
            pytest.fail(f"the run stopped at {s['step']}:\n" + "\n".join(s["log"][-20:]))
        time.sleep(0.5)
    pytest.fail(f"no step {steps} within {timeout} s")


@pytest.mark.e2e
def test_the_app_runs_the_demo_through_both_gates_to_the_delivery(tmp_path, monkeypatch):
    """The web app's whole path, offline: the demo (stub + the delivered run's saved pages) through the API."""
    missing = _tools_missing()
    if missing and os.environ.get("RECIPE_REQUIRE_E2E"):
        pytest.fail(f"the app's end-to-end test must run here, but {missing}")
    if missing:
        pytest.skip(missing)
    from fastapi.testclient import TestClient

    from recipe import pipeline
    from recipe.api import views
    from recipe.api.app import create_app

    monkeypatch.setattr(pipeline, "RUNS_DIR", tmp_path)
    monkeypatch.setattr(views, "RUNS_DIR", tmp_path)
    client = TestClient(create_app())

    run_id = client.post("/api/runs", json={"brand": "gymbeam-hr", "mode": "gates", "demo": True}).json()["id"]
    assert client.post("/api/runs", json={"brand": "gymbeam-hr", "demo": True}).status_code == 409  # one at a time
    _wait(client, run_id, {"gate_a"})

    # Gate A: the plan with its facts; a fact's quote is found in the saved page text (W3).
    plan = client.get(f"/api/runs/{run_id}/plan").json()
    assert [p["format"] for p in plan["posts"]] == ["carousel", "image", "reel"]
    fact = next(f for p in plan["posts"] for m in p["messages"] for f in m["facts"])
    proof = client.get(f"/api/runs/{run_id}/proof/{fact['id']}").json()
    assert proof["match"] and proof["url"].startswith("https://gymbeam.hr/")
    gate_a = client.post(f"/api/runs/{run_id}/gate-a", json={"action": "approve"}).json()
    assert gate_a["decision"] == "edited"  # the demo applies the author's recorded edit, with its diff
    assert (tmp_path / run_id / "04_plan.edits.diff").read_text(encoding="utf-8").strip()

    # Gate B: three posts with checks and the AI rubric; a caption edit is stored and survives the approval.
    _wait(client, run_id, {"gate_b"})
    posts = client.get(f"/api/runs/{run_id}/posts").json()["posts"]
    assert len(posts[0]["slides"]) == 6 and "image" in posts[1]["media"] and "reel" in posts[2]["media"]
    assert all(p["qa"]["rubric_mean"] and len(p["qa"]["rubric"]) == 6 for p in posts)
    edited = "Devet opcija. Jedno pitanje. 👀\n\nKoji okus prvi isprobavate? Napišite broj okusa u komentarima! 👇"
    caption = client.post(f"/api/runs/{run_id}/gate-b", json={"action": "caption", "post": "P2", "text": edited})
    assert caption.json()["decision"] == "edited"
    assert client.post(f"/api/runs/{run_id}/gate-b", json={"action": "approve"}).json()["decision"] == "edited"
    _wait(client, run_id, {"done"})

    # The delivery carries the edited caption, as a ZIP too; the AI feed and the brand DNA come from the run (W1, W2).
    assert edited in (tmp_path / run_id / "delivery" / "objava_2_slika" / "caption.txt").read_text(encoding="utf-8")
    archive = client.get(f"/api/runs/{run_id}/delivery.zip")
    assert archive.status_code == 200 and archive.content[:2] == b"PK"
    seen = client.get(f"/api/runs/{run_id}/insights").json()
    assert {c["task"] for c in seen["feed"]} == {"research.extract_facts", "analysis.visual", "analysis.synthesis",
                                                 "plan.generate", "production.copy", "qa.review"}
    assert all(c["excerpt"] for c in seen["feed"]) and seen["dna"]["colors"][0]["hex"] == "#FF4100"

    # Nothing outside the run folder is served.
    assert client.get(f"/api/runs/{run_id}/files/..%2F..%2Fpyproject.toml").status_code == 404
    assert client.get("/api/runs/..%2F..%2Fetc/plan").status_code == 404


@pytest.mark.e2e
def test_the_ui_walks_through_the_demo_in_a_browser(tmp_path, monkeypatch):
    """The built UI (web/out) in Chromium against the real server: home → plan → posts → delivery, as a user clicks."""
    from recipe.api.app import WEB_OUT

    missing = _tools_missing() or (None if (WEB_OUT / "index.html").is_file() else
                                   "the UI is not built: cd web && pnpm install && pnpm build")
    if missing and os.environ.get("RECIPE_REQUIRE_E2E"):
        pytest.fail(f"the UI test must run here, but {missing}")
    if missing:
        pytest.skip(missing)
    import socket
    import threading

    import uvicorn
    from playwright.sync_api import sync_playwright

    from recipe import pipeline
    from recipe.api import views
    from recipe.api.app import create_app

    monkeypatch.setattr(pipeline, "RUNS_DIR", tmp_path)
    monkeypatch.setattr(views, "RUNS_DIR", tmp_path)
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(create_app(), host="127.0.0.1", port=port, log_level="warning"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    try:
        while not server.started:
            time.sleep(0.05)
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            page.goto(f"http://127.0.0.1:{port}/")
            page.get_by_text("Od brenda do").wait_for()
            switch = page.get_by_role("switch")
            if switch.get_attribute("aria-checked") != "true":  # a machine with Claude Code would start real AI
                switch.click()
            page.get_by_role("button", name="Napravi 3 objave").click()
            page.get_by_role("button", name="Odobri plan").wait_for(timeout=180_000)
            assert page.get_by_text("Plan triju objava", exact=False).is_visible()
            page.get_by_role("button", name="Odobri plan").click()
            page.get_by_role("button", name="Odobri objave").wait_for(timeout=240_000)
            assert page.get_by_text("AI ocjena").first.is_visible() and page.locator("video").count() == 1
            page.get_by_role("button", name="Odobri objave").click()
            page.get_by_text("Otvori isporuku").wait_for(timeout=180_000)
            run_id = page.url.split("id=")[1]
            browser.close()
        assert (tmp_path / run_id / "delivery" / "index.html").is_file()
    finally:
        server.should_exit = True
        thread.join(timeout=10)


def test_replay_serves_the_saved_pages_and_reports_what_it_lacks():
    web = ReplayWeb(DELIVERED)
    url, (status, path) = next(iter(web.saved.items()))
    result = web.get(url)
    assert result.status == status and result.content == path.read_bytes()
    assert web.get("https://gymbeam.hr/not-saved").status == 404 and web.missing == ["https://gymbeam.hr/not-saved"]
    assert web.check_url(None, url) == status  # type: ignore[arg-type]
