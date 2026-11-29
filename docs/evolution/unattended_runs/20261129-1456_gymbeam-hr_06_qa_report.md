# QA report

_Generated 2026-11-29T15:14:35+01:00 · updated 2026-11-29T15:14:35+01:00_

| Post | Status | Retries | Kept version | Rubric mean | Failed blocker / major / minor |
|---|---|---|---|---|---|
| P1 | passed_with_majors | 1 | original | 4.0 | 0 / 2 / 1 |
| P2 | passed_with_majors | 0 | original | 3.7 | 0 / 1 / 0 |
| P3 | passed | 0 | original | 4.5 | 0 / 0 / 0 |

## P1 — Što je u vašem kreatinu? Samo kreatin.

| Check | Severity | Result | Detail |
|---|---|---|---|
| QA-FMT-01 | blocker | ✅ | 6 file(s) 1080×1350 |
| QA-FMT-03 | blocker | ✅ | caption 405 chars |
| QA-FMT-03 | major | ✅ | caption 405 chars (brand maximum 450) |
| QA-FMT-03 | major | ✅ | hook 60 chars |
| QA-FMT-04 | blocker | ✅ | 5 hashtags (platform max 5) |
| QA-FMT-04 | major | ✅ | range 3–5, missing always-tags: none |
| QA-FMT-05 | blocker | ✅ | 0 issue(s) |
| QA-FMT-06 | blocker | ✅ | 6 slides, first=T-photo_cover |
| QA-TRU-01 | blocker | ✅ | 0 statement(s) without refs |
| QA-TRU-02 | blocker | ✅ | 22 refs checked |
| QA-TRU-03 | blocker | ✅ | 0 denylist hit(s) |
| QA-TRU-04 | blocker | ✅ | claim wording/placement |
| QA-LNG-01 | blocker | ✅ | 0 non-standard form(s) |
| QA-LNG-01 | minor | ✅ | 0 'prefer' form(s) |
| QA-LNG-02 | blocker | ✅ | address form vi |
| QA-BRD-02 | blocker | ✅ | 66 distinct characters, missing glyphs: [] |
| QA-BRD-04 | major | ✅ | logo on every feed slide |
| QA-AST-01 | blocker | ✅ | 1 source asset(s) unchanged |
| QA-AST-02 | major | ✅ | no upscaling |
| QA-TRU-05 | blocker | ✅ | unsupported effect/health statements |
| QA-TRU-05 | major | ❌ | other claim issues: slide4.body (with slide1.headline, slide2.body, slide6.items[0]): The post's main claim is 'Samo kreatin' / 'U pakiranju je samo čisti kreatin, bez punila' (F-024), yet slide 4 uses the green-apple and mango-passion-fruit variants as proof. Flavoured variants also contain flavourings and sweeteners, so they cannot be 'samo kreatin'. Mixing them into the evidence implies the whole range has 'only creatine', which is misleading. The 'samo kreatin' claim should be tied explicitly to the unflavoured variant (the one on the pack), or the flavour names should not be presented as proof of purity. ('Zelena jabuka: aktivna tvar. Mango-marakuja: mikrobiologija '); caption.body[1] + slide5.body: This joins two separate facts into one sentence: F-034 'Provjerena čistoća svake serije' and F-032/F-033 'metodom HPLC u njemačkim laboratorijima'. The source does not clearly say that every batch is tested by HPLC in a German laboratory. The source sentence should be checked; if the link is not stated there, split it into two statements. ('Čistoća svake serije provjerava se metodom HPLC u njemačkim ') |
| QA-LNG-03 | major | ❌ | proofreading: slide5.body: 'S oznakama IFS, ISO i HACCP.' → 'Pogon ima certifikate IFS, ISO i HACCP.' (Verbless fragment, and 'oznakama' is the wrong term for standards and certifications.); slide3.body: 'Najmanje 70 % prolazi kroz sito.' → 'Najmanje 70 % praha prolazi kroz sito od 200 mesha.' (Unclear what 70 % refers to and which sieve; out of context it reads as a fragment.) |
| QA-LNG-03 | minor | ❌ | proofreading (minor): caption.body[2]: 'pa je proizvod za vegane' → 'pa je proizvod prikladan za vegane' (Clunky phrasing: 'proizvod je za vegane' sounds unnatural as a predicate.) |
| QA-AST-03 | blocker | ✅ | The 'GymBeam / Creatine Monohydrate' pack (Unflavoured) is clearly readable on every slide, smallest on slide 6 but still readable. In the circular crops the circle edge only slightly trims the bottom of the pack and the shaker; the brand name and product name are never covered. The unflavoured pack matches a generic '100% Kreatin' post. Slide 4 names other flavours only as test sources, not as the product shown. |
| QA-CRE-01 | major | ✅ | rubric {'goal_fit': 4, 'brand_fit': 4, 'hook': 4, 'clarity': 4, 'readability': 4, 'coherence': 4} mean 4.0 — A clear save-focused structure: cover question, numbered cards 1–4 and a checklist ending with an explicit 'Spremite objavu'. Closest reference is 11.jpg (bold uppercase subtitle with an orange accent word, GymBeam product shown on a table) and the 'BLACK FRIDAY' tile in 00_grid.jpg (heavy uppercase type with orange/white accent). Biggest difference: the feed is led by people and UGC videos with a lively, emoji-heavy caption tone ('Pa što čekate?!'). This post is a clean studio product card with a drier, more informational caption. The colours (orange/black/white) and headline style match the brand. Minuses: the same photo repeats on all 6 slides, which gets monotonous; slide 6 has an empty gap between the headline and the list; the body text on cards 2–5 is on the small side for feed size. |

**Reviewer's top improvement:** Tie the 'Samo kreatin' message explicitly to the unflavoured variant shown on the pack (e.g. 'Samo kreatin' → in the caption and on slide 2, '100% Kreatin bez okusa: u pakiranju samo čisti kreatin'). Also rewrite slide 4 so the flavoured variants (zelena jabuka, mango-marakuja) are not used as proof of purity for a product that is 'only creatine'.

## P2 — Tri sirutke. Jedna posuda.

| Check | Severity | Result | Detail |
|---|---|---|---|
| QA-FMT-01 | blocker | ✅ | reel 1080×1920 |
| QA-FMT-02 | blocker | ✅ | h264 yuv420p 30/1 audio=True 14.4s |
| QA-FMT-01 | blocker | ✅ | cover (1080, 1920) |
| QA-FMT-03 | blocker | ✅ | caption 417 chars |
| QA-FMT-03 | major | ✅ | caption 417 chars (brand maximum 450) |
| QA-FMT-03 | major | ✅ | hook 48 chars |
| QA-FMT-04 | blocker | ✅ | 4 hashtags (platform max 5) |
| QA-FMT-04 | major | ✅ | range 3–5, missing always-tags: none |
| QA-FMT-05 | blocker | ✅ | 0 issue(s) |
| QA-TRU-01 | blocker | ✅ | 0 statement(s) without refs |
| QA-TRU-02 | blocker | ✅ | 5 refs checked |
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
| QA-LNG-03 | major | ✅ | proofreading |
| QA-LNG-03 | minor | ✅ | proofreading (minor) |
| QA-AST-03 | blocker | ✅ | GymBeam and JUST WHEY are easy to read on the tub in every scene, including at feed size. The pack is never cut off or covered by text. In scene02 the 'Hidrolizat (WPH)' chip touches the grey halo around the circle, but it doesn't reach the orange ring or the tub. The Chocolate Milkshake flavour is fine because the copy never names a flavour. |
| QA-CRE-01 | major | ❌ | rubric {'goal_fit': 4, 'brand_fit': 3, 'hook': 3, 'clarity': 4, 'readability': 4, 'coherence': 4} mean 3.7 — Every statement matches F-071, F-103, F-108, F-116 or F-121. There are no health claims, prices or quotes from people. The Croatian is correct and uses the formal 'vi' form. The CTA wording 'Kliknite na link u opisu profila! 🛒' matches the brand's own wording exactly. The closest reference is 11.jpg: same bold uppercase white headline with an orange accent word ('APSOLUTNO NIŠTA,') and the same CTA. The biggest difference is the look. The brand feed is real-life video in kitchens and gyms, with the product handled in a real setting. This post is a flat 3D render on black inside a circle, so it reads more like a webshop banner than GymBeam HR's feed. Scenes 1–4 also show the same tub at the same angle, so the reel has almost no visual change apart from the text. Small issues: (1) In scene03 the headline breaks as 'BJELANČEVINA NA / 30 g', leaving '30 g' alone on its own line. Put a non-breaking space in 'na 30 g', or rebreak it as 'NAJMANJE 22 g / BJELANČEVINA / NA 30 g'. (2) The 'CoA dostupni' chip and the caption don't say where 'Laboratorijska ispitivanja' is, for example 'na stranici proizvoda'. (3) #gbmen is an odd tag for a people-free, gender-neutral product post. The brand's own posts use #gbmen/#gbwomen to match who appears in the post. |

**Reviewer's top improvement:** Give scenes 1–4 visible change instead of the same static render of the tub. For example, push in on the label, then show the lid opening and a 30 g scoop for the 22 g fact, or put the product on a real kitchen counter or gym bench. That would bring the reel closer to the brand's real-life video feed and stop it reading as one banner shown four times.

## P3 — Koji okus prvi? Napišite broj!

| Check | Severity | Result | Detail |
|---|---|---|---|
| QA-FMT-01 | blocker | ✅ | 1 file(s) 1080×1350 |
| QA-FMT-03 | blocker | ✅ | caption 366 chars |
| QA-FMT-03 | major | ✅ | caption 366 chars (brand maximum 450) |
| QA-FMT-03 | major | ✅ | hook 61 chars |
| QA-FMT-04 | blocker | ✅ | 4 hashtags (platform max 5) |
| QA-FMT-04 | major | ✅ | range 3–5, missing always-tags: none |
| QA-FMT-05 | blocker | ✅ | 0 issue(s) |
| QA-TRU-01 | blocker | ✅ | 0 statement(s) without refs |
| QA-TRU-02 | blocker | ✅ | 6 refs checked |
| QA-TRU-03 | blocker | ✅ | 0 denylist hit(s) |
| QA-TRU-04 | blocker | ✅ | claim wording/placement |
| QA-LNG-01 | blocker | ✅ | 0 non-standard form(s) |
| QA-LNG-01 | minor | ✅ | 0 'prefer' form(s) |
| QA-LNG-02 | blocker | ✅ | address form vi |
| QA-BRD-02 | blocker | ✅ | 53 distinct characters, missing glyphs: [] |
| QA-BRD-04 | major | ✅ | logo on every feed slide |
| QA-AST-01 | blocker | ✅ | 1 source asset(s) unchanged |
| QA-AST-02 | major | ✅ | no upscaling |
| QA-TRU-05 | blocker | ✅ | unsupported effect/health statements |
| QA-TRU-05 | major | ✅ | other claim issues |
| QA-LNG-03 | major | ✅ | proofreading |
| QA-LNG-03 | minor | ✅ | proofreading (minor) |
| QA-AST-03 | blocker | ✅ | The Just Whey jar sits complete on a white card in the top right. 'JUST WHEY' is readable at feed size, but the pack is small (about 25% of the width). The flavour band on the jar looks like a chocolate variant. That is fine because the post is about all nine options and does not name one flavour. |
| QA-CRE-01 | major | ✅ | rubric {'goal_fit': 5, 'brand_fit': 3, 'hook': 4, 'clarity': 5, 'readability': 5, 'coherence': 5} mean 4.5 — The numbered grid and the 'reply with a number' prompt make commenting as easy as possible, which fits the comments goal well. The nine tiles match F-124 and F-074 exactly. The order is clear: headline, sub, grid, CTA button, and all text reads easily on mobile. The closest reference is the BLACK FRIDAY tile in 00_grid.jpg, which uses the same GymBeam orange and heavy uppercase type with an accent word. The biggest difference is that the brand's feed is almost all real photos and videos of products in kitchen or gym settings, while this post is a flat infographic on a solid orange background. It reads as on-brand but more like a template than the feed's usual look. The caption tone (light, emoji, 'vi' address, #gymbeamhr/#gbfit/#gbwomen) matches the brand's captions. There is a small gap of unused space between the grid and the CTA button. |

**Reviewer's top improvement:** Make the product more prominent and closer to the brand's photo style: replace the small jar on a white card with a larger product shot or a photo, so Just Whey is recognisable at a glance in a feed that is mostly real photography. Use the empty space above the CTA button to fit it.

Deferred checks (documented, not run in v1): QA-TRU-06 (folded into QA-TRU-05), QA-LNG-04, QA-BRD-01, QA-BRD-03, QA-AST-04.

## Run

- LLM calls: 18 · Σ API time: 1039 s · API-equivalent cost estimate: $4.51
- Models: claude-opus-5-5
