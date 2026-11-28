# Calibration of the AI reviewer (2026-11-28)

18 posts from every real run, rated blind by the author on the reviewer's 1–5 scale (`tools/calibrate.py`). The AI side is the reviewer's final rubric in each run's QA report.

| Criterion (human ↔ AI) | Rank correlation | Mean abs. difference | Bias (AI − human) | Within ±1 |
|---|---|---|---|---|
| Ukupno (overall ↔ rubric_mean) | 0.21 | 0.92 | +0.10 | 67% |
| Uklapanje u brend (brand_fit ↔ brand_fit) | -0.40 | 1.17 | -0.06 | 67% |
| Prvi dojam (hook ↔ hook) | 0.23 | 1.06 | -0.94 | 78% |

**Largest disagreements (overall):**

- `20261128-2105_gymbeam-hr/P1`: human 2, AI 4.00
- `20261128-2105_gymbeam-hr/P2`: human 2, AI 3.67
- `20261128-2038_gymbeam-hr/P2`: human 5, AI 3.33
- `20261127-1233_gymbeam-hr/P1`: human 5, AI 3.67
- `20261127-1233_gymbeam-hr/P2`: human 5, AI 3.83

## What it shows

- **The AI reviewer compresses its scores.** Its overall scores span 3.3–4.5 (SD 0.28); the author's span 2–5 (SD 1.08). It finds concrete problems (claims, language, layout) but does not rank posts the way a person does: overall rank correlation 0.21.
- **Brand fit is judged differently.** The rank correlation is −0.40. The author rated the dark reels and the orange flavour boards high. Several posts the reviewer gave 4–5 got a 2 from the author (the image of final run 1, the carousel of final run 2, the image of the development runs).
- **Hooks:** the reviewer scores them about one point lower than the author (bias −0.94).
- **By format:** carousels agree (author 3.83, AI 3.86). The author rates reels lower (3.17 vs 3.72) and images higher (4.33 vs 4.05).

## What follows for the recipe

- The rubric stays a major finding, not a blocker (D29). The human decides at Gate B; this measures why.
- **Next version:** give the reviewer the author's ratings as anchored examples (one per score level and format), then re-measure on new posts with the same page. Promote the change only if the rank correlation rises and no blocker is missed.
- **Limits:** one rater and 18 posts, so this is a signal, not a proof. The author's "overall" is holistic, while the AI's is the mean of six criteria.
