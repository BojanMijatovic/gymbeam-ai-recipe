"""Phase 5 — Production (S05): Croatian copy + layout (one LLM call per post) → deterministic render.

D19: copywriting and template selection are one `production.copy` call (art direction is then pure code:
fixed templates, tokens, slot limits), which removes one LLM call per post.
"""

from __future__ import annotations

import functools
import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import cast

from PIL import Image

from recipe.context import RunContext
from recipe.llm import call_llm
from recipe.qa import checks
from recipe.render.engine import FEED, REEL, Renderer, base_vars
from recipe.schemas.production import CATALOG, CopyOutput
from recipe.settings import run_rules
from recipe.util import now_iso, read_json, read_yaml, write_json_atomic, write_text_atomic

READ_S_BASE, READ_S_PER_WORD = 1.5, 0.3
REEL_MIN_S, REEL_MAX_S = 12.0, 15.0     # D42: shorter reels (was 15–18 s)
COVER_TEMPLATES = ("T-photo_cover", "T-cover_hook")
DISPLAY_TEMPLATES = ("T-photo_cover", "T-cover_hook", "T-scene_hook")   # the headline must mark one keyword


def plain(text: str | None) -> str:
    """Text without the *keyword* markers (D42): what the viewer reads and what slot limits count."""
    return (text or "").replace("*", "")


def final_title(copy: dict) -> str:
    """A post's name in the delivery: its finished cover or hook line. The plan's concept title was written before
    the post existed and may no longer match it after Gate B (D56)."""
    return plain(copy["slides"][0].get("headline")).replace("\u00a0", " ").strip()


def scene_words(s) -> int:
    """Words a viewer reads: tokens with letters (labels like "01", "100%" and dashes are glanced, not read).
    Chips (names such as flavours) are glanced: one unit each, whatever their length."""
    items = [f"x{i}" for i in range(len(s.items or []))] if s.template == "T-scene_chips" else list(s.items or [])
    text = " ".join([plain(x) for x in (s.headline, s.sub, s.cta) if x] + items)
    return sum(1 for w in text.split() if any(ch.isalpha() for ch in w))


_UNIT = re.compile(r"(\d)\s+(g|kg|mg|µg|ml|l|%|mesh|kom\.?|doza)(?=\b|\s|$)", re.IGNORECASE)
_REL = re.compile(r"([≥≤<>~±])\s+(\d)")
_PCT_WORD = re.compile(r"(?<=%) (?=\*?[^\W\d_])")  # "100% Kreatin": a percentage stays with the word it qualifies
_INTRA_HYPHEN = re.compile(r"(?<=\w)-(?=\w)")
_ENUM = re.compile(r"^\s*\d{1,2}\s*[.)]\s+")
_SPACED_HYPHEN = re.compile(r"(?<=\w) - (?=\w)")     # 'limun - limeta' → 'limun – limeta' (Croatian typography)
_SEP = re.compile(r" ([·•–—|]) ")                    # a separator never starts a line
_NUM_WORD = re.compile(r"(?<![\d.,])(\d{1,3}) (?=\*?[^\W\d_])")  # a short number stays with the word it counts
_ONE_LETTER = re.compile(r"(?<![\w.])([sSuUiIaAoOkKzZvV]) (?=\*?\w)")  # "s kokosom": a one-letter word never ends a line
_MARK_NAME = re.compile(r"(?<=\b[A-Z][\w-]) (?=[A-Z][\w-]*[®™])|(?<=[a-z]) (?=[A-Z][\w-]*[®™])")  # "Cologne List®" stays on one line
_NUM_LABEL = re.compile(r"^\s*\d{1,2}\s*$")
_COUNT_WORDS = {"dva": 2, "dvije": 2, "tri": 3, "četiri": 4, "pet": 5, "šest": 6, "sedam": 7}
_PROMISE = re.compile(r"\b(\d{1,2}|dva|dvije|tri|četiri|pet|šest|sedam)\s+"
                      r"(činjenic\w*|stvar\w*|razlog\w*|korak\w*|savjet\w*|pitanj\w*|dokaz\w*)", re.IGNORECASE)
_MARKED = re.compile(r"\*([^*\n]+?)\*")
CONTENT_TEMPLATES = {"reel": ("T-scene_fact", "T-scene_list", "T-scene_chips"), "carousel": ("T-fact_card",)}
_PROMO = re.compile(r"popust|akcij|black friday|\bkod\b|besplatn|giveaway|nagrad|ograničen|-\s?\d+\s?%", re.IGNORECASE)
_EFFECT = re.compile(r"djelovanj|imun|zdrav|antibakterij|oporav|energij|mršav", re.IGNORECASE)


def promised_count(text: str) -> int | None:
    """'Kreatin: 3 činjenice' → 3. The number a hook promises, if it promises one."""
    m = _PROMISE.search(text or "")
    if not m:
        return None
    word = m.group(1).lower()
    return int(word) if word.isdigit() else _COUNT_WORDS[word]


def number_reel_scenes(sds: list[dict]) -> None:
    """One numbering per reel. When the copy numbers its fact scenes ('01'), every content scene (fact or list)
    gets the next number and list items show bullets, so a reel can't read '01, 1–3, 02' (final run, Gate B)."""
    content = [sd for sd in sds if sd.get("template") in CONTENT_TEMPLATES["reel"]]
    labels = [(sd.get("label") or "") for sd in content if sd["template"] == "T-scene_fact"]
    if not any(_NUM_LABEL.match(x) for x in labels):
        return
    width = 2 if any(x.strip().startswith("0") for x in labels) else 1
    for n, sd in enumerate(content, 1):
        sd["label"] = f"{n:0{width}d}"
        if sd["template"] == "T-scene_list":
            sd["bullets"] = True


def typeset(sd: dict) -> dict:
    """Croatian/print typography for on-image text (D28): number + unit never split, intra-word hyphens
    never break, list items carry no hand-written numbers (templates number them)."""
    def fix(s: str) -> str:
        s = _UNIT.sub("\\1\u00a0\\2", s)
        s = _PCT_WORD.sub("\u00a0", s)
        s = _REL.sub("\\1\u00a0\\2", s)
        s = _SPACED_HYPHEN.sub(" \u2013 ", s)
        s = _SEP.sub("\u00a0\\1 ", s)
        s = _NUM_WORD.sub("\\1\u00a0", s)
        s = _ONE_LETTER.sub("\\1\u00a0", s)
        s = _MARK_NAME.sub("\u00a0", s)
        return _INTRA_HYPHEN.sub("\u2011", s)

    out = dict(sd)
    for k in ("label", "headline", "sub", "body", "cta"):
        if out.get(k):   # only a headline keeps its *keyword* marker (D42); templates turn it into the accent span
            out[k] = fix(out[k] if k == "headline" else plain(out[k]))
    out["items"] = [fix(_ENUM.sub("", plain(x))) for x in out.get("items") or []]
    return out


def set_scene_durations(copy: CopyOutput) -> None:
    """D26: scene lengths come from the reading-time rule, scaled to a 12–15 s reel (no LLM arithmetic, D42)."""
    need = [READ_S_BASE + READ_S_PER_WORD * scene_words(s) for s in copy.slides]
    total = sum(need)
    target = min(max(total, REEL_MIN_S), REEL_MAX_S) if total <= REEL_MAX_S else total
    for s, n in zip(copy.slides, need, strict=True):
        s.duration_s = round(n * target / total, 2)


def claims_for_copy(claims_doc: dict) -> tuple[list[dict], str | None]:
    out = []
    for c in claims_doc["claims"]:
        usable = bool(c.get("verified") and c.get("text_hr") and not c.get("excluded_reason"))
        reason = ("excluded: " + c["excluded_reason"]) if c.get("excluded_reason") else \
                 "Croatian wording not yet verified on EUR-Lex" if not usable else ""
        out.append({**c, "usable": usable, "reason": reason})
    stmt = (claims_doc.get("required_statements") or {}).get("balanced_diet") or {}
    return out, (stmt.get("text_hr") if stmt.get("verified") else None)


def language_issues(texts: dict, lang: dict | None, address_form: str = "vi") -> list[str]:
    """The Croatian language list of QA-LNG-01/02 (deny and prefer forms, address form), run before QA so the copy's
    repair round fixes known errors instead of QA only logging them (L-20261128-1941-05). `texts` is a copy dict or
    any dict with a caption and slides."""
    if not lang:
        return []
    res = checks.check_language(texts, {"slides": []}, lang, address_form)
    return [f"{d} (Croatian language list)" for r in res if not r.passed for d in r.details]


def is_photo(asset: dict | None) -> bool:
    return asset is not None and asset.get("kind") == "lifestyle"


def check_copy(copy: CopyOutput, post: dict, facts: dict, claims: dict, assets: dict, max_hashtags: int,
               caption_max: int | None = None, lang: dict | None = None) -> list[str]:
    v: list[str] = []
    fmt = post["format"]
    spec = post["format_spec"]
    photos = [a for a in assets if is_photo(assets[a])]
    for i, s in enumerate(copy.slides, 1):
        t = CATALOG[s.template]
        if fmt not in t["formats"]:
            v.append(f"slide {i}: template {s.template} not allowed for {fmt}")
        for slot, limit in t["slots"].items():
            if slot == "items":
                if len(s.items) > t.get("max_items", 9):
                    v.append(f"slide {i}: too many items ({len(s.items)})")
                v += [f"slide {i}: item '{x}' > {limit} chars" for x in s.items if len(plain(x)) > limit]
                continue
            val = getattr(s, slot)
            if val and len(plain(val)) > limit:
                v.append(f"slide {i}: {slot} has {len(plain(val))} chars (limit {limit}): '{val}'")
        # D42: the brand's headline idiom, one marked keyword (exactly one on the cover or hook)
        marked = len(_MARKED.findall(s.headline or ""))
        if marked > 1 or (s.headline or "").count("*") != 2 * marked:
            v.append(f"slide {i}: mark at most one keyword in the headline, as *word* ('{s.headline}')")
        elif marked == 0 and s.template in DISPLAY_TEMPLATES:
            v.append(f"slide {i}: the {s.template} headline must mark its keyword as *word* ('{s.headline}')")
        if t["asset"] in ("required", "photo") and not s.asset:
            v.append(f"slide {i}: {s.template} needs an asset")
        if s.asset and s.asset not in assets:
            v.append(f"slide {i}: asset {s.asset} is not usable for this product")
        elif t["asset"] == "photo" and s.asset and not is_photo(assets[s.asset]):
            v.append(f"slide {i}: {s.template} needs a lifestyle photo ({', '.join(photos) or 'none listed'}), "
                     f"not the packshot {s.asset}")
        if fmt == "carousel" and s.template == "T-fact_card" and assets and not s.asset:
            v.append(f"slide {i}: the product is on every slide (D33) — give this T-fact_card a product asset")
        for r in s.refs:
            if r.startswith("HC-") and fmt == "reel":
                v.append(f"slide {i}: health claims are caption-only in reels (D18)")
            if r.startswith("F-") and r not in facts:
                v.append(f"slide {i}: unknown or unusable fact {r}")
            if r.startswith("HC-") and not claims.get(r, {}).get("usable"):
                v.append(f"slide {i}: claim {r} is not available")
    if fmt == "reel":
        total = sum(s.duration_s or 0 for s in copy.slides)
        if not REEL_MIN_S <= total <= REEL_MAX_S + 0.5:
            v.append(f"reel duration {total:.1f}s outside {REEL_MIN_S:.0f}–{REEL_MAX_S:.0f} s: shorten the on-screen text")
        for i, s in enumerate(copy.slides, 1):
            words = scene_words(s)
            need = READ_S_BASE + READ_S_PER_WORD * words
            if (s.duration_s or 0) < need:
                v.append(f"scene {i}: {words} words need ≥ {need:.1f}s, has {s.duration_s}")
            if s.template == "T-scene_product" and not s.refs:
                v.append(f"scene {i}: a T-scene_product without a fact is filler — give it a fact with refs or drop "
                         "it (the CTA scene already shows the product)")
        if copy.slides[0].template != "T-scene_hook" or copy.slides[-1].template != "T-scene_cta":
            v.append("reel must start with T-scene_hook and end with T-scene_cta")
    if fmt in CONTENT_TEMPLATES and copy.slides:
        hook = copy.slides[0]
        promised = promised_count(" ".join(plain(x) for x in (hook.headline, hook.sub, hook.body) if x))
        n_content = sum(1 for s in copy.slides if s.template in CONTENT_TEMPLATES[fmt])
        if promised is not None and promised != n_content:
            v.append(f"the hook promises {promised} items but the {fmt} has {n_content} numbered "
                     f"{'scenes (fact, list, chips)' if fmt == 'reel' else 'fact slides'}: make the count and the hook match")
    if fmt == "carousel":
        if len(copy.slides) != (spec.get("slides") or len(copy.slides)):
            v.append(f"carousel needs {spec.get('slides')} slides, got {len(copy.slides)}")
        first = copy.slides[0].template if copy.slides else None
        if first not in COVER_TEMPLATES:
            v.append("carousel slide 1 must be T-photo_cover or T-cover_hook")
        elif photos and first != "T-photo_cover":
            v.append(f"carousel slide 1 must be T-photo_cover with the lifestyle photo {photos[0]}: the brand's feed "
                     "is photo-led (D42)")
    elif fmt == "image" and len(copy.slides) != 1:
        v.append("image post must have exactly 1 slide")
    # D42: vary the product views when there are several (the reviewer saw one packshot in 5 of 6 scenes)
    used = [s.asset for s in copy.slides if s.asset]
    if len(assets) >= 2 and used:
        aid, n = Counter(used).most_common(1)[0]
        if n > math.ceil(len(used) / 2):
            v.append(f"asset {aid} is on {n} of {len(used)} slides/scenes with an image: alternate the listed assets "
                     f"({', '.join(sorted(assets))})")
    v += language_issues(copy.model_dump(), lang)
    if caption_max and len(assemble_caption(copy)) > caption_max:
        v.append(f"caption has {len(assemble_caption(copy))} characters, the brand's maximum is {caption_max}: cut "
                 "body lines, keep the hook, one or two facts and the CTA")
    # plan → production traceability: every on-screen key message of the approved plan appears on a slide/scene
    slide_refs = {r for s in copy.slides for r in s.refs}
    for m in post.get("key_messages", []):
        if m["placement"] in ("on_screen", "both") and not slide_refs.intersection(m["refs"]):
            v.append(f"plan message missing on the slides/scenes: '{m['text_en'][:70]}' (refs {m['refs']})")
    for b in copy.caption.body:
        if b.kind in ("fact", "claim") and not b.refs:
            v.append(f"caption block without refs: '{b.text}'")
        for r in b.refs:
            if r.startswith("F-") and r not in facts:
                v.append(f"caption: unknown or unusable fact {r}")
            if r.startswith("HC-") and not claims.get(r, {}).get("usable"):
                v.append(f"caption: claim {r} is not available")
    if len(copy.caption.hashtags) > max_hashtags:
        v.append(f"{len(copy.caption.hashtags)} hashtags (max {max_hashtags})")
    if len(copy.caption.hook) > 125:
        v.append(f"hook has {len(copy.caption.hook)} chars (≤ 125)")
    return v


def assemble_caption(copy: CopyOutput) -> str:
    body = "\n".join(b.text for b in copy.caption.body)
    return f"{copy.caption.hook}\n\n{body}\n\n{copy.caption.cta}\n\n{' '.join(copy.caption.hashtags)}\n"


def write_post(ctx: RunContext, post: dict, variables: dict, feedback: list[str] | None, key: str) -> CopyOutput:
    v = dict(variables)
    if feedback:
        v["post_json"] = variables["post_json"] + "\n\n<qa_feedback>\n" + "\n".join(f"- {x}" for x in feedback) + \
            "\n</qa_feedback>\nFix only these issues; keep everything else unchanged."
    return call_llm(ctx, "production", "production.copy", v, CopyOutput, key=key)


@functools.lru_cache(maxsize=64)
def packshot_box(path: str) -> dict | None:
    """Framing data for a packshot on white (D33): natural size and the product's bounding box, so templates can
    centre and enlarge the product inside a round stage (never beyond natural size). The file is never changed.
    None for a photo with its own background: it fills the stage instead."""
    with Image.open(path) as im:
        rgb = im.convert("RGB")
    small = rgb.resize((64, 64))
    border = _rgb(small, [(x, y) for x in range(64) for y in (0, 63)] + [(x, y) for y in range(64) for x in (0, 63)])
    if sum(1 for r, g, b in border if min(r, g, b) >= 235) / len(border) < 0.9:
        return None
    x0, y0, x1, y1 = rgb.convert("L").point(lambda v: 255 if v < 235 else 0).getbbox() or (0, 0, *rgb.size)
    return {"w": rgb.width, "h": rgb.height, "cx": (x0 + x1) / 2, "cy": (y0 + y1) / 2,
            "diag": math.hypot(x1 - x0, y1 - y0)}


def _rgb(im: Image.Image, points: list[tuple[int, int]]) -> list[tuple[int, int, int]]:
    """Pixels of an RGB image as (r, g, b); Pillow types getpixel loosely (float | tuple | None)."""
    return [cast(tuple[int, int, int], im.getpixel(p)) for p in points]


@functools.lru_cache(maxsize=64)
def photo_edge(path: str, n: int = 6) -> dict:
    """D42 photo cover: the photo's top edge as n colours (left → right), so the canvas above the photo continues
    its own background; `dark` picks the headline colour. Read only — the photo is placed as-is."""
    with Image.open(path) as im:
        rgb = im.convert("RGB")
    strip = rgb.crop((0, 0, rgb.width, max(4, rgb.height // 100))).resize((n, 1), Image.Resampling.BOX)
    cols = _rgb(strip, [(i, 0) for i in range(n)])
    luma = sum(0.2126 * r + 0.7152 * g + 0.0722 * b for r, g, b in cols) / n / 255
    return {"top": [f"#{r:02X}{g:02X}{b:02X}" for r, g, b in cols], "dark": luma < 0.5}


def voice_examples(posts: list[dict], handle: str, voice: dict, denylist: dict, n: int = 3) -> list[dict]:
    """D42: up to n of the brand's own captions as tone examples for the copywriter. Only posts by the brand
    alone, with no promotion, no effect or health wording and within the brand's caption length; pasted
    (VERIFIED) captions first, then the length closest to the middle of the range."""
    lo, hi = voice.get("caption_chars_min", 0), voice.get("caption_chars_max", 2200)
    deny = [re.compile(p, re.IGNORECASE) for r in denylist["rules"] for p in r["patterns"]]

    def fits(p: dict) -> bool:
        cap = (p.get("caption") or "").strip()
        return (p.get("author") == handle and not p.get("is_collab") and lo <= len(cap) <= hi
                and not _PROMO.search(cap) and not _EFFECT.search(cap) and not any(d.search(cap) for d in deny))

    ok = sorted((p for p in posts if fits(p)),
                key=lambda p: (p.get("caption_status") != "VERIFIED", abs(len(p["caption"]) - (lo + hi) / 2)))
    return [{"id": p["id"], "status": p.get("caption_status"), "caption": p["caption"].strip()} for p in ok[:n]]


def render_post(ctx: RunContext, renderer: Renderer, post: dict, copy: CopyOutput, tokens: dict,
                assets: dict, logo: Path | None) -> dict:
    out_dir = ctx.path("05_posts", post["id"])
    out_dir.mkdir(parents=True, exist_ok=True)
    report: dict = {"post_id": post["id"], "format": post["format"], "slides": [], "assets_used": {}}
    for s in copy.slides:
        if s.asset:
            a = assets[s.asset]
            report["assets_used"][s.asset] = {"path": a["path"], "sha256": a["sha256"], "width": a["width"],
                                              "height": a["height"]}
    if post["format"] == "reel":
        bv = base_vars(tokens, logo, *REEL)
        scenes, t, item_no, fact_no = [], 0.0, 1, 0
        sds = [typeset(s.model_dump()) for s in copy.slides]
        number_reel_scenes(sds)
        for s, sd in zip(copy.slides, sds, strict=True):
            dur = float(s.duration_s or 3)
            fact_no += s.template == "T-scene_fact"  # fact scenes alternate the stage side (L-20261127-1500-02)
            if s.template == "T-scene_list":  # numbering continues across list scenes: 1–3, 4–6, 7–9
                sd["start_index"] = item_no
                item_no += len(s.items)
            scenes.append({"template": s.template, "bg": CATALOG[s.template]["bg"], "s": sd, "flip": fact_no % 2 == 0,
                           "start": round(t, 3), "duration": dur,
                           "asset_url": (ctx.run_dir / assets[s.asset]["path"]).resolve().as_uri() if s.asset else None,
                           "asset_box": packshot_box(str(ctx.run_dir / assets[s.asset]["path"])) if s.asset else None})
            t += dur
        # the product anchors every scene (D33): scenes without their own image (CTA) reuse the post's first one
        hero = next((sc for sc in scenes if sc["asset_url"]), None)
        hero_url, hero_box = (hero["asset_url"], hero["asset_box"]) if hero else (None, None)
        # measured (and shown to the reviewer) once the words have arrived and before the wipe to the next scene (D42)
        measure_at = [sc["start"] + min(1.3, sc["duration"] - 0.35) for sc in scenes]
        m = renderer.render_reel({**bv, "scenes": scenes, "hero_url": hero_url, "hero_box": hero_box}, out_dir / "html" / "reel.html", out_dir / "reel.mp4",
                                 out_dir / "cover.png", t, measure_at)
        report["duration_s"] = t
        report["slides"] = [{"scene": i + 1, "template": sc["template"], "start": sc["start"], "duration": sc["duration"],
                             **(m["scenes"][i] if i < len(m["scenes"]) else {})} for i, sc in enumerate(scenes)]
        report["files"] = ["reel.mp4", "cover.png"]
    else:
        bv = base_vars(tokens, logo, *FEED)
        n = len(copy.slides)
        files = []
        for i, s in enumerate(copy.slides, 1):
            name = "image.png" if post["format"] == "image" else f"slide_{i:02d}.png"
            path = str(ctx.run_dir / assets[s.asset]["path"]) if s.asset else None
            variables = {**bv, "s": typeset(s.model_dump()), "counter": f"{i}/{n}" if n > 1 else None, "index": i,
                         "asset_url": Path(path).resolve().as_uri() if path else None,
                         "asset_box": packshot_box(path) if path else None,
                         "edge": photo_edge(path) if path and s.template == "T-photo_cover" else None}
            m = renderer.render_still(s.template, variables, out_dir / "html" / f"slide_{i:02d}.html", out_dir / name)
            report["slides"].append({"slide": i, "template": s.template, "file": name, **m})
            files.append(name)
        report["files"] = files
    return report


def load_shared(ctx: RunContext) -> dict:
    """Everything production (and the QA fix loop) needs, read from files only."""
    assets_all = read_json(ctx.path("assets", "index.json"))["assets"]
    claims_list, required_statement = claims_for_copy(read_yaml(ctx.path("rules_snapshot", "claims_allowlist.yaml")))
    logo_asset = next((a for a in assets_all if a["kind"] == "logo"), None)
    tokens = read_json(ctx.path("brand_tokens.json"))
    ig = ctx.path("instagram_posts.json")
    examples = voice_examples(read_json(ig)["posts"], read_json(ctx.path("01_brief.json"))["instagram_handle"],
                              tokens["voice"], read_yaml(ctx.path("rules_snapshot", "claims_denylist.yaml"))) \
        if ig.exists() else []
    return {
        "plan": read_json(ctx.path("04_plan.approved.json")),
        "tokens": tokens,
        "voice_examples": examples,
        "caption_max": tokens["voice"].get("caption_chars_max"),
        "lang": read_yaml(run_rules(ctx.run_dir, "croatian_language.yaml")),
        "facts_all": read_json(ctx.path("facts.json"))["facts"],
        "assets_all": assets_all,
        "review": read_json(ctx.path("03_analysis.json")).get("asset_review", {}),
        "claims_list": claims_list,
        "claims": {c["id"]: c for c in claims_list},
        "required_statement": required_statement,
        "logo": ctx.run_dir / logo_asset["path"] if logo_asset else None,
        "max_tags": int(ctx.settings.get("instagram", "max_hashtags", default=5)),
    }


def post_scope(shared: dict, post: dict) -> tuple[dict, dict]:
    facts = {f["id"]: f for f in shared["facts_all"] if f["subject"] == post["product"]
             and f["usable_in_copy"] and f["status"] == "VERIFIED"}
    assets = {a["id"]: a for a in shared["assets_all"] if a["product"] == post["product"]
              and shared["review"].get(a["id"], {}).get("usable_in_posts")}
    return facts, assets


def produce_post(ctx: RunContext, shared: dict, post: dict, renderer: Renderer,
                 feedback: list[str] | None = None, key_suffix: str = "") -> list[Path]:
    """Copy (+ one repair round) → render. `feedback` comes from QA (structured issues)."""
    facts, assets = post_scope(shared, post)
    variables = {
        "post_json": json.dumps(post, ensure_ascii=False, indent=1), "facts": list(facts.values()),
        "claims": shared["claims_list"], "required_statement": shared["required_statement"],
        "assets": list(assets.values()), "voice": shared["tokens"]["voice"], "catalog": CATALOG,
        "format": post["format"], "scenes": post["format_spec"].get("scenes"),
        "duration": post["format_spec"].get("duration_s"), "slides": post["format_spec"].get("slides"),
        "examples": shared["voice_examples"], "caption_max": shared["caption_max"],
        "photos": [a for a in assets if is_photo(assets[a])], "reel_min": int(REEL_MIN_S), "reel_max": int(REEL_MAX_S),
    }
    copy = write_post(ctx, post, variables, feedback, key=f"{post['id']}{key_suffix}")
    if post["format"] == "reel":
        set_scene_durations(copy)
    violations = check_copy(copy, post, facts, shared["claims"], assets, shared["max_tags"], shared["caption_max"],
                            shared["lang"])
    if violations:
        ctx.manifest.warn(f"{post['id']}: {len(violations)} copy check issue(s) → one repair round")
        copy = write_post(ctx, post, variables, (feedback or []) + violations,
                          key=f"{post['id']}{key_suffix}_repair")
        if post["format"] == "reel":
            set_scene_durations(copy)
        violations = check_copy(copy, post, facts, shared["claims"], assets, shared["max_tags"], shared["caption_max"],
                                shared["lang"])
    out_dir = ctx.path("05_posts", post["id"])
    write_json_atomic(out_dir / "copy.json", {**copy.model_dump(), "post_id": post["id"],
                                              "check_violations": violations})
    write_text_atomic(out_dir / "caption.txt", assemble_caption(copy))
    render = render_post(ctx, renderer, post, copy, shared["tokens"], assets, shared["logo"])
    write_json_atomic(out_dir / "render.json", {**render, "rendered_at": now_iso()})
    for x in violations:
        ctx.manifest.warn(f"{post['id']} copy check: {x}")
    return [out_dir / "copy.json", out_dir / "caption.txt", out_dir / "render.json"] + \
        [out_dir / f for f in render["files"]]


def run(ctx: RunContext) -> None:
    inputs = [ctx.path(p) for p in ("04_plan.approved.json", "brand_tokens.json", "facts.json", "assets/index.json",
                                    "03_analysis.json")]
    with ctx.manifest.running("production", inputs=inputs):
        shared = load_shared(ctx)
        outputs: list[Path] = []
        renderer = Renderer()
        try:
            for post in shared["plan"]["posts"]:
                outputs += produce_post(ctx, shared, post, renderer)
        finally:
            renderer.close()
    ctx.manifest.finish("production", outputs)
