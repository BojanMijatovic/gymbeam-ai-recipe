"""Phase 4 schemas (S04)."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

GoalT = Literal["education", "saves", "comments", "reactions", "product_presentation", "purchase_interest"]
FormatT = Literal["image", "carousel", "reel"]


class FormatSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")
    aspect: Literal["4:5", "9:16"]
    slides: int | None = Field(default=None, ge=1, le=20)
    scenes: int | None = Field(default=None, ge=3, le=8)
    duration_s: int | None = Field(default=None, ge=10, le=20)


class KeyMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text_en: str
    refs: list[str] = Field(description="F-… fact IDs and/or HC-… claim IDs")
    placement: Literal["on_screen", "caption", "both"]


class Reason(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reason: str
    evidence: list[str] = Field(description="A-… finding IDs (optionally F-…)")


class Alternative(BaseModel):
    model_config = ConfigDict(extra="forbid")
    concept_title_hr: str
    concept_summary: str
    why_not_primary: str


class PostPlanDraft(BaseModel):
    model_config = ConfigDict(extra="forbid")
    goal: GoalT
    primary_kpi: str
    format: FormatT
    format_spec: FormatSpec
    product: str = Field(description="Product slug from the brief")
    concept_title_hr: str
    concept_title_en: str
    concept_summary: str
    key_messages: list[KeyMessage] = Field(min_length=2)
    rationale: list[Reason] = Field(min_length=2)
    visual_direction: str
    assets: list[str] = Field(description="AS-… asset IDs marked usable in posts")
    cta_hr: str
    risks: list[str]
    alternative: Alternative


class PlanOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    posts: list[PostPlanDraft]
