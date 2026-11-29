"""The web app's server (docs/15_web_app.md §4): the API under /api and the built UI (web/out) at /, on 127.0.0.1.

A thin layer: every action calls the same pipeline, gate and viewer functions as the CLI.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from recipe.settings import REPO_ROOT, load_settings

WEB_DIR = REPO_ROOT / "web"
WEB_OUT = WEB_DIR / "out"
# `next dev` runs on port 3000 and calls the API directly (a static export has no rewrites).
DEV_ORIGINS = ["http://localhost:3000", "http://127.0.0.1:3000"]


def build_ui() -> str | None:
    """Build web/out with pnpm (or npm) when it is missing. Returns why it could not, or None."""
    tool = shutil.which("pnpm") or shutil.which("npm")
    if not tool:
        return "Node.js with pnpm or npm is needed once to build the UI: cd web && pnpm install && pnpm build"
    install = [tool, "install", "--frozen-lockfile"] if tool.endswith("pnpm") else [tool, "install"]
    build = [tool, "run", "build"]
    for cmd in (install, build):
        if subprocess.run(cmd, cwd=WEB_DIR, check=False).returncode != 0:
            return f"`{' '.join(cmd)}` failed in web/"
    return None


def health() -> dict[str, Any]:
    settings = load_settings()
    return {
        "provider": settings.llm_provider,
        "claude_on_path": shutil.which("claude") is not None,
        # Claude Code refuses nested sessions: started from inside one, real AI runs would stop at the first call.
        "nested_session": "CLAUDECODE" in os.environ,
        "ui_built": (WEB_OUT / "index.html").exists(),
    }


def create_app() -> FastAPI:
    app = FastAPI(title="AI recept — GymBeam HR", docs_url="/api/docs", openapi_url="/api/openapi.json",
                  redoc_url=None)
    app.add_middleware(CORSMiddleware, allow_origins=DEV_ORIGINS, allow_methods=["*"], allow_headers=["*"])
    app.get("/api/health")(health)
    if WEB_OUT.exists():  # mounted last, so /api/* is matched first
        app.mount("/", StaticFiles(directory=WEB_OUT, html=True), name="ui")
    return app
