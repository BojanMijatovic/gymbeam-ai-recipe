"""Learning loop (D32, docs/10_specs/S09_learning.md).

`recipe learn propose`
    Code collects signals from finished runs: gate edit diffs, failed QA checks, reviewer notes, retries.
    One AI call turns them into at most six proposals. Code then validates every proposal: a regex must catch
    its own evidence and must not match any copy that was approved. A human reads learning/<session>/proposals.md.
`recipe learn apply <ID>`
    Applies one validated proposal to rules/ or prompts/ and re-checks it through the real QA engine (the file
    is restored if that fails). It then bumps the rules or prompt version and records the change in
    learning/ledger.yaml.

The next `propose` reports how often the targeted checks failed before and after each applied change.
"""

from __future__ import annotations

import difflib
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml
from jinja2 import Environment

from recipe.qa import checks
from recipe.schemas.learn import LearnOutput
from recipe.settings import REPO_ROOT, RUNS_DIR, Settings
from recipe.util import now_iso, read_json, read_yaml, write_json_atomic, write_text_atomic

LEARNING_DIR = REPO_ROOT / "learning"
DENYLIST = "rules/claims_denylist.yaml"
LANGUAGE = "rules/croatian_language.yaml"
PROMPT_TARGETS = {
    "prompts/plan/generate.md": "plan: goal, format, concept and key messages per post",
    "prompts/production/copy.md": "production: Croatian caption and slide/scene texts",
    "prompts/qa/review.md": "QA: vision reviewer (claims, language, label, creative rubric)",
    "prompts/analysis/visual.md": "analysis: Instagram screenshots and product images",
    "prompts/analysis/synthesis.md": "analysis: findings and brand tokens",
    "prompts/research/extract_facts.md": "research: facts with verbatim quotes",
}
STATUS_ICON = {"validated": "✅ validated", "rejected": "⛔ rejected by code", "manual": "🛠 manual (developer)",
               "applied": "✔ applied"}
_TEST_POST = {"product": "learn-check", "format": "image"}


class LearnError(RuntimeError):
    """A proposal cannot be applied."""


# ------------------------------------------------------------------ runs and edits
def find_runs(include_stub: bool = False, runs_dir: Path = RUNS_DIR) -> list[Path]:
    """Runs with a QA report; stub runs replay fixtures, so they are skipped as signal sources by default."""
    out: list[Path] = []
    if not runs_dir.exists():
        return out
    for d in sorted(p for p in runs_dir.iterdir() if p.is_dir()):
        if not (d / "06_qa_report.json").exists() or not (d / "manifest.json").exists():
            continue
        if not include_stub and read_json(d / "manifest.json").get("providers", {}).get("llm") == "stub":
            continue
        out.append(d)
    return out


_JSON_KEY = re.compile(r'^\s*"[\w.]+":\s*')


def _clean(line: str) -> str:
    return _JSON_KEY.sub("", line).strip().rstrip(",").strip('"').strip()


def edit_pairs(diff: str) -> list[dict[str, Any]]:
    """Unified diff → removed/added line pairs, with the changed words of each pair."""
    pairs: list[dict[str, Any]] = []
    minus: list[str] = []
    plus: list[str] = []

    def flush() -> None:
        for i in range(max(len(minus), len(plus))):
            a = minus[i] if i < len(minus) else ""
            b = plus[i] if i < len(plus) else ""
            if a == b:
                continue
            aw, bw = a.split(), b.split()
            ops = difflib.SequenceMatcher(a=aw, b=bw, autojunk=False).get_opcodes()
            pairs.append({"removed": a, "added": b,
                          "removed_words": [" ".join(aw[i1:i2]) for op, i1, i2, _, _ in ops if op in ("replace", "delete")],
                          "added_words": [" ".join(bw[j1:j2]) for op, _, _, j1, j2 in ops if op in ("replace", "insert")]})
        minus.clear()
        plus.clear()

    for line in diff.splitlines():
        if line.startswith(("---", "+++", "@@")):
            flush()
        elif line.startswith("-"):
            if plus:
                flush()
            minus.append(_clean(line[1:]))
        elif line.startswith("+"):
            plus.append(_clean(line[1:]))
        else:
            flush()
    flush()
    return pairs


def _quotes(text: str) -> list[str]:
    found = re.findall(r"'([^']{6,})'|\"([^\"]{6,})\"|„([^“]{6,})“", text)
    return [q.strip().lower() for groups in found for q in groups if q]


# ------------------------------------------------------------------ signals
def collect_signals(runs: list[Path]) -> dict[str, Any]:
    signals: list[dict[str, Any]] = []
    by_check: dict[str, dict[str, Any]] = {}

    def add(sig: dict[str, Any]) -> None:
        signals.append({"id": f"SG-{len(signals) + 1:02d}", **sig})

    for run in runs:
        manifest = read_json(run / "manifest.json")
        qa = read_json(run / "06_qa_report.json")
        failed_text = {p["id"]: " ".join(r["message"] + " " + " ".join(r.get("details", []))
                                         for r in p["results"] if not r["passed"]).lower() for p in qa["posts"]}

        edits: list[tuple[str, str | None, Path]] = []
        gate_a = manifest["gates"].get("A_plan") or {}
        if gate_a.get("edits_diff"):
            edits.append(("A_plan", None, run / gate_a["edits_diff"]))
        for e in (manifest["gates"].get("B_posts") or {}).get("edits") or []:
            edits.append(("B_posts", e["post"], run / e["diff"]))
        for gate, post, path in edits:
            if not path.exists():
                continue
            scope = [failed_text.get(post, "")] if post else list(failed_text.values())
            for pair in edit_pairs(path.read_text(encoding="utf-8")):
                flagged = any(w.lower() in t for w in pair["removed_words"] if len(w) > 3 for t in scope)
                add({"type": "human_edit", "run": run.name, "gate": gate, "post": post, **pair,
                     "already_flagged_by_qa": flagged})

        for p in qa["posts"]:
            for r in p["results"]:
                if r["passed"]:
                    continue
                add({"type": "qa_failure", "run": run.name, "post": p["id"], "concept": p.get("concept"),
                     "check": r["check"], "severity": r["severity"], "message": r["message"],
                     "details": [d[:400] for d in (r.get("details") or [])[:4]]})
                c = by_check.setdefault(r["check"], {"check": r["check"], "severity": set(), "posts": set(), "runs": set()})
                c["severity"].add(r["severity"])
                c["posts"].add(f"{run.name}/{p['id']}")
                c["runs"].add(run.name)
            if p.get("top_improvement"):
                add({"type": "reviewer_note", "run": run.name, "post": p["id"], "rubric_mean": p.get("rubric_mean"),
                     "top_improvement": p["top_improvement"][:600],
                     "notes": ((p.get("rubric") or {}).get("notes") or "")[:600]})
            if p.get("retries"):
                add({"type": "retry", "run": run.name, "post": p["id"], "retries": p["retries"], "kept": p.get("kept")})

    counted = [{"check": c["check"], "severity": "/".join(sorted(c["severity"])), "posts": len(c["posts"]),
                "runs": len(c["runs"])} for c in by_check.values()]
    counted.sort(key=lambda c: (-c["posts"], c["check"]))
    kinds = {k: sum(1 for s in signals if s["type"] == k) for k in ("human_edit", "qa_failure", "reviewer_note", "retry")}
    return {"created_at": now_iso(), "runs": [r.name for r in runs], "counts": kinds, "by_check": counted,
            "signals": signals}


def approved_corpus(runs: list[Path]) -> list[str]:
    """Copy that was delivered and not quoted by any failed check: a new pattern must not match any of it."""
    texts: set[str] = set()
    for run in runs:
        for p in read_json(run / "06_qa_report.json")["posts"]:
            if p["status"] == "blocked":
                continue
            d = run / "05_posts" / p["id"]
            fails = " ".join(r["message"] + " " + " ".join(r.get("details") or [])
                             for r in p["results"] if not r["passed"]).lower()
            quoted = _quotes(fails)
            segs: list[tuple[str, str]] = []
            if (d / "copy.json").exists():
                segs += [(w, t) for w, t in checks.all_texts(read_json(d / "copy.json")) if w.startswith("slide")]
            if (d / "caption.txt").exists():
                segs += [("caption", ln) for ln in (d / "caption.txt").read_text(encoding="utf-8").splitlines()]
            for where, text in segs:
                low = text.strip().lower()
                if len(low) < 6 or (where != "caption" and re.search(rf"\b{re.escape(where)}\b", fails)):
                    continue
                if any(low[:40] in q or q[:40] in low for q in quoted):
                    continue
                texts.add(text.strip())
    return sorted(texts)


# ------------------------------------------------------------------ validation
def _rules(repo: Path) -> tuple[dict, dict]:
    return read_yaml(repo / DENYLIST), read_yaml(repo / LANGUAGE)


def _existing_hits(text: str, kind: str, deny: dict, lang: dict) -> list[str]:
    """Rules of the same kind that already catch the text (a denylist example may contain any word form)."""
    if kind == "denylist_pattern":
        t = checks.mask(text, deny["product_name_allowlist"])
        return [r["id"] for r in deny["rules"] if any(re.search(p, t, re.I) for p in r["patterns"])]
    t = checks.mask(text, lang["brand_terms"])
    return [f"language rule '{r['use']}'" for r in lang["vocabulary"] if re.search(r["pattern"], t, re.I)]


def validate(p: dict[str, Any], signal_ids: set[str], corpus: list[str], deny: dict, lang: dict,
             repo: Path = REPO_ROOT) -> tuple[str, list[str]]:
    unknown = [e for e in p.get("evidence", []) if e not in signal_ids]
    if not p.get("evidence") or unknown:
        return "rejected", [f"cites unknown signals: {', '.join(unknown)}" if unknown else "no evidence"]
    kind = p["kind"]
    if kind == "manual":
        return "manual", ["needs a developer (template, layout or code); the tool does not apply it"]
    if kind == "prompt_rule":
        text = (p.get("text") or "").strip()
        if p["target"] not in PROMPT_TARGETS:
            return "rejected", [f"unknown prompt {p['target']}"]
        if not 10 <= len(text) <= 400:
            return "rejected", ["a prompt rule must be 10–400 characters"]
        if any(tok in text for tok in ("{{", "{%", "{#")):
            return "rejected", ["template syntax is not allowed in a learned rule"]
        if text.lower()[:60] in (repo / p["target"]).read_text(encoding="utf-8").lower():
            return "rejected", ["already in the prompt"]
        return "validated", ["prompt exists, no template syntax, not a duplicate"]

    expected = DENYLIST if kind == "denylist_pattern" else LANGUAGE
    if p["target"] != expected:
        return "rejected", [f"target must be {expected}"]
    if kind == "language_rule" and (not p.get("use") or p.get("tier") not in ("deny", "prefer")):
        return "rejected", ["a language rule needs `use` and `tier`"]
    try:
        rx = re.compile(p.get("pattern") or "", re.I)
    except re.error as exc:
        return "rejected", [f"invalid regex: {exc}"]
    if not p.get("pattern") or not p.get("should_match"):
        return "rejected", ["needs a pattern and at least one should_match example"]
    terms = deny["product_name_allowlist"] if kind == "denylist_pattern" else lang["brand_terms"]
    hit = lambda s: rx.search(checks.mask(s, terms))  # noqa: E731
    if missed := [s for s in p["should_match"] if not hit(s)]:
        return "rejected", [f"does not catch its own example: „{missed[0][:90]}“"]
    if wrong := [s for s in p.get("should_not_match", []) if hit(s)]:
        return "rejected", [f"matches an example that must stay allowed: „{wrong[0][:90]}“"]
    if fp := [s for s in corpus if hit(s)]:
        return "rejected", [f"would block {len(fp)} approved text(s), e.g. „{fp[0][:90]}“"]
    covered = [_existing_hits(s, kind, deny, lang) for s in p["should_match"]]
    if all(covered):
        return "rejected", [f"already enforced by {', '.join(sorted({h for c in covered for h in c}))}"]
    return "validated", [f"catches its {len(p['should_match'])} example(s); 0 matches in {len(corpus)} approved texts"]


def baseline_proposals(sig: dict[str, Any], cited: set[str]) -> list[dict[str, Any]]:
    """Without AI (or for edits the AI did not cite): a caption phrase a human removed and QA missed → candidate."""
    out = []
    for s in sig["signals"]:
        if s["type"] != "human_edit" or s["gate"] != "B_posts" or s["already_flagged_by_qa"] or s["id"] in cited:
            continue
        for removed, added in zip(s["removed_words"], s["added_words"] + [""] * len(s["removed_words"]), strict=False):  # padded on purpose
            words = removed.split()
            if not 1 <= len(words) <= 6 or len(removed) < 4:
                continue
            if len(words) == 1 and added and len(added.split()) == 1:
                out.append({"kind": "language_rule", "target": LANGUAGE, "tier": "prefer", "use": added,
                            "pattern": rf"\b{re.escape(removed.strip('.,!?:;'))}\b", "title": f"prefer „{added}“",
                            "rationale": f"A human replaced „{removed}“ with „{added}“ at Gate B; QA did not flag it.",
                            "should_match": [s["removed"]], "should_not_match": [], "evidence": [s["id"]],
                            "expected_effect": "the generator is warned before a human has to fix it again",
                            "risk": "may be a style choice, not a language rule", "source": "code"})
            else:
                out.append({"kind": "denylist_pattern", "target": DENYLIST,
                            "pattern": r"\b" + r"\s+".join(re.escape(w) for w in words) + r"\b",
                            "title": f"phrase removed by a human: „{removed}“",
                            "rationale": f"A human removed „{removed}“ at Gate B; QA did not flag it.",
                            "should_match": [s["removed"]], "should_not_match": [], "evidence": [s["id"]],
                            "expected_effect": "QA blocks the phrase before Gate B",
                            "risk": "exact phrase only; a variant would pass", "source": "code"})
    return out


# ------------------------------------------------------------------ ledger and effects
def load_ledger(learning_dir: Path = LEARNING_DIR) -> list[dict[str, Any]]:
    path = learning_dir / "ledger.yaml"
    return (read_yaml(path) or {}).get("applied", []) if path.exists() else []


def failing_share(runs: list[Path], targets: list[str], since: str | None = None) -> dict[str, int]:
    """Posts (in QA reports created after `since`) that failed any of the target checks."""
    share = {"failing": 0, "posts": 0}
    for run in runs:
        rep = read_json(run / "06_qa_report.json")
        if since and rep["created_at"] <= since:
            continue
        for p in rep["posts"]:
            share["posts"] += 1
            share["failing"] += any(not r["passed"] and r["check"] in targets for r in p["results"])
    return share


def effects(ledger: list[dict[str, Any]], runs: list[Path]) -> list[dict[str, Any]]:
    """For each applied change: posts failing its target checks at apply time (baseline stored in the ledger,
    because a resumed run overwrites its QA report) vs. QA reports created after it was applied."""
    out = []
    for e in ledger:
        targets = e.get("evidence_checks") or []
        base = e.get("baseline") or {}
        after = failing_share(runs, targets, since=e["applied_at"])
        out.append({"id": e["id"], "title": e["title"], "checks": targets,
                    "before": f"{base['failing']}/{base['posts']} posts" if targets and base else "—",
                    "after": (f"{after['failing']}/{after['posts']} posts" if after["posts"] else "no run yet")
                    if targets else "—"})
    return out


# ------------------------------------------------------------------ propose
def _learning_context(session_dir: Path, settings: Settings, session: str):
    from recipe.context import RunContext
    from recipe.manifest import Manifest

    m = Manifest(session_dir, {"schema": "learning_session", "session": session, "created_at": now_iso(),
                               "phases": {"learn": {"llm_calls": []}}})
    m.save()
    return RunContext(run_dir=session_dir, manifest=m, settings=settings)


def propose(settings: Settings, runs: list[Path], use_ai: bool = True,
            learning_dir: Path = LEARNING_DIR, repo: Path = REPO_ROOT) -> Path:
    session = datetime.now().strftime("%Y%m%d-%H%M")
    sdir = learning_dir / session
    sdir.mkdir(parents=True, exist_ok=True)
    sig = collect_signals(runs)
    write_json_atomic(sdir / "signals.json", sig)
    deny, lang = _rules(repo)
    ledger = load_ledger(learning_dir)

    raw: list[dict[str, Any]] = []
    summary, not_actionable = "", []
    if use_ai and sig["signals"]:
        from recipe.llm import call_llm

        variables = {"signals_json": json.dumps(sig["signals"], ensure_ascii=False, indent=1),
                     "by_check": sig["by_check"], "denylist": deny["rules"], "language_count": len(lang["vocabulary"]),
                     "prompt_targets": PROMPT_TARGETS, "learned": ledger}
        out = call_llm(_learning_context(sdir, settings, session), "learn", "learn.propose", variables, LearnOutput)
        raw = [{**p.model_dump(), "source": "AI"} for p in out.proposals]
        summary, not_actionable = out.summary, [n.model_dump() for n in out.not_actionable]
    raw += baseline_proposals(sig, {e for p in raw for e in p["evidence"]})

    ids = {s["id"] for s in sig["signals"]}
    corpus = approved_corpus(find_runs(include_stub=True, runs_dir=repo / "runs"))
    proposals = []
    for i, p in enumerate(raw, 1):
        status, notes = validate(p, ids, corpus, deny, lang, repo)
        proposals.append({"id": f"L-{session}-{i:02d}", **p, "status": status, "validation": notes,
                          "evidence_checks": sorted({s["check"] for s in sig["signals"]
                                                     if s["id"] in p["evidence"] and s.get("check")})})
    result = {"session": session, "created_at": now_iso(), "runs": sig["runs"], "ai": bool(use_ai and sig["signals"]),
              "summary": summary, "proposals": proposals, "not_actionable": not_actionable,
              "effects": effects(ledger, runs), "corpus_size": len(corpus)}
    write_json_atomic(sdir / "proposals.json", result)
    write_text_atomic(sdir / "proposals.md", render_md(result, sig))
    return sdir


def revalidate(session: str, learning_dir: Path = LEARNING_DIR, repo: Path = REPO_ROOT) -> dict[str, Any]:
    """Re-check a session's open proposals against the current rules and corpus without a new AI call
    (e.g. after a code fix). Earlier verdicts are kept in each proposal's `history`."""
    sdir = learning_dir / session
    if not (sdir / "proposals.json").exists():
        raise LearnError(f"no session {session} under {learning_dir}")
    data, sig = read_json(sdir / "proposals.json"), read_json(sdir / "signals.json")
    deny, lang = _rules(repo)
    corpus = approved_corpus(find_runs(include_stub=True, runs_dir=repo / "runs"))
    ids = {s["id"] for s in sig["signals"]}
    for p in data["proposals"]:
        if p["status"] == "applied":
            continue
        status, notes = validate(p, ids, corpus, deny, lang, repo)
        if (status, notes) != (p["status"], p.get("validation")):
            p.setdefault("history", []).append({"at": now_iso(), "status": p["status"], "validation": p.get("validation")})
            p["status"], p["validation"] = status, notes
    write_json_atomic(sdir / "proposals.json", data)
    write_text_atomic(sdir / "proposals.md", render_md(data, sig))
    return data


def render_md(result: dict[str, Any], sig: dict[str, Any]) -> str:
    c = sig["counts"]
    lines = [f"# Learning session {result['session']}", "",
             f"Runs: {', '.join(f'`{r}`' for r in result['runs']) or '—'} · signals: {c['human_edit']} human edits, "
             f"{c['qa_failure']} failed checks, {c['reviewer_note']} reviewer notes, {c['retry']} retries · "
             f"AI: {'yes (learn.propose)' if result['ai'] else 'no (code-only proposals)'}", ""]
    if result["summary"]:
        lines += ["## What the signals show", "", result["summary"], ""]
    lines += ["## Failed checks across runs", "", "| Check | Severity | Posts | Runs |", "|---|---|---|---|"]
    lines += [f"| {b['check']} | {b['severity']} | {b['posts']} | {b['runs']} |" for b in sig["by_check"]] or ["| — | | | |"]
    edits = [s for s in sig["signals"] if s["type"] == "human_edit"]
    lines += ["", "## Human edits at the gates", ""]
    if edits:
        lines += ["| Signal | Gate | Post | Removed → added | QA had flagged it |", "|---|---|---|---|---|"]
        lines += [f"| {s['id']} | {s['gate']} | {s['post'] or 'plan'} | „{' … '.join(s['removed_words']) or '—'}“ → "
                  f"„{' … '.join(s['added_words']) or '—'}“ | {'yes' if s['already_flagged_by_qa'] else '**no**'} |"
                  for s in edits]
    else:
        lines.append("None in these runs. Gate edits are the strongest signal; they come from runs with manual gates.")
    lines += ["", "## Proposals", ""]
    if not result["proposals"]:
        lines += ["No proposals.", ""]
    for p in result["proposals"]:
        checks_ = f" ({', '.join(p['evidence_checks'])})" if p["evidence_checks"] else ""
        lines += [f"### {p['id']} · {p['kind']} · {STATUS_ICON[p['status']]}", "",
                  f"**{p['title']}** — target `{p['target']}` · evidence {', '.join(p['evidence'])}{checks_} · "
                  f"source: {p.get('source', 'AI')}", "", p["rationale"], ""]
        if p.get("pattern"):
            lines.append(f"- Pattern: `{p['pattern']}`" + (f" → use „{p['use']}“ ({p['tier']})" if p.get("use") else ""))
        if p.get("text"):
            lines.append(f"- Text: {p['text']}")
        if p.get("should_match"):
            lines.append("- Must catch: " + " · ".join(f"„{s}“" for s in p["should_match"]))
        if p.get("should_not_match"):
            lines.append("- Must stay allowed: " + " · ".join(f"„{s}“" for s in p["should_not_match"]))
        lines += [f"- Validation: {'; '.join(p.get('validation') or ['—'])}", f"- Expected effect: {p['expected_effect']}",
                  f"- Risk: {p['risk']}"]
        for h in p.get("history", []):
            lines.append(f"- Earlier ({h['at'][:16]}): {h['status']} — {'; '.join(h.get('validation') or [])}")
        if p["status"] == "validated":
            lines.append(f"- Apply: `uv run recipe learn apply {p['id']}`")
        if p["status"] == "applied":
            lines.append(f"- Applied {p.get('applied_at', '')}: {p.get('applied_change', '')}")
        lines.append("")
    if result["not_actionable"]:
        lines += ["## Not actionable", ""]
        lines += [f"- {', '.join(n['signals'])}: {n['reason']}" for n in result["not_actionable"]]
        lines.append("")
    lines += ["## Effect of earlier changes", ""]
    if result["effects"]:
        lines += ["| Change | Checks | Posts failing before | After |", "|---|---|---|---|"]
        lines += [f"| {e['id']} {e['title']} | {', '.join(e['checks']) or '—'} | {e['before']} | {e['after']} |"
                  for e in result["effects"]]
    else:
        lines.append("No change applied yet.")
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------ apply
def _sq(s: str) -> str:
    return "'" + s.replace("'", "''") + "'"


def _bump(text: str, key: str) -> tuple[str, str]:
    m = re.search(rf"^{key}: (\d+)\.(\d+)\.(\d+)", text, re.M)
    if not m:
        raise LearnError(f"no `{key}` to bump")
    new = f"{m[1]}.{int(m[2]) + 1}.0"
    return text[:m.start()] + f"{key}: {new}" + text[m.end():], f"{m[1]}.{m[2]}.{m[3]} → {new}"


def _apply_denylist(text: str, p: dict, pid: str) -> tuple[str, str, str]:
    data = yaml.safe_load(text)
    new_id = f"DN-{max(int(r['id'].split('-')[1]) for r in data['rules']) + 1:02d}"
    block = (f"  - id: {new_id}\n    name: {json.dumps(p['title'], ensure_ascii=False)}\n"
             f"    patterns: [{_sq(p['pattern'])}]\n    learned_from: {pid}   # recipe learn, approved by a human\n")
    text, version = _bump(text.rstrip("\n") + "\n" + block, "rules_version")
    return text, version, new_id


def _apply_language(text: str, p: dict, pid: str) -> tuple[str, str, str]:
    lines = text.splitlines(keepends=True)
    last = max(i for i, ln in enumerate(lines) if ln.lstrip().startswith("- { tier:"))
    entry = (f"  - {{ tier: {p['tier']}, pattern: {_sq(p['pattern'])}, use: {json.dumps(p['use'], ensure_ascii=False)} }}"
             f"   # {pid} (recipe learn)\n")
    lines.insert(last + 1, entry)
    text, version = _bump("".join(lines), "rules_version")
    return text, version, p["pattern"]


def _apply_prompt(text: str, p: dict, pid: str) -> tuple[str, str, str]:
    end = text.index("---", 3)
    front, body = text[:end], text[end:]
    front, version = _bump(front, "version")
    bullet = f"- **{pid}:** {p['text'].strip()}\n"
    if "## Learned rules" in body:
        start = body.index("## Learned rules")
        nxt = body.find("\n## ", start + 5)
        body = body.rstrip("\n") + "\n" + bullet if nxt == -1 else body[:nxt].rstrip("\n") + "\n" + bullet + body[nxt:]
    else:
        section = ("## Learned rules\n\nEach rule was proposed by `recipe learn` and approved by a human "
                   "(learning/ledger.yaml). Follow them like the rules above.\n\n" + bullet + "\n")
        sc = body.find("## Self-check")
        body = body[:sc] + section + body[sc:] if sc != -1 else body.rstrip("\n") + "\n\n" + section
    return front + body, version, "rule added"


def _verify(p: dict, path: Path, change: str) -> None:
    """Re-check through the real QA engine (or prompt loader) that the applied change does what it claims."""
    text = path.read_text(encoding="utf-8")
    if p["kind"] == "denylist_pattern":
        deny = yaml.safe_load(text)
        for s in p["should_match"]:
            res = checks.check_truth(_TEST_POST, _copy_with(s), {}, {}, deny, None)
            hits = next(r for r in res if r.check == "QA-TRU-03").details
            if not any(h.startswith(change) for h in hits):
                raise LearnError(f"after applying, QA-TRU-03 does not report {change} for „{s[:60]}“")
    elif p["kind"] == "language_rule":
        lang = yaml.safe_load(text)
        for s in p["should_match"]:
            res = checks.check_language(_copy_with(s), {"slides": []}, lang, "vi")
            if not any(d.endswith(f"→ {p['use']}") for r in res if r.check == "QA-LNG-01" for d in r.details):
                raise LearnError(f"after applying, QA-LNG-01 does not flag „{s[:60]}“")
    else:
        _, fm, body = text.split("---", 2)
        meta = yaml.safe_load(fm)
        if not meta.get("id") or p["text"].strip() not in body:
            raise LearnError("prompt front matter or learned rule missing after applying")
        Environment().parse(body)


def _copy_with(text: str) -> dict:
    return {"caption": {"hook": "", "body": [{"text": text, "refs": [], "kind": "mood"}], "cta": "", "hashtags": []},
            "slides": []}


def _find(proposal_id: str, learning_dir: Path) -> tuple[dict, Path]:
    for f in sorted(learning_dir.glob("*/proposals.json"), reverse=True):
        data = read_json(f)
        for p in data["proposals"]:
            if p["id"] == proposal_id:
                return data, f
    raise LearnError(f"no proposal {proposal_id} under {learning_dir}")


def apply(proposal_id: str, learning_dir: Path = LEARNING_DIR, repo: Path = REPO_ROOT,
          manual_done: str | None = None) -> dict[str, Any]:
    """Apply a validated proposal, or record a manual one a developer has implemented (`manual_done`)."""
    data, pfile = _find(proposal_id, learning_dir)
    p = next(x for x in data["proposals"] if x["id"] == proposal_id)
    ledger = load_ledger(learning_dir)
    if p["status"] == "manual":
        if not manual_done:
            raise LearnError(f"{proposal_id} is a manual change: implement it, then record it with "
                             "--done \"<what changed>\" so later sessions measure its effect")
        version, change = "—", manual_done.strip()
    elif p["status"] != "validated":
        raise LearnError(f"{proposal_id} is {p['status']}; only validated or manual proposals can be applied")
    else:
        path = repo / p["target"]
        original = path.read_text(encoding="utf-8")
        fn = {"denylist_pattern": _apply_denylist, "language_rule": _apply_language,
              "prompt_rule": _apply_prompt}[p["kind"]]
        new_text, version, change = fn(original, p, proposal_id)
        path.write_text(new_text, encoding="utf-8")
        try:
            _verify(p, path, change)
        except Exception:
            path.write_text(original, encoding="utf-8")
            raise
    entry = {"id": proposal_id, "applied_at": now_iso(), "kind": p["kind"], "target": p["target"], "title": p["title"],
             "change": change, "pattern": p.get("pattern"), "text": p.get("text"), "version": version,
             "evidence": p["evidence"], "evidence_checks": p["evidence_checks"], "session": data["session"],
             "baseline": failing_share(find_runs(runs_dir=repo / "runs"), p["evidence_checks"])}
    ledger.append(entry)
    write_text_atomic(learning_dir / "ledger.yaml", "# Changes applied by `recipe learn apply` (each approved by a "
                      "human).\n" + yaml.safe_dump({"applied": ledger}, allow_unicode=True, sort_keys=False))
    p.update(status="applied", applied_at=entry["applied_at"],
             applied_change=f"{p['target']} {change}, version {version}")
    write_json_atomic(pfile, data)
    write_text_atomic(pfile.with_name("proposals.md"), render_md(data, read_json(pfile.with_name("signals.json"))))
    return entry
