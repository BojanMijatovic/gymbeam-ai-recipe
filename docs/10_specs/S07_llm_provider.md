# S07 — LLM provider

How every AI call is made, which model and effort each task uses, and what gets logged.

---

## 1. Interface

```python
class LLMProvider(Protocol):
    def run(self, task: TaskSpec, prompt: str, schema: type[BaseModel],
            images: list[Path] = (), run_dir: Path | None = None) -> LLMResult: ...

@dataclass
class LLMResult:
    parsed: BaseModel           # validated against `schema`
    raw_text: str
    model_resolved: str         # from the response, not from the request
    usage: Usage                # input/output/cache tokens
    duration_ms: int
    duration_api_ms: int | None
    cost_usd_estimate: float | None
```

`TaskSpec` comes from the prompt's front matter (id, version, model, effort, output schema). Phases never call a provider-specific API directly.

## 2. Default provider — `claude_cli`

Runs Claude Code headless with the author's subscription login. **No API key.**

```bash
claude -p \
  --output-format json \
  --model claude-opus-5-5 \
  --effort <low|medium|high> \
  --system-prompt "<recipe system prompt for this task>" \
  --json-schema '<JSON Schema of the output model>' \
  --tools "" \
  --strict-mcp-config \
  --no-session-persistence
# prompt body is sent on stdin (no argument-length limits)
```

Vision tasks (images on disk) additionally:

```bash
  --tools Read --allowedTools Read \
  --add-dir <run_dir> --permission-mode dontAsk
# prompt lists absolute image paths and instructs the model to Read them
```

| Rule | Why |
|---|---|
| Never `--bare` | Bare mode reads only `ANTHROPIC_API_KEY`/`apiKeyHelper`; it ignores the subscription login ([../03_tech_stack.md](../03_tech_stack.md)) |
| Always `--system-prompt` + `--tools ""` + `--strict-mcp-config` | Cuts per-call overhead from **22,820 → ~834 tokens** (measured 2026-11-27) and removes Claude Code's default prompt and MCP servers. It does **not** by itself remove a user's settings/hooks or user-level `CLAUDE.md` — see spike item (d) |
| Subprocess working directory = the run folder | The model cannot see repo files such as `.env`; `--add-dir` only for the run folder |
| Always pin `--model` | The CLI default changes between versions (v2.1.63 defaulted to `claude-opus-4-6`) |
| Read `modelUsage` keys for `model_resolved` | Record what actually ran |
| `CLAUDECODE` set in the environment | Claude Code refuses nested sessions. Default: stop with a clear message ("run from a normal terminal", see `RUN_IN_CLAUDE_CODE.md`). Spike item (e) decides whether the child may run with that variable removed |
| Timeout 600 s; 2 retries on non-zero exit / `is_error` | Transient failures |
| One schema-repair attempt | If the result does not validate, resend once with the validation error |

**Spike results (2026-11-27 12:32, `spike/spike_claude_cli.py`, claude-opus-5-5):** (a) ✅ `--json-schema` output arrives in the envelope's `structured_output` field (also as JSON text in `result`), works with `--tools ""` + `--system-prompt`; (b) ✅ vision via `Read` under `--permission-mode dontAsk` read "KREATIN 3 g / čćšžđ ČĆŠŽĐ" exactly; stream-json image blocks also work (fallback); (c) ✅ stdin prompt + `--system-prompt`; (d) ✅ `--restricted` works with the subscription login and cuts overhead 834 → **577 tokens** → adopted (D23); `--setting-sources ""` changes nothing; (e) not tested by design. Note: a Terminal window opened *from* a Claude Code session inherits `CLAUDECODE`; the recipe must run in a clean environment (a normal terminal, or `env -i …`).

**To verify at build start** (spike, ≤ 45 min) — original list:
- (a) where `--json-schema` output appears in the JSON envelope, and that it works together with `--tools ""` and `--system-prompt`;
- (b) vision via `Read` on image files under `--permission-mode dontAsk`; fallback: `--input-format stream-json` with image content blocks;
- (c) prompt on stdin together with `--system-prompt`;
- (d) `--restricted` and/or `--setting-sources` still work with the subscription login, and whether user-level `CLAUDE.md` still loads (measure input tokens);
- (e) whether a child `claude -p` started with `CLAUDECODE` removed from its environment runs cleanly — only if it does is this used, and it is documented.

## 3. Fallback provider — `anthropic_api` (designed, not built)

**Status: not built in this version.** The author has no API key, so this path could not be tested; `LLM_PROVIDER=anthropic_api` stops with a clear message that points to `claude_cli`, and the README and PDF say it is not built (D17). The design below is for the next version.

For reviewers with an Anthropic API key instead of Claude Code: to be written with the official `anthropic` Python SDK, against the SDK docs at build time.

| Concern | Setting |
|---|---|
| Model | `claude-opus-5-5` (same as CLI) |
| Structured output | `output_config.format` with the task's JSON Schema (SDK `messages.parse` helper where available) |
| Effort | `output_config.effort` per task (Opus 5.5 default is `medium`, so always set it explicitly) |
| Thinking | Omit the parameter (adaptive thinking is always on for Opus 5.5) |
| Sampling | No `temperature`/`top_p` (rejected by current models) |
| Images | Base64 `image` content blocks |
| Long outputs | Streaming + final-message helper |
| Refusals | Check `stop_reason == "refusal"` before reading content; server-side fallback enabled by default (`fallbacks: "default"` with beta `server-side-fallback-2026-07-01`) |
| Errors | Typed SDK exceptions; retry 429/5xx/connection errors; never retry 400 |
| Key | `ANTHROPIC_API_KEY` from `.env`; never logged |
| Effort/model source | Same `recipe.yaml` values as the CLI path |

## 4. Models and effort per task

Default for **every** task is `claude-opus-5-5`. A cheaper model (e.g. `claude-sonnet-5-5`) can be set per task in `recipe.yaml`, but that is the author's explicit choice, not a default. `claude-fable-5-2` is not used (higher price; not needed for these tasks).

| Task | Phase | Vision | Effort (initial) | Why this effort |
|---|---|---|---|---|
| `research.extract_facts` | 2 | — | low; **medium** since D50 | Extraction with verbatim quotes; verified by code anyway. At low effort it missed the sentences that explain a fact (D50) |
| `analysis.visual` | 3 | ✅ | medium | Observations per screenshot (incl. post type and visible counts) |
| `analysis.synthesis` | 3 | — | high | Judgement across many inputs; drives everything downstream |
| `plan.generate` | 4 | — | high | Strategic choices + grounding constraints |
| `production.copy` | 5 | — | high | Croatian copy + template choice per slide/scene (D19) |
| `qa.review` | 6 | ✅ | medium | Claims, language, label legibility and rubric in one call per post (S06 §2) |

Effort values are starting points. Tuning rule: lower effort only if the QA pass rate and rubric scores do not drop on the demo run; raise it where QA keeps failing.

**Load per full run (measured):** 18–23 AI calls in each of the four unattended full runs ([unattended_runs/](../evolution/unattended_runs/)). The delivered run made 46: 2 fact extractions, 5 visual batches, 1 synthesis, 2 plan calls (one repair round), 4 copy calls (one retry) and 32 reviews, most of them re-reviews after the author's Gate B edits. There is no separate art-direction call: the copy call picks each slide's template, and code does the layout (D19). A reel of 12–15 s at 30 fps renders up to 450 frames. Reviewers on a smaller subscription can run with `--model sonnet` to use less of their plan; the README states the expected time and usage.

## 5. Cost & time reference

| Model | Input $/MTok | Output $/MTok | Source |
|---|---|---|---|
| `claude-opus-5-5` | 4.00 | 20.00 | Anthropic model table (cached 2026-11-03) |
| `claude-sonnet-5-5` | 2.00 | 10.00 | same |
| `claude-fable-5-2` | 8.00 | 40.00 | same |

On the subscription path these are **API-equivalent estimates** (`total_cost_usd`); nothing is billed per call. The run summary reports Σ estimate so the PDF can state what a run would cost on the API path.

Measured baseline (2026-11-27, trivial prompt, slim flags): ~834 input tokens per call; `opus` → `claude-opus-5-5`, `sonnet` → `claude-sonnet-5-5`, `fable` → `claude-fable-5-2`.

## 6. Variability (for R-31)

Current models do not accept sampling parameters, so outputs vary between runs. Comparable quality comes from structure, not from fixed randomness:
- schemas constrain shape,
- facts/claims constrain content,
- templates and tokens fix the visual system,
- QA checks enforce the rules,
- gates let a human choose.

**What may vary:** wording of copy, choice among valid concepts, which facts are emphasised, layout choices within templates. **What may not vary:** product/label/logo pixels, claim wording, brand colours/fonts, formats and sizes, address form.
