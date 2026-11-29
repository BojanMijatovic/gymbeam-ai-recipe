"""Phase 1 schemas: brief.yaml (input) and 01_brief.json (output) — S01."""

from __future__ import annotations

import re
from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator

HANDLE_RE = re.compile(r"^@?[A-Za-z0-9._]{1,30}$")


class Goal(str, Enum):
    education = "education"
    saves = "saves"
    comments = "comments"
    reactions = "reactions"
    product_presentation = "product_presentation"
    purchase_interest = "purchase_interest"


class Format(str, Enum):
    image = "image"
    carousel = "carousel"
    reel = "reel"
    story = "story"  # accepted by the schema, rejected in v1 (no templates)


SUPPORTED_FORMATS = {Format.image, Format.carousel, Format.reel}


class Inspiration(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ref: str
    note: str = ""


class CompetitorInput(BaseModel):
    """A competitor's Instagram evidence, captured by a human like the brand's own (D41)."""
    model_config = ConfigDict(extra="forbid")
    handle: str
    evidence_dir: str = Field(description="folder with posts.yaml and screenshots, e.g. inputs/<brand>/competitors/<handle>/")
    note: str = ""


class SiteSettings(BaseModel):
    """How the brand's product pages are read (S02, D53). Research always reads the schema.org product data (JSON-LD);
    these optional settings add a shop's long description and its manufacturer field."""

    model_config = ConfigDict(extra="forbid")
    description_selector: str | None = Field(None, description="CSS selector of the long product description")
    manufacturer_property: str | None = Field(None, description="schema.org additionalProperty that names the manufacturer")
    gallery_path: str | None = Field(None, description="URL part of the product gallery images, e.g. /catalog/product/")


class BriefAssets(BaseModel):
    model_config = ConfigDict(extra="forbid")
    logo: str | None = None
    product_images: list[str] = Field(default_factory=list)
    instagram_screenshots_dir: str | None = None
    fonts: dict[str, str] = Field(default_factory=dict,
                                  description="font family → font file in the repository, beside the bundled Inter")


class BriefInput(BaseModel):
    """The human-authored `inputs/<brand>/brief.yaml`."""

    model_config = ConfigDict(extra="forbid")
    brand_name: str = Field(min_length=1)
    instagram_handle: str
    website_url: HttpUrl
    locale: Literal["hr-HR"] = "hr-HR"
    products: list[HttpUrl] = Field(min_length=1, max_length=5)
    audience: str | None = None
    goals: list[Goal] = Field(min_length=1, max_length=3)
    formats_allowed: list[Format] = Field(default_factory=lambda: list(SUPPORTED_FORMATS))
    post_count: int = Field(default=3, ge=1, le=5)
    inspirations: list[Inspiration] = Field(default_factory=list)
    competitors: list[CompetitorInput] = Field(default_factory=list, max_length=3)
    must_include: list[str] = Field(default_factory=list)
    must_avoid: list[str] = Field(default_factory=list)
    assets: BriefAssets = Field(default_factory=BriefAssets)
    tone_override: str | None = None
    desk_research_notes: str | None = None  # given to the analysis to confirm or contradict, never copied as fact
    site: SiteSettings = Field(default_factory=SiteSettings)

    @field_validator("instagram_handle")
    @classmethod
    def _handle(cls, v: str) -> str:
        if not HANDLE_RE.match(v):
            raise ValueError("Instagram handle must be 1–30 letters, digits, '.' or '_'")
        return v.lstrip("@")

    @field_validator("inspirations", mode="before")
    @classmethod
    def _inspirations(cls, v: object) -> object:
        # accept "ref — note" strings as well as {ref, note} objects
        if isinstance(v, list):
            out = []
            for item in v:
                if isinstance(item, str):
                    ref, _, note = item.partition(" — ")
                    out.append({"ref": ref.strip(), "note": note.strip()})
                else:
                    out.append(item)
            return out
        return v

    @field_validator("formats_allowed")
    @classmethod
    def _formats(cls, v: list[Format]) -> list[Format]:
        unsupported = [f.value for f in v if f not in SUPPORTED_FORMATS]
        if unsupported:
            raise ValueError(f"Formats not supported in v1 (no templates): {unsupported}")
        return v


class InstagramPostInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    file: str
    url: HttpUrl
    caption: str = Field(min_length=1)
    # copied = pasted from Instagram (exact input, VERIFIED); transcribed = read from the screenshot (ASSUMPTION)
    caption_source: Literal["copied", "transcribed"] = "copied"

    @field_validator("caption")
    @classmethod
    def _not_placeholder(cls, v: str) -> str:
        if "<paste" in v.lower():
            raise ValueError("caption still contains the <paste …> placeholder")
        return v.strip()


class InstagramEvidence(BaseModel):
    """`inputs/<brand>/instagram/posts.yaml` (S01 §5)."""

    model_config = ConfigDict(extra="forbid")
    captured_at: str
    profile_url: HttpUrl

    @field_validator("captured_at", mode="before")
    @classmethod
    def _date_to_str(cls, v: object) -> object:
        # YAML parses 2026-11-27 as a date; keep it as ISO text
        return v.isoformat() if hasattr(v, "isoformat") else v
    grid_file: str | None = "00_grid.png"
    posts: list[InstagramPostInput] = Field(default_factory=list)


class ProductRef(BaseModel):
    url: str
    slug: str


class BriefOutput(BaseModel):
    """`01_brief.json`."""

    schema_: str = Field(default="brief", alias="schema")
    schema_version: str = "1.0.0"
    brand_name: str
    brand_slug: str
    instagram_handle: str
    website_url: str
    locale: str
    products: list[ProductRef]
    audience: str | None
    audience_source: Literal["user", "derived"]
    goals: list[str]
    formats_allowed: list[str]
    post_count: int
    inspirations: list[Inspiration]
    must_include: list[str]
    must_avoid: list[str]
    logo: str | None
    product_images: list[str]
    instagram_screenshots: list[str]
    instagram_grid: str | None
    instagram_posts_file: str | None
    competitors: list[dict] = Field(default_factory=list)  # {handle, note, posts_file, screenshots}
    tone_override: str | None
    url_checks: dict[str, int | str]
    warnings: list[str]
    created_at: str
    desk_research_notes: str | None = None
    site: SiteSettings = Field(default_factory=SiteSettings)
    fonts: dict[str, str] = Field(default_factory=dict)

    model_config = ConfigDict(populate_by_name=True)
