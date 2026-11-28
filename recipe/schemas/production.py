"""Phase 5 schemas (S05) and the template catalog with slot limits."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

TemplateT = Literal["T-cover_hook", "T-photo_cover", "T-fact_card", "T-product_hero", "T-flavour_grid", "T-cta_end",
                    "T-scene_hook", "T-scene_fact", "T-scene_list", "T-scene_chips", "T-scene_product", "T-scene_cta"]

# Slot limits (characters, without the *keyword* markers) per template (S05 §2) — tuned during visual polish.
# asset "photo" = a usable lifestyle photo is required (D42); headlines are set in capitals by the templates.
CATALOG: dict[str, dict] = {
    "T-photo_cover":   {"layout": "full-width product photo in the lower part, headline in capitals above it, sub line as a small label top right", "formats": ["carousel", "image"], "slots": {"headline": 40, "sub": 36}, "asset": "photo"},
    "T-cover_hook":    {"layout": "brand-colour background, large headline top left, sub line below it, product in a white circle bottom right", "formats": ["carousel", "image"], "slots": {"headline": 44, "sub": 60}, "asset": "optional"},
    "T-fact_card":     {"layout": "light background, large number in the brand colour, headline and body on top, product in a ringed circle below (sides alternate)", "formats": ["carousel"], "slots": {"label": 3, "headline": 48, "body": 150}, "asset": "optional"},
    "T-product_hero":  {"layout": "brand-colour block with the headline on top, body below it, large product card bottom right", "formats": ["carousel", "image"], "slots": {"headline": 44, "body": 110}, "asset": "required"},
    "T-flavour_grid":  {"layout": "brand-colour background, headline top left, product card top right, numbered light tiles in a 3-column grid below, CTA pill at the bottom", "formats": ["image", "carousel"], "slots": {"headline": 40, "sub": 60, "items": 26, "cta": 34}, "asset": "optional",
                        "max_items": 9},
    "T-cta_end":       {"layout": "dark background, headline on top, checklist on the left and the product in a circle on the right (or the product centred), CTA pill at the bottom", "formats": ["carousel"], "slots": {"headline": 44, "items": 34, "cta": 32}, "asset": "optional",
                        "max_items": 6},
    "T-scene_hook":    {"layout": "dark background, headline in capitals, product in a large circle below", "formats": ["reel"], "slots": {"headline": 34, "sub": 46}, "asset": "optional", "bg": "dark"},
    "T-scene_fact":    {"layout": "light background, optional number, headline, product in a ringed circle at the bottom", "formats": ["reel"], "slots": {"label": 3, "headline": 46, "sub": 60}, "asset": "optional", "bg": "light"},
    "T-scene_list":    {"layout": "light background, headline, up to three numbered items", "formats": ["reel"], "slots": {"headline": 30, "items": 28}, "asset": "none", "bg": "light",
                        "max_items": 3},
    "T-scene_chips":   {"layout": "light background, headline, the items as brand-colour chips, product in a circle below", "formats": ["reel"], "slots": {"label": 3, "headline": 30, "items": 22}, "asset": "optional",
                        "bg": "light", "max_items": 9},
    "T-scene_product": {"layout": "dark background, headline, large product circle", "formats": ["reel"], "slots": {"headline": 34}, "asset": "required", "bg": "dark"},
    "T-scene_cta":     {"layout": "brand-colour background, headline, CTA pill, product in a circle below", "formats": ["reel"], "slots": {"headline": 34, "cta": 30}, "asset": "none", "bg": "accent"},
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
