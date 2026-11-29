"""Phase 1 — Brief (S01): validate the brief, check URLs, normalise human-provided inputs.

No AI. Instagram URLs are never requested (D15) — they are only recorded.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from urllib.parse import urlparse

import httpx
from PIL import Image

from recipe.context import RunContext
from recipe.schemas.brief import BriefInput, BriefOutput, InstagramEvidence, ProductRef
from recipe.settings import REPO_ROOT
from recipe.util import now_iso, read_yaml, write_json_atomic

MAX_SCREENSHOT_WIDTH = 1080


def product_slug(url: str) -> str:
    path = urlparse(url).path.rstrip("/").rsplit("/", 1)[-1]
    return path.removesuffix(".html") or "product"


def _same_site(url: str, base: str) -> bool:
    host, base_host = urlparse(url).hostname or "", urlparse(base).hostname or ""
    root = ".".join(base_host.split(".")[-2:])
    return host == root or host.endswith("." + root)


def _check_url(client: httpx.Client, url: str) -> int | str:
    try:
        resp = client.get(url)
        return resp.status_code
    except httpx.HTTPError as exc:
        return f"error: {type(exc).__name__}"


def _normalise_screenshot(src: Path, dst: Path) -> None:
    """JPG, quality 85, max 1080 px wide (S01 §5) — keeps the package small."""
    with Image.open(src) as im:
        rgb = im.convert("RGB")
    if rgb.width > MAX_SCREENSHOT_WIDTH:
        h = round(rgb.height * MAX_SCREENSHOT_WIDTH / rgb.width)
        rgb = rgb.resize((MAX_SCREENSHOT_WIDTH, h), Image.Resampling.LANCZOS)
    dst.parent.mkdir(parents=True, exist_ok=True)
    rgb.save(dst, "JPEG", quality=85, optimize=True)


def _load_evidence(ctx: RunContext, src_dir: Path, out_dir: Path) -> tuple[InstagramEvidence, list[str], str | None, str]:
    """posts.yaml + screenshots (brand or competitor) → normalised JPGs and a copy of posts.yaml inside the run."""
    evidence = InstagramEvidence.model_validate(read_yaml(src_dir / "posts.yaml"))
    shots: list[str] = []
    for post in evidence.posts:
        src = src_dir / post.file
        if not src.exists():
            raise ValueError(f"posts.yaml lists {post.file}, but the file is missing in {src_dir}")
        dst = out_dir / (Path(post.file).stem + ".jpg")
        _normalise_screenshot(src, dst)
        shots.append(str(dst.relative_to(ctx.run_dir)))
    grid = None
    if evidence.grid_file and (src_dir / evidence.grid_file).exists():
        dst = out_dir / (Path(evidence.grid_file).stem + ".jpg")
        _normalise_screenshot(src_dir / evidence.grid_file, dst)
        grid = str(dst.relative_to(ctx.run_dir))
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src_dir / "posts.yaml", out_dir / "posts.yaml")
    return evidence, shots, grid, str((out_dir / "posts.yaml").relative_to(ctx.run_dir))


def run(ctx: RunContext, brief_file: Path) -> None:
    with ctx.manifest.running("brief", inputs=[brief_file]):
        brief = BriefInput.model_validate(read_yaml(brief_file))
        brand_dir = brief_file.parent
        warnings: list[str] = []
        inputs_dir = ctx.path("inputs")
        inputs_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(brief_file, inputs_dir / "brief.yaml")

        # --- URL checks (website + products only; never Instagram) ---
        url_checks: dict[str, int | str] = {}
        headers = {"User-Agent": ctx.settings.get("fetch", "user_agent")}
        with httpx.Client(headers=headers, follow_redirects=True,
                          timeout=ctx.settings.get("fetch", "timeout_s", default=20)) as client:
            for url in [str(brief.website_url), *map(str, brief.products)]:
                url_checks[url] = _check_url(client, url)
        bad = [u for u, s in url_checks.items() if not (isinstance(s, int) and s < 400)]
        if bad:
            raise ValueError(f"Unreachable URLs in brief: {bad}")
        off_site = [str(u) for u in brief.products if not _same_site(str(u), str(brief.website_url))]
        if off_site:
            raise ValueError(f"Product URLs must be on the brand's website: {off_site}")

        # --- logo & extra product images (uploads) ---
        logo = None
        if brief.assets.logo:
            src = (REPO_ROOT / brief.assets.logo)
            if src.exists():
                logo = inputs_dir / f"logo{src.suffix.lower()}"
                shutil.copy2(src, logo)
                ctx.manifest.add_human_action("logo_upload", file=brief.assets.logo)
            else:
                warnings.append(f"Logo file not found ({brief.assets.logo}); Phase 2 will try the website header.")
        product_images = []
        for rel in brief.assets.product_images:
            src = REPO_ROOT / rel
            if src.exists():
                dst = inputs_dir / "product_images" / src.name
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
                product_images.append(str(dst.relative_to(ctx.run_dir)))
            else:
                warnings.append(f"Product image not found: {rel}")
        fonts = {}
        for family, rel in brief.assets.fonts.items():
            if (REPO_ROOT / rel).exists():
                fonts[family] = rel
            else:
                warnings.append(f"Font file not found for {family}: {rel}; that family falls back to Inter.")

        # --- Instagram evidence (human-provided; D15) ---
        screenshots: list[str] = []
        grid: str | None = None
        posts_file: str | None = None
        ig_dir = REPO_ROOT / brief.assets.instagram_screenshots_dir if brief.assets.instagram_screenshots_dir else None
        if ig_dir and (ig_dir / "posts.yaml").exists():
            evidence, screenshots, grid, posts_file = _load_evidence(ctx, ig_dir, inputs_dir / "instagram")
            ctx.manifest.add_human_action("instagram_evidence", posts=len(evidence.posts),
                                          captured_at=evidence.captured_at)
            if len(evidence.posts) < 6:
                warnings.append(f"Only {len(evidence.posts)} Instagram posts provided (recommended: 12).")
        else:
            warnings.append("No Instagram evidence (screenshots + posts.yaml): Instagram findings will be UNAVAILABLE.")

        # --- competitor evidence (same format, same lawful route; D41) ---
        competitors: list[dict] = []
        for comp in brief.competitors:
            cdir = REPO_ROOT / comp.evidence_dir
            if not (cdir / "posts.yaml").exists():
                warnings.append(f"Competitor @{comp.handle}: no posts.yaml in {comp.evidence_dir}; skipped.")
                continue
            ev, shots, _, pfile = _load_evidence(ctx, cdir, inputs_dir / "competitors" / comp.handle)
            competitors.append({"handle": comp.handle.lstrip("@"), "note": comp.note, "posts_file": pfile,
                                "screenshots": shots})
            ctx.manifest.add_human_action("competitor_evidence", handle=comp.handle, posts=len(ev.posts),
                                          captured_at=ev.captured_at)

        out = BriefOutput(
            brand_name=brief.brand_name,
            brand_slug=brand_dir.name,
            instagram_handle=brief.instagram_handle,
            website_url=str(brief.website_url),
            locale=brief.locale,
            products=[ProductRef(url=str(u), slug=product_slug(str(u))) for u in brief.products],
            audience=brief.audience,
            audience_source="user" if brief.audience else "derived",
            goals=[g.value for g in brief.goals],
            formats_allowed=[f.value for f in brief.formats_allowed],
            post_count=brief.post_count,
            inspirations=brief.inspirations,
            must_include=brief.must_include,
            must_avoid=brief.must_avoid,
            logo=str(logo.relative_to(ctx.run_dir)) if logo else None,
            product_images=product_images,
            instagram_screenshots=screenshots,
            instagram_grid=grid,
            instagram_posts_file=posts_file,
            competitors=competitors,
            tone_override=brief.tone_override,
            url_checks=url_checks,
            warnings=warnings,
            created_at=now_iso(),
            desk_research_notes=brief.desk_research_notes,
            site=brief.site,
            fonts=fonts,
        )
        out_path = ctx.path("01_brief.json")
        write_json_atomic(out_path, out.model_dump(by_alias=True))
        for w in warnings:
            ctx.manifest.warn(w)
    ctx.manifest.finish("brief", [out_path])
