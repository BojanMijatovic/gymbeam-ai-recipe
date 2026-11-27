"""Author-active vs AI-generation time, derived from Claude Code session transcripts (R-29, S08 §1).

Reads only timestamps and event types — never message content — from
~/.claude/projects/<project>/*.jsonl and splits wall time into:

- AI generation: from each human prompt to the last assistant/tool event before the next prompt
- author active: gaps between the end of an AI turn and the next human prompt (reading, deciding,
  running commands, human actions), capped at --away-minutes per gap
- away: the part of longer gaps above the cap (not counted as work)

Usage:  uv run python tools/time_report.py [--project-dir PATH] [--away-minutes 30] [--json out.json]
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timedelta
from pathlib import Path

AUTO_MARKERS = ("<task-notification>", "[SYSTEM NOTIFICATION", "<system-reminder>")


def _ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def _is_human_prompt(e: dict) -> bool:
    if e.get("type") != "user" or e.get("isSidechain"):
        return False
    content = (e.get("message") or {}).get("content")
    if isinstance(content, str):
        text = content
    elif isinstance(content, list):
        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
            return False
        text = " ".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    else:
        return False
    text = text.strip()
    return bool(text) and not text.startswith(AUTO_MARKERS)


def analyse(files: list[Path], away: timedelta) -> dict:
    prompts: list[datetime] = []
    ai_events: list[datetime] = []
    for f in files:
        for line in f.open(encoding="utf-8"):
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            ts = e.get("timestamp")
            if not ts:
                continue
            if _is_human_prompt(e):
                prompts.append(_ts(ts))
            elif e.get("type") in ("assistant", "user") and not e.get("isSidechain"):
                ai_events.append(_ts(ts))
    prompts.sort()
    ai_events.sort()
    if not prompts:
        return {"error": "no human prompts found"}
    ai_total = author_total = away_total = timedelta()
    turns = []
    prev_end = prompts[0]
    for i, p in enumerate(prompts):
        nxt = prompts[i + 1] if i + 1 < len(prompts) else None
        in_turn = [t for t in ai_events if t >= p and (nxt is None or t < nxt)]
        end = max(in_turn) if in_turn else p
        gap = p - prev_end if i else timedelta()
        author = min(gap, away)
        author_total += author
        away_total += gap - author
        ai_total += end - p
        turns.append({"prompt_at": p.isoformat(), "ai_seconds": round((end - p).total_seconds()),
                      "author_seconds_before": round(author.total_seconds())})
        prev_end = end
    wall = prev_end - prompts[0]
    fmt = lambda d: f"{int(d.total_seconds() // 3600)}:{int(d.total_seconds() % 3600 // 60):02d}"  # noqa: E731
    return {"sessions": [f.name for f in files], "human_prompts": len(prompts),
            "first_prompt": prompts[0].isoformat(), "last_event": prev_end.isoformat(),
            "wall": fmt(wall), "ai_generation": fmt(ai_total), "author_active": fmt(author_total),
            "away_excluded": fmt(away_total), "away_cap_minutes": int(away.total_seconds() // 60), "turns": turns}


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    default_dir = Path.home() / ".claude" / "projects" / ("-" + str(root).strip("/").replace("/", "-"))
    ap = argparse.ArgumentParser()
    ap.add_argument("--project-dir", type=Path, default=default_dir)
    ap.add_argument("--away-minutes", type=int, default=30)
    ap.add_argument("--json", type=Path)
    a = ap.parse_args()
    files = sorted(a.project_dir.glob("*.jsonl"))
    rep = analyse(files, timedelta(minutes=a.away_minutes))
    if a.json:
        a.json.write_text(json.dumps(rep, indent=2), encoding="utf-8")
    print(f"prompts: {rep.get('human_prompts')} · wall {rep.get('wall')} · AI generation {rep.get('ai_generation')} · "
          f"author active {rep.get('author_active')} · away (excluded) {rep.get('away_excluded')}")


if __name__ == "__main__":
    main()
