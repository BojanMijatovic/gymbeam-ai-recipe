# S08 — Submission: PDF, package, clean-room test, e-mail

How the deliverables reviewers see first are produced and checked. Covers R-24–R-35 and E-3.

---

## 1. The PDF (`submission/recipe_overview.pdf`, 1–2 A4 pages)

**Produced by code:** `submission/recipe_overview.md` (a template whose numbers — checks passed, retries, rubric means, LLM calls, times — are filled from the demo run's manifest and QA report) → HTML (Markdown + a small print stylesheet) → PDF with Playwright's Chromium `page.pdf()` (A4, 15 mm margins). No extra toolchain; re-generated after the final run.

**Length budget:** ≤ 1,000 words; the generator **fails if the PDF has more than 2 pages**.

**Outline** (each item maps to a requirement):

| # | Section | Content | Req. |
|---|---|---|---|
| 1 | Header | Title, brand + `@gymbeamhr`, date, link to the repository (D53) | R-01, R-25 |
| 2 | What it does | 2–3 sentences + phase table (input → does → output) | R-20, R-21 |
| 3 | How to run | Requirements (Claude Code; API-key path experimental; `uv`; ffmpeg), 4–5 commands, human actions, config files, expected time and usage | R-26, R-30 |
| 4 | Key decisions | 5 bullets: hybrid rendering with real assets; fact store + EU claims; no Instagram scraping; `claude -p` with slim flags; reproducibility through structure | R-28, E-4 |
| 5 | Verification | Check categories, gates, demo-run results (checks passed, retries, rubric means) | R-28 |
| 6 | Limitations & variability | What may vary / what may not; unverified items; known weaknesses | R-28, R-31 |
| 7 | Time & refinement | Author-active vs AI-generation/waiting time — for building the recipe (derived from Claude Code session transcript timestamps: user-message vs assistant-turn times) and for one pipeline run (from the manifest); **one concrete before/after refinement** = a real edit the author made at Gate A/B in the demo run (backup: health-claim correction) | R-29 |
| 8 | Next version | Learning-loop proposal (below) | R-32 |

**Learning-loop proposal (content for §8):**
- *Data:* Instagram Graph API insights from the brand's own account (reach, saves, shares, comments, profile/link clicks per post), Gate A/B decisions and **edit diffs** already captured by the recipe, QA failure history, comment text (sentiment, questions asked).
- *What changes:* approved posts become few-shot examples; recurring edits/rejections become explicit rules (`rules/*.yaml`); content-mix weights per goal/format/topic shift toward what performs (normalised by reach); effort/model per task tuned on QA pass rate.
- *How to verify a new version is better:* frozen evaluation set of briefs + rubric judge calibrated against human ratings (offline); zero regressions on blocker checks; then a live A/B (alternate versions week by week) on save rate and comment rate per reach. Promote only if better offline **and** not worse live.

## 2. Repository & package

| Item | Rule |
|---|---|
| Repo | git, small commits; `README.md` with Quick start (≤ 10 lines), phases, human actions, config, reproducibility notes |
| Included | everything in the commit (`git archive HEAD`): code, the web app (`recipe/api/`, and `web/` as sources only: no build, no dependencies; D58), `tests/` with the recorded AI responses, `tools/`, `.github/`, `prompts/`, `templates/`, `rules/`, `recipe.yaml`, `.env.example`, `README.md`, `RUN_IN_CLAUDE_CODE.md`, `inputs/gymbeam-hr/` (the briefs, **normalised JPG screenshots** with `posts.yaml`, the competitor's evidence), `submission/` (the PDF), `learning/` (sessions + ledger), `spike/`, and `docs/` without the internal notes: the index, `00_task/`, 01, 03, 04, 05, 06, 08, `10_specs/`, `11_rules/`, 13, 14 + `evolution/`, 15 and `app/`. The runs come from the working tree: the delivered run with its `delivery/`, and the competitor-benchmark run (`--extra-run`) |
| Excluded | everything git ignores (`.env`, `.venv/`, caches, `__pycache__/`, OS files), other runs, original PNG screenshots, reel frame and review-frame folders, render intermediates (`05_posts/P<n>/html/`), internal planning docs (`docs/02`, `07`, `09`, `12`; links to them become plain text) |
| ZIP | `gymbeam-ai-recipe.zip` built by `tools/package.py`; the script runs the secret scan, **fails above 20 MB** and prints the size (and the largest files when it is too large). Rendered media that `delivery/` holds byte for byte ship once (a `MEDIA_IN_DELIVERY.txt` note in each `05_posts/P<n>/` lists them); the submitted package is ≈ 19.8 MB, 536 files, with the web app's sources |
| Download link | The public GitHub repository (D53); `tools/check.py` runs the secret scan on every push to `main` (D52) |
| GitHub | **The submission (D53):** the public repository holds the code, the delivered run and the PDF; the task accepts GitHub code. A ZIP of the same commit goes with the e-mail as well, so a reviewer needs no git (the author's choice at submission, 2026-11-29) |
| `RUN_IN_CLAUDE_CODE.md` | Short instructions for a reviewer working inside Claude Code: open a normal terminal for `recipe run` (nested-session guard), or follow the documented workaround if the spike (S07 §2 item e) proves one; where the example run and prompts are to read without running anything |
| README requirements | Claude Code (subscription login) — or an API key for the experimental path; `uv`; ffmpeg; expected run time and number of LLM calls; `--model sonnet` option for smaller plans |

## 3. Secret scan (before every package)

- No `.env` in the tree; `.env.example` has empty values only.
- Grep for key patterns (`sk-ant-`, `AIza`, `sk-`, `API_KEY=` with a value, `Authorization:`) across repo + ZIP contents → must be zero hits.
- Manifests and logs contain provider names only.

## 4. Clean-room test (definition of "reproducible", M5)

1. Fresh clone (or unzip) into a new temp directory.
2. Follow the README **literally** — no knowledge from this project.
3. `uv sync` → `uv run playwright install chromium` → `uv run tools/check.py`: ruff, mypy, the tests including the offline end-to-end replay of the delivered run (D51), the link check and the secret scan (outside a git checkout, such as the unpacked ZIP, the scan is skipped: the package scans itself when it is built). Then `recipe run --brief inputs/gymbeam-hr/brief.yaml --auto-approve` with the stub, which fetches the live pages.
4. Pass criteria: 3 posts produced; all QA blockers pass; delivery package complete; no undocumented step was needed.
5. Record wall time, waiting time, and observed differences from the example run → feeds PDF §5–6.

## 5. Recipe self-tests (`pytest`)

| Area | Cases |
|---|---|
| Claims denylist | True positives (prices, timeframes, cognitive claims, general benefits without HC) and false-positive guards (`100% Kreatin`, `Pre-workout`) |
| Croatian list | `pakovanje` → blocker; `kupovina` → minor (`prefer` tier); `ukusan` → not flagged; `ukus` → flagged |
| Quote verification | Exact, whitespace-normalised, and fabricated quotes |
| Schemas | Valid/invalid examples per phase output |
| Safe zones | Boxes inside / outside zones |
| Resume | `--from <phase>` re-runs that phase and everything downstream (automatic stale detection: deferred) |
| Fonts | Glyph-coverage check flags a font without `đ` |
| End to end (`-m e2e`, D51) | The whole pipeline replays the delivered run offline: recorded AI responses, saved pages and images, the author's approved plan at Gate A, no network. Sources and analysis are identical to the delivered run (the facts too, except ten values narrowed to their quotes since D45), and production passes the replayed AI drafts through unchanged (the model is not re-run). Facts on posts are verified on their saved pages; media are at Instagram sizes; QA has no failed blocker; delivery is complete. |
| Command line | Every command's `--help`; the argument checks of `recipe run` |
| Real AI provider (D52) | Against a fake `claude` on `PATH`. Checked: the command line (no `--bare`, no tools for text tasks, read-only access to the run folder for vision), the prompt on stdin, the run folder as working folder, the result fields, retries, timeout, one schema repair round, refusal, the nested-session guard. |

## 6. E-mail checklist

- [ ] To: the address in the task PDF · Subject: "AI recept — GymBeam HR (@gymbeamhr) — <author name>"
- [ ] Body (≤ 10 lines): what is attached, how to run in 3 lines, where the three posts are (`delivery/`, open `index.html` first), time spent
- [ ] With the e-mail: `recipe_overview.pdf`, the repository link (D53) and `gymbeam-ai-recipe.zip` of the same commit
- [ ] Secret scan passed; clean-room test passed
- [ ] Sent before Sunday 2026-11-29 20:00 CET (internal target)
