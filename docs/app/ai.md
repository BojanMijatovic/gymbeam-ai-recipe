# AI in the app

## Who does what

The AI judges and writes; code checks, measures and renders. Six AI tasks, all `claude-opus-5-5` through Claude Code's headless `claude -p`, with the effort set per task in `recipe.yaml`:

| Task | Effort | Does | Code around it |
|---|---|---|---|
| `research.extract_facts` | medium | Facts from each product page, each with its verbatim quote | Keeps a fact only if its quote is on the saved page; a value may only say what its quote says |
| `analysis.visual` | medium | Reads the Instagram screenshots: post type, colours, people, text | Counts, caption lengths, hashtags, posting times |
| `analysis.synthesis` | high | Findings about the brand, each linked to its evidence and labelled | Brand tokens: colours, font, caption range measured from the brand's own captions |
| `plan.generate` | high | Three posts: goal, format, concept, messages citing facts, reasons citing findings | Plan rules: coverage, differentiation from competitors, claims |
| `production.copy` | high | Croatian caption and on-image text, a template per slide or scene | Slot limits, refs, the Croatian rules, rendering with the official photos |
| `qa.review` | medium | Claims, language, label legibility and a six-part rubric, from the rendered images | 16 code checks: formats, safe zones, references, claims, language, image integrity |

Health claims are allowed only in EU-authorised wording a person entered from EUR-Lex; without it the posts state facts only (Reg. 432/2012).

## What the app makes visible

| | Where | Shows |
|---|---|---|
| W1 | While the run works, and on the delivery | Every AI call with its task, model, effort, time, tokens and cost, and an excerpt of what came back |
| W2 | After the analysis | The brand DNA: colours with their evidence label, the font, the voice, the first findings |
| W3 | The plan (Gate A) | A fact's verbatim quote highlighted in the saved product page, with the link |
| W4 | The posts (Gate B) | The reviewer's six scores and the feed image it compared the post with |
| W6 | The delivery | What the author changed at the gates, as diffs against the AI's version |

Every score is labelled „AI ocjena“: the reviewer is the writer's model family and is not calibrated against people (D49). The demo labels its answers as recorded.

## Measured time and cost

The first real run from the app (automatic, 2026-11-29): **18 min 19 s, 18 AI calls, $4.51** API-equivalent (a subscription does not bill per call).

| Phase | Time | AI calls |
|---|---|---|
| Research | 2:26 | 2 |
| Analysis | 5:04 | 6 |
| Plan | 1:26 | 1 |
| Production | 5:21 | 5 (three posts, one repair round, one rewrite for the QA retry) |
| QA | 4:02 | 4 (three reviews, one review of the retry, which scored worse and was not kept) |

The delivered run made 46 calls ($10.20), because each Gate B edit was re-reviewed (32 reviews).

New posts from the same analysis, measured once (`20261129-1716`, automatic, on the delivered run's analysis): **10 min 8 s, 13 AI calls, $2.59**. Plan 1:32; production 4:23 (three posts, two repair rounds); QA 4:13 (three reviews, and for P1 and P2 one QA retry each: a rewrite and its review, which scored worse and was not kept). AI reviewer 4.0 / 4.3 / 3.7, no blocker. The plan works from the same brief and does not see earlier posts, so it made the same three topics as the delivered run, in new wording.

## Making a set of posts faster

| Lever | Saves | Status |
|---|---|---|
| **New posts from the same analysis:** reuse brief, research and analysis, start at the plan | 8.2 of 18.3 min, $1.92 of $4.51 (measured: 10 min 8 s, $2.59) | **Built** (D59); the same brief gives the same topics in new wording (roadmap: new topics) |
| The three copy calls and the three reviews in parallel | 5–6 min | Roadmap: the engine stayed frozen this sprint |
| The five screenshot readings in parallel | 2–3 min | Roadmap |
| Lower effort for the synthesis, measured on frozen briefs | 1–2 min | Roadmap, only with a quality check |
| An AI draft of the brief from the shop's pages | about 10 min of the person's time | Roadmap |

Together, about 6–7 minutes for a new set of posts from a known brand.
