"""Brand-specific settings live in the brief, not in code (D53): desk-research notes, how the shop's product pages are
read (`site`), extra fonts. The GymBeam values reproduce the delivered run exactly (tests/test_e2e.py)."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from recipe.phases.research import _kind_from_name
from recipe.schemas.brief import BriefInput, SiteSettings


def _brief() -> dict:
    return yaml.safe_load(Path("inputs/gymbeam-hr/brief.yaml").read_text(encoding="utf-8"))


def test_the_gymbeam_brief_carries_its_own_settings():
    brief = BriefInput.model_validate(_brief())
    assert brief.site == SiteSettings(description_selector="#description", manufacturer_property="Proizvođač",
                                      gallery_path="/catalog/product/")
    assert brief.desk_research_notes and "#gymbeamhr" in brief.desk_research_notes
    assert brief.assets.fonts == {}  # the bundled Inter is enough here


def test_a_brief_without_settings_reads_only_the_generic_page_data():
    data = {k: v for k, v in _brief().items() if k not in ("site", "desk_research_notes")}
    brief = BriefInput.model_validate(data)
    assert brief.site == SiteSettings() and brief.desk_research_notes is None
    data["site"] = {"description_selektor": "#opis"}  # a typo is an error, not a silently ignored setting
    with pytest.raises(ValidationError):
        BriefInput.model_validate(data)


def test_the_packshot_hint_uses_the_brief_brand_not_gymbeam():
    assert _kind_from_name("acme-shaker-white.jpg", "acme") == "packshot"
    assert _kind_from_name("gymbeam-shaker.jpg", "acme") == "other"
    assert _kind_from_name("whey-1000g.png", "acme") == "packshot"  # a pack size marks a packshot for any brand
    assert _kind_from_name("creatine-lifestyle_14.png", "acme") == "lifestyle"
