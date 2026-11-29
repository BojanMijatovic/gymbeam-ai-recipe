# 13 — How the recipe improved itself: six development runs and three final runs

The recipe was first built and tested on recorded (stub) responses. Then it was run six times with the real model (`claude-opus-5-5`) on live GymBeam data, without Instagram evidence. Each run's QA report and the vision reviewer's notes pointed to a concrete weakness. The fix went into code, templates, rules or prompts, was recorded as a decision (D24–D33), and the next run resumed from the earliest affected phase.

This is the learning loop from the improvement proposal, done by hand during development: **checks find the problem → a rule or template changes → a re-run shows whether it helped.**

Runs 1–6 used the same run folder (`runs/20261127-1233_gymbeam-hr`), resumed with `recipe run --run … --from <phase>`. The final runs with the author's Instagram evidence have their own folders; the third one is delivered ([below](#final-run-3-delivered-2026-11-28-evening)). Of the runs on this page, the package holds the delivered run and the competitor-benchmark run (`runs/20261128-1940_gymbeam-hr`); the others stay on the author's machine, and the unattended runs' QA reports are in [evolution/unattended_runs/](evolution/unattended_runs/).

---

## Results by run

These are the development runs of 27 November, without Instagram evidence, before the fixes they led to. ⛔ means a code check stopped that post before delivery, which is its job. The delivered run has no blocker, and neither do the other two final runs or the five unattended runs.

| Run | Resumed from | P1 (carousel) | P2 | P3 | AI calls | What the checks found → fix |
|---|---|---|---|---|---|---|
| 1 | brief | ⛔ blocked | ⛔ blocked | ⚠️ 2.8 | 21 | Grey covers (colour roles misread), every creatine image excluded (packaging icons read as claim badges), a dosing post contradicting the label, a confusing flavour reel, a cover sub-line running into the product card → **D24, D25, D26, D27** |
| 2 | analysis | ⛔ 3.2 | ⚠️ 3.3 | ✅ 4.2 | 19 | A retry added product cards over text (code check caught 5 overlaps); the retry scored worse than the original → **D28 typesetting, D29 retry policy + keep the better version**, two-column fact card |
| 3 | production | ✅ 3.8 | ✅ 3.2 | ✅ 4.3 | **9** | No blockers. The reel promised six "layers" and showed two → plan→production coverage check, product card on reel fact scenes |
| 4 | production | ✅ 3.7 | ⛔ 21.9 s | ✅ 4.3 | — | The coverage check forced six on-screen messages into a 15–18 s reel; the reviewer read "Sto" instead of "Što" (caron clipped) → **D30 line-heights for Croatian capitals, D31 ≤ 3 on-screen messages per reel** |
| 5 | plan (+ QA re-run) | ✅ 3.8 | ✅ 3.5 | ✅ 4.0 | — | One block came from a vague label criterion (fine print unreadable at feed size); same image had scored 4.3 before → precise criterion; glyphs never clipped |
| 6 | production (only D33 changed) | ✅ 3.7 | ✅ **3.8** | ✅ 4.0 | 12 | First change from the learning loop. The "small pack, empty space" note disappeared from every review, and the reel rose 3.5 → 3.8. QA-CRE-01 still fails in 2/3 posts: the hook scores 3/5 in all three. That is the validated hook rule L-02, which waits for a human decision. The reviewer also saw a fixed gap between headline and sub on reel fact scenes; they are now stacked |

✅ no blockers · ⚠️ passed with major findings · ⛔ blocked. Numbers are the vision reviewer's rubric mean (1–5; threshold 4.0).

---

## Before / after

**Carousel P1, run 1:** colour roles misread (grey cover, grey numbers), no product image (all creatine packshots excluded), a dosing topic that contradicted the label.

![Run 1 carousel](evolution/run1_p1_carousel.jpg)

**Run 2:** brand orange, real packshots, a "how every batch is tested" proof concept.

![Run 2 carousel](evolution/run2_p1_carousel.jpg)

**Run 5 (final development run):** two-column fact cards with the product, no overlaps, Croatian typography fixed.

![Run 5 carousel](evolution/run5_p1_carousel.jpg)

**Flavour post.** Run 1 used a reel where numbers and flavours were mixed ("01" labels plus flavour numbers 1–9). The reviewer scored it 2.8 and noted that "comment a number" could not work. The plan rules now give comment goals to a single image where every option is visible at once:

![Run 1 flavour reel](evolution/run1_p3_reel.jpg)

![Run 5 flavour image](evolution/run5_p3_image.jpg)

**Croatian typography.** With a 0.96 line-height, carons on capitals (Š Č Ć Ž) were clipped on the first line and collided with the line above on the next ("Just" looked like "Jųst"). After D30:

![Collision](evolution/typography_collision.jpg)

![Fixed](evolution/typography_fixed.jpg)

---

## After run 5: the first learning session

The learning loop ([S09](10_specs/S09_learning.md)) ran once on run 5's results. It made one AI call (21 s, about $0.10). The model applied the "two posts or more" rule and found two causes: the small packshot and empty space in all three posts (a manual template change), and plain cover hooks (a prompt rule, validated by code). It left the one-off issues alone. The template change became D33 and was recorded with `recipe learn apply … --done`; the ledger stores the baseline (QA-CRE-01 failing in 2/3 posts). Run 6 changed nothing else. The targeted note disappeared and the reel improved, but QA-CRE-01 still fails in 2/3 posts because every hook scores 3/5. This is the loop working as designed: one measured change, and the next limiter is already a validated proposal.

**Reel, run 5 → after D33:** empty bottom block and a small pack tile → one background colour per scene, the product as the anchor of every scene including the CTA.

![Run 5 reel](evolution/run5_p2_reel.jpg)

![After D33](evolution/learn1_p2_reel.jpg)

**Carousel, after D33** (compare with run 5 above): text on top, the product about twice as large on every slide.

![Carousel after D33](evolution/learn1_p1_carousel.jpg)

**Second session (after run 6).** It made one AI call. The effect table showed L-01 (product stage) at 2/3 → 2/3 posts failing QA-CRE-01, while the hook stays the limiter (L-02 was just applied). It proposed two changes. One was a manual change: vary the stage position, because the same packshot sat in the same spot on every slide. The other was a language rule for the wrong genitive „Just Wheyja“ (should be „Wheya“), seen in two posts. **Code rejected the language rule, and the rejection was correct.** The pattern could not catch its own example, because the brand-term mask also hid inflected forms („Just Whey" inside „Just Wheyja"). So the language checks had been blind to declension errors in product names. After the mask was fixed to match whole words only (no change in rule hits across 490 approved texts), `recipe learn revalidate` re-checked the proposal without a new AI call: it catches both examples and matches nothing in 97 approved texts. Both proposals were then applied: the language rule (`croatian_language` 1.1.0), and the stage alternating sides on neighbouring slides and scenes (recorded with `--done`). While building the alternation, a contact sheet showed the stage covering the logo, which no check had caught. QA-FMT-05 now checks logo against product card.

---

## Final run 1 (2026-11-28): learning in the loop

`runs/20261128-1701_gymbeam-hr` is the first run with the author's Instagram evidence (15 posts from 18–28 Nov, D35). The author made both gate decisions. It is kept as history; the delivered run is final run 3.

| Step | What happened |
|---|---|
| Plan, first version | The 16 screenshots outvoted the brand's own colours. The brand colour came out as #B7482E, and ink as Instagram's dark-mode panel colour. This was caught in review before Gate A. Fix: D36 (colours come from the brand's files and CSS only), then a restart from Phase 2. The new plan uses #FF4100. |
| Gate A, author's edit | The plan put the EU creatine claim HC-01 into the reel caption. Its Croatian wording is not verified, and its condition ("3 g a day") reads like a dose. The author removed it (diff stored, 7 lines). |
| Gate B, version 1 | P1 4.0, but one slide extended a one-off creatinine test to every batch (QA-TRU-05, major). P2 4.3. P3 3.0: the hook promised "3 činjenice", and the screen counted 01, 1–3, 02. |
| Third learning session | Six proposals from the QA results and the author's Gate A edit. The author applied four: test scope, no unrequested health claims in plans, clitic order, and the comment prompt on comment-goal images. Code rejected two, because they would have blocked approved copy. Developer changes from the same review: one numbering per reel, the hook's count checked in code, and typesetting (D37). |
| Gate B, version 2 (approved) | P1 3.7, with the testing facts now correct. P2 **4.5**, with no failed check. P3 **3.7**. A stub run with fixtures refreshed from this run reproduces these results exactly. |
| Fourth learning session | Measured the session-3 changes: QA-TRU-05 failed in 2/6 posts before and 0/3 after. Three new proposals (certification calques, alt-text colours, the reel's opening frame) wait for the next human review. |

**Final-run reel, version 1 → version 2:**

![Final run reel, version 1](evolution/final_v1_p3_reel.jpg)

![Final run reel, version 2](evolution/final_v2_p3_reel.jpg)

## Final run 2 (2026-11-28, delivered until final run 3)

`runs/20261128-1849_gymbeam-hr` was the delivered run until final run 3. Before it, an independent review by an AI agent (a fresh Claude session given only the task and the package, not the author's conclusions) read the package cold and scored it 6/10. All eight reviews in this document were AI agents of this kind, not people: strong engineering, weak last mile. Its fixes went in first:
- language errors in on-image text count as major (D38);
- the brief's inspirations reach the plan;
- the closing checklist and P2's sub line got template slots;
- small text on orange passes 4.5:1 (D39).

| Step | What happened |
|---|---|
| Gate A, author's edits | The plan again folded the one-off creatinine test (F-017) into the "every batch is tested" message. It also titled P2 "Koji okus Just Wheyja…", in the wrong case. The author removed F-017 from that message and corrected the title. |
| Production and QA | Carousel 4.0, image 3.8, reel 3.8. The image's sub line said "Osam okusa i verzija bez okusa – bez sladila i aroma", as if the whole range had no sweeteners; the flavours contain stevia. QA-TRU-05 flagged it as major, even after the retry. |
| Gate B, author's edits | New: the text on the images can be edited at Gate B (D40). P2's sub line now says that only the unflavoured version has no sweeteners. The headline uses the brand's own wording ("Just Whey: koji okus prvi isprobavate?"). The post was re-rendered and reviewed again: **4.0, no findings**. P1's checklist was made consistent, and two captions were corrected. |
| Fifth learning session | It learned from the P2 edit: "a fact about one variant must not read as if it covered the whole range" (validated; waits for the author). The test-scope rule held at 0/6 posts over two runs. |

**P2 before and after the author's Gate B edit:**

![P2 as the AI wrote it](evolution/final2_p2_before.jpg)

![P2 after the edit](evolution/final2_p2_after.jpg)

**Competitor benchmark.** A separate run adds one competitor's evidence (Polleo Sport) and shows D41 at work: the same statistics, DIM-12 findings, and every planned post saying how it differs. Details: [14_competitor_benchmark.md](14_competitor_benchmark.md).

## The second independent AI review and D42 (2026-11-28 evening)

A second cold AI review of the whole project (a fresh Claude session), given only the code and the delivered run, scored it 6/10: "an impressive machine, average posts". Every finding was checked before acting on it. The ones that held were about the last mile, not the pipeline:

| Finding (verified) | Cause | Change (D42) |
|---|---|---|
| Captions of 1,105 / 715 / 552 characters; the brand writes 150–500 | The analysis measured the range, but the copy step never received it | The range and up to three of the brand's own captions go into the copy prompt; code rejects a longer caption; QA-FMT-03 checks it (major) |
| No product on carousel slides 2–5 | The fact-card asset was optional, so D33 was a wish | Code requires a product on every carousel fact card and varies the product views |
| The posts did not look like the brand's feed | No template could set the brand's idiom: short lines in capitals with one orange word, on photos | Headlines in capitals with one marked keyword; a photo cover from the official lifestyle photo |
| Reel 18.3 s, one packshot in five of six scenes, a scene with nothing to say | A 15–18 s target and an optional product scene | 12–15 s; a product scene must state a fact; chips for flavour names; a dark hook, distinct from an orange cover in the grid |
| The reviewer gave brand fit 4 to every post | It never saw the brand's feed | The review gets the profile grid and the inspiration posts and scores against them |
| The viewer's plan page showed the AI draft; a fixed caption kept its old finding | Pages built from the wrong files | The approved plan is shown; code checks re-run on an edited caption |

Before (the delivered run) and after (the delivered copy with keywords marked, the photo cover and product assets chosen by hand to preview the templates, re-rendered with no AI):

![Delivered posts, before D42](evolution/d42_before.jpg)

![The same posts with the D42 templates](evolution/d42_after.jpg)

**The first run with D42, unattended** (`runs/20261128-2038_gymbeam-hr`, real AI, no gates, 19 min, 23 calls). The model followed the new rules: a photo cover with a marked keyword, the product on every slide, captions of 372–465 characters. With the brand's feed in view, the reviewer scored brand fit 3–4 and named a reference image every time ("the closest reference is the BLACK FRIDAY tile"). It also found real problems:

| Post | Score | Finding | Change |
|---|---|---|---|
| Carousel | 4.0 | Five identical white cards; "anti-doping test" | Every other card on the brand colour, larger product |
| Image | 3.3 | Four options in a 3 + 1 grid, a third of the canvas empty; that run's black headline swallowed the black keyword | A 2 × 2 board for four options; the keyword colour contrasts with the headline |
| Reel | 3.7 | Black → white → white → orange; no logo on fact scenes; "22 G"; caption and reel told different stories; "Wheyju" | One dark rhythm with an orange CTA, logos, words appearing one by one, orange wipes, units in lower case, the caption repeats the reel's facts |

Two old language errors came back ("neovisno se testira", "Wheyja") although rules for them existed: the rules only reported. With the author's approval the copy and plan checks now apply the language list before QA, and two learned prompt rules went in.

**Second unattended run with all follow-ups** (`runs/20261128-2105_gymbeam-hr`, 17 min, 21 calls): carousel 4.0 with no major finding, reel 3.7, image 4.0, no blocker. It exposed two more things before the final run:
- the synthesis chose the caption range itself (500, 500, 600 characters in three runs), so code now measures it from the brand's own captions (150–450);
- the flavour-name rule had brought English variant names ('Gourmet vanilla') next to Croatian ones, so the copy now uses the shop's Croatian names.

The dry run's own copy, re-rendered with the changed templates (no AI):

![The dry run's posts with the follow-up templates](evolution/d42_dryrun_after.jpg)

## Final run 3, delivered (2026-11-28 evening)

`runs/20261128-2123_gymbeam-hr`, with every D42/D43 change and the three learning rules applied that evening. 18 AI calls (about $3.86 API-equivalent) up to Gate B; with every Gate B re-review through D57, 46 calls and about $10.20. The caption range was measured from the brand's own captions (150–450), and the analysis chose white for headlines on orange, as the brand does.

| Step | What happened |
|---|---|
| Gate A, author's edits | The plan again tied one-off 2026 lab tests (creatinine on the unflavoured variant; microbiology and heavy metals on one flavour; anti-doping on the unflavoured variant) to P1's "every batch is checked" and Cologne List messages. The author kept only the facts that say so, and set the photo cover the code would require anyway. |
| Production and QA | Carousel 3.7, image 4.0 (no findings), reel 3.5. The copy step put the creatinine test back under the HPLC headline (QA-TRU-05, major), and the reel opened on a label ("Just Whey: mjerica od 30 g"; hook 2/5). |
| Gate B, author's edits | P1: the bodies that brought the tests back were deleted, the closing headline matched its checklist, and one label style ran through the carousel. The reviewer also noticed that "pogodno za vegane" went beyond its fact, whose quote says "Kreatin nije životinjskog podrijetla". The line was taken out, and research now keeps every value within its own quote. The page does say "Pogodno za vegane" in another place; the fourth review caught that, and the claim came back with its own fact (D47). P3: the hook became the concept's question (hook 2 → 3). Each image edit was re-rendered and re-reviewed. |
| Third independent AI review | 6.5/10: a strong recipe, posts that are still templates. It found a white first frame and touching words in the reel, a 4-vs-6 mismatch on P1, "čista sirutka" on P2 next to added vitamins, and overstatements in the PDF (D45). The author approved the content fixes. Each edit and one re-render (`--rerender`) was re-reviewed. |
| Flavour colours | Each flavour tile got a colour cue (D46); re-rendered with `--rerender P2` and re-reviewed: the image went from 3.8 to **4.5, no finding**. |
| Fourth independent AI review | 7/10. It found that P1 named its checks without explaining them although the page explains each one, and that the docs claimed the page never says „Pogodno za vegane“ when it does (a search error by the assistant at Gate B). Five missed sentences became facts with `recipe add-fact`, each quote verified by code. P1's cards each got one explaining line with exact refs, and the vegan statement was corrected everywhere (D47). P1 went from 3.5 to 4.0. |
| Last refinements | Each caption opens in the brand's rhythm (P1's opening was then „Nije samo kreatin. Provjeren kreatin.“; the sixth review's round replaced it). Fact extraction now catches the explaining sentences the author had added by hand: 5 of 5 in a research-only test run (D50). |
| Fifth independent AI review (2026-11-29) | 7/10, would pass technically and stands out on engineering; posts 6/10. It found a stale PDF (71 tests) and an old ZIP; GymBeam notes and shop selectors built into the code; reviews and QA scores not labelled as AI; unattended runs that could not be checked; a weak P1 cover hook and a slide-4 grammar error. Fixes (D53): brand settings moved to the brief (the replay proves the AI input is unchanged); every review and score labelled as AI; the unattended runs' QA reports added; the repository link replaces the ZIP; an authorship line. At Gate B the author turned P1 into a buyer's checklist. The cover is „4 provjere prije kupnje kreatina“, and each card is a buyer's question answered with ✓ in the page's words. P1 now passes with no finding: 4.0, hook 3 → 4. |
| Unattended run with the code through D54 (2026-11-29) | `runs/20261129-1123_gymbeam-hr` (not committed): brief to delivery with no human step in 17 min 43 s, 21 AI calls, $4.65. Scores 4.0 / 4.0 / 3.8, no blocker, 128 facts and none dropped. Left for a person: P1 said „certifikati“ where the page says standards, and split „100% / Kreatin“ (fixed in code, D55); P3's look scored 3. QA report and posts: [unattended_runs/](evolution/unattended_runs/). |
| Sixth independent AI review (2026-11-29) | 7/10 again; it passes technically and stands out on process; posts 5.5. It found that P2's caption said „Devet okusa“ while the image says eight flavours and an unflavoured version, and that the AI review had never read the captions edited at Gate B. Since D56 it reads the published caption. That surfaced real caption issues, which the author fixed at Gate B: P1's opening line, P3's loose „Tri sirutke“ and a repeated „Jedna mjerica“. The review rounds also tightened three lines on P1's slides. After this round: P1 4.0 and P2 4.7 with no finding; P3 3.8, whose one major is its look. |
| Seventh independent AI review (2026-11-29) | 7/10; posts 5. It found that neither the README nor the PDF named the model, that the PDF's phase table had no inputs, that the e-mail implied EU-approved health claims although the posts make none, that P1's caption promised four checks and listed five lines, and that P2's call to action left a dead corner. Fixes (D57): the model named in the README, the PDF and the e-mail; inputs in the phase table; the call to action across the full width on the flavour grid and the end slide; at Gate B, P1's caption lists exactly the four checks (suitability for vegans on its own line), and card 4 reads „Proizveden je u Njemačkoj…“. The keep rule set in advance (no new finding, a score at most 0.2 lower) failed once for P1 and P2: the new findings were old text issues noticed only now, and the scores swung on unchanged visuals (P1's brand fit 4, 3, 4, 3; P2 4.67, 4.5, 4.33). The author kept the fixes and stopped re-reviewing. |
| Eighth independent AI review (2026-11-29) | Three agents read the submitted package cold, in parallel: the deliverable 7.5/10 and the posts 6, engineering 7, the docs with no blocker. Each finding was verified before a fix. Fixed: gate actions worked on any run, so one click could start real AI on a committed run (the app now changes only its own runs, at their step); the ZIP's delivered posts had no images in the app (the media ship once, in `delivery/`); D47 was missing from the log; the learning effects were stale (now 2/6 → 5/24 and 3/12 → 0/15); S06 described a waiver that does not exist; smaller items (DNS rebinding, a doubled Ctrl+C, odd paths, the run's own handle, Node 22+, stale specs). The posts' brand fit (3) and the reel's single packshot stay: the delivered run is not made again. |
| Delivered | Carousel 3.8 with two majors (a style note on card 4's headline, and the rubric below 4.0 because brand fit is 3 in this sample), image 4.3 with no finding, reel 3.8 with one major (the rubric below 4.0: brand fit and hook stay at 3 because the reel never shows a scoop and repeats one packshot, and no official photo or video of a scoop exists). Every review read the captions as they will be published (D56). No blocker. Re-reviews of unchanged visuals move the rubric by up to 0.3, so iteration stopped by decision (D57), not at a perfect score. |

![The delivered posts](evolution/final3_posts.jpg)

**Before and after the author's Gate B edits** (P1 slides 2, 3 and 6; the reel's first scene):

![As the AI made them](evolution/final3_gateb_before.jpg)

![After the author's edits](evolution/final3_gateb_after.jpg)

**Clean-room check (2026-11-28 evening).** A fresh `git clone` in an empty folder ran `uv sync` and the 62 self-tests of that evening, then a stub run. The stub replayed the recorded AI responses to delivery with the same QA results up to Gate B (3.7 / 4.0 / 3.5) and the same on-image text. Since D52, CI repeats the check from a fresh checkout on every push: `uv sync --locked`, then `tools/check.py` with 130 tests, among them the offline replay of the delivered run (D51) and the web app's demo through its API and in Chromium (D58). The submission ZIP was checked the same way, unpacked in an empty folder without git (2026-11-29).

**The web app (D58, 2026-11-29).** The recruiter's e-mail prefers an application, so the same recipe got a browser UI: `uv run recipe app` (FastAPI over the same pipeline and gates, a Next.js UI in the brand's tokens). It shows the AI's work as it happens (each call with an excerpt of its answer, the brand DNA, a fact's quote highlighted in its saved page, the reviewer's scores next to the feed image it compared with) and, on the delivery, the author's gate edits as diffs. A demo replays the delivered run offline. The first real AI run started from the app, in its automatic mode, took 18 min 19 s and 18 AI calls ($4.51) from brief to delivery: 4.0 / 3.7 / 4.5, no blocker ([unattended_runs/](evolution/unattended_runs/)). Tabs and new posts from the same analysis followed (D59): tested once with real AI on the delivered run's analysis, it took 10 min 8 s and 13 AI calls ($2.59), no blocker, and made the same three topics in new wording. The author's check of the whole flow with test shops added the safeguards: a real run is confirmed after a shop and evidence check, and the app's messages are Croatian. Plan and status: [15_web_app.md](15_web_app.md).

---

## What this showed

1. **The guardrails held, with one gap in the fact store.** No invented fact, price or unauthorised health claim reached a deliverable post. One value said more than its own quote: "pogodno za vegane" on a quote that says "Kreatin nije životinjskog podrijetla". The page supports the claim in another place, and research now keeps every value within its own quote (D44, D45). Posts with dosing advice, text over the product or an over-long reel were blocked before delivery.
2. **The AI reviewer finds what rules cannot.** Examples: an implied claim ("pure, no fillers" next to the list of flavoured variants), a gender agreement error ("kreatin… pogodno"), a clipped caron, a reel whose numbers did not match its call to action.
3. **The AI reviewer is not perfectly consistent.** The same image scored 4.3 in one run and was blocked in another, until the criterion was made precise. Hence precise criteria, never keeping a worse retry, and a human decision at Gate B.
4. **Moving work from the model to code made runs cheaper and more stable.** Scene timing, typesetting and overlap detection are now code. AI calls per production+QA round dropped from 21 to 9, and API-equivalent cost from about $4.8 to $1.8.
5. **Real evidence finds what development data cannot.** The first run with screenshots exposed a palette rule that the code had never followed (D36), and a link list that missed a post owned by a partner account (D35).
6. **A human edit is the strongest signal.** The author's one Gate A edit became a plan rule in the next learning session (L-20261128-1731-02).
7. **A human gate needs the right handle.** When Gate B could only edit captions, an error on an image could only be fixed by another production gamble. With D40 it takes the author two minutes, and the post is re-checked.
