# The web app

`uv run recipe app` opens the recipe in the browser on http://127.0.0.1:8000. It runs the same pipeline, the same human gates and the same checks as the command line, and it writes the same run folders. What it adds is a way to follow and steer a run without reading a terminal, and to see the AI's work as it happens (D58, D59).

**Who it is for:** whoever makes the posts (a marketing or content person) and whoever reviews the recipe. A demo replays the delivered run offline in about a minute, so the app can be tried without Claude Code.

![The app while the recipe runs (demo): every AI call with an excerpt of its answer, and the brand DNA](app_progress.jpg)

## The tabs

| Tab | What it does |
|---|---|
| **Pokretanja** | Start a run for a project: automatic, or with the author's checks at the plan and the posts; real AI (it checks the shop and the evidence, then asks) or the demo; the model for the run. The list of runs. |
| **Projekti** | Every brand under `inputs/` with its brief variants, competitors, Instagram evidence and runs. A new project writes a new brief after the brief's own validation, with a check of whether the recipe can read the brand's shop. |
| **Konkurencija** | The competitor benchmark (D41): the brand's and each competitor's measured feeds side by side, the analysis' DIM-12 findings, how each planned post differs, and how a competitor is added; no competitor search (roadmap). |
| **Postavke** | The recipe's settings (model, effort per task, QA thresholds), read-only, and whether this server can run real AI. |
| **Dokumentacija** | These documents. |

A run opens on its own page and moves through **Brend → Analiza → Plan → Objave → Isporuka**, one main action per screen.

![Gate B in the app: the post in a phone frame, the AI reviewer's six scores and the feed image it compared the post with](app_post.jpg)

![The delivered run in the app: what the author changed at the gates, as the stored diffs](app_human_edits.jpg)

## In this folder

| Document | Answers |
|---|---|
| [running.md](running.md) | What is needed, how to start it, the demo and real AI, a new project step by step, problems and their fixes |
| [flow.md](flow.md) | Every screen and tab, step by step, and what is stored where |
| [architecture.md](architecture.md) | The technologies and their versions, the server, the UI, the API, security, tests |
| [ai.md](ai.md) | Where AI works and where code does, what the app shows of it, measured time and cost, how to make a set of posts faster |
| [roadmap.md](roadmap.md) | What comes next, with the reasons and estimates |

The plan, scope and status of the build: [15_web_app.md](../15_web_app.md). The decisions: D58 and D59 in [08_decisions.md](../08_decisions.md).
