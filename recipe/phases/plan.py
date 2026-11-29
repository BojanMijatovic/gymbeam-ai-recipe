"""Phase 4 — Content plan (S04). Gate A is handled by recipe.gates before production starts."""

from __future__ import annotations

from collections import Counter
from collections.abc import Set

from recipe.context import RunContext
from recipe.llm import call_llm
from recipe.phases.production import language_issues
from recipe.schemas.plan import PlanOutput
from recipe.schemas.production import CATALOG
from recipe.settings import run_rules
from recipe.util import now_iso, read_json, read_yaml, write_json_atomic, write_text_atomic


def _dominant_format(stats: dict) -> str | None:
    fmt = stats.get("format_from_url") or {}
    total = sum(fmt.values())
    if not total:
        return None
    name, n = max(fmt.items(), key=lambda kv: kv[1])
    return "reel" if name == "reel" and n / total > 0.5 else None


def check_plan(plan: PlanOutput, brief: dict, facts: dict, claims: dict, findings: set[str],
               usable_assets: dict, dominant: str | None, competition: Set[str] = frozenset(),
               lang: dict | None = None) -> list[str]:
    """Code checks 1–8 of S04 §1. Returns human-readable violations."""
    v: list[str] = []
    posts = plan.posts
    goals = [p.goal for p in posts]
    if len(posts) != brief["post_count"]:
        v.append(f"expected {brief['post_count']} posts, got {len(posts)}")
    if brief["post_count"] == len(brief["goals"]) and sorted(goals) != sorted(brief["goals"]):
        v.append(f"goals must be exactly {brief['goals']} (one each), got {goals}")
    for i, p in enumerate(posts, 1):
        tag = f"P{i}"
        if p.format not in brief["formats_allowed"]:
            v.append(f"{tag}: format {p.format} not allowed")
        if p.product not in {x['slug'] for x in brief['products']}:
            v.append(f"{tag}: product {p.product} not in brief")
        for m in p.key_messages:
            if not m.refs:
                v.append(f"{tag}: key message without refs: {m.text_en!r}")
            for r in m.refs:
                if r.startswith("F-"):
                    f = facts.get(r)
                    if not f or f["status"] != "VERIFIED" or not f["usable_in_copy"]:
                        v.append(f"{tag}: {r} is not a verified fact usable in copy")
                    elif f["subject"] != p.product:
                        v.append(f"{tag}: {r} belongs to {f['subject']}, not {p.product}")
                elif r.startswith("HC-"):
                    c = claims.get(r)
                    if not c:
                        v.append(f"{tag}: unknown claim {r}")
                    elif c.get("excluded_reason"):
                        v.append(f"{tag}: {r} is excluded ({c['excluded_reason']})")
                    elif p.format == "reel" and m.placement != "caption":
                        v.append(f"{tag}: {r} in a reel must be placed in the caption (D18)")
                else:
                    v.append(f"{tag}: unknown ref {r}")
        for rs in p.rationale:
            bad = [e for e in rs.evidence if e.startswith("A-") and e not in findings]
            if bad or not any(e.startswith("A-") for e in rs.evidence):
                v.append(f"{tag}: rationale must cite existing A-… findings ({rs.reason!r})")
        if competition and not any(e in competition for rs in p.rationale for e in rs.evidence):
            # D41: with competitor evidence, every post says how it differs (cites a DIM-12 finding)
            v.append(f"{tag}: rationale must cite a competition finding ({', '.join(sorted(competition))}) "
                     "and say how the post differs from the competitors")
        for a in p.assets:
            ua = usable_assets.get(a)
            if not ua:
                v.append(f"{tag}: asset {a} is not marked usable in posts")
            elif ua["product"] != p.product:
                v.append(f"{tag}: asset {a} shows {ua['product']}, not {p.product}")
        if p.format == "reel" and not (p.format_spec.scenes and p.format_spec.duration_s):
            v.append(f"{tag}: reel needs scenes and duration_s")
        if p.format == "reel":
            on_screen = [m for m in p.key_messages if m.placement in ("on_screen", "both")]
            if len(on_screen) > 3:  # D31/D42: a 12–15 s reel fits at most three readable on-screen messages
                v.append(f"{tag}: reel has {len(on_screen)} on-screen messages (max 3; move the rest to the caption)")
        if p.format == "carousel" and not p.format_spec.slides:
            v.append(f"{tag}: carousel needs slides")
    if dominant and dominant not in [p.format for p in posts]:
        v.append(f"dominant profile format {dominant} not used by any post")
    per_product = Counter(p.product for p in posts)
    if any(n > 2 for n in per_product.values()):
        v.append(f"more than two posts feature the same product: {dict(per_product)}")
    if len({p.concept_title_hr.lower() for p in posts}) < len(posts):
        v.append("posts must have different concepts")
    # the Croatian language list on the plan's Croatian text, so a known error never reaches Gate A (L-20261128-1941-05)
    for i, p in enumerate(posts, 1):
        texts = {"caption": {"hook": p.concept_title_hr, "cta": p.cta_hr, "body": [
                    {"text": p.alternative.concept_title_hr, "refs": [], "kind": "mood"}]}, "slides": []}
        v += [f"P{i}: {x.replace('caption.hook', 'concept_title_hr').replace('caption.cta', 'cta_hr').replace('caption.body[0]', 'alternative.concept_title_hr')}"
              for x in language_issues(texts, lang)]
    return v


def render_plan_md(plan: dict, violations: list[str], note: str | None = None) -> str:
    lines = ["# Content plan", "", f"_{note or 'Generated ' + plan['created_at'] + ' — review at Gate A.'}_", ""]
    if violations:
        lines += ["> ⚠️ Open plan-check findings (fix at Gate A or re-run):", ""] + [f"> - {x}" for x in violations] + [""]
    lines += ["| Post | Goal | Format | Product | Concept |", "|---|---|---|---|---|"]
    for p in plan["posts"]:
        lines.append(f"| {p['id']} | {p['goal']} | {p['format']} | {p['product']} | {p['concept_title_hr']} — {p['concept_title_en']} |")
    for p in plan["posts"]:
        fs = p["format_spec"]
        spec = ", ".join(f"{k}={v}" for k, v in fs.items() if v)
        lines += ["", f"## {p['id']} — {p['concept_title_hr']}", "",
                  f"**Goal:** {p['goal']} (KPI: {p['primary_kpi']}) · **Format:** {p['format']} ({spec}) · **Product:** {p['product']}",
                  "", p["concept_summary"], "", "**Key messages**", ""]
        lines += [f"- {m['text_en']} — refs {', '.join(m['refs'])} — _{m['placement']}_" for m in p["key_messages"]]
        lines += ["", "**Why this fits the brand**", ""]
        lines += [f"- {r['reason']} ({', '.join(r['evidence'])})" for r in p["rationale"]]
        lines += ["", f"**Visual direction:** {p['visual_direction']}", f"**Assets:** {', '.join(p['assets'])}",
                  f"**CTA:** {p['cta_hr']}", f"**Risks:** {'; '.join(p['risks'])}",
                  f"**Alternative:** {p['alternative']['concept_title_hr']} — {p['alternative']['concept_summary']} "
                  f"_(not primary: {p['alternative']['why_not_primary']})_"]
    return "\n".join(lines) + "\n"


def run(ctx: RunContext) -> None:
    inputs = [ctx.path(p) for p in ("01_brief.json", "03_analysis.json", "brand_tokens.json", "facts.json",
                                    "03_stats.json", "assets/index.json")]
    with ctx.manifest.running("plan", inputs=inputs):
        brief, analysis, tokens = (read_json(p) for p in inputs[:3])
        facts_all = read_json(inputs[3])["facts"]
        stats = read_json(inputs[4])
        assets = read_json(inputs[5])["assets"]
        claims_doc = read_yaml(ctx.path("rules_snapshot", "claims_allowlist.yaml"))
        claims = {c["id"]: c for c in claims_doc["claims"]}
        facts = {f["id"]: f for f in facts_all}
        usable_facts = [f for f in facts_all if f["usable_in_copy"] and f["status"] == "VERIFIED"]
        review = analysis.get("asset_review", {})
        usable_assets = {a["id"]: {**a, "note": f"{a['kind']}, {a['width']}×{a['height']}"}
                         for a in assets if review.get(a["id"], {}).get("usable_in_posts")}
        dominant = _dominant_format(stats)
        variables = {
            "brand_name": brief["brand_name"], "handle": brief["instagram_handle"], "post_count": brief["post_count"],
            "goals": brief["goals"], "formats": brief["formats_allowed"], "products": brief["products"],
            "audience": brief.get("audience"), "must_avoid": brief.get("must_avoid", []),
            "must_include": brief.get("must_include", []), "inspirations": brief.get("inspirations", []),
            "findings": analysis["findings"],
            "implications": analysis.get("implications_for_plan", []), "dominant_format": dominant,
            "facts": usable_facts, "claims": list(claims.values()), "assets": list(usable_assets.values()),
            "tokens": tokens,
            # the layouts the templates can render, so the visual direction promises nothing production cannot make
            "layouts": {fmt: [(name, t["layout"]) for name, t in CATALOG.items() if fmt in t["formats"]]
                        for fmt in brief["formats_allowed"] if fmt in ("image", "carousel", "reel")},
        }
        finding_ids = {f["id"] for f in analysis["findings"]}
        # D41 rule 13 only when the brief names competitors: without evidence the synthesis still writes a DIM-12
        # "no competitor evidence" finding, and requiring it made every post repeat that paragraph (third review)
        competition = {f["id"] for f in analysis["findings"]
                       if f["dimension"] == "DIM-12" and f["status"] != "UNAVAILABLE"} if brief.get("competitors") else set()
        plan = call_llm(ctx, "plan", "plan.generate", variables, PlanOutput, key="main")
        lang = read_yaml(run_rules(ctx.run_dir, "croatian_language.yaml"))
        violations = check_plan(plan, brief, facts, claims, finding_ids, usable_assets, dominant, competition, lang)
        if violations:  # one repair round with the violations fed back (S04)
            variables_fix = dict(variables)
            ctx.manifest.warn(f"plan check: {len(violations)} issue(s) → one repair round")
            variables_fix["must_include"] = [*variables["must_include"],
                                             "Fix these plan-check findings: " + " | ".join(violations)]
            plan = call_llm(ctx, "plan", "plan.generate", variables_fix, PlanOutput, key="main_repair")
            violations = check_plan(plan, brief, facts, claims, finding_ids, usable_assets, dominant, competition, lang)
        data = {"schema": "plan", "schema_version": "1.0.0", "created_at": now_iso(),
                "posts": [{"id": f"P{i}", **p.model_dump()} for i, p in enumerate(plan.posts, 1)],
                "coverage": {"goals": {p.goal: f"P{i}" for i, p in enumerate(plan.posts, 1)}},
                "check_violations": violations}
        out = [ctx.path("04_plan.json"), ctx.path("04_plan.md")]
        write_json_atomic(out[0], data)
        write_text_atomic(out[1], render_plan_md(data, violations))
        for x in violations:
            ctx.manifest.warn(f"plan check: {x}")
    ctx.manifest.finish("plan", out)
