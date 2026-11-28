"""Phase 6 — QA, fix loop, Gate B and delivery (S06)."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from statistics import mean

from recipe import gates
from recipe.context import RunContext
from recipe.llm import call_llm
from recipe.phases.production import load_shared, post_scope, produce_post
from recipe.qa import checks
from recipe.render.engine import Renderer
from recipe.schemas.qa import ReviewOutput
from recipe.settings import RULES_DIR
from recipe.util import now_iso, read_json, read_yaml, write_json_atomic, write_text_atomic

FORMAT_WORD = {"reel": "reel", "carousel": "karusel", "image": "slika"}


# ------------------------------------------------------------------ review (one vision call per post)
def review_images(post: dict, post_dir: Path, render: dict) -> list[Path]:
    if post["format"] != "reel":
        return [post_dir / f for f in render["files"]]
    frames = post_dir / "review_frames"
    frames.mkdir(exist_ok=True)
    out = [post_dir / "cover.png"]
    for sc in render["slides"]:
        t = sc.get("t", sc["start"] + min(1.0, sc["duration"] - 0.4))
        p = frames / f"scene{sc['scene']:02d}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(post_dir / "reel.mp4"),
                        "-frames:v", "1", "-q:v", "3", str(p)], check=True)
        out.append(p)
    return out


def run_review(ctx: RunContext, shared: dict, post: dict, key: str) -> ReviewOutput:
    post_dir = ctx.path("05_posts", post["id"])
    copy = read_json(post_dir / "copy.json")
    render = read_json(post_dir / "render.json")
    facts, _ = post_scope(shared, post)
    refs = {r for b in copy["caption"]["body"] for r in b["refs"]} | {r for s in copy["slides"] for r in s.get("refs", [])}
    images = review_images(post, post_dir, render)
    brand_name = read_json(ctx.path("01_brief.json"))["brand_name"]
    return call_llm(ctx, "qa", "qa.review", {
        "brand_name": brand_name, "post": post,
        "copy_json": json.dumps({k: copy[k] for k in ("caption", "slides", "alt_text")}, ensure_ascii=False, indent=1),
        "facts": [f for fid, f in facts.items() if fid in refs], "claims": shared["claims_list"],
        "images": [p.name for p in images],
    }, ReviewOutput, key=key, images=images)


def on_image(where: str) -> bool:
    """'slide2.body', 'scene03.items', 'render.2' are text on the image; 'caption.hook', 'alt_text' are not."""
    return where.strip().lower().startswith(("slide", "scene", "render"))


def review_results(post: dict, review: ReviewOutput, has_assets: bool, rmin: int, rmean: float) -> list[checks.CheckResult]:
    r = checks._r
    blockers = [f"{c.where}: {c.issue} ('{c.text[:60]}')" for c in review.claims if c.severity == "blocker"]
    majors = [f"{c.where}: {c.issue} ('{c.text[:60]}')" for c in review.claims if c.severity != "blocker"]
    # an error in on-image text counts as major: a human can fix a caption at Gate B, not the rendered text (D38)
    lang = [f"{x.where}: '{x.span}' → '{x.fix}' ({x.issue})" for x in review.language
            if x.severity == "major" or on_image(x.where)]
    lang_minor = [f"{x.where}: '{x.span}' → '{x.fix}' ({x.issue})" for x in review.language
                  if x.severity == "minor" and not on_image(x.where)]
    scores = review.rubric.model_dump()
    notes = scores.pop("notes")
    res = [r("QA-TRU-05", "blocker", not blockers, "unsupported effect/health statements", "copy", blockers),
           r("QA-TRU-05", "major", not majors, "other claim issues", "copy", majors),
           r("QA-LNG-03", "major", not lang, "proofreading", "copy", lang),
           r("QA-LNG-03", "minor", not lang_minor, "proofreading (minor)", "copy", lang_minor)]
    if has_assets:
        lab = review.label
        ok = lab.legible and not lab.overlapped_or_cropped and not lab.wrong_variant_or_label
        res.append(r("QA-AST-03", "blocker", ok, lab.note, "layout"))
    ok = min(scores.values()) >= rmin and mean(scores.values()) >= rmean
    res.append(r("QA-CRE-01", "major", ok, f"rubric {scores} mean {mean(scores.values()):.1f} — {notes}", "copy"))
    return res


# ------------------------------------------------------------------ all checks for one post
def check_post(ctx: RunContext, shared: dict, post: dict, key: str) -> tuple[list[checks.CheckResult], ReviewOutput]:
    post_dir = ctx.path("05_posts", post["id"])
    copy = read_json(post_dir / "copy.json")
    render = read_json(post_dir / "render.json")
    facts, _ = post_scope(shared, post)
    denylist = read_yaml(ctx.path("rules_snapshot", "claims_denylist.yaml"))
    lang = read_yaml(RULES_DIR / "croatian_language.yaml")
    assets_index = {a["id"]: a for a in shared["assets_all"]}
    res = checks.check_format(post, post_dir, copy, render, shared["tokens"], shared["max_tags"])
    res += checks.check_truth(post, copy, facts, shared["claims"], denylist, shared["required_statement"])
    res += checks.check_language(copy, render, lang, shared["tokens"]["voice"]["address_form"])
    res += checks.check_brand_assets(post, post_dir, ctx.run_dir, render, shared["tokens"], assets_index)
    review = run_review(ctx, shared, post, key)
    res += review_results(post, review, bool(render.get("assets_used")),
                          int(ctx.settings.get("qa", "rubric_min_each", default=3)),
                          float(ctx.settings.get("qa", "rubric_min_mean", default=4.0)))
    return res, review


def status_of(results: list[checks.CheckResult]) -> str:
    if any(not r.passed and r.severity == "blocker" for r in results):
        return "blocked"
    if any(not r.passed and r.severity == "major" for r in results):
        return "passed_with_majors"
    return "passed"


RETRY_CHECKS = ("QA-TRU", "QA-LNG", "QA-FMT", "QA-AST", "QA-BRD")


def worth_retry(results: list[checks.CheckResult]) -> bool:
    """D29: retry for blockers and concrete claim/language/format issues — not for a rubric score alone
    (a slightly-below-threshold score goes to the human at Gate B instead of another model round)."""
    return any(not r.passed and (r.severity == "blocker" or (r.severity == "major" and r.check.startswith(RETRY_CHECKS)))
               for r in results)


def score(results: list[checks.CheckResult], review: ReviewOutput) -> tuple:
    """Lower is better: fewer blockers, then higher rubric mean, then fewer majors."""
    rub = {k: v for k, v in review.rubric.model_dump().items() if k != "notes"}
    return (sum(1 for r in results if not r.passed and r.severity == "blocker"), -mean(rub.values()),
            sum(1 for r in results if not r.passed and r.severity == "major"))


def feedback_from(results: list[checks.CheckResult], review: ReviewOutput) -> list[str]:
    fb = []
    for r in results:
        if not r.passed and r.severity in ("blocker", "major"):
            items = r.details or [r.message]
            fb += [f"{r.check} ({r.severity}): {d}" for d in items]
    if review.top_improvement and review.top_improvement.lower() != "none":
        fb.append(f"Reviewer suggestion: {review.top_improvement}")
    return fb


# ------------------------------------------------------------------ report
def render_report(report: dict) -> str:
    lines = ["# QA report", "", f"_Generated {report['created_at']}_", "",
             "| Post | Status | Retries | Kept version | Rubric mean | Failed blocker / major / minor |",
             "|---|---|---|---|---|---|"]
    for p in report["posts"]:
        res = p["results"]
        nb = sum(1 for r in res if not r["passed"] and r["severity"] == "blocker")
        nm = sum(1 for r in res if not r["passed"] and r["severity"] == "major")
        nn = sum(1 for r in res if not r["passed"] and r["severity"] == "minor")
        lines.append(f"| {p['id']} | {p['status']} | {p['retries']} | {p.get('kept', 'original')} | "
                     f"{p['rubric_mean']:.1f} | {nb} / {nm} / {nn} |")
    for p in report["posts"]:
        lines += ["", f"## {p['id']} — {p['concept']}", "", "| Check | Severity | Result | Detail |", "|---|---|---|---|"]
        for r in p["results"]:
            detail = r["message"] + (": " + "; ".join(r["details"][:4]) if r["details"] and not r["passed"] else "")
            lines.append(f"| {r['check']} | {r['severity']} | {'✅' if r['passed'] else '❌'} | {detail.replace('|', '/')} |")
        lines += ["", f"**Reviewer's top improvement:** {p['top_improvement']}"]
    lines += ["", "Deferred checks (documented, not run in v1): QA-TRU-06 (folded into QA-TRU-05), QA-LNG-04, "
                  "QA-BRD-01, QA-BRD-03, QA-AST-04."]
    run = report["run"]
    lines += ["", "## Run", "", f"- LLM calls: {run['llm_calls']} · Σ API time: {run['api_seconds']:.0f} s · "
                                f"API-equivalent cost estimate: ${run['cost_usd']:.2f}",
              f"- Models: {', '.join(run['models'])}"]
    return "\n".join(lines) + "\n"


def run_summary(ctx: RunContext) -> dict:
    calls = [c for ph in ctx.manifest.data["phases"].values() for c in ph.get("llm_calls", [])]
    return {"llm_calls": len(calls), "api_seconds": sum((c.get("duration_api_ms") or 0) for c in calls) / 1000,
            "cost_usd": sum((c.get("cost_usd_estimate") or 0) for c in calls),
            "models": sorted({c.get("model_resolved") or "?" for c in calls})}


# ------------------------------------------------------------------ delivery
def build_delivery(ctx: RunContext, shared: dict, report: dict) -> list[Path]:
    brief = read_json(ctx.path("01_brief.json"))
    plan = shared["plan"]
    sources = read_json(ctx.path("02_sources", "index.json"))["sources"]
    out = ctx.path("delivery")
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()
    folders: dict[str, str] = {}
    status = {p["id"]: p for p in report["posts"]}
    readme = [f"# {brief['brand_name']} — tri objave (demo)", "",
              f"Instagram: https://www.instagram.com/{brief['instagram_handle']}/ · Run: `{ctx.run_dir.name}`", "",
              "**Start here:** open `index.html` in a browser — the three posts in a phone frame, captions, QA, "
              "sources" + (", a profile preview" if brief.get("instagram_grid")
                           and (ctx.run_dir / brief["instagram_grid"]).exists() else "")
              + " and how the recipe improved over its development runs.", ""]
    files: list[Path] = []
    for i, post in enumerate(plan["posts"], 1):
        src = ctx.path("05_posts", post["id"])
        folder = out / f"objava_{i}_{FORMAT_WORD[post['format']]}"
        folder.mkdir()
        folders[post["id"]] = folder.name
        render = read_json(src / "render.json")
        for f in render["files"] + ["caption.txt"]:
            shutil.copy2(src / f, folder / f)
            files.append(folder / f)
        copy = read_json(src / "copy.json")
        readme += [f"## Objava {i} — {post['concept_title_hr']}", "",
                   f"- **Format:** {post['format']} · **Cilj (goal):** {post['goal']} · **KPI:** {post['primary_kpi']}",
                   f"- **Concept:** {post['concept_summary']}",
                   "- **Why it fits the brand:** " + " ".join(f"{r['reason']} ({', '.join(r['evidence'])})."
                                                             for r in post["rationale"]),
                   f"- **Files:** {', '.join(render['files'])}, caption.txt",
                   f"- **QA:** {status[post['id']]['status']}, rubric mean {status[post['id']]['rubric_mean']:.1f}",
                   f"- **Alt text:** {copy['alt_text']}"]
        if post["format"] == "reel":
            readme.append("- **Audio:** designed for sound-off viewing (all information is on screen); add in-app "
                          "music when publishing — music licensing is out of scope.")
        readme += ["", "```", (src / "caption.txt").read_text(encoding="utf-8").strip(), "```", ""]
    write_text_atomic(out / "README.md", "\n".join(readme))
    src_lines = ["# Sources", "", f"- Instagram profile: https://www.instagram.com/{brief['instagram_handle']}/ "
                 "(evidence = human-provided screenshots and caption copies; Instagram is never fetched automatically)", ""]
    src_lines += [f"- {s['id']} · {s['type']} · {s.get('url') or s.get('raw_path')} · {s['fetched_at']} · {s['status']}"
                  + (f" · {s['note']}" if s.get("note") else "") for s in sources]
    write_text_atomic(out / "sources.md", "\n".join(src_lines) + "\n")
    write_text_atomic(out / "inputs.md", "# Inputs needed to repeat\n\n- `inputs/" + brief["brand_slug"] +
                      "/brief.yaml` (brief answers)\n- `inputs/" + brief["brand_slug"] +
                      "/instagram/` (screenshots + posts.yaml with URLs and captions: pasted = VERIFIED, transcribed = ASSUMPTION)\n"
                      "- `rules/` (claims allow/denylist — Croatian claim wording is entered from EUR-Lex by a human; until then claims stay unused — and language rules)\n\n## Brief\n\n```json\n"
                      + json.dumps(brief, ensure_ascii=False, indent=2) + "\n```\n")
    shutil.copy2(ctx.path("06_qa_report.md"), out / "qa_summary.md")
    run = run_summary(ctx)
    write_text_atomic(out / "run_summary.md", "# Run summary\n\n```json\n" + json.dumps(
        {"run": run, "gates": ctx.manifest.data["gates"], "human_actions": ctx.manifest.data["human_actions"],
         "providers": ctx.manifest.data["providers"], "environment": ctx.manifest.data["environment"]},
        ensure_ascii=False, indent=2) + "\n```\n")
    from recipe.viewer import build_viewer

    viewer = build_viewer(ctx.run_dir, out, folders)
    return files + [viewer] + [out / n for n in ("README.md", "sources.md", "inputs.md", "qa_summary.md", "run_summary.md")]


def _recheck_edited_captions(ctx: RunContext) -> None:
    """Gate B caption edits are re-checked with the code rules before delivery (R-27)."""
    denylist = read_yaml(ctx.path("rules_snapshot", "claims_denylist.yaml"))
    lang = read_yaml(RULES_DIR / "croatian_language.yaml")
    for e in ctx.manifest.data["gates"]["B_posts"].get("edits", []):
        text = ctx.path("05_posts", e["post"], "caption.txt").read_text(encoding="utf-8")
        t = checks.mask(text, denylist["product_name_allowlist"] + lang["brand_terms"])
        hits = [m.group(0) for rule in denylist["rules"] if not rule.get("allowed_if_post_has_hc")
                for pat in rule["patterns"] for m in re.finditer(pat, t, flags=re.I)]
        hits += [m.group(0) for rule in lang["vocabulary"] if rule["tier"] == "deny"
                 for m in re.finditer(rule["pattern"], t, flags=re.I)]
        if hits:
            raise gates.GateError(f"Edited caption of {e['post']} breaks the rules: {sorted(set(hits))}")


# ------------------------------------------------------------------ run
def run(ctx: RunContext) -> None:
    from recipe.pipeline import WaitingAtGate

    report_path = ctx.path("06_qa_report.json")
    phase = ctx.manifest.phase("qa")
    shared = load_shared(ctx)
    if phase.get("status") != "waiting_gate" or not report_path.exists():
        with ctx.manifest.running("qa", inputs=[ctx.path("04_plan.approved.json")]):
            posts_report = []
            renderer = None
            try:
                for post in shared["plan"]["posts"]:
                    results, review = check_post(ctx, shared, post, key=post["id"])
                    retries, kept = 0, "original"
                    max_retries = int(ctx.settings.get("qa", "fix_retries_per_post", default=1))
                    post_dir = ctx.path("05_posts", post["id"])
                    while worth_retry(results) and retries < max_retries:
                        retries += 1
                        renderer = renderer or Renderer()
                        backup = post_dir.with_name(f"{post['id']}.attempt{retries - 1}")
                        shutil.rmtree(backup, ignore_errors=True)
                        shutil.copytree(post_dir, backup)
                        produce_post(ctx, shared, post, renderer, feedback=feedback_from(results, review),
                                     key_suffix=f"_qa{retries}")
                        new_results, new_review = check_post(ctx, shared, post, key=f"{post['id']}_retry{retries}")
                        if score(new_results, new_review) <= score(results, review):
                            results, review, kept = new_results, new_review, f"retry{retries}"
                        else:  # D29: never deliver a worse version — restore the previous attempt
                            shutil.rmtree(post_dir)
                            shutil.copytree(backup, post_dir)
                            ctx.manifest.warn(f"{post['id']}: retry {retries} scored worse — kept the previous version")
                        shutil.rmtree(backup, ignore_errors=True)
                    scores = review.rubric.model_dump()
                    scores.pop("notes")
                    posts_report.append({"id": post["id"], "concept": post["concept_title_hr"],
                                         "status": status_of(results), "retries": retries, "kept": kept,
                                         "rubric": review.rubric.model_dump(), "rubric_mean": mean(scores.values()),
                                         "top_improvement": review.top_improvement,
                                         "results": [r.to_dict() for r in results]})
            finally:
                if renderer:
                    renderer.close()
            report = {"schema": "qa_report", "schema_version": "1.0.0", "created_at": now_iso(),
                      "posts": posts_report, "run": run_summary(ctx)}
            write_json_atomic(report_path, report)
            write_text_atomic(ctx.path("06_qa_report.md"), render_report(report))
        ctx.manifest.data["phases"]["qa"]["status"] = "waiting_gate"
        ctx.manifest.save()
    report = read_json(report_path)
    blocked = any(p["status"] == "blocked" for p in report["posts"])
    if not gates.ensure_gate_b(ctx, blocked):
        raise WaitingAtGate("B_posts", f"review {ctx.run_dir.name}/06_qa_report.md and the posts in 05_posts/")
    _recheck_edited_captions(ctx)
    outputs = build_delivery(ctx, shared, report)
    ctx.manifest.finish("qa", [report_path, ctx.path("06_qa_report.md")] + outputs)
