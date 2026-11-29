# Five unattended real-AI runs (evidence for the PDF's "unattended runs" line)

All five ran with the real model (claude-opus-5-5 via `claude -p`): the first three as `recipe run --brief inputs/gymbeam-hr/brief.yaml --auto-approve`, the fourth from the web app's automatic mode (D58), which starts the same command, and the fifth from the app's „Nove objave iz iste analize“ (D59), which reused the delivered run's brief, research and analysis and ran the plan, the posts and QA. Nobody edited them: Gate A and Gate B passed automatically, recorded as `auto`. Gate B can pass automatically only when no QA blocker failed.

| Run | Code at | AI calls | Wall time | Cost (API equivalent) | AI reviewer's rubric mean, P1 / P2 / P3 | Blockers |
|---|---|---|---|---|---|---|
| `20261128-2038_gymbeam-hr` | `bc5e84a` (D42) | 23 | — | $4.51 | 4.0 / 3.3 / 3.7 | 0 |
| `20261128-2105_gymbeam-hr` | `83dbcf6` (D42 follow-ups, D43) | 21 | — | $4.09 | 4.0 / 3.7 / 4.0 | 0 |
| `20261129-1123_gymbeam-hr` | `820f2dd`, the code through D54 | 21 | 17 min 43 s | $4.65 | 4.0 / 4.0 / 3.8 | 0 |
| `20261129-1456_gymbeam-hr` | `323417a`, the web app (D58) | 18 | 18 min 19 s | $4.51 | 4.0 / 3.7 / 4.5 | 0 |
| `20261129-1716_gymbeam-hr` | `27cf785`, new posts from the delivered run's analysis (D59): plan, posts and QA only | 13 | 10 min 8 s | $2.59 | 4.0 / 4.3 / 3.7 | 0 |

## The run with the code through D54 (2026-11-29)

![Every slide and reel scene of the unattended run with the code through D54](20261129-1123_gymbeam-hr_pregled_objava.jpg)

It started from the brief and the live product pages and made three posts with no human step:
- 128 facts were extracted, none dropped.
- The plan chose a carousel (saves), an image (comments) and a reel (purchase interest).
- No blocker failed, and no price, promotion or health claim appeared.

What it left for a person at Gate B, as the delivered run's author did:
- **P1, a claim nuance:** slide 5 says the plant has "certifikati" (certificates) for IFS, ISO and HACCP, while the page speaks of standards. The delivered run's author wrote „prema standardima“ at Gate B.
- **P1, a line break:** „100% / Kreatin“ split across two lines. This was a code gap, not a human one: since D55 a percentage stays with the word it qualifies.
- **P3, the look:** brand fit and hook score 3, as in the delivered run. The reel never shows a scoop and repeats one packshot, and no official photo or video of a scoop exists.
- **Small language notes** on all three posts.

## The run through the web app (2026-11-29)

The author started it with one click in the web app (`uv run recipe app`, mode „Automatski“). The app ran the same `recipe run` in the background and showed each AI call as it happened:
- 153 facts were extracted, each with its verbatim quote.
- The plan chose a carousel (saves), a reel (purchase interest) and an image (comments).
- No blocker failed; P3, the image, passed with no finding (4.5).

What it left for a person at Gate B:
- **P1, a claim nuance:** the post says the pack holds only pure creatine (F-024), yet slide 4 uses two flavoured variants as proof, and those contain flavourings and sweeteners (QA-TRU-05, major).
- **P1, language:** „S oznakama IFS, ISO i HACCP.“ has no verb and calls standards „oznake“ (QA-LNG-03, major); the third run made the same kind of slip on this card („certifikati“).
- **P2, the look:** brand fit and hook 3, below the 4.0 target (QA-CRE-01, major).

## New posts from the delivered run's analysis (2026-11-29)

The author approved one real test of D59. It was started in the app, on the delivered run's delivery screen, in the mode „Automatski“:
- **Time and cost:** 10 min 8 s, 13 AI calls, $2.59 (plan 1:32; production 4:23; QA 4:13 with one retry each for P1 and P2, both scored worse and not kept), against 18 min 19 s, 18 calls and $4.51 for the full run from the app.
- **The delivered run is unchanged:** the new run folder got copies of its brief, research and analysis; its 181 tracked files equal the commit by content.
- **Same topics:** the plan picked the delivered run's three topics again (the creatine carousel on what „provjereno“ means, the Just Whey flavour image, the reel on one 30 g scoop) in new wording. The brief fixes the products, goals and formats, and the plan does not see earlier posts; new topics are the first item of the app's roadmap.

What it left for a person at Gate B:
- **P1, a claim nuance:** slide 2's colon reads as if the HPLC test confirmed micronisation, while the page says HPLC confirms purity (QA-TRU-05, major). Two body lines have no verb (QA-LNG-03, major), the kind of slip the fourth run made.
- **P2, language:** „isprobavate“ would read better as „ćete isprobati“ (QA-LNG-03, major).
- **P3, the look:** brand fit and hook 3, below the 4.0 target (QA-CRE-01, major); the reel repeats one packshot.

## Notes

- **Files here:** each run's QA report, copied unchanged, and the third run's overview image. The fourth and fifth runs' posts are in their own run folders on the author's machine.
- **Not here:** the full run folders (pages, images, renders, about 20 MB each). They stay on the author's machine; the delivered run `runs/20261128-2123_gymbeam-hr` is in the repository.
- **About the scores:** the rubric is the AI reviewer's own, from the same model family that writes the posts, and is not calibrated against people (D49).
- **Code since the first two:** it changed (D44–D55). The offline end-to-end test replays the delivered run with the current code (D51), and the third run used the code through D54. Code changed after it: D55 (the line break it found), the posts' titles (`final_title`), D56 (the AI review reads the published caption) and D57 (full-width call-to-action buttons on the flavour grid and the end slide). Of these, D55's typesetting rule and D57's buttons change what an unattended run would render; the others change naming and review only. The fourth run used the code through D58, the fifth the code through D59.
