# 03 — Tech stack & tooling

What we will use, why, and what we rejected. Detailed per-component specs: [10_specs/](10_specs/).

---

## 1. Constraints

| Constraint | Consequence |
|---|---|
| **No API keys** (no Anthropic / OpenAI / Google keys), zero budget | Default path must run on tools the author already has |
| Reviewers must be able to re-run the recipe (R-19, R-26) | Every AI provider must be swappable; at least one path must work for a typical reviewer |
| Product, logo and label accuracy (R-15) | Generative imagery cannot be trusted with the product itself |
| Croatian text on visuals (č ć š ž đ) | On-image text must be rendered, not generated |
| Deadline ~2.5 days | Single language (Python), few dependencies, proven tools |

## 2. Verified local environment (2026-11-27)

| Tool | Version | Status |
|---|---|---|
| macOS (Darwin) | 25.6.0 | ✅ |
| Python | 3.14.3 (Homebrew) | ✅ — see risk: some packages may lag on 3.14 |
| Node.js | 25.2.1 | ✅ (not planned as a dependency) |
| Claude Code CLI | **2.1.332** (updated 2026-11-27 from 2.1.63) | ✅ headless `claude -p` **tested OK** in a plain terminal (on 2.1.63). Auth: claude.ai login, Max subscription. Cannot be launched from inside another Claude Code session (nested-session guard). |
| ffmpeg / ffprobe | 9.1 (Homebrew) | ✅ installed 2026-11-27 |
| git | 2.50.1 | ✅ repository with the full history of the build |
| uv | 0.13.10 (Homebrew) | ✅ installed 2026-11-27; Python 3.12.16 available to it (manages the project's pinned Python 3.12) |
| Playwright (Python) | — | ❌ not installed → added as a project dependency; `uv run playwright install chromium` (a Chromium build is already cached on the machine from another tool) |

---

## 3. The AI layer

### 3.1 Text / reasoning / vision — Claude

**Default: Claude Code headless mode (`claude -p`).** The pipeline calls the `claude` CLI as a subprocess with a prompt file and structured-output instructions. It uses the author's existing Claude subscription login → **no API key, no extra cost**.

**Fallback: Anthropic API** (`ANTHROPIC_API_KEY`) through the official Python SDK — for reviewers who have a key but not Claude Code. **Not built in this version** (D17): the author has no API key to test it. Selecting it stops with a clear message that points to `claude_cli`; the design is in [S07 §3](10_specs/S07_llm_provider.md).

Providers sit behind one interface (`LLM_PROVIDER=claude_cli | stub`; `anthropic_api` would plug in there), so prompts and phase code are identical regardless of provider.

Used for:
- Fact extraction from the product pages (code verifies every quote)
- Brand analysis (text + screenshots via vision)
- Content planning
- Croatian copywriting (captions, on-slide text), with the template for each slide or scene (D19; the layout itself is code)
- QA review (vision rubric on rendered images, language review)

Model choice: `claude-opus-5-5` for every task, effort set per task (decision D12; table in [10_specs/S07_llm_provider.md](10_specs/S07_llm_provider.md) §4). Pinned in `recipe.yaml`, resolved ID recorded in `manifest.json`.

#### Headless test result (2026-11-27)

Command: `claude -p "Reply with exactly: OK" --output-format json`

| Observation | Value | Consequence for the design |
|---|---|---|
| Result | `"result":"OK"`, `"is_error":false` | Provider works without an API key |
| Latency | `duration_ms` 1,878 · `duration_api_ms` 1,611 | Both fields go into `manifest.json` → **automatic "waiting for generation" time** (R-29) |
| Default model | `claude-opus-4-6` (from `modelUsage`) | The default depends on the CLI version → **always pin `--model`**; record the model actually used from `modelUsage` |
| Overhead | 22,820 input tokens (cache creation) for a 3-token prompt | Claude Code's default system prompt and tool definitions are sent on every call → for pure text/JSON steps replace them (`--system-prompt`, `--tools ""`, `--strict-mcp-config`); batch work per phase instead of many tiny calls |
| Cost field | `total_cost_usd` 0.14 | On a subscription this is an **API-equivalent estimate**, not a charge (it consumes plan usage). Recorded per run → the PDF can state what a run would cost on the API path |
| Session | `session_id` per call | Use `--no-session-persistence` for pipeline calls |

#### CLI options the provider will use (checked in v2.1.332 `--help`)

| Option | Use |
|---|---|
| `-p --output-format json` | Single JSON result per call |
| `--json-schema <schema>` | Structured output validated against the phase's JSON Schema (generated from pydantic models); `--print` only |
| `--model <alias\|full id>` | Pin model. Aliases in v2.1.332: `fable`, `opus`, `sonnet` (resolve to the latest of each family) — the manifest records the resolved full ID from `modelUsage` |
| `--fallback-model <m1,m2>` | Ordered fallback list when the main model is busy/unavailable |
| `--system-prompt <prompt>` | Replace Claude Code's default system prompt with the recipe's own (smaller, deterministic) |
| `--tools ""` / `--tools Read` | No tools for text steps; `Read` only for steps that must look at images |
| `--add-dir <run_dir>` + `--permission-mode dontAsk` | Limit file access to the current run folder |
| `--strict-mcp-config` | Ignore the user's MCP servers |
| `--restricted` / `--setting-sources` | **To test in the spike:** ignore user/project/local settings (incl. hooks) so a reviewer's personal setup does not change recipe calls; must still work with the subscription login. User-level `CLAUDE.md` may still load — measured in the spike |
| `--no-session-persistence` | Don't clutter session history; `--print` only |
| `--effort <low\|medium\|high\|xhigh\|max>` | Per-step reasoning effort |
| `--max-budget-usd` | Safety cap per call on the API-key path |

> ⚠️ **Do not use `--bare`** on the default path. Its help text states that in bare mode Anthropic auth is *strictly* `ANTHROPIC_API_KEY` or an `apiKeyHelper` — OAuth and keychain are never read. That breaks the subscription login this recipe relies on. Bare mode is acceptable only on the API-key path.

#### Slim-call test & model aliases (2026-11-27, v2.1.332)

Command per alias: `claude -p "Reply with exactly: OK" --output-format json --model <alias> --tools "" --strict-mcp-config --no-session-persistence --system-prompt "Follow the user's instruction exactly."`

| Alias | Resolved model | Input tokens | API-equivalent cost |
|---|---|---|---|
| `fable` | `claude-fable-5-2` | 834 | $0.0135 |
| `opus` | `claude-opus-5-5` | 834 | $0.0077 |
| `sonnet` | `claude-sonnet-5-5` | 838 | $0.0034 |

→ Slim flags reduce per-call overhead from **22,820 to ~834 tokens (−96 %)** and work with the subscription login; `--restricted` later took it to **577** (D23). Default model for the recipe: `claude-opus-5-5` (see [10_specs/S07_llm_provider.md](10_specs/S07_llm_provider.md)).

To test during build: how images reach the model for vision steps — `Read` tool on a file path vs. image content blocks via `--input-format stream-json`.

Why Claude:
- Already available to the author with no key
- Explicitly named by the task as an acceptable environment ("Claude Code") — reviewers likely have it
- Strong at structured output, long-context analysis and multilingual copy

### 3.2 Image generation — optional plugin

Claude does not produce raster images. Options evaluated:

| Option | Cost | Reproducibility | Verdict |
|---|---|---|---|
| **A. No generative images** — design rendered by code with real webshop photos | 0 € | High | **Default** — must produce good posts on its own |
| B. API image model (Gemini / OpenAI / fal.ai) for backgrounds & scenes | ~5–10 € total | Medium | Optional plugin — **deferred** (not in MVP; would ship untested without a key) |
| C. Manual: recipe exports the prompt, a human generates in a free web UI and drops the file into the run folder; pipeline resumes | 0 € | Low | Documented fallback — **deferred** |
| D. Local model (Flux / Stable Diffusion on Mac) | 0 € | Low | **Rejected** — heavy setup, slow, hard for reviewers |
| E. Higgsfield (API or MCP server) for still and **video** backgrounds | Pay per second / per image | Medium (needs an account) | **Researched 2026-11-28: first candidate for the next version** (§3.3, D34) |

Note on free tiers: public sources disagree on whether Gemini's API currently offers free image generation (claims range from ~500 images/day to "no free tier for image models", and several models were retired in 2026). **We do not depend on any free tier.**

Rule regardless of provider: **generated images never contain the product, the logo or text.** They may only provide background, texture or scene; the real product is composited on top.

### 3.3 Higgsfield: researched for the next version (2026-11-28)

Higgsfield is a generation platform for video and images. One API covers about 84 models (17 image, 67 video), among them Kling, Seedance, Wan and its own Soul and DoP. It also has product and ad presets: Marketing Studio turns a product link into a video ad, and the CLI offers presets such as `product_shot` and `lifestyle_scene`.

| Question | Finding (official pages, checked 2026-11-28) |
|---|---|
| Access | REST API with a key ID and secret (`Authorization: Key <id>:<secret>`). Requests are asynchronous: submit, then poll or receive a webhook. There is also an official MCP server (`https://mcp.higgsfield.ai/mcp`, OAuth login, no key) and a CLI (`higgsfield auth login`). |
| Cost | The API is billed separately from the web plans, from a prepaid USD balance (minimum $5). Video is priced per second (e.g. Kling 2.6 from $0.07/s) and images per image. Failed requests are free. The MCP server and the CLI spend the plan's credits. |
| Product fidelity | The docs do not promise that a product label or its text stays exact. The product presets regenerate the product from a link or an image. |
| Terms | Outputs may be used commercially and passed to clients (Terms of Use §4.4, version of 2026-10-23). The same section lets Higgsfield use inputs and outputs to train its models, except under enterprise agreements. |

**Fit with this recipe:**

- **Not in this version.** Generating the product would break D2: a supplement label and its claims must stay exact, and QA-AST-01 requires unchanged source files. A reviewer also could not repeat the run without a Higgsfield account and paid credits (R-31). And it could not be tested before the deadline.
- **Next step: generated backgrounds, including motion for the reel.** Higgsfield produces only the background layer: texture, light or an environment in the brand colours, with no product, logo, text or people (§3.2, [visual.md §7](11_rules/visual.md)). The templates composite the unmodified packshot and the typeset text on top, exactly as now. QA-AST-01 and QA-AST-04 (checked on sampled frames for video) stay in force.
- **Integration:** `IMAGE_PROVIDER=higgsfield` through the API (key ID and secret in `.env`, never committed), or the MCP server inside Claude Code (account login, no key in the repo). A cost cap per run is set in `recipe.yaml`.
- **Before use:** the brand must approve sending its assets to a third party, because of the training clause, or have an enterprise agreement.

Sources: [Higgsfield API](https://higgsfield.ai/blog/higgsfield-api) · [What is the Higgsfield API](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-the-higgsfield-api) · [Higgsfield MCP](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-higgsfield-mcp) · [Higgsfield CLI](https://higgsfield.ai/creator-hub/help-center/integrations/how-do-i-access-higgsfield-via-cli) · [API quickstart](https://docs.higgsfield.ai/docs/quickstart.md) · [Model list](https://docs.higgsfield.ai/docs/models.md) · [Terms of Use](https://higgsfield.ai/terms-of-use-agreement)

---

## 4. Rendering layer (deterministic)

| Need | Tool | Why |
|---|---|---|
| Slide/post layout | **HTML + CSS templates** (Jinja2) | Precise typography, brand tokens as CSS variables, Croatian diacritics correct, easy for the LLM to write/fill |
| HTML → PNG | **Playwright (Chromium)**, Python | Pixel-exact screenshots at 1080×1350 / 1080×1920 |
| Image ops (crop, background removal check, palette extraction) | **Pillow** | Lightweight, no ML dependency |
| Reel / video | Frames rendered from HTML/CSS animation via Playwright → **ffmpeg** (H.264, 1080×1920, 30 fps) | Same templates as stills; product stays pixel-accurate |
| Fonts | Brand font if identifiable and licensed for use; otherwise an open-licence font with full Croatian glyph coverage | To be determined in analysis (currently unknown) |

Considered and rejected for this deadline: **Remotion** (React video) — powerful, but adds a Node toolchain and licence considerations; one-language stack is faster to deliver and easier to re-run.

---

## 5. Data acquisition layer

| Source | Method | Verified accessible (2026-11-27) |
|---|---|---|
| gymbeam.hr product & category pages | HTTP fetch + HTML parsing | ✅ server-rendered, HTTP 200 |
| gymbeam.hr product images | Direct download from `/media/` | ✅ allowed in `robots.txt` |
| gymbeam.hr `robots.txt` | Respected by the scraper | ✅ `ClaudeBot` allowed; `/media/` allowed |
| Instagram (profile, posts, captions, visuals) | **Human action only:** screenshots + post URLs → `inputs/<brand>/instagram/`; Claude vision reads them in Phase 3 (analysis) | ⛔ **not fetched by the recipe** — `instagram.com/robots.txt`: `User-agent: *` → `Disallow: /`, plus a notice that automated collection requires Meta's express written permission (checked 2026-11-27) |

All fetched sources are cached into the run folder (`02_sources/`) with timestamps, so later phases and re-runs work from the snapshot.

Libraries: `httpx` (HTTP), `beautifulsoup4` + `lxml` (parsing — widely known, easy for reviewers to read), polite rate limiting, identifiable but generic User-Agent. If a site answers with a bot-protection challenge, the source is recorded as `UNAVAILABLE` — the recipe does not try to get around it; a human may save the page manually as an input instead.

> Note on the preliminary research ([04](04_brand_research.md)): Instagram figures there were gathered once, during manual desk research, by viewing ~5 public pages through an AI assistant's web reader — before the robots policy was checked. The recipe itself does not access Instagram.

---

## 6. Application layer

| Concern | Tool |
|---|---|
| CLI | `typer` |
| Schemas for every phase output | `pydantic` (JSON Schema exported for docs) |
| Config | `.env` (secrets, provider switches) · `recipe.yaml` (non-secret settings) · `inputs/<brand>/brief.yaml` (brand inputs) — see [S00 §10](10_specs/S00_conventions.md) |
| Templates | `Jinja2` |
| Packaging / env | `uv` with Python **3.12** pinned (`.python-version`) — most mature wheel coverage; the system Python 3.14 is not used |
| Tests | `pytest` for QA checks and schema validation |
| Versioning & delivery | git → public GitHub repository (D53) + a ZIP of the same commit with the e-mail |

### `.env.example` (no secrets)

```dotenv
# Text/vision provider: claude_cli (default, uses local Claude Code login) | anthropic_api (not built, D17) | stub (replays recorded responses, no AI)
LLM_PROVIDER=claude_cli
ANTHROPIC_API_KEY=
```

Image-provider settings are added only if the deferred image plugin is built.

---

## 7. Quality-assurance tooling

| Check | Approach |
|---|---|
| Instagram specs | Code: dimensions, aspect ratio, safe zones, caption length, hashtag count |
| Claim grounding | Code + LLM: each claim in copy must reference a fact ID or an authorised health claim |
| Forbidden content | Code: denylist (prices, promo dates, unauthorised health claims) |
| Croatian language | LLM review + Serbian-variant denylist (e.g. ekavian forms, Serbian-only vocabulary); optional `hunspell` `hr_HR` |
| Form of address | LLM/code check for consistent "Vi" |
| Brand colours | Code: palette distance between render and brand tokens |
| Visual quality | Claude vision rubric (1–5) on each rendered image against task criteria |
| Asset integrity | Code: source packshot/logo files are hashed and recorded in the manifest; the renderer only scales and positions them (no pixel edits); vision check confirms the label is legible and unaltered |
