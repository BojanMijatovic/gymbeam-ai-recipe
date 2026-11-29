# Running the app

## What is needed

| Tool | For | Install |
|---|---|---|
| uv (Python 3.12) | The recipe and the app's server | `brew install uv` |
| ffmpeg | Encoding the reel | `brew install ffmpeg` |
| Chromium for Playwright | Rendering the posts | `uv run playwright install chromium` |
| Node.js 20.9+ with pnpm (or npm) | Building the UI, once | `brew install node pnpm` |
| Claude Code, logged in | Real AI runs only; the demo does not need it | <https://claude.com/claude-code> |

## Start

```bash
uv sync
uv run playwright install chromium
uv run recipe app            # builds web/out the first time, then serves http://127.0.0.1:8000 and opens the browser
uv run recipe app --port 8001 --no-open
```

The server listens on 127.0.0.1 only. Ctrl+C stops it within about a second, also with a run page open; a run that is working goes on, and the next start adopts it.

## Real AI or the demo

- **Real AI** calls Claude Code in headless mode (`claude -p`, model `claude-opus-5-5`). Start the app from a normal terminal: Claude Code refuses to start a session inside another one, so a server started from inside Claude Code can only run the demo. The app says so in a banner, and **Postavke** shows whether this server can run real AI.
- **Demo bez AI** replays the delivered run: the stub returns its recorded AI answers and the research reads its saved pages, offline, in about a minute. Its Gate A applies the author's recorded plan edit, because the recorded drafts were written for that plan. The demo exists for GymBeam only.
- A real run takes about 18 minutes from brief to delivery (the first real run from the app: 18 min 19 s, 18 AI calls, $4.51 API-equivalent). **Nove objave iz iste analize** took 10 min 8 s when measured (13 AI calls, $2.59); with the same brief it makes the same three topics in new wording.

## A new project

1. **Projekti → Novi projekt:** the brief's questions. **Provjeri trgovinu** reads robots.txt, the shop, one product page, its schema.org Product data and its language. Save a shop that passes: the research phase reads the product facts from that data. Use the product's current address: a shop may answer a product it no longer lists with its category page, which has no product data. Saving a shop that fails asks first.
2. **Instagram evidence**, captured by a person (Instagram is never fetched): screenshots of the brand's newest posts and `posts.yaml` with their captions in `inputs/<folder>/instagram/` (format: `inputs/gymbeam-hr/instagram/posts.example.yaml`; 12 recommended, fewer than 6 gives a warning). Without it the recipe runs, but the feed findings are UNAVAILABLE.
3. **Competitors** (optional): the brief's `competitors`, with the same evidence in `inputs/<folder>/competitors/<profile>/`.
4. **Pokretanja → Napravi 3 objave:** the app checks the shop again and asks before the real run.

Four sites were checked while testing the app (2026-11-29): two shops passed all five checks; two sites answer automated clients with HTTP 403 (one of them a price comparator, not a shop). An old product address from a web search showed a shop's category page instead of the product, and the check caught it (no product data). The app reports each case; the recipe works around none.

**Keep the computer awake and on power during a real run.** On 2026-11-29 a Mac went to sleep at 1% battery in the middle of a test run, and the paused Chromium timed out when it woke.

## What a run leaves

Everything the command line writes (`runs/<id>/`, see [06_architecture.md](../06_architecture.md) §3), and three files of the app's own:

| File | Holds |
|---|---|
| `app.json` | The mode (automatic or with checks), demo or real AI, the model, and `reused_from` for new posts from an earlier analysis |
| `app.log` | The run's output, shown under „Zapis pokretanja“ |
| `app.pid` | The job's process, so a restarted server still knows the run is working |

## Developing the UI

```bash
uv run recipe app --no-open                                  # the API on :8000
cd web && pnpm install
NEXT_PUBLIC_API_BASE=http://127.0.0.1:8000 pnpm dev          # the UI on :3000, calling the API directly
pnpm build                                                   # the static export the server serves (web/out)
uv run tools/check.py                                        # every check, including the app's tests
```

A static export has no rewrites, so in development the UI calls the API by its address; the server allows that origin only for `localhost:3000`.

## Problems

| What you see | Why | What to do |
|---|---|---|
| „ugniježđena sesija“ banner | The server was started from inside Claude Code | Start `uv run recipe app` in a normal terminal |
| „Poslužitelj radi sa starijim kodom od sučelja“, or a tab that cannot load its data | The server was started before the code was updated: it serves the new UI with its old routes | Stop it (Ctrl+C in its terminal) and start `uv run recipe app` again |
| „Claude Code (`claude`) nije pronađen“ | `claude` is not on PATH | Install Claude Code and log in, or use the demo |
| The UI does not load, the API does | `web/out` was not built (no Node.js) | Install Node.js 20.9+ and pnpm, then `cd web && pnpm install && pnpm build` |
| `address already in use` | Port 8000 is taken | `uv run recipe app --port 8001` |
| „Već radi drugo pokretanje“ | One job runs at a time | Wait, or stop it with „Prekini“ |
| A real run stops in production with a screenshot timeout | The computer slept | Keep it awake and on power, then „Nastavi“ |
| The calendar file seems empty | Its three slots are on the days after the delivery, at 18:00 Croatian time (D48), not today | Look on those days; the delivery screen lists the slots |
| „Provjera trgovine“: HTTP 403 | The site refuses automated clients | Use a shop that allows the recipe; it never works around a refusal |
| „schema.org Product podaci: nema“ | The page has no product data: the address may no longer show the product (a shop can answer with its category page), or the shop does not publish the data | Open the address in a browser and use the product's current page; the recipe needs the data for the product facts |
| At the start, „Provjera trgovine nije prošla“, though Projekti passed | The shop answered the product page with an error for a moment; the message shows the status | Cancel and start again: the check runs again. If it keeps failing, the shop is refusing the recipe |
| „Projekt nema Instagram dokaza“ | No `posts.yaml` in `inputs/<folder>/instagram/` | Add the screenshots and `posts.yaml` (see „A new project“) |
| Gmail refuses the ZIP | A `.js`/`.mjs` file in the package | `tools/check.py` and `tools/package.py` refuse these; config files are `.ts`/`.json` |
