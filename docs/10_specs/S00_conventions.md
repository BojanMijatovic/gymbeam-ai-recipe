# S00 — Conventions

Cross-cutting rules every phase, prompt and file follows. Phase specs (S01–S06) and the provider spec (S07) assume these.

---

## 1. Identifiers

| Prefix | Meaning | Format | Example |
|---|---|---|---|
| Run ID | One pipeline execution | `YYYYMMDD-HHMM_<brand-slug>` | `20261128-0930_gymbeam-hr` |
| `S-` | Source (fetched page, screenshot, file) | `S-###` | `S-004` |
| `F-` | Fact (product/brand fact with provenance) | `F-###` | `F-017` |
| `A-` | Analysis finding | `A-###` | `A-009` |
| `DIM-` | Analysis dimension | `DIM-##` | `DIM-02` |
| `AS-` | Downloaded or provided asset (packshot, logo) | `AS-###` | `AS-003` |
| `HC-` / `DN-` | Authorised health claim / denylist rule | `HC-##` / `DN-##` | `HC-01`, `DN-02` |
| `P` | Post | `P1`…`P3` | `P2` |
| Slide / scene | Element of a post | `P<n>-S##` | `P2-S03` |
| `QA-` | QA check | `QA-<CAT>-##` | `QA-TRU-02` |
| `T-` | Template | `T-<name>` | `T-fact_card` |

IDs are assigned by **code**, never invented by the model. The model may only *reference* IDs it was given.

## 2. Status vocabulary

| Status | Meaning | Usable in post copy? |
|---|---|---|
| `VERIFIED` | Verbatim quote found by code in a cached source, **or** a verbatim human-provided input with its source URL (e.g. a caption copied into `posts.yaml`) | Yes, if `usable_in_copy=true` |
| `ASSUMPTION` | Inferred, small sample, alt-text only, or **machine-transcribed** (e.g. counts read from screenshots by vision) | No (analysis/rationale only, labelled) |
| `UNAVAILABLE` | Source could not be accessed | No |
| `CONFLICT` | Two sources disagree | No |

`TO VERIFY` is used only in documentation and rule files (e.g. a claim wording not yet checked on EUR-Lex); anything marked `TO VERIFY` is blocked from post copy.

## 3. Files

- Encoding UTF-8, LF line endings.
- JSON: 2-space indent, **sorted keys**, stable list ordering (by ID) → meaningful diffs, stable prompt-cache prefixes.
- Every JSON output carries `"schema": "<name>"` and `"schema_version": "<semver>"`.
- Phase outputs are written to a temp file and **atomically renamed** → a crashed phase never leaves a half-written output that looks valid.
- Names: `snake_case`. A phase's **primary** output is prefixed with its number (`01_brief.json`, `04_plan.json`, `06_qa_report.md`…); shared data stores used by several phases are not (`facts.json`, `instagram_posts.json`, `brand_tokens.json`, `assets/`). Media: `slide_01.png`, `reel.mp4`, `cover.png`, `image.png`.
- Post IDs: `P1…P3` inside a run (`05_posts/P1/`); `objava_1_<format>/` in the delivery package.
- Timestamps: ISO 8601 with offset, `Europe/Zagreb` (e.g. `2026-11-28T09:30:12+01:00`).

## 4. Prompts

- One prompt per task: `prompts/<phase>/<task>.md`, with front matter:

```yaml
id: plan.generate
version: 1.0.0
phase: plan
model: claude-opus-5-5     # default; overridable in config
effort: high
output_schema: Plan        # pydantic model name
inputs: [brand_analysis, brand_tokens, facts, claims_allowlist, brief]
```

- `model` and `effort` in front matter are **defaults**; `recipe.yaml` overrides them per task, and the CLI flag `--model` overrides both for a whole run.
- Any change to a prompt's text bumps its `version`. The manifest records `id@version` for every call.
- Prompt-writing rules: [../11_rules/prompting.md](../11_rules/prompting.md).

## 5. Manifest (`runs/<id>/manifest.json`)

The single record of what happened in a run. It feeds resume logic, the QA report and the PDF (time, models, cost).

```jsonc
{
  "schema": "manifest", "schema_version": "1.0.0",
  "run_id": "20261128-0930_gymbeam-hr",
  "recipe_version": "1.0.0",
  "created_at": "…",
  "brief": "inputs/gymbeam-hr/brief.yaml",
  "settings": "recipe.yaml",
  "rules_version": "1.0.0",
  "providers": { "llm": "claude_cli", "image": "none" },
  "environment": { "claude_cli_version": "2.1.332", "python": "3.12.x", "ffmpeg": "9.1" },
  "phases": {
    "research": {
      "status": "done",               // pending | running | done | failed | stale
      "started_at": "…", "ended_at": "…",
      "inputs":  { "01_brief.json": "sha256:…" },
      "outputs": { "facts.json": "sha256:…" },
      "llm_calls": [{
        "task": "research.extract_facts", "prompt": "research.extract_facts@1.0.0",
        "model_requested": "claude-opus-5-5", "model_resolved": "claude-opus-5-5",
        "effort": "low", "attempt": 1,
        "duration_ms": 0, "duration_api_ms": 0,
        "input_tokens": 0, "output_tokens": 0, "cost_usd_estimate": 0.0
      }],
      "error": null
    }
  },
  "gates": {
    "A_plan":  { "decision": "approved", "at": "…", "edits_diff": "04_plan.edits.diff" },
    "B_posts": { "decision": null }
  },
  "human_actions": [{ "action": "instagram_screenshots", "at": "…", "files": 12 }]
}
```

Time accounting for the PDF (R-29):
- **Pipeline runs:** waiting = Σ `duration_api_ms` + render time (from manifests); human gate time is recorded per gate.
- **Building the recipe:** author-active vs AI-generation time is derived from the Claude Code session transcript timestamps ([S08 §1](S08_submission.md)); wall-clock blocks are kept in [../09_project_plan.md](../09_project_plan.md) §8.

## 6. Phase contract (applies to every phase)

1. Read inputs **only from files** in the run folder (or `inputs/`, `rules/`, `recipe.yaml`).
2. Validate inputs against their schemas; fail fast with a clear message.
3. Do the work; record every LLM call in the manifest.
4. Validate outputs against their schemas; write atomically.
5. Record input/output hashes; mark `done`.
6. *(Deferred)* If any input hash differs from the recorded one, the phase is marked `stale` automatically. **MVP:** hashes are recorded; `--from <phase>` re-runs that phase and everything downstream.

## 7. Errors

- Network/LLM transient errors: retry with backoff (limits per spec).
- Validation errors in model output: one repair attempt with the validation error fed back, then fail.
- Missing human input (e.g. screenshots): phase continues where possible, marks affected findings `UNAVAILABLE`, and lists the missing action in the report — never silently skips.

## 8. Secrets

- Only in `.env` (git-ignored). Never written to manifest, logs or run folders.
- Manifest records provider **names**, never credentials.
- Pre-submission secret scan over the repo and ZIP.

## 9. Languages

- Code, comments, docs, plan rationale: English.
- Post copy (captions, on-image text): Croatian (`hr-HR`), per [../11_rules/croatian_language.md](../11_rules/croatian_language.md).
- Concept working titles in the plan: Croatian with an English gloss.

## 10. Configuration — one place per concern

| File | Holds | Committed? |
|---|---|---|
| `.env` | Secrets and provider switches: `LLM_PROVIDER`, `IMAGE_PROVIDER`, `ANTHROPIC_API_KEY`; for the deferred image providers `HF_API_KEY_ID` + `HF_API_KEY_SECRET` (Higgsfield, D34), `GEMINI_API_KEY`, `OPENAI_API_KEY` | ❌ (only `.env.example`) |
| `recipe.yaml` | Non-secret run settings: model and effort per task, retries, QA thresholds, fetch rate limits | ✅ (defaults) |
| `inputs/<brand>/brief.yaml` | Everything brand-specific: URLs, products, goals, formats, audience, assets, Instagram evidence | ✅ (demo brand) |
| `rules/*.yaml` | Machine-readable rules: claims allow- and denylist, the Croatian language list, fact attributes | ✅ |

A new brand is a new `inputs/<brand>/` folder, with no code change, when its shop publishes schema.org product data. Shop-specific readings (a long-description selector, a manufacturer field) go into the brief's `site` settings (D53); the app's demo replays GymBeam's delivered run only.

## 11. CLI (canonical)

```bash
recipe brief --interactive --brand-slug <slug>          # Phase 1 questionnaire → inputs/<slug>/brief.yaml
recipe run --brief inputs/<slug>/brief.yaml             # new run; stops at each gate
recipe run --brief inputs/<slug>/brief.yaml --auto-approve   # unattended (reviewers/CI): gates recorded as "auto"
recipe run --run runs/<id> --from <phase>               # resume / re-run from a phase (brief|research|analysis|plan|production|qa)
recipe approve --run runs/<id> --gate plan|posts        # human gate decision
recipe status --run runs/<id>                           # phases: done / pending / failed, gate states
recipe run … --model sonnet                             # override the model for the whole run (e.g. reviewers on smaller plans)
```

Run the pipeline from a normal terminal. Claude Code refuses to start a nested session from inside another Claude Code session; see `RUN_IN_CLAUDE_CODE.md` ([S08](S08_submission.md)).

Exit codes: `0` done · `2` waiting at a gate · `3` waiting for a human input (e.g. manual image) · `1` error.
