# Architecture

```
browser (web/: Next.js static export) ──HTTP + server-sent events──▶ recipe/api (FastAPI on 127.0.0.1)
                                                                       │
   a run:      `recipe run --run <dir>` as a background job ◀──────────┤  own process group · app.log · app.pid
   the gates:  recipe/gates.py, the same functions as `recipe approve`  │
   the pages:  read from the run folder and inputs/ ◀──────────────────┘
```

The app is a thin layer over the recipe: it adds no step to the pipeline. The engine (`recipe/phases`, `providers`, `render`, `qa`) is unchanged; two small engine changes made it usable from a browser, both tested: a plan or caption edit can arrive as data instead of from `$EDITOR`, and `recipe/replay.py` shares the end-to-end test's page replay with the demo.

## Technologies

| Layer | Technology | Version |
|---|---|---|
| Server | Python | 3.12.16 |
| | FastAPI · Starlette · uvicorn | 0.165.0 · 1.10.0 · 0.55.0 |
| | pydantic (the recipe's schemas) · Markdown (the docs tab) | 2.14.4 · 3.11.4 |
| UI | Next.js (App Router, static export, Turbopack) | 16.4.6 |
| | React · TypeScript | 19.3.0 · 5.9.3 |
| | Tailwind CSS · shadcn/ui (Radix, style radix-nova) · lucide-react · sonner | 4.3.3 · 4.23.1 · 1.84.0 · 2.0.8 |
| Build | pnpm (pinned in `web/package.json`) · Node.js | 10.33.2 · 22+ (a locked dependency requires it) |
| Tests | pytest · Playwright (Chromium) | 9.2 · 1.65.2 |

## Server: `recipe/api/`

| Module | Does |
|---|---|
| `app.py` | The routes; serves `web/out` at `/` after the API; `recipe app` starts it |
| `jobs.py` | One background job at a time: `python -m recipe.cli run --run <dir>` in its own process group (cancel stops `claude -p` too); `app.pid`, so a restarted server adopts a job that still works |
| `views.py` | Run status (the step: running, gate A, gate B, done, error, stopped), the plan with facts and findings, the posts with checks and rubric; IDs and paths validated |
| `insights.py` | W1 the AI feed, W2 the brand DNA, W3 the proof, W4 the reviewer's reference image, W6 the human edits |
| `projects.py` | Projects, a new project's brief, the brand-fit check |
| `competitors.py` | The benchmark page |
| `reuse.py` | New posts from the same analysis |
| `docs.py` | `docs/app/*.md` rendered, nothing else served |

## API

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | The API version (the UI reports a server older than itself), provider, `claude` on PATH, nested session, UI built, demo available, active run |
| GET | `/api/brands` · `/api/projects` | Briefs under `inputs/`, each with its Instagram evidence · projects with evidence and runs |
| POST | `/api/projects` · `/api/projects/check` | A new project's brief · the brand-fit check (also before every real run) |
| GET / POST | `/api/runs` | List · start (brand, mode, demo, model) |
| GET | `/api/runs/{id}` · `/api/runs/{id}/events` | Status · server-sent events |
| POST | `/api/runs/{id}/cancel` · `/resume` · `/reuse` | Stop · continue · new posts from the same analysis |
| GET / POST | `/api/runs/{id}/plan` · `/gate-a` | The plan · approve it |
| GET / POST | `/api/runs/{id}/posts` · `/gate-b` | The posts, the profile grid and the calendar's slots · edit a caption or approve |
| GET | `/api/runs/{id}/insights` · `/proof/{fact}` · `/edits` | W1 and W2 · W3 · W6 |
| GET | `/api/runs/{id}/files/{path}` · `/delivery.zip` | A file inside the run folder · the delivery |
| GET | `/api/competitors` · `/api/settings` | The benchmark · settings, read-only |
| GET | `/api/documents` · `/documents/{name}` · `/document-assets/{name}` | These docs |

The OpenAPI description is at `/api/docs`.

## UI: `web/`

- **Routes:** `/` (Pokretanja), `/run/?id=` (a run), `/projects/`, `/competitors/`, `/settings/`, `/docs/?doc=`. A static export has no dynamic routes, so the run is a query parameter, read inside a Suspense boundary.
- **State:** the run page subscribes to `/api/runs/{id}/events`; a reload or a second tab sees the same state, because it lives in the run folder. The stream ends when the server stops: Python 3.12 waits for every open connection before it exits, so an open run page kept the server from stopping on Ctrl+C.
- **Look:** the brand tokens of the delivered run (#FF4100, #000000, #E9E9E9, #FFFFFF), the delivery viewer's status colours, D39 contrast (black text on orange under 48 px), the posts' own Inter font file, headlines in capitals with one orange keyword (`*word*`, as in `copy.json`), Croatian text.
- **Package rule:** no `.js` or `.mjs` file in the repository (Gmail refuses them inside a ZIP): `next.config.ts`, and Tailwind through its Turbopack loader without a PostCSS file.

## Security

Local only (127.0.0.1), and a request must name this machine (127.0.0.1 or localhost), so a page that rebinds its own domain to 127.0.0.1 is refused (DNS rebinding). Only the app's own runs change: a run started from the terminal is shown read-only, and a gate action works only at its step (409 otherwise). Real AI never starts on one click: the start screen checks the shop and the evidence, then asks. The shop check uses the recipe's User-Agent, respects robots.txt and never works around a refusal (HTTP 403). Run IDs must match the recipe's pattern and exist under `runs/`; a file is served only if it resolves inside its run folder (a null byte or a trailing newline is not found); the docs tab serves `docs/app` only. The browser never sees a secret. CORS allows `localhost:3000` for development only.

## Tests and CI

| Test | Proves |
|---|---|
| `tests/test_web_app.py` | Gate edits as data; the page replay; adoption after a restart; W6; the demo through both gates to the delivery through the API, then new posts from the same analysis with the demo's autopilot; Chromium clicking through the built UI and every tab; Ctrl+C stops a real `recipe app` with a run page open |
| `tests/test_app_tabs.py` | Projects; a new project validated and never overwritten; the brand-fit check on saved pages; each project's Instagram evidence for the start screen; the benchmark; the delivery's calendar slots; the API version; the docs and their path checks |

CI builds the UI (corepack, pnpm from `package.json`) before `tools/check.py`, which runs ruff, mypy, every test, the link check, the secret scan and the blocked-file-type check.
