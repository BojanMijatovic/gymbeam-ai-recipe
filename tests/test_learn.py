"""Self-tests for the learning loop (D32, S09): edit parsing, validation in code, apply + verify + restore."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
import yaml

from recipe import learn
from recipe.qa import checks
from recipe.util import read_yaml

ROOT = Path(__file__).resolve().parent.parent
DENY = read_yaml(ROOT / "rules" / "claims_denylist.yaml")
LANG = read_yaml(ROOT / "rules" / "croatian_language.yaml")
CAPTION_DIFF = """--- caption.original.txt
+++ caption.txt
@@ -1,3 +1,3 @@
 Kako provjeravamo kvalitetu? 🧪
-Svaka serija prolazi HPLC test u laboratoriju.
+Proizvođač navodi HPLC test u laboratoriju.
 Spremite objavu.
"""
CORPUS = ["Proizvođač navodi HPLC test u laboratoriju.", "Kreatin Creapure® iz Njemačke."]


def proposal(**kw) -> dict:
    base = {"kind": "denylist_pattern", "target": learn.DENYLIST, "title": "every batch tested", "rationale": "r",
            "pattern": r"\bsvak\w* serij\w*\b", "should_match": ["Svaka serija prolazi HPLC test."],
            "should_not_match": ["Proizvođač testira kreatin."], "evidence": ["SG-01"], "expected_effect": "e",
            "risk": "r", "use": None, "tier": None, "text": None}
    return {**base, **kw}


def test_edit_pairs_finds_changed_words():
    pairs = learn.edit_pairs(CAPTION_DIFF)
    assert len(pairs) == 1
    assert pairs[0]["removed_words"] == ["Svaka serija prolazi"]
    assert pairs[0]["added_words"] == ["Proizvođač navodi"]


@pytest.mark.parametrize("change, status, reason", [
    ({}, "validated", "0 matches"),
    ({"evidence": ["SG-99"]}, "rejected", "unknown signals"),
    ({"pattern": r"\bsvak(\w*"}, "rejected", "invalid regex"),
    ({"pattern": r"\bserija\b", "should_match": ["Svaka serija prolazi."]}, "validated", "0 matches"),
    ({"pattern": r"\bhplc\b", "should_match": ["Svaka serija prolazi HPLC test."]}, "rejected", "approved text"),
    ({"pattern": r"\bkreatin\w*", "should_match": ["Svaka serija kreatina."]}, "rejected", "must stay allowed"),
    ({"pattern": r"\bnajbolj\w*", "should_match": ["Najbolji kreatin."], "should_not_match": []}, "rejected",
     "already enforced by DN-06"),
    ({"should_match": ["Da li svaka serija prolazi test?"]}, "validated", "0 matches"),  # language hit ≠ covered
    ({"kind": "prompt_rule", "target": "prompts/production/copy.md", "pattern": None,
      "text": "Never say {{ x }} in a caption."}, "rejected", "template syntax"),
    ({"kind": "prompt_rule", "target": "prompts/production/copy.md", "pattern": None,
      "text": "Attribute certifications to the producer, never to the product itself."}, "validated", "not a duplicate"),
    ({"kind": "manual", "target": "templates/reel/reel.html.j2", "pattern": None, "text": "Bigger pack."}, "manual", ""),
])
def test_validate(change, status, reason):
    got, notes = learn.validate(proposal(**change), {"SG-01"}, CORPUS, DENY, LANG)
    assert got == status, notes
    assert reason in " ".join(notes)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    shutil.copytree(ROOT / "rules", tmp_path / "rules")
    (tmp_path / "prompts" / "production").mkdir(parents=True)
    shutil.copy2(ROOT / "prompts" / "production" / "copy.md", tmp_path / "prompts" / "production" / "copy.md")
    return tmp_path


def write_session(learning_dir: Path, proposals: list[dict]) -> None:
    sdir = learning_dir / "20261127-1500"
    sdir.mkdir(parents=True)
    (sdir / "signals.json").write_text(json.dumps({"counts": {"human_edit": 1, "qa_failure": 0, "reviewer_note": 0,
                                                             "retry": 0}, "by_check": [], "signals": []}))
    (sdir / "proposals.json").write_text(json.dumps({
        "session": "20261127-1500", "runs": [], "ai": True, "summary": "", "not_actionable": [], "effects": [],
        "proposals": [{"id": f"L-20261127-1500-{i:02d}", "status": "validated", "evidence_checks": ["QA-TRU-05"],
                       **p} for i, p in enumerate(proposals, 1)]}, ensure_ascii=False))


def test_apply_round_trip(repo: Path, tmp_path: Path):
    ldir = tmp_path / "learning"
    write_session(ldir, [proposal(),
                         proposal(kind="language_rule", target=learn.LANGUAGE, pattern=r"\bupotrijeb\w*", tier="prefer",
                                  use="koristiti", should_match=["Upotrijebite mjericu."]),
                         proposal(kind="prompt_rule", target="prompts/production/copy.md", pattern=None,
                                  text="Attribute certifications to the producer, never to the product itself.")])
    e1 = learn.apply("L-20261127-1500-01", ldir, repo)
    deny = read_yaml(repo / learn.DENYLIST)
    assert e1["change"] == "DN-11" and deny["rules"][-1]["learned_from"] == "L-20261127-1500-01"
    assert deny["rules_version"] == "1.1.0"
    hits = next(r for r in checks.check_truth(learn._TEST_POST, learn._copy_with("Svaka serija je testirana."), {}, {},
                                              deny, None) if r.check == "QA-TRU-03").details
    assert any(h.startswith("DN-11") for h in hits)

    learn.apply("L-20261127-1500-02", ldir, repo)
    assert any(v["use"] == "koristiti" for v in read_yaml(repo / learn.LANGUAGE)["vocabulary"])

    version = lambda: yaml.safe_load((repo / "prompts/production/copy.md").read_text(encoding="utf-8")  # noqa: E731
                                     .split("---", 2)[1])["version"].split(".")
    major, minor, _ = version()
    learn.apply("L-20261127-1500-03", ldir, repo)
    text = (repo / "prompts/production/copy.md").read_text(encoding="utf-8")
    assert version() == [major, str(int(minor) + 1), "0"]
    assert text.count("## Learned rules") == 1
    assert text.index("## Learned rules") < text.index("## Self-check")

    ledger = learn.load_ledger(ldir)
    assert [e["id"] for e in ledger] == [f"L-20261127-1500-0{i}" for i in (1, 2, 3)]
    with pytest.raises(learn.LearnError, match="applied"):
        learn.apply("L-20261127-1500-01", ldir, repo)


def test_apply_restores_file_when_verification_fails(repo: Path, tmp_path: Path):
    ldir = tmp_path / "learning"
    write_session(ldir, [proposal(pattern=r"\bnikad\b")])  # marked validated, but does not catch its example
    before = (repo / learn.DENYLIST).read_text(encoding="utf-8")
    with pytest.raises(learn.LearnError, match="does not report"):
        learn.apply("L-20261127-1500-01", ldir, repo)
    assert (repo / learn.DENYLIST).read_text(encoding="utf-8") == before
    assert learn.load_ledger(ldir) == []


def test_signals_and_baseline_from_a_gate_b_edit(tmp_path: Path):
    run = tmp_path / "runs" / "20261127-1600_demo"
    (run / "05_posts" / "P1").mkdir(parents=True)
    (run / "05_posts" / "P1" / "caption.edits.diff").write_text(CAPTION_DIFF, encoding="utf-8")
    (run / "manifest.json").write_text(json.dumps({"providers": {"llm": "claude_cli"}, "gates": {
        "A_plan": {"decision": "approved"},
        "B_posts": {"decision": "edited", "edits": [{"post": "P1", "diff": "05_posts/P1/caption.edits.diff"}]}}}))
    (run / "06_qa_report.json").write_text(json.dumps({"created_at": "2026-11-27T16:00:00+01:00", "posts": [
        {"id": "P1", "status": "passed", "results": [{"check": "QA-CRE-01", "severity": "major", "passed": False,
                                                       "message": "rubric", "details": []}],
         "top_improvement": "Bigger pack.", "rubric": {"notes": "n"}, "rubric_mean": 3.5, "retries": 0}]}))
    runs = learn.find_runs(runs_dir=tmp_path / "runs")
    sig = learn.collect_signals(runs)
    edit = next(s for s in sig["signals"] if s["type"] == "human_edit")
    assert edit["already_flagged_by_qa"] is False and edit["post"] == "P1"
    base = learn.baseline_proposals(sig, cited=set())
    assert base and base[0]["kind"] == "denylist_pattern"
    status, notes = learn.validate(base[0], {s["id"] for s in sig["signals"]}, CORPUS, DENY, LANG)
    assert status == "validated", notes

    ledger: list[dict] = [{"id": "L-x", "title": "t", "applied_at": "2026-11-27T15:00:00+01:00",
                           "evidence_checks": ["QA-CRE-01"]}]
    ledger[0]["baseline"] = {"failing": 2, "posts": 3}
    eff = learn.effects(ledger, runs)[0]
    assert (eff["before"], eff["after"]) == ("2/3 posts", "1/1 posts")


def test_manual_proposal_needs_a_done_note(repo: Path, tmp_path: Path):
    ldir = tmp_path / "learning"
    write_session(ldir, [{**proposal(kind="manual", target="templates/reel/reel.html.j2", pattern=None,
                                     text="Bigger pack."), "status": "manual"}])
    with pytest.raises(learn.LearnError, match="--done"):
        learn.apply("L-20261127-1500-01", ldir, repo)
    entry = learn.apply("L-20261127-1500-01", ldir, repo, manual_done="reel: pack 40 % of the frame")
    assert entry["change"] == "reel: pack 40 % of the frame" and entry["evidence_checks"] == ["QA-TRU-05"]


def test_revalidate_rechecks_open_proposals_and_keeps_history(repo: Path, tmp_path: Path):
    ldir = tmp_path / "learning"
    write_session(ldir, [{**proposal(), "status": "rejected", "validation": ["old verdict"]}])
    sdir = ldir / "20261127-1500"
    sig = json.loads((sdir / "signals.json").read_text())
    sig["signals"] = [{"id": "SG-01", "type": "qa_failure"}]
    (sdir / "signals.json").write_text(json.dumps(sig))
    data = learn.revalidate("20261127-1500", ldir, repo)
    p = data["proposals"][0]
    assert p["status"] == "validated" and p["history"][0]["validation"] == ["old verdict"]
