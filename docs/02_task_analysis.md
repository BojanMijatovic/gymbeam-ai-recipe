# 02 — Task analysis

What the task is really asking for, where submissions typically fail, and the principles this solution follows.

> Internal working document — not part of the submission package ([S08 §2](10_specs/S08_submission.md)).

---

## 1. What is actually being evaluated

The visible deliverable is three Instagram posts. The real deliverable is the **recipe**: a repeatable AI production process that someone else can run and get comparable results with.

The role is "AI Products", so the reviewers are assessing **product and systems thinking**, not just creative output:

| They ask for… | What it really tests |
|---|---|
| "a recipe we can repeat" | Can you build a process, not a one-off? |
| phases with input → process → output | Can you decompose a workflow and define clean interfaces? |
| "resume from a saved phase" | Do you design for failure and long-running AI jobs? |
| "verified vs assumption vs unavailable" | Do you handle AI hallucination risk and data provenance? |
| "logo, product, label must stay accurate" | Do you know the limits of generative models and design around them? |
| "don't invent properties, prices, statements" | Do you build guardrails, not just prompts? |
| "one concrete example of your own refinement" | Do you exercise judgement over AI output? |
| "how would it learn from comments/approvals/results" | Can you think about evaluation and iteration of an AI product? |
| "time spent, active vs waiting" | Are you honest and do you measure? |

The three posts prove the recipe works; their quality matters (E-2), but a beautiful one-off with a weak recipe will lose to a solid recipe with good posts.

---

## 2. Hidden requirements & common failure points

| # | Failure point | Why it fails | Our counter-measure |
|---|---|---|---|
| F1 | Letting an image model "draw" the product | Generative models distort labels, logos and packaging text — directly violates R-15 | Real packshots and logo from the webshop are composited **unmodified**; AI only does art direction and optional backgrounds |
| F2 | Copying marketing claims from the website as facts | Food-supplement health claims are regulated in the EU (Reg. 1924/2006); "it's on their site" ≠ "we may claim it" | Health-claims allowlist; product facts and health claims are separate categories ([05](05_health_claims_compliance.md)) |
| F3 | No provenance on analysis | Violates R-07/R-08; reviewers cannot tell fact from LLM guess | Every fact has source URL, capture date and status label |
| F4 | Recipe depends on the chat it was built in | Violates R-27; reviewer cannot reproduce | All prompts are files in the repo; all manual steps documented; manual edits logged |
| F5 | AI-rendered text on images | Misspellings, broken Croatian diacritics (č ć š ž đ) | All on-image text rendered by HTML/CSS with a font that supports Croatian |
| F6 | Wrong language variant | Brand is Croatian; LLMs writing Croatian are known to drift into Serbian/Bosnian vocabulary and ekavian spelling, and no native Croatian proofreader is available for this project | Croatian language QA incl. a Serbian-variant denylist; final human read-through |
| F7 | Wrong form of address | The brand consistently uses formal/plural "Vi" — informal "ti" would break brand voice | Address form is a brand token; QA checks consistency |
| F8 | Prices / promo deadlines in posts | They change daily (Black Friday now); sources already disagree | No prices or promo dates in posts (D9) |
| F9 | Only a results page | Explicitly "not enough" (R-19) | Runnable CLI + committed example run |
| F10 | Secrets in the submission | Explicitly forbidden (R-30) | `.env.example`, `.gitignore`, secret scan before ZIP |
| F11 | Over-engineering past the deadline | 2.5 days available | Explicit must / nice-to-have split, MVP build scope and cut-line ([09](09_project_plan.md)) |
| F12 | Scraping Instagram | `instagram.com/robots.txt` disallows all automated agents; Meta's terms require written permission | No automated Instagram access; human-provided screenshots + URLs, transcribed by vision (D15) |

---

## 3. What "senior / lead level" means here

Not "more AI". It means **deliberate decisions about where AI adds value and where deterministic code must guarantee correctness**, plus the engineering hygiene that makes the result trustworthy and repeatable.

| # | Principle | In practice |
|---|---|---|
| P1 | **AI where it adds value, code where it must be exact** | LLM: analysis, planning, copywriting, art direction, review. Code: compositing real assets, typography, sizes, checks. |
| P2 | **Grounded generation** | The LLM writes only from a fact store; every claim in a caption maps to a fact ID or an authorised health claim. |
| P3 | **Phases as files** | Each phase reads files and writes files. Any phase can be re-run or resumed. Intermediate results are the audit trail. |
| P4 | **Automated QA + human gates** | Machine checks catch the objective errors; humans approve the plan and the final posts. Both are logged. |
| P5 | **Brand-agnostic recipe** | Everything brand-specific lives in `inputs/<brand>/brief.yaml` and its referenced files. The same code runs for another brand. |
| P6 | **Measured** | `manifest.json` records models, prompt versions, durations (active vs waiting), iterations — feeds the PDF directly. |
| P7 | **Honest about limits** | Unavailable sources, conflicting data and known weaknesses are stated, not hidden. |
| P8 | **Scoped to the deadline** | A small, finished, verified core beats a large unfinished system. |

---

## 4. Scope

### Must (the core — not negotiable)
- 6-phase pipeline runnable from one command, resumable per phase
- Fact store with provenance + health-claims guardrail
- 3 finished posts (reel, carousel, image), captions in Croatian
- Automated QA report + human approval gates
- README, `.env.example`, committed example run, 1–2 page PDF
- Clean-room re-run before submission

### Nice-to-have (only if time allows, in this order of priority)
1. Optional generative-image plugin (AI backgrounds) behind a provider switch (researched candidate: Higgsfield, D34 — next version)
2. Same recipe run on a second brand (e.g. Dida Boža) — one post as proof of generality
3. Small web form for the interactive brief

### Out of scope
- Publishing to Instagram
- Implementing the learning loop (proposal only, as the task allows)
- Generative video in this version (Higgsfield researched for motion backgrounds in the next version, D34) / AI people / influencer likeness
