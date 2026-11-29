# QA report

_Generated 2026-11-29T11:41:19+01:00_

| Post | Status | Retries | Kept version | Rubric mean | Failed blocker / major / minor |
|---|---|---|---|---|---|
| P1 | passed_with_majors | 1 | retry1 | 4.0 | 0 / 2 / 1 |
| P2 | passed | 0 | original | 4.0 | 0 / 0 / 1 |
| P3 | passed_with_majors | 1 | retry1 | 3.8 | 0 / 1 / 1 |

## P1 — Kako testiramo kreatin

| Check | Severity | Result | Detail |
|---|---|---|---|
| QA-FMT-01 | blocker | ✅ | 6 file(s) 1080×1350 |
| QA-FMT-03 | blocker | ✅ | caption 398 chars |
| QA-FMT-03 | major | ✅ | caption 398 chars (brand maximum 450) |
| QA-FMT-03 | major | ✅ | hook 62 chars |
| QA-FMT-04 | blocker | ✅ | 3 hashtags (platform max 5) |
| QA-FMT-04 | major | ✅ | range 2–5, missing always-tags: none |
| QA-FMT-05 | blocker | ✅ | 0 issue(s) |
| QA-FMT-06 | blocker | ✅ | 6 slides, first=T-photo_cover |
| QA-TRU-01 | blocker | ✅ | 0 statement(s) without refs |
| QA-TRU-02 | blocker | ✅ | 15 refs checked |
| QA-TRU-03 | blocker | ✅ | 0 denylist hit(s) |
| QA-TRU-04 | blocker | ✅ | claim wording/placement |
| QA-LNG-01 | blocker | ✅ | 0 non-standard form(s) |
| QA-LNG-01 | minor | ✅ | 0 'prefer' form(s) |
| QA-LNG-02 | blocker | ✅ | address form vi |
| QA-BRD-02 | blocker | ✅ | 68 distinct characters, missing glyphs: [] |
| QA-BRD-04 | major | ✅ | logo on every feed slide |
| QA-AST-01 | blocker | ✅ | 3 source asset(s) unchanged |
| QA-AST-02 | major | ✅ | no upscaling |
| QA-TRU-05 | blocker | ✅ | unsupported effect/health statements |
| QA-TRU-05 | major | ❌ | other claim issues: slide5.body: The facts list only 'IFS · ISO · HACCP' (F-028) and 'standarde kvalitete i sigurnosti hrane' (F-029). They do not say the plant holds all three as certificates. The pack badge supports IFS certification only. 'S certifikatima' goes slightly beyond the source. A safer version is 'Vlastiti njemački pogon koji poštuje standarde IFS, ISO i HACCP.' (or certifikati only if the brand confirms it). ('Vlastiti njemački pogon s certifikatima IFS, ISO i HACCP.') |
| QA-LNG-03 | major | ❌ | proofreading: slide3.body (on-image line break): 'proizvoda 100% / Kreatin – GymBeam.' → 'Use a non-breaking space between '100%' and 'Kreatin' (100% Kreatin) so the name stays on one line.' (The line break splits the product name '100% Kreatin' across two lines, so '100%' dangles at the end of line 1.) |
| QA-LNG-03 | minor | ❌ | proofreading (minor): caption.hook: 'Evo što prolazi svaka serija.' → 'Evo kroz što prolazi svaka serija.' ('Prolaziti' needs 'kroz' here. Without it the sentence is ambiguous and colloquial: it reads as 'what each batch passes', not 'what each batch goes through'.) |
| QA-AST-03 | blocker | ✅ | 'GymBeam' and 'Creatine Monohydrate' on the pack are clearly readable at feed size on every slide. The pack is fully visible on slide 1 and inside the circles on slides 2–5. On slide 6 the circle frames the pack tightly but does not cut off the brand or product name. The pack shown is the Unflavoured version, and the copy names no flavour, so there is no variant mismatch. |
| QA-CRE-01 | major | ✅ | rubric {'goal_fit': 4, 'brand_fit': 3, 'hook': 4, 'clarity': 4, 'readability': 5, 'coherence': 4} mean 4.0 — A clean proof-led carousel. The numbered cards alternate white and orange in a consistent rhythm, and the bold uppercase headlines use orange/black accent words. Body copy is short and readable on mobile. The cover question with 'ČIST' highlighted is a strong hook. Slides 2 and 3 overlap (both are about labs), and slide 3's body ('Provjerena čistoća…') adds little new. The final checklist works for saves, but it repeats the brand's claims rather than giving the reader questions to check. Closest reference: 02.jpg (orange GymBeam shaker, bold white/orange overlay text 'FRIDAY NAPOKON'). Biggest difference: the feed is dominated by casual, creator-led video with short punchy overlays, while this is a polished, static infographic-style carousel. The palette and logo match the brand, but the format and tone feel more corporate than the feed. |

**Reviewer's top improvement:** Turn slide 6 into a real buyer's checklist that people can reuse for any creatine, e.g. '✓ Je li svaka serija neovisno testirana? ✓ HPLC? ✓ Cologne List®? ✓ IFS/ISO/HACCP? ✓ Bez punila?'. Right now it just repeats what the brand already said. A reusable checklist makes the 'save for your next purchase' promise more believable and should drive more saves.

## P2 — Koji okus prvi isprobavate?

| Check | Severity | Result | Detail |
|---|---|---|---|
| QA-FMT-01 | blocker | ✅ | 1 file(s) 1080×1350 |
| QA-FMT-03 | blocker | ✅ | caption 374 chars |
| QA-FMT-03 | major | ✅ | caption 374 chars (brand maximum 450) |
| QA-FMT-03 | major | ✅ | hook 55 chars |
| QA-FMT-04 | blocker | ✅ | 3 hashtags (platform max 5) |
| QA-FMT-04 | major | ✅ | range 2–5, missing always-tags: none |
| QA-FMT-05 | blocker | ✅ | 0 issue(s) |
| QA-TRU-01 | blocker | ✅ | 0 statement(s) without refs |
| QA-TRU-02 | blocker | ✅ | 8 refs checked |
| QA-TRU-03 | blocker | ✅ | 0 denylist hit(s) |
| QA-TRU-04 | blocker | ✅ | claim wording/placement |
| QA-LNG-01 | blocker | ✅ | 0 non-standard form(s) |
| QA-LNG-01 | minor | ✅ | 0 'prefer' form(s) |
| QA-LNG-02 | blocker | ✅ | address form vi |
| QA-BRD-02 | blocker | ✅ | 54 distinct characters, missing glyphs: [] |
| QA-BRD-04 | major | ✅ | logo on every feed slide |
| QA-AST-01 | blocker | ✅ | 1 source asset(s) unchanged |
| QA-AST-02 | major | ✅ | no upscaling |
| QA-TRU-05 | blocker | ✅ | unsupported effect/health statements |
| QA-TRU-05 | major | ✅ | other claim issues |
| QA-LNG-03 | major | ✅ | proofreading |
| QA-LNG-03 | minor | ❌ | proofreading (minor): caption.body[2]: 'Dobro se otapa i ima glatku teksturu, bez pjeskastog osjećaja.' → 'Just Whey se dobro otapa i ima glatku teksturu, bez pjeskastog osjećaja.' (The sentence has no subject. It comes right after the sentence about fruit powder, so it reads as if the freeze-dried fruit dissolves well, not the protein.) |
| QA-AST-03 | blocker | ✅ | The 'JUST WHEY' wordmark on the jar is readable at feed size. The jar sits whole inside its white card, with no crop and nothing covering it. The pack is the chocolate milkshake version, which is fine because the post covers the whole range and does not name one flavour for the image. The jar is small, though: about a quarter of the frame. |
| QA-CRE-01 | major | ✅ | rubric {'goal_fit': 5, 'brand_fit': 3, 'hook': 4, 'clarity': 4, 'readability': 4, 'coherence': 4} mean 4.0 — The numbered 9-tile board is very good for getting comments. Replying with one number is easy, and the button, the caption CTA and the numbers all match. Hierarchy is clear: headline, then subline, then grid, then button. Tile text is large and easy to read on mobile. The colour bars on each tile help tell the flavours apart. The bottom-right area next to the button is empty and makes the bottom feel unbalanced. The bright orange background and the GymBeam logo fit the brand. The closest reference is 11.jpg: an orange GymBeam shaker plus products, with a bold caps subtitle in white and a yellow/orange accent. The biggest difference is that the brand's feed is almost all person-led video with short caption overlays. This is a flat infographic with no lifestyle element, so it fits the brand by colour and logo but not by format. The accent keyword 'OKUS' is set in black, while the feed's overlays use a yellow/orange accent. The caption tone (emoji, informal energy, #gymbeamhr #gbfit) matches the feed well. |

**Reviewer's top improvement:** Make the product more prominent and closer to the brand's style. Replace the small single chocolate-milkshake jar in the top-right card with a larger row of several Just Whey jars in different flavours, which fits the 'pick a flavour' idea. Or enlarge the jar and use the empty space next to the bottom button. Also set the accent word 'OKUS' in the feed's yellow/orange accent instead of black.

## P3 — Tri sirutke u jednoj mjerici

| Check | Severity | Result | Detail |
|---|---|---|---|
| QA-FMT-01 | blocker | ✅ | reel 1080×1920 |
| QA-FMT-02 | blocker | ✅ | h264 yuv420p 30/1 audio=True 13.5s |
| QA-FMT-01 | blocker | ✅ | cover (1080, 1920) |
| QA-FMT-03 | blocker | ✅ | caption 387 chars |
| QA-FMT-03 | major | ✅ | caption 387 chars (brand maximum 450) |
| QA-FMT-03 | major | ✅ | hook 31 chars |
| QA-FMT-04 | blocker | ✅ | 3 hashtags (platform max 5) |
| QA-FMT-04 | major | ✅ | range 2–5, missing always-tags: none |
| QA-FMT-05 | blocker | ✅ | 0 issue(s) |
| QA-TRU-01 | blocker | ✅ | 0 statement(s) without refs |
| QA-TRU-02 | blocker | ✅ | 6 refs checked |
| QA-TRU-03 | blocker | ✅ | 0 denylist hit(s) |
| QA-TRU-04 | blocker | ✅ | claim wording/placement |
| QA-LNG-01 | blocker | ✅ | 0 non-standard form(s) |
| QA-LNG-01 | minor | ✅ | 0 'prefer' form(s) |
| QA-LNG-02 | blocker | ✅ | address form vi |
| QA-BRD-02 | blocker | ✅ | 43 distinct characters, missing glyphs: [] |
| QA-BRD-04 | major | ✅ | reel: the hook and CTA templates carry the logo (not measured per scene) |
| QA-AST-01 | blocker | ✅ | 1 source asset(s) unchanged |
| QA-AST-02 | major | ✅ | no upscaling |
| QA-TRU-05 | blocker | ✅ | unsupported effect/health statements |
| QA-TRU-05 | major | ✅ | other claim issues |
| QA-LNG-03 | major | ✅ | proofreading |
| QA-LNG-03 | minor | ❌ | proofreading (minor): caption.hook + slide1.headline (cover/scene01): 'Tri sirutke u jednoj mjerici' → 'Tri vrste sirutke u jednoj mjerici' ('Sirutka' is a mass noun meaning the liquid whey. 'Tri sirutke' sounds forced, and it is less accurate than the fact, which says 'tri izvora bjelančevina sirutke'. Readers can still follow it, and it works as a hook, but it is not quite accurate.); caption.body[0]: 'objedinjuje koncentrat (WPC), izolat (WPI) i hidrolizat (WPH).' → 'objedinjuje koncentrat (WPC), izolat (WPI) i hidrolizat (WPH) proteina sirutke.' (The sentence doesn't say what the concentrate, isolate and hydrolysate are made from. The source wording says 'bjelančevina sirutke'.) |
| QA-AST-03 | blocker | ✅ | 'JUST WHEY' and the GymBeam logo on the pack are clearly readable in every scene. In scene03 the dark outer ring runs off the left edge, but the pack itself is not cut off. The pack is the Chocolate Milkshake flavour, and the copy names no flavour, so this is fine. |
| QA-CRE-01 | major | ❌ | rubric {'goal_fit': 4, 'brand_fit': 3, 'hook': 3, 'clarity': 4, 'readability': 5, 'coherence': 4} mean 3.8 — The facts are clean and every claim is backed by its fact. The headlines are large, high-contrast and use the brand orange as the accent colour. The text is easy to read on a phone. The same packshot appears in all four scenes, and only the circle's position changes, so the reel feels static. The top 25% of each frame is empty black above the logo. The hook promises 'u jednoj mjerici', but no scoop or powder is ever shown. In scene04 the black accent on 'Whey' splits the product name for no clear reason. The closest reference is 11.jpg: a product with an orange shaker on a dark kitchen counter, with bold uppercase subtitles and an orange keyword. The biggest difference is that GymBeam HR's feed shows products in real settings with live footage and motion. This post uses a flat graphic packshot template, so a follower would recognise the colours and logo but not the feed's usual style. |

**Reviewer's top improvement:** Make the hook visible: show a real scoop of powder or the open jar in at least the first scene, for example three layers or labels marked WPC/WPI/WPH coming together in one scoop. This would replace the same static packshot used in all four scenes and fill the empty upper part of the frame.

Deferred checks (documented, not run in v1): QA-TRU-06 (folded into QA-TRU-05), QA-LNG-04, QA-BRD-01, QA-BRD-03, QA-AST-04.

## Run

- LLM calls: 21 · Σ API time: 979 s · API-equivalent cost estimate: $4.65
- Models: claude-opus-5-5
