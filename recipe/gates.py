"""Human gates A (plan) and B (posts) — S04 §3, S06 §5, D16.

Every decision and every human edit is stored as a file in the run, so the recipe never depends on
an unrecorded manual change (R-27). Edits at the gates are the source of the PDF's refinement example.
"""

from __future__ import annotations

import difflib
import json
import os
import shlex
import shutil
import subprocess
from pathlib import Path

from pydantic import ValidationError

from recipe.context import RunContext
from recipe.schemas.plan import PostPlanDraft
from recipe.util import read_json, write_json_atomic, write_text_atomic


class GateError(RuntimeError):
    pass


def editor_command(path: Path) -> list[str]:
    """$EDITOR may carry arguments ("code --wait"), as git allows; split it instead of running it as one name."""
    return [*shlex.split(os.environ.get("EDITOR") or "nano"), str(path)]


def _diff(a: Path, b: Path) -> str:
    return "".join(difflib.unified_diff(a.read_text(encoding="utf-8").splitlines(keepends=True),
                                        b.read_text(encoding="utf-8").splitlines(keepends=True),
                                        fromfile=a.name, tofile=b.name))


def ensure_gate_a(ctx: RunContext) -> bool:
    """True if production may start. With --auto-approve, approves and records 'auto'."""
    gate = ctx.manifest.data["gates"]["A_plan"]
    if gate.get("decision") in ("approved", "edited", "auto"):
        return True
    if ctx.auto_approve:
        shutil.copy2(ctx.path("04_plan.json"), ctx.path("04_plan.approved.json"))
        ctx.manifest.record_gate("A_plan", "auto")
        return True
    return False


def approve_plan(ctx: RunContext, edit: bool, edited: dict | None = None) -> str:
    """Approve the plan, or edit it first: in $EDITOR (the CLI) or, from the web app, as `edited`, the plan JSON as
    the author changed it. Both paths validate, store the diff and record the gate the same way."""
    plan_path = ctx.path("04_plan.json")
    if not plan_path.exists():
        raise GateError("No plan yet — run the pipeline until the plan phase first.")
    approved = ctx.path("04_plan.approved.json")
    if not edit and edited is None:
        shutil.copy2(plan_path, approved)
        ctx.manifest.record_gate("A_plan", "approved")
        return "approved"
    working = ctx.path("04_plan.edit.json")
    shutil.copy2(plan_path, working)
    if edited is not None:
        write_json_atomic(working, edited)
    elif subprocess.run(editor_command(working), check=False).returncode != 0:
        working.unlink(missing_ok=True)
        raise GateError("The editor exited with an error, so nothing was approved.")
    data = read_json(working)
    try:
        for p in data["posts"]:
            PostPlanDraft.model_validate({k: v for k, v in p.items() if k != "id"})
    except (ValidationError, KeyError) as exc:
        raise GateError(f"Edited plan is not valid, nothing approved: {exc}") from exc
    diff = _diff(plan_path, working)
    write_text_atomic(ctx.path("04_plan.edits.diff"), diff or "(no changes)\n")
    write_json_atomic(approved, data)
    working.unlink()
    ctx.manifest.record_gate("A_plan", "edited" if diff else "approved", edits_diff="04_plan.edits.diff",
                             changed_lines=sum(1 for ln in diff.splitlines() if ln.startswith(("+", "-"))
                                               and not ln.startswith(("+++", "---"))))
    return "edited" if diff else "approved"


def ensure_gate_b(ctx: RunContext, blockers_failed: bool) -> bool:
    gate = ctx.manifest.data["gates"]["B_posts"]
    if gate.get("decision") in ("approved", "edited", "auto"):
        return True
    if ctx.auto_approve:
        if blockers_failed:
            raise GateError("Gate B cannot auto-approve: QA blockers failed (see 06_qa_report.md).")
        ctx.manifest.record_gate("B_posts", "auto")
        return True
    return False


def approve_posts(ctx: RunContext, edit_post: str | None, edit_slides: str | None = None,
                  rerender: str | None = None, caption_text: str | None = None) -> str:
    """Approve all posts, edit one caption by hand, edit the text on one post's images (diffs stored), or re-render
    one post with the current templates. A caption is edited in $EDITOR (the CLI) or, from the web app, given as
    `caption_text`; both store the same cumulative diff and gate record."""
    post_id = edit_slides or rerender
    if post_id:
        from recipe.phases.qa import edit_slides as _edit_slides  # qa imports gates

        return _edit_slides(ctx, post_id, rerender_only=bool(rerender))
    if not edit_post:
        ctx.manifest.record_gate("B_posts", "approved")
        return "approved"
    caption = ctx.path("05_posts", edit_post, "caption.txt")
    if not caption.exists():
        raise GateError(f"No caption for {edit_post}")
    original = caption.with_suffix(".ai.txt")
    if not original.exists():
        shutil.copy2(caption, original)
    if caption_text is not None:
        if not caption_text.strip():
            raise GateError("An empty caption is not a caption, so nothing was recorded.")
        write_text_atomic(caption, caption_text.strip() + "\n")
    elif subprocess.run(editor_command(caption), check=False).returncode != 0:
        raise GateError("The editor exited with an error, so nothing was recorded.")
    diff = _diff(original, caption)
    write_text_atomic(ctx.path("05_posts", edit_post, "caption.edits.diff"), diff or "(no changes)\n")
    edits = [e for e in ctx.manifest.data["gates"]["B_posts"].get("edits", [])
             if not (e["post"] == edit_post and e.get("kind", "caption") == "caption")]   # the diff is cumulative
    edits.append({"post": edit_post, "diff": f"05_posts/{edit_post}/caption.edits.diff"})
    ctx.manifest.record_gate("B_posts", "edited", edits=edits)
    return "edited"


def summary(ctx: RunContext) -> str:
    return json.dumps(ctx.manifest.data["gates"], indent=2, ensure_ascii=False)
