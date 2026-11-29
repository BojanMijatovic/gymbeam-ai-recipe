# 08 — Decision log

Architecture Decision Records in short form. Each decision states context, the choice, rejected alternatives and consequences. Status: `Accepted` · `Proposed` (awaiting confirmation) · `Superseded`.

---

### D1 — Brand: GymBeam Hrvatska (@gymbeamhr)
- **Status:** Accepted (2026-11-27)
- **Context:** Task recommends GymBeam HR; any real brand with an IG profile is allowed.
- **Decision:** Use GymBeam HR.
- **Why:** Richest public data (large webshop with server-rendered product pages and clean packshots); a well-known brand makes consistency easy to judge against a clear reference; supplements make the fact-vs-claim guardrail meaningful.
- **Rejected:** A smaller/less known brand — fewer public assets and facts to ground the posts in.
- **Consequences:** The result rests on the quality of the recipe, not on brand novelty. A second-brand run is a nice-to-have proof of generality.

### D2 — Text/vision AI via Claude Code headless (`claude -p`), Anthropic API as fallback
- **Status:** Accepted (2026-11-27) — `claude -p … --output-format json` returned `OK` in a plain terminal; auth via claude.ai Max subscription
- **Context:** No API keys, zero budget. Task names Claude Code as an acceptable environment.
- **Decision:** `LLM_PROVIDER=claude_cli` by default; `anthropic_api` behind the same interface, labelled **experimental, untested** (no key available to test it — D17). In the end it was not built: selecting it stops with a clear message.
- **Rejected:** API-only (no key available); prompt-package-only without code (user chose code; weaker on resumability and QA).
- **Consequences:**
  - Reviewers need Claude Code *or* an Anthropic key.
  - The CLI's default model changes with its version (test returned `claude-opus-4-6` on v2.1.63) → model is always pinned with `--model` and the actually used model is read from `modelUsage` into the manifest.
  - Each call carries ~23K tokens of Claude Code default context → the provider replaces the system prompt and disables tools/MCP for text steps, and phases batch their work.
  - `total_cost_usd` is logged as an API-equivalent estimate (not billed on a subscription).
  - Cannot be run from inside a Claude Code session (nested-session guard) → the pipeline is started from a normal terminal.

### D3 — Hybrid visuals: AI art direction + deterministic rendering + real product assets
- **Status:** Accepted
- **Context:** R-15 requires accurate logo/product/label; image models distort labels and Croatian text; no image-API budget.
- **Decision:** Claude produces slide specs and copy; HTML/CSS templates render PNG/MP4; packshots and logo come unmodified from the webshop. Generative images are an optional plugin for backgrounds only.
- **Rejected:** Fully generated images (label/text errors); local diffusion models (setup cost, poor reproducibility).
- **Consequences:** Guaranteed product accuracy and diacritics, high reproducibility, zero cost. Trade-off: no photorealistic AI scenes by default — mitigated by webshop lifestyle photos and the optional plugin. Brand assets (logo, packshots) are used only inside this unpublished demonstration, as the task requires.

### D4 — Fact store with provenance + EU health-claims allowlist
- **Status:** Accepted
- **Context:** R-07, R-08, R-17; EU Reg. 1924/2006 for supplements; webshop marketing copy contains statements that are not authorised claims.
- **Decision:** `facts.json` (source URL, date, status, conflict flag) for product facts; `claims_allowlist.yaml` / `claims_denylist.yaml` for health claims; every statement in copy references an ID; QA enforces.
- **Rejected:** Free-form copywriting with a "be accurate" instruction.
- **Consequences:** More upfront work; produces the strongest "own refinement" example for the PDF.

### D5 — Phases communicate only through files; resumable with `--from`
- **Status:** Accepted
- **Context:** R-20–R-23, R-27.
- **Decision:** Six phases; each validates input/output schemas; manifest tracks hashes; downstream marked stale on upstream change.
- **Rejected:** Single mega-prompt; in-memory orchestration.
- **Consequences:** Intermediate results double as deliverables and audit trail.

### D6 — Form of address: formal/plural "Vi"
- **Status:** Accepted; re-confirmed 2026-11-28 on the 15-post evidence: 13 'vi' forms vs 3 'ti', and 'ti' appears only in an influencer's own caption (finding A-004 of the delivered run)
- **Context:** 3/3 sampled captions and webshop copy use "Vi".
- **Decision:** "Vi" is a brand token; QA checks consistency.
- **Rejected:** Informal "ti" (common in fitness, but not this brand's voice).

### D7 — No people on visuals
- **Status:** Accepted
- **Context:** People are optional (task §4); identity consistency across frames is hard; likeness rights; alt-text of recent posts mentions no people.
- **Decision:** Product- and typography-led visuals only.
- **Rejected:** AI-generated people / influencers.
- **Consequences:** R-16 not triggered. If full analysis shows people are central to the brand's feed, document the deviation in the PDF.

### D8 — Languages: captions in Croatian; documentation and PDF in English
- **Status:** Accepted
- **Context:** Brand is Croatian; submission may be HR or EN; LLM-written Croatian tends to drift into Serbian/Bosnian forms, and no native Croatian proofreader is available.
- **Decision:** All post copy in standard Croatian with language QA; long-form documentation in English.
- **Consequences:** Croatian is confined to short, heavily checked texts (copy), which get a dedicated QA step and a human read-through.

### D9 — No prices, discounts, promo dates or ratings in posts
- **Status:** Accepted
- **Context:** Prices and promos change daily (Black Friday ongoing); ratings conflict between pages.
- **Decision:** Exclude them from posts (denylist DN-05, DN-06). Keep snapshots in research for reference only.
- **Consequences:** Posts stay evergreen and verifiable.

### D10 — Python-only stack (Playwright + ffmpeg for video)
- **Status:** Accepted
- **Context:** Deadline; reviewers must install it easily.
- **Decision:** One language; reels rendered from HTML/CSS frames via Playwright and encoded with ffmpeg.
- **Rejected:** Remotion (adds Node toolchain + licence considerations).

### D11 — Delivery as GitHub repository and ZIP
- **Status:** Accepted (2026-11-27); reversed by D53: the public repository is the submission, and a ZIP of the same commit goes with the e-mail
- **Context:** Task accepts GitHub or ZIP.
- **Decision:** ZIP attached to the e-mail is the guaranteed path (a private repo is unreadable to reviewers without an invite); GitHub repo as an optional extra; example run included in both. Details: [10_specs/S08_submission.md](10_specs/S08_submission.md).

### D12 — Model: `claude-opus-5-5` for every task; effort tuned per task
- **Status:** Accepted (2026-11-27)
- **Context:** Aliases verified: `opus` → `claude-opus-5-5`, `sonnet` → `claude-sonnet-5-5`, `fable` → `claude-fable-5-2`. Subscription path → no per-call billing; quality of Croatian copy and judgement drives the result.
- **Decision:** One model (`claude-opus-5-5`) pinned for all tasks; reasoning depth set per task with `--effort` (low → high); cheaper models only as an explicit per-task config override.
- **Rejected:** Sonnet for cheaper steps by default (cost is not the constraint here; one model = simpler, consistent behaviour); Fable 5.2 (higher price, not needed for these tasks).
- **Consequences:** Effort is the tuning lever; initial values in S07 §4, adjusted only on measured QA results.

### D13 — Reproducibility through structure, not fixed randomness
- **Status:** Accepted
- **Context:** Current Claude models reject `temperature`/`top_p`; outputs will vary between runs. The task expects comparable quality, not identical output (R-31).
- **Decision:** Constrain variation with schemas, the fact store, claim lists, templates/tokens, QA checks and human gates; document what may and may not vary (S07 §6).

### D14 — Facts must carry a verbatim quote that code verifies
- **Status:** Accepted
- **Context:** LLM extraction can paraphrase or hallucinate.
- **Decision:** `research.extract_facts` returns a quote per fact; code accepts the fact only if the quote is found in the cached source text.
- **Consequences:** Hallucinated facts are dropped mechanically; provenance becomes checkable by reviewers.

### D15 — No automated Instagram access; human-provided screenshots + URLs
- **Status:** Accepted (2026-11-27)
- **Context:** `instagram.com/robots.txt` disallows every automated agent (`User-agent: *` → `Disallow: /`) and states that automated collection requires Meta's express written permission. The first spec draft planned to fetch profile and post pages — contradicting both that file and our own "respect robots.txt" policy.
- **Decision:** The recipe never requests `instagram.com`. A human saves screenshots of the profile and the 12 latest posts, their URLs, and a **verbatim copy of each caption** in `posts.yaml` (~25 min). Captions are therefore exact human-provided inputs (`VERIFIED`, with URL); counts and visual observations read from screenshots by Claude vision are `ASSUMPTION` (machine-transcribed).
- **Rejected:** Scraping (terms + robots); third-party Instagram viewers (same data, worse provenance, 403s observed); Instagram Graph API (needs the brand's own business account and app review — not available for a demo).
- **Consequences:** One more human action, documented in S01 §5. Analysis evidence stays traceable (screenshot + URL). For a real client, the Graph API on the brand's own account is the proper source — part of the improvement proposal.

### D16 — Unattended mode for reviewers (`--auto-approve`)
- **Status:** Accepted (2026-11-27)
- **Context:** Reviewers must be able to run the procedure (R-19); interactive gates would block an unattended run.
- **Decision:** `--auto-approve` passes both gates automatically and records `decision: "auto"` in the manifest; QA blockers still stop delivery.
- **Consequences:** Same pipeline for humans and reviewers; the difference is visible in the manifest.

### D17 — Scope and simplifications after review
- **Status:** Accepted (2026-11-27)
- **Context:** Self-review and an independent AI review ([12_review_log.md](12_review_log.md)) found the MVP too large for the deadline and some paths untestable.
- **Decision:**
  - Docs frozen; further changes only via a decision-log entry.
  - `anthropic_api` and all image providers are experimental or deferred; nothing untested is advertised as working.
  - The LLM QA checks run as **one `qa.review` vision call per post** (claims, language, label legibility, rubric) instead of three.
  - Instagram transcription merges into `analysis.visual`; captions come verbatim from `posts.yaml`.
  - Fix loop: **1 retry** per post.
  - Reel: if no valid MP4 by Saturday 13:00, fall back to an ffmpeg crossfade of still scenes.
  - At least 3 hours on Saturday reserved for visual polish with the real assets.
- **Consequences:** Fewer LLM calls (≈ 15–20 per run), less code, and more time for what reviewers see first: the posts.

### D18 — Post concepts constrained by the claims rules
- **Status:** Accepted (2026-11-27)
- **Context:** Review showed that (a) a reel cannot show an authorised claim with its condition legibly; (b) "myth vs fact" about creatine invites unauthorised safety claims; (c) only one Just Whey packshot is known, so per-flavour images could show the wrong label.
- **Decision:** In reels, health claims appear in the caption only; the education carousel uses a closed list of supportable statements; the flavour tiles are text-only unless an official image exists for each flavour.
- **Consequences:** Encoded in [11_rules/claims.md](11_rules/claims.md), [11_rules/visual.md](11_rules/visual.md) and [07](07_content_plan_draft.md).

### D19 — Copy and slide layout in one call (`production.copy`); art direction is code
- **Status:** Accepted (2026-11-27, build)
- **Context:** S05 planned two LLM calls per post (copy, then art direction). With fixed templates, slot limits and tokens, the second call only maps texts to template slots.
- **Decision:** One `production.copy` call returns caption + slides with the chosen template, texts, refs, asset and scene durations; code validates slot limits, refs, reading time and formats, with one repair round.
- **Consequences:** ≈ 3 fewer LLM calls per run; `production.art_direction` is not used.

### D20 — Official product images filtered by vision before use
- **Status:** Accepted (2026-11-27, build)
- **Context:** Of 14 official product images, 8 are promo bundles (gift T-shirts/socks, orange promo backgrounds) and one carries claim badges ("rapid effect"). Using them would imply a promotion or an unauthorised claim.
- **Decision:** `analysis.visual` flags `promo_or_gift_items` and `claim_badges`; only clean packshots/lifestyle images with legible labels and no people are `usable_in_posts`.
- **Consequences:** Demo uses AS-002, AS-003, AS-004 (creatine) and AS-010 (Just Whey).

### D21 — Brand font and accent colour measured from the site CSS (font discovery moved into MVP)
- **Status:** Accepted (2026-11-27, build)
- **Context:** Deferred in the MVP plan, but cheap: the site's stylesheets declare `Inter` (OFL licence) and `#FF4100` is the most frequent colour, matching the packaging.
- **Decision:** Phase 2 reads linked stylesheets (robots-checked) into `font_candidates.json` and CSS colour frequencies; Inter is bundled locally (`templates/fonts/`, OFL).

### D22 — EUR-Lex wording entered by a human
- **Status:** Accepted (2026-11-27, build)
- **Context:** EUR-Lex answers automated requests with an empty `202` (bot protection); the recipe does not get around it.
- **Decision:** The Croatian claim wording is copied by a human from the EUR-Lex page into `rules/claims_allowlist.yaml` (`text_hr`, `condition_hr`, `source_url`, `verified_at`, `verified: true`). Until then QA blocks all health claims and posts use product facts only.

### D23 — `--restricted` on every provider call
- **Status:** Accepted (2026-11-27, spike)
- **Context:** Spike item (d): `--restricted` works with the claude.ai login, ignores user/project/local settings (hooks) and reduces per-call overhead from 834 to 577 tokens; Read remains available for vision.
- **Decision:** Added to the provider's fixed flags (never `--bare`, which needs an API key).
- **Consequences:** A reviewer's personal Claude Code settings cannot change recipe behaviour; 22,820 → 577 tokens overhead in total (−97 %).

### D24 — Colour tokens with unambiguous roles
- **Status:** Accepted (2026-11-27, first real run)
- **Context:** The real synthesis named the orange `primary` and a light grey `accent`; templates used `accent` for big colour blocks, so covers and numbers turned grey. The reviewer scored the result "won't stop the scroll".
- **Decision:** Roles are `brand` (signature colour for large blocks), `ink` (text, dark surfaces), `paper` (light surface), `neutral` (quiet surface), `on_brand`, `on_ink`; the renderer maps them to template variables.

### D25 — No dosing content
- **Status:** Accepted (2026-11-27, first real run)
- **Context:** A "how to use creatine" carousel ran into the label's own conflict ("1 scoop = 5 g" vs "3 g daily as the baseline, 5 g according to newer studies"). The QA reviewer asked to show the full statement; the retry then hit the dosage denylist (DN-08) and was blocked.
- **Decision:** Plans contain no dosing guides; usage facts may describe how to mix, never how much to take; the only allowed amount is an authorised claim's condition.

### D26 — Reel timing and lists in code
- **Status:** Accepted (2026-11-27, first real run)
- **Context:** The model's scene durations broke the reading-time rule twice (one repair call took ~3 min); the flavour reel used fact scenes for lists and scored 2.8/5.
- **Decision:** Scene durations are computed from the reading-time rule and scaled to 15–18 s; enumerations use `T-scene_list` (≤ 3 equal-weight numbered items per scene, numbering continues across scenes).

### D27 — Text/image overlap is a code check
- **Status:** Accepted (2026-11-27, first real run)
- **Context:** The vision reviewer found a cover sub-line running into the product card. Collisions are geometry, so code can catch them deterministically.
- **Decision:** QA-FMT-05 also fails when a text box overlaps a product card or the logo (bounding boxes from `render.json`).
- **Evidence:** In the second real run it caught 5 collisions on a carousel where a retry had added product cards to fact slides; the fact-card template now switches to a two-column layout when an image is present.

### D28 — Typesetting in code
- **Status:** Accepted (2026-11-27, second real run)
- **Context:** "30" and "g" ended on different lines; "Anti-Doping" broke at the hyphen; the model wrote "1." into items that the template already numbers.
- **Decision:** Before rendering, code inserts non-breaking spaces between numbers and units (and after ≥/≤), non-breaking hyphens inside words, and strips hand-written enumeration from list items.

### D29 — Retry only when it can help; never deliver a worse version
- **Status:** Accepted (2026-11-27, second real run)
- **Context:** The reviewer is strict (rubric means 3.2–4.2 against a 4.0 threshold). A retry triggered by the rubric alone made a carousel worse (3.7 → 3.2, plus new blockers).
- **Decision:** Retry for blockers and concrete claim/language/format/asset issues, not for a rubric score alone (that goes to the human at Gate B). The previous attempt is kept on disk and restored if the retry scores worse (fewer blockers first, then higher rubric mean).
- **Evidence:** Third real run: 9 AI calls instead of 21, 0 blockers, no rubric-only retries.

### D30 — Line-heights that fit Croatian capitals
- **Status:** Accepted (2026-11-27, fourth real run)
- **Context:** The vision reviewer read "Sto" instead of "Što" on a reel cover: with line-height 0.96 and clipped text boxes, carons on capitals (Š Č Ć Ž) were cut on the first line and touched descenders on the next.
- **Decision:** Headline line-heights 1.06 / 1.08 / 1.12 and 0.18 em of top room in auto-fit boxes; verified with a "Što … ČĆŽŠĐ" render.

### D31 — A reel carries at most three on-screen messages
- **Status:** Accepted (2026-11-27, fourth real run)
- **Context:** The plan→production coverage check (every on-screen message must appear) met a plan with six on-screen messages; the reel reached 21.9 s and failed QA-FMT-02.
- **Decision:** Plan rule + code check: reels have ≤ 3 on-screen key messages (one per fact scene); the rest go to the caption.


### D32 — The learning loop is built as a prototype, with code as the gatekeeper
- **Status:** Accepted (2026-11-27, after the fifth real run)
- **Context:** The task asks only for a proposal (R-32). During development the loop was run by hand five times (docs/13_evolution.md): a check finds a problem, a rule changes, a re-run shows whether it helped. A model that edits its own rules unchecked could weaken a safety rule, or block valid copy.
- **Decision:** `recipe learn propose` collects signals in code: gate edit diffs, failed checks, reviewer notes, retries. One AI call (`learn.propose`) turns them into at most six proposals: a denylist pattern, a language rule, a prompt rule, or a manual change for a developer. Code then validates each proposal:
  - a pattern must catch its own evidence;
  - it must not match any approved copy from any run;
  - it must not duplicate a rule that already exists.

  `recipe learn apply <ID>` applies one validated proposal after a human chooses it. It re-checks the change through the real QA engine and restores the file if that check fails. It bumps the rules or prompt version and records the change in `learning/ledger.yaml`. The next `propose` reports how often the targeted checks failed before and after the change. Instagram performance data (Graph API) remains a proposal: it needs the brand's account.
- **Spec:** [S09](10_specs/S09_learning.md).

### D33 — The product is the visual anchor of every frame (product stage)
- **Status:** Accepted (2026-11-27, first learning session, proposal L-20261127-1426-01)
- **Context:** The first `recipe learn` session found one cause in all three posts: the packshot was a small tile, and frames left large empty areas. In the reel, the bottom ~30% of every frame was an empty colour block. The CTA frame showed no product.
- **Decision:** One "product stage" for all templates (`templates/_stage.html.j2`): a white circle with the product, plus an accent ring on light and dark frames.
  - **Reel:** every scene keeps one background colour. The stage may extend into the lower UI zone (image only, never text). Scenes without their own image use the post's first image. The product slowly zooms during a scene (×1.05).
  - **Feed:** the fact card puts text on top and the stage below. The cover and the end slide use the same stage.
  - **Variety (second learning session, L-20261127-1500-02):** the stage alternates sides on neighbouring fact slides (the logo moves to the other side) and on reel fact scenes. The hook, product and CTA frames stay centred as anchors of the rhythm. QA-FMT-05 now also fails when a product card covers the logo. That case was seen in a contact sheet, and the check is proven on a deliberately broken template.
  - **Framing in code:** `packshot_box` measures the product's bounding box on white. The template centres it and scales it as large as the circle allows (with the zoom headroom), never above its natural size. The file is never changed. A photo with its own background fills the circle instead.
- **Evidence:** Re-rendered posts of the development run: the product is about 2× larger. Safe zones, overlap and no-upscaling checks pass. The before/after images are in docs/13_evolution.md. The effect on QA-CRE-01 is measured by the next real run (learning ledger). The proposal also suggested a layout check that warns about a small packshot. It is not built, because the stage sets the product's size by construction.

### D34 — Higgsfield is the candidate for generated backgrounds in the next version
- **Status:** Accepted (2026-11-28, research; not built)
- **Context:** The posts use real packshots on flat brand colours (D2, D33). Generated backgrounds, and motion in the reel, could make them richer. Higgsfield offers about 84 image and video models behind one API, plus an official MCP server and a CLI ([03 §3.3](03_tech_stack.md)).
- **Decision:** Not in this version. Higgsfield is recorded as the first candidate for the deferred image provider, for backgrounds only:
  - Higgsfield generates the background layer, still or video. The templates composite the unmodified packshot and the typeset text on top, so the D2 rule holds: the product, the logo and text are never generated.
  - Access through `IMAGE_PROVIDER=higgsfield` (API key ID and secret in `.env`) or through the MCP server inside Claude Code (account login, no key).
  - QA-AST-01 and QA-AST-04 apply to every generated layer (sampled frames for video). A cost cap per run.
- **Rejected for now:**
  - Product ads generated from a product link (Marketing Studio): the docs do not promise an exact label, and supplement labels and claims must stay exact.
  - Adding the provider now: a reviewer could not repeat the run without a Higgsfield account and paid credits (R-31), and it could not be tested before the deadline.
- **Open:** The terms let Higgsfield train on inputs and outputs, except under enterprise agreements. Sending brand assets needs the brand's approval.

### D35 — Instagram evidence: the grid defines the sample, links are checked, transcribed captions are assumptions
- **Status:** Accepted (2026-11-28, collecting the demo evidence)
- **Context:** The demo evidence was collected from screenshots. The link list prepared the day before missed a collaboration owned by an influencer account, and two reels were copied as `/p/` links. Thirteen of the fifteen captions were read from the screenshots, not pasted.
- **Decision:**
  - The sample is every post in the brand's grid over a period (18–28 Nov, 15 posts), including collaborations owned by partner accounts.
  - Each link–screenshot pair is checked: the post time encoded in the link must match the date on the screenshot.
  - `posts.yaml` records `caption_source`. A pasted caption is `VERIFIED`; a transcribed one is `ASSUMPTION`, the same label the recipe gives other machine-read data (S00 §2).
  - Lines that name the viewer's own contacts are painted over before packaging.
- **Spec:** [S01 §5](10_specs/S01_brief.md).

### D36 — Brand colours are measured from the brand's own files and CSS, not from screenshots
- **Status:** Accepted (2026-11-28, final run, before Gate A)
- **Context:** The first run with real Instagram evidence (16 screenshots) proposed #B7482E as the brand colour and #212429 as ink.
  - #212429 is the dark-mode panel of Instagram's interface. It is in every screenshot.
  - The site's main CSS colour, #FF4100, had dropped out of the 30 candidates, because each screenshot added six colours with the same weight as a packshot.
  - The spec said to ignore interface colours, but the code did not.
- **Decision:** Palette candidates come from the logo, the packshots and the site's CSS. The five most used CSS colours are always candidates. Screenshots are not measured; vision uses them to see which candidate colours the feed uses. The final run was restarted from Phase 2 before Gate A, so the plan was generated again.
- **Evidence:** `palette_candidates.json` of the final run before and after; test `test_site_css_colours_stay_palette_candidates`.

### D37 — One numbering per post; a promised count is checked in code
- **Status:** Accepted (2026-11-28, final run, Gate B review)
- **Context:** The final run's reel had the hook "Kreatin: 3 činjenice", but the screen read 01, then a flavour list numbered 1–3, then 02. The reviewer scored coherence 2/5. The carousel's last slide started a line with "· IFS", the hook left "3" alone at a line end, and flavour names kept a spaced hyphen. The learning session ranked these as one-off or template issues, so they are developer changes.
- **Decision:**
  - When a reel numbers its fact scenes, code gives every content scene (fact or list) the next number, and list items show bullets.
  - If a hook promises a count, code checks it against the numbered scenes (reel) or fact slides (carousel). A mismatch gets the copy repair round.
  - Typesetting: a separator never starts a line, a short number stays with its word, and a spaced hyphen becomes an en dash.
- **Evidence:** Re-render of the final run's reel with unchanged copy: 01 → 02 (bullets) → 03, matching the hook. 3 new tests.

### D38 — Pre-submission review: what a human cannot fix later must be fixed by the recipe
- **Status:** Accepted (2026-11-28, after an independent AI review of the package)
- **Context:** An independent AI reviewer (a fresh Claude session given only the package) read it cold and scored it 6/10. The engineering held, but the posts did not:
  - language errors that QA had marked "minor" were shipped on the images;
  - P2's sub line was in the copy but no template rendered it;
  - the closing slide promised a summary but had no place for one;
  - the brief's inspirations reached no prompt.
- **Decision:**
  - A language error in on-image text counts as major, so it triggers the fix retry. A caption can still be corrected at Gate B; rendered text cannot.
  - `T-flavour_grid` renders the sub line. `T-cta_end` takes up to six checklist items (a drawn check mark, the product stage beside them), and the copy prompt asks for them on saves posts.
  - The plan prompt receives the brief's inspirations (rule 12: borrow only what each names, and say which post borrows what). The demo brief names the brand's three best posts from the evidence.
  - Hygiene: manifests store relative paths and the version of every rules file; the package leaves out render intermediates and turns links to internal docs into plain text.
- **Evidence:** test renders of both templates; `test_on_image_language_error_is_major`. A new final run with the author at both gates follows.

### D39 — Small text on the brand colour must pass 4.5:1
- **Status:** Accepted (2026-11-28, new final run, before Gate A)
- **Context:** In the new final run the analysis chose white as the text colour on GymBeam orange (3.5:1) and warned that this pair is for large text only. The templates also used it for sub lines and the CTA pill.
- **Decision:** Large headlines keep the brand's on-brand colour. Text under about 48 px on the brand colour (sub lines, the closing CTA pill, the reel hook's sub line) gets a colour that passes 4.5:1, chosen in code from ink and paper; black on #FF4100 is 6:1. This builds S03's deferred contrast adjustment into the templates.
- **Evidence:** `test_small_text_on_brand_colour_passes_contrast`.

### D40 — A human can edit the text on the images at Gate B
- **Status:** Accepted (2026-11-28, new final run, Gate B)
- **Context:** The new final run's P2 image said "Osam okusa i verzija bez okusa – bez sladila i aroma". That reads as if the whole range had no sweeteners, but the flavours contain stevia. QA flagged it (QA-TRU-05, major) after its one retry. Gate B could only edit captions, so the only ways out were another production gamble or shipping the error. The independent AI review had named the same gap.
- **Decision:** `recipe approve --gate posts --edit-slides P<n>` opens the post's on-image text (every template slot, plus the alt text) in `$EDITOR`.
  - Templates and slide count stay fixed.
  - The copy rules are re-checked first, so a rule-breaking edit changes nothing.
  - The post is re-rendered, its code checks and the AI review run again, the QA report is updated, and the diff is stored, so `recipe learn` reads it like any gate edit.
  - Any failure restores the post.
- **Evidence:** `test_gate_b_slide_edits_change_text_only`; an end-to-end run on a copy of the run (stub review) and a rollback test (the AI review blocked inside a Claude Code session).
- **Follow-ups from the first use:**
  - The QA report lists every Gate B edit. AI findings about a caption that predate its edit are marked as such.
  - `recipe deliver --run` rebuilds `delivery/` after a later edit, with no AI.
  - A one-letter word never ends a line ("Bijela čokolada s / kokosom").

### D41 — Competitor benchmark from human-provided evidence
- **Status:** Accepted (2026-11-28; built after the pre-submission review)
- **Context:** The analysis looked only at the brand. The panel values brand understanding, and a plan is stronger when it says how a post differs from what competitors already post. Instagram cannot be read automatically (robots.txt, Meta's terms). The official routes, the Instagram Business Discovery API (other business accounts' public posts) and the Meta Ad Library API (EU ads), need the brand's own Meta app and token.
- **Decision:** Competitors go through the same lawful route as the brand's own evidence.
  - The brief lists up to three competitors. Each has `evidence_dir` with `posts.yaml` and screenshots, in the same format and rules as the brand's (S01 §5).
  - Phase 1 normalises the evidence. Phase 2 writes `competitor_posts.json` with IDs `CP1-01` and up.
  - Phase 3 computes the brand's statistics the same way for each competitor (`stats.competitors.<handle>`) and adds a "brand vs competitors" table to the report. Vision describes competitor screenshots without taking their colours into the palette (D36). The synthesis writes DIM-12 Competition findings: describe and compare, never copy or disparage.
  - Phase 4: when DIM-12 findings exist, **code requires** every post's rationale to cite one and say how the post differs (plan rule 13).
  - With no competitor evidence, nothing changes, and DIM-12 says the evidence is missing.
- **Next:** with the brand's Meta app, Business Discovery and the Ad Library replace the screenshots as the source; the rest stays.
- **Evidence:** `test_competitor_evidence_and_plan_rule`; a full stub run without competitors; a demonstration run with real competitor evidence (analysis and plan only) is described in [14_competitor_benchmark.md](14_competitor_benchmark.md).


### D42 — The posts follow the brand's own idiom, and the reviewer sees the feed
- **Status:** Accepted (2026-11-28, after the second independent AI review)
- **Context:** The second independent AI review scored the project 6/10: "an impressive machine, average posts". Its findings about the delivered run were checked one by one and held:
  - captions of 1,105, 715 and 552 characters against the brand's own maximum of 500, which the analysis measured but the copy step never received;
  - no product on carousel slides 2–5 (against D33), because the template made the asset optional;
  - an 18.3 s reel with the same packshot in five of six scenes and a product scene that said nothing;
  - no way to render the brand's on-image idiom (short uppercase lines with one word in orange, on photos), and no photo frames at all;
  - the AI reviewer scored brand fit without seeing the brand's feed, so it gave 4 of 5 to every post;
  - the viewer's plan page showed the AI draft, not the plan approved at Gate A; a caption edited at Gate B kept its old code-check findings in the report; the language rules were read live, not from the run.
- **Decision:**
  - **Headline idiom:** templates set headlines in capitals; the copy marks one keyword as `*word*`, rendered in the accent colour (ink on an orange background). Code requires exactly one on the cover and the reel hook and at most one elsewhere; slot limits ignore the markers.
  - **Photo cover:** `T-photo_cover` places a usable lifestyle photo as-is at full width. The canvas above it continues the photo's top edge (colours sampled in code), so the headline sits on the photo's own background; the keyword gets a solid orange box, because orange text on a light photo would not reach 3:1. When such a photo exists, code requires it as slide 1 of a carousel.
  - **Product on every slide:** code requires an asset on every carousel fact card, and no asset on more than half of the slides or scenes when several are usable.
  - **Captions:** the copy prompt gets the brand's length range, measured by code as the middle 60 % of the brand's own captions (P20–P80, 150–450 characters in the demo; the synthesis had chosen 500, 500 and 600 in three runs), and up to three of the brand's own captions as tone examples, chosen by code (posted by the brand alone, no promotion, no effect or health wording, within the range; pasted captions first). Code rejects a caption over the maximum before QA, and QA-FMT-03 (major) checks it again.
  - **Shorter reel:** 12–15 s and 4–5 scenes (was 15–18 s and 5–6); a product scene must state a fact; `T-scene_chips` shows names such as flavours as chips; the hook moves to a dark background, so the reel's grid tile differs from an orange carousel cover.
  - **Reviewer with the feed:** the QA review also gets the profile grid and the author's inspiration posts and scores brand fit against them, without marking a post down for what the brief rules out (people).
  - **Alt text** is written from each template's layout description, not from the plan's visual direction (the delivered P2's alt text placed the tub "in the middle"; it is top right).
  - **Credibility fixes:** the viewer renders the approved plan and shows enum values in Croatian; after a Gate B caption edit the report's code-check rows are recomputed on the edited caption; research snapshots `croatian_language.yaml` with the other rules.
- **Not done:** no generated imagery and no health claim on the reel. The authorised creatine claim stays unused until its Croatian wording is checked on EUR-Lex (D18), a deliberate choice for this delivery.
- **Evidence:** seven new tests (`test_keyword_markup_becomes_one_accent_span`, `test_copy_checks_enforce_photo_cover_product_on_every_slide_and_caption_length`, `test_reel_checks_filler_scene_and_one_packshot_everywhere`, `test_voice_examples_skip_promotions_health_wording_and_partner_posts`, …); the delivered run's posts re-rendered with the new templates and checked by the layout checks; the next final run.
- **Follow-ups from an unattended dry run** (`runs/20261128-2038_gymbeam-hr`, real AI, no gates: carousel 4.0, image 3.3, reel 3.7, no blocker). With the feed in view, the reviewer was stricter and more specific. Each finding below was checked and fixed:
  - **Invisible keyword.** That run's analysis chose black for text on orange, so a black keyword vanished in a black headline. The keyword on the brand colour now takes whichever of ink and paper contrasts with the headline. The synthesis prompt asks for the colour the brand itself sets large text in, since code handles small text (D39).
  - **Carousel.** Five identical white cards. Every other fact card is now set on the brand colour, the product stage is larger, and the body is capped at 110 characters to make room for it.
  - **Image post.** Four options left a third of the canvas empty. Four or fewer options now form a balanced 2 × 2 board, and shop variant names start with a capital letter.
  - **Reel.** It jumped black → white → white → orange and had no logo on its fact scenes. Hook and content scenes are now dark, the CTA stays orange, and every scene carries the logo. Headlines come in word by word with the keyword popping in, a brand-colour wipe cuts between scenes, and units stay lower case in capitals ("22 g", not "22 G").
  - **Caption vs reel.** The two told different stories. The caption now repeats the reel's on-screen facts and adds at most one more.
  - **Recurring language errors.** The same errors came back ("Svaka serija neovisno se testira", "Wheyja") because the learned language rules only reported them. With the author's approval, the copy and plan checks now run the language list before QA (L-20261128-1941-05), and two prompt rules were applied (-03 product names, -04 a one-variant fact never reads as the whole range).

### D43 — Suggested publishing times follow the brand's own schedule
- **Status:** Accepted (2026-11-28)
- **Context:** A social team publishes posts at set times. An Instagram link's shortcode encodes the media ID, and the ID encodes the publication time. The same decoding already checks each link against its screenshot (S01 §5).
- **Decision:**
  - The analysis decodes the publication times of the brand's own posts (not partners') and records them in `stats.posting_times`, VERIFIED with no access to Instagram. In the demo, all 12 brand posts went out within three minutes of the hour, mostly at 18:00 (5 of 9 reels) and 09:00.
  - Delivery suggests a slot for each post: one post a day in the order 3, 2, 1, so post 1 ends up first in the grid, each at the brand's most common hour for its format. It appears in the delivery README and the viewer.
  - It follows the brand's habit. Which slot performs best is not measured; that needs Instagram Insights (PDF, next version).
- **Evidence:** `test_posting_times_are_decoded_from_links_and_suggest_slots`.

### D44 — A fact's value stays within its quote; the QA report reflects human caption edits
- **Status:** Accepted (2026-11-28, final run 3, Gate B)
- **Context:** At Gate B of final run 3 the reviewer noticed that "pogodno za vegane" goes beyond its fact. That fact's quote, which code verifies on the page, says "Kreatin nije životinjskog podrijetla"; the extraction had put "pogodno za vegane" into its value. (The page does say "Pogodno za vegane", in a heading elsewhere, so the claim itself was true but not backed by that fact's quote. The assistant at first read the page as never saying it, which was a search error; see D47.) Two smaller report problems showed up at the same gate. The AI review reads the AI's caption, so the report kept flagging wording the author had already fixed. And "Cologne List®" broke across two lines on a slide.
- **Decision:**
  - **Research:** a value that claims suitability (vegan, vegetarian, gluten, lactose, halal, kosher, keto, sugar-free, allergen-free) without that word in its quote is replaced by the quote.
  - **Delivery:** an AI caption finding is settled by a Gate B caption edit only if its quoted text is gone from the edited caption. It moves to `superseded` and the report says so; findings whose text is still there stay.
  - **Report:** a caption edited twice is listed once, because its diff is cumulative.
  - **Typesetting:** a name ending in ® or ™ stays on one line.
- **Evidence:** `test_a_fact_value_cannot_claim_more_suitability_than_its_quote`, `test_ai_caption_findings_settled_only_when_their_text_is_gone`, `test_a_trademarked_name_never_breaks_across_lines`.

### D45 — The third independent AI review (6.5/10) and its fixes
- **Status:** Accepted (2026-11-28, after final run 3)
- **Context:** A third cold AI review of final run 3 scored it 6.5/10: "good, not excellent". It rated the recipe strongly and the posts as still template cards. Its verifiable findings held.
  - **Reel:** the first frame was white, and the keyword "pop" let two words touch ("MJERICUOD") during the animation.
  - **P1:** the cover promised 4 checks while the closing list had 6 items. Slide 4's body did not support its headline, and the caption left out HPLC.
  - **P2:** "koja je čista sirutka" quotes the shop, but the same page says vitamins and minerals are added to the blend.
  - **P3:** the caption's second sentence had no subject.
  - **Repetition:** every post repeated a "no competitor evidence (A-031)" reason. Plan rule 13 had required a DIM-12 citation, and the synthesis writes a DIM-12 finding even when the brief has no competitors.
  - **Overstatement in the PDF and docs:** the refinement credited the author with two catches the AI reviewer made, said two tests where there were three, and called unattended runs "weaker" although their scores were not. The evolution doc said no invented fact had reached a post. The README said every failed edit rolls back.
- **Decision:**
  - **Gate B (author's decisions):** P1's checklist, slide 4, caption and P2's sub line and caption were fixed, and P3 got a shorter hook. Each edit was re-rendered and re-reviewed.
  - **Reel template:** the first scene is visible from frame 0 on the reel's dark colour, and the keyword pops with a short vertical bounce instead of growing.
  - **Re-render:** `recipe approve --gate posts --rerender P<n>` re-renders a post with the current templates, re-checks it and repeats the AI review. It is recorded as a Gate B entry.
  - **Competitors:** rule 13 applies only when the brief names competitors. The delivery leaves out reasons that rest only on DIM-12, and labels the remaining reasons as the approved plan's.
  - **Fact values:** research replaces any value with a content word its quote lacks by the quote (it generalises D44; of the delivered run's 96 extracted facts it narrows 10 values, as the end-to-end test asserts).
  - **Wording:** the PDF, README and evolution doc were corrected. The refinement now says the author decided while QA flagged, three tests, and "the gates are for correctness, not scores".
- **Not fixed:** the posts are still templates on official packshots and one official photo. The reviewer's main point ("show a real scoop", "real-scene footage") needs photography or video the recipe does not have (D7, D34).
- **Evidence:** `test_any_fact_value_word_missing_from_the_quote_falls_back_to_the_quote`; the smallest gap between neighbouring words during the reel's hook animation is 21 px (measured frame by frame).

### D46 — Flavour colour cues and the author's justification per post
- **Status:** Accepted (2026-11-28, after the third AI review)
- **Context:** The third review called the flavour board a flat banner. It also found the delivery's "why this post" text to be the plan's AI rationale, which partly no longer matched the finished posts (e.g. "the templates cannot highlight a single word").
- **Decision:**
  - **Flavour board:** each tile gets a colour cue: the number circle and a band along the bottom. The colour comes from a fixed code mapping of words in the shop's flavour name (chocolate, vanilla, caramel, banana, blueberry…). It is illustrative only, never a claim, and a flavour no word matches gets no colour.
  - **Justification:** a post may carry the author's short justification (`05_posts/P<n>/justification.md`), written after Gate B from the finished post and the analysis findings it cites. The delivery README and the viewer show it as "Why this post (the author)" above the plan's rationale, which stays labelled as the approved plan's. Writing it is recorded as a human action in the manifest.
- **Effect:** after `--rerender P2` the AI reviewer scored the image 4.5 with no finding (was 3.8). The other two posts keep their rubric findings.

### D47 — Facts a person adds with their quote, and slide text tied to its sources
- **Status:** Accepted (2026-11-28, after the fourth AI review)
- **Context:** The fourth independent AI review (7/10) found that P1 named the creatine's checks without explaining them, although the product page explains each one, and that the docs said the page never says „Pogodno za vegane“ when it does (a search error by the assistant at Gate B). The extraction had missed those sentences.
- **Decision:**
  - **`recipe add-fact`:** a person may add a fact the extraction missed. Code accepts it only if its quote is on the saved page (the same check as for extracted facts), its value says no more than the quote, and its attribute is a known one. The fact is appended with method `human` and the next free ID, and the manifest records it as a human action.
  - **Slide sources:** a slide edited at Gate B may name the facts behind its text (`refs`), and the copy checks validate them like the AI's own references.
  - **Delivery:** the delivery shows the author's justification of the finished post (D46); the plan's concept and rationale, written before production, stay on the plan page.
- **Effect:** five facts were added to the delivered run (F-097–F-101: two on testing, two on certifications, and „Pogodno za vegane“). P1's cards each got one explaining line with exact references, the vegan statement was corrected everywhere, and P1 went from 3.5 to 4.0 (AI rubric). Since D50 the extraction finds these sentences itself.
- **Evidence:** `research.add_human_fact` and its test (`tests/test_checks.py`, a quote not on the page is refused); the delivered run's `facts.json` (method `human`) and `manifest.json` (`human_actions`, 2026-11-28 22:48).

### D48 — A publishing calendar in the delivery
- **Status:** Accepted (2026-11-28)
- **Context:** The delivery suggested publishing slots (D43) only as text, so a social team still had to copy them into its own planning.
- **Decision:**
  - The delivery includes `raspored_objava.ics`: one event per post at its suggested slot, day 1 being the day after delivery, so post 1 ends up first in the grid.
  - Times are converted from Europe/Zagreb to UTC, and lines are folded at 75 octets (RFC 5545).
  - Each event names the post's folder and what to check before publishing: the caption from `caption.txt`, the alt text, in-app music for a reel, and replies to the first comments on a comments post.
  - The README carries the same checklist, and the viewer links the file.
- **Evidence:** `test_publishing_calendar_has_one_event_per_slot_in_utc`, `test_calendar_lines_are_folded_at_75_octets`.

### D49 — A tool to calibrate the AI reviewer against human ratings
- **Status:** Tool built (2026-11-28); no valid measurement yet.
- **Context:** The PDF proposes judging the recipe offline with a rubric judge calibrated on human ratings, but the reviewer had never been compared with a person. Four independent AI reviews (fresh Claude sessions) and the AI reviewer itself disagreed about how good the posts are.
- **Decision:**
  - `tools/calibrate.py page` builds a blind rating page with every real run's posts (18 so far). The order is random, no AI scores are shown, and the brand's grid is the reference. A person rates each post on the reviewer's 1–5 scale (overall, brand fit, hook).
  - `tools/calibrate.py report` computes rank correlation, mean difference and bias against the reviewer's rubric, and writes `calibration/`.
- **First round discarded:** the author entered the first ratings quickly, without reading every post. They are not a measurement, so no result is reported and none is used.
- **Next:** a careful rating by one or more people, then anchoring the reviewer with those ratings and re-measuring on the same page.

### D50 — Fact extraction catches the sentences that explain a fact; captions open in the brand's rhythm
- **Status:** Accepted (2026-11-28, final run 3)
- **Context:**
  - **Extraction:** at low effort and with the rule "report each fact once, the smallest phrase", research missed the sentences that explain the creatine checks, and a heading („Pogodno za vegane“) got folded into another fact's value. In final run 3 the author had to add five facts by hand (D47).
  - **Captions:** they were accurate, but they listed page facts, while the brand opens with short, playful lines („Nije samo med. Nešto izvanredno.“).
- **Decision:**
  - **Extraction (prompt 1.1.0, effort medium):** it also reports explaining sentences (what a test checks, what a listing or standard means) and headings or badges. When a fact repeats, it quotes the sentence that says the most. A value may only say what its own quote says (code enforces this, D44/D45).
    - *Test* (`runs/20261128-2325_gymbeam-hr`, research only, not in the package): all five page sentences the author had added are now found, each with its own verified quote. 133 facts instead of 96, none dropped.
  - **Captions (author's Gate B edits):** each caption opens in the brand's rhythm without a new claim — P1 „Nije samo kreatin. Provjeren kreatin.“, P2 „Devet okusa. Jedno pitanje.“, P3 „Jedna mjerica. Tri sirutke. Bez punila.“ — and the product name stays in the caption. The code checks were re-run on the edited captions.

### D51 — An offline end-to-end replay of the delivered run, a lint configuration and one command for every check
- **Status:** Accepted (2026-11-29)
- **Context:**
  - The cold assessment after the fourth AI review found 71 unit tests but 46% statement coverage.
  - No test ran the pipeline, the CLI, the providers or the viewer. The stub run was a manual step, and it still fetched the live pages.
  - There was no lint configuration: ruff found an undefined name that the tests could not catch.
  - No single command ran every check.
- **Decision:**
  - **`tests/test_e2e.py`** (marker `e2e`, about 30 s) runs the whole pipeline, replaying the delivered run offline:
    - The stub answers with the delivered run's recorded AI responses.
    - A replay fetcher serves the pages and images that run saved, and any real HTTP request fails the test.
    - Gate A gets the plan the author approved, through the same path as `recipe approve --gate plan --edit`.
  - **What the e2e test checks:**
    - These are identical to the delivered run: sources, assets, palette and font candidates, Instagram posts, brand tokens, statistics and analysis. The facts are too, except ten values narrowed to their quotes since D45.
    - The AI drafts of all three posts, on-image text and caption, are identical to the delivered ones. The stub returns those drafts, so this shows that production passes them through unchanged, not that the model would write them again.
    - Every fact on a post is verified on its saved page.
    - The media have Instagram's sizes and the reel lasts 12–15 s.
    - QA has no failed blocker, and the delivery is complete.
  - **Two differences found, both intended.** Both come from D45, which was made after delivery, and the test now pins them:
    - Ten fact values that said more than their quote are now the quote itself.
    - Without competitors in the brief, the competitor rule no longer applies, so the AI's first plan passes as it is; the delivered run needed one repair round.
  - **`tests/test_cli.py`:** every command's `--help`, and the argument checks of `recipe run`.
  - **ruff** is now a dev dependency, configured in `pyproject.toml`:
    - Rules: pyflakes, pycodestyle, import order, bugbear, blind except, comprehensions, pyupgrade and ruff's own rules.
    - Allowed on purpose: long literals, and Croatian typography characters.
    - Fixes it led to:
      - explicit `zip(strict=…)`;
      - the PDF pairs QA results with posts by ID instead of by position;
      - `Image.get_flattened_data` (Pillow ≥ 13) replaces the deprecated `getdata`, and the e2e test confirms the palette is unchanged.
  - **`uv run tools/check.py`** runs ruff, every test, and a secret scan of the files a commit would take.
- **Evidence:**
  - 85 tests pass in about 30 s.
  - Statement coverage rose from 46% to 81%. The real AI provider, `claude_cli.py`, was not yet run by any test (D52 adds tests against a fake `claude`).
  - The e2e test also passes in the package layout, where the Instagram screenshots are shrunk to JPG and the run is copied as the package copies it.

### D52 — Type check, tests of the real AI provider, and CI
- **Status:** Accepted (2026-11-29)
- **Context:** After D51 three gaps were left:
  - no type check;
  - the real AI provider (`claude -p`) was never run by a test;
  - no CI.
- **Decision:**
  - **mypy** checks the code, the tools and the tests. It is configured in `pyproject.toml` with the pydantic plugin and `check_untyped_defs`, and stubs for PyYAML and Markdown are installed. The 76 findings were narrowing and annotation issues, none a failure seen in a run. Fixes:
    - optionals narrowed where code had already ruled `None` out (posting times, the Gate B post ID, the add-fact source, the CLI run folder);
    - shared `Literal` types in the schema (fact method, asset kind, caption status);
    - HTML attributes read as text (`_attr`);
    - typed Pillow pixels, and `Image.Resampling.LANCZOS`;
    - colour totals kept as floats instead of a `Counter`. The e2e test confirms the palette is unchanged.
  - **`tests/test_claude_cli.py`** (14 tests) runs the provider against a fake `claude` program. `PATH` holds only the fake, so no test can reach the real CLI or a model. The fake records each call and answers with the envelope fields a real call returns (spike 2026-11-27). Covered:
    - the command line: `-p`, JSON output, model, effort, system prompt and schema; no tools for text tasks; read-only access to the run folder for vision; never `--bare`;
    - the prompt on stdin, and the run folder as the working folder;
    - the result fields;
    - retries on CLI errors and on output that is not JSON, and a timeout;
    - one schema repair round, then an error;
    - a refusal that is not retried;
    - the nested-session guard, and the missing CLI.
  - **CI** (`.github/workflows/checks.yml`) runs on every push to `main` and every pull request: Ubuntu 24.04, `uv sync --locked`, ffmpeg, Chromium, then `uv run tools/check.py`.
    - Actions are pinned to commit SHAs, with read-only permissions and no persisted credentials.
    - The delivered run is committed under `runs/`, so CI runs the end-to-end replay too.
    - Validated against the GitHub workflow schema (check-jsonschema), and `zizmor` reports no findings.
- **Evidence:**
  - 99 tests pass in about 35 s; coverage is 83%, with `claude_cli.py` at 100%.
  - ruff and mypy are clean.
  - In a fresh `git clone`, `uv sync --locked` plus `uv run tools/check.py` passes all 99 tests, including the end-to-end replay, on macOS.
  - First run on GitHub (run 46247012256, Ubuntu 24.04): every step green in about 2 minutes. Since D53 the workflow sets `RECIPE_REQUIRE_E2E`, so the end-to-end replay fails instead of skipping when it cannot run, and a green run shows that it ran on Linux.

### D53 — Brand settings in the brief, honest labels, the repository as the submission, P1's cover
- **Status:** Accepted (2026-11-29, after the fifth independent AI review, 7/10)
- **Context:** The review found that the README claimed "a new brand is a new folder, no code changes", while the code held GymBeam's desk notes (`SEEDS`), this shop's description selector, manufacturer field and gallery path, and a packshot hint that looked for "gymbeam". It also found:
  - reviews and QA scores presented without saying they were AI;
  - unattended runs cited in the PDF that no reader could check;
  - a PDF that was out of date (71 tests);
  - a P1 cover that read like a catalogue line, and a known grammar error on card 3.
- **Decision:**
  - **Brand settings live in the brief:**
    - `desk_research_notes` replaces the hard-coded seeds.
    - `site` sets the description selector, the manufacturer field and the gallery path. Research always reads the schema.org product data; without `site` it reads only that.
    - `assets.fonts` adds font files beside the bundled Inter.
    - The packshot hint uses the brief's brand name.
    - Runs made before D53 keep the reading they were made with, so re-running them is unchanged.
    - GymBeam's brief holds exactly the old values. The replay test passes, and the rendered analysis prompt's notes block is byte-identical.
    - The README states the real scope: Croatian brands whose shop publishes schema.org product data. Only GymBeam has been run.
  - **Labels:** the five reviews are named as AI agents (fresh Claude sessions), and every AI rubric score says it comes from the writer's model family and is not calibrated against people.
  - **Evidence:** the two unattended runs' QA reports are in `docs/evolution/unattended_runs/`.
  - **CI:** `RECIPE_REQUIRE_E2E` turns a skipped replay into a failure.
  - **Submission:** the public repository link replaces the ZIP. The task accepts GitHub code, and the PDF header links the repository.
    - *Amended at submission (2026-11-29):* the e-mail also carries a ZIP of the same commit (`tools/package.py`), so a reviewer needs no git. The repository stays the reference.
  - **Authorship (README and PDF):** "Claude Code wrote the code to my requirements; I made the decisions in every phase and at both gates."
  - **P1 at Gate B (the author's edits, three AI re-reviews):**
    - The cover became „4 provjere *prije kupnje* kreatina“, with the product name as its label instead of a second "kupnju".
    - Card 3 took the page's wording: „… na sadržaj aktivne tvari, teške metale i mikrobiologiju“.
    - The reviewer then said the cover promised a buyer's checklist while the cards stated product features, so cards 1–4 became the buyer's questions. Each is answered with ✓ in the page's words: „Je li na Cologne List®?“, „Je li testiran metodom HPLC?“, „Testira li se svaka serija?“, „Zadovoljava li standarde IFS · ISO · HACCP?“.
    - The last fix came from the reviewer: the verb needs its noun, „zadovoljava standarde“.
    - Each edit was rehearsed on a copy of the run with the stub before the real call.
- **Effect:**
  - After the cover alone, the AI hook score stayed 3 and the mean read 3.8.
  - With the question cards, the hook score is 4 and P1 passes with no finding at all: 4 on all six criteria, mean 4.0. Before, it passed with one language major.
  - The reviewer's next idea is a visual one: show each card's own proof (the badge on the pack) instead of the same packshot four times.

### D54 — Last mile for a link-only reader: the delivery page, the README, the reel's fact scene
- **Status:** Accepted (2026-11-29)
- **Context:**
  - The submission is now a repository link (D53), so a reviewer may only browse GitHub.
  - GitHub shows `index.html` as code, and the README showed only each post's cover.
  - The delivery page was 14,657 px long, 8,100 px of it the recipe's history.
  - The AI review of P3 named a dead black band in the reel's fact scene.
- **Decision:**
  - **Delivery page:** the before/after history folds into a closed section, and its images load only when it opens. The page is now 6,755 px.
  - **Overview image:** every delivery gains `pregled_objava.jpg`, every slide and reel scene with one row per post. It takes the reel frames from the same ffmpeg step as the review, so it also works in a fresh clone.
  - **README:** shows that image, the CI badge and direct links to the post folders and the reel.
  - **Link check:** `tools/check.py` checks that every relative Markdown link resolves (104 files, none broken).
  - **A CLI bug found on the way:** `recipe deliver` crashed in its last message for a run outside the repository. Messages now show such paths as they are. The e2e test runs `status` and `deliver` on its temporary run, and it fails without the fix.
  - **Reel template:** an unnumbered fact scene centres its text in its box. The stage does not move, so there is no new overlap risk.
  - **P3 at Gate B:**
    - re-rendered with the new template, with one AI re-review;
    - its origin sentence now names its subject („Just Whey proizveden je u Njemačkoj…“), closing a language note.
- **Effect:**
  - P3 moved from 3.67 to 3.83, because readability rose from 4 to 5.
  - Its one major stays: brand fit and hook are 3 (AI rubric), because the reel never shows a scoop and repeats one packshot. No official photo or video of a scoop exists, and the recipe does not generate product images.
  - P1 (4.0) and P2 (4.5) have no finding.

### D55 — An unattended run with the code through D54; a percentage stays with its word
- **Status:** Accepted (2026-11-29)
- **Context:** The fifth AI review noted that no full real-AI run had used the code after the delivered run (D44–D54). The replay test covers the code with recorded AI answers, but not the current prompts with the real model.
- **Decision:**
  - **The run:** at `820f2dd`, `recipe run --brief inputs/gymbeam-hr/brief.yaml --auto-approve` ran in a clean terminal with the real model. It went from brief to delivery with no human step:
    - 17 min 43 s, 21 AI calls, $4.65;
    - 128 facts, none dropped;
    - scores 4.0 / 4.0 / 3.8, no blocker.
  - **Evidence in the repository:** its QA report and its overview image are in `docs/evolution/unattended_runs/`. The run folder stays local.
  - **What it left for a person:** a claim nuance ("certifikati" where the page says standards), small language notes, and P3's look. These are the things Gate B is for.
  - **One finding was a code gap:** „100% / Kreatin“ split across two lines. A new typesetting rule keeps a percentage with the word it qualifies („100% Kreatin“, „100 % mikronizirani“), with a test.

### D56 — The AI review reads the caption as it will be published
- **Status:** Accepted (2026-11-29, after the sixth independent AI review, 7/10)
- **Context:**
  - The review read the AI's structured caption from `copy.json`. A caption a person edited at Gate B (`caption.txt`) was re-checked only by code.
  - The edit then settled the AI's caption findings whose quoted text was gone. So "no finding" on a caption meant no finding on the AI's text, not on the text that gets published.
  - The review missed that P2's edited opening line said „Devet okusa“ while its image says eight flavours and an unflavoured version.
- **Decision:**
  - **Reviewing the published text:** after a Gate B caption edit, the reviewer sees the published caption as `caption.text`. A person's text cites no facts, so it is checked against every fact in the post's scope (`review_inputs`, `delivered_caption`). The review prompt is now 1.3.0.
  - **Remembering what was reviewed:** the QA report stores the hash of the caption the reviewer saw. `recipe deliver` settles AI caption findings only when the caption has changed since that review, so findings about the published text stay open.
  - **Naming:** every post is named by its finished cover in the delivery page, its README, the calendar and the PDF (`final_title`). The plan's concept title stays as „Koncept iz plana“.
  - **P2 at Gate B:** „Devet okusa“ became „Devet opcija“.
- **Effect:** three rounds of AI review (P1 three times, P2 once, P3 twice) found real issues in the published text, and the author fixed them at Gate B:
  - **P1's opening line:** „Nije samo kreatin.“ could read as more than creatine. „Ne bilo koji kreatin.“ implied other brands are untested. It is now „Četiri provjere. Jedan kreatin.“, in the same rhythm as P2 and P3.
  - **P1's slides:**
    - „Je li uvršten na Cologne List®?“ is the page's own wording;
    - card 3 has a verb: „Svaka se serija neovisno testira …“;
    - slide 6 agrees in gender with the questions.
  - **P3's caption:** „Tri oblika sirutke“ (WPC, WPI and WPH are forms of one whey), no repeated „Jedna mjerica“, and the brand's own call to action „Kliknite na link u opisu profila!“.
  - **Final:**
    - P1 4.0 and P2 4.67 with no finding;
    - P3 3.83 with one major, its look (brand fit and hook 3);
    - every review covers the published caption.

### D57 — The seventh AI review's findings, and where re-reviewing stops
- **Status:** Accepted (2026-11-29, after the seventh independent AI review: 7/10, posts 5)
- **Context:**
  - The task asks for the models; neither the README nor the PDF named them.
  - The PDF's phase table had no input column.
  - The e-mail implied the posts use EU-approved health claims, but they use none.
  - The replay test was described as reproducing "AI drafts" that it replays.
  - The analysis legend called VERIFIED findings not inferred.
  - P1's caption promised four checks and listed five lines.
  - P2's call-to-action left a dead corner.
- **Decision:**
  - **Fixed in text:** the model (`claude-opus-5-5`, effort per task) is named in the README, the PDF and the e-mail. Also fixed:
    - the PDF's phase table has inputs;
    - the e-mail says the posts contain no health claims;
    - the replay test is described as proving code determinism;
    - the analysis legend says the labels describe evidence, not its reading;
    - the QA report says when the AI read an edited caption.
  - **Templates:** the flavour grid and the end slide put the call-to-action across the full content width.
  - **At Gate B, P1's caption:**
    - it lists exactly the four checks, with suitability for vegans as a separate line;
    - every line now agrees in gender with the masculine subject;
    - card 4 reads „Proizveden je u Njemačkoj…“.
  - **At Gate B, P2's alt text:** it uses Croatian quotation marks „…“.
  - **A rule set in advance, then changed by the author after seeing the evidence:**
    - The rule set in advance: keep only if no new finding appears and the score does not drop by more than 0.2.
    - P1 and P2 failed it once. The analysis showed the new findings were old text issues the reviewer had only now noticed, plus score swings on unchanged visuals: P1's brand fit went 4, 3, 4, 3 over four re-reviews of the same slides, and P2 scored 4.67, 4.5 and 4.33.
    - The author chose to keep the real fixes and correct card 4.
- **Where it stops:** every re-review also finds one new small style point. The last one prefers „IFS, ISO i HACCP“ to the badge notation „IFS · ISO · HACCP“ in card 4's question. That notation is the pack's and the page's own (F-025), and slide 6 uses it as well, so it stays. Further rounds would re-roll a noisy judge, not improve the posts.
- **Final:**
  - P1 3.83: a style major, plus the rubric below 4.0 because brand fit is 3 in this sample;
  - P2 4.33 with no finding;
  - P3 3.83: its look;
  - no blocker, and every review covers the published caption.

### D58 — A web app over the same recipe
- **Status:** Accepted (2026-11-29, before submission)
- **Context:** The recruiter's e-mail prefers an application, and the task values "a more useful process". The recipe ran as a CLI with interactive gates; a reviewer had to read a terminal to follow it.
- **Decision:**
  - `uv run recipe app` serves a local web app on 127.0.0.1:8000: a FastAPI server (`recipe/api/`) and a Next.js static export with Tailwind and shadcn/ui (`web/`), which the command builds once with pnpm or npm. Plan, scope, API and status: [15_web_app.md](15_web_app.md).
  - **A thin layer.** A run is the CLI's `recipe run` as a background job in its own process group; the gates call `recipe/gates.py`; every screen reads the run folder. Two engine changes, both tested: a plan or caption edit can arrive as data instead of from `$EDITOR` (the CLI path is unchanged), and `recipe/replay.py` shares the end-to-end test's page replay with the demo.
  - **Three modes:** automatic (the gates pass on their own only without a failed blocker, D16), with the author's checks, and a demo without AI: the stub on the delivered run's saved pages. The demo's Gate A applies the author's recorded edit, because the recorded drafts were written for that plan.
  - **The AI made visible:** a live feed of the AI calls with an excerpt of each answer (W1), the brand DNA (W2), a fact's verbatim quote highlighted in its saved page (W3), the reviewer's six scores and the feed image it compared each post with (W4), and on the delivery what the author changed at the gates, as the stored diffs (W6). All of it comes from files every run already writes.
  - **The look comes from the project:** the brand tokens, D39 contrast, the posts' own Inter font file, Croatian UI text; every AI score is labelled as the AI reviewer's.
  - **Safety:** localhost only; run IDs and file paths are validated; one job at a time; cancel stops the job's process group, including `claude -p`; a restarted server adopts a job that is still working. No `.js` or `.mjs` file in the repository, because Gmail refuses them even inside a ZIP: `tools/check.py` and `tools/package.py` check it.
- **Evidence:** the demo runs through both gates to the delivery through the API, and Chromium clicks through the built UI against the real server (`tests/test_web_app.py`); CI builds the UI before every check. A real AI run started with one click in the app's automatic mode (`runs/20261129-1456_gymbeam-hr`) went from brief to delivery in 18 min 19 s: 18 AI calls, $4.51 API-equivalent, 153 facts, AI rubric 4.0 / 3.7 / 4.5, no blocker ([unattended_runs/](evolution/unattended_runs/)).
- **Rejected:** Streamlit or NiceGUI (faster to build, but the author chose Next.js and FastAPI); a hosted app (it needs an API key and a server with Chromium and ffmpeg).
- **Consequences:** Node.js is needed once, to build the UI; the CLI stays the main path; `tools/check.py` now takes about two minutes. Known and older than the app: in the CLI, `recipe approve --gate posts` after `--edit-post` replaces the gate record and drops the list of caption edits; the app avoids it.

### D59 — The app as a product: projects, competitors, settings, docs, and new posts from the same analysis
- **Status:** Accepted (2026-11-29, 15:55); built in sprint 2 ([15_web_app.md](15_web_app.md) §11)
- **Context:** One brand and one flow made the app read as a demo of one run. The author asked for tabs for projects, competitors, settings and documentation, for AI where it helps, and for less time per set of posts. The real run from the app took 18 min 19 s: research 2:26, analysis 5:04, plan 1:26, production 5:21, QA 4:02.
- **Decision:**
  - **Tabs:** Pokretanja, Projekti, Konkurencija, Postavke, Dokumentacija.
  - **Projekti:** every brand under `inputs/` with its runs; a new project is a new `inputs/<slug>/brief.yaml`, validated like `recipe brief`, after a brand-fit check of its website (robots.txt, schema.org product data, Croatian). The Instagram evidence is still captured by a person.
  - **Konkurencija:** the competitor benchmark (D41) as a page: the brand's and each competitor's statistics, the DIM-12 findings, and how each planned post differs.
  - **New posts from the same analysis:** a new run reuses a finished run's brief, research and analysis (the files and their manifest records, without their AI calls) and starts at the plan; the phases are unchanged.
  - **Postavke** shows the settings read-only; the model can be chosen per run. **Dokumentacija** shows the app's docs in the app.
  - **W5:** the delivery shows the three new posts above the brand's profile grid, in their publishing order.
  - **Before a real run:** the app checks the project's shop (the check of Projekti) and its Instagram evidence, names what failed, and asks; real AI never starts on one click (added after the author's check of the whole flow, 2026-11-29).
- **Rejected:** a search for new clients (off the task, and collecting contacts is a privacy risk); parallel AI calls inside the engine (7–9 min less a run, the roadmap's estimate, but the engine stays frozen this sprint; roadmap).
- **Evidence:** `tests/test_app_tabs.py` (projects, a new brief validated and never overwritten, the brand-fit check on saved pages, the benchmark, the docs) and `tests/test_web_app.py` (new posts from the same analysis through the API with the demo's autopilot, Chromium through every tab). In the first real run the reused phases took 7.5 of 18.3 minutes and $1.94 of $4.51. The real test of the reuse (the author's OK; `20261129-1716`, automatic, on the delivered run's analysis) took 10 min 8 s, 13 AI calls and $2.59, with no blocker. It made the same three topics in new wording: the plan works from the same brief and does not see earlier posts ([unattended_runs/](evolution/unattended_runs/)).
- **Docs:** [app/](app/README.md).
