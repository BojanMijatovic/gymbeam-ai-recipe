"""Phase 2 — Research (S02): sources, verified facts, assets, Instagram records, palette.

Website only — Instagram is never fetched (D15); its evidence comes from posts.yaml + screenshots.
"""

from __future__ import annotations

import json
import re
import shutil
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, cast
from urllib.parse import urlparse

from bs4 import BeautifulSoup, Tag
from PIL import Image

from recipe.context import RunContext
from recipe.fetch import Fetcher, FetchResult
from recipe.llm import call_llm
from recipe.schemas.research import Asset, AssetKind, ExtractedFacts, Fact, FactMethod, InstagramPost, Source, Status
from recipe.settings import RULES_DIR
from recipe.textnorm import hashtags, normalise, quote_found
from recipe.util import now_iso, read_json, read_yaml, sha256_file, write_json_atomic, write_text_atomic

MAX_IMAGES_PER_PRODUCT = 8
OFFER_RE = re.compile(r"(\d[\d.,]*\s?(?:kg|g|ml|kom\.?|kapsula|tableta))\s+-\s+(.+?)\s*$", re.IGNORECASE)
CERT_TYPE_RE = re.compile(r"\s*-?\s*20\d\d\b.*$")
BLOCK_TAGS = ["p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "br", "tr", "div", "section"]


def _block_text(el) -> str:
    """Readable text: newlines between block elements, sentences inside a block kept on one line."""
    for tag in el.find_all(BLOCK_TAGS):
        tag.insert_after("\n")
    lines = [re.sub(r"[ \t ]+", " ", ln).strip() for ln in el.get_text(" ").split("\n")]
    return "\n".join(ln for ln in lines if ln)


def _dedupe_key(value: str) -> str:
    """'limun - limeta' and 'limun-limeta' are the same value."""
    return re.sub(r"\s*-\s*", "-", normalise(value).lower())


# ---------------------------------------------------------------------------- registries
# A suitability claim in a fact's value must be in that fact's own quote (final run 3: the extraction put „pogodno za
# vegane“ into the value of a fact quoting „Kreatin nije životinjskog podrijetla“; the page says „Pogodno za vegane“
# elsewhere, which is a fact of its own). Otherwise the value is the quote.
SUITABILITY = re.compile(r"vegan\w*|vegetarij\w*|gluten\w*|laktoz\w*|halal|košer|keto\b|bez\s+šećera|bez\s+alergen\w*",
                         re.IGNORECASE)


def _fold(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", (text or "").lower()) if unicodedata.category(c) != "Mn")


def value_within_quote(value: str, quote: str) -> str:
    """A fact's value may only say what its verified quote says. A suitability claim the quote lacks (D44), or any
    content word of four or more letters whose stem is not in the quote (third review: 'glatka tekstura' for a quote
    that says only 'dobro se otapa'), makes the value the quote itself, which code has verified on the page."""
    q = _fold(quote)
    claimed = {m.group(0).lower() for m in SUITABILITY.finditer(value or "")}
    if claimed and not all(c in (quote or "").lower() for c in claimed):
        return normalise(quote)
    if any(w[:5] not in q for w in re.findall(r"[^\W\d_]{4,}", _fold(value))):
        return normalise(quote)
    return value


class Registry:
    def __init__(self, run_dir: Path, attributes: dict):
        self.run_dir = run_dir
        self.attributes = attributes
        self.sources: list[Source] = []
        self.facts: list[Fact] = []
        self.assets: list[Asset] = []
        self.texts: dict[str, str] = {}  # source_id -> text used for quote verification
        self.dropped: list[dict] = []

    def add_source(self, **kw) -> Source:
        src = Source(id=f"S-{len(self.sources) + 1:03d}", fetched_at=now_iso(), **kw)
        self.sources.append(src)
        return src

    def add_fact(self, subject: str, attribute: str, value: str, quote: str, source_id: str,
                 method: FactMethod, unit: str | None = None) -> Fact | None:
        meta = self.attributes.get(attribute)
        if meta is None:
            self.dropped.append({"reason": "unknown attribute", "attribute": attribute, "value": value})
            return None
        if not quote_found(quote, self.texts.get(source_id, "")):
            self.dropped.append({"reason": "quote not found in source", "source": source_id,
                                 "attribute": attribute, "quote": quote[:200]})
            return None
        value = value_within_quote(value, quote)
        key = (subject, attribute, _dedupe_key(value))
        if any((f.subject, f.attribute, _dedupe_key(f.value)) == key for f in self.facts):
            return None  # duplicate
        fact = Fact(id=f"F-{len(self.facts) + 1:03d}", subject=subject, attribute=attribute, value=value.strip(),
                    unit=unit, quote=normalise(quote), source_id=source_id, method=method, status="VERIFIED",
                    usable_in_copy=bool(meta["usable_in_copy"]), captured_at=now_iso())
        self.facts.append(fact)
        return fact

    def add_asset(self, product: str | None, kind: AssetKind, path: Path, source_url: str | None) -> Asset:
        with Image.open(path) as im:
            w, h = im.size
            alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
        asset = Asset(id=f"AS-{len(self.assets) + 1:03d}", product=product, kind=kind,
                      path=str(path.relative_to(self.run_dir)), source_url=source_url,
                      sha256=sha256_file(path), width=w, height=h, has_alpha=alpha)
        self.assets.append(asset)
        return asset

    def mark_conflicts(self) -> None:
        groups: dict[tuple[str, str], list[Fact]] = defaultdict(list)
        for f in self.facts:
            if not self.attributes[f.attribute].get("multi"):
                groups[(f.subject, f.attribute)].append(f)
        for facts in groups.values():
            values = {normalise(f.value).lower() for f in facts}
            if len(values) > 1:
                ids = [f.id for f in facts]
                for f in facts:
                    f.status = "CONFLICT"
                    f.usable_in_copy = False
                    f.conflict_with = [i for i in ids if i != f.id]


# ---------------------------------------------------------------------------- helpers
def _json_ld(soup: BeautifulSoup) -> list[dict]:
    items: list[dict] = []
    for block in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(block.string or "{}")
        except json.JSONDecodeError:
            continue
        for it in data if isinstance(data, list) else data.get("@graph", [data]):
            if isinstance(it, dict):
                items.append(it)
    return items


def _first(items: list[dict], type_: str) -> dict | None:
    return next((i for i in items if i.get("@type") == type_), None)


def _original_media_url(url: str) -> str:
    """Magento cache URL → original upload URL (higher resolution), same /media/ path."""
    return re.sub(r"/media/catalog/product/cache/[0-9a-f]+/", "/media/catalog/product/", url)


def _kind_from_name(name: str, brand_key: str) -> AssetKind:
    """From the file name: 'lifestyle' → photo; a mockup, a pack size or the brand's own name → packshot."""
    n = name.lower()
    if "lifestyle" in n:
        return "lifestyle"
    if "mockup" in n or re.search(r"\d+\s?(g|kg)\b", n) or (brand_key and brand_key in n):
        return "packshot"
    return "other"


def _attr(el: Any, name: str) -> str:
    """An HTML attribute as text: '' when the element or the attribute is missing, list values (class) joined."""
    value = el.get(name) if isinstance(el, Tag) else None
    if isinstance(value, list):
        return " ".join(value)
    return value or ""


def _save_fetch(res: FetchResult, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(res.content)


# ---------------------------------------------------------------------------- steps
# Runs made before D53 have no site settings in 01_brief.json; re-running their research keeps the reading they had.
LEGACY_SITE = {"description_selector": "#description", "manufacturer_property": "Proizvođač",
               "gallery_path": "/catalog/product/"}


def _product(ctx: RunContext, reg: Registry, fetcher: Fetcher, product: dict, attributes: dict, site: dict,
             brand_key: str) -> None:
    slug, url = product["slug"], product["url"]
    res = fetcher.get(url)
    raw_path = ctx.path("02_sources", "web", f"{slug}.html")
    if not res.ok:
        reg.add_source(type="web", url=url, http_status=res.status, status="UNAVAILABLE", note=res.unavailable_reason)
        ctx.manifest.warn(f"{url} unavailable: {res.unavailable_reason}")
        return
    _save_fetch(res, raw_path)
    soup = BeautifulSoup(res.text, "lxml")
    items = _json_ld(soup)
    prod = _first(items, "Product") or {}
    offers = (prod.get("offers") or {}).get("offers") or []
    certs = prod.get("hasCertification") or []
    desc_sel = site.get("description_selector")
    desc_el = soup.select_one(desc_sel) if desc_sel else None
    desc_text = _block_text(desc_el) if desc_el else ""
    props = {p.get("name"): p.get("value") for p in prod.get("additionalProperty") or []}
    agg = prod.get("offers") or {}
    rating = prod.get("aggregateRating") or {}

    lines = [f"# {prod.get('name', slug)}", "", "## Structured data (JSON-LD)", f"- name: {prod.get('name', '')}",
             f"- category: {prod.get('category', '')}", f"- description: {prod.get('description', '')}"]
    lines += [f"- variant: {o.get('name', '')}" for o in offers]
    lines += [f"- certification: {c.get('name', '')} | {c.get('certificationIdentification', '')}" for c in certs]
    maker_prop = site.get("manufacturer_property")
    maker = props.get(maker_prop) if maker_prop else None
    if maker:
        lines.append(f"- {maker_prop}: {maker}")
    if agg.get("lowPrice") is not None:
        lines.append(f"- price range EUR: {agg.get('lowPrice')}–{agg.get('highPrice')}")
    if rating:
        lines.append(f"- rating: {rating.get('ratingValue')} ({rating.get('reviewCount')} reviews)")
    lines += ["", f"## Description ({desc_sel or 'none'})", desc_text]
    text = "\n".join(lines)
    text_path = ctx.path("02_sources", "web", f"{slug}.md")
    write_text_atomic(text_path, text + "\n")
    src = reg.add_source(type="web", url=url, http_status=res.status, sha256=sha256_file(raw_path),
                         raw_path=str(raw_path.relative_to(ctx.run_dir)),
                         text_path=str(text_path.relative_to(ctx.run_dir)), status="VERIFIED")
    reg.texts[src.id] = text

    # structured facts (deterministic)
    if prod.get("name"):
        reg.add_fact(slug, "name", prod["name"].strip(), prod["name"], src.id, "structured")
    if prod.get("category"):
        reg.add_fact(slug, "category", prod["category"], prod["category"], src.id, "structured")
    for o in offers:
        m = OFFER_RE.search(o.get("name", ""))
        if m:
            reg.add_fact(slug, "size", normalise(m.group(1)), o["name"], src.id, "structured")
            reg.add_fact(slug, "flavour", normalise(m.group(2)), o["name"], src.id, "structured")
    # one fact per type of independent lab report (there is one report per batch/flavour)
    cert_types: dict[str, str] = {}
    for c in certs:
        name = c.get("name") or ""
        ctype = CERT_TYPE_RE.sub("", name).strip(" -")
        if ctype and ctype.lower() not in {k.lower() for k in cert_types}:
            cert_types[ctype] = f"{name} | {c.get('certificationIdentification', '')}"
    for ctype, line in cert_types.items():
        ident = line.rsplit("|", 1)[-1].strip()
        reg.add_fact(slug, "certification", f"{ctype} — {ident}" if ident else ctype, line, src.id, "structured")
    if maker:
        reg.add_fact(slug, "manufacturer", maker, f"{maker_prop}: {maker}", src.id, "structured")
    if agg.get("lowPrice") is not None:
        line = f"price range EUR: {agg.get('lowPrice')}–{agg.get('highPrice')}"
        reg.add_fact(slug, "price", f"{agg.get('lowPrice')}–{agg.get('highPrice')} EUR", line, src.id, "structured")
    if rating:
        line = f"rating: {rating.get('ratingValue')} ({rating.get('reviewCount')} reviews)"
        reg.add_fact(slug, "rating", str(rating.get("ratingValue")), line, src.id, "structured")
        reg.add_fact(slug, "review_count", str(rating.get("reviewCount")), line, src.id, "structured")

    # LLM extraction on the human-readable description
    llm_text = f"{prod.get('description', '')}\n\n{desc_text}".strip()
    if llm_text:
        extracted = call_llm(ctx, "research", "research.extract_facts", {
            "product_slug": slug, "product_name": prod.get("name", slug), "attributes": attributes,
            "source_id": src.id, "source_url": url, "source_text": llm_text,
        }, ExtractedFacts, key=slug)
        for ef in extracted.facts:
            reg.add_fact(slug, ef.attribute, ef.value, ef.quote, src.id, "llm", ef.unit)

    # images: product gallery (alt text names this product) + JSON-LD images + og:image; originals preferred
    name_key = " ".join((prod.get("name") or slug).lower().split()[:2])
    gallery = site.get("gallery_path")
    urls: list[str] = [
        _attr(img, "src") for img in soup.find_all("img")
        if gallery and gallery in _attr(img, "src") and name_key in _attr(img, "alt").lower()
    ]
    urls += list(prod.get("image") or [])
    og = soup.find("meta", property="og:image")
    if _attr(og, "content"):
        urls.append(_attr(og, "content"))
    seen: set[str] = set()
    img_dir = ctx.path("assets", "products", slug)
    for u in urls:
        name = u.rsplit("/", 1)[-1]
        if name in seen or len(seen) >= MAX_IMAGES_PER_PRODUCT:
            continue
        seen.add(name)
        for candidate in (_original_media_url(u), u):
            r = fetcher.get(candidate)
            if r.ok and r.content_type.startswith("image/"):
                path = img_dir / name
                _save_fetch(r, path)
                asset = reg.add_asset(slug, _kind_from_name(name, brand_key), path, candidate)
                reg.add_source(type="image", url=candidate, http_status=r.status, sha256=asset.sha256,
                               raw_path=asset.path, status="VERIFIED")
                break


def _homepage(ctx: RunContext, reg: Registry, fetcher: Fetcher, website: str, brief: dict) -> None:
    res = fetcher.get(website)
    if not res.ok:
        reg.add_source(type="web", url=website, http_status=res.status, status="UNAVAILABLE", note=res.unavailable_reason)
        return
    raw_path = ctx.path("02_sources", "web", "homepage.html")
    _save_fetch(res, raw_path)
    soup = BeautifulSoup(res.text, "lxml")
    org = _first(_json_ld(soup), "Organization") or {}
    title = soup.title.get_text(strip=True) if soup.title else ""
    og_desc = _attr(soup.find("meta", property="og:description"), "content")
    lines = ["# Homepage", f"- title: {title}", f"- og:description: {og_desc}",
             f"- organization: {org.get('name', '')}", f"- legalName: {org.get('legalName', '')}"]
    lines += [f"- sameAs: {s}" for s in org.get("sameAs") or []]
    text = "\n".join(lines)
    text_path = ctx.path("02_sources", "web", "homepage.md")
    write_text_atomic(text_path, text + "\n")
    src = reg.add_source(type="web", url=website, http_status=res.status, sha256=sha256_file(raw_path),
                         raw_path=str(raw_path.relative_to(ctx.run_dir)),
                         text_path=str(text_path.relative_to(ctx.run_dir)), status="VERIFIED")
    reg.texts[src.id] = text
    if title:
        reg.add_fact("brand", "brand_positioning", title, title, src.id, "structured")
    if og_desc:
        reg.add_fact("brand", "brand_positioning", og_desc, og_desc, src.id, "structured")

    # site stylesheets → font families and colour frequencies (measured brand evidence)
    css_report: dict = {"stylesheets": [], "font_families": {}, "font_faces": [], "colors": {}}
    for link in soup.find_all("link", rel="stylesheet"):
        href = _attr(link, "href")
        if not href:
            continue
        css_url = href if href.startswith("http") else website.rstrip("/") + "/" + href.lstrip("/")
        r = fetcher.get(css_url)
        if not r.ok:
            continue
        css = r.text
        css_path = ctx.path("02_sources", "web", "css", css_url.rsplit("/", 1)[-1])
        _save_fetch(r, css_path)
        reg.add_source(type="web", url=css_url, http_status=r.status, sha256=sha256_file(css_path),
                       raw_path=str(css_path.relative_to(ctx.run_dir)), status="VERIFIED", note="stylesheet")
        css_report["stylesheets"].append(css_url)
        for fam in re.findall(r"font-family:\s*([^;}]+)", css):
            first = fam.split(",")[0].strip().strip("'\"")
            if not first.startswith("var(") and first not in ("inherit", "initial"):
                css_report["font_families"][first] = css_report["font_families"].get(first, 0) + 1
        css_report["font_faces"] += re.findall(r"@font-face\s*\{[^}]*font-family:\s*['\"]?([^;'\"]+)", css)
        for hexv in re.findall(r"#[0-9a-fA-F]{6}\b", css):
            hexv = hexv.upper()
            css_report["colors"][hexv] = css_report["colors"].get(hexv, 0) + 1
    css_report["font_faces"] = sorted(set(css_report["font_faces"]))
    write_json_atomic(ctx.path("font_candidates.json"), {"schema": "font_candidates", "schema_version": "1.0.0",
                                                          **css_report})
    ctx.manifest.data["phases"]["research"]["css_colors"] = dict(
        sorted(css_report["colors"].items(), key=lambda kv: -kv[1])[:20])

    # logo: uploaded file (brief) first, else the inline SVG in the header link labelled "Logo"
    logo_dir = ctx.path("assets", "logo")
    logo_dir.mkdir(parents=True, exist_ok=True)
    if brief.get("logo"):
        src_path = ctx.run_dir / brief["logo"]
        dst = logo_dir / src_path.name
        shutil.copy2(src_path, dst)
        _register_logo(ctx, reg, dst, "upload (brief)")
        return
    m = re.search(r'aria-label="Logo"[^>]*>\s*(<svg\b.*?</svg>)', res.text, re.DOTALL)
    if m:
        svg_path = logo_dir / "logo.svg"
        svg_path.write_text(m.group(1), encoding="utf-8")
        png_path = logo_dir / "logo.png"
        _svg_to_png(svg_path, png_path, scale=6)
        _register_logo(ctx, reg, png_path, f"{website} (inline SVG in header)")
    else:
        ctx.manifest.warn("Logo not found in brief or website header — templates will omit it (QA-BRD-04).")


def _register_logo(ctx: RunContext, reg: Registry, path: Path, origin: str) -> None:
    asset = reg.add_asset(None, "logo", path, origin)
    reg.add_source(type="logo", url=origin, sha256=asset.sha256, raw_path=asset.path, status="VERIFIED")


def _svg_to_png(svg: Path, png: Path, scale: int = 6) -> None:
    from playwright.sync_api import sync_playwright

    markup = svg.read_text(encoding="utf-8")
    vb = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', markup)
    w, h = (float(vb.group(1)), float(vb.group(2))) if vb else (195.0, 38.0)
    html = (f"<html><body style='margin:0;background:transparent'>"
            f"<div style='width:{w}px;height:{h}px'>{markup}</div></body></html>")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": int(w), "height": int(h)}, device_scale_factor=scale)
        page.set_content(html)
        page.locator("svg").first.screenshot(path=str(png), omit_background=True)
        browser.close()


def caption_status(post: dict) -> Status:
    """A caption pasted from Instagram is an exact input; one transcribed from a screenshot is machine-read (S00 §2)."""
    return "VERIFIED" if post.get("caption_source", "copied") == "copied" else "ASSUMPTION"


def _instagram(ctx: RunContext, reg: Registry, brief: dict, handle: str) -> list[InstagramPost]:
    if not brief.get("instagram_posts_file"):
        return []
    posts, source_id = _evidence_posts(ctx, reg, brief["instagram_posts_file"], handle, "IG")
    ctx.manifest.data["phases"]["research"]["instagram_source"] = source_id
    return posts


def _competitors(ctx: RunContext, reg: Registry, brief: dict) -> list[dict]:
    """Each competitor's human-provided posts, IDs CP1-01, CP2-01 … (D41)."""
    return [{"handle": c["handle"], "note": c.get("note", ""),
             "posts": [p.model_dump() for p in _evidence_posts(ctx, reg, c["posts_file"], c["handle"], f"CP{n}")[0]]}
            for n, c in enumerate(brief.get("competitors") or [], start=1)]


def _evidence_posts(ctx: RunContext, reg: Registry, posts_file: str, handle: str,
                    prefix: str) -> tuple[list[InstagramPost], str]:
    posts: list[InstagramPost] = []
    data = read_yaml(ctx.run_dir / posts_file)
    yaml_src = reg.add_source(type="posts_yaml", url=data.get("profile_url"), raw_path=posts_file, status="VERIFIED",
                              note=f"human-provided, captured {data.get('captured_at')}")
    shots_dir = str(Path(posts_file).parent)
    for i, p in enumerate(data.get("posts", []), start=1):
        shot = f"{shots_dir}/{Path(p['file']).stem}.jpg"
        shot_src = reg.add_source(type="screenshot", url=p["url"], raw_path=shot, status="VERIFIED",
                                  note=f"screenshot captured {data.get('captured_at')}")
        author = urlparse(p["url"]).path.strip("/").split("/")[0]
        posts.append(InstagramPost(
            id=f"{prefix}-{i:02d}", url=p["url"], screenshot=shot if (ctx.run_dir / shot).exists() else None,
            source_id=shot_src.id, caption=p["caption"].strip(), caption_status=caption_status(p),
            hashtags=hashtags(p["caption"]), author=author, is_collab=author.lower() != handle.lower(),
        ))
    return posts, yaml_src.id


def palette_candidates(shares: dict[str, dict[str, float]], css_colors: dict[str, int],
                       top: int = 30, css_keep: int = 5) -> list[dict]:
    """Merge measured colours into candidates. `shares`: source id → {hex: share of that source's pixels}.
    CSS colours count by frequency (total weight 1). The site's most used CSS colours are always kept, so a brand
    colour cannot drop out of the list when other sources contribute many colours (D36)."""
    totals: dict[str, float] = defaultdict(float)
    per_source: dict[str, dict[str, float]] = defaultdict(dict)
    for sid, colours in shares.items():
        for hexv, share in colours.items():
            totals[hexv] += share
            per_source[hexv][sid] = round(share, 3)
    total_css = sum(css_colors.values()) or 1
    for hexv, n in css_colors.items():
        totals[hexv] += n / total_css
        per_source[hexv]["css"] = round(n / total_css, 3)
    keep = [hexv for hexv, _ in sorted(totals.items(), key=lambda kv: kv[1], reverse=True)[:top]]
    keep += [hexv for hexv, _ in Counter(css_colors).most_common(css_keep) if hexv not in keep]
    out = []
    for hexv in keep:
        r, g, b = (int(hexv[i:i + 2], 16) for i in (1, 3, 5))
        out.append({"hex": hexv, "score": round(totals[hexv], 3), "sources": per_source[hexv],
                    "neutral": max(r, g, b) - min(r, g, b) < 18 and (max(r, g, b) > 235 or max(r, g, b) < 40)})
    return out


def _palette(ctx: RunContext, reg: Registry, brief: dict) -> list[dict]:
    """Measured colours (S02 step 11, D36): the brand's own files (logo, packshots) and the site's CSS.
    Instagram screenshots are not measured: most of their pixels are the app's interface (dark-mode panels,
    white text) and photos of people, and there are many of them, so they outvoted the brand's colours in the
    first run with real evidence. Phase 3 vision uses them to see which of these colours the feed uses."""
    shares: dict[str, dict[str, float]] = {}
    for a in reg.assets:
        if a.kind not in ("logo", "packshot"):
            continue
        with Image.open(ctx.run_dir / a.path) as im:
            rgba = im.convert("RGBA")
        rgba.thumbnail((240, 240))
        px = [p for p in cast(tuple[tuple[int, int, int, int], ...], rgba.get_flattened_data()) if p[3] > 200]
        if not px:
            continue
        rgb = Image.new("RGB", (len(px), 1))
        rgb.putdata([p[:3] for p in px])
        q = rgb.quantize(colors=6, method=Image.Quantize.MEDIANCUT)
        pal = q.getpalette() or []
        colours: dict[str, float] = defaultdict(float)
        for idx, n in Counter(cast(tuple[int, ...], q.get_flattened_data())).items():  # palette indices
            r, g, b = pal[idx * 3: idx * 3 + 3]
            colours[f"#{r:02X}{g:02X}{b:02X}"] += n / len(px)
        shares[a.id] = dict(colours)
    # colours declared in the site's CSS (frequency-weighted), measured in Phase 2's homepage step
    css_colors = ctx.manifest.data["phases"]["research"].get("css_colors", {})
    return palette_candidates(shares, css_colors)


# ---------------------------------------------------------------------------- run
def run(ctx: RunContext) -> None:
    brief_json = ctx.path("01_brief.json")
    with ctx.manifest.running("research", inputs=[brief_json]):
        brief = read_json(brief_json)
        attributes = read_yaml(RULES_DIR / "fact_attributes.yaml")["attributes"]
        reg = Registry(ctx.run_dir, attributes)

        snap = ctx.path("rules_snapshot")
        snap.mkdir(exist_ok=True)
        for name in ("claims_allowlist.yaml", "claims_denylist.yaml", "fact_attributes.yaml", "croatian_language.yaml"):
            shutil.copy2(RULES_DIR / name, snap / name)

        fetcher = Fetcher(ctx.settings.get("fetch", "user_agent"),
                          float(ctx.settings.get("fetch", "min_interval_s", default=1.0)),
                          float(ctx.settings.get("fetch", "timeout_s", default=20)),
                          int(ctx.settings.get("fetch", "retries", default=2)))
        try:
            _homepage(ctx, reg, fetcher, brief["website_url"], brief)
            for product in brief["products"]:
                _product(ctx, reg, fetcher, product, attributes, brief["site"] if "site" in brief else LEGACY_SITE,
                         brief["brand_slug"].split("-")[0])  # 'gymbeam-hr' → 'gymbeam'
        finally:
            fetcher.close()

        ig_posts = _instagram(ctx, reg, brief, brief["instagram_handle"])
        competitors = _competitors(ctx, reg, brief)
        if not ig_posts:
            ctx.manifest.warn("Instagram: no human-provided evidence — Instagram findings will be UNAVAILABLE.")
        reg.mark_conflicts()
        palette = _palette(ctx, reg, brief)

        outputs = {
            "02_sources/index.json": {"schema": "sources", "schema_version": "1.0.0",
                                      "sources": [s.model_dump() for s in reg.sources]},
            "facts.json": {"schema": "facts", "schema_version": "1.0.0",
                           "facts": [f.model_dump() for f in reg.facts], "dropped": reg.dropped},
            "assets/index.json": {"schema": "assets", "schema_version": "1.0.0",
                                  "assets": [a.model_dump() for a in reg.assets]},
            "instagram_posts.json": {"schema": "instagram_posts", "schema_version": "1.0.0",
                                     "posts": [p.model_dump() for p in ig_posts]},
            "palette_candidates.json": {"schema": "palette_candidates", "schema_version": "1.0.0",
                                        "colors": palette},
            "competitor_posts.json": {"schema": "competitor_posts", "schema_version": "1.0.0",
                                      "competitors": competitors},
        }
        paths = [ctx.path("font_candidates.json")]
        for rel, data in outputs.items():
            path = ctx.path(*rel.split("/"))
            write_json_atomic(path, data)
            paths.append(path)

        products = {p["slug"] for p in brief["products"]}
        for slug in products:
            usable = [f for f in reg.facts if f.subject == slug and f.usable_in_copy and f.status == "VERIFIED"]
            packshots = [a for a in reg.assets if a.product == slug and a.kind == "packshot"]
            if len(usable) < 3:
                ctx.manifest.warn(f"{slug}: only {len(usable)} usable verified facts (S02 acceptance: ≥ 3)")
            if not packshots:
                ctx.manifest.warn(f"{slug}: no packshot identified by filename — Phase 3 vision will classify images")
    ctx.manifest.finish("research", paths)


def add_human_fact(run_dir: Path, product: str, attribute: str, quote: str, value: str | None = None,
                   source_id: str | None = None) -> dict:
    """D47: a fact the extraction missed, added by a human. The quote must be on the saved page (`quote_found`, the same
    check as for extracted facts), the value may only say what the quote says, and the attribute must be a known one.
    The fact is appended with method 'human' and the next free ID; nothing else in facts.json changes."""
    facts_path = run_dir / "facts.json"
    doc = read_json(facts_path)
    sources = {x["id"]: x for x in read_json(run_dir / "02_sources" / "index.json")["sources"]}
    if source_id is None:   # the product's own page
        source_id = next((sid for sid, x in sources.items() if x.get("type") == "web" and product in (x.get("url") or "")), None)
    src = sources.get(source_id) if source_id else None
    if source_id is None or not src or not src.get("text_path"):
        raise ValueError(f"no saved page text for source {source_id!r}")
    text = (run_dir / src["text_path"]).read_text(encoding="utf-8")
    if not quote_found(quote, text):
        raise ValueError(f"quote not found on {src.get('url')}: {quote[:80]!r}")
    attributes = read_yaml(run_dir / "rules_snapshot" / "fact_attributes.yaml")["attributes"]
    if attribute not in attributes:
        raise ValueError(f"unknown attribute {attribute!r} (rules_snapshot/fact_attributes.yaml)")
    val = value_within_quote((value or quote).strip(), quote)
    if any(f["subject"] == product and f["attribute"] == attribute and _dedupe_key(f["value"]) == _dedupe_key(val)
           for f in doc["facts"]):
        raise ValueError("this fact is already in facts.json")
    next_no = max(int(f["id"].split("-")[1]) for f in doc["facts"]) + 1
    fact = Fact(id=f"F-{next_no:03d}", subject=product, attribute=attribute, value=val, quote=normalise(quote),
                source_id=source_id, method="human", status="VERIFIED",
                usable_in_copy=bool(attributes[attribute]["usable_in_copy"]), captured_at=now_iso()).model_dump()
    doc["facts"].append(fact)
    write_json_atomic(facts_path, doc)
    return fact
