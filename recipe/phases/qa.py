"""Phase 6 — QA, fix loop, Gate B and delivery (S06)."""

from __future__ import annotations

import difflib
import json
import re
import shutil
import subprocess
from collections import Counter
from datetime import UTC, date
from pathlib import Path
from statistics import mean

from PIL import Image, ImageDraw, ImageFont

from recipe import gates
from recipe.context import RunContext
from recipe.llm import call_llm
from recipe.phases.production import (
    check_copy,
    final_title,
    load_shared,
    post_scope,
    produce_post,
    render_post,
    set_scene_durations,
)
from recipe.qa import checks
from recipe.render.engine import Renderer
from recipe.schemas.production import CATALOG, CopyOutput
from recipe.schemas.qa import ReviewOutput
from recipe.settings import TEMPLATES_DIR, run_rules
from recipe.textnorm import normalise
from recipe.util import dump_json, now_iso, read_json, read_yaml, sha256_text, write_json_atomic, write_text_atomic

FORMAT_WORD = {"reel": "reel", "carousel": "karusel", "image": "slika"}


def language_rules(ctx: RunContext) -> dict:
    """The Croatian language rules this run was checked with (snapshotted in research since D42)."""
    return read_yaml(run_rules(ctx.run_dir, "croatian_language.yaml"))


# ------------------------------------------------------------------ review (one vision call per post)
def review_images(post: dict, post_dir: Path, render: dict) -> list[Path]:
    if post["format"] != "reel":
        return [post_dir / f for f in render["files"]]
    frames = post_dir / "review_frames"
    frames.mkdir(exist_ok=True)
    out = [post_dir / "cover.png"]
    for sc in render["slides"]:
        t = sc.get("t", sc["start"] + min(1.3, sc["duration"] - 0.35))
        p = frames / f"scene{sc['scene']:02d}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(post_dir / "reel.mp4"),
                        "-frames:v", "1", "-q:v", "3", str(p)], check=True)
        out.append(p)
    return out


def feed_references(ctx: RunContext, n: int = 4) -> list[Path]:
    """D42: the brand's own feed for the brand-fit score, which the reviewer used to judge blind (4 of 5 for every
    post): the profile grid plus the posts the author chose as inspiration (else the newest screenshots)."""
    brief = read_json(ctx.path("01_brief.json"))
    out: list[Path] = []
    if brief.get("instagram_grid") and ctx.path(brief["instagram_grid"]).exists():
        out.append(ctx.path(brief["instagram_grid"]))
    ig = ctx.path("instagram_posts.json")
    posts = read_json(ig)["posts"] if ig.exists() else []
    chosen = {(i.get("ref") if isinstance(i, dict) else i) for i in brief.get("inspirations") or []}
    picked = [p for p in posts if p.get("url") in chosen] or posts
    out += [ctx.path(p["screenshot"]) for p in picked if p.get("screenshot") and ctx.path(p["screenshot"]).exists()]
    return out[:n]


def delivered_caption(post_dir: Path) -> str | None:
    """The caption a person edited at Gate B, when it differs from the AI's (caption.ai.txt keeps the AI's)."""
    now, ai = post_dir / "caption.txt", post_dir / "caption.ai.txt"
    if now.exists() and ai.exists():
        text = now.read_text(encoding="utf-8").strip()
        if text != ai.read_text(encoding="utf-8").strip():
            return text
    return None


def review_inputs(copy: dict, facts: dict, edited: str | None) -> tuple[dict, list[dict]]:
    """The copy and facts the AI reviewer sees. After a Gate B caption edit it reviews the caption as it will be
    published; that text carries no fact references, so it is checked against every fact in the post's scope (D56).
    Without an edit: the AI's structured caption and the facts its slides and caption reference."""
    shown = {k: copy[k] for k in ("caption", "slides", "alt_text")}
    if edited is not None:
        shown["caption"] = {"text": edited}
        return shown, list(facts.values())
    refs = {r for b in copy["caption"]["body"] for r in b["refs"]} | {r for s in copy["slides"] for r in s.get("refs", [])}
    return shown, [f for fid, f in facts.items() if fid in refs]


def run_review(ctx: RunContext, shared: dict, post: dict, key: str) -> ReviewOutput:
    post_dir = ctx.path("05_posts", post["id"])
    copy = read_json(post_dir / "copy.json")
    render = read_json(post_dir / "render.json")
    facts, _ = post_scope(shared, post)
    shown, review_facts = review_inputs(copy, facts, delivered_caption(post_dir))
    images = review_images(post, post_dir, render)
    feed = feed_references(ctx)
    brief = read_json(ctx.path("01_brief.json"))
    return call_llm(ctx, "qa", "qa.review", {
        "brand_name": brief["brand_name"], "post": post,
        "copy_json": json.dumps(shown, ensure_ascii=False, indent=1),
        "facts": review_facts, "claims": shared["claims_list"],
        "images": [p.name for p in images], "feed": [p.name for p in feed],
        "must_avoid": brief.get("must_avoid") or [],
    }, ReviewOutput, key=key, images=images + feed)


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
    lang = language_rules(ctx)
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
        if not r.passed and (r.severity in ("blocker", "major") or r.check == "QA-LNG-01"):
            items = r.details or [r.message]
            fb += [f"{r.check} ({r.severity}): {d}" for d in items]
    if review.top_improvement and review.top_improvement.lower() != "none":
        fb.append(f"Reviewer suggestion: {review.top_improvement}")
    return fb


# ------------------------------------------------------------------ report
def render_report(report: dict) -> str:
    updated = f" · updated {report['updated_at']}" if report.get("updated_at") else ""
    lines = ["# QA report", "", f"_Generated {report['created_at']}{updated}_", "",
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
    if report.get("gate_b_edits"):
        lines += ["", "## Gate B edits (human)", ""]
        reviewed = {p["id"]: p.get("caption_reviewed") for p in report["posts"]}
        for e in report["gate_b_edits"]:
            what = ("text on the images — re-rendered; code checks and the AI review above were repeated"
                    if e.get("kind") == "slides" else
                    "re-rendered with the current templates, text unchanged; code checks and the AI review above "
                    "were repeated" if e.get("kind") == "rerender" else
                    "caption — the code rules were re-checked, and the AI review above read this caption (D56)"
                    if reviewed.get(e["post"]) else
                    "caption — the code rules were re-checked; AI findings above about the caption predate this edit")
            lines.append(f"- {e['post']}: {what} (`{e['diff']}`)")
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
def publishing_calendar(posts: list[dict], slots: dict[str, dict], folders: dict[str, str], start: date,
                        tz: str = "Europe/Zagreb", titles: dict[str, str] | None = None) -> str:
    """D48: the suggested slots as an iCalendar file a social team can import, day 1 = `start`. Times are converted to
    UTC (no VTIMEZONE needed); each event says which folder to post from and what to check before publishing."""
    from datetime import datetime, timedelta
    from zoneinfo import ZoneInfo

    def esc(text: str) -> str:   # RFC 5545 text escaping
        return text.replace("\\", "\\\\").replace(";", r"\;").replace(",", r"\,").replace("\n", r"\n")

    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//gymbeam-ai-recipe//publishing slots//HR", "CALSCALE:GREGORIAN"]
    for i, post in enumerate(posts, 1):
        sl = slots.get(post["id"])
        if not sl:
            continue
        hh, mm = (int(x) for x in sl["time"].split(":"))
        day = start + timedelta(days=sl["day"] - 1)
        begin = datetime(day.year, day.month, day.day, hh, mm, tzinfo=ZoneInfo(tz)).astimezone(UTC)
        checks = ["Opis: caption.txt", "Alt tekst: Napredne postavke → Pristupačnost"]
        if post["format"] == "reel":
            checks.append("Glazba: dodajte je u aplikaciji (licencu daje Instagram)")
        if post["goal"] == "comments":
            checks.append("Prvi sat: odgovorite na prve komentare")
        summary = f"Objava {i} ({FORMAT_WORD[post['format']]}): {(titles or {}).get(post['id'], post['concept_title_hr'])}"
        description = "\n".join([f"Mapa: {folders[post['id']]}", *checks, f"Termin: {sl['basis']}"])
        lines += ["BEGIN:VEVENT", f"UID:{post['id']}-{start:%Y%m%d}@gymbeam-ai-recipe", f"DTSTAMP:{stamp}",
                  f"DTSTART:{begin:%Y%m%dT%H%M%SZ}", f"DTEND:{begin + timedelta(minutes=15):%Y%m%dT%H%M%SZ}",
                  f"SUMMARY:{esc(summary)}", f"DESCRIPTION:{esc(description)}", "END:VEVENT"]
    def fold(line: str) -> str:   # RFC 5545: lines over 75 octets continue on the next line after one space
        out: list[str] = []
        cur = ""
        for ch in line:
            if len((cur + ch).encode("utf-8")) > (75 if not out else 74):
                out.append(cur)
                cur = ""
            cur += ch
        return "\r\n ".join([*out, cur])

    return "\r\n".join(fold(ln) for ln in [*lines, "END:VCALENDAR"]) + "\r\n"


def suggested_slots(posts: list[dict], times: dict | None) -> dict[str, dict]:
    """D43: a publishing slot per post that follows the brand's own schedule (decoded from its links), one post a day
    in the order 3, 2, 1, so that post 1 ends up first in the grid. It follows the brand's habit; which slot performs
    best is not measured (that needs Instagram Insights)."""
    if not times:
        return {}
    overall = Counter(times["reel_hours"]) + Counter(times["post_hours"])
    out = {}
    for day, post in enumerate(reversed(posts), 1):
        reel = post["format"] == "reel"
        own = (times["reel_hours"] if reel else times["post_hours"]) or dict(overall)
        top = max(own.values())
        hour = max((h for h, n in own.items() if n == top), key=lambda h: overall[h])   # a tie goes to the main slot
        basis = (f"{own[hour]} od {sum(own.values())} {'reelova' if reel else 'objava u feedu'} brenda u {hour}"
                 if own[hour] > 1 else f"glavni termin brenda: {overall[hour]} od {times['posts']} objava u {hour}")
        out[post["id"]] = {"day": day, "time": hour, "basis": basis}
    return out


def posts_overview(rows: list[tuple[str, list[Path]]], dest: Path, height: int = 360) -> Path:
    """Every slide and reel scene in one image, a row per post: the delivery at a glance (the README shows it)."""
    gap, pad, label_h = 12, 24, 44
    font = ImageFont.truetype(str(TEMPLATES_DIR / "fonts" / "Inter-Variable.ttf"), 26)
    scaled: list[tuple[str, list[Image.Image]]] = []
    for label, paths in rows:
        ims = []
        for path in paths:
            with Image.open(path) as im:
                rgb = im.convert("RGB")
            ims.append(rgb.resize((round(rgb.width * height / rgb.height), height), Image.Resampling.LANCZOS))
        scaled.append((label, ims))
    width = max(sum(i.width for i in ims) + gap * (len(ims) - 1) for _, ims in scaled) + 2 * pad
    sheet = Image.new("RGB", (width, pad + len(scaled) * (label_h + height + pad)), "white")
    draw = ImageDraw.Draw(sheet)
    y = pad
    for label, ims in scaled:
        draw.text((pad, y), label, fill="#222222", font=font)
        x, y = pad, y + label_h
        for thumb in ims:
            sheet.paste(thumb, (x, y))
            x += thumb.width + gap
        y += height + pad
    sheet.save(dest, "JPEG", quality=82, optimize=True)
    return dest


def build_delivery(ctx: RunContext, shared: dict, report: dict) -> list[Path]:
    brief = read_json(ctx.path("01_brief.json"))
    plan = shared["plan"]
    sources = read_json(ctx.path("02_sources", "index.json"))["sources"]
    out = ctx.path("delivery")
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()
    folders: dict[str, str] = {}
    status = {p["id"]: p for p in report["posts"]}
    dim12 = {f["id"] for f in read_json(ctx.path("03_analysis.json"))["findings"] if f["dimension"] == "DIM-12"}

    def informative(r: dict) -> bool:
        return bool(brief.get("competitors")) or not set(r["evidence"]) <= dim12

    stats_path = ctx.path("03_stats.json")
    slots = suggested_slots(plan["posts"], read_json(stats_path).get("posting_times") if stats_path.exists() else None)
    readme = [f"# {brief['brand_name']} — tri objave (demo)", "",
              f"Instagram: https://www.instagram.com/{brief['instagram_handle']}/ · Run: `{ctx.run_dir.name}`", "",
              "**Start here:** open `index.html` in a browser — the three posts in a phone frame, captions, QA, "
              "sources" + (", a profile preview" if brief.get("instagram_grid")
                           and (ctx.run_dir / brief["instagram_grid"]).exists() else "")
              + " and how the recipe improved over its development runs. At a glance: `pregled_objava.jpg` "
                "(every slide and reel scene).",
              "", "The plan as approved at Gate A (concepts and rationale, written before the posts were made): "
                  "`pages/plan.html`.", ""]
    if slots:
        readme += ["**Publishing:** import `raspored_objava.ics` into a calendar (the three suggested slots, post 3 first "
                   "so post 1 leads the grid). Before each post: paste `caption.txt`, add the alt text (Advanced "
                   "settings → Accessibility), add in-app music to the reel, and on the comments post reply to the "
                   "first comments.", ""]
    files: list[Path] = []
    overview: list[tuple[str, list[Path]]] = []
    titles: dict[str, str] = {}
    for i, post in enumerate(plan["posts"], 1):
        src = ctx.path("05_posts", post["id"])
        folder = out / f"objava_{i}_{FORMAT_WORD[post['format']]}"
        folder.mkdir()
        folders[post["id"]] = folder.name
        render = read_json(src / "render.json")
        for f in render["files"] + ["caption.txt"]:
            shutil.copy2(src / f, folder / f)
            files.append(folder / f)
        overview.append((f"Objava {i} · {FORMAT_WORD[post['format']]}", review_images(post, src, render)))
        copy = read_json(src / "copy.json")
        titles[post["id"]] = final_title(copy)
        readme += [f"## Objava {i} — {titles[post['id']]}", "",
                   f"- **Format:** {post['format']} · **Cilj (goal):** {post['goal']} · **KPI:** {post['primary_kpi']}",
                   # the author's justification describes the finished post; the plan's concept and rationale were
                   # written before production and partly no longer match it, so they stay on the plan page (D47)
                   (f"- **Why this post:** {(src / 'justification.md').read_text(encoding='utf-8').strip()}"
                    if (src / "justification.md").exists() else
                    "- **Why it fits the brand (approved plan):** " + " ".join(
                        f"{r['reason']} ({', '.join(r['evidence'])})." for r in post["rationale"] if informative(r))),
                   f"- **Files:** {', '.join(render['files'])}, caption.txt",
                   f"- **QA:** {status[post['id']]['status']}, rubric mean {status[post['id']]['rubric_mean']:.1f}",
                   f"- **Alt text:** {copy['alt_text']}"]
        if post["id"] in slots:
            sl = slots[post["id"]]
            readme.append(f"- **Predloženi termin:** dan {sl['day']}, {sl['time']} ({sl['basis']}; vrijeme objava "
                          "dekodirano iz linkova; koji termin donosi najviše, nije izmjereno)")
        if post["format"] == "reel":
            readme.append("- **Audio:** designed for sound-off viewing (all information is on screen); add in-app "
                          "music when publishing — music licensing is out of scope.")
        readme += ["", "```", (src / "caption.txt").read_text(encoding="utf-8").strip(), "```", ""]
    write_text_atomic(out / "README.md", "\n".join(readme))
    if slots:   # D48: the slots as a calendar file, day 1 = tomorrow
        from datetime import date, timedelta
        write_text_atomic(out / "raspored_objava.ics",
                          publishing_calendar(plan["posts"], slots, folders, date.today() + timedelta(days=1),
                                              titles=titles))
        files.append(out / "raspored_objava.ics")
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

    viewer = build_viewer(ctx.run_dir, out, folders, slots)
    files.append(posts_overview(overview, out / "pregled_objava.jpg"))
    return files + [viewer] + [out / n for n in ("README.md", "sources.md", "inputs.md", "qa_summary.md", "run_summary.md")]


def _recheck_edited_captions(ctx: RunContext) -> None:
    """Gate B caption edits are re-checked with the code rules before delivery (R-27)."""
    denylist = read_yaml(ctx.path("rules_snapshot", "claims_denylist.yaml"))
    lang = language_rules(ctx)
    for e in ctx.manifest.data["gates"]["B_posts"].get("edits", []):
        text = ctx.path("05_posts", e["post"], "caption.txt").read_text(encoding="utf-8")
        t = checks.mask(text, denylist["product_name_allowlist"] + lang["brand_terms"])
        hits = [m.group(0) for rule in denylist["rules"] if not rule.get("allowed_if_post_has_hc")
                for pat in rule["patterns"] for m in re.finditer(pat, t, flags=re.I)]
        hits += [m.group(0) for rule in lang["vocabulary"] if rule["tier"] == "deny"
                 for m in re.finditer(rule["pattern"], t, flags=re.I)]
        if hits:
            raise gates.GateError(f"Edited caption of {e['post']} breaks the rules: {sorted(set(hits))}")


# ------------------------------------------------------------------ Gate B: on-image text edits (D40)
def editable_slides(copy: CopyOutput, post_id: str) -> dict:
    """The text a human may change on the images: every template slot of every slide, plus the alt text."""
    return {"post": post_id,
            "note": "Change only the text values and each slide's refs (fact IDs behind its text). Templates, the "
                    "order and the number of slides stay as they are.",
            "alt_text": copy.alt_text,
            "slides": [{"slide": i, "template": s.template, **{k: getattr(s, k) for k in CATALOG[s.template]["slots"]},
                        "refs": list(s.refs)} for i, s in enumerate(copy.slides, 1)]}


def apply_slide_edits(copy: CopyOutput, edited: dict) -> CopyOutput:
    """Merge a human's text edits into the copy. Raises ValueError if the structure was changed."""
    slides = edited.get("slides") or []
    if len(slides) != len(copy.slides):
        raise ValueError(f"keep the {len(copy.slides)} slides; the edit has {len(slides)}")
    new = copy.model_copy(deep=True)
    for i, (s, e) in enumerate(zip(new.slides, slides, strict=True), 1):
        if e.get("template") != s.template:
            raise ValueError(f"slide {i}: the template stays {s.template}")
        for slot in CATALOG[s.template]["slots"]:
            if slot in e:
                setattr(s, slot, list(e[slot] or []) if slot == "items" else (e[slot] or None))
        if "refs" in e:    # the sources behind the slide's text (D47); check_copy validates them
            s.refs = [str(r) for r in e["refs"] or []]
    if edited.get("alt_text"):
        new.alt_text = edited["alt_text"]
    return CopyOutput.model_validate(new.model_dump())


def write_slides_diff(post_dir: Path, post_id: str) -> str:
    """Diff of the on-image text from the AI original (copy.ai.json) to the current copy: repeated edits add up."""
    def text(name: str) -> str:
        raw = read_json(post_dir / name)
        return dump_json(editable_slides(CopyOutput.model_validate({k: raw[k] for k in ("caption", "slides", "alt_text",
                                                                                       "gaps")}), post_id))
    diff = "".join(difflib.unified_diff(text("copy.ai.json").splitlines(keepends=True),
                                        text("copy.json").splitlines(keepends=True),
                                        fromfile=f"{post_id} slides (AI)", tofile=f"{post_id} slides (edited at Gate B)"))
    write_text_atomic(post_dir / "slides.edits.diff", diff)
    return diff


def edit_slides(ctx: RunContext, post_id: str, rerender_only: bool = False) -> str:
    """Gate B: a human edits the text on one post's images. Code checks the copy rules, re-renders the post, re-runs
    its checks and the AI review, stores the diff and updates the QA report. A rule-breaking edit changes nothing."""
    shared = load_shared(ctx)
    post = next((p for p in shared["plan"]["posts"] if p["id"] == post_id), None)
    if post is None:
        raise gates.GateError(f"No post {post_id} in the approved plan")
    post_dir = ctx.path("05_posts", post_id)
    raw = read_json(post_dir / "copy.json")
    copy = CopyOutput.model_validate({k: raw[k] for k in ("caption", "slides", "alt_text", "gaps")})
    if not (post_dir / "copy.ai.json").exists():
        shutil.copy2(post_dir / "copy.json", post_dir / "copy.ai.json")
    before = dump_json(editable_slides(copy, post_id))
    if rerender_only:   # same text, current templates (e.g. after a template fix found at Gate B)
        new = copy
    else:
        work = post_dir / "slides.edit.json"
        work.write_text(before, encoding="utf-8")
        if subprocess.run(gates.editor_command(work), check=False).returncode != 0:
            work.unlink(missing_ok=True)
            raise gates.GateError("The editor exited with an error, so nothing was recorded.")
        try:
            edited = json.loads(work.read_text(encoding="utf-8"))
            new = apply_slide_edits(copy, edited)
        except (json.JSONDecodeError, ValueError) as exc:
            raise gates.GateError(f"Edit not applied: {exc}") from exc
        finally:
            work.unlink(missing_ok=True)
        if dump_json(editable_slides(new, post_id)) == before:
            return "no changes"
    if post["format"] == "reel":
        set_scene_durations(new)
    facts, assets = post_scope(shared, post)
    violations = check_copy(new, post, facts, shared["claims"], assets, shared["max_tags"], shared["caption_max"],
                            shared["lang"])
    if violations:
        raise gates.GateError("The edit breaks the copy rules, nothing was changed: " + "; ".join(violations))
    backup = post_dir.with_name(f"{post_id}.before_gate_b_edit")
    shutil.rmtree(backup, ignore_errors=True)
    shutil.copytree(post_dir, backup)
    try:
        write_json_atomic(post_dir / "copy.json", {**new.model_dump(), "post_id": post_id, "check_violations": []})
        renderer = Renderer()
        try:
            render = render_post(ctx, renderer, post, new, shared["tokens"], assets, shared["logo"])
        finally:
            renderer.close()
        write_json_atomic(post_dir / "render.json", {**render, "rendered_at": now_iso()})
        results, review = check_post(ctx, shared, post, key=f"{post_id}_gateB")   # code checks + one AI review
    except Exception as exc:  # restore the post, then report (e.g. the AI review cannot start)
        shutil.rmtree(post_dir)
        shutil.copytree(backup, post_dir)
        raise gates.GateError(f"Edit rolled back, the post is unchanged: {type(exc).__name__}: {exc}") from exc
    finally:
        shutil.rmtree(backup, ignore_errors=True)
    write_slides_diff(post_dir, post_id)   # always AI original → current, like caption edits
    report_path = ctx.path("06_qa_report.json")
    report = read_json(report_path)
    scores = review.rubric.model_dump()
    scores.pop("notes")
    for entry in report["posts"]:
        if entry["id"] == post_id:
            seen = delivered_caption(post_dir)
            entry["reviewed_caption_sha"] = sha256_text(seen) if seen is not None else None
            entry.update({"status": status_of(results), "kept": "edited at Gate B", "rubric": review.rubric.model_dump(),
                          "rubric_mean": mean(scores.values()), "top_improvement": review.top_improvement,
                          "results": [r.to_dict() for r in results]})
    report["run"] = run_summary(ctx)
    write_json_atomic(report_path, report)
    write_text_atomic(ctx.path("06_qa_report.md"), render_report(report))
    kind = "rerender" if rerender_only else "slides"
    edits = [e for e in ctx.manifest.data["gates"]["B_posts"].get("edits", [])
             if not (e["post"] == post_id and e.get("kind") == kind)]   # one entry per post and kind
    edits.append({"post": post_id, "kind": kind, "diff": f"05_posts/{post_id}/slides.edits.diff"})
    ctx.manifest.record_gate("B_posts", "edited", edits=edits)
    return (f"{'re-rendered' if rerender_only else 'edited'} ({post_id} re-rendered and re-checked: "
            f"{status_of(results)}, rubric {mean(scores.values()):.1f})")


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
    outputs = deliver(ctx, shared)
    ctx.manifest.finish("qa", [report_path, ctx.path("06_qa_report.md"), *outputs])


AI_CHECKS = {"QA-TRU-05", "QA-LNG-03", "QA-AST-03", "QA-CRE-01"}   # rows written from the AI review


def code_checks_on_edited_caption(ctx: RunContext, shared: dict, post: dict) -> list[checks.CheckResult]:
    """The code checks of one post, run on its caption as edited at Gate B (caption.txt), not the AI's copy.json.
    The edited text keeps the AI caption's refs, so claim rules still know which claims the post uses."""
    post_dir = ctx.path("05_posts", post["id"])
    copy = read_json(post_dir / "copy.json")
    render = read_json(post_dir / "render.json")
    refs = sorted({r for b in copy["caption"]["body"] for r in b["refs"]})
    text = (post_dir / "caption.txt").read_text(encoding="utf-8").strip()
    first = text.split("\n", 1)[0]
    edited = {**copy, "caption": {"hook": first, "cta": "", "hashtags": copy["caption"]["hashtags"],
                                  "body": [{"text": text, "refs": refs, "kind": "mood"}]}}
    facts, _ = post_scope(shared, post)
    denylist = read_yaml(ctx.path("rules_snapshot", "claims_denylist.yaml"))
    res = checks.check_format(post, post_dir, edited, render, shared["tokens"], shared["max_tags"])
    res += checks.check_truth(post, edited, facts, shared["claims"], denylist, shared["required_statement"])
    res += checks.check_language(edited, render, language_rules(ctx), shared["tokens"]["voice"]["address_form"])
    res += checks.check_brand_assets(post, post_dir, ctx.run_dir, render, shared["tokens"],
                                     {a["id"]: a for a in shared["assets_all"]})
    return res


def recheck_caption_edits(ctx: RunContext, shared: dict, report: dict) -> None:
    """D42: after a Gate B caption edit the report's code-check rows are recomputed on the edited caption, so it no
    longer lists a finding about wording the human already changed (seen in the delivered run: QA-LNG-01 on P1).
    AI rows stay open when the AI review read this very caption (D56); otherwise caption findings it no longer
    contains are settled, and the report says they predate the edit."""
    edited = {e["post"] for e in ctx.manifest.data["gates"]["B_posts"].get("edits", [])
              if e.get("kind", "caption") == "caption"}
    plan = {p["id"]: p for p in shared["plan"]["posts"]}
    for entry in report["posts"]:
        if entry["id"] not in edited:
            continue
        fresh = [r.to_dict() for r in code_checks_on_edited_caption(ctx, shared, plan[entry["id"]])]
        for r in fresh:
            r["message"] += " (re-checked on the caption edited at Gate B)"
        caption = ctx.path("05_posts", entry["id"], "caption.txt").read_text(encoding="utf-8")
        seen = entry.get("reviewed_caption_sha") == sha256_text(caption.strip())   # D56: the AI reviewed this very text
        ai_rows = [r if seen else settle_caption_findings(r, caption) for r in entry["results"] if r["check"] in AI_CHECKS]
        entry["caption_reviewed"] = seen
        entry["results"] = fresh + ai_rows
        entry["status"] = status_of([checks.CheckResult(**{k: v for k, v in r.items() if k != "superseded"})
                                     for r in entry["results"]])


_QUOTED = (re.compile(r"\('(.+)'\)$"), re.compile(r"^[^:]+: '(.+?)' → "))   # TRU-05 text / LNG-03 span
_FIX = re.compile(r" → '(.+?)' \(")                                            # LNG-03 suggested fix


def settle_caption_findings(row: dict, caption: str) -> dict:
    """An AI finding about the caption whose quoted text no longer appears in the caption edited at Gate B is settled
    by that edit: it moves to `superseded`, and a row left with no finding passes. A finding without a quote, or whose
    quote is still there, stays (the AI review saw the AI's caption, not the edited one)."""
    if row["passed"] or not row.get("details"):
        return row
    norm = normalise(caption).lower()
    keep: list[str] = []
    gone: list[str] = []
    for d in row["details"]:
        if not d.lower().startswith("caption."):
            keep.append(d)
            continue
        quote = next((m.group(1) for p in _QUOTED if (m := p.search(d))), None)
        fix = (m.group(1) if (m := _FIX.search(d)) else "")
        applied = bool(fix) and normalise(fix).lower().rstrip(".")[:60] in norm      # the suggested wording is in
        (gone if quote and (normalise(quote).lower().rstrip(".") not in norm or applied) else keep).append(d)
    if not gone:
        return row
    return {**row, "details": keep, "superseded": gone, "passed": not keep,
            "message": row["message"] + f" — {len(gone)} caption finding(s) settled by the Gate B caption edit (diff)"}


def deliver(ctx: RunContext, shared: dict | None = None) -> list[Path]:
    """After Gate B: re-check edited captions, add the human's edits to the QA report, (re)build delivery/.
    No AI call, so `recipe deliver` can rebuild a delivered run after a later Gate B edit."""
    shared = shared or load_shared(ctx)
    _recheck_edited_captions(ctx)
    report_path = ctx.path("06_qa_report.json")
    report = read_json(report_path)
    recheck_caption_edits(ctx, shared, report)
    report["gate_b_edits"] = ctx.manifest.data["gates"]["B_posts"].get("edits", [])
    report["updated_at"] = now_iso()
    write_json_atomic(report_path, report)
    write_text_atomic(ctx.path("06_qa_report.md"), render_report(report))
    return build_delivery(ctx, shared, report)
