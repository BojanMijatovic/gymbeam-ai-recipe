# Learning session 20261128-1731

Runs: `20261127-1233_gymbeam-hr`, `20261128-1701_gymbeam-hr` · signals: 7 human edits, 13 failed checks, 6 reviewer notes, 4 retries · AI: yes (learn.propose)

## What the signals show

Across both runs the same few problems keep coming back. A one-off creatinine test gets worded as if it were part of per-batch or HPLC testing. The same three Croatian errors repeat: 'anti-doping', the clitic in 'Svaka serija neovisno se testira', and a spaced hyphen inside flavour names. Comment-goal images put a product fact in the bottom pill instead of the comment prompt. At Gate A a human also removed the authorised creatine health claim HC-01 from the plan, and QA did not flag it.

## Failed checks across runs

| Check | Severity | Posts | Runs |
|---|---|---|---|
| QA-LNG-03 | major/minor | 6 | 2 |
| QA-CRE-01 | major | 3 | 2 |
| QA-TRU-05 | major | 2 | 2 |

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

### L-20261128-1731-01 · prompt_rule · ✔ applied

**one-off test presented as per-batch or as part of another test** — target `prompts/production/copy.md` · evidence SG-01, SG-05, SG-20, SG-23 (QA-TRU-05) · source: AI

In both runs, the separate 2026 creatinine test on the unflavoured variant (F-017) was worded as if it were part of the HPLC test or of routine per-batch testing (F-028). Both times QA-TRU-05 failed the post as a major issue.

- Text: State each test or certificate fact only within its own scope. Never use 'i', 'također' or present-tense routine wording that suggests a one-off test (e.g. the 2026 creatinine test on the unflavoured variant) is part of per-batch testing or of another test. Name the test's year and variant when the fact gives them.
- Validation: prompt exists, no template syntax, not a duplicate
- Expected effect: QA-TRU-05 'other claim issues' failures on testing posts should become rarer, because each test is stated only within the scope its fact supports.
- Risk: Copy may get slightly longer because the year and variant have to be named.
- Applied 2026-11-28T17:33:29+01:00: prompts/production/copy.md rule added, version 1.4.0 → 1.5.0

### L-20261128-1731-02 · prompt_rule · ✔ applied

**authorised health claim attached to the plan without a request** — target `prompts/plan/generate.md` · evidence SG-13, SG-14, SG-15, SG-16, SG-17, SG-18, SG-19 · source: AI

At Gate A a human removed HC-01 (the creatine performance claim with its 3 g daily condition) from the plan, and QA had not flagged it. The other removed tokens are just JSON brackets from the same deletion.

- Text: Do not attach authorised health claims (HC-xx) to any post in the plan unless the brief explicitly asks for a health-claim post. By default, plan fact-based posts that use only product facts (F-xxx).
- Validation: prompt exists, no template syntax, not a duplicate
- Expected effect: Humans should no longer need to delete health claims at Gate A. Later posts also stay away from claim conditions that name dosage.
- Risk: If the brief does ask for a claim-led post, the planner could leave the claim out. The brief overrides this rule.
- Applied 2026-11-28T17:33:29+01:00: prompts/plan/generate.md rule added, version 1.4.0 → 1.5.0

### L-20261128-1731-03 · language_rule · ⛔ rejected by code

**English-style 'anti-doping' compound** — target `rules/croatian_language.yaml` · evidence SG-03, SG-22 (QA-LNG-03) · source: AI

Both runs wrote 'anti-doping test' on slides and in captions, and QA-LNG-03 corrected it to 'antidopinški' each time.

- Pattern: `\banti[- ]doping\w*` → use „antidopinški“ (prefer)
- Must catch: „anti-doping laboratorijski test“ · „anti-doping test“
- Must stay allowed: „Proizvod je prošao antidopinški laboratorijski test.“ · „Neovisni laboratorij proveo je antidopinško testiranje.“
- Validation: would block 2 approved text(s), e.g. „3️⃣ Laboratorijski je testiran metodom HPLC i u neovisnom anti-doping testu (Cologne List)“
- Expected effect: QA-LNG-01 catches the form in code, so these QA-LNG-03 proofreading notes should become rarer.
- Risk: Very low. It could match a quoted English brand or certificate name, if one were ever used.

### L-20261128-1731-04 · language_rule · ✔ applied

**clitic 'se' placed after the adverb in 'neovisno se testira'** — target `rules/croatian_language.yaml` · evidence SG-03, SG-22 (QA-LNG-03) · source: AI

The exact phrase 'Svaka serija neovisno se testira' appeared in both runs, and QA-LNG-03 moved the clitic each time.

- Pattern: `\b\w+\s+(neovisno|redovito|dodatno)\s+se\s+testir\w*` → use „Svaka se serija neovisno testira“ (prefer)
- Must catch: „Svaka serija neovisno se testira“
- Must stay allowed: „Svaka se serija neovisno testira.“ · „Neovisno se testira svaka serija.“
- Validation: catches its 1 example(s); 0 matches in 137 approved texts
- Expected effect: QA-LNG-03 clitic-order corrections in testing posts should become rarer.
- Risk: This covers only the adverb + 'se testira' family. Other clitic errors still depend on the reviewer.
- Applied 2026-11-28T17:33:29+01:00: rules/croatian_language.yaml \b\w+\s+(neovisno|redovito|dodatno)\s+se\s+testir\w*, version 1.1.0 → 1.2.0

### L-20261128-1731-05 · language_rule · ⛔ rejected by code

**spaced hyphen used as separator in flavour names** — target `rules/croatian_language.yaml` · evidence SG-11, SG-28 (QA-LNG-03) · source: AI

Two-part flavour names were written with a spaced hyphen ('bijela čokolada - kokos', 'limun - limeta') in captions and on images in both runs. Croatian typography uses a spaced en dash here.

- Pattern: `(?<=\w) - (?=\w)` → use „–“ (prefer)
- Must catch: „bijela čokolada - kokos“ · „limun - limeta“ · „Limun - limeta / Mango - marakuja“
- Must stay allowed: „Birajte okus: limun – limeta ili mango – marakuja.“ · „Bijela čokolada – kokos jedan je od devet okusa.“
- Validation: would block 6 approved text(s), e.g. „4. vanilija - sladoled“
- Expected effect: QA-LNG-03 typography notes about dashes should become rarer.
- Risk: It could flag a deliberate spaced hyphen elsewhere in copy, but a spaced hyphen is wrong in Croatian typography anyway.

### L-20261128-1731-06 · prompt_rule · ✔ applied

**comment-goal image ends on a product fact instead of the comment prompt** — target `prompts/production/copy.md` · evidence SG-12, SG-26 · source: AI

In both runs, the bottom button or pill on the numbered flavour grid showed a product fact. Because of that, the image itself never asked viewers to comment with a number.

- Text: For posts whose goal is comments, put the comment prompt (e.g. 'Upišite broj u komentar 👇') in the most prominent CTA element on the image, such as the bottom button or pill. Put supporting product facts in the caption or a small note.
- Validation: prompt exists, no template syntax, not a duplicate
- Expected effect: Goal-fit and coherence scores in QA-CRE-01 should rise for comment-goal posts.
- Risk: Facts moved to the caption are less visible, but none are lost.
- Applied 2026-11-28T17:33:29+01:00: prompts/production/copy.md rule added, version 1.5.0 → 1.6.0

## Not actionable

- SG-07: The 'Just Wheyja' declension is already covered by L-20261127-1500-01.
- SG-04, SG-08, SG-09, SG-29, SG-30: Repeated packshots, empty areas and plain hooks are already covered by L-20261127-1426-01/02 and L-20261127-1500-02. The mismatch in the '3 činjenice' count happened in one post only.
- SG-08, SG-21, SG-28: Alt text that does not match the image recurs, but this session is capped at 6 proposals and it ranked lower. Revisit next session (production/copy.md should write alt text from the final scene backgrounds).
- SG-22, SG-29: Bad line breaks (a leading '·', or '3' left alone at a line end) are a template text-wrapping issue. They recur, but this session is capped at 6 proposals. Revisit next session as a manual non-breaking-space/wrap fix.
- SG-02, SG-25: One-off grammar and wording issues (mixed case after 'testira se', a clunky CTA). Neither is a repeated phrase.
- SG-06, SG-10, SG-24, SG-27: Retry records carry no cause of their own. The causes are covered by the linked QA signals.

## Effect of earlier changes

| Change | Checks | Posts failing before | After |
|---|---|---|---|
| L-20261127-1426-01 packshot too small, frames leave large empty areas | QA-CRE-01 | 2/3 posts | 3/6 posts |
| L-20261127-1426-02 cover hook is plain and doesn't name the product or the reader's payoff | QA-CRE-01 | 2/3 posts | 1/3 posts |
| L-20261127-1500-01 wrong declension of 'Whey' with an added -j- | QA-LNG-03 | 3/3 posts | 3/3 posts |
| L-20261127-1500-02 same packshot in the same position on every slide or scene | QA-CRE-01 | 2/3 posts | 1/3 posts |
