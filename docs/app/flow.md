# The flow, screen by screen

## Pokretanja: start a run

1. Pick the **project** (the brand; by default the project of the newest run), the **mode** and, for real AI, the **model**:
   - **Automatski:** one click to three posts. The gates pass on their own only when no QA blocker failed (D16).
   - **S mojim provjerama:** the run stops at the plan (Gate A) and at the finished posts (Gate B).
   - **Demo bez AI:** the delivered run replayed offline (see [running.md](running.md)); GymBeam only, and another project says so.
   - **Model:** `claude-opus-5-5` as in `recipe.yaml`, or `sonnet` for a smaller subscription plan (the CLI's `--model`).
2. **Napravi 3 objave** creates the run folder and starts `recipe run` in the background. One job runs at a time. Before a real run the app checks the project's shop again (the check of Projekti) and asks (about 18 minutes and $4.5 API-equivalent, measured), naming a failed check and missing Instagram evidence: such a run would have no product facts to cite, or go on with the feed findings UNAVAILABLE. While a run works the button waits, and it comes back when the run ends.

## A run: five steps

| Step | Screen | What happens | What the person does |
|---|---|---|---|
| Brend, Analiza | **Recept radi** (dark) | Phases tick live; counters for AI calls, API-equivalent cost and AI time. **W1:** every AI call as it happens, with an excerpt of its answer. **W2:** the brand DNA once the analysis is done | Watch; „Prekini“ stops the job and every `claude -p` it started; „Nastavi“ resumes |
| Plan | **Plan triju objava** (Gate A) | Three cards: format, goal, concept, messages with **fact chips** and reasons with **finding chips** | **W3:** hover a fact to see its verbatim quote highlighted in the saved product page. „Odobri plan“ |
| Objave | **Tri gotove objave** (Gate B) | Each post in a phone frame (carousel slides, image, reel); the checks that failed; **W4:** the AI reviewer's six scores and the feed image it compared the post with | Edit a caption („Spremi opis“), then „Odobri objave“. A blocker disables approval |
| Isporuka | **Isporuka spremna** | The covers; the delivery viewer, the ZIP, the calendar, the overview sheet; **W5:** the three new posts above the brand's profile grid, with the calendar's three slots in Croatian time; **W6:** what the author changed at the gates, as diffs; the run's AI calls in order and the brand DNA | Open or download; or **Nove objave iz iste analize** |

**Nove objave iz iste analize** starts a new run that reuses this run's brief, research and analysis and begins at the plan, without repeating about 8 minutes of research and analysis. With the same brief the plan tends to pick the same topics: the real test made the same three in new wording.

A run ID that does not exist shows „Pokretanje … ne postoji“ with a link back.

## The other tabs

- **Projekti:** every brand under `inputs/`. **Novi projekt** asks the brief's questions (brand, folder, Instagram, shop, 1–5 product pages, audience, goals, formats, what to avoid), validates them with the brief's own schema, and writes `inputs/<folder>/brief.yaml`; an existing brief is never overwritten. **Provjeri trgovinu** checks robots.txt, the product page, its schema.org Product data and its language; its result belongs to the URLs on screen (editing them clears it), and saving asks when the check failed or did not run. A shop that refuses the recipe's requests (HTTP 403) is reported, never worked around. The Instagram evidence (screenshots and `posts.yaml`) is added by a person; Instagram is never fetched (D15).
- **Konkurencija:** the newest run with competitors: the measured feeds side by side, the DIM-12 findings, how each planned post differs, and how a competitor is added (in the project's brief, with evidence a person captures). There is no competitor search; AI-suggested competitors are on the roadmap.
- **Postavke:** `recipe.yaml` and `.env`, read-only, and this server's health.
- **Dokumentacija:** these documents.

## What is stored where

| What | Where |
|---|---|
| Gate decisions (approved, edited, auto) | `runs/<id>/manifest.json` → `gates` |
| The author's plan edit | `04_plan.edits.diff`, against the AI's plan |
| A caption edit | `05_posts/P<n>/caption.edits.diff`; the AI's caption stays in `caption.ai.txt` |
| The app's mode, model, reuse | `app.json` |
| The job's output | `app.log` |
| A new project | `inputs/<folder>/brief.yaml` |

Approving after a caption edit keeps the edit as the gate's decision, so the delivery re-checks the edited caption with the code rules.
