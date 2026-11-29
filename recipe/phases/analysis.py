"""Phase 3 — Brand analysis (S03): code statistics → vision observations → synthesis → brand tokens."""

from __future__ import annotations

import json
import re
import statistics
from collections import Counter
from pathlib import Path

from recipe.colors import contrast, nearest
from recipe.context import RunContext
from recipe.llm import call_llm
from recipe.schemas.analysis import DIMENSIONS, SynthesisOutput, VisualBatch
from recipe.settings import run_rules
from recipe.util import media_time, now_iso, read_json, read_yaml, write_json_atomic, write_text_atomic

BATCH = 6
EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF\U0001F000-\U0001F2FF☀-➿⬀-⯿]")
LOCAL_FONTS = {"Inter": "templates/fonts/Inter-Variable.ttf"}  # bundled (OFL); a brief adds others (assets.fonts)
# Runs made before D53 have no desk-research notes in 01_brief.json; re-running their analysis keeps the notes they had.
LEGACY_NOTES = ("Captions sampled on 2026-11-27 used formal/plural 'vi' (3/3); hashtags #gymbeamhr #gbfit plus "
                "#gbmen/#gbwomen/#gbig and one topical tag; CTA 'Kliknite na link u opisu profila!'; reels ≈ 2/3 of the "
                "last 12 posts; 0 comments on 3 sampled posts.")


# ------------------------------------------------------------------ step A: statistics (no AI)
WEEKDAYS_HR = ["ponedjeljak", "utorak", "srijeda", "četvrtak", "petak", "subota", "nedjelja"]


def posting_times(posts: list[dict]) -> dict | None:
    """When the brand publishes (posts by the brand itself, not partners), decoded from each link's media ID, so it is
    VERIFIED without any access to Instagram. Shows the publishing slots; it says nothing about which slot works best."""
    decoded = [(p, media_time(p["url"])) for p in posts if not p["is_collab"]]
    times = [(p, t) for p, t in decoded if t is not None]
    if not times:
        return None

    def hours(sel):
        return dict(Counter(f"{t.hour:02d}:00" for p, t in times if sel(p)).most_common())

    return {"source": "publication time decoded from each post's link (Instagram media ID); brand-owned posts only",
            "timezone": "Europe/Zagreb", "posts": len(times),
            "reel_hours": hours(lambda p: "/reel/" in p["url"]),
            "post_hours": hours(lambda p: "/reel/" not in p["url"]),
            "within_3_min_of_the_hour": sum(1 for _, t in times if t.minute <= 3 or t.minute >= 57),
            "by_weekday": dict(Counter(WEEKDAYS_HR[t.weekday()] for _, t in times).most_common())}


def compute_stats(posts: list[dict], lang: dict, facts: list[dict], fonts: dict, css_colors: dict) -> dict:
    vi = [re.compile(p, re.I) for p in lang["address"]["vi_markers"]]
    ti = [re.compile(p, re.I) for p in lang["address"]["ti_markers"]]
    vi_imp = [re.compile(rf"\b{w}\b", re.I) for w in lang["address"]["vi_imperatives"]]
    ti_imp = [re.compile(rf"\b{w}\b", re.I) for w in lang["address"]["ti_imperatives"]]
    stats: dict = {"instagram_posts_provided": len(posts)}
    if posts:
        caps = [p["caption"] for p in posts]
        lengths = [len(c) for c in caps]
        emojis = [len(EMOJI_RE.findall(c)) for c in caps]
        tags = Counter(t.lower() for p in posts for t in p["hashtags"])
        stats.update({
            "format_from_url": dict(Counter("reel" if "/reel/" in p["url"] else "post (photo or carousel)" for p in posts)),
            # posts owned by a partner account (read from the URL); co-authored posts the brand owns are not counted
            "partner_owned_posts": sum(1 for p in posts if p["is_collab"]),
            "caption_chars": {"min": min(lengths), "median": int(statistics.median(lengths)), "max": max(lengths)},
            "emoji_per_caption": {"min": min(emojis), "median": statistics.median(emojis), "max": max(emojis)},
            "hashtags_per_post": dict(Counter(len(p["hashtags"]) for p in posts)),
            "hashtag_frequency": dict(tags.most_common(15)),
            "address_vi_hits": sum(len(r.findall(c)) for r in vi + vi_imp for c in caps),
            "address_ti_hits": sum(len(r.findall(c)) for r in ti + ti_imp for c in caps),
            "posts_with_vi_form": sum(1 for c in caps if any(r.search(c) for r in vi + vi_imp)),
            "posts_with_ti_form": sum(1 for c in caps if any(r.search(c) for r in ti + ti_imp)),
            "cta_lines": [ln.strip() for c in caps for ln in c.splitlines()
                          if any(m in ln.lower() for m in lang["cta_markers"])][:20],
        })
        stats["posting_times"] = posting_times(posts)
    stats["facts_usable_per_product"] = dict(Counter(f["subject"] for f in facts
                                                     if f["usable_in_copy"] and f["status"] == "VERIFIED"))
    stats["css_font_families"] = fonts.get("font_families", {})
    stats["css_top_colors"] = dict(list(css_colors.items())[:10])
    return stats


# ------------------------------------------------------------------ step B: vision
def competitor_stats(posts: list[dict], lang: dict) -> dict:
    """The brand's Instagram statistics, computed the same way for a competitor (website keys left out; D41)."""
    s = compute_stats(posts, lang, [], {}, {})
    return {k: v for k, v in s.items() if k not in ("facts_usable_per_product", "css_font_families", "css_top_colors")}


def _images(ctx: RunContext, brief: dict, posts: list[dict], assets: list[dict],
            competitors: list[dict] | None = None) -> list[dict]:
    imgs = []
    for p in posts:
        if p.get("screenshot"):
            imgs.append({"name": Path(p["screenshot"]).name, "path": ctx.run_dir / p["screenshot"],
                         "kind": "instagram_post", "url": p["url"], "ref": p["id"]})
    if brief.get("instagram_grid"):
        imgs.append({"name": Path(brief["instagram_grid"]).name, "path": ctx.run_dir / brief["instagram_grid"],
                     "kind": "instagram_grid", "url": None, "ref": "grid"})
    for c in competitors or []:
        for p in c["posts"]:
            if p.get("screenshot"):
                imgs.append({"name": f"{c['handle']}_{Path(p['screenshot']).name}", "path": ctx.run_dir / p["screenshot"],
                             "kind": "competitor_post", "url": p["url"], "ref": p["id"]})
    for a in assets:
        if a["kind"] != "logo":
            imgs.append({"name": Path(a["path"]).name, "path": ctx.run_dir / a["path"],
                         "kind": "product_asset", "url": a["source_url"], "ref": a["id"]})
    return imgs


def run_visual(ctx: RunContext, brief: dict, imgs: list[dict], palette: list[dict]) -> tuple[list[dict], dict | None]:
    candidates = {c["hex"] for c in palette}
    observations: list[dict] = []
    profile: dict | None = None
    for i in range(0, len(imgs), BATCH):
        batch = imgs[i:i + BATCH]
        out = call_llm(ctx, "analysis", "analysis.visual", {
            "brand_name": brief["brand_name"], "handle": brief["instagram_handle"], "palette": palette[:20],
            "images": [{"name": b["name"], "kind": b["kind"], "url": b["url"]} for b in batch],
        }, VisualBatch, key=f"batch{i // BATCH + 1:02d}", images=[b["path"] for b in batch])
        by_name = {b["name"]: b for b in batch}
        for obs in out.observations:
            if obs.image not in by_name:
                ctx.manifest.warn(f"analysis.visual returned an unknown image name: {obs.image}")
                continue
            d = obs.model_dump()
            d["colors"] = [c for c in d["colors"] if c["hex"].upper() in candidates]
            d["id"] = f"VIS-{len(observations) + 1:02d}"
            d["ref"] = by_name[obs.image]["ref"]
            d["status"] = "ASSUMPTION"  # machine-read (S00 §2)
            observations.append(d)
        if out.profile and (out.profile.bio or out.profile.followers):
            profile = out.profile.model_dump()
    return observations, profile


# ------------------------------------------------------------------ step C/D: synthesis + tokens
def _status(evidence: list[str], verified_ids: set[str]) -> str:
    if any(e.startswith("stats.") for e in evidence):
        return "VERIFIED"
    return "VERIFIED" if sum(1 for e in evidence if e in verified_ids) >= 5 else "ASSUMPTION"


def caption_range(posts: list[dict]) -> tuple[int, int] | None:
    """D42: the brand's caption length, measured instead of chosen by the model (the synthesis gave 500, 500 and 600 in
    three runs): the middle 60 % of the brand's own captions, P20 rounded down to 10 and P80 rounded up to 50."""
    lengths = sorted(len((p.get("caption") or "").strip()) for p in posts if not p.get("is_collab") and p.get("caption"))
    if len(lengths) < 6:
        return None
    q = statistics.quantiles(lengths, n=10, method="inclusive")
    return int(q[1] // 10 * 10), int(-(-q[7] // 50) * 50)


def build_tokens(ctx: RunContext, syn: SynthesisOutput, palette: list[dict], logo_id: str | None,
                 posts: list[dict] | None = None, local_fonts: dict[str, str] | None = None) -> dict:
    local_fonts = local_fonts or LOCAL_FONTS
    cand = [c["hex"] for c in palette]
    colors = {}
    for role, tok in syn.colors.model_dump().items():
        hexv = tok["hex"].upper()
        if hexv not in cand:
            fixed = nearest(hexv, cand)
            ctx.manifest.warn(f"token colour {role} {hexv} is not a measured candidate → {fixed}")
            hexv = fixed
        colors[role] = {**tok, "hex": hexv,
                        "status": "VERIFIED" if any(e.startswith("stats.") for e in tok["evidence"]) else "ASSUMPTION"}
    checks = {
        "ink_on_paper": contrast(colors["ink"]["hex"], colors["paper"]["hex"]),
        "ink_on_neutral": contrast(colors["ink"]["hex"], colors["neutral"]["hex"]),
        "on_brand": contrast(colors["on_brand"]["hex"], colors["brand"]["hex"]),
        "on_ink": contrast(colors["on_ink"]["hex"], colors["ink"]["hex"]),
    }
    contrast_ok = {k: v >= 4.5 for k, v in checks.items()}
    for k, ok in contrast_ok.items():
        if not ok:
            ctx.manifest.warn(f"contrast {k} = {checks[k]} < 4.5 — use only for large text (≥ 48 px bold)")
    typo = syn.typography.model_dump()
    for key in ("heading_family", "body_family"):
        if typo[key] not in local_fonts:
            ctx.manifest.warn(f"font {typo[key]} not available locally → Inter (fallback)")
            typo[key] = "Inter"
    typo["files"] = {fam: local_fonts[fam] for fam in {typo["heading_family"], typo["body_family"]}}
    voice = syn.voice.model_dump()
    voice["hashtags"]["total_max"] = min(voice["hashtags"]["total_max"], 5)
    measured = caption_range(posts or [])
    if measured:
        voice["caption_chars_min"], voice["caption_chars_max"] = measured
        voice["caption_chars_source"] = (f"code: P20–P80 of the brand's own captions "
                                         f"(n={sum(1 for p in posts or [] if not p.get('is_collab') and p.get('caption'))})")
    return {
        "schema": "brand_tokens", "schema_version": "1.0.0",
        "colors": colors, "contrast": checks, "contrast_ok": contrast_ok,
        "typography": typo, "voice": voice, "visual": syn.visual.model_dump(),
        "logo": {"asset_id": logo_id, "placement": syn.visual.logo_placement, "min_width_px": 120},
        "locale": "hr-HR", "created_at": now_iso(),
    }


def render_report(brief: dict, findings: list[dict], tokens: dict, syn: SynthesisOutput, sources: list[dict],
                  stats: dict, profile: dict | None) -> str:
    src_by_id = {s["id"]: s for s in sources}
    lines = [f"# Brand analysis — {brief['brand_name']} (@{brief['instagram_handle']})", "",
             f"_Generated {now_iso()} · labels describe a finding's evidence, not its reading: VERIFIED = it cites a "
             "code statistic or at least 5 verified items; ASSUMPTION = fewer verified items. The wording of every "
             "finding is the AI analyst's reading of that evidence; the verified data itself is in facts.json and "
             "03_stats.json._", "", "## Summary", ""]
    lines += [f"- {s}" for s in syn.summary]
    if profile:
        lines += ["", f"**Profile (machine-read from the grid screenshot, ASSUMPTION):** {profile.get('bio') or '—'} · "
                      f"followers: {profile.get('followers') or '—'} · highlights: {', '.join(profile.get('highlights') or []) or '—'}"]
    for dim, title in DIMENSIONS.items():
        lines += ["", f"## {dim} {title}", ""]
        for f in [x for x in findings if x["dimension"] == dim]:
            ev = ", ".join(f"[{e}]({src_by_id[e]['url']})" if e in src_by_id and (src_by_id[e].get('url') or '').startswith("http")
                           else e for e in f["evidence"])
            lines.append(f"- **{f['id']}** `{f['status']}` — {f['statement']}  \n  _Evidence:_ {ev or '—'} · {f['confidence_note']}")
    lines += ["", "## Brand tokens", "", "| Role | Colour | Status | Rationale |", "|---|---|---|---|"]
    for role, c in tokens["colors"].items():
        lines.append(f"| {role} | `{c['hex']}` | {c['status']} | {c['rationale']} |")
    lines += ["", "Contrast (WCAG): " + ", ".join(f"{k} {v}:1{' ✓' if tokens['contrast_ok'][k] else ' ✗'}"
                                                   for k, v in tokens["contrast"].items()),
              "", f"Typography: heading **{tokens['typography']['heading_family']} {tokens['typography']['heading_weight']}**, "
                  f"body **{tokens['typography']['body_family']} {tokens['typography']['body_weight']}**",
              f"Voice: address **{tokens['voice']['address_form']}**, emoji {tokens['voice']['emoji_min']}–{tokens['voice']['emoji_max']}, "
              f"hashtags {tokens['voice']['hashtags']['total_min']}–{tokens['voice']['hashtags']['total_max']} "
              f"(always: {' '.join(tokens['voice']['hashtags']['always'])}), CTA: {' / '.join(tokens['voice']['cta_patterns'])}",
              "", "## Implications for the plan", ""]
    lines += [f"- {s}" for s in syn.implications_for_plan]
    if stats.get("competitors"):
        lines += ["", "## Brand vs competitors (code statistics, same method)", "",
                  "| Account | Posts | Reels | Median caption chars | Median emoji | Owned by a partner | Posts with 'vi' / 'ti' |",
                  "|---|---|---|---|---|---|---|"]
        rows = [(f"@{brief['instagram_handle']} (brand)", stats)] + [(f"@{h}", s) for h, s in stats["competitors"].items()]
        for name, s in rows:
            if not s.get("instagram_posts_provided"):
                continue
            lines.append(f"| {name} | {s['instagram_posts_provided']} | {s.get('format_from_url', {}).get('reel', 0)} | "
                         f"{s['caption_chars']['median']} | {s['emoji_per_caption']['median']} | {s.get('partner_owned_posts', s.get('collab_posts', 0))} | "
                         f"{s['posts_with_vi_form']} / {s['posts_with_ti_form']} |")
    lines += ["", "## Statistics (code)", "", "```json", json.dumps(stats, indent=2, ensure_ascii=False), "```", ""]
    return "\n".join(lines)


def run(ctx: RunContext) -> None:
    inputs = [ctx.path(p) for p in ("01_brief.json", "facts.json", "instagram_posts.json", "assets/index.json",
                                    "palette_candidates.json", "font_candidates.json")]
    with ctx.manifest.running("analysis", inputs=inputs):
        brief = read_json(inputs[0])
        facts = read_json(inputs[1])["facts"]
        posts = read_json(inputs[2])["posts"]
        assets = read_json(inputs[3])["assets"]
        palette = read_json(inputs[4])["colors"]
        fonts = read_json(inputs[5])
        sources = read_json(ctx.path("02_sources", "index.json"))["sources"]
        lang = read_yaml(run_rules(ctx.run_dir, "croatian_language.yaml"))
        css_colors = ctx.manifest.data["phases"]["research"].get("css_colors", {})
        comp_file = ctx.path("competitor_posts.json")
        competitors = read_json(comp_file)["competitors"] if comp_file.exists() else []

        stats = compute_stats(posts, lang, facts, fonts, css_colors)
        if competitors:
            stats["competitors"] = {c["handle"]: competitor_stats(c["posts"], lang) for c in competitors}
        write_json_atomic(ctx.path("03_stats.json"), stats)

        imgs = _images(ctx, brief, posts, assets, competitors)
        observations, profile = run_visual(ctx, brief, imgs, palette) if imgs else ([], None)

        usable = [f for f in facts if f["usable_in_copy"] and f["status"] == "VERIFIED"]
        local_fonts = {**LOCAL_FONTS, **(brief.get("fonts") or {})}
        syn = call_llm(ctx, "analysis", "analysis.synthesis", {
            "brand_name": brief["brand_name"], "handle": brief["instagram_handle"], "post_count": brief["post_count"],
            "audience": brief.get("audience"), "goals": brief["goals"], "formats": brief["formats_allowed"],
            "must_avoid": brief.get("must_avoid", []), "stats_json": json.dumps(stats, ensure_ascii=False, indent=1),
            "posts": posts, "observations_json": json.dumps(
                [{k: v for k, v in o.items() if v not in (None, [], False)} for o in observations],
                ensure_ascii=False, indent=1),
            "facts": usable, "palette": palette[:20], "fonts": list(fonts.get("font_families", {})),
            "local_fonts": list(local_fonts), "sources": sources,
            "seeds": (brief["desk_research_notes"] if "desk_research_notes" in brief else LEGACY_NOTES)
            or "(the brief has no desk-research notes)",
            "dimensions": ", ".join(f"{k} {v}" for k, v in DIMENSIONS.items()),
            "competitors": [{"handle": c["handle"], "note": c.get("note", ""),
                             "posts": [{k: p[k] for k in ("id", "url", "caption")} for p in c["posts"]]}
                            for c in competitors],
        }, SynthesisOutput, key="main")
        comp_ids = {p["id"] for c in competitors for p in c["posts"]}

        valid = ({s["id"] for s in sources} | {f["id"] for f in facts} | {p["id"] for p in posts}
                 | {o["id"] for o in observations} | comp_ids)
        verified_ids = ({s["id"] for s in sources if s["status"] == "VERIFIED"}
                        | {f["id"] for f in facts if f["status"] == "VERIFIED"} | {p["id"] for p in posts} | comp_ids)
        findings: list[dict] = []
        for fd in syn.findings:
            if fd.dimension not in DIMENSIONS:
                ctx.manifest.warn(f"finding with unknown dimension {fd.dimension} dropped")
                continue
            ev = [e for e in fd.evidence if e in valid or (e.startswith("stats.") and e[6:].split(".")[0] in stats)]
            dropped = sorted(set(fd.evidence) - set(ev))
            findings.append({"id": f"A-{len(findings) + 1:03d}", "dimension": fd.dimension, "statement": fd.statement,
                             "evidence": ev, "status": _status(ev, verified_ids) if ev else "ASSUMPTION",
                             "confidence_note": fd.confidence_note + (f" (invalid evidence IDs removed: {dropped})"
                                                                      if dropped else "")})
        for dim, title in DIMENSIONS.items():
            if not any(f["dimension"] == dim for f in findings):
                none = ("No competitor evidence was provided (brief.competitors is empty)."
                        if dim == "DIM-12" and not competitors else f"No finding produced for {title}.")
                findings.append({"id": f"A-{len(findings) + 1:03d}", "dimension": dim,
                                 "statement": none, "evidence": [],
                                 "status": "UNAVAILABLE", "confidence_note": "added by code (S03 acceptance)"})

        logo = next((a["id"] for a in assets if a["kind"] == "logo"), None)
        tokens = build_tokens(ctx, syn, palette, logo, posts, local_fonts)
        asset_review = {}
        for o in observations:
            if o["image_type"] != "product_asset":
                continue
            r = {k: o.get(k) for k in ("asset_kind", "transparent_or_plain_background", "label_legible",
                                       "people_in_asset", "promo_or_gift_items", "claim_badges")}
            # usable in posts: clean product image, legible label, no gifts/promo, no claim badges, no people (D7)
            r["usable_in_posts"] = bool(r["label_legible"]) and r["asset_kind"] in ("packshot", "lifestyle") \
                and not r["promo_or_gift_items"] and not r["claim_badges"] and not r["people_in_asset"]
            asset_review[o["ref"]] = r
        analysis = {"schema": "analysis", "schema_version": "1.0.0", "summary": syn.summary, "findings": findings,
                    "visual_observations": observations, "profile": profile, "asset_review": asset_review,
                    "implications_for_plan": syn.implications_for_plan, "created_at": now_iso()}
        out = [ctx.path("03_analysis.json"), ctx.path("brand_tokens.json"), ctx.path("03_brand_analysis.md"),
               ctx.path("03_stats.json")]
        write_json_atomic(out[0], analysis)
        write_json_atomic(out[1], tokens)
        write_text_atomic(out[2], render_report(brief, findings, tokens, syn, sources, stats, profile))
    ctx.manifest.finish("analysis", out)
