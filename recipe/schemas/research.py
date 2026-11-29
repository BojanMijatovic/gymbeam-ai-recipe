"""Phase 2 schemas (S02 §3)."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Status = Literal["VERIFIED", "ASSUMPTION", "UNAVAILABLE", "CONFLICT"]
FactMethod = Literal["structured", "llm", "human"]
AssetKind = Literal["packshot", "lifestyle", "logo", "other"]


class Source(BaseModel):
    id: str
    type: Literal["web", "screenshot", "image", "logo", "posts_yaml"]
    url: str | None = None
    fetched_at: str
    http_status: int | None = None
    sha256: str | None = None
    raw_path: str | None = None
    text_path: str | None = None
    status: Status
    note: str | None = None


class Fact(BaseModel):
    id: str
    subject: str
    attribute: str
    value: str
    unit: str | None = None
    quote: str
    source_id: str
    method: FactMethod
    status: Status
    usable_in_copy: bool
    conflict_with: list[str] = Field(default_factory=list)
    captured_at: str


class Asset(BaseModel):
    id: str
    product: str | None
    kind: AssetKind
    path: str
    source_url: str | None
    sha256: str
    width: int
    height: int
    has_alpha: bool


class InstagramPost(BaseModel):
    id: str
    url: str
    screenshot: str | None
    source_id: str
    caption: str
    caption_status: Status
    hashtags: list[str]
    author: str
    is_collab: bool


# ---------- LLM output (research.extract_facts) ----------
class ExtractedFact(BaseModel):
    model_config = ConfigDict(extra="forbid")
    attribute: str = Field(description="One attribute from the controlled vocabulary")
    value: str = Field(description="Normalised value in the source language (Croatian)")
    unit: str | None = Field(default=None, description="Unit if any, e.g. g, kom, doza")
    quote: str = Field(description="Exact, character-for-character quote from the source text")


class ExtractedFacts(BaseModel):
    model_config = ConfigDict(extra="forbid")
    facts: list[ExtractedFact]
    gaps: list[str] = Field(default_factory=list, description="Information looked for but not present")
