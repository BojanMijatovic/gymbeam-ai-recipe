"""Provider spike — verifies how `claude -p` behaves before the provider is built.

Run from a NORMAL terminal (not from inside a Claude Code session):

    uv run python spike/spike_claude_cli.py

Checks (docs/10_specs/S07_llm_provider.md §2 "To verify"):
  A  --json-schema: where structured output appears in the JSON envelope (with --tools "" and --system-prompt)
  B1 vision via the Read tool on an image file (--permission-mode dontAsk, cwd = run folder)
  B2 vision via --input-format stream-json with a base64 image content block (fallback)
  C  prompt on stdin together with --system-prompt
  D  --restricted and --setting-sources still work with the subscription login; token overhead
  (E — running a child with CLAUDECODE removed — is deliberately NOT tested: Claude Code warns that
       nested sessions can crash active sessions.)

Results are written to spike/results/spike_<timestamp>.json (no personal data) and summarised on screen.
"""

from __future__ import annotations

import base64
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
MODEL = "claude-opus-5-5"
SLIM = ["--tools", "", "--strict-mcp-config", "--no-session-persistence"]
TIMEOUT_S = 300


def run_claude(args: list[str], stdin: str, cwd: Path | None = None) -> dict:
    """Run `claude -p` with a JSON envelope on stdout; return a log-friendly summary."""
    cmd = ["claude", "-p", *args]
    started = time.monotonic()
    try:
        proc = subprocess.run(
            cmd, input=stdin, capture_output=True, text=True, timeout=TIMEOUT_S, cwd=cwd
        )
    except subprocess.TimeoutExpired:
        return {"returncode": None, "error": f"timeout after {TIMEOUT_S}s", "cmd": redact(cmd),
                "envelope": summarise_envelope(None)}
    return {
        "cmd": redact(cmd),
        "returncode": proc.returncode,
        "elapsed_s": round(time.monotonic() - started, 2),
        "stderr_tail": proc.stderr[-800:],
        "stdout_chars": len(proc.stdout),
        "envelope": summarise_envelope(parse_json_envelope(proc.stdout)),
        "stdout_if_unparsed": None if parse_json_envelope(proc.stdout) else proc.stdout[:1500],
    }


def redact(cmd: list[str]) -> list[str]:
    """Shorten long arguments (schemas, prompts) so the log stays readable."""
    return [a if len(a) < 120 else a[:117] + "..." for a in cmd]


def parse_json_envelope(stdout: str) -> dict | None:
    try:
        return json.loads(stdout)
    except json.JSONDecodeError:
        return None


def tokens(env: dict) -> int | None:
    u = env.get("usage") or {}
    if not u:
        return None
    return (u.get("input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0) + (
        u.get("cache_read_input_tokens") or 0
    )


def summarise_envelope(env: dict | None) -> dict:
    if env is None:
        return {"parsed": False}
    return {
        "parsed": True,
        "envelope_keys": sorted(env.keys()),
        "is_error": env.get("is_error"),
        "subtype": env.get("subtype"),
        "result_type": type(env.get("result")).__name__,
        "result_preview": str(env.get("result"))[:300],
        "structured_output": env.get("structured_output"),
        "models": list((env.get("modelUsage") or {}).keys()),
        "input_tokens_total": tokens(env),
        "duration_ms": env.get("duration_ms"),
        "duration_api_ms": env.get("duration_api_ms"),
        "total_cost_usd": env.get("total_cost_usd"),
        "permission_denials": env.get("permission_denials"),
    }


def make_test_image(path: Path) -> None:
    img = Image.new("RGB", (900, 500), "white")
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 900, 140], fill="#FF6600")
    font_path = next(
        (p for p in [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
        ] if Path(p).exists()),
        None,
    )
    big = ImageFont.truetype(font_path, 90) if font_path else ImageFont.load_default()
    small = ImageFont.truetype(font_path, 60) if font_path else ImageFont.load_default()
    draw.text((40, 200), "KREATIN 3 g", fill="black", font=big)
    draw.text((40, 330), "čćšžđ ČĆŠŽĐ", fill="black", font=small)
    img.save(path)


def check_a() -> dict:
    schema = {
        "type": "object",
        "properties": {"country": {"type": "string"}, "quote": {"type": "string"}},
        "required": ["country", "quote"],
        "additionalProperties": False,
    }
    prompt = (
        "Source text: <source>Mikroniziran je, stoga se savršeno otapa, a proizveden je i "
        "laboratorijski testiran u Njemačkoj.</source>\n"
        "Return the country of manufacture and one verbatim quote from the source that proves it."
    )
    r = run_claude(
        ["--output-format", "json", "--model", MODEL, "--effort", "low",
         "--system-prompt", "You extract facts from the provided source. Answer only through the structured output.",
         "--json-schema", json.dumps(schema), *SLIM],
        stdin=prompt,
    )
    return r


def check_b1(workdir: Path, image: Path) -> dict:
    schema = {
        "type": "object",
        "properties": {"text_seen": {"type": "string"}, "main_color_hex": {"type": "string"}},
        "required": ["text_seen", "main_color_hex"],
        "additionalProperties": False,
    }
    prompt = (
        f"Use the Read tool to open the image file at {image}. "
        "Report exactly the text you see (keep diacritics) and the dominant non-white colour as a hex code."
    )
    r = run_claude(
        ["--output-format", "json", "--model", MODEL, "--effort", "low",
         "--system-prompt", "You describe images precisely. Answer only through the structured output.",
         "--json-schema", json.dumps(schema),
         "--tools", "Read", "--allowedTools", "Read", "--add-dir", str(workdir),
         "--permission-mode", "dontAsk", "--strict-mcp-config", "--no-session-persistence"],
        stdin=prompt,
        cwd=workdir,
    )
    return r


def check_b2(image: Path) -> dict:
    b64 = base64.b64encode(image.read_bytes()).decode()
    message = {
        "type": "user",
        "message": {
            "role": "user",
            "content": [
                {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": b64}},
                {"type": "text", "text": "Report exactly the text you see in the image (keep diacritics)."},
            ],
        },
    }
    cmd_args = ["--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
                "--model", MODEL, "--effort", "low",
                "--system-prompt", "You describe images precisely.", *SLIM]
    started = time.monotonic()
    try:
        proc = subprocess.run(["claude", "-p", *cmd_args], input=json.dumps(message) + "\n",
                              capture_output=True, text=True, timeout=TIMEOUT_S)
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "timeout"}
    result_event = None
    event_types: list[str] = []
    for line in proc.stdout.splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        event_types.append(ev.get("type", "?"))
        if ev.get("type") == "result":
            result_event = ev
    return {
        "returncode": proc.returncode,
        "elapsed_s": round(time.monotonic() - started, 2),
        "event_types": sorted(set(event_types)),
        "stderr_tail": proc.stderr[-800:],
        "envelope": summarise_envelope(result_event),
    }


def check_c() -> dict:
    r = run_claude(
        ["--output-format", "json", "--model", MODEL, "--effort", "low",
         "--system-prompt", "Whatever the user asks, answer with the single word PINEAPPLE.", *SLIM],
        stdin="Which fruit is yellow and curved?",
    )
    return r


def check_d() -> dict:
    base = ["--output-format", "json", "--model", MODEL, "--effort", "low",
            "--system-prompt", "Follow the user's instruction exactly.", *SLIM]
    variants = {
        "D0_slim": [],
        "D1_restricted": ["--restricted"],
        "D2_setting_sources_empty": ["--setting-sources", ""],
    }
    out = {}
    for name, extra in variants.items():
        out[name] = run_claude(base + extra, stdin="Reply with exactly: OK")
    return out


def cli_info() -> dict:
    info: dict = {"claude_path": shutil.which("claude"), "CLAUDECODE_env_set": "CLAUDECODE" in os.environ}
    try:
        info["claude_version"] = subprocess.run(["claude", "--version"], capture_output=True,
                                                text=True, timeout=30).stdout.strip()
        status = json.loads(subprocess.run(["claude", "auth", "status"], capture_output=True,
                                           text=True, timeout=30).stdout)
        # keep only non-personal fields
        info["auth"] = {k: status.get(k) for k in ("loggedIn", "authMethod", "subscriptionType")}
    except Exception as exc:  # noqa: BLE001 — diagnostic script
        info["error"] = repr(exc)
    return info


def main() -> int:
    if "CLAUDECODE" in os.environ:
        print("This spike must run from a normal terminal, not inside a Claude Code session.")
        return 2
    RESULTS.mkdir(parents=True, exist_ok=True)
    workdir = RESULTS / "vision_workdir"
    workdir.mkdir(exist_ok=True)
    image = workdir / "test_image.png"
    make_test_image(image)

    report: dict = {"started_at": datetime.now().astimezone().isoformat(timespec="seconds"), "model": MODEL}
    report["cli"] = cli_info()
    steps = [("A_json_schema", check_a), ("B1_vision_read_tool", lambda: check_b1(workdir, image)),
             ("B2_vision_stream_json", lambda: check_b2(image)), ("C_stdin_system_prompt", check_c),
             ("D_restricted_setting_sources", check_d)]
    for name, fn in steps:
        print(f"→ {name} …", flush=True)
        try:
            report[name] = fn()
        except Exception as exc:  # noqa: BLE001 — diagnostic script
            report[name] = {"exception": repr(exc)}
    report["finished_at"] = datetime.now().astimezone().isoformat(timespec="seconds")

    out_path = RESULTS / f"spike_{datetime.now():%Y%m%d-%H%M%S}.json"
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\nSummary")
    for name, _ in steps:
        res = report.get(name, {})
        if name.startswith("D_"):
            for v, r in res.items():
                e = r.get("envelope", {})
                print(f"  {v:28} rc={r.get('returncode')} error={e.get('is_error')} tokens={e.get('input_tokens_total')}")
            continue
        e = res.get("envelope", {})
        print(f"  {name:28} rc={res.get('returncode')} error={e.get('is_error')} "
              f"structured={'yes' if e.get('structured_output') else 'no'} result={str(e.get('result_preview'))[:80]!r}")
    print(f"\nFull results: {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
