"""The app's documentation inside the app (D59): docs/app/*.md rendered to HTML, with its links and images working.

Only the files in docs/app are served. A link to another of them opens it in the Dokumentacija tab; a link to any
other file of the repository opens that file on GitHub.
"""

from __future__ import annotations

import re
from pathlib import Path

import markdown

from recipe.settings import REPO_ROOT

DOCS = REPO_ROOT / "docs" / "app"
GITHUB = "https://github.com/BojanMijatovic/gymbeam-ai-recipe/blob/main/"
ORDER = ["README", "running", "flow", "architecture", "ai", "roadmap"]
IMAGES = {".jpg", ".jpeg", ".png"}


class DocNotFound(LookupError):
    pass


def _title(path: Path) -> str:
    first = next((ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.startswith("# ")), path.stem)
    return first.removeprefix("# ").strip()


def _files() -> dict[str, Path]:
    return {p.stem: p for p in DOCS.glob("*.md")}


def listing() -> list[dict[str, str]]:
    files = _files()
    names = [n for n in ORDER if n in files] + sorted(n for n in files if n not in ORDER)
    return [{"name": n, "title": _title(files[n])} for n in names]


def page(name: str) -> dict[str, str]:
    files = _files()
    if name not in files:
        raise DocNotFound(name)
    path = files[name]
    html = markdown.markdown(path.read_text(encoding="utf-8"), extensions=["tables", "fenced_code", "sane_lists"])
    html = re.sub(r'src="([^"/:]+\.(?:jpg|jpeg|png))"', r'src="/api/document-assets/\1"', html)

    def link(m: re.Match[str]) -> str:
        href = m.group(1)
        if re.match(r"(https?:|mailto:|#)", href):
            return m.group(0)
        target = (path.parent / href.split("#")[0]).resolve()
        if target.parent == DOCS.resolve() and target.suffix == ".md":
            return f'href="/docs/?doc={target.stem}"'
        try:
            rel = target.relative_to(REPO_ROOT.resolve()).as_posix()
        except ValueError:
            return m.group(0)
        return f'href="{GITHUB}{rel}" target="_blank" rel="noreferrer"'

    return {"name": name, "title": _title(path), "html": re.sub(r'href="([^"]+)"', link, html)}


def asset(name: str) -> Path:
    path = DOCS / name
    if "/" in name or "\\" in name or path.suffix.lower() not in IMAGES or not path.is_file():
        raise DocNotFound(name)
    return path
