# Learning session 20261127-1500

Runs: `20261127-1233_gymbeam-hr` · signals: 0 human edits, 7 failed checks, 3 reviewer notes, 2 retries · AI: yes (learn.propose)

## What the signals show

One run with three posts. Two causes come back in more than one post. The first is the wrong genitive 'Just Wheyja', which appears in P2 and in P3. The second is the same packshot sitting in the same spot on every slide or scene (P1 and P2). The other language and claim issues each show up in only one post. The plain-hook complaints are already covered by an earlier rule.

## Failed checks across runs

| Check | Severity | Posts | Runs |
|---|---|---|---|
| QA-LNG-03 | major/minor | 3 | 1 |
| QA-CRE-01 | major | 2 | 1 |
| QA-TRU-05 | major | 1 | 1 |

## Human edits at the gates

None in these runs. Gate edits are the strongest signal; they come from runs with manual gates.

## Proposals

### L-20261127-1500-01 · language_rule · ✔ applied

**wrong declension of 'Whey' with an added -j-** — target `rules/croatian_language.yaml` · evidence SG-07, SG-11 (QA-LNG-03) · source: AI

Both P2 (caption hook) and P3 (the concept title) declined the product name as 'Wheyja'. The y in 'Whey' is pronounced as j, so the standard case endings are added straight on: Wheya, Wheyu, Wheyem.

- Pattern: `\bwheyj\w*` → use „Wheya / Wheyu / Wheyem (e.g. 'Just Wheya'), or 'proizvoda Just Whey'“ (prefer)
- Must catch: „Što se krije u 30 g Just Wheyja?“ · „Koji okus Just Wheyja birate?“
- Must stay allowed: „Što se krije u 30 g Just Wheya?“ · „Just Whey dolazi u više okusa.“ · „Koji okus proizvoda Just Whey birate?“
- Validation: catches its 2 example(s); 0 matches in 97 approved texts
- Expected effect: QA-LNG-03 proofreading should flag 'Wheyja' less often, because QA-LNG-01 now warns on that form in code.
- Risk: Low. Only words starting with 'wheyj' match. Whether the proper name may be declined at all is a separate question, and this rule doesn't change it.
- Earlier (2026-11-27T15:01): rejected — does not catch its own example: „Što se krije u 30 g Just Wheyja?“
- Applied 2026-11-27T15:03:26+01:00: rules/croatian_language.yaml \bwheyj\w*, version 1.0.0 → 1.1.0

### L-20261127-1500-02 · manual · ✔ applied

**same packshot in the same position on every slide or scene** — target `templates/ (carousel and reel scene layouts)` · evidence SG-04, SG-05, SG-08, SG-09 (QA-CRE-01) · source: AI

In P1 (slides 2–5) and in P2 (every reel scene), the identical pack image sat in the same place. Reviewers said the middle of the carousel feels repetitive and that nothing new happens visually in the first second.

- Text: Give the content-slide and scene templates at least two or three layout variants (packshot left or right, close-up crop of the label, no packshot on a big-number slide), and rotate them so no two neighbouring slides or scenes use the same packshot position. Let the hook or cover frame use a layout with a big number or a close-up instead of the standard packshot.
- Validation: needs a developer (template, layout or code); the tool does not apply it
- Expected effect: QA-CRE-01 coherence and hook scores should drop below the threshold less often, because the visuals change from slide to slide. This is separate from the packshot-size fix applied earlier (L-20261127-1426-01).
- Risk: Variant layouts take developer work. A crop that is too tight could cut off label text that has to stay readable.
- Applied 2026-11-27T15:06:29+01:00: templates/ (carousel and reel scene layouts) Stage alternates sides on neighbouring fact slides (logo moves opposite) and reel fact scenes; QA-FMT-05 now also fails when a product card covers the logo, version —

## Not actionable

- SG-01, SG-05: Seen in only one post (P1): the HPLC test and the separate creatinine test were blended into one sentence. QA-TRU-05 caught it and the retry fixed it. Propose a prompt rule if it happens again.
- SG-02, SG-03: One-off grammar slips in P1 (case mixing after 'testira se', clitic placement, 'anti-doping', the calque around IFS/ISO/HACCP). Each appeared in a single post. Proofreading caught them.
- SG-11: Spaced hyphen instead of an en dash as a separator: seen in only one post (P3).
- SG-04, SG-09, SG-12: The plain or generic cover hook is already covered by L-20261127-1426-02. The empty gaps between text and image are already covered by L-20261127-1426-01.
- SG-08: One-off issues in P2: bare WPC/WPI/WPH abbreviations, alt text that names the wrong background colour, and the CoA reference not saying it is on the product page.
- SG-12: One-off: the on-image button in P3 stated a product fact instead of asking people to comment.
- SG-06, SG-10: Retry records. The retries were kept, and the causes behind them are covered above.

## Effect of earlier changes

| Change | Checks | Posts failing before | After |
|---|---|---|---|
| L-20261127-1426-01 packshot too small, frames leave large empty areas | QA-CRE-01 | 2/3 posts | 2/3 posts |
| L-20261127-1426-02 cover hook is plain and doesn't name the product or the reader's payoff | QA-CRE-01 | 2/3 posts | no run yet |
