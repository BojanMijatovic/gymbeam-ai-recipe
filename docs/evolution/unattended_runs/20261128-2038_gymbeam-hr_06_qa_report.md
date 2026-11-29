# QA report

_Generated 2026-11-28T20:57:55+01:00_

| Post | Status | Retries | Kept version | Rubric mean | Failed blocker / major / minor |
|---|---|---|---|---|---|
| P1 | passed_with_majors | 1 | retry1 | 4.0 | 0 / 1 / 1 |
| P2 | passed_with_majors | 1 | retry1 | 3.3 | 0 / 2 / 1 |
| P3 | passed_with_majors | 1 | retry1 | 3.7 | 0 / 2 / 2 |

## P1 — 100% Kreatin – što znači „provjereno”?

| Check | Severity | Result | Detail |
|---|---|---|---|
| QA-FMT-01 | blocker | ✅ | 7 file(s) 1080×1350 |
| QA-FMT-03 | blocker | ✅ | caption 463 chars |
| QA-FMT-03 | major | ✅ | caption 463 chars (brand maximum 500) |
| QA-FMT-03 | major | ✅ | hook 57 chars |
| QA-FMT-04 | blocker | ✅ | 3 hashtags (platform max 5) |
| QA-FMT-04 | major | ✅ | range 2–4, missing always-tags: none |
| QA-FMT-05 | blocker | ✅ | 0 issue(s) |
| QA-FMT-06 | blocker | ✅ | 7 slides, first=T-photo_cover |
| QA-TRU-01 | blocker | ✅ | 0 statement(s) without refs |
| QA-TRU-02 | blocker | ✅ | 13 refs checked |
| QA-TRU-03 | blocker | ✅ | 0 denylist hit(s) |
| QA-TRU-04 | blocker | ✅ | claim wording/placement |
| QA-LNG-01 | blocker | ✅ | 0 non-standard form(s) |
| QA-LNG-01 | minor | ✅ | 0 'prefer' form(s) |
| QA-LNG-02 | blocker | ✅ | address form vi |
| QA-BRD-02 | blocker | ✅ | 65 distinct characters, missing glyphs: [] |
| QA-BRD-04 | major | ✅ | logo on every feed slide |
| QA-AST-01 | blocker | ✅ | 3 source asset(s) unchanged |
| QA-AST-02 | major | ✅ | no upscaling |
| QA-TRU-05 | blocker | ✅ | unsupported effect/health statements |
| QA-TRU-05 | major | ✅ | other claim issues |
| QA-LNG-03 | major | ❌ | proofreading: slide5.body: 'anti-doping test' → 'antidopinški test' (Calque and hyphenated English form. The standard Croatian adjective is 'antidopinški'.); slide5.body: 'odnosi se na verziju bez okusa' → 'odnosi se na inačicu bez okusa' ('verzija' reads as an anglicism here. Standard Croatian prefers 'inačica'.) |
| QA-LNG-03 | minor | ❌ | proofreading (minor): caption.body[2]: 'Pogodno je za vegane jer kreatin nije životinjskog podrijetla.' → 'Pogodan je za vegane jer kreatin nije životinjskog podrijetla.' (Neuter 'Pogodno' has no neuter subject to agree with. The subject carried over from body[0] is the product/kreatin, which is masculine.) |
| QA-AST-03 | blocker | ✅ | Cover: the large pack shows a clearly readable 'GymBeam' and 'Creatine Monohydrate'. The shaker stands beside it and does not cover it. On slides 2–7 the brand name is still readable inside the circles, even on the smaller slide-7 pack. Every pack is the Unflavoured variant, which matches the slide-5 reference to the version 'bez okusa'. Small cosmetic point: on slides 2, 4 and 6 a faint rectangular edge of the cut-out's background shows next to the pack inside the circle. |
| QA-CRE-01 | major | ✅ | rubric {'goal_fit': 4, 'brand_fit': 4, 'hook': 4, 'clarity': 4, 'readability': 4, 'coherence': 4} mean 4.0 — Goal fit: the numbered fact cards and the slide-7 checklist with the 'Spremite objavu' button work well as something to save. Every factual statement traces to its referenced facts, and there are no health or effect claims. Vegan, listed in the plan as a separate fact, appears only in the final checklist, so there are 5 numbered facts instead of 6. Brand fit: the closest reference is the 'BLACK FRIDAY' tile in 00_grid.jpg (heavy uppercase headline with an orange/white keyword split, plus the GymBeam orange and black). The orange accent, GymBeam wordmark, bold sans and black end card all match. The biggest difference is that the brand feed is almost entirely lifestyle photos and videos with people, while slides 2–6 are flat white cards showing a cut-out packshot. That suits the format, and people are excluded by the brief. Hook: the cover question plus the wet-pack photo is strong and has a save prompt in the pill. Readability: headlines are large, and body text is about 30 px at 1080 width, which is fine on mobile. Slide 4 has a lot of empty space under a single short body line. Coherence: the template system is consistent, but slides 2–6 alternate the same two packshot renders, so the middle of the carousel feels repetitive. |

**Reviewer's top improvement:** On slides 2–6, replace the repeated full packshot with a crop of the pack detail that proves each fact: the 100% Pure micronised band on slide 2, the 'Lab tested' badge on slide 3, the HPLC badge on slide 4, the IFS badge on slide 6, and the 'Made in Germany' strip, also on slide 6. Each 'provjereno' fact would then come with its visible proof, and the middle of the carousel would stop looking repetitive.

## P2 — A, B, C ili D? Vaš okus kreatina

| Check | Severity | Result | Detail |
|---|---|---|---|
| QA-FMT-01 | blocker | ✅ | 1 file(s) 1080×1350 |
| QA-FMT-03 | blocker | ✅ | caption 360 chars |
| QA-FMT-03 | major | ✅ | caption 360 chars (brand maximum 500) |
| QA-FMT-03 | major | ✅ | hook 49 chars |
| QA-FMT-04 | blocker | ✅ | 3 hashtags (platform max 5) |
| QA-FMT-04 | major | ✅ | range 2–4, missing always-tags: none |
| QA-FMT-05 | blocker | ✅ | 0 issue(s) |
| QA-TRU-01 | blocker | ✅ | 0 statement(s) without refs |
| QA-TRU-02 | blocker | ✅ | 8 refs checked |
| QA-TRU-03 | blocker | ✅ | 0 denylist hit(s) |
| QA-TRU-04 | blocker | ✅ | claim wording/placement |
| QA-LNG-01 | blocker | ✅ | 0 non-standard form(s) |
| QA-LNG-01 | minor | ✅ | 0 'prefer' form(s) |
| QA-LNG-02 | blocker | ✅ | address form vi |
| QA-BRD-02 | blocker | ✅ | 42 distinct characters, missing glyphs: [] |
| QA-BRD-04 | major | ✅ | logo on every feed slide |
| QA-AST-01 | blocker | ✅ | 1 source asset(s) unchanged |
| QA-AST-02 | major | ✅ | no upscaling |
| QA-TRU-05 | blocker | ✅ | unsupported effect/health statements |
| QA-TRU-05 | major | ✅ | other claim issues |
| QA-LNG-03 | major | ❌ | proofreading: slide1.sub: '100% Kreatin – GymBeam u ovim varijantama' → '100% Kreatin – GymBeam dostupan je u ovim varijantama' (This is a verbless fragment and sounds unnatural as a subline.) |
| QA-LNG-03 | minor | ❌ | proofreading (minor): caption.cta: 'Koju varijantu kreatina prvi isprobavate' → 'Koju varijantu kreatina prvu isprobavate – 1, 2, 3 ili 4?' ('prvi' does not agree with 'varijantu' (feminine accusative). Read with 'vi', it means 'you are the first to try', not 'which one you try first'. The on-image headline correctly uses 'prvu'.); caption.body[0]: 'limun - limeta, 3 mango - marakuja' → 'limun – limeta, 3 mango – marakuja' (A spaced hyphen is used as a dash. It is also inconsistent with the en dash on the image ('limun – limeta').); caption.body[0]: '1 bez okusa, 2 limun - limeta, 3 mango - marakuja, 4 zelena jabuka' → '1) bez okusa, 2) limun – limeta, 3) mango – marakuja, 4) zelena jabuka' (The numbers run straight into the flavour names with no separator, so the list is hard to read (e.g. '2 limun', '4 zelena jabuka').) |
| QA-AST-03 | blocker | ✅ | The pouch is shown whole on a white card at the top right. Nothing covers or crops it. The GymBeam logo and 'Creatine Monohydrate' are readable, though the pack is small at feed size. It shows the unflavoured pack, which is one of the listed options and fits a generic product post. |
| QA-CRE-01 | major | ❌ | rubric {'goal_fit': 4, 'brand_fit': 3, 'hook': 3, 'clarity': 3, 'readability': 4, 'coherence': 3} mean 3.3 — The closest reference is the BLACK FRIDAY tile in 00_grid.jpg, which shares the GymBeam orange and the bold uppercase sans headline. The biggest difference is that the brand's feed is photo and video, with the product shown in a real setting. This post is a flat orange template with a small cut-out pack. The answer grid is unbalanced: three tiles in a row, then a single tile on its own, and roughly the bottom 30% of the canvas (y≈900–1180) is empty orange before the CTA pill. That weakens the hierarchy. The pack also sits small in a corner, while the plan called for it in the centre of the board. The numbered options and comment CTA are clear and work for the comments goal. The hook question is generic. |

**Reviewer's top improvement:** Change the answer tiles to a balanced 2×2 grid, or arrange them around a larger, central pouch as the plan describes. That fills the empty bottom third and makes the image read as one answer board.

## P3 — Što je u mjerici Just Wheyja?

| Check | Severity | Result | Detail |
|---|---|---|---|
| QA-FMT-01 | blocker | ✅ | reel 1080×1920 |
| QA-FMT-02 | blocker | ✅ | h264 yuv420p 30/1 audio=True 14.7s |
| QA-FMT-01 | blocker | ✅ | cover (1080, 1920) |
| QA-FMT-03 | blocker | ✅ | caption 434 chars |
| QA-FMT-03 | major | ✅ | caption 434 chars (brand maximum 500) |
| QA-FMT-03 | major | ✅ | hook 73 chars |
| QA-FMT-04 | blocker | ✅ | 3 hashtags (platform max 5) |
| QA-FMT-04 | major | ✅ | range 2–4, missing always-tags: none |
| QA-FMT-05 | blocker | ✅ | 0 issue(s) |
| QA-TRU-01 | blocker | ✅ | 0 statement(s) without refs |
| QA-TRU-02 | blocker | ✅ | 9 refs checked |
| QA-TRU-03 | blocker | ✅ | 0 denylist hit(s) |
| QA-TRU-04 | blocker | ✅ | claim wording/placement |
| QA-LNG-01 | blocker | ✅ | 0 non-standard form(s) |
| QA-LNG-01 | minor | ❌ | 1 'prefer' form(s): caption.hook: 'Wheyju' → Wheya / Wheyu / Wheyem (e.g. 'Just Wheya'), or 'proizvoda Just Whey' |
| QA-LNG-02 | blocker | ✅ | address form vi |
| QA-BRD-02 | blocker | ✅ | 47 distinct characters, missing glyphs: [] |
| QA-BRD-04 | major | ✅ | reel: the hook and CTA templates carry the logo (not measured per scene) |
| QA-AST-01 | blocker | ✅ | 1 source asset(s) unchanged |
| QA-AST-02 | major | ✅ | no upscaling |
| QA-TRU-05 | blocker | ✅ | unsupported effect/health statements |
| QA-TRU-05 | major | ❌ | other claim issues: slide3.headline + slide3.sub: Cologne List® is listed under the 'Neovisno testirano' headline, so it reads as evidence of the independent lab testing. F-093 only says the product is on the list, and F-091 doesn't link the listing to the lab tests. This is a small stretch, not a health claim. Either keep the sub to 'Dokumenti CoA' or make the listing its own point, e.g. 'Uvršten na Cologne List®'. ('Neovisno testirano — Dokumenti CoA, Cologne List®') |
| QA-LNG-03 | major | ✅ | proofreading |
| QA-LNG-03 | minor | ❌ | proofreading (minor): caption.cta: 'na linku u opisu profila' → 'Saznajte više putem poveznice u opisu profila. (or keep the brand's 'Kliknite na link u opisu profila')' ('Na linku' is a widely used colloquial anglicism. The standard form is 'putem poveznice'. The brand's own feed uses 'link u opisu profila', so this is a style choice and doesn't block delivery.) |
| QA-AST-03 | blocker | ✅ | The GymBeam JUST WHEY tub is readable in all scenes and sits whole inside the circle, with no text or graphics covering it. The pack is Chocolate Milkshake, but the copy names no flavour, so this is fine. |
| QA-CRE-01 | major | ❌ | rubric {'goal_fit': 4, 'brand_fit': 3, 'hook': 3, 'clarity': 4, 'readability': 4, 'coherence': 4} mean 3.7 — Every on-screen claim traces to a fact, and the copy works step by step towards a purchase. The cover hook ('Najmanje 22 g bjelančevina' + 'Što je u 30-gramskoj mjerici?') is clear but plain: a static tub in a circle won't stop the scroll. In scene 2, 'WPC, WPI I WPH IZ' in all caps puts a lone 'I' between two acronyms that start with W, which makes the line hard to read at a glance. The background goes black → white → white → orange, and the GymBeam logo is missing from the two white scenes, so the reel feels a bit uneven, though it still holds together. The closest reference is 11.jpg, which uses bold white kinetic subtitles with one orange accent word. The headline style matches, but the brand's grid is real-scene video with products handled on a kitchen counter, while this post is a flat studio packshot template that a follower would less readily recognise as GymBeam HR's own content. |

**Reviewer's top improvement:** Replace the static tub-in-a-circle with real motion that delivers the 'what's in the scoop' concept: a scoop of powder or the tub on a real counter, with the kinetic type laid over it. That would fit the brand's real-scene feed and make the hook much stronger.

Deferred checks (documented, not run in v1): QA-TRU-06 (folded into QA-TRU-05), QA-LNG-04, QA-BRD-01, QA-BRD-03, QA-AST-04.

## Run

- LLM calls: 23 · Σ API time: 1046 s · API-equivalent cost estimate: $4.51
- Models: claude-opus-5-5
