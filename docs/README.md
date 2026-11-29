# Documentation index

Project documentation for the **GymBeam HR AI Instagram recipe**: the task, its analysis, the chosen tooling, preliminary brand research and the plan. Read in order.

| # | Document | What it answers |
|---|---|---|
| 00 | [00_task/Zadatak_AI_recept.pdf](00_task/Zadatak_AI_recept.pdf) | The original task (authoritative) |
| 00 | [00_task/task_original_hr.md](00_task/task_original_hr.md) | Verbatim Croatian transcription (searchable) |
| 00 | [00_task/task_translation_en.md](00_task/task_translation_en.md) | English translation |
| 01 | [01_requirements.md](01_requirements.md) | Every requirement with an ID and the evidence that will satisfy it |
| 02 | [02_task_analysis.md](02_task_analysis.md) | What is really evaluated, failure points, senior-level principles, scope |
| 03 | [03_tech_stack.md](03_tech_stack.md) | What we use and why; working without API keys; Higgsfield research for the next version (§3.3) |
| 04 | [04_brand_research.md](04_brand_research.md) | Preliminary GymBeam HR research with sources and verification labels |
| 05 | [05_health_claims_compliance.md](05_health_claims_compliance.md) | EU health-claims allowlist/denylist and how the recipe enforces it |
| 06 | [06_architecture.md](06_architecture.md) | Phases, inputs/outputs, folders, providers, resume, QA overview |
| 07 | [07_content_plan_draft.md](07_content_plan_draft.md) | Draft of the three posts (goal, format, concept, rationale) |
| 08 | [08_decisions.md](08_decisions.md) | Decision log (D1–D59) |
| 09 | [09_project_plan.md](09_project_plan.md) | Timeline, cut-line, risks, open questions, human actions, time log |

### Specifications — [10_specs/](10_specs/)

| # | Spec | Scope |
|---|---|---|
| S00 | [S00_conventions.md](10_specs/S00_conventions.md) | IDs, statuses, file rules, prompt front matter, manifest, phase contract, secrets |
| S01 | [S01_brief.md](10_specs/S01_brief.md) | Phase 1 — questions, `brief.yaml`, demo answers, screenshot instructions |
| S02 | [S02_research.md](10_specs/S02_research.md) | Phase 2 — fetch policy, fact extraction with verbatim-quote verification, assets, conflicts |
| S03 | [S03_analysis.md](10_specs/S03_analysis.md) | Phase 3 — statistics in code, vision, findings with evidence, `brand_tokens.json` |
| S04 | [S04_plan.md](10_specs/S04_plan.md) | Phase 4 — planning constraints, plan schema, Gate A |
| S05 | [S05_production.md](10_specs/S05_production.md) | Phase 5 — copy with refs, art direction, deterministic rendering, templates |
| S06 | [S06_qa_delivery.md](10_specs/S06_qa_delivery.md) | Phase 6 — check catalog, fix loop, Gate B, delivery package |
| S07 | [S07_llm_provider.md](10_specs/S07_llm_provider.md) | `claude -p` and API providers, model & effort per task, cost, variability |
| S08 | [S08_submission.md](10_specs/S08_submission.md) | PDF outline & generation, package contents, secret scan, clean-room test, self-tests, e-mail checklist |
| S09 | [S09_learning.md](10_specs/S09_learning.md) | Learning loop prototype: signals, proposals, validation in code, apply, effect |

### Rules — [11_rules/](11_rules/)

| Rule set | Scope |
|---|---|
| [brand_voice.md](11_rules/brand_voice.md) | Address form, tone, caption structure, CTA, emoji, hashtags, do/don't |
| [croatian_language.md](11_rules/croatian_language.md) | Standard Croatian, Serbian-variant denylist, brand-term allowlist, checks |
| [claims.md](11_rules/claims.md) | Facts vs claims vs non-factual lines; allowlist/denylist structure |
| [instagram_formats.md](11_rules/instagram_formats.md) | Canvases, safe zones, video, caption limits |
| [visual.md](11_rules/visual.md) | Asset integrity, logo, typography, colour, layout, generated backgrounds |
| [prompting.md](11_rules/prompting.md) | Prompt structure, grounding, untrusted input, retries, versioning |

### Review and evolution

| Document | Scope |
|---|---|
| [12_review_log.md](12_review_log.md) | Findings of the self-review and the independent AI review, each with its resolution |
| [13_evolution.md](13_evolution.md) | Six development runs, the final run, five learning sessions and eight independent AI reviews: what the checks found, what changed, before/after images |
| [14_competitor_benchmark.md](14_competitor_benchmark.md) | The competitor benchmark (D41) demonstrated on Polleo Sport: statistics, DIM-12 findings, how the plan used them, limits |
| [15_web_app.md](15_web_app.md) | The web app (MVP): modes, scope, architecture, API, look, timeline, status |
| [app/](app/README.md) | The web app's documentation: running it, the flow, the architecture, the AI, the roadmap |

**Submission package:** internal planning documents (02, 07, 09, 12) are excluded from the ZIP — see [S08 §2](10_specs/S08_submission.md).

## Conventions

- **Verification labels (data):** `VERIFIED` (seen on the cited source on the stated date) · `ASSUMPTION` (inferred, small sample, or machine-transcribed) · `UNAVAILABLE` (could not be accessed) · `CONFLICT` (sources disagree). Defined in [S00 §2](10_specs/S00_conventions.md).
- **Label for docs and rules only:** `TO VERIFY` (must be checked before it may be used in posts).
- **IDs:** `R-xx` requirements · `I-xx` implicit requirements · `E-x` evaluation criteria · `D1…` decisions · `HC-xx` authorised health claims · `DN-xx` denylist rules · `RK1…` risks · `Q1…` open questions · run-time IDs (`S-`, `F-`, `A-`, `AS-`, `DIM-`, `QA-`) in [S00 §1](10_specs/S00_conventions.md).
- **Languages:** documentation in English; Instagram copy in Croatian.
- **Dates:** absolute dates, CET. Research snapshot: 2026-11-27.

## Status

| Area | Status |
|---|---|
| Task understanding & requirements | ✅ done |
| Preliminary brand research | ✅ done (to be extended by the pipeline) |
| Tech stack & architecture (overview) | ✅ done |
| Specifications & rules | ✅ v1.2 — reviewed ([12_review_log.md](12_review_log.md)); updated after the build for D19–D58 (changes are always recorded in the decision log first) |
| Build | ✅ all six phases, gates, delivery with a visual overview (`delivery/index.html`), a web app over the same recipe (`recipe app`, D58, D59), submission tooling, learning-loop prototype (`recipe learn`); 130 tests, among them an offline end-to-end replay of the delivered run, the web app's demo through its API and in Chromium, and tests of the real AI provider against a fake `claude`; 85% statement coverage (pytest-cov, measured 2026-11-29); ruff- and mypy-clean; `uv run tools/check.py` runs every check, locally and in CI (D51–D57) |
| Real AI runs | ✅ six development runs; final run 1 (`20261128-1701`: palette bug caught before Gate A, learning in the loop); an independent AI review (6/10) and its fixes (D38–D40); final run 2 (`20261128-1849`); competitor benchmark run (`20261128-1940`, D41); a second independent AI review (6/10) → D42/D43; two unattended dry runs; **final run 3, delivered** (`20261128-2123`): carousel 3.8, image 4.3, reel 3.8 (AI rubric), no blocker, author's edits at Gate A and Gate B; the third to seventh independent AI reviews (6.5, 7, 7, 7 and 7/10) and an eighth by three agents (deliverable 7.5, engineering 7) and their fixes (D45–D47, D53, D56, D57); a third unattended run with the code through D54 (`20261129-1123`, no blocker, D55); a fourth from the web app's automatic mode (`20261129-1456`, no blocker, D58); a fifth, new posts from the delivered run's analysis (`20261129-1716`, 10 min, no blocker, D59); five learning sessions, fourteen changes applied. The package holds the delivered and the benchmark run; the others stay on the author's machine |
| Next-version research | ✅ Higgsfield (2026-11-28): first candidate for generated still and motion backgrounds; the product, logo and text stay real ([03 §3.3](03_tech_stack.md), D34) |
| **Submission** | 2026-11-29 by e-mail: the PDF (`submission/recipe_overview.pdf`), the repository link and a ZIP of the same commit ([S08 §2](10_specs/S08_submission.md)) |
