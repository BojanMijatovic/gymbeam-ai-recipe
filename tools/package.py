"""Build the submission ZIP (S08 §2–3): clean `git archive` + one example run, secret scan, size limit.

Usage:  uv run python tools/package.py --run runs/<run-id> [--out dist/gymbeam-ai-recipe.zip] [--max-mb 20]

- Internal planning docs (docs/02, 07, 09, 12) are left out.
- Instagram screenshots are shipped as JPG (≤ 1080 px, q85); posts.yaml in the package is rewritten to match.
- The run folder ships without reel frame folders and review frames; media identical to delivery/ ship once.
- Fails if a secret pattern is found or the ZIP exceeds --max-mb.
"""

from __future__ import annotations

import argparse
import io
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from collections.abc import Iterable
from pathlib import Path

import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
EXCLUDE_DOCS = {"docs/02_task_analysis.md", "docs/07_content_plan_draft.md", "docs/09_project_plan.md",
                "docs/12_review_log.md"}
RUN_EXCLUDE = re.compile(r"(/frames/|/review_frames/|/05_posts/[^/]+/html/)")  # html = render intermediates (local file URLs)
# File types Gmail refuses to send, also inside a ZIP: the package is sent as an e-mail attachment (docs/15_web_app.md).
BLOCKED_TYPES = frozenset({
    ".ade", ".adp", ".apk", ".appx", ".appxbundle", ".bat", ".cab", ".chm", ".cmd", ".com", ".cpl", ".diagcab",
    ".diagcfg", ".diagpack", ".dll", ".dmg", ".ex", ".ex_", ".exe", ".hta", ".img", ".ins", ".iso", ".isp", ".jar",
    ".jnlp", ".js", ".jse", ".lib", ".lnk", ".mde", ".mjs", ".msc", ".msi", ".msix", ".msixbundle", ".msp", ".mst",
    ".nsh", ".pif", ".ps1", ".scr", ".sct", ".shb", ".sys", ".vb", ".vbe", ".vbs", ".vhd", ".vxd", ".wsc", ".wsf",
    ".wsh", ".xll"})


def blocked_files(files: Iterable[Path], root: Path) -> list[str]:
    """Files whose type Gmail would refuse in an attachment (also used by tools/check.py on what git would commit)."""
    return sorted(str(f.relative_to(root)) for f in files if f.is_file() and f.suffix.lower() in BLOCKED_TYPES)


SECRET_PATTERNS = [re.compile(p) for p in (r"sk-ant-[A-Za-z0-9_-]{10,}", r"AIza[0-9A-Za-z_-]{30,}",
                                           r"\bsk-[A-Za-z0-9]{32,}", r"(?m)^\s*[A-Z_]*API_KEY=\S+",
                                           r"Authorization:\s*Bearer\s+\S{20,}")]


def git_archive(dest: Path) -> None:
    data = subprocess.run(["git", "archive", "--format=tar", "HEAD"], cwd=ROOT, capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        tar.extractall(dest, filter="data")


def shrink_instagram(stage: Path) -> None:
    for posts_yaml in [*stage.glob("inputs/*/instagram/posts.yaml"), *stage.glob("inputs/*/competitors/*/posts.yaml")]:
        folder = posts_yaml.parent
        data = yaml.safe_load(posts_yaml.read_text(encoding="utf-8"))
        for entry in data.get("posts", []) + ([{"file": data["grid_file"]}] if data.get("grid_file") else []):
            src = folder / entry["file"]
            if src.suffix.lower() == ".png" and src.exists():
                dst = src.with_suffix(".jpg")
                with Image.open(src) as im:
                    rgb = im.convert("RGB")
                if rgb.width > 1080:
                    rgb = rgb.resize((1080, round(rgb.height * 1080 / rgb.width)), Image.Resampling.LANCZOS)
                rgb.save(dst, "JPEG", quality=85, optimize=True)
                src.unlink()
        text = posts_yaml.read_text(encoding="utf-8")
        posts_yaml.write_text(re.sub(r"(\b(?:file|grid_file):\s*\S+)\.png\b", r"\1.jpg", text), encoding="utf-8")


def _sha(path: Path) -> str:
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()


MEDIA = {".png", ".jpg", ".jpeg", ".mp4", ".svg", ".webp"}


def copy_run(run: Path, stage: Path, shipped: dict[str, str] | None = None) -> dict[str, str]:
    """Copy the run folder. Media in 05_posts/ that delivery/ holds byte for byte ship once (from delivery/), and an
    extra run's images identical to ones already shipped are left out (listed in SHARED_FILES.txt), which keeps the
    ZIP under the e-mail limit. Returns {sha256: shipped path} of the media this run shipped."""
    shipped = {} if shipped is None else shipped
    earlier = dict(shipped)          # only media shipped with an earlier run count as duplicates
    shared: list[str] = []
    dst_root = stage / "runs" / run.name
    delivered = {_sha(f): f.relative_to(run) for f in (run / "delivery").rglob("*")
                 if f.is_file() and f.suffix.lower() in {".png", ".jpg", ".mp4"}} if (run / "delivery").exists() else {}
    moved: dict[Path, list[str]] = {}
    for f in run.rglob("*"):
        rel = f.relative_to(run)
        if f.is_dir() or RUN_EXCLUDE.search("/" + str(rel)):
            continue
        if rel.parts[0] == "05_posts" and f.suffix.lower() in {".png", ".jpg", ".mp4"} and _sha(f) in delivered:
            moved.setdefault(dst_root / rel.parent, []).append(f"{f.name} → {delivered[_sha(f)]}")
            continue
        if f.suffix.lower() in MEDIA:
            h = _sha(f)
            if h in earlier:
                shared.append(f"{rel} → {earlier[h]}")
                continue
            shipped.setdefault(h, f"runs/{run.name}/{rel}")
        dst = dst_root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, dst)
    if shared:
        (dst_root / "SHARED_FILES.txt").write_text(
            "These files are byte for byte identical to files shipped with another run and are left out here:\n"
            + "\n".join(f"- {x}" for x in sorted(shared)) + "\n", encoding="utf-8")
    for folder, lines in moved.items():
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "MEDIA_IN_DELIVERY.txt").write_text(
            "These rendered files are identical to the delivered ones and ship once, in delivery/:\n"
            + "\n".join(f"- {x}" for x in sorted(lines)) + "\n", encoding="utf-8")
    return shipped


def unlink_internal_docs(stage: Path) -> None:
    """Links to the internal docs left out of the package become plain text, so a reviewer meets no broken link."""
    names = "|".join(re.escape(Path(d).name) for d in EXCLUDE_DOCS)
    link = re.compile(rf"\[([^\]]+)\]\((?:\.\./)?(?:docs/)?(?:{names})[^)]*\)")
    for md in stage.rglob("*.md"):
        text = md.read_text(encoding="utf-8")
        new = link.sub(r"\1 (internal working note, not in the package)", text)
        if new != text:
            md.write_text(new, encoding="utf-8")


SCANNED = {".py", ".md", ".yaml", ".yml", ".json", ".txt", ".toml", ".env", ".j2", ".html", ".example", ".ts", ".tsx",
           ".css", ".sh", ".cfg", ".ini", ""}


def secret_hits(files: Iterable[Path], root: Path) -> list[str]:
    """Secret patterns in the text files among `files` (also used by tools/check.py on what git would commit)."""
    hits = []
    for f in files:
        if f.is_file() and f.suffix.lower() in SCANNED:
            text = f.read_text(encoding="utf-8", errors="ignore")
            for p in SECRET_PATTERNS:
                for m in p.finditer(text):
                    if "(`" in text[max(0, m.start() - 60):m.start()]:  # pattern quoted in documentation
                        continue
                    hits.append(f"{f.relative_to(root)}: {m.group(0)[:24]}…")
    return hits


def secret_scan(stage: Path) -> list[str]:
    hits = secret_hits(stage.rglob("*"), stage)
    if (stage / ".env").exists():
        hits.append(".env present")
    return hits


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=ROOT / "dist" / "gymbeam-ai-recipe.zip")
    ap.add_argument("--max-mb", type=float, default=20)
    ap.add_argument("--extra-run", type=Path, action="append", default=[],
                    help="another run folder to ship as well, e.g. the competitor benchmark (analysis + plan)")
    a = ap.parse_args()
    run = a.run.resolve()
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp) / "gymbeam-ai-recipe"
        stage.mkdir()
        git_archive(stage)
        for rel in EXCLUDE_DOCS:
            (stage / rel).unlink(missing_ok=True)
        shrink_instagram(stage)
        for committed in (stage / "runs").glob("*"):  # runs in git come in via copy_run, which ships media once
            if committed.is_dir():
                shutil.rmtree(committed)
        shipped = copy_run(run, stage)
        for extra in a.extra_run:
            copy_run(extra.resolve(), stage, shipped)
        unlink_internal_docs(stage)
        pdf = ROOT / "submission" / "recipe_overview.pdf"  # git-ignored until final; shipped from the working tree
        if pdf.exists():
            (stage / "submission").mkdir(exist_ok=True)
            shutil.copy2(pdf, stage / "submission" / pdf.name)
        hits = secret_scan(stage)
        if hits:
            print("✗ secret scan failed:\n  " + "\n  ".join(hits))
            return 1
        blocked = blocked_files(stage.rglob("*"), stage)
        if blocked:
            print("✗ file types Gmail refuses in an attachment:\n  " + "\n  ".join(blocked))
            return 1
        a.out.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(a.out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for f in sorted(stage.rglob("*")):
                if f.is_file():
                    z.write(f, f.relative_to(stage.parent))
        size_mb = a.out.stat().st_size / 1e6
        files = sorted((f for f in stage.rglob("*") if f.is_file()), key=lambda f: -f.stat().st_size)
        print(f"{a.out.relative_to(ROOT) if a.out.resolve().is_relative_to(ROOT) else a.out}: {size_mb:.1f} MB, {len(files)} files; secret scan clean")
        if size_mb > a.max_mb:
            print(f"✗ larger than {a.max_mb} MB — largest files:")
            for f in files[:10]:
                print(f"  {f.stat().st_size / 1e6:6.2f} MB  {f.relative_to(stage)}")
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
