"""Every check in one command, before a commit or a package. No network, no AI calls, about a minute.

  uv run tools/check.py                  # all of it
  uv run tools/check.py -m "not e2e"     # extra arguments go to pytest: here without the end-to-end replay

1. ruff: the lint rules in pyproject.toml.
2. mypy: the type check configured in pyproject.toml (code, tools and tests).
3. pytest: the unit tests, the provider tests against a fake `claude`, and the end-to-end replay of the
   delivered run (tests/test_e2e.py).
4. Links: every relative link in the Markdown files points to a file that exists.
5. Secret scan and blocked file types: in a git checkout, of the files a commit would take (tracked, plus new files
   that are not ignored). No file may have a type Gmail refuses in an attachment (.js, .mjs, .exe, …), because the
   ZIP goes by e-mail. The package checks its own contents again when it is built (tools/package.py).

Stops at the first step that fails; the exit code is that step's.
"""

from __future__ import annotations

import re
import subprocess
import sys
from collections.abc import Iterable
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.package import blocked_files, secret_hits  # noqa: E402

LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def step(title: str, cmd: list[str]) -> None:
    print(f"\n== {title}", flush=True)
    code = subprocess.run(cmd, cwd=ROOT, check=False).returncode
    if code:
        print(f"\n✗ {title} failed (exit {code})")
        raise SystemExit(code)


def commit_candidates() -> list[Path] | None:
    """The files `git add -A` would take, or None outside a git checkout (e.g. the unpacked ZIP)."""
    res = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT,
                         capture_output=True, check=False)
    if res.returncode:
        return None
    return [ROOT / name for name in res.stdout.decode("utf-8").split("\0") if name]


SKIPPED_DIRS = {".venv", "node_modules", ".next"}  # dependencies and builds, never the project's own docs


def markdown_files(root: Path) -> list[Path]:
    """The project's Markdown files outside a git checkout (the unpacked ZIP), without dependencies and builds."""
    return [p for p in root.rglob("*.md") if not SKIPPED_DIRS.intersection(p.relative_to(root).parts)]


def broken_links(files: Iterable[Path], root: Path) -> list[str]:
    """Relative Markdown links (and images) that point to nothing. Code blocks are skipped; web, mail and
    in-page anchor links are not checked."""
    bad = []
    for md in files:
        if md.suffix != ".md" or not md.is_file():
            continue
        text = re.sub(r"```.*?```", "", md.read_text(encoding="utf-8"), flags=re.S)
        for m in LINK.finditer(text):
            target = m.group(1)
            path = target.split("#")[0].split("?")[0]
            if not re.match(r"(https?:|mailto:|#)", target) and path and not (md.parent / path).exists():
                bad.append(f"{md.relative_to(root)}: {target}")
    return bad


def main(pytest_args: list[str]) -> int:
    step("ruff", [sys.executable, "-m", "ruff", "check", "."])
    step("mypy", [sys.executable, "-m", "mypy"])
    step("pytest", [sys.executable, "-m", "pytest", *pytest_args])
    files = commit_candidates()
    print("\n== links", flush=True)
    markdown = files if files is not None else markdown_files(ROOT)
    bad = broken_links(markdown, ROOT)
    if bad:
        print("✗ broken links:\n  " + "\n  ".join(bad))
        return 1
    print(f"{sum(1 for f in markdown if f.suffix == '.md')} Markdown files, no broken relative link")
    print("\n== secret scan", flush=True)
    if files is None:
        print("not a git checkout: skipped (the package was scanned when it was built)")
    else:
        hits = secret_hits(files, ROOT)
        if hits:
            print("✗ secret scan failed:\n  " + "\n  ".join(hits))
            return 1
        blocked = blocked_files(files, ROOT)
        if blocked:
            print("✗ file types Gmail refuses in an attachment (the ZIP goes by e-mail):\n  " + "\n  ".join(blocked))
            return 1
        print(f"{len(files)} files, no secret pattern, no blocked file type")
    print("\n✓ all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
