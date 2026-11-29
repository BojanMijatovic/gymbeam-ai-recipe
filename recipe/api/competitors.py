"""The competitor benchmark as a page (D41, D59): the brand's and each competitor's statistics side by side, the
analysis' DIM-12 findings, and how each planned post differs. Read from the newest run that had competitors."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from recipe.api.views import read

DIFFERS = "How it differs from the competition:"


def _metrics(s: dict[str, Any]) -> dict[str, Any]:
    """The statistics code measured on a feed, the same keys for the brand and a competitor."""
    formats = s.get("format_from_url") or {}
    hashtags = sorted((s.get("hashtag_frequency") or {}).items(), key=lambda kv: (-kv[1], kv[0]))[:5]
    return {
        "posts": s.get("instagram_posts_provided"),
        "reels": formats.get("reel", 0),
        "photo_or_carousel": formats.get("post (photo or carousel)", 0),
        "caption_median": (s.get("caption_chars") or {}).get("median"),
        "emoji_median": (s.get("emoji_per_caption") or {}).get("median"),
        "vi_posts": s.get("posts_with_vi_form"),
        "ti_posts": s.get("posts_with_ti_form"),
        "collab_posts": s.get("collab_posts"),
        "top_hashtags": [h for h, _ in hashtags],
        "cta": (s.get("cta_lines") or [])[:2],
    }


def _sentence(text: str | None) -> str | None:
    text = (text or "").strip()
    return text[:1].upper() + text[1:] if text else None


def benchmark(runs_dir: Path) -> dict[str, Any] | None:
    run_dir = next((f.parent for f in sorted(runs_dir.glob("*/competitor_posts.json"), reverse=True)
                    if read(f).get("competitors") and (f.parent / "03_stats.json").is_file()), None)
    if run_dir is None:
        return None
    stats = read(run_dir / "03_stats.json")
    brief = read(run_dir / "01_brief.json")
    notes = {c.get("handle"): c.get("note", "") for c in brief.get("competitors") or []}
    plan_file = run_dir / "04_plan.json"
    plan = read(plan_file)["posts"] if plan_file.is_file() else []
    return {
        "run": run_dir.name,
        "brand": {"handle": brief.get("instagram_handle"), "name": brief.get("brand_name"), **_metrics(stats)},
        "competitors": [{"handle": h, "note": notes.get(h, ""), **_metrics(s)}
                        for h, s in (stats.get("competitors") or {}).items()],
        "findings": [{"id": f["id"], "statement": f["statement"], "status": f["status"]}
                     for f in read(run_dir / "03_analysis.json")["findings"] if f["dimension"] == "DIM-12"],
        "plan": [{"id": p["id"], "format": p["format"], "goal": p["goal"], "title": p.get("concept_title_hr"),
                  "differs": _sentence(next((r["reason"][len(DIFFERS):] for r in p.get("rationale", [])
                                             if r.get("reason", "").startswith(DIFFERS)), None))}
                 for p in plan],
    }
