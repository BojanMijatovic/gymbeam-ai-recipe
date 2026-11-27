# Learning session 20261127-1426

Runs: `20261127-1233_gymbeam-hr` · signals: 0 human edits, 5 failed checks, 3 reviewer notes, 1 retries · AI: yes (learn.propose)

## What the signals show

All the signals come from one run (20261127-1233_gymbeam-hr). One cause shows up in all three posts: the product packshot is a small tile and much of the frame is left empty, which pulls the creative scores down. A second cause shows up in two posts: the cover hook is plain and doesn't say what the reader gets. Everything else (claim framing, certificates attributed to the product, the clipped descender, language nits) happened in one post only and was fixed by the retry, so it doesn't justify a rule yet.

## Failed checks across runs

| Check | Severity | Posts | Runs |
|---|---|---|---|
| QA-CRE-01 | major | 2 | 1 |
| QA-LNG-03 | major/minor | 1 | 1 |
| QA-TRU-05 | major | 1 | 1 |

## Human edits at the gates

None in these runs. Gate edits are the strongest signal; they come from runs with manual gates.

## Proposals

### L-20261127-1426-01 · manual · ✔ applied

**packshot too small, frames leave large empty areas** — target `templates/ (carousel and reel scene layouts)` · evidence SG-04, SG-05, SG-07, SG-08, SG-09 (QA-CRE-01) · source: AI

Reviewers flagged a small, secondary packshot and unused space in all three posts: empty white space on P1 slides 2–5, an empty bottom colour block of about 30% on every P2 frame, and a corner-card packshot plus empty orange space on P3. This is a shared template issue, not a copy issue.

- Text: Change the carousel and reel templates so the product packshot is the main visual anchor, at least about 35–40% of the frame height, and also appears on the CTA/end frame. Remove the fixed empty colour block at the bottom and let the content area expand to fill the 9:16 / 4:5 frame, keeping the vertical spacing between headline, sub and pack tight. Add a layout check that warns when more than about 25% of the frame is a flat, unused area or when the packshot box is below a minimum size.
- Validation: needs a developer (template, layout or code); the tool does not apply it
- Expected effect: QA-CRE-01 failures should become rarer, and fewer reviewer notes should say 'make the packshot bigger' or 'empty space', because the template itself enforces a large product and full use of the frame.
- Risk: A larger packshot leaves less room for text, so long headlines may need smaller type or a wrap. Brand templates that deliberately use negative space would need an exception.
- Applied 2026-11-27T14:41:55+01:00: templates/ (carousel and reel scene layouts) D33: product stage in all templates (_stage.html.j2), no empty UI-zone block, product on the reel CTA; packshots framed by their product box, version —

### L-20261127-1426-02 · prompt_rule · ✔ applied

**cover hook is plain and doesn't name the product or the reader's payoff** — target `prompts/production/copy.md` · evidence SG-04, SG-07, SG-08 (QA-CRE-01) · source: AI

In P1 ('Kako se testira svaka serija') and P2 ('Što krije 30 g?') the hook scored 3. Reviewers said it was plain, had no tension or payoff for the reader, and didn't name the product or say what the number refers to.

- Text: Write the cover hook so that, read on its own, it names the product (or the product category) and tells the reader what they will find out or get from the post, for example 'X stvari koje trebate znati o…'. Never put an effect or health promise in the hook. Any number in the hook must say what it measures (e.g. '30 g porcija').
- Validation: prompt exists, no template syntax, not a duplicate
- Expected effect: Hook scores in QA-CRE-01 should improve, and there should be fewer 'hook is clear but plain' or 'doesn't name the product' notes.
- Risk: The generator might try to add a 'benefit' by drifting into effect claims. The denylist (DN-02/03/09) still blocks those, and the rule explicitly limits the payoff to information.
- Applied 2026-11-27T14:54:18+01:00: prompts/production/copy.md rule added, version 1.3.0 → 1.4.0

## Not actionable

- SG-01: Only one post: the 'every batch is tested' framing covered points the source didn't support, and IFS/ISO/HACCP were attributed to the product rather than to production. QA-TRU-05 caught both and the retry was kept (SG-06). If certificates are attributed to the product again, propose a copy rule.
- SG-02: One rendering defect, the clipped descender in 'vegane'. If it happens again, add headline line height / bottom padding to the template fix.
- SG-03: Two language nits in one post: the body repeated the headline, and 'Anti-Doping' was capitalised English-style. Neither has recurred yet.
- SG-06: Retry bookkeeping only. The retry was kept, so there is no separate cause to fix.

## Effect of earlier changes

No change applied yet.
