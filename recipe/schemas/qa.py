"""Phase 6 schemas: output of the single `qa.review` vision call per post (S06 §2)."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ClaimIssue(BaseModel):
    model_config = ConfigDict(extra="forbid")
    where: str = Field(description="e.g. caption.body[1] or slide3.headline")
    text: str
    issue: str
    severity: Literal["blocker", "major", "minor"]


class LanguageIssue(BaseModel):
    model_config = ConfigDict(extra="forbid")
    where: str
    span: str
    issue: str
    fix: str
    severity: Literal["major", "minor"]


class LabelReview(BaseModel):
    model_config = ConfigDict(extra="forbid")
    legible: bool
    overlapped_or_cropped: bool
    wrong_variant_or_label: bool
    note: str


class Rubric(BaseModel):
    model_config = ConfigDict(extra="forbid")
    goal_fit: int = Field(ge=1, le=5)
    brand_fit: int = Field(ge=1, le=5)
    hook: int = Field(ge=1, le=5)
    clarity: int = Field(ge=1, le=5)
    readability: int = Field(ge=1, le=5)
    coherence: int = Field(ge=1, le=5)
    notes: str


class ReviewOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    claims: list[ClaimIssue]
    language: list[LanguageIssue]
    label: LabelReview
    rubric: Rubric
    top_improvement: str = Field(description="The single most valuable change, or 'none'")
