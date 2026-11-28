# Learning session 20261128-1941

Runs: `20261127-1233_gymbeam-hr`, `20261128-1701_gymbeam-hr`, `20261128-1849_gymbeam-hr` · signals: 16 human edits, 18 failed checks, 9 reviewer notes, 6 retries · AI: yes (learn.propose)

## What the signals show

Most of the problems are Croatian language issues the generator keeps repeating. These are the English-style 'anti-doping', the neuter 'Pogodno za vegane' in running copy, and undeclined or awkwardly declined product and flavour names. Human editors fixed several of them, including one form ('neovisno se testira') that QA had flagged only as a warning. Fact-scope wording that blurs which variant a fact applies to also recurs, as do reel backgrounds that jump between colours. Packshot size, empty space and the health claim in the plan already have earlier fixes.

## Failed checks across runs

| Check | Severity | Posts | Runs |
|---|---|---|---|
| QA-LNG-03 | major/minor | 8 | 3 |
| QA-CRE-01 | major | 6 | 3 |
| QA-LNG-01 | minor | 2 | 2 |
| QA-TRU-05 | major | 1 | 1 |

## Human edits at the gates

| Signal | Gate | Post | Removed → added | QA had flagged it |
|---|---|---|---|---|
| SG-13 | A_plan | plan | „HC-01“ → „—“ | **no** |
| SG-14 | A_plan | plan | „]“ → „—“ | **no** |
| SG-15 | A_plan | plan | „Creatine increases physical performance in successive bursts of short-term, high intensity exercise. The beneficial effect is obtained with a daily intake of 3 g of creatine. (For adults doing high-intensity exercise.)“ → „—“ | **no** |
| SG-16 | A_plan | plan | „}“ → „—“ | **no** |
| SG-17 | A_plan | plan | „{“ → „—“ | **no** |
| SG-18 | A_plan | plan | „caption“ → „—“ | yes |
| SG-19 | A_plan | plan | „[“ → „—“ | **no** |
| SG-29 | A_plan | plan | „F-017“ → „—“ | **no** |
| SG-30 | A_plan | plan | „Wheyja“ → „Wheya“ | **no** |
| SG-31 | B_posts | P2 | „„Koji … Just Wheya prvi?““ → „„Just Whey: koji … prvi isprobavate?““ | **no** |
| SG-32 | B_posts | P2 | „Koji … Just Wheya prvi?“ → „Just Whey: koji … prvi isprobavate?“ | **no** |
| SG-33 | B_posts | P2 | „Osam … okusa – bez … i“ → „8 … okusa, koja nema … ni“ | **no** |
| SG-34 | B_posts | P1 | „Uvršten“ → „Uvršteno“ | **no** |
| SG-35 | B_posts | P1 | „se“ → „se“ | **no** |
| SG-36 | B_posts | P1 | „Pogodno“ → „Pogodan je“ | **no** |
| SG-37 | B_posts | P3 | „Pogodno“ → „Pogodan je“ | yes |

## Proposals

### L-20261128-1941-01 · language_rule · ⛔ rejected by code

**English-style compound 'anti-doping'** — target `rules/croatian_language.yaml` · evidence SG-03, SG-21 (QA-LNG-03) · source: AI

QA flagged 'anti-doping test' in two runs. Standard Croatian uses the adjective 'antidopinški', with the prefix written closed.

- Pattern: `\banti[- ]doping\w*` → use „antidopinški (npr. antidopinški laboratorijski test)“ (prefer)
- Must catch: „anti-doping laboratorijski test“ · „anti-doping test (Cologne List)“
- Must stay allowed: „Neovisni laboratorijski antidopinški test iz 2026. proveden je na varijanti bez okusa.“ · „Uvršteno na Cologne List®.“
- Validation: would block 3 approved text(s), e.g. „3️⃣ Laboratorijski je testiran metodom HPLC i u neovisnom anti-doping testu (Cologne List)“
- Expected effect: Fewer QA-LNG-03 proofreading failures on the Cologne List / antidoping test slides, because the code check catches the form first.
- Risk: Low. It could match a quoted English brand or list name containing 'anti-doping'; Cologne List itself is not affected.

### L-20261128-1941-02 · language_rule · ⛔ rejected by code

**neuter 'Pogodno za vegane' / 'pogodnost za vegane' in running copy** — target `rules/croatian_language.yaml` · evidence SG-36, SG-37, SG-46, SG-26 (QA-LNG-03) · source: AI

In two runs, people rewrote 'Pogodno za vegane' as 'Pogodan je za vegane' because it must agree with the product (masculine). In another post, QA flagged 'pogodnost za vegane' as the wrong word: it means a perk, not suitability.

- Pattern: `\bpogod(no|nost) za vegane\b` → use „Pogodan je za vegane / prikladan za vegane“ (prefer)
- Must catch: „Pogodno za vegane jer kreatin nije životinjskog podrijetla.“ · „Pogodno za vegane – kreatin nije životinjskog podrijetla.“ · „pogodnost za vegane“
- Must stay allowed: „Pogodan je za vegane jer kreatin nije životinjskog podrijetla. 🌱“ · „Prikladan je za vegane – kreatin nije životinjskog podrijetla.“
- Validation: would block 4 approved text(s), e.g. „200 mesh · pogodno za vegane“
- Expected effect: The QA-LNG-01 code check catches the phrase, so it should stop reaching Gate B edits and the QA-LNG-03 proofreading.
- Risk: A label-style neuter use with a neuter subject (e.g. 'pakiranje') could be valid, so the tier stays prefer.

### L-20261128-1941-03 · prompt_rule · ✔ applied

**product and flavour names inflected awkwardly or left undeclined** — target `prompts/production/copy.md` · evidence SG-30, SG-31, SG-32, SG-07, SG-39 (QA-LNG-03) · source: AI

People replaced 'Koji okus Just Wheya prvi?' with 'Just Whey: koji okus prvi isprobavate?'. QA flagged 'Wheyja' and undeclined names after a noun ('serija 100% Kreatin – GymBeam', 'varijanti zelena jabuka'). Brand names don't decline well, and flavour names need a link word.

- Text: Keep brand and product names in the nominative: front them in headlines ('Just Whey: koji okus prvi isprobavate?') and write questions as full sentences with a verb. In running copy, link names with 'proizvoda' ('serija proizvoda 100% Kreatin') and link flavours with 's okusom' plus the genitive ('varijanta s okusom zelene jabuke'). Never place a nominative name directly after another noun.
- Validation: prompt exists, no template syntax, not a duplicate
- Expected effect: Fewer QA-LNG-03 failures and Gate B headline edits about product or flavour names.
- Risk: Headlines may all fall into the 'Name: question' pattern. Nouns may sometimes be used without a full verb.
- Applied 2026-11-28T21:01:05+01:00: prompts/production/copy.md rule added, version 1.11.0 → 1.12.0

### L-20261128-1941-04 · prompt_rule · ✔ applied

**variant-specific fact readable as applying to the whole range** — target `prompts/production/copy.md` · evidence SG-33, SG-01, SG-05, SG-40 (QA-CRE-01, QA-TRU-05) · source: AI

'Osam okusa i verzija bez okusa – bez sladila i aroma' could be read as saying all flavours are sweetener-free, and a person rewrote it with a relative clause. Placing facts next to each other also blurred their scope on the HPLC/creatinine slides.

- Text: When a fact applies to only one variant or one test, tie it grammatically to that variant with a relative clause ('verzija bez okusa, koja nema sladila ni aroma'). Never attach it with a dash, colon or 'i' after a list, where it could be read as covering every item.
- Validation: prompt exists, no template syntax, not a duplicate
- Expected effect: Fewer QA-TRU-05 scope issues and Gate B rewrites of variant facts.
- Risk: Sentences get slightly longer. That conflicts a little with short on-image text.
- Applied 2026-11-28T21:01:05+01:00: prompts/production/copy.md rule added, version 1.12.0 → 1.13.0

### L-20261128-1941-05 · manual · ✔ applied

**language-list hits skip plan text and prefer warnings are not fixed in retries** — target `qa/ (QA-LNG-01 runner and fix-round input)` · evidence SG-30, SG-38, SG-35, SG-42, SG-20 (QA-LNG-01) · source: AI

'Wheyja' reached Gate A in a plan title even though a language rule for it exists, so the list is not applied to plan text. QA warned about 'neovisno se testira' as a prefer form, but the copy was delivered unchanged and a person had to fix it at Gate B.

- Text: Run the QA-LNG-01 Croatian language list on plan fields (concept titles, key messages, headline drafts) before Gate A. Include every prefer-tier hit, with its 'use' form, in the fix-round instructions so the retry applies it rather than only logging a warning.
- Validation: needs a developer (template, layout or code); the tool does not apply it
- Expected effect: Known non-standard forms no longer reach human editors at Gate A or Gate B.
- Risk: Retries may rewrite a few borderline prefer hits that were acceptable.
- Applied 2026-11-28T21:01:06+01:00: qa/ (QA-LNG-01 runner and fix-round input) check_copy and the plan check run the Croatian language list (deny and prefer forms, address form) before QA, so the copy's or plan's repair round fixes them; prefer-tier QA-LNG-01 hits also go into the QA fix round (D42 follow-up, approved by the author 2026-11-28), version —

### L-20261128-1941-06 · manual · 🛠 manual (developer)

**reel backgrounds jump between colours and a scene repeats the purity packshot** — target `templates/ (reel scene layouts)` · evidence SG-27, SG-28, SG-47, SG-48 (QA-CRE-01) · source: AI

In two runs, the reviewer said the reel's backgrounds jump orange → white → black → orange, so it feels pieced together. Scene 5 repeats the AS-002 packshot with only the product name or purity message, which adds no new information.

- Text: Give reel templates one background rhythm (e.g. orange for opening and CTA, one neutral colour for all fact scenes) instead of choosing a colour per scene. Drop the product-name-only packshot scene, or replace it with a scene that carries a new fact (variants, flavours, mixing).
- Validation: needs a developer (template, layout or code); the tool does not apply it
- Expected effect: Higher QA-CRE-01 coherence scores on reels.
- Risk: A stricter colour system limits variety. Removing a scene shortens the reel.

### L-20261128-1941-07 · language_rule · ⛔ rejected by code

**prefer „Uvršteno“** — target `rules/croatian_language.yaml` · evidence SG-34 · source: code

A human replaced „Uvršten“ with „Uvršteno“ at Gate B; QA did not flag it.

- Pattern: `\bUvršten\b` → use „Uvršteno“ (prefer)
- Must catch: „Uvršten na Cologne List®“
- Validation: would block 4 approved text(s), e.g. „100% Kreatin – GymBeam uvršten je na Cologne List®.“
- Expected effect: the generator is warned before a human has to fix it again
- Risk: may be a style choice, not a language rule

## Not actionable

- SG-13, SG-14, SG-15, SG-16, SG-17, SG-18, SG-19: Removing HC-01 from the plan is already covered by L-20261128-1731-02. The other edits are leftover JSON punctuation from that same removal.
- SG-29: The F-017 one-off test was removed from the plan. The way it is presented is already covered by L-20261128-1731-01.
- SG-34: A single label-style agreement edit ('Uvršten' → 'Uvršteno') whose direction depends on context. It's too ambiguous to turn into a rule.
- SG-02: A one-off case mix-up after 'testira se'. Humans already accepted the corrected form.
- SG-39: 'na linku' → 'putem poveznice' was seen only once.
- SG-11: Spaced hyphen used instead of an en dash, seen in one post only.
- SG-04, SG-08, SG-09, SG-24, SG-44, SG-22, SG-23: Empty space, small or repeated packshots, plain hooks, alt-text colours and certification calques are already covered by L-20261127-1426-01/02, L-20261127-1500-02 and L-20261128-1746-02/03/04.
- SG-12: Comment-goal image ending on a product fact is already covered by L-20261128-1731-06.
- SG-06, SG-10, SG-25, SG-45, SG-49: Retry records only. Their causes are handled by the proposals above.

## Effect of earlier changes

| Change | Checks | Posts failing before | After |
|---|---|---|---|
| L-20261127-1426-01 packshot too small, frames leave large empty areas | QA-CRE-01 | 2/3 posts | 6/9 posts |
| L-20261127-1426-02 cover hook is plain and doesn't name the product or the reader's payoff | QA-CRE-01 | 2/3 posts | 4/6 posts |
| L-20261127-1500-01 wrong declension of 'Whey' with an added -j- | QA-LNG-03 | 3/3 posts | 5/6 posts |
| L-20261127-1500-02 same packshot in the same position on every slide or scene | QA-CRE-01 | 2/3 posts | 4/6 posts |
| L-20261128-1731-01 one-off test presented as per-batch or as part of another test | QA-TRU-05 | 2/6 posts | 0/6 posts |
| L-20261128-1731-02 authorised health claim attached to the plan without a request | — | — | — |
| L-20261128-1731-04 clitic 'se' placed after the adverb in 'neovisno se testira' | QA-LNG-03 | 6/6 posts | 5/6 posts |
| L-20261128-1731-06 comment-goal image ends on a product fact instead of the comment prompt | — | — | — |
| L-20261128-1746-02 calque-like phrasing for certifications | QA-LNG-03 | 5/6 posts | 3/3 posts |
| L-20261128-1746-03 alt text names background or text colours that don't match the render | QA-CRE-01 | 4/6 posts | 2/3 posts |
| L-20261128-1746-04 reel opening frame is a topic label instead of a concrete fact | QA-CRE-01 | 4/6 posts | 2/3 posts |
