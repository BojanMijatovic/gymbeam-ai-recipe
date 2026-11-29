"""Code checks of the QA catalog (S06 §1, MVP set). Each returns a list of CheckResult."""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import asdict, dataclass, field
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image

from recipe.settings import REPO_ROOT
from recipe.textnorm import normalise
from recipe.util import sha256_file

FEED_W, FEED_H, FEED_M = 1080, 1350, 64
REEL_SAFE = {"left": 65, "top": 270, "right": 1080 - 140, "bottom": 1920 - 670}
TOL = 2
FACT_TEMPLATES = {"T-fact_card", "T-scene_fact"}
EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF\U0001F000-\U0001F2FF☀-➿⬀-⯿️‍⃣]")


@dataclass
class CheckResult:
    check: str
    severity: str          # blocker | major | minor
    passed: bool
    message: str = ""
    target: str = ""       # copy | layout | render | asset | gate
    details: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def _r(check, severity, passed, message="", target="copy", details=None) -> CheckResult:
    return CheckResult(check, severity, passed, message, target, details or [])


# ---------------------------------------------------------------- helpers
def all_texts(copy: dict) -> list[tuple[str, str]]:
    """(where, text) for caption and slides."""
    out = [("caption.hook", copy["caption"]["hook"]), ("caption.cta", copy["caption"]["cta"])]
    out += [(f"caption.body[{i}]", b["text"]) for i, b in enumerate(copy["caption"]["body"])]
    for i, s in enumerate(copy["slides"], 1):
        for slot in ("label", "headline", "sub", "body", "cta"):
            if s.get(slot):
                out.append((f"slide{i}.{slot}", s[slot]))
        out += [(f"slide{i}.items[{j}]", x) for j, x in enumerate(s.get("items") or [])]
    return out


def mask(text: str, terms: list[str]) -> str:
    """Hide brand/product terms before rule matching. Whole words only: an inflected form such as „Just Wheyja“
    stays visible, so its declension can still be checked (found by the second learning session)."""
    for t in sorted(terms, key=len, reverse=True):
        text = re.sub(rf"(?<!\w){re.escape(t)}(?!\w)", " ", text, flags=re.I)
    return text


def ffprobe(path: Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


# ---------------------------------------------------------------- FMT
def check_format(post: dict, post_dir: Path, copy: dict, render: dict, tokens: dict, max_tags: int) -> list[CheckResult]:
    res: list[CheckResult] = []
    fmt = post["format"]
    if fmt == "reel":
        info = ffprobe(post_dir / "reel.mp4")
        v: dict = next((s for s in info["streams"] if s["codec_type"] == "video"), {})
        a = [s for s in info["streams"] if s["codec_type"] == "audio"]
        dur = float(info["format"]["duration"])
        size_ok = (v.get("width"), v.get("height")) == (1080, 1920)
        res.append(_r("QA-FMT-01", "blocker", size_ok, f"reel {v.get('width')}×{v.get('height')}", "render"))
        ok = v.get("codec_name") == "h264" and v.get("pix_fmt") == "yuv420p" and v.get("r_frame_rate") == "30/1" \
            and bool(a) and 10 <= dur <= 20
        res.append(_r("QA-FMT-02", "blocker", ok, f"{v.get('codec_name')} {v.get('pix_fmt')} {v.get('r_frame_rate')} "
                      f"audio={bool(a)} {dur:.1f}s", "render"))
        with Image.open(post_dir / "cover.png") as im:
            res.append(_r("QA-FMT-01", "blocker", im.size == (1080, 1920), f"cover {im.size}", "render"))
    else:
        bad = []
        for f in render["files"]:
            with Image.open(post_dir / f) as im:
                if im.size != (FEED_W, FEED_H):
                    bad.append(f"{f} {im.size}")
        res.append(_r("QA-FMT-01", "blocker", not bad, "; ".join(bad) or f"{len(render['files'])} file(s) 1080×1350",
                      "render"))
    cap_len = len((post_dir / "caption.txt").read_text(encoding="utf-8"))
    res.append(_r("QA-FMT-03", "blocker", cap_len <= 2200, f"caption {cap_len} chars"))
    brand_max = tokens["voice"].get("caption_chars_max")
    if brand_max:   # D42: the brand's own length (the delivered captions ran 552–1,105 against its 500)
        res.append(_r("QA-FMT-03", "major", cap_len <= brand_max, f"caption {cap_len} chars (brand maximum {brand_max})"))
    hook = copy["caption"]["hook"]
    res.append(_r("QA-FMT-03", "major", len(hook) <= 125, f"hook {len(hook)} chars"))
    tags = copy["caption"]["hashtags"]
    res.append(_r("QA-FMT-04", "blocker", len(tags) <= max_tags, f"{len(tags)} hashtags (platform max {max_tags})"))
    ht = tokens["voice"]["hashtags"]
    missing = [t for t in ht["always"] if t.lower() not in [x.lower() for x in tags]]
    in_range = ht["total_min"] <= len(tags) <= ht["total_max"]
    res.append(_r("QA-FMT-04", "major", in_range and not missing,
                  f"range {ht['total_min']}–{ht['total_max']}, missing always-tags: {missing or 'none'}"))
    res.append(check_safe_zones(post, render))
    if fmt == "carousel":
        n = len(render["files"])
        first = render["slides"][0]["template"] if render["slides"] else None
        res.append(_r("QA-FMT-06", "blocker", 2 <= n <= 20 and first in ("T-photo_cover", "T-cover_hook"),
                      f"{n} slides, first={first}", "layout"))
    return res


def _overlap(t: dict, i: dict) -> float:
    if i.get("x") is None:
        return 0.0
    w = min(t["x"] + t["w"], i["x"] + i["box_w"]) - max(t["x"], i["x"])
    h = min(t["y"] + t["h"], i["y"] + i["box_h"]) - max(t["y"], i["y"])
    return max(w, 0) * max(h, 0)


def text_image_collisions(texts: list[dict], images: list[dict], where: str) -> list[str]:
    """Text boxes must not overlap product cards or the logo (seen in the first real run: sub-line into the card),
    and a product card must not cover the logo (seen when the fact-card stage alternated sides). A full-width photo
    (D42) is the background the text is designed to sit on; the reviewer judges whether text covers the product."""
    out = []
    images = [i for i in images if not i.get("is_photo")]
    for t in texts:
        for i in images:
            if _overlap(t, i) > 16:  # more than a 4×4 px corner
                out.append(f"{where}: '{t['text'][:30]}' overlaps {'the logo' if i.get('is_logo') else 'a product card'}")
    for logo in (i for i in images if i.get("is_logo")):
        for card in (i for i in images if not i.get("is_logo")):
            if _overlap({"x": logo["x"], "y": logo["y"], "w": logo["box_w"], "h": logo["box_h"]}, card) > 16:
                out.append(f"{where}: a product card covers the logo")
    return out


def check_safe_zones(post: dict, render: dict) -> CheckResult:
    out = []
    if post["format"] == "reel":
        z = REEL_SAFE
        # all scenes live in one document; check each scene's own texts at its own measure time
        for sc in render["slides"]:
            for t in sc.get("texts", []):
                if t.get("scene") != f"scene{sc['scene']}" or t.get("w", 0) <= 0:
                    continue
                if t["x"] < z["left"] - TOL or t["y"] < z["top"] - TOL or t["x"] + t["w"] > z["right"] + TOL \
                        or t["y"] + t["h"] > z["bottom"] + TOL:
                    out.append(f"scene{sc['scene']}: '{t['text'][:30]}' at ({t['x']:.0f},{t['y']:.0f},{t['w']:.0f}×{t['h']:.0f})")
                if t.get("overflow"):
                    out.append(f"scene{sc['scene']}: '{t['text'][:30]}' overflows its box")
            own = f"scene{sc['scene']}"
            out += text_image_collisions([t for t in sc.get("texts", []) if t.get("scene") == own],
                                         [i for i in sc.get("images", []) if i.get("scene") == own], own)
        out = sorted(set(out))
    else:
        for s in render["slides"]:
            for t in s.get("texts", []):
                if t["x"] < FEED_M - TOL or t["y"] < FEED_M - TOL or t["x"] + t["w"] > FEED_W - FEED_M + TOL \
                        or t["y"] + t["h"] > FEED_H - FEED_M + TOL:
                    out.append(f"{s['file']}: '{t['text'][:30]}' outside the 64 px margin")
                if t.get("overflow"):
                    out.append(f"{s['file']}: '{t['text'][:30]}' overflows its box")
            out += text_image_collisions(s.get("texts", []), s.get("images", []), s["file"])
    return _r("QA-FMT-05", "blocker", not out, f"{len(out)} issue(s)", "layout", out)


# ---------------------------------------------------------------- TRU
def check_truth(post: dict, copy: dict, facts: dict, claims: dict, denylist: dict, required_statement: str | None) -> list[CheckResult]:
    res: list[CheckResult] = []
    missing = [b["text"][:50] for b in copy["caption"]["body"] if b["kind"] in ("fact", "claim") and not b["refs"]]
    missing += [f"slide {i}: {s['headline'][:40]}" for i, s in enumerate(copy["slides"], 1)
                if s["template"] in FACT_TEMPLATES and not s.get("refs")]
    res.append(_r("QA-TRU-01", "blocker", not missing, f"{len(missing)} statement(s) without refs", "copy", missing))

    refs = [r for b in copy["caption"]["body"] for r in b["refs"]] + [r for s in copy["slides"] for r in s.get("refs", [])]
    bad = []
    for r in sorted(set(refs)):
        if r.startswith("F-"):
            f = facts.get(r)
            if not f or f["status"] != "VERIFIED" or not f["usable_in_copy"] or f["subject"] != post["product"]:
                bad.append(f"{r} not a verified, usable fact of {post['product']}")
        elif r.startswith("HC-"):
            if not claims.get(r, {}).get("usable"):
                bad.append(f"{r} is not an available claim")
        else:
            bad.append(f"unknown ref {r}")
    res.append(_r("QA-TRU-02", "blocker", not bad, f"{len(set(refs))} refs checked", "copy", bad))

    has_hc = any(r.startswith("HC-") for r in refs)
    hits = []
    for where, text in all_texts(copy):
        t = mask(text, denylist["product_name_allowlist"])
        for rule in denylist["rules"]:
            if rule.get("allowed_if_post_has_hc") and has_hc:
                continue
            if rule.get("requires_context") == "creatine" and "kreatin" not in post["product"]:
                continue
            for pat in rule["patterns"]:
                for m in re.finditer(pat, t, flags=re.I):
                    if rule["id"] == "DN-08" and m.group(1) in rule.get("allowed_values", []):
                        continue
                    hits.append(f"{rule['id']} {where}: '{m.group(0)}'")
    res.append(_r("QA-TRU-03", "blocker", not hits, f"{len(hits)} denylist hit(s)", "copy", hits))

    issues = []
    caption_text = normalise(" ".join(b["text"] for b in copy["caption"]["body"])).lower()
    for r in sorted({x for x in refs if x.startswith("HC-")}):
        c = claims.get(r, {})
        if c.get("usable"):
            for part in ("text_hr", "condition_hr"):
                if normalise(c[part]).lower().rstrip(".") not in caption_text:
                    issues.append(f"{r}: {part} not verbatim in the caption")
            if required_statement and normalise(required_statement).lower().rstrip(".") not in caption_text:
                issues.append("balanced-diet statement missing")
        if post["format"] == "reel" and any(r in s.get("refs", []) for s in copy["slides"]):
            issues.append(f"{r} on a reel scene (caption only, D18)")
    res.append(_r("QA-TRU-04", "blocker", not issues, "claim wording/placement", "copy", issues))
    return res


# ---------------------------------------------------------------- LNG
def check_language(copy: dict, render: dict, lang: dict, address_form: str) -> list[CheckResult]:
    texts = all_texts(copy) + [(f"render.{i}", t["text"]) for i, s in enumerate(render["slides"])
                               for t in s.get("texts", [])]
    deny: list[str] = []
    prefer: list[str] = []
    for where, text in texts:
        t = mask(text, lang["brand_terms"])
        for rule in lang["vocabulary"]:
            for m in re.finditer(rule["pattern"], t, flags=re.I):
                (deny if rule["tier"] == "deny" else prefer).append(f"{where}: '{m.group(0)}' → {rule['use']}")
    res = [_r("QA-LNG-01", "blocker", not deny, f"{len(deny)} non-standard form(s)", "copy", sorted(set(deny))),
           _r("QA-LNG-01", "minor", not prefer, f"{len(prefer)} 'prefer' form(s)", "copy", sorted(set(prefer)))]
    wrong = []
    if address_form == "vi":
        pats = [re.compile(p, re.I) for p in lang["address"]["ti_markers"]] + \
               [re.compile(rf"\b{w}\b", re.I) for w in lang["address"]["ti_imperatives"]]
        for where, text in texts:
            for p in pats:
                wrong += [f"{where}: '{m.group(0)}'" for m in p.finditer(text)]
    res.append(_r("QA-LNG-02", "blocker", not wrong, f"address form {address_form}", "copy", sorted(set(wrong))))
    return res


# ---------------------------------------------------------------- BRD / AST
def check_brand_assets(post: dict, post_dir: Path, run_dir: Path, render: dict, tokens: dict,
                       assets_index: dict) -> list[CheckResult]:
    res: list[CheckResult] = []
    font_file = REPO_ROOT / tokens["typography"]["files"][tokens["typography"]["heading_family"]]
    cmap = TTFont(font_file).getBestCmap()
    chars = {ch for s in render["slides"] for t in s.get("texts", []) for ch in t["text"]
             if not ch.isspace() and not EMOJI_RE.match(ch)}
    missing = sorted(ch for ch in chars if ord(ch) not in cmap)
    res.append(_r("QA-BRD-02", "blocker", not missing, f"{len(chars)} distinct characters, missing glyphs: {missing}",
                  "copy", missing))
    logo_missing = []
    if post["format"] != "reel":
        for s in render["slides"]:
            if not any((i.get("src") or "").endswith(("logo.png", "logo.svg")) for i in s.get("images", [])):
                logo_missing.append(s["file"])
    res.append(_r("QA-BRD-04", "major", not logo_missing,
                  "logo on every feed slide" if post["format"] != "reel"
                  else "reel: the hook and CTA templates carry the logo (not measured per scene)", "layout", logo_missing))
    changed = []
    for aid, used in render.get("assets_used", {}).items():
        src = run_dir / used["path"]
        if sha256_file(src) != assets_index[aid]["sha256"]:
            changed.append(aid)
    res.append(_r("QA-AST-01", "blocker", not changed, f"{len(render.get('assets_used', {}))} source asset(s) unchanged",
                  "asset", changed))
    upscaled = []
    for s in render["slides"]:
        for i in s.get("images", []):
            if i.get("natural_w") and (i["w"] > i["natural_w"] + 1 or i["h"] > i["natural_h"] + 1):
                upscaled.append(f"{Path(i['src']).name}: {i['w']:.0f}×{i['h']:.0f} > {i['natural_w']}×{i['natural_h']}")
    res.append(_r("QA-AST-02", "major", not upscaled, "no upscaling", "layout", sorted(set(upscaled))))
    return res
