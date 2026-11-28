# 14 — Competitor benchmark (demonstration of D41)

The recipe can compare the brand with up to three competitors. Their evidence is captured the same way as the brand's: a human takes screenshots and links of recent posts, because Instagram is never read automatically. The analysis computes the same statistics for each account, the AI writes **DIM-12 Competition** findings, and **code requires** every planned post to cite one and say how it differs ([D41](08_decisions.md), plan rule 13).

## The demonstration run

- **Run:** `runs/20261128-1940_gymbeam-hr`, analysis and plan only. It ships in the ZIP next to the delivered run. The delivered posts come from `brief.yaml`, which has no competitors.
- **Command:** `uv run recipe run --brief inputs/gymbeam-hr/brief_benchmark.yaml --until plan`. That brief is the delivered brief plus one competitor.
- **Competitor:** Polleo Sport Hrvatska ([@polleosport.hr](https://www.instagram.com/polleosport.hr/)). Public listings describe it as the largest specialised chain of sports and healthy-nutrition stores, based in Zagreb, with stores in Zagreb, Zadar and Osijek and its own brand (1st Whey, 1st Bar, Creatine).
- **Evidence:** the author captured the profile and seven posts on 2026-11-28 ([posts.yaml](../inputs/gymbeam-hr/competitors/polleosport.hr/posts.yaml)).
  - The sample is the five newest posts (5–25 Nov) and two of the three pinned "Against Easy" campaign reels (Mar and Apr).
  - Each link was checked against its screenshot by the post time encoded in the link.
  - The captions were transcribed from the screenshots, so they are labelled ASSUMPTION.
  - The newest post (27 Nov) was captured without its link and is left out.

## What the code measured (same method for both accounts)

| Account | Posts | Reels | Median caption chars | Median emoji | Owned by a partner | Posts with 'vi' / 'ti' |
|---|---|---|---|---|---|---|
| @gymbeamhr (brand) | 15 | 10 | 230 | 4 | 3 | 9 / 1 |
| @polleosport.hr | 7 | 3 | 419 | 2 | 0 | 0 / 2 |

## Findings (DIM-12, from the run's `03_brand_analysis.md`)

- **A-024** — Polleo Sport addresses readers with the informal "ti". It writes longer captions with fewer emoji. It has a recurring "Against Easy" mindset theme: gritty, motivational training reels. GymBeam's voice is the formal "vi", led by promotions, with no recurring brand idea.
- **A-025** — Polleo Sport already posts trust and composition content: one post explains third-party testing (in English) and another breaks down its bestseller protein. GymBeam can stand out with its own verified facts in Croatian, such as batch-by-batch tests in German labs and accessible CoA documents. It should present them as a factual explainer, with no comparison to competitors.
- **A-026** — Polleo Sport's highest visible likes are on a partner giveaway with a tag-in-comments call to action (614) and a mock-news humour reel (435). A people-free product post with witty copy got 96. That shows a people-free route GymBeam could take in its own orange style. The finding also says Polleo "shows no collabs". **That part is wrong:** three of the seven posts are co-authored with partners, but Polleo owns them, and the statistic counted only partner-owned posts. The statistic is now named `partner_owned_posts`.

## How the plan used them

Every post's rationale cites a competition finding. The code check enforces it, so a plan that ignores the competitor goes into the repair round.

| Post | Concept | How it differs (from the plan) |
|---|---|---|
| P1 carousel · saves | Što zapravo znači »testirano«? | The competitor's third-party-testing post is in English and general. This one is in Croatian, in the brand's "vi" voice, and built on GymBeam's own batch-by-batch German lab facts. No comparison, no competitor named. |
| P2 reel · purchase interest | Što je u vašoj mjerici? | The competitor's reels are gritty, people-led motivation in "ti". This is a people-free product-fact reel in GymBeam orange and "vi", which adapts the witty product-hero route (A-026). |
| P3 image · comments | Kotač okusa: koji prvi isprobavate? | The competitor's top comment driver is a giveaway. This post asks for comments with a product-preference question, without a prize. |

## What this shows, and its limits

- **It changes the angle, not only the wording.** The competitor had announced 30 products on the Cologne List three days earlier. "On the Cologne List" alone no longer sets GymBeam apart; batch-by-batch German lab tests explained in Croatian do. The plan moved there.
- **Limits:**
  - one competitor and seven posts, two of them pinned and older;
  - transcribed captions;
  - likes as visible on the screenshots, not normalised by followers (73.4k vs 42.2k);
  - the partner-owned statistic that the model misread (corrected in code).
- **Next:** with the brand's Meta app, the Instagram Business Discovery API gives other business accounts' public posts with like and comment counts, so the samples can be larger and tracked over time. The Meta Ad Library API adds the ads they run in the EU. The rest of the method stays the same.
