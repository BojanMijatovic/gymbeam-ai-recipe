# S06 — Phase 6: QA, Gate B & delivery

| | |
|---|---|
| **Input** | `05_posts/`, `facts.json`, claims snapshot, `brand_tokens.json`, `04_plan.approved.json`, rules |
| **Does** | Runs the check catalog, auto-fixes by regenerating the failing step (bounded), produces a QA report, asks for human approval, assembles the delivery package |
| **Output** | `06_qa_report.json`, `06_qa_report.md`, `delivery/` |
| **AI** | `qa.review` — **one vision call per post** covering claims, language, label legibility and the creative rubric (D17) |
| **Covers** | R-14, R-15, R-17, R-24, R-25, R-31, I-01–I-06 |

---

## 1. Check catalog

Severity: **blocker** (must pass to deliver) · **major** (reported; the author decides at Gate B, and an approved post may ship with it, listed in the QA summary) · **minor** (reported).
Scope: **MVP** = built for the deadline (20 checks) · **deferred** = documented, built only with slack (5 checks) — see [../09_project_plan.md](../09_project_plan.md) §2.

### Format (`FMT`)

| ID | Check | Method | Severity | Scope |
|---|---|---|---|---|
| QA-FMT-01 | Canvas size exact (feed 1080×1350; reel 1080×1920) | code (Pillow / ffprobe) | blocker | MVP |
| QA-FMT-02 | Reel: H.264, `yuv420p`, 30 fps, 10–20 s, audio track present | code (ffprobe) | blocker | MVP |
| QA-FMT-03 | Caption ≤ 2,200 chars (blocker); caption within the brand's own maximum, `voice.caption_chars_max` (major, D42); hook ≤ 125 chars (major) | code | blocker · major | MVP |
| QA-FMT-04 | Hashtags: total within token range (4–5), **≤ 5 platform limit**, always-tags present | code | blocker (> 5) · major | MVP |
| QA-FMT-05 | All text boxes inside safe zones ([../11_rules/instagram_formats.md](../11_rules/instagram_formats.md) §2); no text box overlaps a product card or the logo (D27); no overflowing text | code (`render.json` geometry) | blocker | MVP |
| QA-FMT-06 | Carousel: 2–20 slides, same size, slide 1 = cover template | code | blocker | MVP |

### Truth (`TRU`)

| ID | Check | Method | Severity | Scope |
|---|---|---|---|---|
| QA-TRU-01 | Every `fact`/`claim` copy block has ≥ 1 ref | code | blocker | MVP |
| QA-TRU-02 | Every ref exists; facts are `VERIFIED` + `usable_in_copy`; claims are allowlisted with `verified: true` | code | blocker | MVP |
| QA-TRU-03 | Denylist DN-01…DN-10 (Croatian regex incl. inflections); product names exempt (e.g. "100% Kreatin" is a name, not a discount); DN-09 passes only if the post carries an HC | code | blocker | MVP |
| QA-TRU-04 | Health-claim text equals the allowlist text after normalising case, whitespace and punctuation (allowed edits per [../11_rules/claims.md](../11_rules/claims.md) §2); condition present; balanced-diet statement present; in reels only in the caption | code | blocker | MVP |
| QA-TRU-05 | "Does any sentence imply an effect, property or promise not supported by its refs? Is any statement attributed to a real person?" | LLM `qa.review` | blocker | MVP |
| QA-TRU-06 | Separate check for statements attributed to real people | — | — | deferred (folded into QA-TRU-05) |

### Language (`LNG`)

| ID | Check | Method | Severity | Scope |
|---|---|---|---|---|
| QA-LNG-01 | Serbian-variant / ekavian list ([../11_rules/croatian_language.md](../11_rules/croatian_language.md)): `deny` tier → blocker; `prefer` tier → minor | code (word-boundary, stem-aware, brand-term allowlist) | blocker · minor | MVP |
| QA-LNG-02 | Address form = token (`vi`): no `ti`-forms on the verb list | code | blocker | MVP |
| QA-LNG-03 | Proofreading: spelling, grammar, diacritics, punctuation, regional forms the list missed | LLM `qa.review` (+ `hunspell hr_HR` if installed) | major | MVP |
| QA-LNG-04 | No missing diacritics (`c` for `č/ć`, `dj` for `đ`) in known words | code (dictionary) | major | deferred |

### Brand (`BRD`)

| ID | Check | Method | Severity | Scope |
|---|---|---|---|---|
| QA-BRD-01 | Non-photo areas use token colours (ΔE2000 ≤ 10 to nearest token) | code | major | deferred |
| QA-BRD-02 | Every character in the copy is covered by the token font (č ć š ž đ, „ “, –, emoji excluded) | code (`fontTools` cmap) | blocker | MVP |
| QA-BRD-03 | CTA matches a token pattern or a goal-appropriate variant | code + LLM | minor | deferred |
| QA-BRD-04 | Logo present where the template requires it; min width respected | code | major | MVP |

### Asset integrity (`AST`)

| ID | Check | Method | Severity | Scope |
|---|---|---|---|---|
| QA-AST-01 | Source asset files unchanged (sha256 = `assets/index.json`) | code | blocker | MVP |
| QA-AST-02 | No upscaling: rendered size ≤ source size | code (`render.json`) | major | MVP |
| QA-AST-03 | Product label legible and undistorted; nothing overlaps the label; no wrong flavour/label shown | LLM `qa.review` (vision) | blocker | MVP |
| QA-AST-04 | Generated backgrounds contain no product, logo, text or people (for a video background: sampled frames) | LLM vision | blocker | deferred (only with the image provider, D34) |

### Creative (`CRE`)

| ID | Check | Method | Severity | Scope |
|---|---|---|---|---|
| QA-CRE-01 | Rubric 1–5: goal fit, brand fit, hook strength, hierarchy/clarity, mobile readability, slide-to-slide coherence | LLM `qa.review` (vision) | major: pass if every score ≥ 3 and mean ≥ 4 | MVP |

## 2. `qa.review` (one call per post)

- **Input:** rendered media (stills; for reels the cover + one frame per scene), `copy.json` with refs, the referenced facts and claims, tokens, the post's goal, and, as reference only, the brand's feed: the profile grid and the author's inspiration posts (else the newest screenshots), up to four images (D42).
- **The published caption (D56):** after a Gate B caption edit, the reviewer reads `caption.txt` as `caption.text`. A person's text cites no facts, so it is checked against every fact in the post's scope. The QA report stores the hash of the caption the reviewer saw (`reviewed_caption_sha`).
- **Brand fit** is scored against that feed: would a follower recognise the post as the brand's? A post is not marked down for what the brief rules out (people). The reviewer names the closest reference image and the biggest difference.
- **Output schema:** `{ claims: [{block, issue, severity}], language: [{span, issue, fix}], label: {legible, overlapped, wrong_variant, note}, rubric: {goal_fit, brand_fit, hook, clarity, readability, coherence, notes} }`.
- Results map to QA-TRU-05, QA-LNG-03, QA-AST-03 and QA-CRE-01.

## 3. Fix loop (D29)

1. Run all code checks (cheap) → then `qa.review`.
2. Retry **only** when a blocker fails or a concrete claim / language / format / asset / brand issue is found. A rubric score below the threshold alone is not retried — it goes to the human at Gate B.
3. Before a retry the current post is copied aside; production re-runs with **structured feedback** (`check_id`, `message`, `offending_text/element`) and the reviewer's top improvement.
4. The retry is kept only if it scores at least as well (fewer blockers first, then a higher rubric mean, then fewer majors); otherwise the previous version is restored. A worse version is never delivered.
5. Max **1 retry per post** (D17). Still failing → post is `blocked`; the report explains why; Gate B decides.

## 4. Report — `06_qa_report.md`

Per post: table of checks (pass/fail/deferred), rubric scores, retries used, final status. Run summary: models used, LLM calls, Σ API time, Σ estimated API-equivalent cost, render time.

## 5. Gate B

Three actions (D40): approve; `--edit-post P<n>` edits a caption (diff stored, rules re-checked before delivery); `--edit-slides P<n>` edits the text on a post's images. The image edit keeps templates and slide count, re-runs the copy checks, re-renders the post, runs its code checks and the AI review again, updates the QA report and stores `05_posts/P<n>/slides.edits.diff`. If any step fails, the post is restored and nothing is recorded. The AI review needs a normal terminal (not inside a Claude Code session). The QA report lists all Gate B edits; `recipe deliver --run` rebuilds `delivery/` after a later edit (no AI).

```bash
recipe approve --run runs/<id> --gate posts
```

Shows each post (paths), caption and QA summary. Choices (`recipe approve --gate posts`): approve; edit a caption (`--edit-post`, diff stored); edit the text on a post's images (`--edit-slides`) and re-render it (`--rerender`), each re-checked and re-reviewed. There is no separate waiver: approving a post with a failed major accepts it, and the QA summary lists it. The decision and the edits are recorded in the manifest. In the demo run this gate is done **by hand**, and at least one real edit becomes the PDF's refinement example (R-29).

After a caption edit, delivery re-runs the post's code checks on the edited caption and replaces those rows in the QA report (D42). If the AI review read this very caption (D56), its rows stay open. Otherwise an AI caption finding whose quoted text the edit removed is settled, and the report says the AI findings about the caption predate the edit.

With `--auto-approve` (D16), Gate B approves automatically **only if no blocker failed**; majors are reported, not waived. The manifest records `decision: "auto"`.

## 6. Delivery package — `delivery/`

```
delivery/
├── index.html           # visual overview (open first): posts in a phone frame, captions, rubric, checks, facts with quotes
├── pages/               # plan.html, analysis.html, qa.html (rendered from the run's Markdown)
├── profile/             # grid screenshot for the profile preview (only when Instagram evidence exists)
├── evolution/           # before/after images from docs/evolution/ (only when the repository has them)
├── README.md            # per post: label (Objava 1/2/3), format, goal, KPI, concept, short rationale, caption, file list, audio note for the reel, suggested publishing slot (D43)
├── pregled_objava.jpg   # every slide and reel scene on one sheet, a row per post (D54)
├── raspored_objava.ics  # one calendar event per post at its suggested slot (D48)
├── objava_1_karusel/    # slide_01.png … slide_06.png, caption.txt  (numbering and formats as in the delivered run)
├── objava_2_slika/      # image.png, caption.txt
├── objava_3_reel/       # reel.mp4, cover.png, caption.txt
├── sources.md           # Instagram profile, every source URL with capture date, unavailable sources
├── inputs.md            # brief answers + list of input references needed to repeat
├── qa_summary.md
└── run_summary.md       # models, prompt versions, timings, gates, human actions
```

Folder names follow `objava_<n>_<format>` (format word in Croatian: `reel`, `karusel`, `slika`) so reviewers see the required numbering (R-12) immediately. The reel is designed for sound-off viewing; `README.md` recommends adding in-app audio (music licensing is out of scope).

## 7. Acceptance criteria

- [ ] All MVP blockers pass for all posts (or the post is explicitly rejected at Gate B).
- [ ] Gate B decision recorded.
- [ ] `delivery/` complete; every file listed in `README.md` exists.
