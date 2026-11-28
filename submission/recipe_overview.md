# AI recipe: from an Instagram brand to three finished posts

**Brand:** GymBeam Hrvatska — [@gymbeamhr](https://www.instagram.com/gymbeamhr/) · **Author:** Bojan Mijatović · **Date:** 2026-11-28

**Package:** `gymbeam-ai-recipe.zip` — code, prompts, rules and the delivered run; the three posts are in `runs/20261128-1849_gymbeam-hr/delivery/` (open `index.html` first).

![The three posts](recipe_overview_posts.png)

GymBeam HR, as recommended: a consistent brand, verifiable webshop facts, and supplements, where claims matter.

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

Requirements: Claude Code (logged in — **no API key**), `uv`, ffmpeg. Then: `uv sync` · `uv run playwright install chromium` · `uv run recipe run --brief inputs/gymbeam-hr/brief.yaml` (stops at both gates; `recipe approve …` continues; `--auto-approve` runs unattended in about 20 min). Human inputs, because scraping and bot-bypassing are off-limits: Instagram screenshots with captions, and the Croatian EU-claim wording from EUR-Lex. Settings: `recipe.yaml` (model `claude-opus-5-5`, effort per task), `.env` (provider), `inputs/<brand>/brief.yaml` (a new brand = a new folder).

## Key decisions

- **Real assets, rendered text.** Image models distort labels and diacritics, so product photos and logo are the official files, unmodified; text is typeset in the brand font and colours (Inter, #FF4100, black, white), measured from the site CSS.
- **Facts vs claims.** Product facts need a verified quote; health statements may only use the EU-authorised wording (Reg. 432/2012) with its condition, so no post makes one until a human enters the Croatian text.
- **Evidence over assumption.** 13 official images screened, 9 excluded (gift bundles, claim badges).
- **No people** (recipe default, D7): real people need image rights, generated ones invent likenesses. This is the main difference from the brand's people-led feed.
- **Claude Code headless** with slim flags (overhead per call 22,820 → 577 tokens). Models reject sampling parameters, so reproducibility comes from structure: schemas, fact store, templates, checks, gates.

## Verification

| Post | Format · goal | Failed checks (blocker / major / minor) | Retries | Rubric (target ≥ 4.0) |
|---|---|---|---|---|
| Objava 1 — Kako znate da je kreatin čist? | carousel · saves | 0 / 1 / 2 | 1 | 3.8 |
| Objava 2 — Koji okus Just Wheya prvi isprobavate? | image · comments | 0 / 0 / 1 | 1 | 4.0 |
| Objava 3 — Jedan sastojak. Vaš izbor okusa. | reel · purchase_interest | 0 / 1 / 1 | 1 | 3.8 |

Code checks cover formats, safe zones, references, claims, Croatian vs Serbian vocabulary, address form, glyphs and image integrity; the vision review judges implications, proofreading, label legibility and a creative rubric. 50 self-tests. A clean-room re-run from the ZIP (fresh folder, `uv sync`, 50 tests) replayed the recorded AI responses with the same QA results, and an unattended real-AI run delivered three posts with no blocker.

## Limitations — what may vary

Wording and concept choice vary between runs; product images, claim wording, brand colours, formats and rules do not. Instagram data is a hand-captured 15-post sample (13 captions transcribed from screenshots, labelled ASSUMPTION); engagement findings are indicative. No native Croatian proofreader; rules and an AI proofreader check language. Unattended runs are weaker: the clean-room run without gates scored 4.0 / 3.7 / 3.5 and repeated a case error a human had caught at Gate A, so a human decides at both gates. Templates set the layout; Gate A's visual direction steers copy and template choice only. Not built: the API-key provider and AI backgrounds (no keys to test). Reels are silent (music is added in-app).

## Time and my refinement

Measured from session logs: **4:12 author work**, **7:06 AI generation/waiting** over two days (breaks over 30 min excluded). The delivered run: 25 AI calls, 982 s AI time, ≈ $4.47 API-equivalent (covered by the subscription).

**Refinement:** At Gate B the AI's P2 image said „Osam okusa i verzija bez okusa – bez sladila i aroma“, as if the whole range were sweetener-free (the flavours contain stevia). I had it rewritten to cover only the unflavoured version; re-rendered and re-checked, the post went from 3.8 with a major finding to 4.0 with none.

## Next version: learning from results

- **Data:** Instagram Graph API on the brand's account (reach, saves, comments, link clicks per post); gate edits; QA failures; comment text; competitors' EU ads (Meta Ad Library).
- **Built as a prototype:** `recipe learn propose` turns gate edits, failed checks and reviewer notes into at most six rule or prompt changes; code rejects any that misses its evidence or matches approved copy; `recipe learn apply` applies one after my approval, and the next session measures its effect. 5 sessions, 11 applied changes; e.g. a test-scope rule took a creatinine error from 2 of 6 posts to 0 of 6 over two runs.
- **What changes next:** approved posts become few-shot examples; format and topic weights follow reach; the competitor benchmark (D41) moves from screenshots to Business Discovery; Higgsfield (researched) adds backgrounds.
- **How to know it is better:** frozen briefs scored offline by a rubric judge calibrated on human ratings, with zero blocker regressions; then alternating versions on live posts, compared on saves and comments per reach. Promote only if better offline and not worse live.