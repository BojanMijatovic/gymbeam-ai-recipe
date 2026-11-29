# Working rules for Claude Code in this repository

Claude Code reads this file at the start of every session. The author's decisions override it.

## Always

- **Verify before claiming.** Every statement in the docs, the PDF or the e-mail matches the code, a test or a run file.
- **Every check passes before a commit:** `uv run tools/check.py` (ruff, mypy, all tests including the offline replay, links, secret scan). Small commits on the working branch. Push only with the author's OK.
- **No `claude -p` from inside Claude Code** (nested-session guard). Real AI runs happen in a clean Terminal (`env -i …`), and only runs the author approved.
- **No secrets** in the repository or the ZIP. Instagram is never fetched automatically, and bot protection is never bypassed.
- **Languages:** docs in English; the posts and the app's UI in Croatian. Every AI score is labelled as the AI reviewer's.
- **The delivered run `runs/20261128-2123_gymbeam-hr/` is the official result** and stays read-only. New runs go to new folders.
- **Decisions are recorded first** in `docs/08_decisions.md`; the docs follow.

## Web app sprint (2026-11-29, hard stop 22:45 CET)

Plan and status: [docs/15_web_app.md](docs/15_web_app.md).

1. **Scope** is the MVP list in the plan, including W1–W4. Anything else goes to its stretch or later list; a scope change needs the author's OK.
2. **The engine stays as it is.** No changes under `recipe/phases/`, `recipe/providers/`, `recipe/render/` or `recipe/qa/`. The only allowed engine changes are the two planned ones (gate actions without an editor in `recipe/gates.py`, and `recipe/replay.py`), each with tests. The CLI keeps its behaviour.
3. **The app is a thin layer.** Every action calls the same function or CLI command as the terminal path, so the diffs, the checks and the manifest stay identical.
4. **No `.js`, `.mjs` or other Gmail-blocked file types** in the repository; configuration goes in `.ts` or `.json`. `node_modules/`, `.next/` and `out/` are never committed.
5. **The look comes from the project:** tokens from `brand_tokens.json` (#FF4100, #000000, #E9E9E9, #FFFFFF), the delivery viewer's status colours, D39 contrast (black text on orange under 48 px), Inter Variable from `templates/fonts`.
6. **Security:** the server binds to 127.0.0.1; run IDs and file paths are validated; no secrets reach the frontend.
7. **Time:** each phase ends with a one-line status (done / time / next) in the plan's status table. Checkpoint 1 at 19:00 (the demo runs end to end, else cut scope as planned), checkpoint 2 at 21:30 (the real AI run passed, else ship demo-only with the limitation stated, or v1.0). **At 22:45 the author sends what passed, or v1.0** (tag `v1.0-submission`, `dist/v1.0/`).
8. **Fallback stays intact:** never move or delete the tag `v1.0-submission` or `dist/v1.0/`.

### Sprint 2 (approved 15:55): the app as a product

9. **Scope** is §11 of the plan: S1 tabs, S2 Projekti, S3 Konkurencija, S4 new posts from the same analysis, S5 Postavke, S6 Dokumentacija, S7 docs. **No search for new clients** (the author's decision). The engine rule (2) still holds: S4 reuses a finished run's files in a new run folder from the app layer, it does not change the phases.
10. **Feature freeze from 17:15** (the author moved it from 20:45). After it only fixes, docs, the PDF, the package and the e-mail.
11. **Milestones M1–M4:** fast-forward `main`, push, and wait for CI to be green, so `main` is always ready to submit.
12. **The ZIP stays under 20 MB:** new docs as text; a new screenshot replaces or shrinks an existing one.
13. **No real AI run without the author's OK** (S4's real test comes later).
