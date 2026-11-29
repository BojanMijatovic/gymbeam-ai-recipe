"""Build submission/recipe_overview.pdf from the template + the demo run (S08 §1).

Usage:  uv run python tools/build_pdf.py --run runs/<run-id> --author "Name" --refinement "…" [--clean-room "passed"]
        [--email you@example.com] [--github https://github.com/you]
Fails if the PDF has more than 2 pages, the text exceeds 1,000 words, or a TODO placeholder remains.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

import markdown
from jinja2 import Environment, StrictUndefined
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from recipe.phases.production import final_title  # noqa: E402
from tools.time_report import analyse  # noqa: E402

CSS = """
@font-face { font-family: Inter; src: url('%s'); font-weight: 100 900; }
@page { size: A4; margin: 13mm 14mm; }
body { font-family: Inter, sans-serif; font-size: 8.6pt; line-height: 1.36; color: #111; }
h1 { font-size: 15pt; margin: 0 0 4pt; font-weight: 800; letter-spacing: -0.02em; }
h2 { font-size: 10.2pt; margin: 8pt 0 3pt; color: #FF4100; font-weight: 800; break-after: avoid; page-break-after: avoid; }
table, tr { break-inside: avoid; page-break-inside: avoid; }
p, li { margin: 0 0 3pt; } ul { margin: 0 0 3pt; padding-left: 13pt; }
table { border-collapse: collapse; width: 100%%; margin: 2pt 0 4pt; font-size: 8pt; }
th, td { border-bottom: 0.5pt solid #ccc; padding: 2pt 4pt; text-align: left; vertical-align: top; }
th { background: #f3f3f3; } code { font-size: 7.8pt; } a { color: #111; }
img { width: 100%%; margin: 2pt 0 3pt; }
"""


def thumbnail_strip(run: Path, out: Path) -> Path:
    """The first frame of each delivered post side by side, so the PDF shows what was made."""
    from PIL import Image

    frames = []
    for folder in sorted((run / "delivery").glob("objava_*")):
        for name in ("slide_01.png", "image.png", "cover.png"):
            if (folder / name).exists():
                frames.append(Image.open(folder / name).convert("RGB"))
                break
    h = 420
    frames = [im.resize((round(im.width * h / im.height), h), Image.Resampling.LANCZOS) for im in frames]
    strip = Image.new("RGB", (sum(im.width for im in frames) + 16 * (len(frames) - 1), h), "white")
    x = 0
    for im in frames:
        strip.paste(im, (x, 0))
        x += im.width + 16
    out.parent.mkdir(parents=True, exist_ok=True)
    strip.save(out, optimize=True)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--author", default="TODO author")
    ap.add_argument("--email", default="", help="author contact shown next to the name (optional)")
    ap.add_argument("--github", default="", help="author GitHub URL shown next to the name (optional)")
    ap.add_argument("--repo", default="", help="public repository URL, shown instead of the ZIP package (optional)")
    ap.add_argument("--refinement", default="TODO: a real edit made at Gate A/B (see the run's *.diff files)")
    ap.add_argument("--clean-room", default="TODO: result of the clean-room test")
    ap.add_argument("--out", type=Path, default=ROOT / "submission" / "recipe_overview.pdf")
    a = ap.parse_args()
    run = a.run.resolve()
    manifest = json.loads((run / "manifest.json").read_text())
    qa = json.loads((run / "06_qa_report.json").read_text())
    plan = json.loads((run / "04_plan.approved.json").read_text())
    analysis = json.loads((run / "03_analysis.json").read_text())
    review = analysis.get("asset_review", {})
    posts = []
    qa_by_id = {q["id"]: q for q in qa["posts"]}
    for p in plan["posts"]:  # by ID: the report need not list the posts in plan order
        q = qa_by_id[p["id"]]
        res = q["results"]
        copy = json.loads((run / "05_posts" / p["id"] / "copy.json").read_text(encoding="utf-8"))
        posts.append({"concept": final_title(copy), "format": p["format"], "goal": p["goal"], "retries": q["retries"],
                      "rubric_mean": q["rubric_mean"],
                      "blockers": sum(1 for r in res if not r["passed"] and r["severity"] == "blocker"),
                      "majors": sum(1 for r in res if not r["passed"] and r["severity"] == "major"),
                      "minors": sum(1 for r in res if not r["passed"] and r["severity"] == "minor")})
    thumbs = thumbnail_strip(run, a.out.with_name(a.out.stem + "_posts.png"))
    proj = Path.home() / ".claude" / "projects" / ("-" + str(ROOT).strip("/").replace("/", "-"))
    from datetime import timedelta
    time = analyse(sorted(proj.glob("*.jsonl")), timedelta(minutes=30))
    models = sorted({c.get("model_resolved") for ph in manifest["phases"].values() for c in ph.get("llm_calls", [])} - {None})
    import subprocess
    collected = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q"], cwd=ROOT,
                               capture_output=True, text=True).stdout
    m = re.search(r"(\d+) tests? collected", collected)
    tests = int(m.group(1)) if m else 0
    md = Environment(undefined=StrictUndefined).from_string(
        (ROOT / "submission" / "recipe_overview.md.j2").read_text()).render(
        author=a.author, email=a.email, github=a.github, repo=a.repo, date=date.today().isoformat(), run_id=run.name, posts=posts, time=time, run=qa["run"],
        model=", ".join(models) or "claude-opus-5-5", checks_mvp=20, assets_total=len(review),
        assets_excluded=sum(1 for v in review.values() if not v.get("usable_in_posts")),
        refinement=a.refinement, clean_room=a.clean_room, self_tests=str(tests), thumbs=thumbs.name,
        sessions=sum(1 for d in (ROOT / "learning").iterdir() if d.is_dir()),
        applied=len((__import__("yaml").safe_load((ROOT / "learning" / "ledger.yaml").read_text(encoding="utf-8")) or {}).get("applied") or []),
        threshold=qa.get("thresholds", {}).get("rubric_min_mean", 4.0))
    words = len(re.sub(r"[|#*`\-]", " ", md).split())
    if "TODO" in md:
        print("✗ placeholders left:", re.findall(r"TODO[^|\n]*", md))
        return 1
    html = markdown.markdown(md, extensions=["tables"])
    font = (ROOT / "templates" / "fonts" / "Inter-Variable.ttf").resolve().as_uri()
    page_html = f"<html><head><meta charset='utf-8'><style>{CSS % font}</style></head><body>{html}</body></html>"
    tmp = a.out.with_suffix(".html")
    tmp.write_text(page_html, encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto(tmp.resolve().as_uri())
        pg.evaluate("() => document.fonts.ready")
        pdf = pg.pdf(format="A4", print_background=True, prefer_css_page_size=True)
        b.close()
    pages = len(re.findall(rb"/Type\s*/Page[^s]", pdf))
    a.out.write_bytes(pdf)
    a.out.with_suffix(".md").write_text(md, encoding="utf-8")  # text version: searchable, diffable
    tmp.unlink()
    shown = a.out.relative_to(ROOT) if a.out.resolve().is_relative_to(ROOT) else a.out
    print(f"{shown}: {pages} page(s), ~{words} words")
    if pages > 2 or words > 1000:
        print("✗ over budget (max 2 pages, 1,000 words)")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
