"""Projects (D59): every brand under inputs/ with its runs; a new project is a new brief, validated before it is written,
and a brand-fit check tells whether the recipe can read the brand's shop at all.

Instagram is never fetched: its evidence (screenshots and posts.yaml) is still captured by a person (D15).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Protocol

import yaml
from bs4 import BeautifulSoup
from pydantic import ValidationError

from recipe.fetch import FetchResult
from recipe.schemas.brief import SUPPORTED_FORMATS, BriefInput, Goal
from recipe.settings import REPO_ROOT

INPUTS = REPO_ROOT / "inputs"
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{1,40}$")
GOALS = [g.value for g in Goal]
FORMATS = sorted(f.value for f in SUPPORTED_FORMATS)


class ProjectError(ValueError):
    pass


def evidence(folder: Path) -> dict[str, Any]:
    """The Instagram evidence a person captured in a folder: screenshots, posts listed in posts.yaml."""
    shots = [p for p in folder.glob("*") if p.suffix.lower() in (".png", ".jpg", ".jpeg")] if folder.is_dir() else []
    posts_file = folder / "posts.yaml"
    posts = (yaml.safe_load(posts_file.read_text(encoding="utf-8")) or {}).get("posts", []) if posts_file.is_file() else []
    return {"screenshots": len(shots), "posts": len(posts), "posts_yaml": posts_file.is_file()}


def projects(runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Every brand folder with a brief, its brief variants, competitors, Instagram evidence and runs."""
    out = []
    for brief in sorted(INPUTS.glob("*/brief.yaml")):
        slug = brief.parent.name
        data = yaml.safe_load(brief.read_text(encoding="utf-8")) or {}
        variants = sorted(p.name for p in brief.parent.glob("brief*.yaml"))
        competitors: dict[str, str] = {}
        for v in variants:
            for c in (yaml.safe_load((brief.parent / v).read_text(encoding="utf-8")) or {}).get("competitors") or []:
                competitors.setdefault(c.get("handle", ""), c.get("note", ""))
        out.append({
            "slug": slug, "name": data.get("brand_name"), "instagram": data.get("instagram_handle"),
            "website": data.get("website_url"), "products": data.get("products") or [],
            "goals": data.get("goals") or [], "formats": data.get("formats_allowed") or [], "variants": variants,
            "competitors": [{"handle": h, "note": n} for h, n in competitors.items()],
            "evidence": evidence(brief.parent / "instagram"),
            "runs": [r for r in runs if (r.get("brief") or "").startswith(f"inputs/{slug}/")],
        })
    return out


def _lines(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    return [v.strip() for v in re.split(r"[\n,]", str(value or "")) if v.strip()]


def create_project(payload: dict[str, Any]) -> dict[str, Any]:
    """Write inputs/<slug>/brief.yaml from the form, after the same validation the brief phase applies."""
    slug = str(payload.get("slug") or "").strip().lower()
    if not SLUG.match(slug):
        raise ProjectError("Mapa projekta treba 2–41 znak: mala slova, brojke i crtice")
    target = INPUTS / slug / "brief.yaml"
    if target.exists():
        raise ProjectError(f"inputs/{slug}/brief.yaml već postoji; aplikacija nikad ne prepisuje projekt")
    data: dict[str, Any] = {
        "brand_name": str(payload.get("brand_name") or "").strip(),
        "instagram_handle": str(payload.get("instagram_handle") or "").strip().lstrip("@"),
        "website_url": str(payload.get("website_url") or "").strip(),
        "locale": "hr-HR",
        "products": _lines(payload.get("products")),
        "audience": str(payload.get("audience") or "").strip() or None,
        "goals": _lines(payload.get("goals")),
        "formats_allowed": _lines(payload.get("formats")) or FORMATS,
        "post_count": 3,
        "must_avoid": _lines(payload.get("must_avoid")),
        "assets": {"logo": None, "product_images": [], "instagram_screenshots_dir": f"inputs/{slug}/instagram/"},
    }
    try:
        BriefInput.model_validate(data)
    except ValidationError as exc:
        problems = "; ".join(f"{'.'.join(str(p) for p in e['loc'])}: {e['msg']}" for e in exc.errors())
        raise ProjectError(f"Brif nije valjan: {problems}") from None
    target.parent.mkdir(parents=True, exist_ok=True)
    (target.parent / "instagram").mkdir(exist_ok=True)
    target.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return {"slug": slug, "brief": f"inputs/{slug}/brief.yaml"}


class PageFetcher(Protocol):
    def allowed(self, url: str) -> bool: ...
    def get(self, url: str) -> FetchResult: ...
    def close(self) -> None: ...


def brand_fit(website_url: str, product_url: str, fetcher: PageFetcher) -> dict[str, Any]:
    """Can the recipe read this shop? Robots.txt, the product page, its schema.org Product data and the language.
    Deterministic: the same checks the research phase depends on, no AI."""
    from recipe.phases.research import _first, _json_ld  # the research phase's own reading of schema.org data

    checks: list[dict[str, Any]] = []

    def add(key: str, label: str, passed: bool, detail: str = "") -> None:
        checks.append({"id": key, "label": label, "passed": passed, "detail": detail})

    product_name = None
    try:
        allowed = fetcher.allowed(product_url)
        add("robots", "robots.txt dopušta stranicu proizvoda", allowed)
        home = fetcher.get(website_url)
        add("website", "Web-stranica odgovara", bool(home.status and home.status < 400), f"HTTP {home.status}")
        page = fetcher.get(product_url) if allowed else None
        ok = bool(page and page.status and page.status < 400)
        add("product", "Stranica proizvoda odgovara", ok, f"HTTP {page.status}" if page else "nije preuzeta")
        soup = BeautifulSoup(page.content, "lxml") if ok and page else None
        product = _first(_json_ld(soup), "Product") if soup else None
        product_name = (product or {}).get("name")
        add("schema", "schema.org Product podaci (činjenice s citatom)", bool(product), product_name or "nema")
        lang = str((soup.html.get("lang") if soup and soup.html else None) or "").lower()
        add("language", "Stranica je na hrvatskom (jezična pravila recepta)", lang.startswith("hr"), lang or "nije navedeno")
    finally:
        fetcher.close()
    required = {"robots", "product", "schema", "language"}
    return {"ok": all(c["passed"] for c in checks if c["id"] in required), "product_name": product_name,
            "checks": checks,
            "note": "Instagram se nikad ne preuzima: snimke zaslona i posts.yaml daje čovjek (D15)."}
