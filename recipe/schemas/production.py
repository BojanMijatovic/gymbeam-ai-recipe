"""Phase 5 schemas (S05) and the template catalog with slot limits."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

TemplateT = Literal["T-cover_hook", "T-fact_card", "T-product_hero", "T-flavour_grid", "T-cta_end",
                    "T-scene_hook", "T-scene_fact", "T-scene_list", "T-scene_product", "T-scene_cta"]

# Slot limits (characters) per template (S05 §2) — tuned during visual polish.
CATALOG: dict[str, dict] = {
    "T-cover_hook":    {"formats": ["carousel", "image"], "slots": {"headline": 44, "sub": 60}, "asset": "optional"},
    "T-fact_card":     {"formats": ["carousel"], "slots": {"label": 3, "headline": 48, "body": 150}, "asset": "optional"},
    "T-product_hero":  {"formats": ["carousel", "image"], "slots": {"headline": 44, "body": 110}, "asset": "required"},
    "T-flavour_grid":  {"formats": ["image", "carousel"], "slots": {"headline": 40, "sub": 60, "items": 26, "cta": 34}, "asset": "optional",
                        "max_items": 9},
    "T-cta_end":       {"formats": ["carousel"], "slots": {"headline": 44, "items": 34, "cta": 32}, "asset": "optional",
                        "max_items": 6},
    "T-scene_hook":    {"formats": ["reel"], "slots": {"headline": 34, "sub": 46}, "asset": "optional", "bg": "accent"},
    "T-scene_fact":    {"formats": ["reel"], "slots": {"label": 3, "headline": 46, "sub": 60}, "asset": "optional", "bg": "light"},
    "T-scene_list":    {"formats": ["reel"], "slots": {"headline": 30, "items": 28}, "asset": "none", "bg": "light",
                        "max_items": 3},
    "T-scene_product": {"formats": ["reel"], "slots": {"headline": 34}, "asset": "required", "bg": "dark"},
    "T-scene_cta":     {"formats": ["reel"], "slots": {"headline": 34, "cta": 30}, "asset": "none", "bg": "accent"},
}


class CopyBlock(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str
    refs: list[str] = Field(default_factory=list)
    kind: Literal["hook", "fact", "claim", "cta", "mood", "required_statement"]


class CaptionOut(BaseModel):
    model_config = ConfigDict(extra="forbid")
    hook: str
    body: list[CopyBlock]
    cta: str
    hashtags: list[str]


class SlideOut(BaseModel):
    model_config = ConfigDict(extra="forbid")
    template: TemplateT
    label: str | None = None
    headline: str
    sub: str | None = None
    body: str | None = None
    items: list[str] = Field(default_factory=list)
    cta: str | None = None
    refs: list[str] = Field(default_factory=list)
    asset: str | None = Field(default=None, description="AS-… id from the usable assets")
    duration_s: float | None = Field(default=None, description="Reels only: ignored — code computes scene length "
                                                               "from the amount of text (D26)")


class CopyOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    caption: CaptionOut
    slides: list[SlideOut]
    alt_text: str
    gaps: list[str] = Field(default_factory=list)
