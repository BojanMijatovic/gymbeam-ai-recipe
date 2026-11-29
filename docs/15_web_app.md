# 15 — Web app (MVP): plan, scope, rules, status

**Sprint:** 2026-11-29, 14:20–22:45 CET (hard stop). **Branch:** `web-app`, merged into `main` only when every check is green.
**Fallback:** tag `v1.0-submission` (045babf) and `dist/v1.0/` (the verified ZIP and e-mail). Working rules for this sprint: [CLAUDE.md](../CLAUDE.md).

## 1. Goal

The recruiter's e-mail prefers an application. The recipe runs as a CLI with interactive gates; the web app puts the same recipe behind a browser UI: one click to three posts, with the AI's work visible as it happens. It is a thin layer. Every action calls the same functions or CLI commands as the terminal path, so the checks, the diffs and the manifest stay identical (R-27).

## 2. Modes

| Mode (UI) | What runs | Time |
|---|---|---|
| Automatski | Real AI (`claude-opus-5-5` through `claude -p`). The gates pass on their own only when no blocker failed (D16) | ~18 min |
| S mojim provjerama | Real AI; stops at Gate A (plan) and Gate B (posts) | ~18 min + the author's time |
| Demo bez AI | The stub replays the delivered run's recorded AI answers on its saved pages, offline | ~1 min |

## 3. Scope

**MVP (must ship):**
- `uv run recipe app` → http://127.0.0.1:8000 (API and UI on one port).
- Home: the brand card from `inputs/<brand>/brief.yaml`, the three modes, the list of runs.
- Progress: phases live, AI calls, cost, log; cancel.
- Gate A: plan cards (format, goal, concept, messages with fact chips, rationale with finding chips); approve.
- Gate B: phone-frame preview (carousel, image, reel), captions, check results, AI rubric; caption edit; approve.
- Delivery: the delivery viewer (`index.html`), the delivery as a ZIP, the calendar file.
- Tests (API, UI end to end in demo mode), CI, docs, ZIP.

**AI wow (MVP, built into the screens above, from files every run already writes):**
- **W1 Live AI feed:** every AI call as it happens (task, model, effort, time, tokens, cost) and, when it ends, a short excerpt of what the AI returned (findings, concepts, headlines, rubric).
- **W2 Brand DNA:** after the analysis, the colours with their evidence status, the font, the tone, the caption length range and the top findings.
- **W3 Proof on hover:** a fact chip shows its verbatim quote highlighted in the saved product-page text, with the link.
- **W4 The reviewer's eye:** per post the six rubric scores as bars, the reviewer's note, and the feed image it compared the post with, side by side.

**Stretch (only if on time at checkpoint 1):** W5 the three new posts inside the brand's profile grid; W6 the author's Gate A/B edits as a diff (built: the delivery screen, `GET /api/runs/{id}/edits`); plan edit in a form.

**Later (not in this sprint):** brief form and evidence upload; slide-text edit and add-fact in the UI; hosted version; the Anthropic API provider; desktop package.

**Known, older than the app:** in the CLI, `recipe approve --gate posts` after `--edit-post` records a new gate decision and drops the list of caption edits (`record_gate` replaces the record). The app does not do this: once a caption is edited, approving keeps the edit as the decision. The CLI is left as it is during the sprint.

**Demo and Gate A:** the demo's recorded AI drafts were written for the plan the author approved in the delivered run. So the demo's Gate A always applies that recorded edit (stored as `04_plan.edits.diff`), as the end-to-end test does; in the automatic demo the server does it and continues.

## 4. Architecture

- **Backend `recipe/api/`** (FastAPI, uvicorn):
  - *jobs:* a run is a subprocess of the same CLI (`python -m recipe.cli run --run <dir> [--auto-approve] [--provider stub]`), logged to `runs/<id>/app.log`; one active job at a time; cancel terminates it.
  - *events:* a server-sent-events stream built from `manifest.json` and the log, once per second.
  - *gates:* approve and edit through the functions in `recipe/gates.py`, without an editor.
  - *insights:* W1–W4 from the run's own files (`manifest.json`, `llm_responses/`, `brand_tokens.json`, `03_analysis.json`, `facts.json` with `02_sources/`, `06_qa_report.json`, `inputs/instagram/`).
  - *files:* run files, served only from inside the run folder.
- **Frontend `web/`** (Next.js App Router, TypeScript strict, Tailwind, shadcn/ui), built as a static export that FastAPI serves; `next dev` proxies `/api` during development.
- **Allowed engine changes** (each with tests; the CLI keeps its behaviour):
  1. `recipe/gates.py`: plan and caption edits can arrive as data, not only from `$EDITOR`, with the same validation, diff and manifest record.
  2. `recipe/replay.py`: the end-to-end test's `ReplayWeb` moves into the package; `RECIPE_REPLAY_WEB=<run>` makes the brief and research phases read that run's saved pages (demo mode). The test uses the same class.

## 5. API

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | Provider, `claude` on PATH, nested session, version |
| GET | `/api/brands` | Briefs under `inputs/` |
| GET / POST | `/api/runs` | List / start (brand, mode) |
| GET | `/api/runs/{id}` | Status: phases, gates, AI calls, cost, current step |
| GET | `/api/runs/{id}/events` | Server-sent events |
| POST | `/api/runs/{id}/cancel` | Stop the job |
| GET | `/api/runs/{id}/plan` | Posts, facts (quote, link), findings |
| POST | `/api/runs/{id}/gate-a` | Approve (edit: stretch); the run continues |
| GET | `/api/runs/{id}/posts` | Media, captions, checks, rubric, reference image |
| POST | `/api/runs/{id}/gate-b` | Caption edit or approve; approve builds the delivery |
| GET | `/api/runs/{id}/insights` | W1, W2 |
| GET | `/api/runs/{id}/proof/{fact_id}` | W3 |
| GET | `/api/runs/{id}/edits` | W6: the author's gate edits as diffs |
| GET | `/api/runs/{id}/files/{path}` | Run files |
| GET | `/api/runs/{id}/delivery.zip` | The delivery |

## 6. Look

- Colours from `brand_tokens.json`: #FF4100 primary; #000000 ink and the dark progress screen (the reel's rhythm); #E9E9E9 and #FFFFFF surfaces. Status colours of the delivery viewer: #1f8a4c, #b26a00, #c0392b, #6b6b6b, #e6e6e6, #f6f6f4.
- D39: text under 48 px on orange is black (6:1); white on orange only for large headlines (3.5:1).
- Inter Variable from `templates/fonts` (the posts' own file): 800 for headings, 400 for text.
- Headlines in capitals with one orange keyword, marked `*word*` as in `copy.json` (D42).
- Pill buttons like the posts' call to action; UI text in Croatian; AI scores labelled „AI ocjena“.
- No `.js`, `.mjs` or other Gmail-blocked file types in the repository: `next.config.ts` (Tailwind runs through the Turbopack loader; there is no PostCSS file).

## 7. Done means

- API tests in demo mode, offline: gates mode (plan → approve → posts → caption edit → approve → delivery), auto mode, a bad run ID or path → 404.
- A UI end-to-end test: Python Playwright clicks through the demo in Chromium and saves screenshots (skipped without a UI build, required in CI).
- `pnpm build` (type check) and `uv run tools/check.py` green; CI builds the UI and runs both.
- One real AI run through the app (auto mode) from a clean Terminal; its QA report kept as evidence.
- The delivered run `runs/20261128-2123_gymbeam-hr/` stays the official result.
- Docs: D58, README (app section and screenshots), 06, the index; the PDF gets one line only if it stays within 1,000 words.
- Merged into `main`, CI green, the ZIP rebuilt and checked unpacked, the e-mail updated.

## 8. Timeline and checkpoints (CET)

| Time | Phase |
|---|---|
| 14:20–15:00 | 0 Setup: branch, tag, backup, plan, rules, folders, dependencies, scaffolds, theme |
| 15:00–16:15 | 1 Backend: jobs, events, gate actions, demo mode, API tests |
| 16:15–16:45 | 1b Insights for W1–W4 |
| 16:45–19:00 | 2 Screens with W1–W4 |
| **19:00** | **Checkpoint 1:** the demo runs end to end in the browser and the author clicks through it. If not: cut the caption edit, keep approve only. Stretch only if on time |
| 19:00–19:45 | 3 UI test, CI |
| 19:45–20:30 | 4 The real AI run through the app |
| 20:30–21:30 | 5 Docs, screenshots |
| **21:30** | **Checkpoint 2:** the real run passed; else ship demo-only with the limitation stated, or v1.0 |
| 21:30–22:30 | 6 Merge, CI, ZIP, clean room, e-mail |
| **22:45** | **Hard stop:** send what passed, or v1.0 |

## 9. Risks

| Risk | Answer |
|---|---|
| Time | Checkpoints at 19:00 and 21:30; v1.0 is ready |
| Reviewers without Node | The CLI stays the main path; `recipe app` builds the UI on first start when pnpm or npm exists, otherwise it says how |
| Long steps, page reloads | The state lives in the run folder; the UI reconnects; after a server restart it offers to continue |
| Nested Claude Code session | A banner in the UI and a clear error |
| Gmail blocks `.js` in ZIPs | Naming rules; `package.py` refuses blocked file types |
| Breaking what is verified | The engine stays as it is, apart from the two planned changes; every existing test stays green |

## 10. Status

| Time | Phase | State |
|---|---|---|
| 14:30 | 0 | Branch `web-app`, tag `v1.0-submission`, `dist/v1.0/`, this plan, the working rules, folders |
| 14:32 | 0 | Done: FastAPI server, `recipe app`, Next.js 16 static export with shadcn/ui in the brand theme, blocked file types refused by `check.py` and `package.py` |
| 14:41 | 1, 1b | Done: jobs, events, gate actions without an editor, `recipe/replay.py`, the API with W1–W4 data; the demo runs through both gates to the delivery through the API in a test (117 tests, all checks green; `check.py` now ≈ 70 s) |
| 14:54 | 2, 3 | Done: the five screens with W1–W4, checked screen by screen in Chromium; a browser test clicks through the demo; CI builds the UI first (118 tests, all checks green, ≈ 1:45). Next: checkpoint 1, the author clicks through the demo |
| 15:15 | Checkpoint 1, 4 | The author started a real AI run from the app (automatic): `runs/20261129-1456_gymbeam-hr`, 18 min 19 s, 18 AI calls, $4.51, AI reviewer 4.0 / 3.7 / 4.5, no blocker. Fixed meanwhile: a restarted server adopts a job that still works (`app.pid`) |
| 15:35 | 5 | Done: W6 (stretch), the delivered run's AI calls and brand DNA on the delivery screen, docs (README with images, 06, D58, S08, index, 13, RUN_IN_CLAUDE_CODE), the PDF (2 pages, ≈ 995 words), the run as evidence; 120 tests green |

## 11. Sprint 2: the app as a product (2026-11-29, 15:55–22:45)

The author approved this scope at 15:55. Branch `web-app`; at each milestone, once `tools/check.py` is green, `main` is fast-forwarded and pushed, and CI must be green, so `main` can be submitted at any time.

| # | Item | What | AI | Time |
|---|---|---|---|---|
| S1 | Tabs | Pokretanja · Projekti · Konkurencija · Postavke · Dokumentacija | — | 30 min |
| S2 | Projekti | Brands from `inputs/*/brief.yaml` with their runs; „Novi projekt“ writes `inputs/<slug>/brief.yaml`, validated like `recipe brief`; a brand-fit check of a website (robots.txt, schema.org product data, Croatian) | — | 60 min |
| S3 | Konkurencija | The competitor benchmark (D41): competitors from the briefs, statistics of the brand against each competitor, DIM-12 findings, how each planned post differs | the analysis' own comparison | 50 min |
| S4 | Nove objave iz iste analize | A new run reuses a finished run's brief, research and analysis and starts at the plan: about 11 min instead of 18 | the plan, copy and review calls | 60 min |
| S5 | Postavke | Model, effort per task, QA thresholds, provider and server health, read-only; the model per run (`--model`) | — | 30 min |
| S6 | Dokumentacija | The app's docs rendered in the app, links to the rest | — | 20 min |
| S7 | Docs | `docs/app/`: README, running, flow, architecture, AI, roadmap; D59; the index, README, this plan; one PDF line within 1,000 words | — | 60 min |

**Not in this sprint:** searching for new clients (the author's decision: off the task, and a privacy risk); parallel AI calls in the engine (−5 to −8 min a run, but the engine is frozen; roadmap); uploading Instagram evidence from the app; AI-suggested competitors and an AI draft of the brief (roadmap). **One real AI test of S4** happens later, only with the author's OK (≈ 10 min, ≈ $2.5). **If ahead at 19:55:** W5, the new posts inside the brand's profile grid.

| Time | Step | Milestone |
|---|---|---|
| 15:55–16:05 | This plan, the rules, D59 (planned) | |
| 16:05–16:35 | S1 tabs | |
| 16:35–17:35 | S2 Projekti | |
| 17:35–18:25 | S3 Konkurencija | **M1:** merge, push, CI green |
| 18:25–19:25 | S4 new posts from the same analysis | |
| 19:25–19:55 | S5 Postavke, S6 Dokumentacija | **M2:** merge, push, CI green |
| 19:55–20:45 | Tests, every screen checked in Chromium, fixes | **Feature freeze 20:45 (M3)** |
| 20:45–21:45 | S7 docs, PDF line | **M4:** merge, push, CI green |
| 21:45–22:30 | ZIP, clean room, e-mail | |
| **22:45** | **Hard stop** | |

**Package budget:** the ZIP is 19.8 MB of its 20 MB. New docs are text; a new screenshot replaces or shrinks an existing one.

| Time | Status |
|---|---|
| 16:30 | S1–S6 done and on `main` (M1 and M2 together, CI running): 126 tests green. A Mac sleeping at 1% battery (16:05–16:25) stalled one test run; on power it passed |
| 16:36 | S7: `docs/app/` (README, running, flow, architecture, ai, roadmap), README, index, D59 |
| 16:45 | M1/M2 green in CI (9f22674). W5 built (ahead of time): the new posts above the profile grid on the delivery |
| 16:55 | Fixes from the author's look at the tabs. A server started before the change served the new UI with its old routes, so the tabs looked empty: the health answer now carries the API version, the UI names an older server, and a failed load shows as an error, not as an empty tab. The calendar was not empty (three slots from 30.11, 18:00): the delivery screen now lists them, and the link downloads the file. 128 tests green |
| 17:00 | Found while restarting the author's server: with a run page open, Ctrl+C (even twice) never stopped it, because Python 3.12 waits for every open connection. The event stream now ends when the server stops, with a 2 s limit for anything else; a test stops a real `recipe app` with an open stream (129 tests) |
| 17:15 | **Feature freeze** (the author's decision, moved from 20:45): every planned feature is built; from now on only fixes, docs, the PDF, the package and the e-mail. The author approved the real AI test of S4: started from the app at 17:16 on the delivered run, automatic |
| 17:34 | The real AI test of S4: `20261129-1716`, started in the app on the delivered run's delivery screen, automatic. 10 min 8 s (plan 1:32, production 4:23, QA 4:13), 13 AI calls, $2.59; AI reviewer 4.0 / 4.3 / 3.7, no blocker. It made the same three topics in new wording (same brief; the plan does not see earlier posts): the app and the docs now say so, and new topics lead the roadmap. The delivered run is unchanged: its 181 tracked files equal the commit by content, and no file in it changed |
| 18:20 | The author's check of the whole flow (Konkurencija showed one competitor, with no choice or search). A test project (`inputs/fitness-shop-test/`, not committed) and two walks through the real UI found eight faults, all fixed: one click on „Napravi 3 objave“ started a real run without asking (now it asks, and names a project without Instagram evidence); the shop check kept showing the previous URLs' result; saving did not ask when the check failed or did not run; the start button stayed disabled after a run ended until a reload; a run ID that does not exist showed „Povezivanje…“ forever; the API's messages were English; a new project became the start screen's default and turned the demo off without saying why (the default is now the newest run's project); the mode cards promised the demo's minute for a project without the demo. Konkurencija now says which run it shows and how a competitor is added; choosing and searching competitors stay on the roadmap (the freeze holds). 130 tests |
| 18:45 | The author's test sites through the whole flow, step by step, in the real UI. Nabava.net answers 403 (a price comparator, not a shop): the check reports it, and the project was not saved. Mall.hr first failed the product-data check, because the product address from a web search now shows the category page (one BreadcrumbList, the h1 and title are the category, also after JavaScript); with a current product page all five checks pass, and the project was made again with it. One gap found and fixed: a project saved despite a failed check could start a real run unwarned; the start screen now checks the shop before every real run and names a failed check in the confirmation. The same check failed once at the start, seconds after passing, and passed again a minute later: a shop can answer a page with an error for a moment, so the confirmation now shows each failed check's detail (the HTTP status). No real run was started (the author's OK is needed). Docs updated: README, running (a new project, three problems), flow, architecture, D59, evolution |
| 20:05 | Eighth independent review (three agents, the submitted package read cold): deliverable 7.5/10, posts 6, engineering 7, docs with no blocker. Every finding verified first, then fixed: terminal runs read-only and gate actions only at their step (one click could have started real AI on the committed benchmark run); the ZIP's delivered posts shown from `delivery/`; D47 written; the learning effects measured again; S06 as built; DNS rebinding, a doubled Ctrl+C, odd paths, the run's handle, the start race, the secret scan's file types, Node 22+; stale specs and overstatements. 134 tests |
