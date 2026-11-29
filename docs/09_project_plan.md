# 09 — Project plan, risks & time log

> Internal working document — not part of the submission package ([S08 §2](10_specs/S08_submission.md)). Time figures feed the PDF.

---

## 1. Timeline

- **Start:** Friday 2026-11-27, ~09:15 CET
- **Hard deadline:** Sunday 2026-11-29, 23:59 CET
- **Internal target:** Sunday 2026-11-29, **20:00 CET** (buffer for packaging/e-mail issues)
- **Docs freeze:** Friday 2026-11-27 after review v1.1 — further changes only via a decision-log entry (D17)

| Day | Block | Deliverable | Priority |
|---|---|---|---|
| **Fri 27** | Analysis & documentation | `docs/` | ✅ done |
| Fri 27 | Specs & rules + review | `10_specs/`, `11_rules/`, [12_review_log.md](12_review_log.md) | ✅ v1.1 — awaiting author sign-off |
| Fri 27 | Environment | `claude -p` ✅, ffmpeg ✅, `uv`, git init, Python 3.12 env, Playwright | must |
| Fri 27 | Provider spike (≤ 45 min) | S07 §2 "to verify" items | must |
| Fri 27 | Skeleton + Phases 1–3 | CLI, manifest, schemas; brief; research; analysis | must |
| Fri 27 | Human input | Instagram evidence (S01 §5), logo file, inspirations | must |
| Fri 27 evening | **M3** | Stub end-to-end: all phases run on stub data | must |
| **Sat 28** | Phases 4–5 | Plan + Gate A; templates; carousel, image, reel rendering | must |
| Sat 28, 13:00 | **Reel checkpoint** | No valid MP4 by then → switch to the crossfade fallback (D17) | rule |
| Sat 28 | Visual polish (≥ 3 h) | Templates refined with the real assets | must |
| Sat 28 | Phase 6 + full demo run | QA, Gate B (author edits by hand), delivery | must |
| Sat 28 | Download link ready | Public repo (after secret scan) or cloud link, in case the ZIP is too large for e-mail | must |
| **Sun 29 AM** | Clean-room re-run | Fresh clone → follow README → run → compare | must |
| Sun 29 PM | Submission | PDF, README polish, `.env.example`, secret scan, ZIP, e-mail | must |
| any slack | Nice-to-haves | (1) image plugin, (2) 2nd-brand run, (3) web brief form, (4) tested API provider | nice |

## 2. Build scope — MVP vs deferred

The specs describe the full design. The **MVP** is what must work by Sunday; deferred items stay documented (they feed the PDF's limitations and improvement sections) and are marked "deferred" where the specs reference them.

| Area | MVP (build now) | Deferred |
|---|---|---|
| Providers | `claude_cli` | `anthropic_api` (not built: no key to test it, D17); all image providers (first candidate researched: Higgsfield, D34) |
| Phase 1 | `brief.yaml` validation; interactive prompts for required fields; screenshot normalisation (JPG, 1080 px) | Full 16-question flow with upload helpers |
| Phase 2 | Webshop fetch (robots, cache), JSON-LD/og parsing, LLM fact extraction + quote verification, conflicts, image download + hashes, logo detection, Instagram records from `posts.yaml`, palette (Pillow quantise on logo, packshots, screenshots), claims snapshot | Font discovery from site CSS (MVP: font set in tokens with an open-licence fallback) |
| Phase 3 | Code statistics, `analysis.visual` (incl. counts from screenshots), synthesis, `brand_tokens.json`, Markdown report | Automatic contrast *adjustment* (MVP: check + warn) |
| Phase 4 | Plan + code constraint checks + Gate A (approve / edit / auto) | Swap-to-alternative; reject-and-regenerate loop |
| Phase 5 | Copy with refs, art direction, **only the templates the 3 posts need**, PNG render, reel render (frames → ffmpeg, frames deleted after) | Wider template catalog, story templates |
| Phase 6 | **20 checks:** FMT-01…06, TRU-01…05, LNG-01…03, BRD-02, BRD-04, AST-01…03, CRE-01; LLM checks in **one `qa.review` call per post**; 1 retry; Gate B; delivery | **5 checks:** TRU-06 (folded into `qa.review`), LNG-04, BRD-01, BRD-03, AST-04 |
| Manifest / resume | Hashes, statuses, LLM-call log; `--from` re-runs the named phase and everything downstream | Automatic stale detection and propagation |
| Submission (S08) | PDF generation with length check, ZIP script with size limit, secret scan, clean-room test, core self-tests, `RUN_IN_CLAUDE_CODE.md` | Full self-test matrix |

**Effort estimate (author-active + AI-generation hours):** Fri ≈ 6 h · Sat ≈ 11 h · Sun ≈ 5–6 h. Tight; the reel checkpoint and the cut-line protect the deadline.

## 3. Cut-line (if time runs short)

Drop in this order — the core is never cut:

1. Web brief form
2. Second-brand demo run
3. Image provider plugin / tested API provider
4. Reel animation → crossfade of still scenes (time rule: Saturday 13:00), never "script only"

**Core (never cut):** 6 phases + resume, facts & claims guardrail, 3 finished posts, QA report, README, PDF, clean re-run.

## 4. Milestones / definition of done

| Milestone | Done when |
|---|---|
| M1 Docs | `docs/` complete, reviewed ✅; kept in sync with the build via the decision log (D19–D37) |
| M2 Specs | Every phase has an input/output schema, prompt rules and acceptance checks ✅ |
| M3 Pipeline skeleton | `recipe run` executes all phases end-to-end on stub data ✅ (2026-11-27 12:07, ahead of target) |
| M4 Real run | 3 posts rendered from live GymBeam data, QA blockers green — ✅ 2026-11-27 13:53 (fifth real run, without Instagram evidence); final demo run with Instagram evidence + manual gates pending |
| M5 Reproducible | Clean clone + README → comparable results, no undocumented step — ✅ on stub data (2026-11-27 12:16: fresh clone → 53 s end-to-end, 17 tests); repeat with real AI before submission |
| M6 Submitted | E-mail sent with ZIP/link + PDF |

## 5. Risk register

| # | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| RK1 | `claude -p` behaves differently than assumed — basic call verified; open: `--json-schema` envelope, vision via `Read`, `--restricted` with subscription login | Low | Med | Spike first; fallback = same prompts run as Claude Code slash commands |
| RK2 | Python 3.14 incompatibility | Low | Med | Project pinned to Python 3.12 via `uv` |
| RK3 | Errors in machine-read Instagram counts | Low | Low | Captions are verbatim human copies; counts labelled `ASSUMPTION` and used only as rough signals |
| RK4 | gymbeam.hr markup changes / blocks | Low | Med | Cache sources; challenge page → `UNAVAILABLE`; human can save the page manually |
| RK5 | Brand font/colours not identifiable | Med | Med | Palette quantised in code from logo, packshots and screenshots; open-licence fallback font with HR glyphs; stated as `ASSUMPTION` |
| RK6 | Croatian language quality (no native proofreader available) | Med | High | Language QA + Serbian-variant denylist + LLM review + human read-through |
| RK7 | Reel looks cheap without generative video | Med | Med | Kinetic-type design, real assets, 15–18 s edit, ≥ 3 h polish on Saturday |
| RK8 | Exact HR wording of EU claims not verified in time | Low | High | Verify early in the build; if unverified, omit health claims entirely and use only product facts |
| RK9 | Reviewer has neither Claude Code nor an API key | Low | Med | Complete example run in the package; prompts readable in `prompts/` |
| RK10 | Scope creep | Med | High | MVP table, cut-line, docs freeze |
| RK11 | Subscription usage limits during heavy iteration | Low–Med | Med | Slim flags (834 tokens/call), ≈ 15–20 calls/run, resume instead of re-run |
| RK12 | Reviewer runs the recipe from inside Claude Code → nested-session guard stops it | Med | Med | Spike tests whether the child process may run with `CLAUDECODE` removed; README says "run in a normal terminal"; `RUN_IN_CLAUDE_CODE.md` explains what to do |
| RK13 | Package too large for e-mail | Med | Med | Frames deleted, screenshots as JPG, ZIP script fails above 20 MB, download link ready by Saturday |

## 6. Open questions (for the author)

| # | Question | Default if no answer |
|---|---|---|
| Q1 | Budget for an image API or ~5 € API credit to test the `anthropic_api` path? | No — both stay deferred/experimental |
| Q2 | Post 1: creatine reel or Just Whey reel? | Decide at Gate A after the full analysis |
| Q3 | GitHub repo, ZIP, or both? | Resolved: both. First the ZIP was the guaranteed path (D11); since D53 the public repository is the submission, and the e-mail carries a ZIP of the same commit |
| Q4 | Is a native Croatian speaker available for a final read-through? | No — automated language QA + author read-through |
| Q5 | Mention in submitted docs that no native Croatian proofreader is available? | Applied: the risk is described generically (LLM drift); no personal details in submitted docs — the author may change this |
| Q6 | Which 1–2 accounts or posts are real inspirations for the demo brief? | Author fills `inspirations` in `brief.yaml` (S01 §4) |

## 7. Human actions required (author)

- [x] `claude -p` test in a plain terminal — OK (2026-11-27)
- [x] `claude update` → v2.1.332 (2026-11-27)
- [x] Model alias + slim-flag test (2026-11-27, see 03 §3.1)
- [x] `brew install ffmpeg` → 9.1 (2026-11-27)
- [ ] **Sign off docs v1.1** (or request changes)
- [x] `brew install uv` → 0.13.10 (2026-11-27)
- [ ] Instagram evidence: profile screenshot + 12 post screenshots + `posts.yaml` with URLs **and verbatim captions** — [S01 §5](10_specs/S01_brief.md) (~25 min)
- [ ] Save the logo from gymbeam.hr as `inputs/gymbeam-hr/logo.png` (demonstrates the upload input)
- [ ] Fill `inspirations` in the demo brief (Q6)
- [ ] Gate A and Gate B **by hand** in the demo run, with at least one real edit (the PDF's refinement example)
- [ ] Prepare a download link by Saturday
- [ ] Send the submission e-mail

## 8. Time log

Required by the task (R-29). Definitions:
- **Author active** — the author reading, deciding, testing, running commands, doing human actions.
- **AI generation (waiting)** — Claude Code generating research, documents or code, and pipeline LLM/render time.

Wall-clock blocks are logged here. The split between author-active and AI-generation time is **computed at submission from the Claude Code session transcript timestamps** (user-message vs assistant-turn times) plus the pipeline manifests ([S08 §1](10_specs/S08_submission.md)), not estimated by hand.

| Date | From–to (CET) | Activity | Wall time |
|---|---|---|---|
| 2026-11-27 | 09:14–09:20 | Read task, initial explanation | 0:06 |
| 2026-11-27 | 09:20–09:30 | Source checks (webshop, Instagram, tooling), preliminary analysis | 0:10 |
| 2026-11-27 | 09:30–09:40 | Project documentation (`docs/`) | 0:10 |
| 2026-11-27 | 09:40–09:51 | `claude -p` test (author), CLI options review, docs update | 0:11 |
| 2026-11-27 | 09:51–09:58 | CLI update + ffmpeg install (author), docs update | 0:07 |
| 2026-11-27 | 09:58–10:06 | Model alias test (author), specifications S00–S07, rules | 0:08 |
| 2026-11-27 | 10:06–10:33 | Review: self-review, Instagram robots check, independent AI review, verification of its claims, fixes (v1.1), review log | 0:27 |
| 2026-11-27 | 10:33–11:00 | Sign-off questions, `uv` install (author) | 0:27 |
| 2026-11-27 | 11:00–12:10 | Build: environment, spike script, skeleton, Phases 1–6 on stub data, templates, rendering, QA, delivery, self-tests (M3) | 1:10 |
| 2026-11-27 | 12:10–12:18 | README, RUN_IN_CLAUDE_CODE, submission tooling (time report, PDF, ZIP), Instagram-path test + fix, clean-room test on stub | 0:08 |
| 2026-11-27 | 12:18–12:33 | EN claim restriction verified (HC-01), provider spike run via a clean-environment Terminal | 0:15 |
| 2026-11-27 | 12:33–13:30 | Four real runs (AI) with fixes between them: colour roles, label icons, reel lists, overlap check, typesetting, retry policy + best-of, plan coverage (D24–D29) | 0:57 |
| 2026-11-27 | 13:30–14:00 | Run 5 + QA re-run, docs sync with the build, evolution doc | 0:30 |
| 2026-11-27 | 14:00–14:12 | Wow additions: delivery viewer (index.html), development history, profile preview | 0:12 |
| 2026-11-27 | 14:12–14:26 | Docs point to the viewer; learning-loop prototype (`recipe learn`: signals, prompt, validation in code, apply, ledger, 14 self-tests) | 0:14 |
| 2026-11-27 | 14:26–14:45 | First learning session (real AI); product stage in all templates (D33), framing by product box | 0:19 |
| 2026-11-27 | 14:45–14:56 | Run 6 (real AI, D33 only) and its measurement; learning-loop fixes (baseline at apply time, same-kind coverage); reel fact spacing | 0:11 |
| 2026-11-27 | 14:56–15:02 | L-02 applied (author's decision); second learning session (real AI) → brand-mask blind spot fixed, `learn revalidate`; learning section in the viewer | 0:06 |
| 2026-11-27 | 15:02–15:06 | Session-2 proposals applied (author's decision): Wheya language rule; stage alternates sides; logo-vs-card check | 0:04 |
| 2026-11-27 | 15:08–15:10, 16:10–16:12 | Status; Instagram-evidence instructions, `posts.yaml` prepared from the example | 0:04 |
| 2026-11-27 | 20:11–20:18 | Recipe walkthrough; deliverables checked against the task's submission list | 0:07 |
| 2026-11-28 | 16:17–16:27 | Research: Higgsfield (API, MCP, terms) and competitor monitoring (Business Discovery, Ad Library); Higgsfield recorded as the next-version background provider (D34), docs updated | 0:10 |
| 2026-11-28 | 16:28–17:04 | Instagram evidence (author's screenshots, 15 posts): link–screenshot pairs checked by the post time in each link, 13 captions transcribed + 2 copied, contact names painted over, `caption_source` labels (D35) | 0:36 |
| 2026-11-28 | 17:04–17:48 | Final run 1: palette bug caught before Gate A (D36) and restart; author's Gate A edit; Gate B review; third learning session + D37; re-run; approval; fourth session | 0:44 |
| 2026-11-28 | 17:48–18:15 | Delivery, viewer fixes, fixtures, docs, ZIP (duplicates removed, 21.5 → 15.2 MB), clean-room stub + real-AI run from the ZIP | 0:27 |
| 2026-11-28 | 18:15–18:47 | Independent cold AI review (6/10), its claims verified; review fixes (statuses, D6, lint) | 0:32 |
| 2026-11-28 | 18:47–19:12 | Pre-submission fixes (D38, D39), final run 2 to Gate A, author's Gate A edits | 0:25 |
| 2026-11-28 | 19:12–19:28 | On-image edits at Gate B (D40) and their follow-ups; Gate B edits; competitor benchmark built (D41) | 0:16 |
| 2026-11-28 | 19:28–19:51 | Competitor evidence (author's screenshots, Polleo Sport) and benchmark run; fifth learning session; docs for the delivered run | 0:23 |
| 2026-11-28 | 19:51–20:15 | Second independent AI review (6/10), its claims verified; the author decides to rework the posts | 0:24 |
| 2026-11-28 | 20:15–20:39 | D42: the brand's headline idiom, photo cover, product on every slide, captions within the brand's length, 12–15 s reel, reviewer with the feed; credibility fixes | 0:24 |
| 2026-11-28 | 20:39–21:05 | Unattended dry run 1 and its fixes (keyword colour, carousel rhythm, 2 × 2 board, dark reel with motion); learning -03/-04/-05 applied with the author; D43 publishing slots | 0:26 |
| 2026-11-28 | 21:05–21:23 | Unattended dry run 2; caption range measured from the brand's captions; plan visual direction limited to template layouts; Croatian flavour names | 0:18 |
| 2026-11-28 | 21:23–21:55 | Final run 3 with the author at Gate A (test scope, photo cover) and Gate B (P1 on-image text and caption, the reel's hook, label agreement); delivery; fixtures; clean-room check from a fresh clone | 0:32 |
| | | **Total wall time so far** | **11:40** |

This hand log ends on 2026-11-28 at 21:55. The time for both days, including 2026-11-29, is measured from the Claude Code session logs by `tools/time_report.py` (the author's active time and the AI generation and waiting time; a pause counts as author time for at most 30 minutes, the rest as time away). The PDF gives the totals.
