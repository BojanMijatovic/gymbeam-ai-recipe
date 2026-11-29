"""Every check in one command, before a commit or a package. No network, no AI calls, about a minute.

  uv run tools/check.py                  # all of it
  uv run tools/check.py -m "not e2e"     # extra arguments go to pytest: here without the end-to-end replay

1. ruff: the lint rules in pyproject.toml.
2. mypy: the type check configured in pyproject.toml (code, tools and tests).
3. pytest: the unit tests, the provider tests against a fake `claude`, and the end-to-end replay of the
   delivered run (tests/test_e2e.py).
4. Secret scan: in a git checkout, of the files a commit would take (tracked, plus new files that are not ignored).
   The package scans its own contents again when it is built (tools/package.py).

Stops at the first step that fails; the exit code is that step's.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.package import secret_hits  # noqa: E402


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


def main(pytest_args: list[str]) -> int:
    step("ruff", [sys.executable, "-m", "ruff", "check", "."])
    step("mypy", [sys.executable, "-m", "mypy"])
    step("pytest", [sys.executable, "-m", "pytest", *pytest_args])
    print("\n== secret scan", flush=True)
    files = commit_candidates()
    if files is None:
        print("not a git checkout: skipped (the package was scanned when it was built)")
    else:
        hits = secret_hits(files, ROOT)
        if hits:
            print("✗ secret scan failed:\n  " + "\n  ".join(hits))
            return 1
        print(f"{len(files)} files, no secret pattern")
    print("\n✓ all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
