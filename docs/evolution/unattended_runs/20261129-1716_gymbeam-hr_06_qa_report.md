# QA report

_Generated 2026-11-29T17:26:55+01:00 · updated 2026-11-29T17:26:55+01:00_

| Post | Status | Retries | Kept version | Rubric mean | Failed blocker / major / minor |
|---|---|---|---|---|---|
| P1 | passed_with_majors | 1 | original | 4.0 | 0 / 2 / 0 |
| P2 | passed_with_majors | 1 | original | 4.3 | 0 / 1 / 0 |
| P3 | passed_with_majors | 0 | original | 3.7 | 0 / 1 / 0 |

## P1 — Što znači „provjereno”?

| Check | Severity | Result | Detail |
|---|---|---|---|
| QA-FMT-01 | blocker | ✅ | 6 file(s) 1080×1350 |
| QA-FMT-03 | blocker | ✅ | caption 401 chars |
| QA-FMT-03 | major | ✅ | caption 401 chars (brand maximum 450) |
| QA-FMT-03 | major | ✅ | hook 49 chars |
| QA-FMT-04 | blocker | ✅ | 3 hashtags (platform max 5) |
| QA-FMT-04 | major | ✅ | range 2–5, missing always-tags: none |
| QA-FMT-05 | blocker | ✅ | 0 issue(s) |
| QA-FMT-06 | blocker | ✅ | 6 slides, first=T-photo_cover |
| QA-TRU-01 | blocker | ✅ | 0 statement(s) without refs |
| QA-TRU-02 | blocker | ✅ | 14 refs checked |
| QA-TRU-03 | blocker | ✅ | 0 denylist hit(s) |
| QA-TRU-04 | blocker | ✅ | claim wording/placement |
| QA-LNG-01 | blocker | ✅ | 0 non-standard form(s) |
| QA-LNG-01 | minor | ✅ | 0 'prefer' form(s) |
| QA-LNG-02 | blocker | ✅ | address form vi |
| QA-BRD-02 | blocker | ✅ | 61 distinct characters, missing glyphs: [] |
| QA-BRD-04 | major | ✅ | logo on every feed slide |
| QA-AST-01 | blocker | ✅ | 3 source asset(s) unchanged |
| QA-AST-02 | major | ✅ | no upscaling |
| QA-TRU-05 | blocker | ✅ | unsupported effect/health statements |
| QA-TRU-05 | major | ❌ | other claim issues: slide2.headline: The colon makes it look as if the HPLC test confirms that the creatine is micronised. F-097 and F-027 only say that HPLC confirms purity (only creatine, no fillers). Micronisation comes from F-022, which is a separate product property, not an HPLC result. Suggested fix: 'HPLC provjera: samo čisti kreatin' or '*HPLC* provjera čistoće'. ('HPLC provjera: 100 % mikronizirani kreatin') |
| QA-LNG-03 | major | ❌ | proofreading: slide2.body: 'Neovisno u njemačkim laboratorijima:' → 'Neovisno provjereno u njemačkim laboratorijima:' (The sentence has no verb. 'Neovisno' has nothing to attach to, so it reads like a fragment.); slide3.body: 'Neovisno u akreditiranim njemačkim laboratorijima na sadržaj aktivne tvari' → 'Neovisno testirana u akreditiranim njemačkim laboratorijima na sadržaj aktivne tvari, teške metale i mikrobiologiju.' (The sentence has no verb. 'na sadržaj…' needs 'testirana'/'testira se' to make sense.); slide5.headline: 'Zadovoljava IFS, ISO i HACCP' → 'Zadovoljava standarde *IFS, ISO i HACCP*' (The noun is missing. You meet standards, not acronyms. The source (F-100) and the checklist on slide 6 both say 'standarde'.); slide6.items[2] vs items[4]/[5]: 'Uvršten na Cologne List® / Proizvedeno u Njemačkoj / Pogodno za vegane' → 'Uvršteno na Cologne List®' (The genders don't match inside one checklist. 'Uvršten' is masculine (kreatin) and 'Proizvedeno'/'Pogodno' are neuter.) |
| QA-LNG-03 | minor | ✅ | proofreading (minor) |
| QA-AST-03 | blocker | ✅ | The GymBeam pack (Creatine Monohydrate, 100% Pure micronised, Unflavoured) is complete and readable on all six slides. No text covers it. The pack is the unflavoured creatine monohydrate, which matches 100% Kreatin – GymBeam. |
| QA-CRE-01 | major | ✅ | rubric {'goal_fit': 4, 'brand_fit': 4, 'hook': 4, 'clarity': 4, 'readability': 4, 'coherence': 4} mean 4.0 — The numbered checks build toward a checklist on the last slide, which suits the saves goal, and the save CTA appears on the cover, the last slide and the caption. The cover question works as a hook, though 'Kreatin:' at the start is generic. Text sizes and contrast hold up at feed size. Coherence issues: (1) Slide 5's headline is about IFS/ISO/HACCP, but its body talks about Germany and vegan suitability, and 'pogodno za vegane' is not a check. (2) Slides 2–6 reuse just two identical packshots, so the middle feels repetitive. Brand fit: the closest reference is the 'BLACK FRIDAY' tile in 00_grid.jpg (heavy uppercase headline with an orange/white accent word). The colours, logo and headline style match. The biggest difference is that the feed shows the product in real gym or kitchen scenes, mostly with people, while this post uses clean studio packshots in circles. That gives it a more catalogue-like feel than the brand's casual posts. The caption tone is formal 'vi' and matches the feed. |

**Reviewer's top improvement:** Rewrite slide 5 so the headline and body support each other: 'Zadovoljava standarde *IFS, ISO i HACCP*' with the body 'Proizvedeno u Njemačkoj prema standardima sigurnosti hrane IFS, ISO i HACCP.' Keep vegan suitability only in the slide 6 checklist. Also change slide 2's headline so HPLC is linked only to purity ('HPLC provjera: samo čisti kreatin').

## P2 — Koji okus prvi?

| Check | Severity | Result | Detail |
|---|---|---|---|
| QA-FMT-01 | blocker | ✅ | 1 file(s) 1080×1350 |
| QA-FMT-03 | blocker | ✅ | caption 330 chars |
| QA-FMT-03 | major | ✅ | caption 330 chars (brand maximum 450) |
| QA-FMT-03 | major | ✅ | hook 39 chars |
| QA-FMT-04 | blocker | ✅ | 3 hashtags (platform max 5) |
| QA-FMT-04 | major | ✅ | range 2–5, missing always-tags: none |
| QA-FMT-05 | blocker | ✅ | 0 issue(s) |
| QA-TRU-01 | blocker | ✅ | 0 statement(s) without refs |
| QA-TRU-02 | blocker | ✅ | 5 refs checked |
| QA-TRU-03 | blocker | ✅ | 0 denylist hit(s) |
| QA-TRU-04 | blocker | ✅ | claim wording/placement |
| QA-LNG-01 | blocker | ✅ | 0 non-standard form(s) |
| QA-LNG-01 | minor | ✅ | 0 'prefer' form(s) |
| QA-LNG-02 | blocker | ✅ | address form vi |
| QA-BRD-02 | blocker | ✅ | 55 distinct characters, missing glyphs: [] |
| QA-BRD-04 | major | ✅ | logo on every feed slide |
| QA-AST-01 | blocker | ✅ | 1 source asset(s) unchanged |
| QA-AST-02 | major | ✅ | no upscaling |
| QA-TRU-05 | blocker | ✅ | unsupported effect/health statements |
| QA-TRU-05 | major | ✅ | other claim issues |
| QA-LNG-03 | major | ❌ | proofreading: slide1.headline + caption.cta: 'koji okus *prvi* isprobavate?' → 'Koji ćete okus prvi isprobati? (caption: „Koji ćete okus prvi isprobati? Napišite nam broj u komentarima! 👇”)' (The imperfective present 'isprobavate' sounds slightly off for a one-time future choice. Standard Croatian prefers the perfective future here. The sentence is grammatical, so this is a style point.) |
| QA-LNG-03 | minor | ✅ | proofreading (minor) |
| QA-AST-03 | blocker | ✅ | 'JUST WHEY' is easy to read on the jar inside the white card at top right, and nothing crops or covers the pack. The jar shows one flavour (a brown chocolate band). That's fine because the post covers the whole range and doesn't name the pictured flavour on its own. |
| QA-CRE-01 | major | ✅ | rubric {'goal_fit': 5, 'brand_fit': 3, 'hook': 4, 'clarity': 5, 'readability': 4, 'coherence': 5} mean 4.3 — Strong fit for a comments goal: replying with one number takes almost no effort, and the numbered 3×3 grid makes that obvious. The hierarchy is clear: headline, then subline, then grid, then CTA pill. The 'PRVI' accent word works. The subline ('8 okusa i verzija bez okusa, koja je čista sirutka') is fairly small at feed size, and there is a slightly empty band between the grid and the CTA pill. The closest reference is the 'BLACK FRIDAY' tile in 00_grid.jpg, which uses the same signature orange and bold condensed-feel caps headline with an accent word (also seen in the 'FRIDAY NAPOKON' subtitle in 02.jpg). The biggest difference is that the brand feed is almost entirely photo and video lifestyle content with the product in a real setting. This is a flat template graphic with a small cut-out pack, so it reads more like an ad card than a typical GymBeam HR post. The caption tone (emoji, 'vi' address, #gymbeamhr #gbfit) matches the feed. |

**Reviewer's top improvement:** Give the product more visual weight. Enlarge the Just Whey pack, or add a small flavour cue (pack-colour swatch or ingredient icon) to each numbered tile. The post would then feel less like a text-only template and closer to the product-led look of the feed, and it would stop the scroll better.

## P3 — Što je u jednoj mjerici?

| Check | Severity | Result | Detail |
|---|---|---|---|
| QA-FMT-01 | blocker | ✅ | reel 1080×1920 |
| QA-FMT-02 | blocker | ✅ | h264 yuv420p 30/1 audio=True 13.8s |
| QA-FMT-01 | blocker | ✅ | cover (1080, 1920) |
| QA-FMT-03 | blocker | ✅ | caption 327 chars |
| QA-FMT-03 | major | ✅ | caption 327 chars (brand maximum 450) |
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
| QA-BRD-02 | blocker | ✅ | 50 distinct characters, missing glyphs: [] |
| QA-BRD-04 | major | ✅ | reel: the hook and CTA templates carry the logo (not measured per scene) |
| QA-AST-01 | blocker | ✅ | 1 source asset(s) unchanged |
| QA-AST-02 | major | ✅ | no upscaling |
| QA-TRU-05 | blocker | ✅ | unsupported effect/health statements |
| QA-TRU-05 | major | ✅ | other claim issues |
| QA-LNG-03 | major | ✅ | proofreading |
| QA-LNG-03 | minor | ✅ | proofreading (minor) |
| QA-AST-03 | blocker | ✅ | You can read GymBeam and JUST WHEY on the pack in every scene. The pack sits whole inside the circle, with no text or graphics over it. The pack shown is Chocolate Milkshake. The copy names only Just Whey and no flavour, so this is fine. |
| QA-CRE-01 | major | ❌ | rubric {'goal_fit': 4, 'brand_fit': 3, 'hook': 3, 'clarity': 4, 'readability': 4, 'coherence': 4} mean 3.7 — Goal fit: the reel shows what you get in one scoop without mentioning price, which suits purchase interest. The CTA leads to the bio link. Hook: the question with '30 g' in orange is clear, but it is a plain question with no tension, so it is acceptable rather than strong. Clarity: in scene 3, the headline 'Tri vrste sirutke' sits over four matching chips, and the fourth is '+6 enzima'. That makes the enzymes look like a fourth kind of whey. Readability: the type is big and has strong contrast. In scene 2, the uppercase 'I' at the start of the line 'I 6,5 g BCAA' looks like a lone vertical stroke. Coherence: the black scenes lead into an orange CTA scene in a logical order. However, the same pack photo is used in all four scenes, so for a reel the visuals barely change. The 'Bez punila i zgušnjivača' fact appears only in the caption. Brand fit: the closest reference is 11.jpg, which shows an orange GymBeam shaker and products on a dark background. Its caption also ends with 'Kliknite na link u opisu profila! 🛒', the same tone as this CTA. The biggest difference is that the brand's feed is built on presenters talking to camera, with captions burned into the video in white and yellow/orange. This post is a clean graphic template with a product in a circle. The colours and orange accent match, but the format looks more like a template than this feed. That is not a fault, because the brief rules out people. |

**Reviewer's top improvement:** Rework scene 3 so the enzymes don't sit under 'Tri vrste sirutke' as a fourth chip. Either change the headline to something like 'Tri vrste sirutke + 6 enzima' and give the enzyme chip a different look, or give the enzymes their own scene. While you're at it, add a 'Bez punila i zgušnjivača' scene. Right now the reel shows the same pack shot four times and leaves out one of the strongest selling points.

Deferred checks (documented, not run in v1): QA-TRU-06 (folded into QA-TRU-05), QA-LNG-04, QA-BRD-01, QA-BRD-03, QA-AST-04.

## Run

- LLM calls: 13 · Σ API time: 572 s · API-equivalent cost estimate: $2.59
- Models: claude-opus-5-5
