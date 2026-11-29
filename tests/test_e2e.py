"""End-to-end: the whole pipeline replays the delivered run offline, with no network and no AI (`-m e2e`).

The stub provider answers with the AI responses the delivered run recorded (tests/fixtures/llm). A replay fetcher
serves the pages, stylesheets and images it saved (02_sources/index.json), and every real HTTP request fails the
test. Gate A gets the plan the author approved, through the same path as `recipe approve --gate plan --edit`.

Checked:
- the code reproduces that run's sources, facts, brand tokens, statistics, analysis and AI drafts exactly, and the
  plan where the code has not changed on purpose since (D45, see below);
- the posts are rendered at Instagram's sizes and pass QA without a failed blocker;
- every fact on a post is verified on its saved page;
- the delivery is complete.

The delivered run is committed under runs/. Without it, or without Chromium and ffmpeg, the test is skipped with
the reason; with RECIPE_REQUIRE_E2E set (CI does), it fails instead, so a green CI means the replay ran.
"""

from __future__ import annotations

import json
import mimetypes
import os
import shlex
import shutil
import subprocess
from pathlib import Path

import httpx
import pytest
from PIL import Image
from typer.testing import CliRunner

from recipe import gates, pipeline
from recipe.cli import app
from recipe.fetch import FetchResult
from recipe.phases import brief as brief_phase
from recipe.phases import research
from recipe.phases.production import REEL_MAX_S, REEL_MIN_S
from recipe.phases.research import value_within_quote
from recipe.render.engine import FEED, REEL
from recipe.settings import REPO_ROOT, load_settings
from recipe.textnorm import quote_found

REFERENCE = REPO_ROOT / "runs" / "20261128-2123_gymbeam-hr"  # the delivered run
BRIEF = REPO_ROOT / "inputs" / "gymbeam-hr" / "brief.yaml"
AI_TASKS = {"research.extract_facts", "analysis.visual", "analysis.synthesis", "plan.generate", "production.copy",
            "qa.review"}
# times of day differ between any two runs; everything else must match
VOLATILE = {"at", "captured_at", "created_at", "ended_at", "fetched_at", "rendered_at", "started_at"}


def _chromium_installed() -> bool:
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            return Path(p.chromium.executable_path).exists()
    except Exception:  # noqa: BLE001 — any failure here means Playwright cannot render on this machine
        return False


pytestmark = pytest.mark.e2e


def _missing() -> str | None:
    """Why the replay cannot run on this machine, or None."""
    if not REFERENCE.exists():
        return f"{REFERENCE.relative_to(REPO_ROOT)} is not here (the delivered run is committed under runs/)"
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        return "ffmpeg is not on PATH"
    if not _chromium_installed():
        return "Chromium for Playwright is not installed: uv run playwright install chromium"
    return None


class ReplayWeb:
    """The website as the delivered run saw it: every page, stylesheet and image it saved, by URL."""

    def __init__(self, run_dir: Path):
        index = json.loads((run_dir / "02_sources" / "index.json").read_text(encoding="utf-8"))
        self.saved = {s["url"]: (s.get("http_status") or 200, run_dir / s["raw_path"]) for s in index["sources"]
                      if s["type"] in ("web", "image") and s["status"] == "VERIFIED" and s.get("raw_path")}
        self.missing: list[str] = []

    def fetcher(self, *args, **kwargs) -> ReplayWeb:  # stands in for Fetcher(user_agent, interval, timeout, retries)
        return self

    def get(self, url: str) -> FetchResult:
        if url not in self.saved:
            self.missing.append(url)
            return FetchResult(url, 404, b"", "", unavailable_reason="not saved by the delivered run")
        status, path = self.saved[url]
        return FetchResult(url, status, path.read_bytes(), mimetypes.guess_type(path.name)[0] or "")

    def close(self) -> None:
        pass

    def check_url(self, client: httpx.Client, url: str) -> int | str:  # stands in for the brief's URL check
        return self.saved[url][0] if url in self.saved else "not saved by the delivered run"


def _json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _stable(x):
    if isinstance(x, dict):
        return {k: _stable(v) for k, v in x.items() if k not in VOLATILE}
    if isinstance(x, list):
        return [_stable(v) for v in x]
    return x


def _duration_s(video: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                         capture_output=True, text=True, check=True).stdout
    return float(out)


def test_delivered_run_replays_offline(tmp_path, monkeypatch):
    missing = _missing()
    if missing and os.environ.get("RECIPE_REQUIRE_E2E"):  # CI: a skipped replay must not pass as green
        pytest.fail(f"the end-to-end replay must run here, but {missing}")
    if missing:
        pytest.skip(missing)
    web = ReplayWeb(REFERENCE)
    network: list[str] = []  # also caught if some code swallowed the error

    def no_network(transport, request: httpx.Request):
        network.append(str(request.url))
        raise AssertionError(f"network access in the end-to-end test: {request.url}")

    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", no_network)
    monkeypatch.setattr(research, "Fetcher", web.fetcher)
    monkeypatch.setattr(brief_phase, "_check_url", web.check_url)
    monkeypatch.setattr(pipeline, "RUNS_DIR", tmp_path)
    ctx = pipeline.new_run(BRIEF, load_settings(provider_override="stub"), auto_approve=True)

    # 1. Up to the analysis, the code reproduces the delivered run exactly.
    assert pipeline.execute(ctx, stop_after="plan") == pipeline.EXIT_DONE
    assert web.missing == []
    for rel in ("02_sources/index.json", "assets/index.json", "palette_candidates.json", "font_candidates.json",
                "instagram_posts.json", "competitor_posts.json", "brand_tokens.json", "03_stats.json",
                "03_analysis.json"):
        assert _stable(_json(ctx.run_dir / rel)) == _stable(_json(REFERENCE / rel)), rel
    # Facts: the same facts, with two intentional changes made after that run (D45, third review). A value may only
    # say what its verified quote says, so values that said more are now the quote itself; nothing else differs.
    then = _stable([f for f in _json(REFERENCE / "facts.json")["facts"] if f["method"] != "human"])  # human: add-fact
    now = _stable(_json(ctx.path("facts.json"))["facts"])
    assert len(now) == len(then)
    for a, b in zip(now, then, strict=True):
        assert {**a, "value": b["value"]} == b, a["id"]
        assert a["value"] == value_within_quote(b["value"], b["quote"]), a["id"]
    assert sum(a["value"] != b["value"] for a, b in zip(now, then, strict=True)) == 10

    # Plan: the other change. D45 applies the competitor rule only when the brief names competitors, so the AI's
    # first plan now passes the check unchanged; the delivered run needed one repair round.
    assert [c["key"] for c in _json(ctx.path("manifest.json"))["phases"]["plan"]["llm_calls"]] == ["main"]
    first_answer = _json(REFERENCE / "llm_responses" / "plan.generate" / "main.json")["posts"]
    assert [{k: v for k, v in p.items() if k != "id"} for p in _json(ctx.path("04_plan.json"))["posts"]] == first_answer

    # 2. Gate A: the plan the author approved in that run, through `recipe approve --gate plan --edit`.
    monkeypatch.setenv("EDITOR", f"cp {shlex.quote(str(REFERENCE / '04_plan.approved.json'))}")
    assert gates.approve_plan(ctx, edit=True) == "edited"
    assert _json(ctx.path("04_plan.approved.json")) == _json(REFERENCE / "04_plan.approved.json")

    # 3. Production, QA, Gate B (auto: allowed only when no blocker failed) and delivery.
    assert pipeline.execute(ctx) == pipeline.EXIT_DONE
    manifest = _json(ctx.path("manifest.json"))
    assert {p: v["status"] for p, v in manifest["phases"].items()} == dict.fromkeys(manifest["phases"], "done")
    assert manifest["gates"]["A_plan"]["decision"] == "edited"
    assert manifest["gates"]["B_posts"]["decision"] == "auto"
    calls = [c for v in manifest["phases"].values() for c in v.get("llm_calls") or []]
    assert {c["task"] for c in calls} == AI_TASKS
    assert {c["provider"] for c in calls} == {"stub"}  # not one real AI call

    plan = _json(ctx.path("04_plan.approved.json"))
    facts = {f["id"]: f for f in _json(ctx.path("facts.json"))["facts"]}
    sources = {s["id"]: s for s in _json(ctx.path("02_sources", "index.json"))["sources"]}
    qa = {p["id"]: p for p in _json(ctx.path("06_qa_report.json"))["posts"]}
    assert set(qa) == {p["id"] for p in plan["posts"]}
    for post in plan["posts"]:
        pid, d, ref = post["id"], ctx.path("05_posts", post["id"]), REFERENCE / "05_posts" / post["id"]
        # the AI drafts, before the human's Gate B edits
        assert _stable(_json(d / "copy.json")) == _stable(_json(ref / "copy.ai.json")), pid
        assert (d / "caption.txt").read_text(encoding="utf-8") == (ref / "caption.ai.txt").read_text(encoding="utf-8")

        refs = {r for s in _json(d / "copy.json")["slides"] for r in s.get("refs") or []}
        assert refs, f"{pid} cites no fact"
        for r in sorted(refs):
            f = facts[r]
            assert f["status"] == "VERIFIED" and f["usable_in_copy"], (pid, r)
            page = (ctx.run_dir / sources[f["source_id"]]["text_path"]).read_text(encoding="utf-8")
            assert quote_found(f["quote"], page), (pid, r, f["quote"])

        render = _json(d / "render.json")
        if render["format"] == "reel":
            assert REEL_MIN_S <= _duration_s(d / "reel.mp4") <= REEL_MAX_S + 0.1, pid
            with Image.open(d / "cover.png") as im:
                assert im.size == REEL, pid
        else:
            for name in render["files"]:
                with Image.open(d / name) as im:
                    assert im.size == FEED, (pid, name)

        assert qa[pid]["status"] in ("passed", "passed_with_majors"), (pid, qa[pid]["status"])
        assert not [r["check"] for r in qa[pid]["results"] if r["severity"] == "blocker" and not r["passed"]], pid

    delivery = ctx.path("delivery")
    for name in ("README.md", "index.html", "qa_summary.md", "sources.md", "raspored_objava.ics"):
        assert (delivery / name).is_file(), name
    assert (delivery / "raspored_objava.ics").read_text(encoding="utf-8").count("BEGIN:VEVENT") == len(plan["posts"])
    for folder in sorted(p for p in delivery.glob("objava_*") if p.is_dir()):
        assert (folder / "caption.txt").is_file() and any(folder.glob("*.png")), folder.name
    assert len(list(delivery.glob("objava_*"))) == len(plan["posts"])
    assert '<details class="evo-list">' in (delivery / "index.html").read_text(encoding="utf-8")  # history folded
    with Image.open(delivery / "pregled_objava.jpg") as sheet:  # every slide and reel scene, a row per post
        assert sheet.width > 1000 and sheet.height > 3 * 360, sheet.size

    # 4. The command line on a run outside the repository (this temporary folder): status, and delivery rebuilt.
    runner = CliRunner()
    status = runner.invoke(app, ["status", "--run", str(ctx.run_dir)])
    assert status.exit_code == 0 and status.output.count(" done ") == len(manifest["phases"]), status.output
    rebuilt = runner.invoke(app, ["deliver", "--run", str(ctx.run_dir)])
    assert rebuilt.exit_code == 0 and "Rebuilt" in rebuilt.output, rebuilt.output
    assert network == [] and web.missing == []
