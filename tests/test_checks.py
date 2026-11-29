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


def test_typeset_keeps_separators_and_counts_on_their_line():
    from recipe.phases.production import typeset

    out = typeset({"headline": "Cologne List® · HPLC · IFS", "sub": "Kreatin: 3 činjenice", "items": ["Limun - limeta"]})
    assert out["headline"] == "Cologne List® · HPLC · IFS"   # no line can start with '·'; the ® name stays whole
    assert out["sub"] == "Kreatin: 3 činjenice"                    # '3' can't end a line alone
    assert out["items"] == ["Limun – limeta"]                       # spaced hyphen → en dash


def test_reel_numbering_includes_list_scenes():
    from recipe.phases.production import number_reel_scenes

    sds: list[dict] = [{"template": "T-scene_hook"}, {"template": "T-scene_fact", "label": "01"},
           {"template": "T-scene_list", "items": ["a", "b"]}, {"template": "T-scene_fact", "label": "02"},
           {"template": "T-scene_cta"}]
    number_reel_scenes(sds)
    assert [sd.get("label") for sd in sds] == [None, "01", "02", "03", None]
    assert sds[2]["bullets"] is True
    plain: list[dict] = [{"template": "T-scene_fact", "label": None}, {"template": "T-scene_list", "items": ["a"]}]
    number_reel_scenes(plain)                      # no numbered facts: lists keep their own 1–n numbers
    assert "bullets" not in plain[1] and plain[1].get("label") is None


def test_hook_promise_is_counted():
    from recipe.phases.production import promised_count

    assert promised_count("Kreatin: 3 činjenice") == 3
    assert promised_count("Tri razloga za kreatin") == 3
    assert promised_count("6 probavnih enzima") is None
    assert promised_count("Najmanje 22 g bjelančevina") is None


def test_editor_with_arguments(monkeypatch):
    from pathlib import Path

    from recipe.gates import editor_command

    monkeypatch.setenv("EDITOR", "code --wait")
    assert editor_command(Path("/tmp/p.json")) == ["code", "--wait", "/tmp/p.json"]
    monkeypatch.delenv("EDITOR")
    assert editor_command(Path("x.txt")) == ["nano", "x.txt"]


def test_site_css_colours_stay_palette_candidates():
    from recipe.phases.research import palette_candidates

    # 40 image sources with 6 colours each would fill the top 30; the site's main CSS colour must survive
    shares = {f"S{i}": {f"#{i:02X}{j:02X}40": 0.5 for j in range(6)} for i in range(40)}
    out = palette_candidates(shares, {"#FF4100": 28, "#E9E9E9": 24, "#123456": 1})
    hexes = [c["hex"] for c in out]
    assert "#FF4100" in hexes and "#E9E9E9" in hexes
    assert next(c for c in out if c["hex"] == "#FF4100")["sources"] == {"css": 0.528}


def test_transcribed_caption_is_an_assumption():
    from pydantic import ValidationError

    from recipe.phases.research import caption_status
    from recipe.schemas.brief import InstagramPostInput

    base = {"file": "01.png", "url": "https://www.instagram.com/x/p/a/", "caption": "Tekst"}
    assert InstagramPostInput.model_validate(base).caption_source == "copied"
    assert caption_status(base) == "VERIFIED"
    assert caption_status({**base, "caption_source": "transcribed"}) == "ASSUMPTION"
    with pytest.raises(ValidationError):
        InstagramPostInput.model_validate({**base, "caption_source": "guessed"})


def test_scene_durations_follow_reading_time():
    from recipe.phases.production import READ_S_BASE, READ_S_PER_WORD, scene_words, set_scene_durations
    from recipe.schemas.production import CopyOutput

    copy = CopyOutput.model_validate({
        "caption": {"hook": "h", "body": [], "cta": "c", "hashtags": []}, "alt_text": "a",
        "slides": [{"template": "T-scene_hook", "headline": "Koji okus?"},
                   {"template": "T-scene_list", "headline": "Okusi", "items": ["Banana", "Slani karamel", "Bez okusa"]},
                   {"template": "T-scene_cta", "headline": "Napišite broj u komentaru", "cta": "Komentirajte"}]})
    set_scene_durations(copy)
    durations = [s.duration_s for s in copy.slides]
    assert all(d is not None for d in durations)
    total = sum(d for d in durations if d is not None)
    assert 12 <= total <= 15.05                     # D42: 12–15 s reels
    for s in copy.slides:  # every scene gets at least its reading time
        assert (s.duration_s or 0) + 1e-6 >= READ_S_BASE + READ_S_PER_WORD * scene_words(s)


def test_text_image_collision_detected():
    texts = [{"text": "Spremite objavu i provjerite", "x": 64, "y": 790, "w": 520, "h": 120}]
    card = [{"src": "x.png", "x": 546, "y": 816, "box_w": 470, "box_h": 470, "is_logo": False}]
    assert checks.text_image_collisions(texts, card, "slide_01.png")
    texts[0]["w"] = 440  # the fixed cover sub-line width
    assert not checks.text_image_collisions(texts, card, "slide_01.png")


def test_typeset_keeps_numbers_units_and_hyphenated_words_together():
    from recipe.phases.production import typeset

    out = typeset({"headline": "≥ 22 g u 30 g", "body": "„Anti-Doping“, 70 %",
                   "items": ["1. čokoladni milkshake", "bijela čokolada - kokos"]})
    assert out["headline"] == "≥\u00a022\u00a0g u\u00a030\u00a0g"   # "u" (one letter) never ends a line
    assert "Anti‑Doping" in out["body"] and "70 %" in out["body"]
    assert out["items"] == ["čokoladni milkshake", "bijela čokolada – kokos"]  # spaced hyphen → en dash


def _review(mean_score: int):
    from recipe.schemas.qa import ReviewOutput

    r = dict.fromkeys(("goal_fit", "brand_fit", "hook", "clarity", "readability", "coherence"), mean_score)
    return ReviewOutput.model_validate({"claims": [], "language": [], "top_improvement": "none",
                                        "label": {"legible": True, "overlapped_or_cropped": False,
                                                  "wrong_variant_or_label": False, "note": ""},
                                        "rubric": {**r, "notes": ""}})


def test_competitor_evidence_and_plan_rule():
    import json
    from pathlib import Path

    import yaml
    from pydantic import ValidationError

    from recipe.phases.analysis import competitor_stats
    from recipe.phases.plan import check_plan
    from recipe.schemas.brief import BriefInput
    from recipe.schemas.plan import PlanOutput
    from recipe.settings import RULES_DIR

    brief = yaml.safe_load(Path("inputs/gymbeam-hr/brief.yaml").read_text(encoding="utf-8"))
    brief["competitors"] = [{"handle": "rival", "evidence_dir": "inputs/x/competitors/rival/"}]
    assert BriefInput.model_validate(brief).competitors[0].handle == "rival"
    brief["competitors"] = brief["competitors"] * 4
    with pytest.raises(ValidationError):
        BriefInput.model_validate(brief)                       # at most three competitors

    lang = yaml.safe_load((RULES_DIR / "croatian_language.yaml").read_text(encoding="utf-8"))
    posts = [{"caption": "Isprobajte novi okus! #rival", "hashtags": ["#rival"], "url": "https://www.instagram.com/rival/reel/a/",
              "is_collab": False},
             {"caption": "Spremite objavu 📌", "hashtags": [], "url": "https://www.instagram.com/rival/p/b/", "is_collab": True}]
    st = competitor_stats(posts, lang)
    assert st["instagram_posts_provided"] == 2 and st["format_from_url"]["reel"] == 1 and "css_top_colors" not in st

    plan = PlanOutput.model_validate(json.loads(Path("tests/fixtures/llm/plan.generate/main.json").read_text(encoding="utf-8")))
    args: tuple[PlanOutput, dict, dict, dict, set[str], dict, None] = (plan, {"post_count": 3, "goals": [], "formats_allowed": ["reel", "carousel", "image"], "products": []},
                   {}, {}, set(), {}, None)
    with_comp = [v for v in check_plan(*args, competition={"A-099"}) if "competition finding" in v]
    assert len(with_comp) == len(plan.posts)                  # every post must say how it differs
    assert not [v for v in check_plan(*args) if "competition finding" in v]


def test_gate_b_slide_edits_change_text_only():
    import json
    from pathlib import Path

    from recipe.phases.qa import apply_slide_edits, editable_slides
    from recipe.schemas.production import CopyOutput

    raw = json.loads(Path("tests/fixtures/llm/production.copy/P2.json").read_text(encoding="utf-8"))
    copy = CopyOutput.model_validate({k: raw[k] for k in ("caption", "slides", "alt_text", "gaps")})
    edited = editable_slides(copy, "P2")
    edited["slides"][0]["headline"] = "Koji okus prvo isprobavate?"
    new = apply_slide_edits(copy, edited)
    assert new.slides[0].headline == "Koji okus prvo isprobavate?"
    assert new.slides[0].items == copy.slides[0].items and new.caption == copy.caption
    broken = editable_slides(copy, "P2")
    broken["slides"][0]["template"] = "T-cta_end"
    with pytest.raises(ValueError):
        apply_slide_edits(copy, broken)
    with pytest.raises(ValueError):
        apply_slide_edits(copy, {"slides": []})


def test_small_text_on_brand_colour_passes_contrast():
    from recipe.render.engine import contrast, small_text_on

    assert round(contrast("#FFFFFF", "#FF4100"), 1) == 3.5            # white on GymBeam orange: large text only
    assert small_text_on("#FF4100", "#FFFFFF", "#000000", "#FFFFFF") == "#000000"
    assert small_text_on("#000000", "#FFFFFF", "#000000", "#FFFFFF") == "#FFFFFF"   # a passing choice is kept


def test_on_image_language_error_is_major():
    from recipe.phases.qa import review_results
    from recipe.schemas.qa import LanguageIssue

    review = _review(4)
    review.language = [LanguageIssue(where="slide2.body", span="anti-doping", issue="compound", fix="antidopinški",
                                     severity="minor"),
                       LanguageIssue(where="caption.hook", span="pogodnost", issue="word", fix="prikladnost",
                                     severity="minor")]
    res = {(r.check, r.severity): r for r in review_results({"format": "carousel"}, review, False, 3, 4.0)}
    assert not res[("QA-LNG-03", "major")].passed and "slide2.body" in res[("QA-LNG-03", "major")].details[0]
    assert [d for d in res[("QA-LNG-03", "minor")].details if "caption.hook" in d]


def test_retry_policy_and_best_of_score():
    from recipe.phases.qa import score, worth_retry

    rubric_only = [checks.CheckResult("QA-CRE-01", "major", False)]
    claim_major = [checks.CheckResult("QA-TRU-05", "major", False)]
    blocker = [checks.CheckResult("QA-TRU-03", "blocker", False)]
    assert not worth_retry(rubric_only)           # score below threshold alone → human decides at Gate B
    assert worth_retry(claim_major) and worth_retry(blocker)
    # a retry with a blocker never beats an original without one, even with a better rubric
    assert score([], _review(3)) < score(blocker, _review(5))
    assert score([], _review(4)) < score([], _review(3))


def test_brand_mask_is_whole_word():
    assert checks.mask("Just Whey u 30 g", ["Just Whey"]).strip() == "u 30 g"
    assert "Wheyja" in checks.mask("okus Just Wheyja", ["Just Whey"])


def test_product_card_must_not_cover_logo():
    logo = {"x": 64, "y": 1246, "box_w": 200, "box_h": 40, "is_logo": True}
    card = {"x": 64, "y": 686, "box_w": 600, "box_h": 600, "is_logo": False}
    assert checks.text_image_collisions([], [logo, card], "slide_02.png") == ["slide_02.png: a product card covers the logo"]
    assert checks.text_image_collisions([], [logo, {**card, "x": 416}], "slide_03.png") == []


# ---------------------------------------------------------------- D42: the brand's idiom and feed fit
def test_keyword_markup_becomes_one_accent_span():
    from recipe.render.engine import keyword_html

    assert str(keyword_html("Kako znate da je kreatin *čist*?")) == 'Kako znate da je kreatin <span class="kw">čist</span>?'
    assert str(keyword_html("<b>*x*</b> 3*")) == '&lt;b&gt;<span class="kw">x</span>&lt;/b&gt; 3'   # escaped, stray * dropped
    assert str(keyword_html(None)) == ""


def test_typeset_keeps_the_marker_only_in_headlines():
    from recipe.phases.production import typeset

    out = typeset({"headline": "Kreatin: *3* činjenice", "sub": "okus *banana*", "items": ["*Banana*"], "cta": "*Spremite*"})
    assert out["headline"].count("*") == 2 and out["sub"] == "okus banana" and out["items"] == ["Banana"]
    assert out["cta"] == "Spremite"
    assert "u\u00a0*ključ*" in typeset({"headline": "u *ključ*"})["headline"]   # a one-letter word still holds on


def _copy(slides, caption_body=None):
    from recipe.schemas.production import CopyOutput

    return CopyOutput.model_validate({"caption": {"hook": "Kratko 👇", "body": caption_body or [], "cta": "Spremite.",
                                                  "hashtags": ["#gymbeamhr", "#gbfit"]},
                                      "alt_text": "a", "slides": slides})


def test_copy_checks_enforce_photo_cover_product_on_every_slide_and_caption_length():
    from recipe.phases.production import check_copy

    post = {"format": "carousel", "format_spec": {"slides": 3}, "key_messages": []}
    assets = {"AS-002": {"kind": "packshot"}, "AS-003": {"kind": "packshot"}, "AS-004": {"kind": "lifestyle"}}
    facts: dict[str, dict] = {"F-001": {}}
    bad = _copy([{"template": "T-cover_hook", "headline": "Kako znate da je kreatin čist?", "asset": "AS-002"},
                 {"template": "T-fact_card", "label": "1", "headline": "Svaka *serija* testirana", "refs": ["F-001"]},
                 {"template": "T-cta_end", "headline": "*Spremite* i *podijelite*", "asset": "AS-002"}],
                [{"text": "x" * 600, "refs": ["F-001"], "kind": "fact"}])
    v = " | ".join(check_copy(bad, post, facts, {}, assets, 5, caption_max=500))
    assert "must be T-photo_cover" in v                          # a usable photo exists → photo cover
    assert "must mark its keyword" in v                          # the cover headline has no *keyword*
    assert "product is on every slide" in v                      # fact card without a product asset
    assert "at most one keyword" in v                            # two marked phrases
    assert "brand's maximum is 500" in v
    good = _copy([{"template": "T-photo_cover", "headline": "Kako znate da je kreatin *čist*?", "asset": "AS-004"},
                  {"template": "T-fact_card", "label": "1", "headline": "Svaka *serija* testirana", "refs": ["F-001"],
                   "asset": "AS-002"},
                  {"template": "T-cta_end", "headline": "Čisti kreatin, *bez punila*", "asset": "AS-003"}],
                 [{"text": "Svaka serija se testira.", "refs": ["F-001"], "kind": "fact"}])
    assert check_copy(good, post, facts, {}, assets, 5, caption_max=500) == []
    packshot_cover = good.model_copy(deep=True)
    packshot_cover.slides[0].asset = "AS-002"
    assert any("needs a lifestyle photo" in x for x in check_copy(packshot_cover, post, facts, {}, assets, 5))


def test_reel_checks_filler_scene_and_one_packshot_everywhere():
    from recipe.phases.production import check_copy, set_scene_durations

    post = {"format": "reel", "format_spec": {}, "key_messages": []}
    assets = {"AS-002": {"kind": "packshot"}, "AS-003": {"kind": "packshot"}}
    reel = _copy([{"template": "T-scene_hook", "headline": "Kreatin *bez punila*", "asset": "AS-002"},
                  {"template": "T-scene_chips", "headline": "Bez okusa ili *s okusom*",
                   "items": ["Bez okusa", "Limun-limeta", "Mango-marakuja"], "asset": "AS-002", "refs": ["F-001"]},
                  {"template": "T-scene_product", "headline": "100 % *Kreatin*", "asset": "AS-002"},
                  {"template": "T-scene_cta", "headline": "Odaberite *okus*", "cta": "Link u opisu profila"}])
    set_scene_durations(reel)
    v = " | ".join(check_copy(reel, post, {"F-001": {}}, {}, assets, 5))
    assert "filler" in v and "asset AS-002 is on 3 of 3" in v
    assert 12 <= sum(s.duration_s for s in reel.slides) <= 15.05


def test_voice_examples_skip_promotions_health_wording_and_partner_posts():
    import yaml

    from recipe.phases.production import voice_examples
    from recipe.settings import RULES_DIR

    deny = yaml.safe_load((RULES_DIR / "claims_denylist.yaml").read_text(encoding="utf-8"))
    voice = {"caption_chars_min": 20, "caption_chars_max": 120}
    base = {"author": "brand", "is_collab": False, "caption_status": "ASSUMPTION"}
    posts = [{**base, "id": "IG-01", "caption": "Black Friday je tu! Popusti do -80 % na sve. 🛒"},
             {**base, "id": "IG-02", "caption": "Med s prirodnim antibakterijskim djelovanjem. 🍯 Ništa drugo."},
             {**base, "id": "IG-03", "caption": "Pumpkin spice, bilo je zabavno. Ali Božić je preuzeo glavnu riječ. 🎄"},
             {**base, "id": "IG-04", "author": "partner", "caption": "Moj omiljeni okus ove sezone, probajte ga. ✨"},
             {**base, "id": "IG-05", "caption_status": "VERIFIED", "caption": "Tri maslaca. Jedna preukusna sezona. 🥄"}]
    out = voice_examples(posts, "brand", voice, deny)
    assert [e["id"] for e in out] == ["IG-05", "IG-03"]           # pasted captions first; no promo, health or partner


def test_photo_edge_samples_the_top_edge(tmp_path):
    from PIL import Image

    from recipe.phases.production import photo_edge

    im = Image.new("RGB", (300, 300), (220, 214, 210))
    im.paste((20, 20, 20), (0, 150, 300, 300))
    im.save(tmp_path / "p.png")
    edge = photo_edge(str(tmp_path / "p.png"), 3)
    assert edge == {"top": ["#DCD6D2"] * 3, "dark": False}


def test_text_over_a_full_width_photo_is_not_a_collision():
    texts = [{"text": "KAKO ZNATE", "x": 64, "y": 146, "w": 900, "h": 200}]
    photo = {"src": "p.png", "x": 0, "y": 270, "box_w": 1080, "box_h": 1080, "is_logo": False, "is_photo": True}
    assert checks.text_image_collisions(texts, [photo], "slide_01.png") == []
    assert checks.text_image_collisions(texts, [{**photo, "is_photo": False}], "slide_01.png")


def test_reel_words_appear_one_by_one_and_units_keep_their_case():
    from recipe.render.engine import keyword_html, words_html

    html = str(words_html("Kreatin *bez punila*?", 1.0))
    assert html.count('class="w') == 3 and html.count('class="w pop"') == 2       # both keyword words pop in
    assert 'animation-delay: 1.12s' in html and '<span class="kw">punila</span>?' in html
    assert '<span class="nt">g</span>' in str(keyword_html("Najmanje *22 g* bjelančevina"))   # not "22 G"
    assert '<span class="nt">' not in str(keyword_html("200 mesh"))


def test_keyword_on_the_brand_colour_differs_from_the_headline():
    from recipe.render.engine import base_vars

    def tokens(on_brand):
        return {"colors": {k: {"hex": v} for k, v in {"brand": "#FF4100", "ink": "#000000", "paper": "#FFFFFF",
                                                        "neutral": "#E9E9E9", "on_brand": on_brand, "on_ink": "#FFFFFF"}.items()},
                "typography": {"files": {"Inter": "templates/fonts/Inter-Variable.ttf"}, "heading_family": "Inter",
                               "heading_weight": 800, "body_weight": 400}}
    white, black = base_vars(tokens("#FFFFFF"), None, 1, 1)["c"], base_vars(tokens("#000000"), None, 1, 1)["c"]
    assert (white["text_on_accent"], white["kw_on_accent"]) == ("#FFFFFF", "#000000")
    assert (black["text_on_accent"], black["kw_on_accent"]) == ("#000000", "#FFFFFF")


def test_language_list_runs_before_qa_in_copy_and_plan():
    import json
    from pathlib import Path

    import yaml

    from recipe.phases.plan import check_plan
    from recipe.phases.production import check_copy
    from recipe.schemas.plan import PlanOutput
    from recipe.settings import RULES_DIR

    lang = yaml.safe_load((RULES_DIR / "croatian_language.yaml").read_text(encoding="utf-8"))
    copy = _copy([{"template": "T-cover_hook", "headline": "Što je u mjerici Just *Wheyja*?"}],
                 [{"text": "Svaka serija neovisno se testira.", "refs": ["F-001"], "kind": "fact"}])
    post = {"format": "image", "format_spec": {}, "key_messages": []}
    v = " | ".join(check_copy(copy, post, {"F-001": {}}, {}, {}, 5, lang=lang))
    assert "Wheyja" in v and "neovisno se testira" in v and "Croatian language list" in v
    raw = json.loads(Path("tests/fixtures/llm/plan.generate/main.json").read_text(encoding="utf-8"))
    raw["posts"][0]["concept_title_hr"] = "Koji okus Just Wheyja prvi isprobavate?"
    args: tuple[PlanOutput, dict, dict, dict, set[str], dict, None] = (PlanOutput.model_validate(raw), {"post_count": 3, "goals": [], "formats_allowed": ["reel", "carousel", "image"],
                                                    "products": []}, {}, {}, set(), {}, None)
    assert any("P1: concept_title_hr: 'Wheyja'" in x for x in check_plan(*args, lang=lang))
    assert not any("Wheyja" in x for x in check_plan(*args))       # without the list, no language finding


def test_posting_times_are_decoded_from_links_and_suggest_slots():
    from recipe.phases.analysis import posting_times
    from recipe.phases.qa import suggested_slots
    from recipe.util import media_time

    t = media_time("https://www.instagram.com/gymbeamhr/reel/DgQK3B4AZ1p/")
    assert t is not None
    assert (t.year, t.month, t.day, t.hour, t.minute) == (2026, 11, 27, 18, 2)
    posts = [{"url": "https://www.instagram.com/gymbeamhr/reel/DgQK3B4AZ1p/", "is_collab": False},     # 18:02
             {"url": "https://www.instagram.com/gymbeamhr/reel/DgNl-nPB0ZC/", "is_collab": False},     # 18:01
             {"url": "https://www.instagram.com/gymbeamhr/p/DgMoJEXlyzs/", "is_collab": False},        # 09:00
             {"url": "https://www.instagram.com/zanamari/p/DgSCuv9DD_N/", "is_collab": True}]          # partner: skipped
    pt = posting_times(posts)
    assert pt is not None
    assert pt["posts"] == 3 and pt["reel_hours"] == {"18:00": 2} and pt["post_hours"] == {"09:00": 1}
    slots = suggested_slots([{"id": "P1", "format": "carousel"}, {"id": "P2", "format": "reel"}], pt)
    assert slots["P2"]["day"] == 1 and slots["P2"]["time"] == "18:00"          # posted first, so P1 leads the grid
    assert slots["P1"] == {"day": 2, "time": "09:00", "basis": "glavni termin brenda: 1 od 3 objava u 09:00"}


def test_caption_range_is_measured_from_the_brands_own_captions():
    from recipe.phases.analysis import caption_range

    lengths = [76, 79, 149, 168, 195, 230, 261, 270, 321, 426, 594, 639]       # the demo brand's own captions
    posts = [{"caption": "x" * n, "is_collab": False} for n in lengths] + [{"caption": "y" * 2000, "is_collab": True}]
    assert caption_range(posts) == (150, 450)                                  # partners' captions do not count
    assert caption_range(posts[:5]) is None                                    # too few to measure: keep the analysis's


def test_a_fact_value_cannot_claim_more_suitability_than_its_quote():
    from recipe.phases.research import value_within_quote

    assert value_within_quote("pogodno za vegane; nije životinjskog podrijetla",
                              "Kreatin nije životinjskog podrijetla") == "Kreatin nije životinjskog podrijetla"
    assert value_within_quote("pogodno za vegane", "Proizvod je pogodan za vegane") == "pogodno za vegane"
    assert value_within_quote("200 mesh", "Mikronizirani 200 mesh") == "200 mesh"        # no suitability claim: unchanged


def test_a_trademarked_name_never_breaks_across_lines():
    from recipe.phases.production import typeset

    out = typeset({"headline": "Uvršteno na *Cologne List®*", "items": ["Uvršteno na Cologne List®"]})
    assert "Cologne List®" in out["headline"] and out["items"] == ["Uvršteno na Cologne List®"]
    assert typeset({"headline": "Testirano metodom HPLC"})["headline"] == "Testirano metodom HPLC"


def test_ai_caption_findings_settled_only_when_their_text_is_gone():
    from recipe.phases.qa import settle_caption_findings

    row: dict = {"check": "QA-TRU-05", "severity": "major", "passed": False, "message": "other claim issues", "target": "copy",
           "details": ["caption.body[3]: goes beyond F-031 ('100 % mikronizirani kreatin monohidrat (200 mesh), pogodan za vegane.')",
                       "slide6.items[5]: same ('Pogodno za vegane')"]}
    edited = "100 % mikronizirani kreatin monohidrat (200 mesh). Kreatin nije životinjskog podrijetla."
    out = settle_caption_findings(row, edited)
    assert out["superseded"] == [row["details"][0]] and out["details"] == [row["details"][1]] and not out["passed"]
    lng = {"check": "QA-LNG-03", "severity": "minor", "passed": False, "message": "proofreading (minor)", "target": "copy",
           "details": ["caption.cta: 'da vam provjera bude pri ruci' → 'kako bi vam provjera bila pri ruci' (da + present)"]}
    assert settle_caption_findings(lng, "Spremite objavu kako bi vam provjera bila pri ruci!")["passed"] is True
    assert settle_caption_findings(lng, "Spremite objavu da vam provjera bude pri ruci!")["passed"] is False   # still there


def test_any_fact_value_word_missing_from_the_quote_falls_back_to_the_quote():
    from recipe.phases.research import value_within_quote

    q = "Sirutka obrađena membranskim postupkom dobro se otapa"
    assert value_within_quote("dobro se otapa, glatka tekstura", q) == q            # 'glatka tekstura' is not on the page
    assert value_within_quote("najmanje 22 g", "Jedna mjerica od 30 g sadrži najmanje 22 g bjelančevina") == "najmanje 22 g"


def test_ai_caption_finding_settled_when_the_suggested_fix_is_in():
    from recipe.phases.qa import settle_caption_findings

    row = {"check": "QA-LNG-03", "severity": "minor", "passed": False, "message": "proofreading (minor)", "target": "copy",
           "details": ["caption.body[1]: 'Objedinjuje tri izvora' → 'Just Whey objedinjuje tri izvora' (no subject)"]}
    assert settle_caption_findings(row, "Just Whey objedinjuje tri izvora bjelančevina.")["passed"] is True
    assert settle_caption_findings(row, "Mjerica. Objedinjuje tri izvora bjelančevina.")["passed"] is False


def test_a_human_fact_needs_its_quote_on_the_saved_page(tmp_path):
    import json

    import yaml

    from recipe.phases.research import add_human_fact

    (tmp_path / "02_sources" / "web").mkdir(parents=True)
    (tmp_path / "rules_snapshot").mkdir()
    (tmp_path / "02_sources" / "web" / "p.md").write_text("Pogodno\nza vegane\nKreatin nije životinjskog podrijetla",
                                                         encoding="utf-8")
    (tmp_path / "02_sources" / "index.json").write_text(json.dumps({"sources": [
        {"id": "S-005", "type": "web", "url": "https://gymbeam.hr/kreatin1.html", "text_path": "02_sources/web/p.md"}]}))
    (tmp_path / "rules_snapshot" / "fact_attributes.yaml").write_text(yaml.safe_dump(
        {"attributes": {"diet": {"usable_in_copy": True}}}))
    (tmp_path / "facts.json").write_text(json.dumps({"facts": [{"id": "F-031", "subject": "kreatin1", "attribute": "diet",
                                                                "value": "x", "quote": "x"}]}))
    fact = add_human_fact(tmp_path, "kreatin1", "diet", "Pogodno za vegane", "pogodno za vegane")
    assert fact["id"] == "F-032" and fact["method"] == "human" and fact["status"] == "VERIFIED"
    with pytest.raises(ValueError):
        add_human_fact(tmp_path, "kreatin1", "diet", "Pogodno za vegetarijance i vegane")      # not on the page
    with pytest.raises(ValueError):
        add_human_fact(tmp_path, "kreatin1", "diet", "Pogodno za vegane", "pogodno za vegane")  # already there


def test_gate_b_slide_edit_can_set_a_slides_sources():
    import json
    from pathlib import Path

    from recipe.phases.qa import apply_slide_edits, editable_slides
    from recipe.schemas.production import CopyOutput

    raw = json.loads(Path("tests/fixtures/llm/production.copy/P1.json").read_text(encoding="utf-8"))
    copy = CopyOutput.model_validate({k: raw[k] for k in ("caption", "slides", "alt_text", "gaps")})
    edited = editable_slides(copy, "P1")
    assert "refs" in edited["slides"][1]
    edited["slides"][1]["refs"] = ["F-026", "F-097"]
    assert apply_slide_edits(copy, edited).slides[1].refs == ["F-026", "F-097"]


def test_publishing_calendar_has_one_event_per_slot_in_utc():
    from datetime import date

    from recipe.phases.qa import publishing_calendar

    posts = [{"id": "P1", "format": "carousel", "goal": "saves", "concept_title_hr": "Što znači „provjereno“?"},
             {"id": "P2", "format": "image", "goal": "comments", "concept_title_hr": "Koji okus, prvi?"}]
    slots = {"P1": {"day": 2, "time": "18:00", "basis": "glavni termin"}, "P2": {"day": 1, "time": "09:00", "basis": "x"}}
    ics = publishing_calendar(posts, slots, {"P1": "objava_1_karusel", "P2": "objava_2_slika"}, date(2026, 11, 30))
    assert ics.count("BEGIN:VEVENT") == 2 and ics.startswith("BEGIN:VCALENDAR") and ics.endswith("END:VCALENDAR\r\n")
    assert "DTSTART:20261201T170000Z" in ics            # 18:00 in Zagreb on day 2 (CET, UTC+1)
    assert "DTSTART:20261130T080000Z" in ics and "Koji okus\\, prvi?" in ics and "odgovorite na prve komentare" in ics


def test_calendar_lines_are_folded_at_75_octets():
    from datetime import date

    from recipe.phases.qa import publishing_calendar

    posts = [{"id": "P1", "format": "reel", "goal": "comments", "concept_title_hr": "Č" * 60}]
    ics = publishing_calendar(posts, {"P1": {"day": 1, "time": "18:00", "basis": "ž" * 80}}, {"P1": "x"}, date(2026, 11, 30))
    assert all(len(line.encode("utf-8")) <= 75 for line in ics.split("\r\n"))
    assert ics.replace("\r\n ", "").count("Č" * 60) == 1          # unfolding restores the text


def test_typeset_keeps_a_percentage_with_its_word():
    from recipe.phases.production import typeset

    out = typeset({"body": "Samo 100% Kreatin – GymBeam: 100 % mikronizirani kreatin, 70 % više."})
    assert "100% Kreatin" in out["body"]                    # unattended run 20261129-1123 split '100% / Kreatin'
    assert "100 % mikronizirani" in out["body"] and "70 % više" in out["body"]


def test_a_post_is_named_by_its_finished_cover_not_the_plan():
    from datetime import date

    from recipe.phases.production import final_title
    from recipe.phases.qa import publishing_calendar

    copy = {"slides": [{"headline": "Zadovoljava li standarde *IFS · ISO*?"}, {"headline": "x"}]}
    assert final_title(copy) == "Zadovoljava li standarde IFS · ISO?"
    post = {"id": "P1", "format": "carousel", "goal": "saves", "concept_title_hr": "Plan title"}
    ics = publishing_calendar([post], {"P1": {"day": 1, "time": "18:00", "basis": "b"}}, {"P1": "objava_1_karusel"},
                              date(2026, 11, 30), titles={"P1": "4 provjere prije kupnje kreatina"})
    assert "SUMMARY:Objava 1 (karusel): 4 provjere prije kupnje kreatina" in ics and "Plan title" not in ics


def test_the_reviewer_sees_the_caption_that_will_be_published(tmp_path):
    from recipe.phases.qa import delivered_caption, review_inputs

    copy = {"caption": {"hook": "AI hook", "body": [{"text": "b", "refs": ["F-1"]}], "cta": "c", "hashtags": []},
            "slides": [{"template": "T-fact_card", "refs": ["F-2"]}], "alt_text": "a"}
    facts = {"F-1": {"id": "F-1"}, "F-2": {"id": "F-2"}, "F-3": {"id": "F-3"}}
    shown, seen = review_inputs(copy, facts, None)                  # no edit: the AI's caption, referenced facts only
    assert shown["caption"]["hook"] == "AI hook" and [f["id"] for f in seen] == ["F-1", "F-2"]
    shown, seen = review_inputs(copy, facts, "Edited caption")      # Gate B edit: the published text, every fact
    assert shown["caption"] == {"text": "Edited caption"} and len(seen) == 3

    assert delivered_caption(tmp_path) is None                      # never edited
    (tmp_path / "caption.ai.txt").write_text("AI text\n", encoding="utf-8")
    (tmp_path / "caption.txt").write_text("AI text\n", encoding="utf-8")
    assert delivered_caption(tmp_path) is None                      # edited back to the AI's text
    (tmp_path / "caption.txt").write_text("Human text\n", encoding="utf-8")
    assert delivered_caption(tmp_path) == "Human text"


def test_the_qa_report_says_whether_the_ai_read_the_edited_caption():
    from recipe.phases.qa import render_report

    post = {"id": "P1", "concept": "c", "status": "passed", "retries": 0, "rubric_mean": 4.0, "results": [],
            "top_improvement": "t"}
    run = {"llm_calls": 0, "api_seconds": 0, "cost_usd": 0, "models": []}
    report = {"created_at": "2026-11-28T21:38", "updated_at": "2026-11-29T13:00", "run": run,
              "gate_b_edits": [{"post": "P1", "diff": "05_posts/P1/caption.edits.diff"}],
              "posts": [{**post, "caption_reviewed": True}]}
    text = render_report(report)
    assert "the AI review above read this caption" in text and "predate" not in text
    assert "updated 2026-11-29T13:00" in text
    report["posts"] = [{**post, "caption_reviewed": False}]
    assert "predate this edit" in render_report(report)
