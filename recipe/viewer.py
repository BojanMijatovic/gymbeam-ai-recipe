"""Delivery viewer: one local HTML page that shows the three posts, their captions, QA and sources (wow #1),
the profile preview when Instagram screenshots exist (wow #2), the recipe's development history (wow #3) and
the learning loop: applied changes with their before/after effect and the latest session (D32).

The page is a local file in delivery/ — it contains the brand's logo and products, so it is not published anywhere.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import markdown
from jinja2 import Environment, FileSystemLoader

from recipe import learn
from recipe.manifest import PHASES
from recipe.phases.plan import render_plan_md
from recipe.phases.production import final_title
from recipe.settings import REPO_ROOT, TEMPLATES_DIR
from recipe.util import now_iso, read_json, read_yaml

FORMAT_WORD = {"reel": "reel", "carousel": "karusel", "image": "slika"}
STATUS_LABEL = {"passed": "prošla", "passed_with_majors": "prošla uz napomene", "blocked": "blokirana"}
RUBRIC_LABEL = {"goal_fit": "Cilj", "brand_fit": "Brend", "hook": "Prvi dojam", "clarity": "Jasnoća",
                "readability": "Čitljivost", "coherence": "Povezanost"}
EVOLUTION = [
    ("run1_p1_carousel.jpg", "1. pokretanje: sive naslovnice, bez fotografije proizvoda, tema doziranja — blokirano"),
    ("run5_p1_carousel.jpg", "5. pokretanje: boje brenda, prave fotografije, bez preklapanja — prošlo"),
    ("run1_p3_reel.jpg", "1. pokretanje: reel s okusima, brojevi i okusi pomiješani — 2,8/5"),
    ("run5_p3_image.jpg", "5. pokretanje: jedna slika, svih devet okusa vidljivo odjednom — 4,0/5"),
    ("run5_p2_reel.jpg", "Reel, 5. pokretanje: prazan blok na dnu, mali proizvod — učenje (recipe learn) to je prepoznalo u sve tri objave"),
    ("learn1_p2_reel.jpg", "Nakon D33: jedna boja po sceni, proizvod je sidro svake scene, i na CTA"),
    ("learn1_p1_carousel.jpg", "Karusel nakon D33 i druge sesije učenja: proizvod dvostruko veći, strane se izmjenjuju"),
    ("typography_collision.jpg", "Prije: kvačice na velikim slovima (Š, Č, Ć, Ž) sudaraju se s retkom iznad"),
    ("typography_fixed.jpg", "Poslije: veći prored, nijedan znak nije odrezan"),
    ("final_v1_p3_reel.jpg", "Završno pokretanje, prva verzija reela: hook obećava „3 činjenice“, a ekran broji 01, 1–3, 02 — 3,0/5"),
    ("final_v2_p3_reel.jpg", "Nakon treće sesije učenja i D37: jedno numeriranje 01–03, lista s točkama — 3,7/5"),
    ("final2_p2_before.jpg", "Isporučeno pokretanje, Gate B: AI je na slici napisao „Osam okusa i verzija bez okusa – bez sladila "
                             "i aroma“, kao da cijeli asortiman nema sladila (okusi imaju steviju); naslov bez glagola"),
    ("final2_p2_after.jpg", "Nakon ljudske izmjene teksta na slici (D40): točna tvrdnja, naslov riječima samog brenda; "
                            "objava ponovno iscrtana i provjerena — 4,0/5, bez napomena"),
    ("d42_before.jpg", "Druga neovisna recenzija: objave ne izgledaju kao feed brenda, proizvoda nema na slajdovima 2–5, "
                       "opisi su 552–1.105 znakova (brend piše do 500)"),
    ("d42_dryrun_after.jpg", "D42, prvo pokretanje bez ljudi: AI je sam izabrao naslovnicu sa službenom fotografijom i "
                             "označio ključne riječi; velika slova s jednom istaknutom riječju kao u feedu brenda, proizvod "
                             "na svakom slajdu, izmjenični slajdovi, tamni reel s narančastim pozivom"),
    ("final3_gateb_before.jpg", "Završno pokretanje 3, AI prije Gate B: tekst ispod naslova vratio je jednokratne testove iz "
                                "2026. koje je autor uklonio na Gate A (kreatinin ispod HPLC-a je QA označio kao veću grešku); "
                                "završni naslov ne odgovara popisu; uvod reela je etiketa"),
    ("final3_gateb_after.jpg", "Nakon autorovih izmjena na Gate B: samo naslovi na slajdovima 2 i 3, „Provjereno – ukratko“, "
                               "jedan rod u cijelom karuselu, uvod reela je pitanje iz koncepta (ocjena uvoda 2 → 3)"),
]
# enum values shown in Croatian (the page is for the brand's Croatian team; plan texts stay as written)
GOAL_LABEL = {"education": "edukacija", "saves": "spremanja", "comments": "komentari", "reactions": "reakcije",
              "product_presentation": "predstavljanje proizvoda", "purchase_interest": "interes za kupnju"}
DECISION_LABEL = {"approved": "odobreno", "edited": "odobreno uz izmjene", "auto": "automatski", None: "—"}
PHASE_LABEL = {"brief": "brief", "research": "istraživanje", "analysis": "analiza", "plan": "plan",
               "production": "izrada", "qa": "provjera i isporuka"}
PHASE_STATUS = {"done": "gotovo", "running": "u tijeku", "failed": "neuspjelo", "waiting_gate": "čeka odobrenje",
                None: "—"}
SEVERITY_LABEL = {"blocker": "blokira", "major": "veća", "minor": "manja"}


def kept_label(kept: str | None) -> str:
    if not kept or kept == "original":
        return "izvorna"
    if kept.startswith("retry"):
        return f"{kept[5:]}. ispravak"
    return "izmijenjena na Gate B" if "Gate B" in kept else kept


LEARN_STATUS = {"validated": "✅ provjereno u kodu", "rejected": "⛔ odbijeno u kodu", "manual": "🛠 ručna promjena",
                "applied": "✔ primijenjeno"}
LEARN_KIND = {"denylist_pattern": "zabranjeni izraz", "language_rule": "jezično pravilo", "prompt_rule": "pravilo u promptu",
              "manual": "predložak / kod"}


def _hr_share(text: str) -> str:
    return text.replace(" posts", " objave").replace("no run yet", "još nema pokretanja")


def learning_summary(pages: Path, learning_dir: Path = learn.LEARNING_DIR) -> dict | None:
    """Applied changes (ledger) with their measured effect, and the latest session; None before the first session."""
    sessions = sorted(learning_dir.glob("*/proposals.json"))
    ledger = learn.load_ledger(learning_dir)
    if not sessions and not ledger:
        return None
    eff = {e["id"]: e for e in learn.effects(ledger, learn.find_runs())}
    applied = [{**e, "checks": eff[e["id"]]["checks"], "before": _hr_share(eff[e["id"]]["before"]),
                "after": _hr_share(eff[e["id"]]["after"])} for e in ledger]
    last = read_json(sessions[-1]) if sessions else None
    if last:
        _md_page(sessions[-1].with_name("proposals.md"), pages / "learning.html", "Učenje")
    return {"applied": applied, "sessions": len(sessions), "last": last}


PAGE_CSS = ("body{font:15px/1.55 -apple-system,BlinkMacSystemFont,Helvetica,Arial,sans-serif;max-width:980px;"
            "margin:32px auto;padding:0 20px;color:#111}table{border-collapse:collapse;width:100%;font-size:13px}"
            "th,td{border-bottom:1px solid #e6e6e6;padding:6px 8px;text-align:left;vertical-align:top}"
            "code,pre{background:#f4f4f2;border-radius:6px}pre{padding:12px;overflow:auto}a{color:#111}")


def _md_page(src: Path | str, dst: Path, title: str) -> None:
    text = src if isinstance(src, str) else src.read_text(encoding="utf-8")
    html = markdown.markdown(text, extensions=["tables", "fenced_code"])
    dst.write_text(f"<!doctype html><html lang='en'><head><meta charset='utf-8'><title>{title}</title>"
                   f"<style>{PAGE_CSS}</style></head><body><p><a href='../index.html'>← natrag</a></p>{html}</body></html>",
                   encoding="utf-8")


def build_viewer(run_dir: Path, delivery: Path, post_folders: dict[str, str], slots: dict | None = None) -> Path:
    brief = read_json(run_dir / "01_brief.json")
    plan = read_json(run_dir / "04_plan.approved.json")
    qa = read_json(run_dir / "06_qa_report.json")
    manifest = read_json(run_dir / "manifest.json")
    tokens = read_json(run_dir / "brand_tokens.json")
    facts = {f["id"]: f for f in read_json(run_dir / "facts.json")["facts"]}
    sources = {s["id"]: s for s in read_json(run_dir / "02_sources" / "index.json")["sources"]}
    qa_by_id = {p["id"]: p for p in qa["posts"]}
    dim12 = {f["id"] for f in read_json(run_dir / "03_analysis.json")["findings"] if f["dimension"] == "DIM-12"}

    posts = []
    for post in plan["posts"]:
        folder = post_folders[post["id"]]
        copy = read_json(run_dir / "05_posts" / post["id"] / "copy.json")
        render = read_json(run_dir / "05_posts" / post["id"] / "render.json")
        q = qa_by_id[post["id"]]
        refs = sorted({r for b in copy["caption"]["body"] for r in b["refs"]} | {r for s in copy["slides"] for r in s.get("refs", [])})
        used = [{**facts[r], "url": sources.get(facts[r]["source_id"], {}).get("url")} for r in refs if r in facts]
        rubric = {k: v for k, v in q["rubric"].items() if k != "notes"}
        posts.append({
            "plan": post, "title": final_title(copy), "format": post["format"], "format_word": FORMAT_WORD[post["format"]],
            "folder": folder,
            "files": [f for f in render["files"] if f != "cover.png"] if post["format"] != "reel" else render["files"],
            "copy": copy, "caption": (delivery / folder / "caption.txt").read_text(encoding="utf-8").strip(),
            "qa": q, "rubric": rubric, "facts": used,
            "checks_total": len(q["results"]), "checks_passed": sum(1 for r in q["results"] if r["passed"]),
            "slot": (slots or {}).get(post["id"]),
            "justification": ((run_dir / "05_posts" / post["id"] / "justification.md").read_text(encoding="utf-8").strip()
                              if (run_dir / "05_posts" / post["id"] / "justification.md").exists() else None),
            # without competitor evidence, a reason resting only on DIM-12 ("no competitor evidence") says nothing
            "rationale": [r for r in post["rationale"] if brief.get("competitors") or not set(r["evidence"]) <= dim12],
        })

    # wow #2 — profile preview, only when the author provided Instagram screenshots
    profile = None
    grid = run_dir / (brief.get("instagram_grid") or "__none__")
    if brief.get("instagram_grid") and grid.exists():
        pdir = delivery / "profile"
        pdir.mkdir(exist_ok=True)
        shutil.copy2(grid, pdir / grid.name)
        new_tiles = []
        for p in posts:
            first = "cover.png" if p["format"] == "reel" else p["files"][0]
            new_tiles.append(f"{p['folder']}/{first}")
        posts_yaml = run_dir / (brief.get("instagram_posts_file") or "")
        captured = read_yaml(posts_yaml).get("captured_at") if posts_yaml.is_file() else ""
        # grid order, newest first: posted 3, 2, 1, so Objava 1 is the first tile
        profile = {"grid": f"profile/{grid.name}", "new_tiles": new_tiles, "old_tiles": [], "captured_at": captured}

    # wow #3 — development history (author's real runs), if the repository has it
    evolution = []
    evo_src = REPO_ROOT / "docs" / "evolution"
    if evo_src.exists():
        (delivery / "evolution").mkdir(exist_ok=True)
        for name, caption in EVOLUTION:
            if (evo_src / name).exists():
                shutil.copy2(evo_src / name, delivery / "evolution" / name)
                evolution.append({"src": f"evolution/{name}", "caption": caption})

    pages = delivery / "pages"
    pages.mkdir(exist_ok=True)
    # the plan the posts were made from: the one approved at Gate A, with the author's edits (not the AI draft)
    gate_a = manifest["gates"].get("A_plan", {})
    note = (f"Plan approved at Gate A ({gate_a.get('decision', '?')})"
            + (" — the author's edits are in 04_plan.edits.diff" if gate_a.get("decision") == "edited" else "")
            + f"; AI draft {plan['created_at']}.")
    _md_page(render_plan_md(plan, [], note), pages / "plan.html", "Plan")
    for src, name, title in ((run_dir / "03_brand_analysis.md", "analysis.html", "Analiza brenda"),
                             (run_dir / "06_qa_report.md", "qa.html", "QA izvještaj")):
        if src.exists():
            _md_page(src, pages / name, title)

    learning = learning_summary(pages)

    phases = []
    gate_b_done = manifest["gates"].get("B_posts", {}).get("decision") in ("approved", "edited", "auto")
    for name in PHASES:  # pipeline order, not the manifest's key order
        ph = manifest["phases"].get(name, {})
        dur = ""
        if ph.get("started_at") and ph.get("ended_at"):
            from datetime import datetime
            d = datetime.fromisoformat(ph["ended_at"]) - datetime.fromisoformat(ph["started_at"])
            dur = f"{int(d.total_seconds() // 60)} min {int(d.total_seconds() % 60)} s"
        status = ph.get("status")
        if name == "qa" and gate_b_done and status != "failed":  # the page is built inside QA, after Gate B
            status = "done"
        phases.append({"name": name, "status": status, "calls": len(ph.get("llm_calls", [])), "duration": dur})

    env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR / "viewer")), autoescape=True)
    html = env.get_template("index.html.j2").render(
        brand=brief, run_id=run_dir.name, created=now_iso()[:16].replace("T", " "), posts=posts, profile=profile,
        evolution=evolution, learning=learning, learn_status=LEARN_STATUS, learn_kind=LEARN_KIND, phases=phases, run=qa["run"], gates=manifest["gates"], accent=tokens["colors"]["brand"]["hex"],
        status_label=STATUS_LABEL, rubric_label=RUBRIC_LABEL, goal_label=GOAL_LABEL, decision_label=DECISION_LABEL,
        phase_label=PHASE_LABEL, phase_status=PHASE_STATUS, severity_label=SEVERITY_LABEL, kept_label=kept_label)
    out = delivery / "index.html"
    out.write_text(html, encoding="utf-8")
    return out
