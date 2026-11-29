"""Replay a run's saved web pages instead of fetching them (docs/15_web_app.md §4, allowed engine change 2).

The web app's "Demo bez AI" and the end-to-end test both use it: with the stub provider replaying the recorded AI
answers, a run on the delivered run's saved pages reproduces that run offline. The phases are not changed: `install`
swaps the research phase's fetcher and the brief's URL check for this replay, the way the test always did.

Set `RECIPE_REPLAY_WEB=<run folder>` for `recipe run`; without it nothing changes.
"""

from __future__ import annotations

import json
import mimetypes
import os
from pathlib import Path

import httpx

from recipe.fetch import FetchResult
from recipe.settings import REPO_ROOT

ENV = "RECIPE_REPLAY_WEB"


class ReplayWeb:
    """The website as a run saw it: every page, stylesheet and image it saved, by URL."""

    def __init__(self, run_dir: Path):
        index = json.loads((run_dir / "02_sources" / "index.json").read_text(encoding="utf-8"))
        self.saved = {s["url"]: (s.get("http_status") or 200, run_dir / s["raw_path"]) for s in index["sources"]
                      if s["type"] in ("web", "image") and s["status"] == "VERIFIED" and s.get("raw_path")}
        self.missing: list[str] = []

    def fetcher(self, *args: object, **kwargs: object) -> ReplayWeb:  # stands in for Fetcher(user_agent, …)
        return self

    def get(self, url: str) -> FetchResult:
        if url not in self.saved:
            self.missing.append(url)
            return FetchResult(url, 404, b"", "", unavailable_reason="not saved by the replayed run")
        status, path = self.saved[url]
        return FetchResult(url, status, path.read_bytes(), mimetypes.guess_type(path.name)[0] or "")

    def close(self) -> None:
        pass

    def check_url(self, client: httpx.Client, url: str) -> int | str:  # stands in for the brief's URL check
        return self.saved[url][0] if url in self.saved else "not saved by the replayed run"


def install(run_dir: Path) -> ReplayWeb:
    """Make the brief and research phases read `run_dir`'s saved pages in this process."""
    from recipe.phases import brief as brief_phase
    from recipe.phases import research

    web = ReplayWeb(run_dir)
    research.Fetcher = web.fetcher  # type: ignore[assignment,misc]
    brief_phase._check_url = web.check_url
    return web


def source_label() -> str:
    return os.environ.get(ENV, "")


def install_from_env() -> ReplayWeb | None:
    """`install` the run named by RECIPE_REPLAY_WEB, if set (a path, absolute or relative to the repository)."""
    value = os.environ.get(ENV)
    if not value:
        return None
    run_dir = Path(value) if Path(value).is_absolute() else REPO_ROOT / value
    if not (run_dir / "02_sources" / "index.json").is_file():
        raise SystemExit(f"{ENV}={value}: no saved pages (02_sources/index.json) in that run")
    return install(run_dir)
