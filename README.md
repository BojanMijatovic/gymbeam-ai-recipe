# GymBeam HR — AI Instagram recipe

[![checks](https://github.com/BojanMijatovic/gymbeam-ai-recipe/actions/workflows/checks.yml/badge.svg)](https://github.com/BojanMijatovic/gymbeam-ai-recipe/actions/workflows/checks.yml)

**Start here:** the two-page overview [submission/recipe_overview.pdf](submission/recipe_overview.pdf), then the posts below, then the offline demo of the app (`uv run recipe app`, „Demo bez AI“).

1. **What it is:** a recipe (Python and Claude) that turns a brand's website and Instagram evidence into three finished Instagram posts. Here: a carousel, an image and a reel for GymBeam Hrvatska ([@gymbeamhr](https://www.instagram.com/gymbeamhr/), [gymbeam.hr](https://gymbeam.hr/)).
2. **The posts:** shown below. Their files and captions are in [`objava_1_karusel/`](runs/20261128-2123_gymbeam-hr/delivery/objava_1_karusel/), [`objava_2_slika/`](runs/20261128-2123_gymbeam-hr/delivery/objava_2_slika/) and [`objava_3_reel/`](runs/20261128-2123_gymbeam-hr/delivery/objava_3_reel/) (the [reel video](runs/20261128-2123_gymbeam-hr/delivery/objava_3_reel/reel.mp4)). After cloning or unpacking the ZIP, open `runs/20261128-2123_gymbeam-hr/delivery/index.html` in a browser for a phone-frame preview with every fact's source. GitHub shows that page as code.
3. **How to run it:** with Claude Code logged in (no API key), `uv` and ffmpeg: `uv sync`, `uv run playwright install chromium`, then `uv run recipe run --brief inputs/gymbeam-hr/brief.yaml`. It stops twice for a person: at the plan (Gate A) and at the finished posts (Gate B). Or `uv run recipe app`: the same recipe as a web app in the browser, with a demo that needs no AI ([Web app](#web-app)).
4. **AI and code:** Claude (model `claude-opus-5-5` through Claude Code's headless `claude -p`, effort set per task in `recipe.yaml`) reads the feed, writes the analysis, the plan and the copy, and reviews the rendered images. Code checks every fact against the saved product page, applies the EU health-claim rules, renders the images and the video, and runs the checks.
5. **Authorship:** Claude Code wrote the code to the author's requirements; the author made the decisions in every phase and at both gates.

![The three delivered posts: every carousel slide, the image and the reel's scenes](runs/20261128-2123_gymbeam-hr/delivery/pregled_objava.jpg)

- **Delivered run:** `runs/20261128-2123_gymbeam-hr/` (final run 3, with the brand-idiom templates of D42): carousel 3.8 (two majors: a style note on card 4's headline, and the rubric below 4.0), image 4.3 with no finding, reel 3.8 (one major: its rubric is below 4.0), no blocker. Re-reviews of unchanged visuals move a score by up to 0.3 (D57). The AI review read the captions as they will be published (D56). These are the AI reviewer's 1–5 rubric scores: the same model family scores what it wrote, not calibrated against people (D49). The reviewer now scores against the brand's photo-led feed, and the remaining gap is that look. The author edited the plan at Gate A (three one-off lab tests kept out of P1's per-batch and Cologne List messages, the photo cover) and the posts at Gate B: P1's on-image text and caption (the creatinine test removed again; five page sentences the extraction had missed added as verified facts, so every card explains its check), P2's colours and P3's hook; after the fifth AI review, P1 became a buyer's checklist (each card a question answered from the page, D53); after the sixth and seventh, the published captions (P1's opening line and exactly four checks, P2's „Devet opcija“, P3's „Tri oblika sirutke“; D56, D57). An unattended run with the code through D54 (`runs/20261129-1123_gymbeam-hr`, not committed) went from brief to delivery in 18 minutes for $4.65: 4.0 / 4.0 / 3.8, no blocker; one started with a click in the web app's automatic mode (`runs/20261129-1456_gymbeam-hr`, D58) took 18 minutes and $4.51: 4.0 / 3.7 / 4.5, no blocker ([QA reports and posts](docs/evolution/unattended_runs/)). The repository also holds the competitor-benchmark run `runs/20261128-1940_gymbeam-hr/` (analysis and plan). [How it got there](docs/13_evolution.md#final-run-3-delivered-2026-11-28-evening)

---

## Quick start

```bash
# requirements: Claude Code (logged in), uv, ffmpeg — see "Requirements"
uv sync
uv run playwright install chromium
uv run recipe run --brief inputs/gymbeam-hr/brief.yaml          # stops at Gate A (plan) and Gate B (posts)
uv run recipe approve --run runs/<run-id> --gate plan           # or --edit (EDITOR="code --wait") to change the plan first
uv run recipe run --run runs/<run-id>                           # continues to Gate B
uv run recipe approve --run runs/<run-id> --gate posts          # or --edit-post P2 (caption) / --edit-slides P2 (text on the images)
uv run recipe run --run runs/<run-id>                           # builds delivery/

uv run recipe app                                               # or all of it in the browser: http://127.0.0.1:8000
```

A new brand starts with the interactive briefing: `uv run recipe brief --brand-slug <slug>` asks the brief's questions (website, products, audience, goals, formats, inspirations, what to avoid) and writes `inputs/<slug>/brief.yaml`. The brand's Instagram evidence goes next to it: screenshots and `posts.yaml` with each post's link and caption (Instagram is never fetched automatically). The GymBeam answers are in `inputs/gymbeam-hr/`.

Unattended (e.g. for reviewers): `uv run recipe run --brief inputs/gymbeam-hr/brief.yaml --auto-approve` — gates are recorded as `auto`; QA blockers still stop delivery.

> Run the commands in a **normal terminal**. Claude Code refuses to start a nested session, so the recipe cannot call `claude -p` from inside a Claude Code session — see [RUN_IN_CLAUDE_CODE.md](RUN_IN_CLAUDE_CODE.md).

## Web app

`uv run recipe app` opens the same recipe in the browser (D58, [docs/15_web_app.md](docs/15_web_app.md)): a FastAPI server over the same pipeline and gates, and a Next.js UI in the brand's colours and font. Three modes: **Automatski** (one click to three posts; the gates pass on their own only without a failed blocker), **S mojim provjerama** (it stops at the plan and at the posts), and **Demo bez AI** (the delivered run replayed offline in about a minute, no Claude Code needed). Tabs for **Projekti** (every brand with its runs, and a new project's brief with a check of its shop), **Konkurencija** (the competitor benchmark), **Postavke** and **Dokumentacija** (D59). **Nove objave iz iste analize** starts a new set of posts at the plan, reusing the research and the analysis: measured once at 10 minutes instead of 18; with the same brief it made the same three topics in new wording.

Nothing real starts on one click: before a real run the app checks the project's shop and its Instagram evidence, names what failed, and asks (about 18 minutes and $4.5 API-equivalent, measured). A new project needs a shop that sends its schema.org product data in Croatian (the recipe's product facts come from it) and the brand's Instagram evidence, captured by a person; competitors are added in its brief, and Konkurencija explains how (there is no competitor search). Steps: [docs/app/running.md](docs/app/running.md).

The AI's work is visible as it happens:
- every AI call with an excerpt of what it returned;
- the brand DNA the analysis settled on;
- on the plan, a fact's verbatim quote highlighted in the saved product page;
- on each post, the AI reviewer's six scores and the feed image it compared the post with;
- on the delivery, the three new posts above the brand's profile grid, and what a person changed at the gates, as the stored diffs against the AI's version.

Edits at the gates are stored as diffs, exactly as in the terminal, and the delivery is the same folder. In the app, the delivered run (marked „Predani run“) shows its 46 AI calls in order and the author's gate edits.

![The app while the recipe runs (demo): every AI call with an excerpt of its answer, and the brand DNA](docs/app/app_progress.jpg)

![Gate B in the app: the post in a phone frame, the AI reviewer's six scores and the feed image it compared the post with](docs/app/app_post.jpg)

![The delivered run in the app: what the author changed at the gates, as the stored diffs](docs/app/app_human_edits.jpg)

The app's own documentation (running it, the flow, the architecture, the AI, the roadmap): [docs/app/](docs/app/README.md).

## Requirements

| Tool | Why | Install |
|---|---|---|
| Claude Code, logged in (Pro/Max subscription) | All AI steps (`claude -p`) | <https://claude.com/claude-code> · `claude auth status` |
| uv | Python 3.12 environment | `brew install uv` |
| ffmpeg | Reel encoding | `brew install ffmpeg` |
| Chromium (via Playwright) | Rendering HTML templates to PNG/frames | `uv run playwright install chromium` |
| Node.js 22+ with pnpm (or npm) | Only for the web app: `recipe app` builds its UI once | `brew install node pnpm` |

Optional: smaller subscription plans can use a lighter model for the whole run: `--model sonnet`.

## Phases

| # | Phase | Input | Does | Output |
|---|---|---|---|---|
| 1 | Brief | `inputs/<brand>/brief.yaml` (+ Instagram evidence, logo) | Validates the brief, checks that each URL answers (one request each; robots.txt is read in research), normalises screenshots | `01_brief.json` |
| 2 | Research | brief | Fetches the website (robots.txt respected), extracts facts with **verbatim quotes verified by code**, downloads product images, logo, site fonts/colours | `facts.json`, `assets/`, `02_sources/`, `instagram_posts.json` |
| 3 | Analysis | sources, facts, screenshots | Code statistics → vision observations → evidence-linked findings → brand tokens | `03_brand_analysis.md`, `brand_tokens.json` |
| 4 | Plan | analysis, facts, claims | 3 posts: goal, format, concept, grounded messages, rationale; code checks | `04_plan.md` → **Gate A** |
| 5 | Production | approved plan | Croatian copy + slide layout (refs required) → deterministic rendering with real product photos | `05_posts/P1…P3/` |
| 6 | QA & delivery | posts | 16 code checks + one vision review per post (4 more checks), one fix retry → **Gate B** → package | `06_qa_report.md`, `delivery/` |

Resume or re-run from any phase: `uv run recipe run --run runs/<run-id> --from <phase>` · status: `uv run recipe status --run runs/<run-id>`.

## Human actions

| When | Action | Why |
|---|---|---|
| Before the run | Instagram evidence: screenshots of the profile and at least the 12 latest posts (the demo has 15) + `posts.yaml` with URLs and **verbatim captions** — see `inputs/gymbeam-hr/instagram/posts.example.yaml` (~25 min) | `instagram.com/robots.txt` disallows automated agents; the recipe never scrapes Instagram |
| Before the run (once) | Copy the Croatian wording of the EU health claims from EUR-Lex into `rules/claims_allowlist.yaml` | EUR-Lex blocks automated requests; until verified, QA blocks all health claims |
| Gate A | Approve or edit the plan | Strategic choice |
| Gate B | Approve, edit a caption, or edit the text and sources on a post's images | Final brand/legal sign-off; edits are stored as diffs; an image edit is re-rendered, re-checked and re-reviewed by the AI reviewer (an edit that breaks a copy rule changes nothing; the post is restored if rendering or the review fails) |
| Gate B (when needed) | `recipe add-fact` for a page sentence the extraction missed; `recipe approve --gate posts --rerender P<n>` after a template fix | Code verifies the fact's quote on the saved page; the manifest records both |
| After Gate B (optional) | A short justification per post (`05_posts/P<n>/justification.md`) | Shown in the delivery as the author's "why this post" (written with the assistant, approved by the author) |

## Learning loop (prototype)

```bash
uv run recipe learn propose                 # signals from all real runs → learning/<session>/proposals.md
uv run recipe learn apply <ID>              # apply one validated proposal (rules/ or prompts/), verified through QA
uv run recipe learn apply <ID> --done "…"   # record a manual (template/code) change so its effect is measured
uv run recipe learn revalidate <SESSION>    # re-check open proposals after a rule/code fix (no AI call)
```

Code collects gate edit diffs, failed checks, reviewer notes and retries. One AI call proposes at most six changes. Code rejects any pattern that misses its own evidence or would block copy that was already approved. Nothing reaches the rules without a human `apply`. Every applied change is logged in `learning/ledger.yaml`, and the next session shows how often its checks failed before and after. The delivery viewer shows the ledger and the latest session (section "Učenje"). Details: [S09](docs/10_specs/S09_learning.md).

**The brand's own idiom (D42).**
- Captions stay within the brand's measured length, with some of its own captions as tone examples.
- Headlines are in capitals with one keyword in the accent colour.
- A carousel opens with the official product photo.
- The product is on every slide.
- The reel has one dark rhythm with words appearing one by one.
- The AI reviewer scores brand fit against the brand's feed.

**Publishing slots (D43).** The brand's posting times are decoded from its post links. All its own posts went out on the hour, reels mostly at 18:00. The delivery suggests a slot for each post.

**Competitor benchmark (D41).** The brief may list up to three competitors, with evidence captured the same way as the brand's. The analysis compares them with the brand (DIM-12 findings, a statistics table), and code requires every planned post to say how it differs. See [docs/14_competitor_benchmark.md](docs/14_competitor_benchmark.md).

So far: five sessions, fourteen changes applied by the author, six proposals rejected by code. The measured effects are mixed. Measured on 29 November over the author's runs since each change (most of them are not in the package; the unattended runs' QA reports are in [docs/evolution/unattended_runs/](docs/evolution/unattended_runs/)): the test-scope rule (L-20261128-1731-01) cut QA-TRU-05 failures from 2 of 6 posts to 5 of 24, and running the language list before QA (L-20261128-1941-05) cut QA-LNG-01 failures from 3 of 12 posts to 0 of 15. Most other changes showed no measurable effect. With samples this small, this is a signal, not proof.

## Configuration

| File | Holds |
|---|---|
| `.env` (from `.env.example`) | `LLM_PROVIDER=claude_cli` (default) · `stub` (replays fixtures, no AI) · `anthropic_api` (experimental, not built) |
| `recipe.yaml` | Model and effort per task, retries, QA thresholds, fetch limits |
| `inputs/<brand>/brief.yaml` | Everything brand-specific, including desk-research notes, how the shop's pages are read (`site`) and extra fonts (D53). A new brand is a new folder, with no code changes, if its shop publishes schema.org product data and it posts in Croatian (`hr-HR`; the language rules are Croatian). Some readings still follow this shop's conventions: variant names (size and flavour) and the flavour colours. So far only GymBeam has been run. |
| `rules/*.yaml` | Claims allow/denylist, Croatian language rules, fact vocabulary |

Precedence for the model: `--model` > `recipe.yaml` > prompt front matter.

## What may vary between runs

Current Claude models do not accept sampling parameters, so wording and concept choices vary. Comparable quality comes from structure: schemas, the verified fact store, the claims rules, fixed templates and brand tokens, automated QA and the human gates.

- **May vary:** copy wording, which valid concept is chosen, which facts are emphasised, layout choices within templates.
- **Does not vary:** product photos and logo (used unmodified), claim wording, brand colours and font, formats and sizes, address form, the rules every post must pass.

## Development

```bash
uv run tools/check.py                                                  # all checks: ruff, mypy, every test, links, secret scan (~2 min, offline)
uv run pytest -m "not e2e"                                             # every test except the end-to-end ones (about 4 s)
LLM_PROVIDER=stub uv run recipe run --brief inputs/gymbeam-hr/brief.yaml --auto-approve   # full run without AI (live pages)
uv run recipe deliver --run runs/<id>                                  # rebuild delivery/ after a later Gate B edit (no AI)
```

The end-to-end test (`tests/test_e2e.py`, D51) replays the delivered run offline:
- the stub answers with its recorded AI responses (`tests/fixtures/llm/`);
- the pages and images come from its `02_sources/`, and any real HTTP request fails the test;
- Gate A gets the plan the author approved, through the same path as `recipe approve --gate plan --edit`.

With the same pages and the recorded AI answers, it checks that the sources and the analysis reproduce the delivered run exactly (the facts too, except ten values narrowed to their quotes since D45) and that production passes the AI drafts through unchanged. This proves the code around the AI is deterministic; the model itself is not re-run, so it says nothing about how a new AI answer would differ. It also checks that every fact on a post is verified on its saved page, and that rendering, QA and delivery are complete.

Two differences come from changes made after delivery (D45), and the test checks them too:
- ten fact values that said more than their quote are now the quote;
- without competitors in the brief, the first plan passes without the repair round.

The delivered run is committed under `runs/`, so a fresh clone (and CI) runs this test too. A manual stub run fetches the live pages, so a changed page can change a fact.

The real AI provider is tested against a fake `claude` program on `PATH` (`tests/test_claude_cli.py`, D52). The fake records the command line, stdin and working folder and answers with the fields a real `claude -p` envelope has. The tests cover retries, timeouts, schema repair, refusals and the nested-session guard. No test can reach the real CLI.

The web app has two end-to-end tests of its own (`tests/test_web_app.py`): the demo through both gates to the delivery through the API, and Chromium clicking through the built UI against the real server.

CI (`.github/workflows/checks.yml`) runs the same `uv run tools/check.py` on Ubuntu for every push to `main` and every pull request, after `uv sync --locked`, ffmpeg, Chromium and the UI build.

Every real run saves each structured AI response to `runs/<id>/llm_responses/`; copy them to `tests/fixtures/llm/` to refresh the stub.

Submission tooling ([docs/10_specs/S08_submission.md](docs/10_specs/S08_submission.md)):

```bash
uv run python tools/time_report.py                                   # author-active vs AI-generation time from session logs
uv run python tools/build_pdf.py --run runs/<id> --author "…" --refinement "…" --clean-room "…"   # ≤ 2 pages, no TODOs
uv run python tools/package.py --run runs/<id> --extra-run runs/20261128-1940_gymbeam-hr   # the ZIP sent with the e-mail: this commit with both runs (D53)
```

## Repository

```
recipe/        Python package: phases/, providers/ (claude_cli, stub), render/, qa/, schemas/, api/ (the web app's server)
web/           the web app's UI: Next.js static export, Tailwind, shadcn/ui (sources only; built once by `recipe app`)
prompts/       versioned prompt per task (front matter: id, version, model, effort)
templates/     HTML/CSS templates (feed, reel) + Inter font (OFL)
rules/         machine-readable rules (claims, Croatian, fact vocabulary)
inputs/        brief and human-provided evidence per brand
runs/          one folder per run = full audit trail (manifest, sources, prompts, responses, posts)
learning/      learning sessions (signals, proposals) and the ledger of applied changes
tests/         unit tests, the provider against a fake `claude`, the offline replay (fixtures/llm/ = recorded AI responses)
tools/         check.py (every check), build_pdf.py, package.py, time_report.py, calibrate.py
submission/    the PDF (recipe_overview.pdf) and its template
docs/          task, requirements, analysis, architecture, decisions, specs (10_specs/), rules (11_rules/)
spike/         provider spike used to verify `claude -p` behaviour
.github/       CI: workflows/checks.yml runs tools/check.py on every push to main and every pull request
```

Design documentation starts at [docs/README.md](docs/README.md). How six development runs and the final run found weaknesses and what changed: [docs/13_evolution.md](docs/13_evolution.md).

## Limitations

- Instagram data comes from human-provided screenshots and captions, pasted or transcribed from the screenshots and labelled accordingly (no API access to the brand's account).
- Health claims are used only after their Croatian wording is verified by a human on EUR-Lex.
- The `anthropic_api` provider and generative-image backgrounds are not built (no key to test them). Researched next step: Higgsfield for still and motion backgrounds behind the real product; the product, logo and text are never generated ([D34](docs/08_decisions.md), [research](docs/03_tech_stack.md)).
- Croatian copy is checked by rules and an AI proofreader; no native Croatian proofreader was available.
