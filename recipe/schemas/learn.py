"""Learning loop schema: output of the single `learn.propose` call (D32, S09)."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Proposal(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["denylist_pattern", "language_rule", "prompt_rule", "manual"] = Field(
        description="denylist_pattern / language_rule: a regex QA enforces in code; prompt_rule: one instruction "
                    "added to a generation prompt; manual: needs a developer (template, layout, code)")
    target: str = Field(description="rules/claims_denylist.yaml, rules/croatian_language.yaml, "
                                    "prompts/<phase>/<task>.md, or the repository path a manual change concerns")
    title: str = Field(description="short English name, e.g. 'certification attributed to the product'")
    rationale: str = Field(description="one or two sentences: the pattern across the cited signals")
    pattern: str | None = Field(default=None, description="denylist_pattern / language_rule only: Python regex, "
                                                          "matched case-insensitively; Croatian stems with \\w*")
    use: str | None = Field(default=None, description="language_rule only: the standard Croatian form to use")
    tier: Literal["deny", "prefer"] | None = Field(default=None, description="language_rule only")
    text: str | None = Field(default=None, description="prompt_rule / manual only: one or two imperative "
                                                       "sentences in English")
    should_match: list[str] = Field(default_factory=list, description="texts copied verbatim from the evidence "
                                                                      "that the new pattern must catch")
    should_not_match: list[str] = Field(default_factory=list, description="valid Croatian copy that must stay allowed")
    evidence: list[str] = Field(description="signal ids, e.g. SG-03")
    expected_effect: str = Field(description="which check or edit should become rarer, and why")
    risk: str = Field(description="what could go wrong, e.g. false positives")


class NotActionable(BaseModel):
    model_config = ConfigDict(extra="forbid")
    signals: list[str]
    reason: str


class LearnOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    summary: str = Field(description="two or three sentences: what the signals show")
    proposals: list[Proposal] = Field(max_length=6)
    not_actionable: list[NotActionable] = Field(default_factory=list)
