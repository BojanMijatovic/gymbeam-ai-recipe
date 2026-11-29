"""The AI made visible (docs/15_web_app.md §3, W1–W4), from files every run already writes. Read-only.

- W1 live AI feed: each AI call with an excerpt of what it returned (`llm_responses/<task>/<key>.json`);
- W2 brand DNA: the colours, font, voice and top findings the analysis settled on;
- W3 proof: a fact's verbatim quote, highlighted in the saved text of its page;
- W4 the reviewer's eye: the brand-feed image the AI reviewer compared a post with;
- W6 the human in the loop: what a person changed at the gates, as the stored diffs.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from recipe.api.views import TASK_LABELS, NotFound, read, url
from recipe.manifest import PHASES
from recipe.textnorm import normalise

RUBRIC_HR = {"goal_fit": "cilj", "brand_fit": "brend", "hook": "udica", "clarity": "jasnoća",
             "readability": "čitljivost", "coherence": "cjelina"}  # the UI's names, in the rubric's own order


def _clip(text: Any, n: int = 140) -> str:
    s = " ".join(str(text or "").split())
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def excerpt(task: str, data: dict) -> list[str]:
    """Two or three short lines that show what one AI answer contained."""
    if task == "research.extract_facts":
        facts = data.get("facts", [])
        telling = [f for f in facts if f.get("attribute") not in ("name", "brand")] or facts  # not the product's name
        return [f"{len(facts)} činjenica, svaka s doslovnim citatom"] + [
            _clip(f"{f.get('attribute')}: {f.get('value')}", 90) for f in telling[:2]]
    if task == "analysis.visual":
        obs = data.get("observations", [])
        return [f"{len(obs)} snimaka pročitano"] + [
            _clip(f"{o.get('image')}: {o.get('post_type')}, boje "
                  + ", ".join(c.get("hex", "") for c in (o.get("colors") or [])[:3]), 90) for o in obs[:2]]
    if task == "analysis.synthesis":
        return [_clip((data.get("summary") or [""])[0], 160)] + [_clip(f.get("statement"), 110)
                                                                for f in data.get("findings", [])[:2]]
    if task == "plan.generate":
        return [_clip(f"{p.get('format')} · {p.get('goal')}: {p.get('concept_title_hr')}", 110)
                for p in data.get("posts", [])]
    if task == "production.copy":
        slides = data.get("slides", [])
        heads = [s.get("headline") for s in slides if s.get("headline")]
        return [_clip(f"{len(slides)} slajd(ov)a · {heads[0]}" if heads else f"{len(slides)} slajdova", 110),
                _clip((data.get("caption") or {}).get("hook"), 110)]
    if task == "qa.review":
        rubric = {k: v for k, v in (data.get("rubric") or {}).items() if k != "notes"}
        mean = sum(rubric.values()) / len(rubric) if rubric else 0
        scores = " · ".join(f"{name} {rubric[key]}" for key, name in RUBRIC_HR.items() if key in rubric)
        return [f"AI ocjena {mean:.1f}/5 · {scores}", _clip(data.get("top_improvement"), 150)]
    return []


def feed(run_dir: Path) -> list[dict[str, Any]]:
    """W1: every AI call so far, oldest first, with what came back."""
    m = read(run_dir / "manifest.json")
    out = []
    for phase in PHASES:
        for c in m["phases"][phase].get("llm_calls", []):
            resp = run_dir / "llm_responses" / c["task"] / f"{c['key']}.json"
            try:
                lines = excerpt(c["task"], read(resp)) if resp.is_file() else []
            except (ValueError, AttributeError, TypeError):
                lines = []
            out.append({"phase": phase, "task": c["task"], "label": TASK_LABELS.get(c["task"], c["task"]),
                        "key": c["key"], "model": c.get("model_resolved") or c.get("model_requested"),
                        "effort": c.get("effort"), "started_at": c.get("started_at"),
                        "seconds": round((c.get("duration_ms") or 0) / 1000, 1),
                        "tokens": {"in": c.get("input_tokens"), "out": c.get("output_tokens")},
                        "cost_usd": c.get("cost_usd_estimate"), "images": c.get("images"), "excerpt": lines})
    return sorted(out, key=lambda c: c["started_at"] or "")


def brand_dna(run_dir: Path) -> dict[str, Any] | None:
    """W2: what the analysis settled on, once it has run."""
    tokens_file, analysis_file = run_dir / "brand_tokens.json", run_dir / "03_analysis.json"
    if not tokens_file.is_file() or not analysis_file.is_file():
        return None
    t, a = read(tokens_file), read(analysis_file)
    voice = t.get("voice", {})
    stats = read(run_dir / "03_stats.json") if (run_dir / "03_stats.json").is_file() else {}
    return {
        "colors": [{"name": k, "hex": v.get("hex"), "status": v.get("status"), "why": _clip(v.get("rationale"), 120)}
                   for k, v in t.get("colors", {}).items()],
        "font": {"family": t.get("typography", {}).get("heading_family"),
                 "heading_weight": t.get("typography", {}).get("heading_weight"),
                 "body_weight": t.get("typography", {}).get("body_weight")},
        "voice": {"address": voice.get("address_form"), "caption_min": voice.get("caption_chars_min"),
                  "caption_max": voice.get("caption_chars_max"), "cta": (voice.get("cta_patterns") or [])[:2]},
        "summary": [_clip(s, 200) for s in (a.get("summary") or [])[:2]],
        "findings": [{"id": f["id"], "statement": _clip(f["statement"], 170), "status": f["status"]}
                     for f in a.get("findings", [])[:4]],
        "posts_read": (stats.get("instagram") or {}).get("posts") if isinstance(stats.get("instagram"), dict) else None,
    }


def proof(run_dir: Path, fact_id: str) -> dict[str, Any]:
    """W3: the fact's quote inside the saved text of its page, with the text around it."""
    facts = {f["id"]: f for f in read(run_dir / "facts.json")["facts"]}
    if fact_id not in facts:
        raise NotFound(fact_id)
    f = facts[fact_id]
    sources = {s["id"]: s for s in read(run_dir / "02_sources" / "index.json")["sources"]}
    src = sources.get(f.get("source_id"), {})
    out = {"id": fact_id, "value": f.get("value"), "quote": f.get("quote"), "status": f.get("status"),
           "url": src.get("url"), "method": f.get("method"), "before": "", "match": "", "after": ""}
    text_rel = src.get("text_path")
    if not text_rel or not (run_dir / text_rel).is_file() or not f.get("quote"):
        return out
    text = normalise((run_dir / text_rel).read_text(encoding="utf-8", errors="replace"))
    quote = normalise(f["quote"])
    i = text.lower().find(quote.lower())
    if i >= 0:
        out.update(before=text[max(0, i - 220): i], match=text[i: i + len(quote)],
                   after=text[i + len(quote): i + len(quote) + 220])
    return out


def human_edits(run_dir: Path) -> list[dict[str, Any]]:
    """W6: what a person changed at the gates, as the stored diffs against the AI's version (R-27)."""
    from recipe.api.jobs import DEMO_SOURCE
    from recipe.api.views import mode_of
    from recipe.settings import REPO_ROOT

    gates_rec = read(run_dir / "manifest.json")["gates"]
    found: list[tuple[str, str, Path]] = []
    if mode_of(run_dir).get("demo"):
        # The demo's Gate A applies the plan the author approved in the delivered run. Diffed against the demo's own
        # AI plan, that would also show the delivered run's repair round, so the demo shows the author's edit itself.
        found.append(("Gate A", "plan (autorova izmjena u isporučenom pokretanju)",
                      REPO_ROOT / DEMO_SOURCE / "04_plan.edits.diff"))
    elif gates_rec["A_plan"].get("edits_diff"):
        found.append(("Gate A", "plan", run_dir / gates_rec["A_plan"]["edits_diff"]))
    for e in gates_rec["B_posts"].get("edits", []):
        kind = e.get("kind", "caption")
        if kind == "rerender":  # re-rendered with newer templates; the text did not change
            continue
        found.append(("Gate B", f"{e['post']} · {'opis objave' if kind == 'caption' else 'tekst na slici'}",
                      run_dir / e["diff"]))
    out, seen = [], set()
    for gate, what, path in found:
        if path in seen or not path.is_file():
            continue
        seen.add(path)
        lines = [ln for ln in path.read_text(encoding="utf-8").splitlines()
                 if ln.startswith(("+", "-")) and not ln.startswith(("+++", "---"))]
        rel = str(path.relative_to(run_dir)) if path.is_relative_to(run_dir) else str(path.relative_to(REPO_ROOT))
        out.append({"gate": gate, "what": what, "file": rel, "lines": lines[:40], "more": max(0, len(lines) - 40)})
    return out


REFERENCE = re.compile(r"\b(00_grid|\d{2})\.(?:jpg|png)\b")


def reference_image(run_dir: Path, review: dict) -> dict[str, Any] | None:
    """W4: the feed screenshot the AI reviewer named as the closest reference for a post, if it named one."""
    note = (review.get("rubric") or {}).get("notes") or ""
    if not note:
        note = next((r["message"] for r in review.get("results", []) if r.get("check") == "QA-CRE-01"), "")
    m = REFERENCE.search(note)
    if not m:
        return None
    name = m.group(1)
    for rel in (f"inputs/instagram/{name}.jpg", f"inputs/instagram/{name}.png"):
        if (run_dir / rel).is_file():
            sentence = next((s for s in re.split(r"(?<=[.!?])\s+", note) if m.group(0) in s), "")
            return {"file": m.group(0), "url": url(run_dir, rel), "note": _clip(sentence, 220)}
    return None
