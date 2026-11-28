"""Phase 3 schemas (S03)."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

DIMENSIONS = {
    "DIM-01": "Audience", "DIM-02": "Tone of voice", "DIM-03": "Content pillars", "DIM-04": "Formats & cadence",
    "DIM-05": "Visual style", "DIM-06": "Product depiction", "DIM-07": "People depiction", "DIM-08": "Engagement",
    "DIM-09": "Hashtags & CTA", "DIM-10": "Opportunities", "DIM-11": "Unavailable / conflicts", "DIM-12": "Competition",
}


# ---------------- analysis.visual (LLM, vision) ----------------
class ColorRole(BaseModel):
    model_config = ConfigDict(extra="forbid")
    hex: str = Field(description="Must be one of the measured palette candidates")
    role: Literal["background", "text", "accent", "product", "ui"]


class ImageObservation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    image: str = Field(description="The image file name exactly as listed")
    image_type: Literal["instagram_post", "instagram_grid", "product_asset", "competitor_post"]
    post_type: Literal["reel", "carousel", "photo", "unknown"] | None = None
    likes_visible: int | None = None
    comments_visible: int | None = None
    date_visible: str | None = None
    collab_author: str | None = None
    colors: list[ColorRole] = Field(default_factory=list)
    text_on_image: bool = False
    text_style: str | None = None
    layout_pattern: str | None = None
    photo_or_graphic: Literal["photo", "graphic", "mixed", "video_frame"] | None = None
    product_presence: str | None = None
    people_presence: bool = False
    logo_presence: str | None = Field(default=None, description="e.g. 'top-left', 'bottom-center', 'none'")
    mood: str | None = None
    asset_kind: Literal["packshot", "lifestyle", "other"] | None = None
    transparent_or_plain_background: bool | None = None
    label_legible: bool | None = None
    people_in_asset: bool | None = None
    promo_or_gift_items: bool | None = Field(default=None, description="Gifts, bundles, promo graphics (e.g. free T-shirt)")
    claim_badges: bool | None = Field(default=None, description="Badges/stickers stating effects or claims")


class ProfileObservation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    bio: str | None = None
    followers: str | None = None
    highlights: list[str] = Field(default_factory=list)


class VisualBatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    observations: list[ImageObservation]
    profile: ProfileObservation | None = None


# ---------------- analysis.synthesis (LLM) ----------------
class FindingDraft(BaseModel):
    model_config = ConfigDict(extra="forbid")
    dimension: str = Field(description="DIM-01 … DIM-12")
    statement: str
    evidence: list[str] = Field(description="IDs given in the inputs: S-, F-, IG-, CP…-, VIS-, stats.<key>")
    confidence_note: str


class TokenColor(BaseModel):
    model_config = ConfigDict(extra="forbid")
    hex: str
    evidence: list[str]
    rationale: str


class TokenColors(BaseModel):
    """Unambiguous roles (D24): templates use `brand` for large colour blocks, `ink` for text and dark
    surfaces, `paper` for light surfaces, `neutral` for quiet secondary surfaces."""

    model_config = ConfigDict(extra="forbid")
    brand: TokenColor = Field(description="Signature brand colour used for large colour blocks and highlights")
    ink: TokenColor = Field(description="Darkest colour: body text and dark backgrounds")
    paper: TokenColor = Field(description="Light background colour")
    neutral: TokenColor = Field(description="Quiet secondary surface colour (e.g. light grey)")
    on_brand: TokenColor = Field(description="Text colour on `brand` blocks (must be readable)")
    on_ink: TokenColor = Field(description="Text colour on `ink` backgrounds")


class TokenTypography(BaseModel):
    model_config = ConfigDict(extra="forbid")
    heading_family: str
    body_family: str
    heading_weight: int = Field(ge=100, le=900)
    body_weight: int = Field(ge=100, le=900)
    evidence: list[str]


class TokenHashtags(BaseModel):
    model_config = ConfigDict(extra="forbid")
    always: list[str]
    audience: list[str]
    topical_max: int = Field(ge=0, le=2)
    total_min: int = Field(ge=0, le=5)
    total_max: int = Field(ge=1, le=5)


class TokenVoice(BaseModel):
    model_config = ConfigDict(extra="forbid")
    address_form: Literal["vi", "ti"]
    emoji_min: int
    emoji_max: int
    caption_chars_min: int
    caption_chars_max: int
    cta_patterns: list[str]
    hashtags: TokenHashtags
    evidence: list[str]


class TokenVisual(BaseModel):
    model_config = ConfigDict(extra="forbid")
    logo_placement: Literal["top-left", "top-center", "bottom-left", "bottom-center", "bottom-right", "none"]
    layout_patterns: list[str]
    photo_style: str
    do: list[str]
    dont: list[str]


class SynthesisOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    summary: list[str] = Field(description="5 short bullets")
    findings: list[FindingDraft]
    colors: TokenColors
    typography: TokenTypography
    voice: TokenVoice
    visual: TokenVisual
    implications_for_plan: list[str]
