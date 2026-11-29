# 06 — Architecture (overview)

High-level design of the recipe. This document fixes the **shape** — phases, interfaces, folders, providers. Per-phase specs, schemas and rules: [10_specs/](10_specs/) and [11_rules/](11_rules/).

---

## 1. Design principles

From [02_task_analysis.md](02_task_analysis.md) §3, applied:

1. **AI for judgement, code for exactness** — LLM analyses, plans, writes and reviews; code fetches, composites, renders and checks.
2. **Phases communicate only through files** — no hidden state, no dependency on a chat session.
3. **Every output is validated** against a schema before the next phase may start.
4. **Every fact carries provenance**; every claim in copy references a fact or an authorised claim.
5. **Providers are pluggable**; the default path needs no API key.
6. **Humans approve at two gates**; their decisions and edits are logged.

---

## 2. Pipeline

```
 ┌──────────┐   ┌───────────┐   ┌──────────┐   ┌────────┐   ┌────────────┐   ┌──────────────┐
 │ 1 BRIEF  │──▶│ 2 RESEARCH│──▶│3 ANALYSIS│──▶│ 4 PLAN │──▶│5 PRODUCTION│──▶│6 QA/DELIVERY │
 └──────────┘   └───────────┘   └──────────┘   └───┬────┘   └────────────┘   └──────┬───────┘
                                                    │ 🧑 Gate A: approve plan        │ 🧑 Gate B: approve posts
```

| # | Phase | Input | What it does | Output (handed on) | AI? |
|---|---|---|---|---|---|
| 1 | **Brief** | Interactive CLI answers *or* `inputs/<brand>/brief.yaml`; optional uploads (logo, product images, references) | Collects brand URL, IG handle, products to promote, audience, goals, inspirations, constraints. Validates completeness. | `01_brief.json`, copied inputs | None (the questionnaire and its validation are code) |
| 2 | **Research** | `01_brief.json`, IG screenshots + `posts.yaml` (human-provided) | Fetches webshop pages (respecting `robots.txt`); downloads packshots + logo; loads the human-provided Instagram evidence (no automated Instagram access; the screenshots are read in Phase 3); extracts palette; caches everything with timestamps; builds fact store; loads claims allow/denylists | `02_sources/` (raw snapshots), `facts.json`, `instagram_posts.json`, `assets/` (+ hashes) | Light (fact extraction, screenshot transcription) |
| 3 | **Analysis** | `02_sources/`, `facts.json`, `instagram_posts.json`, IG screenshots | Analyses tone, audience, topics, visual style, colours, product & people depiction; labels each finding `VERIFIED / ASSUMPTION / UNAVAILABLE` with source links; derives brand tokens | `03_brand_analysis.md`, `brand_tokens.json` (colours, fonts, address form, hashtag set, CTA patterns, do/don't) | **Yes** (text + vision) |
| 4 | **Plan** | Analysis, tokens, facts, claims lists, brief goals | Proposes 3 posts: goal, format, concept, rationale grounded in findings, products, fact/claim IDs to use, success metric | `04_plan.json` + `04_plan.md` → **Gate A** | **Yes** |
| 5 | **Production** | Approved plan, tokens, assets, facts | Per post, one AI call writes the Croatian copy (caption + on-image text) with fact/claim IDs and picks a template per slide or scene (D19); code lays out and renders PNG / MP4 from the templates (image provider for backgrounds: deferred) | `05_posts/P<n>/` (media, `caption.txt`, `copy.json`, `render.json`; the prompts in the run's `prompts/`) | **Yes** (copy, template choice) + code (layout, render) |
| 6 | **QA & Delivery** | `05_posts/`, facts, claims lists, tokens | Runs automated checks + vision rubric; regenerates failing parts (bounded retries); compiles delivery package and report | `06_qa_report.md`, `delivery/` → **Gate B** | **Yes** (review) + code (checks) |

---

### Mapping to the task's phases

| Task phase (R-20) | Our phase(s) |
|---|---|
| Briefing / inputs | 1 Brief (+ human-provided Instagram evidence) |
| Brand analysis | 2 Research (sources, facts, assets) + 3 Analysis (findings, tokens) |
| Plan | 4 Plan + Gate A |
| Production | 5 Production |
| Review & delivery | 6 QA & Delivery + Gate B |

Research is split from analysis on purpose: collecting and verifying evidence (mostly code) is a different job from interpreting it (mostly AI), and it lets analysis be re-run without re-fetching.

## 3. Run folder (one run = one self-contained audit trail)

```
runs/<YYYYMMDD-HHMM>_<brand-slug>/    # run ID format: S00 §1
├── manifest.json            # versions, settings, providers; per phase the input/output hashes and every AI call (prompt version, model, tokens, cost estimate); gates, human actions
├── inputs/, rules_snapshot/ # the brief, the screenshots and the rules exactly as this run used them
├── 01_brief.json
├── 02_sources/              # raw HTML/text snapshots, images, index.json (fetch log)
├── assets/                  # packshots, lifestyle photos, logo (originals + sha256)
├── facts.json               # facts with verbatim quotes verified on the saved pages
├── instagram_posts.json     # from the human-provided screenshots and captions
├── competitor_posts.json    # the competitors' evidence; empty unless the brief names competitors (D41)
├── palette_candidates.json, font_candidates.json, 03_stats.json   # measured by code
├── 03_analysis.json, 03_brand_analysis.md, brand_tokens.json
├── 04_plan.json, 04_plan.md # the AI's plan; Gate A adds 04_plan.approved.json and, after an edit, 04_plan.edits.diff
├── prompts/, llm_responses/ # every prompt exactly as sent, every structured AI response
├── 05_posts/                # formats as in the delivered run
│   ├── P1/  (slide_01.png … slide_06.png, caption.txt, copy.json, render.json)
│   ├── P2/  (image.png, caption.txt, copy.json, render.json)
│   └── P3/  (reel.mp4, cover.png, caption.txt, copy.json, render.json) — frames deleted after encoding
│            after a Gate B edit a post also keeps the AI's versions (copy.ai.json, caption.ai.txt) and the diffs (*.edits.diff); justification.md is optional
├── 06_qa_report.json, 06_qa_report.md
└── delivery/                # final package (S06 §6): index.html, objava_<n>_<format>/, README.md, pregled_objava.jpg, raspored_objava.ics, sources.md …
```

## 4. Repository layout

The layout as built (it was planned here before the build).

```
.
├── README.md                # quick start, phases, human actions, reproducibility notes
├── RUN_IN_CLAUDE_CODE.md    # for reviewers who work inside Claude Code
├── .env.example             # provider switch, empty key slot
├── recipe.yaml              # non-secret settings: model, effort per task, retries, thresholds
├── pyproject.toml, uv.lock  # dependencies; Python 3.12 pinned in .python-version
├── inputs/
│   └── gymbeam-hr/          # brief.yaml (all brand-specific inputs), instagram/ screenshots + posts.yaml, competitors/
├── prompts/                 # versioned prompt templates, one per AI task
├── templates/               # HTML/CSS templates for the image, carousel slides and reel scenes; Inter font
├── rules/                   # claims allowlist/denylist, Croatian language rules, fact vocabulary
├── recipe/                  # Python package: cli.py, pipeline.py, gates.py, learn.py, viewer.py, replay.py, …
│   ├── api/                 # the web app's server (FastAPI): jobs, events, views, insights (D58, §10)
│   ├── phases/              # brief, research, analysis, plan, production, qa
│   ├── providers/           # claude_cli, stub (anthropic_api: not built, D17)
│   ├── render/              # html→png, frames→mp4
│   ├── qa/                  # code checks
│   └── schemas/             # pydantic models for every phase output
├── web/                     # the web app's UI: Next.js static export, Tailwind, shadcn/ui (D58, §10)
├── runs/                    # one folder per run; the delivered and the benchmark run are committed (the offline replay needs the delivered one, D51)
├── learning/                # learning sessions and the ledger of applied changes (S09)
├── tests/                   # unit tests, the provider against a fake `claude`, the offline replay; fixtures/llm/
├── tools/                   # check.py, build_pdf.py, package.py, time_report.py, calibrate.py
├── submission/              # the PDF and its template
├── spike/                   # the `claude -p` spike (S07 §2)
├── .github/workflows/       # CI: checks.yml
└── docs/                    # this documentation
```

## 5. CLI

Canonical command list and exit codes: [10_specs/S00_conventions.md §11](10_specs/S00_conventions.md). Configuration files: [S00 §10](10_specs/S00_conventions.md).

```bash
recipe run --brief inputs/gymbeam-hr/brief.yaml       # full run, stops at gates
recipe run --run runs/<id> --from plan                # resume from a phase
recipe approve --run runs/<id> --gate plan            # record human approval (with optional edits)
recipe run --brief … --auto-approve                   # unattended run for reviewers
```

## 6. Resume & state

- A phase is **done** when its output exists *and* validates against its schema.
- `manifest.json` records, per phase: input file hashes, output hashes, prompt version, model, start/end time.
- `--from <phase>` re-runs that phase and every phase after it. Detecting stale phases automatically from the hashes is deferred ([S08 §5](10_specs/S08_submission.md)).
- Human edits at gates are saved as files (not in memory) and their diff is logged → satisfies "no unexplained manual edits" (R-27).

## 7. Providers

| Interface | Implementations | Default |
|---|---|---|
| `LLMProvider` (text + vision, structured output) | `claude_cli` (subprocess `claude -p`); `stub` (replays recorded AI responses, no AI); `anthropic_api` designed in [S07 §3](10_specs/S07_llm_provider.md), not built: no key to test it, and selecting it stops with a clear message (D17) | `claude_cli` |
| `ImageProvider` (backgrounds only — never product/logo/text) | not built (D34); first candidate `higgsfield` (still and video backgrounds, API or MCP), also considered `gemini`, `openai`, `manual` | — |

## 8. Human actions (expected)

| When | Action | Why it can't be automated |
|---|---|---|
| Before Phase 1 | Save screenshots of recent IG posts + their URLs into `inputs/<brand>/instagram/` ([S01 §5](10_specs/S01_brief.md)) | Instagram's `robots.txt` disallows automated agents and Meta's terms require written permission for automated collection |
| Gate A | Approve or edit `04_plan` | Strategic choice belongs to a human (skippable with `--auto-approve`, recorded as `auto`) |
| Gate B | Approve or request changes on final posts | Final brand/legal sign-off (same) |
| Optional (deferred plugin) | Generate background image in a web UI (`IMAGE_PROVIDER=manual`) | Only if the image plugin is built and no image API key is available |

## 9. QA overview

Check definitions, MVP/deferred status and the fix loop: [10_specs/S06_qa_delivery.md](10_specs/S06_qa_delivery.md). Categories:

1. **Format** — Instagram dimensions, aspect ratios, safe zones, file types, caption length, hashtag count
2. **Truth** — every claim has a valid fact/claim ID; denylist clean
3. **Language** — standard Croatian, no Serbian variants, consistent "Vi", no typos
4. **Brand** — palette distance, font usage, logo placement, hashtag set, CTA pattern
5. **Asset integrity** — packshot/logo hashes match sources; vision confirms legible, undistorted label
6. **Creative quality** — vision rubric vs post goal (1–5), threshold to pass

## 10. Web app (D58)

`uv run recipe app` serves the same recipe in the browser on 127.0.0.1:8000. Plan, scope and API: [15_web_app.md](15_web_app.md).

```
browser (web/: Next.js static export) ──HTTP, server-sent events──▶ recipe/api (FastAPI)
                                                                     │
        a run: `recipe run --run <dir>` as a background job ◀────────┤  (its own process group; app.log; app.pid)
        the gates: recipe/gates.py, the same functions as `recipe approve`
        every screen: read from the run folder (manifest, plan, posts, QA report, llm_responses/)
```

- **A thin layer.** The app adds no step to the recipe: a run is the CLI in a background job, the gates call the same functions (a plan or caption edit arrives as data instead of from `$EDITOR`, with the same validation, diff and gate record), and every screen reads files the run writes anyway.
- **Modes.** Automatic (`--auto-approve`, D16), with the author's checks (stops at Gate A and Gate B), and a demo without AI: the stub on the delivered run's saved pages (`recipe/replay.py`, shared with the end-to-end test). The demo's Gate A applies the author's recorded edit, so the recorded drafts fit.
- **Live state.** One job at a time; the UI follows the manifest through server-sent events once a second, so a reload or a second tab sees the same state. A restarted server adopts a job that is still working (`app.pid`).
- **Safety.** Localhost only; run IDs and file paths are validated, so nothing outside a run folder is served; cancel stops the job's whole process group, including `claude -p`.
