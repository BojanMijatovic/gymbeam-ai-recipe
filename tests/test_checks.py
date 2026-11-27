"""Self-tests for the rule engines (S08 §5): denylists, language lists, quote verification, fetch policy."""

from __future__ import annotations

from pathlib import Path

import pytest

from recipe.fetch import Fetcher, FetchRefused
from recipe.qa import checks
from recipe.textnorm import quote_found
from recipe.util import read_yaml

ROOT = Path(__file__).resolve().parent.parent
DENY = read_yaml(ROOT / "rules" / "claims_denylist.yaml")
LANG = read_yaml(ROOT / "rules" / "croatian_language.yaml")
POST = {"product": "kreatin1-monohidrat-gymbeam", "format": "image"}


def copy_with(text: str, kind: str = "mood") -> dict:
    return {"caption": {"hook": "Hook", "body": [{"text": text, "refs": [], "kind": kind}], "cta": "Spremite objavu",
                        "hashtags": []}, "slides": []}


def deny_hits(text: str) -> list[str]:
    res = checks.check_truth(POST, copy_with(text), {}, {}, DENY, None)
    return next(r for r in res if r.check == "QA-TRU-03").details


def lang_result(text: str) -> dict[str, list[str]]:
    res = checks.check_language(copy_with(text), {"slides": []}, LANG, "vi")
    return {f"{r.check}/{r.severity}": r.details for r in res}


@pytest.mark.parametrize("text, rule", [
    ("Samo 26,95 € ovaj tjedan", "DN-05"),
    ("Popust -30 % na sve", "DN-05"),
    ("Razliku ćete osjetiti već tijekom prva tri tjedna", "DN-02"),
    ("Kreatin za bolji fokus i pamćenje", "DN-01"),
    ("Najbolji protein na tržištu", "DN-06"),
    ("Za brži oporavak nakon treninga", "DN-09"),
    ("Uzmite 10 g dnevno", "DN-08"),
])
def test_denylist_true_positives(text, rule):
    assert any(h.startswith(rule) for h in deny_hits(text)), deny_hits(text)


@pytest.mark.parametrize("text", [
    "100% Kreatin – GymBeam je proizveden u Njemačkoj.",
    "Pre-workout i Just Whey u jednoj košarici.",
    "Uz dnevni unos od 3 g kreatina.",
])
def test_denylist_false_positive_guards(text):
    assert deny_hits(text) == []


def test_croatian_deny_and_prefer_tiers():
    r = lang_result("Pakovanje ukusa banana, kupovina online.")
    assert any("pakiranje" in d for d in r["QA-LNG-01/blocker"])
    assert any("okus" in d for d in r["QA-LNG-01/blocker"])
    assert any("kupnja" in d for d in r["QA-LNG-01/minor"])


def test_croatian_valid_forms_not_flagged():
    r = lang_result("Ukusan napitak, vremena ima. Spremite objavu i napišite broj u komentaru.")
    assert r["QA-LNG-01/blocker"] == []
    assert r["QA-LNG-02/blocker"] == []


def test_address_form_ti_detected():
    r = lang_result("Napiši u komentar koji okus voliš.")
    assert r["QA-LNG-02/blocker"]


def test_quote_verification():
    src = "Mikroniziran je,\n  stoga se savršeno otapa – bez grudica."
    assert quote_found("Mikroniziran je, stoga se savršeno otapa", src)
    assert not quote_found("Ovaj citat ne postoji na stranici.", src)


def test_instagram_is_never_fetched():
    f = Fetcher("test-agent")
    with pytest.raises(FetchRefused):
        f.get("https://www.instagram.com/gymbeamhr/")
    f.close()


def test_posts_yaml_date_is_accepted():
    import yaml

    from recipe.schemas.brief import InstagramEvidence

    data = yaml.safe_load("captured_at: 2026-11-27\nprofile_url: https://www.instagram.com/x/\nposts:\n"
                          "  - file: 01.png\n    url: https://www.instagram.com/x/p/abc/\n    caption: |\n      Tekst #tag\n")
    ev = InstagramEvidence.model_validate(data)
    assert ev.captured_at == "2026-11-27"


def test_posts_yaml_placeholder_rejected():
    from pydantic import ValidationError

    from recipe.schemas.brief import InstagramPostInput

    with pytest.raises(ValidationError):
        InstagramPostInput.model_validate({"file": "01.png", "url": "https://www.instagram.com/x/p/a/",
                                           "caption": "<paste caption here>"})
