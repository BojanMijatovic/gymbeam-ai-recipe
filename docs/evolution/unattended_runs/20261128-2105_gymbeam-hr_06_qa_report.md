# QA report

_Generated 2026-11-28T21:22:27+01:00_

| Post | Status | Retries | Kept version | Rubric mean | Failed blocker / major / minor |
|---|---|---|---|---|---|
| P1 | passed | 0 | original | 4.0 | 0 / 0 / 1 |
| P2 | passed_with_majors | 1 | original | 3.7 | 0 / 2 / 1 |
| P3 | passed_with_majors | 1 | original | 4.0 | 0 / 2 / 0 |

## P1 — Kako znati da je kreatin provjeren?

| Check | Severity | Result | Detail |
|---|---|---|---|
| QA-FMT-01 | blocker | ✅ | 7 file(s) 1080×1350 |
| QA-FMT-03 | blocker | ✅ | caption 560 chars |
| QA-FMT-03 | major | ✅ | caption 560 chars (brand maximum 600) |
| QA-FMT-03 | major | ✅ | hook 73 chars |
| QA-FMT-04 | blocker | ✅ | 3 hashtags (platform max 5) |
| QA-FMT-04 | major | ✅ | range 2–5, missing always-tags: none |
| QA-FMT-05 | blocker | ✅ | 0 issue(s) |
| QA-FMT-06 | blocker | ✅ | 7 slides, first=T-photo_cover |
| QA-TRU-01 | blocker | ✅ | 0 statement(s) without refs |
| QA-TRU-02 | blocker | ✅ | 11 refs checked |
| QA-TRU-03 | blocker | ✅ | 0 denylist hit(s) |
| QA-TRU-04 | blocker | ✅ | claim wording/placement |
| QA-LNG-01 | blocker | ✅ | 0 non-standard form(s) |
| QA-LNG-01 | minor | ✅ | 0 'prefer' form(s) |
| QA-LNG-02 | blocker | ✅ | address form vi |
| QA-BRD-02 | blocker | ✅ | 63 distinct characters, missing glyphs: [] |
| QA-BRD-04 | major | ✅ | logo on every feed slide |
| QA-AST-01 | blocker | ✅ | 3 source asset(s) unchanged |
| QA-AST-02 | major | ✅ | no upscaling |
| QA-TRU-05 | blocker | ✅ | unsupported effect/health statements |
| QA-TRU-05 | major | ✅ | other claim issues |
| QA-LNG-03 | major | ✅ | proofreading |
| QA-LNG-03 | minor | ❌ | proofreading (minor): caption.cta: 'Više o proizvodu 100% Kreatin - GymBeam saznajte' → 'Više o proizvodu 100% Kreatin – GymBeam saznajte (or: Više o GymBeamovu 100% Kreatinu saznajte)' (The product name, written in its catalogue form with a spaced hyphen, reads awkwardly in running text. Croatian typography uses an en dash (–) between parts of a title, not a hyphen.); caption.hook: 'Evo 5 točaka prije sljedeće kupnje.' → 'Evo 5 točaka za provjeru prije sljedeće kupnje.' (The phrase 'točaka prije kupnje' leaves out what the points are for. A checklist reads more naturally as points to check.) |
| QA-AST-03 | blocker | ✅ | Every slide shows the GymBeam Creatine Monohydrate Unflavoured pack, and 'GymBeam' and 'Creatine Monohydrate' are easy to read at feed size. The large pack on the cover photo sits clear of the headline and the next-slide arrow. The round crops on slides 2–7 show the whole pack. No text or graphics cover any of the packs. |
| QA-CRE-01 | major | ✅ | rubric {'goal_fit': 4, 'brand_fit': 4, 'hook': 4, 'clarity': 4, 'readability': 5, 'coherence': 3} mean 4.0 — This works well for saves: it's a numbered checklist with a recap slide and a clear 'Spremite' CTA on the cover and the last slide. Every claim matches the fact sheet. The main coherence problem is the count. The caption hook promises '5 točaka' and slides 2–6 number checks 1–5. But the recap on slide 7 lists 6 ticks, because slide 5 (check 4) combines 'Proizvedeno u Njemačkoj' and 'Cologne List®'. Slides 2–6 also just alternate the same two pack renders, so the middle of the carousel feels repetitive. Brand fit: the closest reference is the 'BLACK FRIDAY' tile in 00_grid.jpg, which matches this post's heavy uppercase sans, orange accent word and orange/black/white palette (also seen in 'FRIDAY NAPOKON' in 02.jpg). The biggest difference is format. The feed is mostly lifestyle reels with real settings. This is a clean product-only infographic, and only the cover has a styled photo. Followers would still recognise it as GymBeam's. The caption tone is plainer and less playful than the feed's captions, but it suits an informational post. Text is large and has strong contrast on every slide. |

**Reviewer's top improvement:** Make the checklist count consistent. Either split slide 5 into two numbered cards ('Proizvedeno u Njemačkoj' + IFS/ISO/HACCP, and 'Uvršten na Cologne List®') and change the hook to '6 točaka', or merge those two lines in the slide 7 recap so it has 5 ticks that match cards 1–5 and the caption's '5 točaka'.

## P2 — Znate li što je u vašem proteinu?

| Check | Severity | Result | Detail |
|---|---|---|---|
| QA-FMT-01 | blocker | ✅ | reel 1080×1920 |
| QA-FMT-02 | blocker | ✅ | h264 yuv420p 30/1 audio=True 14.4s |
| QA-FMT-01 | blocker | ✅ | cover (1080, 1920) |
| QA-FMT-03 | blocker | ✅ | caption 532 chars |
| QA-FMT-03 | major | ✅ | caption 532 chars (brand maximum 600) |
| QA-FMT-03 | major | ✅ | hook 46 chars |
| QA-FMT-04 | blocker | ✅ | 3 hashtags (platform max 5) |
| QA-FMT-04 | major | ✅ | range 2–5, missing always-tags: none |
| QA-FMT-05 | blocker | ✅ | 0 issue(s) |
| QA-TRU-01 | blocker | ✅ | 0 statement(s) without refs |
| QA-TRU-02 | blocker | ✅ | 9 refs checked |
| QA-TRU-03 | blocker | ✅ | 0 denylist hit(s) |
| QA-TRU-04 | blocker | ✅ | claim wording/placement |
| QA-LNG-01 | blocker | ✅ | 0 non-standard form(s) |
| QA-LNG-01 | minor | ✅ | 0 'prefer' form(s) |
| QA-LNG-02 | blocker | ✅ | address form vi |
| QA-BRD-02 | blocker | ✅ | 50 distinct characters, missing glyphs: [] |
| QA-BRD-04 | major | ✅ | reel: the hook and CTA templates carry the logo (not measured per scene) |
| QA-AST-01 | blocker | ✅ | 1 source asset(s) unchanged |
| QA-AST-02 | major | ✅ | no upscaling |
| QA-TRU-05 | blocker | ✅ | unsupported effect/health statements |
| QA-TRU-05 | major | ✅ | other claim issues |
| QA-LNG-03 | major | ❌ | proofreading: slides[2].sub (scene03 image): 'Neovisno testiran, CoA dostupni' → 'Neovisno testiran, CoA dokumenti dostupni' ("CoA dostupni" has no noun: the adjective has nothing to agree with, and "CoA" means nothing to most viewers. It reads like a broken shorthand.) |
| QA-LNG-03 | minor | ❌ | proofreading (minor): caption.cta: 'saznajte više na linku u opisu profila' → 'Just Whey: kliknite na link u opisu profila i saznajte više! 🛒' ("na linku" is a colloquial calque. The standard form is "putem poveznice". The brand's own feed says "Kliknite na link u opisu profila", so you can also follow that.); caption.body[4]: 'Dokumenti CoA dostupni su u odjeljku Laboratorijska ispitivanja.' → 'CoA dokumenti dostupni su na stranici proizvoda, u odjeljku „Laboratorijska ispitivanja“.' (The sentence doesn't say where this section is (on the product page). In a caption it sounds like the section is on Instagram. The section name should also be in quotation marks.) |
| QA-AST-03 | blocker | ✅ | "JUST WHEY" and the GymBeam logo on the pack are clearly readable in every scene. The pack is never covered or cut off. In scene03 the outer dark ring is cut by the left edge of the frame, but the pack and the orange circle are whole. The Chocolate Milkshake pack is fine because the text doesn't name a flavour. |
| QA-CRE-01 | major | ❌ | rubric {'goal_fit': 4, 'brand_fit': 3, 'hook': 3, 'clarity': 4, 'readability': 4, 'coherence': 4} mean 3.7 — The three facts are clear and price-free, all backed by references, and the end card has an action. The planned question hook ("Znate li što je u vašem proteinu?") only appears in the caption. The cover and first scene open with "Proizveden u Njemačkoj", which is weaker as a scroll-stopper. Scenes 2 and 3 leave a large empty black gap between the text and the pack, and the circle shifts position (scene 3 is cropped on the left), which looks a bit unsettled. The closest reference is 11.jpg: products on a table, and on-screen text in white caps with an orange accent word ("APSOLUTNO NIŠTA,"). The biggest difference is that the feed is built on real people and in-situ shots with subtitle-style text, while this post is a clean templated packshot on black. Only the orange accent and the bold caps link it to the feed. That is acceptable but reads more like an ad than native GymBeam HR content. |

**Reviewer's top improvement:** Open with the planned question hook on the cover and first scene, e.g. \"ZNATE LI ŠTO JE U VAŠEM *PROTEINU*?\", then move \"Proizveden u Njemačkoj\" into the fact scenes. The opening frame would then stop the scroll and match the concept.

## P3 — Koji okus prvi?

| Check | Severity | Result | Detail |
|---|---|---|---|
| QA-FMT-01 | blocker | ✅ | 1 file(s) 1080×1350 |
| QA-FMT-03 | blocker | ✅ | caption 365 chars |
| QA-FMT-03 | major | ✅ | caption 365 chars (brand maximum 600) |
| QA-FMT-03 | major | ✅ | hook 51 chars |
| QA-FMT-04 | blocker | ✅ | 4 hashtags (platform max 5) |
| QA-FMT-04 | major | ✅ | range 2–5, missing always-tags: none |
| QA-FMT-05 | blocker | ✅ | 0 issue(s) |
| QA-TRU-01 | blocker | ✅ | 0 statement(s) without refs |
| QA-TRU-02 | blocker | ✅ | 15 refs checked |
| QA-TRU-03 | blocker | ✅ | 0 denylist hit(s) |
| QA-TRU-04 | blocker | ✅ | claim wording/placement |
| QA-LNG-01 | blocker | ✅ | 0 non-standard form(s) |
| QA-LNG-01 | minor | ✅ | 0 'prefer' form(s) |
| QA-LNG-02 | blocker | ✅ | address form vi |
| QA-BRD-02 | blocker | ✅ | 56 distinct characters, missing glyphs: [] |
| QA-BRD-04 | major | ✅ | logo on every feed slide |
| QA-AST-01 | blocker | ✅ | 1 source asset(s) unchanged |
| QA-AST-02 | major | ✅ | no upscaling |
| QA-TRU-05 | blocker | ✅ | unsupported effect/health statements |
| QA-TRU-05 | major | ❌ | other claim issues: caption.body[2]: F-087 says shaker + 200–300 ml is enough in general. It is not limited to the flavoured versions. Starting with "Za ostale okuse" suggests the unflavoured version needs a different preparation, and the source doesn't say that. Not a health claim, just a slight change to what the source says. Suggested fix: "Za pripremu su dovoljni šejker i 200 do 300 ml tekućine." ('Za ostale okuse dovoljni su šejker i 200 do 300 ml tekućine.') |
| QA-LNG-03 | major | ❌ | proofreading: slide1.headline / caption.cta: 'koji okus prvi isprobavate?' → 'Koji biste okus prvi isprobali? (or: Koji ćete okus prvi isprobati?)' (Grammatically correct, but the present tense "isprobavate" reads a little unnatural for a hypothetical choice. A conditional or future form sounds more natural in Croatian.); slide1.items[2]: 'Gourmet vanilla' → 'Gurmanska vanilija' (An English flavour name sits right next to the Croatian "Vanilija – sladoled", so the list is inconsistent. F-085 gives the Croatian form "gurmanska vanilija". The shop's variant name is still acceptable, so this is about consistency only.) |
| QA-LNG-03 | minor | ✅ | proofreading (minor) |
| QA-AST-03 | blocker | ✅ | The Just Whey tub is fully visible in a white card at top right, and "JUST WHEY" is readable at feed size. The pack is quite small compared with the canvas. It shows one flavour (chocolate), which is fine for a post about the whole range. |
| QA-CRE-01 | major | ✅ | rubric {'goal_fit': 5, 'brand_fit': 3, 'hook': 4, 'clarity': 4, 'readability': 4, 'coherence': 4} mean 4.0 — The numbered 3×3 grid and the "write a number" button make commenting very easy, which suits the comments goal. The bold condensed type is clear on mobile. The concept promised the pack at the centre of a flavour wheel. The image is a grid with a small pack in the top-right corner, so the product is not the hero. The bottom-right area next to the button is empty. Closest reference: 11.jpg, which shows GymBeam-orange products with bold white subtitles and an accent-coloured word. Biggest difference: the feed is mostly real-life video with the product held in a scene, while this is a flat orange graphic with an infographic feel. The brand orange, the logo and the accent-word headline still tie it to GymBeam. The caption tone is friendly and uses "vi", like the feed, but it is more factual and has less energy than the brand's captions. |

**Reviewer's top improvement:** Make the Just Whey packshot much bigger and more central, as the concept intended (for example, the pack as a large hero above or among the tiles). That way the product reads as the subject at feed size, not as a small thumbnail in the corner.

Deferred checks (documented, not run in v1): QA-TRU-06 (folded into QA-TRU-05), QA-LNG-04, QA-BRD-01, QA-BRD-03, QA-AST-04.

## Run

- LLM calls: 21 · Σ API time: 956 s · API-equivalent cost estimate: $4.09
- Models: claude-opus-5-5
