"""What the UI shows, read from a run folder (docs/15_web_app.md §5). Nothing here writes to a run."""

from __future__ import annotations

import json
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from recipe.manifest import PHASES
from recipe.phases.production import final_title
from recipe.settings import RUNS_DIR

PHASE_LABELS = {"brief": "Brif", "research": "Istraživanje", "analysis": "Analiza brenda", "plan": "Plan",
                "production": "Izrada objava", "qa": "Provjera i isporuka"}
TASK_LABELS = {"research.extract_facts": "Činjenice sa stranice proizvoda", "analysis.visual": "Čitanje Instagram objava",
               "analysis.synthesis": "Analiza brenda", "plan.generate": "Plan triju objava",
               "production.copy": "Tekst i raspored objave", "qa.review": "AI pregled objave"}
RUN_ID = re.compile(r"^\d{8}-\d{4}_[a-z0-9-]+\Z")  # \Z: no trailing newline
APP_FILE = "app.json"  # the mode the app started the run in


class NotFound(LookupError):
    pass


def read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def run_dir_of(run_id: str) -> Path:
    """The folder of a run, after checking the ID: only names the recipe writes, only under runs/."""
    if not RUN_ID.match(run_id) or not (RUNS_DIR / run_id / "manifest.json").is_file():
        raise NotFound(run_id)
    return RUNS_DIR / run_id


def file_in_run(run_dir: Path, rel: str) -> Path:
    """A file inside the run folder; anything that resolves outside it (`..`, links) is not found."""
    try:
        path = (run_dir / rel).resolve()
    except ValueError:  # e.g. an embedded null byte
        raise NotFound(rel) from None
    if not path.is_relative_to(run_dir.resolve()) or not path.is_file():
        raise NotFound(rel)
    return path


def url(run_dir: Path, rel: str) -> str:
    return f"/api/runs/{run_dir.name}/files/{rel}"


def mode_of(run_dir: Path) -> dict[str, Any]:
    f = run_dir / APP_FILE
    return read(f) if f.is_file() else {"mode": "cli", "demo": False}


def step_of(manifest: dict, running: bool, delivered: bool) -> str:
    """Where the run is: running · gate_a · gate_b · done · error · stopped."""
    ph = manifest["phases"]
    if running:
        return "running"
    if ph["qa"].get("status") == "done" and delivered:
        return "done"
    if any(p.get("status") == "failed" for p in ph.values()):
        return "error"
    if ph["plan"].get("status") == "done" and not manifest["gates"]["A_plan"].get("decision"):
        return "gate_a"
    if ph["qa"].get("status") == "waiting_gate":
        return "gate_b"
    return "stopped"


def status(run_dir: Path, running: bool = False, exit_code: int | None = None) -> dict[str, Any]:
    m = read(run_dir / "manifest.json")
    calls = [c for p in PHASES for c in m["phases"][p].get("llm_calls", [])]
    delivered = (run_dir / "delivery" / "index.html").is_file()
    current = next((p for p in PHASES if m["phases"][p].get("status") == "running"), None)
    if running and not current:
        current = next((p for p in PHASES if m["phases"][p].get("status") not in ("done",)), None)
    log = run_dir / "app.log"
    return {
        "id": run_dir.name,
        "created_at": m.get("created_at"),
        "brief": m.get("brief"),
        "provider": m.get("providers", {}).get("llm"),
        **mode_of(run_dir),
        # Started from the terminal (no app.json), e.g. the delivered and the benchmark run: shown, never changed.
        "read_only": not (run_dir / APP_FILE).is_file(),
        "model_used": next((c.get("model_resolved") for c in calls if c.get("model_resolved")), None),
        "step": step_of(m, running, delivered),
        "current": current,
        "job": {"running": running, "exit_code": exit_code},
        "phases": [{"name": p, "label": PHASE_LABELS[p], "status": m["phases"][p].get("status", "pending"),
                    "started_at": m["phases"][p].get("started_at"), "ended_at": m["phases"][p].get("ended_at"),
                    "calls": len(m["phases"][p].get("llm_calls", [])), "error": m["phases"][p].get("error")}
                   for p in PHASES],
        "gates": {"A": m["gates"]["A_plan"].get("decision"), "B": m["gates"]["B_posts"].get("decision")},
        "totals": {"calls": len(calls), "cost_usd": round(sum(c.get("cost_usd_estimate") or 0 for c in calls), 2),
                   "api_s": round(sum((c.get("duration_api_ms") or 0) for c in calls) / 1000)},
        "delivered": delivered,
        "log": log.read_text(encoding="utf-8", errors="replace").splitlines()[-40:] if log.is_file() else [],
    }


def runs(jobs_running: set[str]) -> list[dict[str, Any]]:
    out = []
    for manifest in sorted(RUNS_DIR.glob("*/manifest.json"), reverse=True):
        run_dir = manifest.parent
        if not RUN_ID.match(run_dir.name):
            continue
        s = status(run_dir, running=run_dir.name in jobs_running)
        qa = run_dir / "06_qa_report.json"
        s["scores"] = [round(p["rubric_mean"], 1) for p in read(qa)["posts"]] if qa.is_file() else []
        s.pop("log")
        out.append(s)
    return out


def _fact(f: dict, sources: dict) -> dict[str, Any]:
    src = sources.get(f.get("source_id"), {})
    return {"id": f["id"], "value": f.get("value"), "quote": f.get("quote"), "status": f.get("status"),
            "attribute": f.get("attribute"), "url": src.get("url")}


def plan(run_dir: Path) -> dict[str, Any]:
    approved = run_dir / "04_plan.approved.json"
    data = read(approved if approved.is_file() else run_dir / "04_plan.json")
    facts = {f["id"]: f for f in read(run_dir / "facts.json")["facts"]}
    sources = {s["id"]: s for s in read(run_dir / "02_sources" / "index.json")["sources"]}
    findings = {a["id"]: a for a in read(run_dir / "03_analysis.json")["findings"]}
    posts = []
    for p in data["posts"]:
        posts.append({
            "id": p["id"], "format": p["format"], "goal": p["goal"], "kpi": p.get("primary_kpi"),
            "title": p.get("concept_title_hr"), "summary": p.get("concept_summary"), "product": p.get("product"),
            "cta": p.get("cta_hr"),
            "messages": [{"text": m.get("text_en"), "placement": m.get("placement"),
                          "facts": [_fact(facts[r], sources) for r in m.get("refs", []) if r in facts]}
                         for m in p.get("key_messages", [])],
            "rationale": [{"reason": r.get("reason"),
                           "findings": [{"id": e, "statement": findings[e]["statement"], "status": findings[e]["status"]}
                                        for e in r.get("evidence", []) if e in findings]}
                          for r in p.get("rationale", [])],
            "risks": p.get("risks"),
        })
    return {"approved": approved.is_file(), "posts": posts, "raw": data}


ZAGREB = ZoneInfo("Europe/Zagreb")


def _ics_text(value: str) -> str:
    """An iCalendar TEXT value without its escapes (RFC 5545 §3.3.11)."""
    return value.replace("\\,", ",").replace("\\;", ";")


def schedule(run_dir: Path) -> list[dict[str, Any]]:
    """The publishing slots of the delivery's calendar file (raspored_objava.ics, D48), in Croatian time, in order."""
    ics = run_dir / "delivery" / "raspored_objava.ics"
    if not ics.is_file():
        return []
    text = ics.read_text(encoding="utf-8").replace("\r\n ", "").replace("\n ", "")  # unfold (RFC 5545 §3.1)
    events: list[dict[str, str]] = []
    current: dict[str, str] | None = None
    for line in text.splitlines():
        if line == "BEGIN:VEVENT":
            current = {}
        elif line == "END:VEVENT" and current is not None:
            events.append(current)
            current = None
        elif current is not None and ":" in line:
            key, value = line.split(":", 1)
            current[key.split(";")[0]] = value
    out = []
    for e in events:
        start = datetime.strptime(e["DTSTART"], "%Y%m%dT%H%M%SZ").replace(tzinfo=UTC).astimezone(ZAGREB)
        out.append({"post": e.get("UID", "").split("-")[0], "title": _ics_text(e.get("SUMMARY", "")),
                    "start": start.isoformat(),
                    "notes": [_ics_text(n) for n in e.get("DESCRIPTION", "").split("\\n") if n]})
    return sorted(out, key=lambda s: s["start"])


MEDIA_ORDER = ("cover.png", "image.png", "reel.mp4")
SHIPPED_ONCE = re.compile(r"^- (\S+) → (\S+)$")


def shipped_once(post_dir: Path) -> dict[str, str]:
    """In the submitted ZIP, rendered media identical to delivery/ ship once, from there (tools/package.py), and
    MEDIA_IN_DELIVERY.txt lists them: {file name in 05_posts/: run-relative path of the delivered copy}."""
    note = post_dir / "MEDIA_IN_DELIVERY.txt"
    if not note.is_file():
        return {}
    return {m.group(1): m.group(2) for line in note.read_text(encoding="utf-8").splitlines()
            if (m := SHIPPED_ONCE.match(line.strip()))}


def posts(run_dir: Path) -> dict[str, Any]:
    from recipe.api.insights import reference_image  # W4

    plan_posts = plan(run_dir)["posts"]
    qa_file = run_dir / "06_qa_report.json"
    qa = {p["id"]: p for p in read(qa_file)["posts"]} if qa_file.is_file() else {}
    out = []
    for p in plan_posts:
        d = run_dir / "05_posts" / p["id"]
        if not (d / "copy.json").is_file():
            continue
        copy = read(d / "copy.json")
        moved = shipped_once(d)

        def rel(name: str, pid: str = p["id"], folder: Path = d, moved: dict[str, str] = moved) -> str:
            return moved[name] if name in moved and not (folder / name).is_file() else f"05_posts/{pid}/{name}"

        slides = sorted({f.name for f in d.glob("slide_*.png")} | {n for n in moved if re.fullmatch(r"slide_\d+\.png", n)})
        media = [n for n in MEDIA_ORDER if (d / n).is_file() or n in moved]
        review = qa.get(p["id"], {})
        caption = (d / "caption.txt").read_text(encoding="utf-8") if (d / "caption.txt").is_file() else ""
        ai_caption = d / "caption.ai.txt"
        out.append({
            "id": p["id"], "format": p["format"], "goal": p["goal"], "kpi": p["kpi"], "concept": p["title"],
            "title": final_title(copy), "alt_text": copy.get("alt_text"),
            "slides": [url(run_dir, rel(n)) for n in slides],
            "media": {n.split(".")[0]: url(run_dir, rel(n)) for n in media},
            "caption": caption, "caption_edited": ai_caption.is_file() and ai_caption.read_text(encoding="utf-8") != caption,
            "qa": {
                "status": review.get("status"), "rubric": {k: v for k, v in (review.get("rubric") or {}).items()
                                                           if k != "notes"},
                "rubric_mean": review.get("rubric_mean"), "notes": (review.get("rubric") or {}).get("notes"),
                "top_improvement": review.get("top_improvement"), "caption_reviewed": review.get("caption_reviewed"),
                "results": [{"check": r["check"], "severity": r["severity"], "passed": r["passed"],
                             "message": r["message"], "details": r.get("details", [])[:4]}
                            for r in review.get("results", [])],
            } if review else None,
            "reference": reference_image(run_dir, review),
        })
    grid = run_dir / "inputs" / "instagram" / "00_grid.jpg"  # W5: the brand's profile grid, as a person captured it
    brief = run_dir / "01_brief.json"
    return {"posts": out, "delivered": (run_dir / "delivery" / "index.html").is_file(), "schedule": schedule(run_dir),
            "handle": read(brief).get("instagram_handle") if brief.is_file() else None,
            "grid": url(run_dir, "inputs/instagram/00_grid.jpg") if grid.is_file() else None}
