# What comes next

Ordered by value for the person who makes the posts. Estimates are for one developer with the current codebase.

| # | Next | Why | Estimate |
|---|---|---|---|
| 1 | **New topics from the same analysis:** the plan gets the concepts of the brand's earlier runs and must choose others | Measured once (10 min instead of 18), the reuse made the same three topics in new wording: the brief and the analysis are the same, and the plan does not see earlier posts | 2–3 hours with tests (a plan-phase change) |
| 2 | **Parallel AI calls** in production, QA and the screenshot reading | 7–9 minutes less a run; needs care with rendering and the retry rule (never keep a worse retry) | 1 day with tests |
| 3 | **Instagram evidence in the app:** upload screenshots, add each post's link and caption, write `posts.yaml` | Today a person edits files for about 25 minutes; Instagram stays unscraped (D15) | half a day |
| 4 | **An AI draft of the brief** from the shop's pages, confirmed by a person | About 10 minutes less per new brand | half a day |
| 5 | **AI-suggested competitors**, labelled as assumptions, each website checked by code | A faster start for the benchmark; the evidence is still captured by a person | half a day |
| 6 | **Competitors per project:** add them in the new-project form, choose a project's benchmark on Konkurencija | Today a competitor is added in the brief file, and the page shows the newest run with competitors | 2–3 hours |
| 7 | **Edit the plan in a form** at Gate A | Today the app approves the plan; edits go through the CLI's editor | half a day |
| 8 | **Learning in the app:** the ledger of applied changes and their measured effect (`recipe learn`) | The prototype exists in the CLI (S09) | half a day |
| 9 | **The brand's own Instagram insights** through the Graph API, with the brand's permission | Reach, saves and comments per post would turn the AI rubric into measured results | 2–3 days, needs access |
| 10 | **A hosted version** with the Anthropic API | Usable without a local setup; needs an API key, a server with Chromium and ffmpeg, storage and sign-in | 1 week |

Known and older than the app: in the CLI, `recipe approve --gate posts` after `--edit-post` replaces the gate record and drops the list of caption edits. The app avoids it; the CLI fix is small and waits for the next version.
