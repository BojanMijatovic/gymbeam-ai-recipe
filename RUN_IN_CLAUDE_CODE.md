# Running the recipe when you work inside Claude Code

The recipe's AI steps call Claude Code in headless mode (`claude -p`). **Claude Code refuses to start a session from inside another Claude Code session** ("Claude Code cannot be launched inside another Claude Code session"), so if you ask Claude Code to run `recipe run …` for you, the provider stops with a clear message instead of failing halfway.

## What to do

1. Open a normal terminal (Terminal.app, iTerm, the VS Code terminal outside a Claude Code session).
2. `cd` into this repository and run the commands from [README.md](README.md#quick-start).

Claude Code can still help you **inside** its session with everything that does not call `claude -p`:

| Task | Command (safe inside Claude Code) |
|---|---|
| Inspect a run | `uv run recipe status --run runs/<run-id>` |
| Run every check offline: ruff, mypy, all tests (among them the replay of the delivered run), links, secret scan | `uv run tools/check.py` |
| Run the whole pipeline without AI (replays recorded AI responses; fetches the live pages) | `LLM_PROVIDER=stub uv run recipe run --brief inputs/gymbeam-hr/brief.yaml --auto-approve` |
| Try the web app's demo (no AI; started here, the app shows that real AI runs need a normal terminal) | `uv run recipe app`, then „Demo bez AI“ |
| Read the delivered run | `runs/20261128-2123_gymbeam-hr/` — `04_plan.md`, `06_qa_report.md`, `delivery/README.md`, `prompts/` (every prompt exactly as sent), `llm_responses/` |

## Why not bypass the guard?

The guard is set through the `CLAUDECODE` environment variable. Removing it for the child process would let the call start, but Claude Code warns that nested sessions share runtime resources and can crash active sessions. The recipe therefore keeps the guard and asks for a normal terminal.
