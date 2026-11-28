"""Calibrate the AI reviewer against a human (D49).

  uv run python tools/calibrate.py page --out dist/calibration     # blind rating page with every real run's posts
  uv run python tools/calibrate.py report --ratings ~/Downloads/ocjene_kalibracija.json

The page shows each post (all slides, or the reel's cover and scene frames) and its caption in a fixed random order,
with the brand's grid as the reference, and no AI score. A person rates three things on the reviewer's own 1–5 scale:
overall, brand fit, hook. The report compares them with the AI reviewer's rubric (mean, brand_fit, hook): rank
correlation, mean absolute difference, bias and the largest disagreements. Ratings and report are saved in calibration/.
"""

from __future__ import annotations

import argparse
import html
import json
import random
import shutil
import statistics
import sys
from datetime import date
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from recipe.learn import find_runs  # noqa: E402

CRITERIA = {"overall": ("Ukupno", "Koliko je objava dobra kao gotova objava koju bi GymBeam HR mogao objaviti?"),
            "brand_fit": ("Uklapanje u brend", "Bi li je pratitelj prepoznao kao objavu @gymbeamhr (usporedite s mrežom gore)?"),
            "hook": ("Prvi dojam", "Bi li zaustavila skrolanje: naslovnica, prvi kadar, prva rečenica?")}
AI_FIELD = {"overall": "rubric_mean", "brand_fit": "brand_fit", "hook": "hook"}


def posts() -> list[dict]:
    """Every post of every real (non-stub) run with a QA report, with its media and the AI reviewer's scores."""
    out = []
    for run in find_runs(runs_dir=ROOT / "runs"):
        qa = json.loads((run / "06_qa_report.json").read_text(encoding="utf-8"))
        for p in qa["posts"]:
            d = run / "05_posts" / p["id"]
            render = json.loads((d / "render.json").read_text(encoding="utf-8"))
            if render["format"] == "reel":
                media = [d / "cover.png", *sorted((d / "review_frames").glob("scene*.jpg"))]
            else:
                media = [d / f for f in render["files"]]
            media = [m for m in media if m.exists()]
            if not media:
                continue
            out.append({"key": f"{run.name}/{p['id']}", "format": render["format"], "media": media,
                        "caption": (d / "caption.txt").read_text(encoding="utf-8").strip(),
                        "ai": {"rubric_mean": p["rubric_mean"], **{k: v for k, v in p["rubric"].items() if k != "notes"}}})
    return out


def build_page(out_dir: Path, seed: int = 20261128) -> Path:
    items = posts()
    random.Random(seed).shuffle(items)
    shutil.rmtree(out_dir, ignore_errors=True)
    (out_dir / "img").mkdir(parents=True)
    grid = ROOT / "inputs" / "gymbeam-hr" / "instagram" / "00_grid.png"
    with Image.open(grid) as im:
        im.convert("RGB").save(out_dir / "img" / "grid.jpg", quality=80)
    cards = []
    for n, it in enumerate(items, 1):
        imgs = []
        for j, m in enumerate(it["media"]):
            name = f"p{n:02d}_{j:02d}.jpg"
            with Image.open(m) as im:
                im = im.convert("RGB")
                im.thumbnail((720, 720))
                im.save(out_dir / "img" / name, quality=82)
            imgs.append(f'<img src="img/{name}" loading="lazy">')
        radios = "".join(
            f'<div class="crit"><b>{label}</b> <span class="help">{help_}</span><div class="scale">'
            + "".join(f'<label><input type="radio" name="{n}-{c}" value="{v}" data-key="{html.escape(it["key"])}" '
                      f'data-c="{c}">{v}</label>' for v in range(1, 6)) + "</div></div>"
            for c, (label, help_) in CRITERIA.items())
        cards.append(f'<section class="post"><h2>Objava {n} od {len(items)} · {it["format"]}</h2>'
                     f'<div class="media {it["format"]}">{"".join(imgs)}</div>'
                     f'<details><summary>Opis objave</summary><pre>{html.escape(it["caption"])}</pre></details>'
                     f'{radios}<input class="note" data-key="{html.escape(it["key"])}" placeholder="Napomena (neobavezno)"></section>')
    page = f"""<!doctype html><html lang="hr"><head><meta charset="utf-8"><title>Kalibracija recenzenta</title><style>
body{{font:15px/1.5 -apple-system,Helvetica,Arial,sans-serif;max-width:1100px;margin:24px auto;padding:0 16px;color:#111}}
.post{{border:1px solid #ddd;border-radius:12px;padding:16px;margin:18px 0}} .media{{display:flex;gap:8px;overflow-x:auto}}
.media img{{height:300px;border-radius:6px}} .media.reel img{{height:360px}} pre{{white-space:pre-wrap;background:#f6f6f4;padding:10px}}
.crit{{margin:10px 0}} .help{{color:#666;font-size:13px}} .scale label{{margin-right:14px;font-size:17px}}
.note{{width:100%;padding:6px;margin-top:6px}} #bar{{position:sticky;top:0;background:#fff;padding:10px 0;border-bottom:1px solid #eee}}
button{{font-size:16px;padding:8px 16px}} .grid img{{width:100%;border-radius:8px}}</style></head><body>
<h1>Kalibracija AI recenzenta</h1>
<p>{len(items)} objava iz svih stvarnih pokretanja, nasumičnim redom, bez AI ocjena. Ocijenite svaku na ljestvici 1–5
(3 = prihvatljivo, 4 = dobro, 5 = odlično), kao recenzent. Ocjene se spremaju u preglednik dok radite; na kraju kliknite
„Preuzmi ocjene“.</p>
<details class="grid"><summary>Referenca: mreža profila @gymbeamhr</summary><img src="img/grid.jpg"></details>
<div id="bar"><button onclick="dl()">Preuzmi ocjene</button> <span id="count"></span></div>
{''.join(cards)}
<script>
const KEY = "calib-{seed}";
const saved = JSON.parse(localStorage.getItem(KEY) || "{{}}");
document.querySelectorAll('input[type=radio]').forEach(r => {{
  const v = (saved[r.dataset.key] || {{}})[r.dataset.c]; if (v == r.value) r.checked = true;
  r.addEventListener('change', () => {{ (saved[r.dataset.key] ||= {{}})[r.dataset.c] = +r.value; store(); }});
}});
document.querySelectorAll('.note').forEach(n => {{
  n.value = (saved[n.dataset.key] || {{}}).note || "";
  n.addEventListener('input', () => {{ (saved[n.dataset.key] ||= {{}}).note = n.value; store(); }});
}});
function done() {{ return Object.values(saved).filter(x => x.overall && x.brand_fit && x.hook).length; }}
function store() {{ localStorage.setItem(KEY, JSON.stringify(saved));
  document.getElementById('count').textContent = done() + " / {len(items)} objava ocijenjeno"; }}
function dl() {{
  const blob = new Blob([JSON.stringify({{rater: "author", rated_at: new Date().toISOString(), ratings: saved}}, null, 2)],
                        {{type: "application/json"}});
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = "ocjene_kalibracija.json"; a.click();
}}
store();
</script></body></html>"""
    (out_dir / "index.html").write_text(page, encoding="utf-8")
    return out_dir / "index.html"


def report(ratings_file: Path) -> str:
    rated = json.loads(ratings_file.read_text(encoding="utf-8"))["ratings"]
    ai = {p["key"]: p["ai"] for p in posts()}
    keys = [k for k, r in rated.items() if k in ai and all(r.get(c) for c in CRITERIA)]
    lines = [f"# Calibration of the AI reviewer ({date.today().isoformat()})", "",
             f"{len(keys)} posts from every real run, rated blind by the author on the reviewer's 1–5 scale "
             f"(`tools/calibrate.py`). The AI side is the reviewer's final rubric in each run's QA report.", "",
             "| Criterion (human ↔ AI) | Rank correlation | Mean abs. difference | Bias (AI − human) | Within ±1 |",
             "|---|---|---|---|---|"]
    summary = {}
    for c, (label, _) in CRITERIA.items():
        h = [rated[k][c] for k in keys]
        a = [ai[k][AI_FIELD[c]] for k in keys]
        rho = statistics.correlation(h, a, method="ranked") if len(set(h)) > 1 and len(set(a)) > 1 else float("nan")
        mad = statistics.mean(abs(x - y) for x, y in zip(h, a, strict=True))
        bias = statistics.mean(y - x for x, y in zip(h, a, strict=True))
        within = sum(1 for x, y in zip(h, a, strict=True) if abs(x - y) <= 1) / len(keys)
        summary[c] = {"rho": rho, "mad": mad, "bias": bias, "within1": within}
        lines.append(f"| {label} ({c} ↔ {AI_FIELD[c]}) | {rho:.2f} | {mad:.2f} | {bias:+.2f} | {within:.0%} |")
    worst = sorted(keys, key=lambda k: -abs(rated[k]["overall"] - ai[k]["rubric_mean"]))[:5]
    lines += ["", "**Largest disagreements (overall):**", ""]
    lines += [f"- `{k}`: human {rated[k]['overall']}, AI {ai[k]['rubric_mean']:.2f}"
              + (f" — {rated[k]['note']}" if rated[k].get("note") else "") for k in worst]
    out = ROOT / "calibration"
    out.mkdir(exist_ok=True)
    shutil.copy2(ratings_file, out / "ratings.json")
    text = "\n".join(lines) + "\n"
    (out / "report.md").write_text(text, encoding="utf-8")
    (out / "summary.json").write_text(json.dumps({"posts": len(keys), **summary}, indent=2), encoding="utf-8")
    return text


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("page").add_argument("--out", type=Path, default=ROOT / "dist" / "calibration")
    sub.add_parser("report").add_argument("--ratings", type=Path, required=True)
    a = ap.parse_args()
    if a.cmd == "page":
        print(build_page(a.out))
    else:
        print(report(a.ratings))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
