# Learning session 20261128-1746

Runs: `20261127-1233_gymbeam-hr`, `20261128-1701_gymbeam-hr` · signals: 7 human edits, 12 failed checks, 6 reviewer notes, 3 retries · AI: yes (learn.propose)

## What the signals show

Across both runs the recurring issues are language and craft, not claims. The English-style compound 'anti-doping' showed up in both runs. Certifications were described in noun-heavy calques ('oznake certifikacije', 'navedeni certifikati'). Alt text named background colours that the final render did not have. Reels still opened on a plain topic-label hook even after the earlier cover-hook rule. The Gate A human edits only removed the unrequested health claim and JSON fragments around it, which an earlier session already handled.

## Failed checks across runs

| Check | Severity | Posts | Runs |
|---|---|---|---|
| QA-LNG-03 | major/minor | 5 | 2 |
| QA-CRE-01 | major | 4 | 2 |
| QA-LNG-01 | minor | 1 | 1 |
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

## Proposals

### L-20261128-1746-01 · language_rule · ⛔ rejected by code

**English-style compound 'anti-doping' instead of 'antidopinški'** — target `rules/croatian_language.yaml` · evidence SG-03, SG-21 (QA-LNG-03) · source: AI

Both runs wrote 'anti-doping' as an English compound before a noun. Standard Croatian joins the prefix and uses the adjective 'antidopinški'.

- Pattern: `\banti[- ]dop\w*` → use „antidopinški (npr. antidopinški laboratorijski test)“ (prefer)
- Must catch: „anti-doping laboratorijski test“ · „anti-doping test (Cologne List)“ · „Neovisni laboratorijski anti-doping test: 2026., varijanta bez okusa.“
- Must stay allowed: „Neovisni laboratorijski antidopinški test iz 2026. proveden je na varijanti bez okusa.“ · „antidopinški test (Cologne List)“ · „Proizvod je na popisu Cologne List®.“
- Validation: would block 2 approved text(s), e.g. „3️⃣ Laboratorijski je testiran metodom HPLC i u neovisnom anti-doping testu (Cologne List)“
- Expected effect: QA-LNG-01 catches the form in code, so QA-LNG-03 proofreading flags for it become rarer.
- Risk: Low. It could match a quoted English brand or programme name, but none appear in the facts.

### L-20261128-1746-02 · prompt_rule · ✔ applied

**calque-like phrasing for certifications** — target `prompts/production/copy.md` · evidence SG-03, SG-21 (QA-LNG-03) · source: AI

Both runs listed IFS, ISO and HACCP through awkward noun phrases ('uz oznake certifikacije', 'navedeni certifikati su'), and the proofreader flagged both.

- Text: Name certifications in a short, natural Croatian construction that stays tied to the fact, e.g. 'Proizvedeno u Njemačkoj, s oznakama IFS, ISO i HACCP.' Do not use noun-chain calques such as 'oznake certifikacije' or 'navedeni certifikati su'.
- Validation: prompt exists, no template syntax, not a duplicate
- Expected effect: Fewer QA-LNG-03 calque flags on the certification sentence, which appears in almost every creatine post.
- Risk: The generator might reword the certifications beyond what the facts state. The rule keeps the wording tied to the fact.
- Applied 2026-11-28T18:47:26+01:00: prompts/production/copy.md rule added, version 1.6.0 → 1.7.0

### L-20261128-1746-03 · prompt_rule · ✔ applied

**alt text names background or text colours that don't match the render** — target `prompts/production/copy.md` · evidence SG-08, SG-22 (QA-CRE-01) · source: AI

In both runs the alt text described colours (e.g. orange/white, 'svijetlosiva pozadina') that differed from the final slides or scenes. The text is written without knowing the rendered colours.

- Text: In alt text, describe the product, the on-image text and the layout. Do not name background or text colours unless the slide spec explicitly fixes the colour for every slide or scene.
- Validation: prompt exists, no template syntax, not a duplicate
- Expected effect: QA-CRE-01 rubric notes about alt text contradicting the image become rarer.
- Risk: Alt text becomes slightly less descriptive. Accessibility is kept because it still covers the product, the on-image text and the layout.
- Applied 2026-11-28T18:47:26+01:00: prompts/production/copy.md rule added, version 1.7.0 → 1.8.0

### L-20261128-1746-04 · prompt_rule · ✔ applied

**reel opening frame is a topic label instead of a concrete fact** — target `prompts/production/copy.md` · evidence SG-09, SG-27, SG-28 (QA-CRE-01) · source: AI

Even after the earlier cover-hook rule, reels opened on a generic question or a table-of-contents label ('KREATIN: SASTAV I OKUSI') when a strong number or fact was available.

- Text: For reels, the first scene must show on screen the single most striking supported fact or number (e.g. '30 g → 22 g', 'bez punila'), never a topic label or a generic question. Take it verbatim from the facts list.
- Validation: prompt exists, no template syntax, not a duplicate
- Expected effect: Higher hook scores in QA-CRE-01 for reels, with fewer reviewer notes asking for a stronger first frame.
- Risk: Overlaps a little with the earlier cover-hook rule. It could push the generator toward claim-like hooks, but the hook must come from an existing fact and the denylist still applies.
- Applied 2026-11-28T18:47:26+01:00: prompts/production/copy.md rule added, version 1.8.0 → 1.9.0

## Not actionable

- SG-13, SG-14, SG-15, SG-16, SG-17, SG-18, SG-19: In the Gate A edits the human removed the unrequested HC-01 health claim, and the other edits are JSON fragments from the same deletion. L-20261128-1731-02 already covers this.
- SG-01, SG-05, SG-22: A one-off test was presented as part of another test or of per-batch testing. L-20261128-1731-01 already covers this.
- SG-20: Clitic 'se' after 'neovisno'. L-20261128-1731-04 already covers it, and QA-LNG-01 now catches it.
- SG-07: The 'Wheyja' genitive is already covered by L-20261127-1500-01.
- SG-04, SG-24, SG-27: Empty frame areas, a small packshot and a repeated packshot are layout issues already covered by L-20261127-1426-01 and L-20261127-1500-02.
- SG-12: The comment-goal image ending on a product fact is already covered by L-20261128-1731-06.
- SG-02, SG-11, SG-26, SG-21: One-off proofreading issues, each in a single post: mixed case after 'testira se', a spaced hyphen used as a dash, 'pogodnost za vegane', and the filler line 'Listajte slajdove'.
- SG-08, SG-23, SG-24, SG-27: One-off craft notes, each in a single post: bare WPC/WPI/WPH abbreviations, a weak summary slide, a sub line missing from the image, and background colours jumping between reel scenes.
- SG-06, SG-10, SG-25: Retry records only, with no separate cause.

## Effect of earlier changes

| Change | Checks | Posts failing before | After |
|---|---|---|---|
| L-20261127-1426-01 packshot too small, frames leave large empty areas | QA-CRE-01 | 2/3 posts | 4/6 posts |
| L-20261127-1426-02 cover hook is plain and doesn't name the product or the reader's payoff | QA-CRE-01 | 2/3 posts | 2/3 posts |
| L-20261127-1500-01 wrong declension of 'Whey' with an added -j- | QA-LNG-03 | 3/3 posts | 2/3 posts |
| L-20261127-1500-02 same packshot in the same position on every slide or scene | QA-CRE-01 | 2/3 posts | 2/3 posts |
| L-20261128-1731-01 one-off test presented as per-batch or as part of another test | QA-TRU-05 | 2/6 posts | 0/3 posts |
| L-20261128-1731-02 authorised health claim attached to the plan without a request | — | — | — |
| L-20261128-1731-04 clitic 'se' placed after the adverb in 'neovisno se testira' | QA-LNG-03 | 6/6 posts | 2/3 posts |
| L-20261128-1731-06 comment-goal image ends on a product fact instead of the comment prompt | — | — | — |
