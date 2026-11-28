# AI recipe: from an Instagram brand to three finished posts

**Brand:** GymBeam Hrvatska — [@gymbeamhr](https://www.instagram.com/gymbeamhr/) · **Author:** Bojan Mijatović · **Date:** 2026-11-28

**Package:** `gymbeam-ai-recipe.zip` — code, prompts, rules and the delivered run; the three posts are in `runs/20261128-2123_gymbeam-hr/delivery/` (open `index.html` first).

![The three posts](recipe_overview_posts.png)

Why GymBeam HR: a consistent brand, verifiable facts, claims that matter.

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

Requirements: Claude Code (logged in — **no API key**), `uv`, ffmpeg. Then: `uv sync` · `uv run playwright install chromium` · `uv run recipe run --brief inputs/gymbeam-hr/brief.yaml` (stops at both gates; `recipe approve …` continues; `--auto-approve` runs unattended in about 20 min). Human inputs (no scraping or bot-bypassing): Instagram screenshots with captions, and the Croatian EU-claim wording from EUR-Lex. Settings: `recipe.yaml` (model, effort), `.env` (provider), `inputs/<brand>/brief.yaml` (a new brand = a new folder).

## Key decisions

- **Real assets, rendered text.** Image models distort labels and diacritics, so product photos and logo are the official files, unmodified; text is typeset in the brand font and colours (Inter, #FF4100, black, white), measured from the site CSS.
- **Facts vs claims.** Product facts need a verified quote; health statements may only use the EU-authorised wording (Reg. 432/2012) with its condition. Until a human enters the Croatian text from EUR-Lex, the posts deliberately state facts only.
- **The brand's idiom, measured.** Captions within its measured length, its own captions as tone examples, capitals with one orange keyword, a product-photo cover, the product on every slide; the reviewer judges brand fit against its feed.
- **No people** (D7): real people need image rights, generated ones invent likenesses. This is the main difference from the brand's people-led feed.
- **Claude Code headless** (577 tokens overhead per call). Reproducibility comes from structure, not sampling settings: schemas, fact store, templates, checks, gates.

## Verification

| Post | Format · goal | Failed checks (blocker / major / minor) | Retries | Rubric (target ≥ 4.0) |
|---|---|---|---|---|
| Objava 1 — Što znači „provjereno“? 100% Kreatin – GymBeam | carousel · saves | 0 / 2 / 0 | 1 | 3.5 |
| Objava 2 — Koji okus Just Wheya prvi isprobavate? | image · comments | 0 / 0 / 0 | 0 | 4.0 |
| Objava 3 — Što stane u mjericu od 30 g? | reel · purchase_interest | 0 / 1 / 1 | 0 | 3.7 |

Code checks cover formats, safe zones, references, claims, Croatian vs Serbian vocabulary, address form, glyphs and image integrity; the vision review judges implications, proofreading, label legibility and a creative rubric. 65 self-tests. Clean-room: a fresh clone (`uv sync`, 62 tests) replayed the recorded AI responses to delivery with the same QA results up to Gate B, and two unattended real-AI runs delivered three posts with no blocker.

## Limitations — what may vary

Wording and concept choice vary between runs; product images, claim wording, brand colours, formats and rules do not. Instagram data is a hand-captured 15-post sample (13 captions transcribed from screenshots, labelled ASSUMPTION); engagement findings are indicative. No native Croatian proofreader; rules and an AI proofreader check language. Unattended runs are weaker (two runs without gates: 4.0 / 3.3 / 3.7 and 4.0 / 3.7 / 4.0), and the final run's copy brought back an error removed at Gate A, so a human decides at both gates. The AI reviewer moves ±0.2 between re-reviews. Not built: the API-key provider and AI backgrounds (no keys to test). Reels are silent (music is added in-app).

## Time and my refinement

Measured from session logs: **4:24 author work**, **8:48 AI generation/waiting** over two days (breaks over 30 min excluded). The delivered run: 23 AI calls, 1056 s AI time, ≈ $5.06 API-equivalent (covered by the subscription).

**Refinement:** At Gate A I removed two one-off 2026 lab tests from P1's per-batch and Cologne List messages. At Gate B the copy had put the creatinine test back (QA major) and called the creatine "suitable for vegans", which the page never says: I removed the test, used the page's wording, and turned the reel's label hook into a question (hook 2 → 3).

## Next version: learning from results

- **Data:** Instagram Graph API on the brand's account (reach, saves, comments, link clicks per post); gate edits; QA failures; comment text; competitors' EU ads (Meta Ad Library).
- **Built as a prototype:** `recipe learn` turns gate edits, failed checks and reviewer notes into rule or prompt changes; code rejects any without evidence, I approve each, and later runs measure the effect: 5 sessions, 14 changes. Mixed so far: test-scope errors fell from 2 of 6 posts to 2 of 15, known language errors from 3 of 12 to 0 of 6; most other changes moved nothing measurable.
- **What changes next:** approved posts become few-shot examples, format and topic weights follow reach, competitor tracking moves to Business Discovery, Higgsfield adds backgrounds.
- **How to know it is better:** frozen briefs scored offline by a rubric judge calibrated on human ratings, with zero blocker regressions; then alternating versions on live posts, compared on saves and comments per reach. Promote only if better offline and not worse live.