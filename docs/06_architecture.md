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
| 1 | **Brief** | Interactive CLI answers *or* `inputs/<brand>/brief.yaml`; optional uploads (logo, product images, references) | Collects brand URL, IG handle, products to promote, audience, goals, inspirations, constraints. Validates completeness. | `01_brief.json`, copied inputs | Light (normalise answers) |
| 2 | **Research** | `01_brief.json`, IG screenshots + `posts.yaml` (human-provided) | Fetches webshop pages (respecting `robots.txt`); downloads packshots + logo; transcribes IG screenshots (no automated Instagram access); extracts palette; caches everything with timestamps; builds fact store; loads claims allow/denylists | `02_sources/` (raw snapshots), `facts.json`, `instagram_posts.json`, `assets/` (+ hashes) | Light (fact extraction, screenshot transcription) |
| 3 | **Analysis** | `02_sources/`, `facts.json`, `instagram_posts.json`, IG screenshots | Analyses tone, audience, topics, visual style, colours, product & people depiction; labels each finding `VERIFIED / ASSUMPTION / UNAVAILABLE` with source links; derives brand tokens | `03_brand_analysis.md`, `brand_tokens.json` (colours, fonts, address form, hashtag set, CTA patterns, do/don't) | **Yes** (text + vision) |
| 4 | **Plan** | Analysis, tokens, facts, claims lists, brief goals | Proposes 3 posts: goal, format, concept, rationale grounded in findings, products, fact/claim IDs to use, success metric | `04_plan.json` + `04_plan.md` → **Gate A** | **Yes** |
| 5 | **Production** | Approved plan, tokens, assets, facts | Per post: writes Croatian copy (caption + on-image text) with fact/claim IDs; writes slide specs (art direction); renders PNG / MP4 from templates (image provider for backgrounds: deferred) | `05_posts/P<n>/` (media, `caption.txt`, `copy.json`, `spec.json`, `render.json`, prompts used) | **Yes** (copy, art direction) + code (render) |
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
├── manifest.json            # run metadata: versions, providers, models, timings, gates, retries
├── 01_brief.json
├── 02_sources/              # raw HTML/text snapshots + fetch log
├── assets/                  # packshots, logo (originals + sha256)
├── facts.json
├── instagram_posts.json     # transcribed from human-provided screenshots
├── 03_brand_analysis.md
├── brand_tokens.json
├── 04_plan.json
├── 04_plan.md
├── 05_posts/
│   ├── P1/  (reel.mp4, cover.png, caption.txt, copy.json, spec.json, render.json, prompts/) — frames deleted after encoding
│   ├── P2/  (slide_01.png … slide_0N.png, caption.txt, copy.json, spec.json, render.json, prompts/)
│   └── P3/  (image.png, caption.txt, copy.json, spec.json, render.json, prompts/)
├── 06_qa_report.md
└── delivery/                # final package: objava_1_<format>/ … + README (format, goal, rationale) + sources.md
```

## 4. Repository layout (planned)

```
.
├── README.md                # quick start, phases, human actions, reproducibility notes
├── .env.example             # provider switches, empty key slots
├── recipe.yaml              # non-secret settings: models, effort, retries, thresholds
├── pyproject.toml
├── inputs/
│   └── gymbeam-hr/          # brief.yaml (all brand-specific inputs), instagram/ screenshots + posts.yaml
├── prompts/                 # versioned prompt templates, one per phase/task
├── templates/               # HTML/CSS templates for image, carousel slide, reel frames
├── rules/                   # claims allowlist/denylist, language rules, IG specs
├── recipe/                  # Python package
│   ├── cli.py
│   ├── phases/              # brief, research, analysis, plan, production, qa
│   ├── providers/           # llm (claude_cli, anthropic_api), image (none, gemini, openai, manual)
│   ├── render/              # html→png, frames→mp4
│   ├── qa/                  # checks
│   └── schemas/             # pydantic models for every phase output
├── runs/                    # runs (not in git); the delivered run ships in the ZIP
├── tests/
├── docs/                    # this documentation
└── submission/              # PDF + packaging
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
- If an upstream output changes (hash differs), downstream phases are marked **stale** and re-run on `--from`.
- Human edits at gates are saved as files (not in memory) and their diff is logged → satisfies "no unexplained manual edits" (R-27).

## 7. Providers

| Interface | Implementations | Default |
|---|---|---|
| `LLMProvider` (text + vision, structured output) | `claude_cli` (subprocess `claude -p`); `anthropic_api` (Python SDK — experimental, untested) | `claude_cli` |
| `ImageProvider` (backgrounds only — never product/logo/text) | `none` in MVP; deferred: `higgsfield` (first candidate, still and video backgrounds, API or MCP — D34), `gemini`, `openai`, `manual` | `none` |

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
