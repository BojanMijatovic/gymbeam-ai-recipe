# 01 — Requirements & traceability

Every requirement in the task, extracted into a numbered list so nothing is missed and each one can be traced to the artifact that satisfies it.

- **Source:** [00_task/task_translation_en.md](00_task/task_translation_en.md) (original: [Zadatak_AI_recept.pdf](00_task/Zadatak_AI_recept.pdf))
- **Type:** `MUST` = explicitly required · `SHOULD` = explicitly desirable / recommended · `VALUE` = stated evaluation criterion
- **Status:** `todo` · `in progress` · `done` · `verified` (checked in a clean re-run) — updated 2026-11-28 22:00
- The "Planned evidence" column names the file or section that will prove the requirement is met. Paths refer to the planned repository layout in [06_architecture.md](06_architecture.md).

---

## 1. Brand & brief (task §1)

| ID | Type | Requirement | Planned evidence | Status |
|---|---|---|---|---|
| R-01 | MUST | Choose a real brand with an Instagram profile; state the exact profile and briefly explain the choice. | `@gymbeamhr`; rationale in [08_decisions.md](08_decisions.md) D1 and in the PDF | done |
| R-02 | SHOULD | Recipe may start with a short interactive briefing: website/store, products to promote, audience, goals, role models & inspiration. | Phase 1 — interactive CLI questionnaire → `01_brief.json` | done |
| R-03 | SHOULD | Allow entering links and uploading product images, logos and other references (if the approach uses them). | `inputs/<brand>/` folder + brief fields for URLs and asset paths | done |
| R-04 | MUST | For the demo, prepare and submit own briefing answers and inputs. | `inputs/gymbeam-hr/brief.yaml` + referenced assets | done (15-post evidence, D35) |

## 2. Brand analysis & content plan (task §2)

| ID | Type | Requirement | Planned evidence | Status |
|---|---|---|---|---|
| R-05 | MUST | Study Instagram posts: tone, audience, topics, style, colours, depiction of products and people. | `03_brand_analysis.md` (sections per dimension) | done (`runs/20261128-2123_gymbeam-hr/03_brand_analysis.md`, 15 posts) |
| R-06 | MUST | Use official website / webshop / catalogue / other relevant sources for facts. | `02_sources/` cache + `facts.json` | done |
| R-07 | MUST | Cite concrete links and examples that support conclusions. | Every analysis claim links to a source ID in `facts.json` / post URL | done |
| R-08 | MUST | Clearly distinguish verified data from assumptions; list unavailable sources. | Status labels `VERIFIED / ASSUMPTION / UNAVAILABLE` on every fact; "Unavailable sources" section | done |
| R-09 | MUST | Design three posts; for each choose goal, format and concept. | `04_plan.json` + rendered `04_plan.md` | done |
| R-10 | MUST | Briefly justify why each approach suits the brand. | `rationale` field per post, grounded in analysis findings | done |

## 3. Production (task §3)

| ID | Type | Requirement | Planned evidence | Status |
|---|---|---|---|---|
| R-11 | MUST | Format is free (image, carousel, story, reel/video); any combination allowed. | Plan: reel + carousel + image (see [07_content_plan_draft.md](07_content_plan_draft.md)) | done |
| R-12 | MUST | A carousel = one post; a story sequence may be one unit. Clearly label posts 1, 2, 3. | Delivery folders `delivery/objava_1_<format>/` … `objava_3_<format>/` (run-internal IDs `P1…P3`); labels in `delivery/README.md` | done |
| R-13 | MUST | Deliver final images/video and the captions; for carousels all slides in order. A script or description of visuals is **not** a finished post. | `objava_N_<format>/slide_01.png …` or `reel.mp4` + `cover.png` or `image.png`, plus `caption.txt` | done |

## 4. Review & refine (task §4)

| ID | Type | Requirement | Planned evidence | Status |
|---|---|---|---|---|
| R-14 | MUST | Add own creativity, improve the approach, but keep the brand's recognisable spirit, style and colours. | Brand tokens from analysis drive all templates (by construction); brand-fit score in the vision review (QA-CRE-01); automated colour check QA-BRD-01 deferred | done |
| R-15 | MUST | Logo, product, packaging and label stay accurate and consistent. | Real packshots/logo composited unmodified; QA asset-integrity check | done |
| R-16 | MUST (conditional) | If people/influencers are included, preserve their identity across frames. People are optional. | Decision D7: no people → requirement not triggered | n/a (D7) |
| R-17 | MUST | Do not invent properties, prices, or statements of real people. | Claim→fact mapping, health-claims allowlist, no prices (D4, D9) | done |
| R-18 | — | Posts are a demonstration; no publishing required. | — | n/a |

## 5. Tools & execution (task p.2)

| ID | Type | Requirement | Planned evidence | Status |
|---|---|---|---|---|
| R-19 | MUST | Use actually available AI tools/models. Submission may be prompts, code, app, or a combination. A results page alone is not enough — reviewers must be able to **run** the procedure. ZIP acceptable. | Python CLI repo + prompts folder; ZIP and/or GitHub | done |

## 6. Phases (task p.2)

| ID | Type | Requirement | Planned evidence | Status |
|---|---|---|---|---|
| R-20 | MUST | Clearly separate: briefing/inputs, brand analysis, plan, production, review & delivery (order adaptable). | 6 phases in [06_architecture.md](06_architecture.md) | done |
| R-21 | MUST | For each phase state input, what it does, and the output handed on. | Phase table in README + PDF | done |
| R-22 | MUST | Attach key intermediate results (analysis, plan, content-production prompts). | The delivered run folder `runs/<id>/` in the ZIP, incl. rendered prompts | done (every run keeps prompts + responses) |
| R-23 | SHOULD | Work can resume from a saved phase if interrupted. | `--from <phase>`; each phase reads only files on disk | done |

## 7. Deliverables (task p.2 "Što predaješ")

| ID | Type | Requirement | Planned evidence | Status |
|---|---|---|---|---|
| R-24 | MUST | Three finished posts: media files + texts, with format, goal and short justification. | `delivery/objava_N_<format>/` + `delivery/README.md` | done (`runs/20261128-2123_gymbeam-hr`, final run 3) |
| R-25 | MUST | Attach the Instagram profile, sources used, and input references needed for repetition. | `delivery/sources.md`, `inputs/` | done (15-post evidence, D35) |
| R-26 | MUST | The recipe actually used: prompts or code (+ app link if any). State starting prompt/command, tools & models, settings, required human actions. | Repo README "Quick start", `prompts/`, `.env.example`, "Human actions" section | done |
| R-27 | MUST | Recipe must not depend on an unsubmitted conversation or unexplained manual edits. | All prompts versioned in repo; every manual step documented; manual edits logged in `manifest.json` | done |
| R-28 | MUST | Short PDF (~1–2 pages): how to run & configure, phase overview, key decisions, result verification, limitations. | `submission/recipe_overview.pdf` (spec: [10_specs/S08_submission.md](10_specs/S08_submission.md)) | done (final PDF, 2 pages, ≤ 1,000 words) |
| R-29 | MUST | PDF states time spent (active work separated from generation waiting) and one concrete example of own refinement of an AI suggestion. | Time split derived from session timestamps + pipeline manifest ([S08 §1](10_specs/S08_submission.md)); refinement example = a **real edit made by the author** at Gate A/B in the demo run (stored diff); backup: health-claim correction ([05](05_health_claims_compliance.md) §4) | done (time from session logs; refinement = the author's Gate A and Gate B edits in final run 3: one-off lab tests kept out of P1's per-batch claims, the reel's hook) |
| R-30 | MUST | No API keys, passwords or secrets. For code, include an example config without keys. | `.env.example`; `.gitignore` covers `.env`; pre-submission secret scan | done |
| R-31 | MUST | State what may vary between runs and what is needed to re-run. Expectation: comparable quality, brand identity, goals met — not identical pixels/text. | README + PDF section "Reproducibility: what varies / what's required" | done |

## 8. Improvement proposal (task p.2)

| ID | Type | Requirement | Planned evidence | Status |
|---|---|---|---|---|
| R-32 | MUST | In the PDF, propose how to improve the recipe and how it could learn from comments, approvals and results of previous posts: which data, what changes, how to verify the new version is better. Implementation not required. | PDF section "Next version: learning loop" + working prototype `recipe learn` ([S09](10_specs/S09_learning.md), D32) | done (PDF built with the final run) |

## 9. Admin

| ID | Type | Requirement | Planned evidence | Status |
|---|---|---|---|---|
| R-33 | MUST | Deadline: 7 days from invitation → **Sunday 2026-11-29, 23:59 CET** (internal target: 20:00). | [09_project_plan.md](09_project_plan.md) | in progress |
| R-34 | MUST | Submission language: Croatian or English. | Docs/PDF in English; captions in Croatian (D8) | done |
| R-35 | MUST | Submit to the e-mail address stated in the task. | Sent manually by the author | todo |

## 10. Evaluation criteria ("Što cijenimo")

| ID | Type | Criterion | How we address it |
|---|---|---|---|
| E-1 | VALUE | Understanding of and consistency with the brand | Evidence-based analysis; brand tokens drive every render; QA brand checks |
| E-2 | VALUE | Quality of the three posts | Art-direction step + vision-based QA rubric + human approval gate |
| E-3 | VALUE | Clarity and reproducibility of the recipe | One-command run, resumable phases, pinned prompts, clean-room re-run before submission |
| E-4 | VALUE | Good decisions and improvement proposals | Decision log ([08_decisions.md](08_decisions.md)); learning-loop proposal in PDF |
| E-5 | VALUE | Effort, initiative, smart creative solutions that yield a better result or a more useful process | Deterministic brand-safe rendering, compliance guardrails, automated QA, optional 2nd-brand demo |
| E-6 | NOTE | Simple execution ≈ 1–2 h active work; more is welcome. Separate working time from generation waiting. | Time log with `active` vs `waiting` columns |

---

## Implicit requirements (not written, but follow from the text)

| ID | Derived from | Requirement |
|---|---|---|
| I-01 | R-17 + EU law for food supplements | Health claims only from the EU-authorised list (see [05_health_claims_compliance.md](05_health_claims_compliance.md)) |
| I-02 | R-14, Croatian brand | Captions in correct standard Croatian, matching the brand's form of address |
| I-03 | R-15 | No AI-generated rendering of labels or logos; text on visuals must be pixel-correct incl. č ć š ž đ |
| I-04 | R-19, R-26 | Reviewers must be able to run it without the author's accounts → documented provider options |
| I-05 | R-31 | Source snapshots cached in the run folder so a re-run is not broken by site changes |
| I-06 | R-24 | Instagram technical specs respected (aspect ratios, resolution, caption length, safe zones) |
| I-07 | R-06, professional conduct | Sources are accessed lawfully: `robots.txt` and site terms respected — Instagram is **not** accessed automatically (its `robots.txt` disallows all agents), only via human-provided screenshots (D15) |
| I-08 | R-19 | A reviewer can run the recipe unattended (`--auto-approve`, D16) |
