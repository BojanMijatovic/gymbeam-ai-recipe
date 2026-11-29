# AI recipe: from an Instagram brand to three finished posts

**Brand:** GymBeam Hrvatska — [@gymbeamhr](https://www.instagram.com/gymbeamhr/) · **Author:** Bojan Mijatović · [bojan.freelance.jobs@gmail.com](mailto:bojan.freelance.jobs@gmail.com) · [github.com/BojanMijatovic](https://github.com/BojanMijatovic) · **Date:** 2026-11-29

**Repository:** [github.com/BojanMijatovic/gymbeam-ai-recipe](https://github.com/BojanMijatovic/gymbeam-ai-recipe) — code, prompts, rules and the delivered run; the posts are in `runs/20261128-2123_gymbeam-hr/delivery/` (open `index.html` first).

![The three posts](recipe_overview_posts.png)

Why GymBeam HR: consistent brand, verifiable facts, claims that matter.

## What it does

A Python CLI runs six resumable phases; each writes to `runs/<id>/`, so a run is its own audit trail.

| Phase | Does | Hands on |
|---|---|---|
| 1 Brief | Validates the brief and the human-provided Instagram evidence | `01_brief.json` |
| 2 Research | Fetches the website (robots.txt respected); AI extracts facts, **code keeps a fact only if its quote is on the page** | facts, product images, logo, site font/colours |
| 3 Analysis | Code statistics → vision → findings linked to evidence (VERIFIED / ASSUMPTION / UNAVAILABLE) | report, brand tokens |
| 4 Plan | Three posts: goal, format, concept, messages with fact IDs, rationale with finding IDs | plan → **Gate A** |
| 5 Production | Croatian copy and layout; HTML/CSS templates rendered with real product photos | PNG / MP4 + captions |
| 6 QA & delivery | 16 code checks + one vision review per post (4 more checks), one fix retry | report → **Gate B** → package |

## How to run

Requirements: Claude Code (logged in — **no API key**), `uv`, ffmpeg. Then: `uv sync` · `uv run playwright install chromium` · `uv run recipe run --brief inputs/gymbeam-hr/brief.yaml` (stops at both gates; `--auto-approve` runs unattended, ~20 min). Human inputs (no scraping or bot-bypassing): Instagram screenshots with captions, and the Croatian EU-claim wording from EUR-Lex. Settings: `recipe.yaml` (model, effort), `.env` (provider), `inputs/<brand>/brief.yaml` (a new Croatian brand = a new folder if its shop has schema.org data; only GymBeam was run).

## Key decisions

- **Real assets, rendered text.** Image models distort labels and diacritics, so product photos and logo are the official files, unmodified; text is typeset in the brand font and colours (Inter, #FF4100), measured from the site CSS.
- **Facts vs claims.** Product facts need a verified quote; health statements may only use the EU-authorised wording (Reg. 432/2012) with its condition. Until a human enters the Croatian text from EUR-Lex, the posts deliberately state facts only.
- **The brand's idiom.** Its measured caption length, its captions as tone examples, its on-image style (capitals, one orange keyword), the product on every slide.
- **No people** (D7): real people need image rights, generated ones invent likenesses. This is the main gap to the brand's people-led feed.
- **Claude Code headless**; reproducibility comes from structure: schemas, fact store, templates, checks, gates.

## Verification

| Post | Format · goal | Failed checks (blocker / major / minor) | Retries | AI rubric (target ≥ 4.0) |
|---|---|---|---|---|
| Objava 1 — Što znači „provjereno“? 100% Kreatin – GymBeam | carousel · saves | 0 / 0 / 0 | 1 | 4.0 |
| Objava 2 — Koji okus Just Wheya prvi isprobavate? | image · comments | 0 / 0 / 0 | 0 | 4.5 |
| Objava 3 — Što stane u mjericu od 30 g? | reel · purchase_interest | 0 / 1 / 0 | 0 | 3.7 |

Code checks cover formats, safe zones, references, claims, Croatian vocabulary and image integrity; the vision review judges implications, proofreading, labels and a creative rubric. 102 tests run in CI on every push. An offline test replays the delivered run (recorded AI answers, saved pages) and reproduces its facts, analysis and AI drafts. Two unattended real-AI runs had no blocker (`docs/evolution/unattended_runs/`).

## Limitations — what may vary

Wording and concept choice vary between runs; product images, claim wording, brand colours, formats and rules do not. Instagram data is a hand-captured 15-post sample (13 captions transcribed, labelled ASSUMPTION); engagement findings are indicative. No native Croatian proofreader; rules and an AI proofreader check language. The gates are for correctness, not scores: unattended runs scored similarly (4.0 / 3.3 / 3.7, 4.0 / 3.7 / 4.0). The AI reviewer is the writer's model family, not calibrated against people, and moves ±0.2 between re-reviews. Not built: the API-key provider and AI backgrounds (no keys to test). Reels are silent (music is added in-app).

## Time and my refinement

Measured from session logs: **5:34 author work**, **11:14 AI generation/waiting** over two days (breaks over 30 min excluded). The delivered run: 33 AI calls, 1381 s AI time, ≈ $7.20 API-equivalent (covered by the subscription). Claude Code wrote the code to my requirements; I made the decisions in every phase and at both gates.

**Refinement:** At Gate A I had three one-off 2026 lab tests taken out of P1's per-batch and Cologne List messages; at Gate B I removed the creatinine test the copy had put back. When a review found P1 only named its checks, I added five page sentences the extraction had missed as code-verified facts, so every card explains its check (3.5 → 4.0). Last, I made P1 a buyer's checklist: each card asks a question and answers it from the page (AI hook 3 → 4, no finding left).

## Next version: learning from results

- **Data:** Instagram Graph API on the brand's account (reach, saves, comments per post); gate edits; QA failures; competitors' EU ads (Meta Ad Library).
- **Built as a prototype:** `recipe learn` turns gate edits, failed checks and reviewer notes into rule or prompt changes; code rejects any without evidence, I approve each, and later runs measure the effect: 5 sessions, 14 changes. Mixed so far: test-scope errors fell from 2 of 6 posts to 2 of 15, known language errors from 3 of 12 to 0 of 6; most other changes moved nothing measurable.
- **What changes next:** approved posts become few-shot examples, format and topic weights follow reach, Higgsfield adds backgrounds.
- **How to know it is better:** frozen briefs scored offline by a judge calibrated on human ratings (`tools/calibrate.py`), with zero blocker regressions; then alternating versions on live posts, compared on saves and comments per reach.