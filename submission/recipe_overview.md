# AI recipe: from an Instagram brand to three finished posts

**Brand:** GymBeam Hrvatska — [@gymbeamhr](https://www.instagram.com/gymbeamhr/) · **Author:** Bojan Mijatović · [bojan.freelance.jobs@gmail.com](mailto:bojan.freelance.jobs@gmail.com) · [github.com/BojanMijatovic](https://github.com/BojanMijatovic) · **Date:** 2026-11-29

**Repository:** [github.com/BojanMijatovic/gymbeam-ai-recipe](https://github.com/BojanMijatovic/gymbeam-ai-recipe) — code, prompts, rules and the delivered run; the posts are in `runs/20261128-2123_gymbeam-hr/delivery/` (open `index.html` first).

![The three posts](recipe_overview_posts.png)

Why GymBeam HR: consistent brand, verifiable facts, claims that matter.

## What it does

A Python CLI (or its web app) runs six resumable phases; each writes to `runs/<id>/`, so a run is its own audit trail.

| Phase | Input | Does | Hands on |
|---|---|---|---|
| 1 Brief | brief answers, Instagram evidence | Validates them, checks the URLs | `01_brief.json` |
| 2 Research | brief | Fetches the website (robots.txt respected); AI extracts facts, **code keeps a fact only if its quote is on the page** | facts, product images, logo, site font/colours |
| 3 Analysis | facts, Instagram posts and screenshots | Code statistics → vision → findings linked to evidence (VERIFIED / ASSUMPTION / UNAVAILABLE) | report, brand tokens |
| 4 Plan | analysis, facts, assets | Three posts: goal, format, concept; messages cite facts, reasons cite findings | plan → **Gate A** |
| 5 Production | approved plan, facts, brand tokens | Croatian copy and layout; templates rendered with real product photos | PNG / MP4 + captions |
| 6 QA & delivery | posts, plan, the brand's feed | 16 code checks + one vision review per post (4 more checks), one fix retry | report → **Gate B** → package |

## How to run

Requirements: Claude Code (logged in — **no API key**), `uv`, ffmpeg; Node.js 22+ for the app. Then: `uv sync` · `uv run playwright install chromium` · `uv run recipe run --brief inputs/gymbeam-hr/brief.yaml` (stops at both gates; `--auto-approve` runs unattended), or `uv run recipe app` (browser, offline demo); `recipe brief` asks a new brand's briefing questions. Human inputs: Instagram screenshots with captions and the Croatian EU-claim wording from EUR-Lex (no scraping). Settings: `recipe.yaml` (effort per task), `.env` (provider), `inputs/<brand>/brief.yaml` (one folder per brand; Croatian shops with schema.org data; only GymBeam run).

## Key decisions

- **Real assets, rendered text.** Product photos and logo are the official files, unmodified (image models distort labels); text is typeset in the brand's font and colours.
- **Facts vs claims.** Every fact needs a verified quote; health statements may only use EU-authorised wording (Reg. 432/2012), so until a human enters it from EUR-Lex the posts state facts only.
- **The brand's idiom.** Its caption length, its captions as tone examples, capitals with one orange keyword, the product on every slide.
- **No people:** real people need image rights, generated ones invent likenesses; the main gap to the brand's people-led feed.
- **Claude Code headless**, `claude-opus-5-5` for every task; reproducibility comes from structure: schemas, fact store, templates, checks, gates.

## Verification

| Post | Format · goal | Failed checks (blocker / major / minor) | Retries | AI rubric (target ≥ 4.0) |
|---|---|---|---|---|
| Objava 1 — 4 provjere prije kupnje kreatina | carousel · saves | 0 / 2 / 0 | 1 | 3.8 |
| Objava 2 — Just Whey: koji okus prvi isprobavate? | image · comments | 0 / 0 / 0 | 0 | 4.3 |
| Objava 3 — Što stane u mjericu od 30 g? | reel · purchase_interest | 0 / 1 / 0 | 0 | 3.8 |

Code checks formats, safe zones, references, claims, language and image integrity; a vision review judges claims, language, labels and a rubric. 134 tests run in CI on every push to main. An offline test with the recorded AI answers and saved pages reproduces the delivered run's analysis exactly, and its facts except ten values narrowed to their quotes (the model is not re-run). Five unattended real-AI runs, two from the web app, had no blocker (`docs/evolution/unattended_runs/`).

## Limitations — what may vary

Wording and concept choice vary between runs; product images, claim wording, brand colours, formats and rules do not. Instagram data is a hand-captured 15-post sample (13 captions transcribed, labelled ASSUMPTION). No native Croatian proofreader; rules and an AI proofreader check language. The gates are for correctness, not scores: unattended runs scored similarly (3.3 to 4.5 per post across all five). The AI reviewer is the writer's model family, not calibrated against people, and moves up to 0.3 between re-reviews. Not built: the API-key provider and AI backgrounds (no keys to test). Reels are silent (music is added in-app).

## Time and my refinement

Measured from session logs: **6:52 author work**, **18:54 AI generation/waiting** over three days, 27–29 November (pauses capped at 30 min). The delivered run: 46 AI calls, 1837 s AI time, ≈ $10.20 API-equivalent. Claude Code wrote the code to my requirements; I made the decisions in every phase and at both gates.

**Refinement (before → after → why):** The AI's plan backed P1's Cologne List and „every batch“ messages with three 2026 lab reports (anti-doping; microbiology and heavy metals; creatinine). At Gate A I removed them: each is a single test, one on a flavoured variant, so they cannot prove „every batch“. At Gate B I removed the creatinine test again when the copy brought it back. Later I made P1 a buyer's checklist (AI hook 3 → 4).

## Next version: learning from results

- **Data:** Instagram Graph API on the brand's account (reach, saves, comments per post); gate edits; QA failures; competitors' EU ads (Meta Ad Library).
- **Built as a prototype:** `recipe learn` turns gate edits, failed checks and reviewer notes into rule or prompt changes that code validates and I approve; later runs measure the effect: 5 sessions, 14 changes. Mixed so far (29 November): two changes cut their errors (2/6 posts → 5/24; 3/12 → 0/15), most moved nothing measurable.
- **What changes next:** approved posts become few-shot examples, format and topic weights follow reach, Higgsfield adds backgrounds.
- **How to know it is better:** frozen briefs scored offline by a judge calibrated on human ratings (`tools/calibrate.py`), with zero blocker regressions; then alternating versions on live posts, compared on saves and comments per reach.