# S09 — Learning loop (prototype)

| | |
|---|---|
| **Input** | Finished runs: `manifest.json` (gate decisions and edit diffs), `06_qa_report.json`, `05_posts/*/copy.json`, `caption.txt` |
| **Does** | Collects signals in code → one AI call proposes rule and prompt changes → code validates each one → a human applies the chosen ones → the next session measures the effect |
| **Output** | `learning/<session>/signals.json`, `proposals.json`, `proposals.md`, `prompts/`, `llm_responses/`; `learning/ledger.yaml` |
| **AI** | `learn.propose`: one text call per session (Opus, medium effort) |
| **Covers** | R-32 (proposal, plus a working prototype), E-4 |

---

## 1. Signals (code)

| Type | Source | Why it matters |
|---|---|---|
| `human_edit` | `04_plan.edits.diff` (Gate A), `05_posts/<P>/caption.edits.diff` (Gate B), parsed into removed/added words | Strongest signal: a mistake that reached a human. `already_flagged_by_qa: false` means the checks missed it |
| `qa_failure` | every failed check: id, severity, message, up to four details | Recurring causes |
| `reviewer_note` | the vision reviewer's top improvement and rubric notes | Judgments that code cannot make |
| `retry` | retries and which version was kept | Shows where generation is unstable |

Stub runs replay fixtures, so they are not used as signal sources unless `--include-stub` is set.

## 2. Proposal kinds

| Kind | Target | Applied by the tool |
|---|---|---|
| `denylist_pattern` | `rules/claims_denylist.yaml`: new `DN-xx` with `learned_from` | yes |
| `language_rule` | `rules/croatian_language.yaml` vocabulary (`deny` or `prefer`) | yes |
| `prompt_rule` | a "Learned rules" section in the prompt that **creates** the content | yes |
| `manual` | template, layout or code (described for a developer) | no |

Without AI (`--no-ai`), code makes only baseline proposals: a phrase a human removed at Gate B that QA did not flag becomes an exact-phrase denylist candidate (or a `prefer` language rule for a one-word replacement).

## 3. Validation (code, before a human sees the proposal)

- Every cited signal must exist.
- Patterns compile and catch every `should_match` example (taken verbatim from the evidence).
- Patterns match no `should_not_match` example.
- Patterns match nothing in the approved corpus: all slide texts and caption lines of non-blocked posts in every run, minus texts that a failed check quoted.
- A proposal is rejected as redundant when existing rules already catch all of its examples.
- Prompt rules must target a known prompt, be 10–400 characters long, contain no template syntax and not already be in the prompt.

## 4. Apply

`recipe learn apply <ID>` accepts only `validated` proposals and applies each one once.

1. **Write.** The change is written to its target file. The rules version (minor) or the prompt version (minor, S00 §7) is bumped.
2. **Verify.** The change is checked through the real engine:
   - a denylist rule: `check_truth` must report the new `DN-xx` on each example;
   - a language rule: `check_language` must suggest the new form;
   - a prompt rule: the front matter must still parse and the template must still compile.
3. **Restore on failure.** If verification fails, the file is restored and nothing is recorded.
4. **Record.** The ledger entry stores the evidence checks, so later sessions can measure the effect.

`recipe learn revalidate <SESSION>` re-runs §3 on a session's open proposals against the current rules and corpus, without an AI call. Use it after a code or rule fix. Earlier verdicts are kept in each proposal's `history`.

## 5. Measuring the effect

For every ledger entry, the report compares two shares of posts that failed its evidence checks. The first is the baseline recorded at apply time (stored in the ledger, because a resumed run overwrites its own QA report). The second comes from QA reports created after the change. Human edits per run are the second measure. They are visible in the "Human edits" table of each session.

Next step (not built, needs the brand's account): add reach, saves and comments per post from the Instagram Graph API as signals, and compare versions on a frozen set of briefs before live use (PDF, "Next version").

## 7. Sessions so far

| Session | Runs | Applied by the author | Rejected by code | Measured afterwards |
|---|---|---|---|---|
| 20261127-1426 | development run 5 | product stage (manual, D33), cover-hook prompt rule | — | reel 3.5 → 3.8 (run 6) |
| 20261127-1500 | run 6 | „Wheya“ language rule (after the brand-mask fix), stage alternating sides (manual) | the same language rule, first version: correctly, it exposed the mask bug | — |
| 20261128-1731 | final run, version 1 | test scope, no unrequested health claims in plans (from the author's Gate A edit), clitic order, comment prompt on comment-goal images | two patterns that would block approved copy | QA-TRU-05: 2/6 → 0/3 posts; reel 3.0 → 3.7, image 4.3 → 4.5 |
| 20261128-1746 | final run 1, version 2 | certification wording, alt text without colours, a reel opens on a concrete fact (applied before final run 2) | one pattern | effects of all eight earlier changes |
| 20261128-1941 | final runs 1 and 2 | applied on 2026-11-28 evening after an unattended D42 run repeated the errors: product-name inflection (-03), a fact about one variant must not read as the whole range (-04, from the author's P2 edit), the language list applied before QA in the copy and plan checks (-05, manual). The reel background rhythm (-06, manual) is covered by D42's reel changes but is not recorded as applied | three patterns | QA-TRU-05 test-scope errors 0/6 posts over two runs |

## 6. Acceptance criteria

- [x] Signals and proposals are reproducible from the run folders alone.
- [x] No proposal reaches the rules without passing validation and a human decision.
- [x] An applied change is verified through the same code QA uses, and restored if that verification fails.
- [x] Self-tests: edit parsing, every validation rule, apply round trip for all three kinds, restore on failure, before/after counting, revalidate with history.
- [x] The delivery viewer (`index.html`, section "Učenje") shows applied changes with before/after and the latest session.
