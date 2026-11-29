# 12 — Review log (docs v1 → v1.1)

> Internal working document — not part of the submission package.
> **Date:** 2026-11-27. **Scope:** all documents in `docs/` and the root README.
> **Method:** (1) ordered self-review 00 → 11, with spot checks against live sources; (2) an independent review by a separate AI agent (a fresh Claude session) given only the task and the documents, not the author's conclusions; (3) every finding resolved below; (4) link check (0 broken links).
> **Outcome:** v1.1 frozen; further changes only via a decision-log entry (D17).

Resolution codes: **A** accepted as proposed · **M** accepted with modification · **R** rejected (with reason).

---

## 1. Self-review findings

| # | Sev. | Finding | Res. | Where fixed |
|---|---|---|---|---|
| S1 | critical | The spec planned automated Instagram fetching; `instagram.com/robots.txt` has `User-agent: *` → `Disallow: /` and requires Meta's written permission for automated collection — this contradicted our own "respect robots.txt" rule | A | D15; S01 §5, S02, 03 §5, 04, 06 |
| S2 | major | Brand settings were spread over `configs/<brand>.yaml` and `inputs/<brand>/brief.yaml` with overlapping roles | A | S00 §10 (`.env` / `recipe.yaml` / `brief.yaml` / `rules/`) |
| S3 | major | CLI commands differed between 06 and S01 | A | S00 §11 canonical; 06 §5 refers to it |
| S4 | major | No spec for the PDF, package, clean-room test or e-mail — the artefacts reviewers see first | A | S08 |
| S5 | major | No MVP/deferred split; the full spec could not be built by Sunday | A | 09 §2 |
| S6 | major | A reviewer running the recipe would be blocked by the interactive gates | A | D16 `--auto-approve` |
| S7 | minor | S03 referred to address-form markers that did not exist | A | croatian_language §4 |
| S8 | minor | 06 said screenshots are needed "before Phase 3"; S01 collects them in Phase 1 | A | 06 §8 |
| S9 | minor | `uv` and Playwright missing from the environment table | A | 03 §2, 09 §7 |
| S10 | minor | Parser library undecided ("selectolax or BeautifulSoup") | A | 03 §5: `beautifulsoup4` + `lxml` |
| S11 | minor | Brief allowed `story`, but no story templates exist | A | S01 Q8: not supported in v1 |
| S12 | minor | Unclear who assigns finding/post IDs | A | S03, S04: code assigns |
| S13 | minor | Mapping from the task's five phases to our six phases not stated | A | 06 §2 |
| S14 | minor | EUR-Lex links missing for 1924/2006 and 432/2012 | A | 05 §1 |
| S15 | minor | Use of brand assets (logo, packshots) not stated | A | D3 consequences |
| S16 | minor | QA-FMT-03 severity ambiguous | A | S06 |
| S17 | minor | A status message counted 27 QA checks; the catalog has 25 | A | Corrected: 25 (20 MVP + 5 deferred) |

## 2. Independent AI review findings

| # | Sev. | Finding (short) | Res. | Resolution |
|---|---|---|---|---|
| 1 | critical | Schedule (~22 h) does not fit; MVP still too big | M | `anthropic_api` experimental; LLM QA merged into one `qa.review` call per post; transcription merged into `analysis.visual`; 1 retry; reel checkpoint Sat 13:00 with a crossfade fallback; ≥ 3 h visual polish; M3 on Friday evening; docs frozen (D17, 09). The reel stays in scope. |
| 2 | major | Reel cannot fit claim + condition + four facts within slot limits and the reading-time rule | A | Claims go in the reel's caption only; 6 scenes ≈ 16.5 s (D18, 07, S04, S05, claims.md) |
| 3 | major | "Myth vs fact" about creatine forces unauthorised safety claims; HC-02 does not fit the 18–40 audience | A | Post 2 reframed as "Kreatin: 4 stvari koje trebate znati" with a closed statement list; HC-02 excluded (D18, 05, 07, S04 constraint 9) |
| 4 | major | Only one Just Whey packshot → flavour tiles could show the wrong label | A | Text tiles + one hero packshot unless every flavour has an official image (D18, visual.md, S05) |
| 5 | major | Instagram data from vision transcription labelled `VERIFIED` | A | Captions pasted verbatim into `posts.yaml` (`VERIFIED`); counts/visuals from vision are `ASSUMPTION` (D15, S00 §2, S01 §5, S02, S03) |
| 6 | major | Reviewer inside Claude Code is blocked by the nested-session guard; no prompt-package path; usage unstated | M | Spike item (e) tests running the child with `CLAUDECODE` removed — used only if it proves clean, because Claude Code warns that nested sessions can crash active sessions; `RUN_IN_CLAUDE_CODE.md`; expected usage + `--model sonnet` in README (S07, S08, RK12) |
| 7 | major | "Same behaviour on any machine" overstated; model could read `.env` | A | Wording softened; spike item (d) for `--restricted` / `--setting-sources`; subprocess cwd = run folder (S07 §2, 03) |
| 8 | major | Fallback providers untestable without keys | A | `anthropic_api` labelled experimental/untested; image providers deferred; keys removed from `.env.example` (03, 06, S07, D2) |
| 9 | major | Time log not credible (AI generation logged as active, waiting = 0) | A | Definitions added; author-active vs AI-generation split derived from session transcript timestamps at submission (09 §8, S00 §5, S08 §1) |
| 10 | major | Planned "own refinement" was an automated guardrail, not the author's edit | A | Primary example = real author edit at Gate A/B (stored diff); claims case as backup (05 §4, R-29, S06 §5) |
| 11 | major | Package may exceed e-mail limits; download link undefined | A | Frames deleted, screenshots as JPG, ZIP fails > 20 MB, link ready by Saturday (S01, S05, S08, RK13) |
| 12 | major | Content unsuitable for the hiring company: personal language background, test-taking framing, Instagram workaround attempts, planned bot-protection bypass | M | Language risk described generically (LLM drift); internal docs 02/07/09/12 excluded from the package instead of rewritten; workaround rows removed from 04; challenge page → `UNAVAILABLE` (S02, 03); D1 wording neutralised |
| 13 | major | EU claims gaps: general benefits (Art. 10(3)), nutrition claims, balanced-diet statement (Art. 10(2)) | A | DN-09, DN-10, required balanced-diet statement (05, claims.md, S06 QA-TRU-03/04) |
| 14 | major | Checks deferred in the MVP still referenced as active (incl. the diacritics guard) | A | BRD-02 (via `fontTools`) and AST-02 back in MVP; others marked "deferred" where referenced; R-14 evidence updated |
| 15 | minor | Contradicting run-ID format, post-folder names, output prefixes, per-brand rules file, model/effort precedence | A | S00 §1/§3/§4/§10; 06; 01; brand_voice.md |
| 16 | minor | Status labels/IDs inconsistent; dimension IDs D1–D11 collided with decisions | A | `DIM-01…11`; `AS-` added; `TO VERIFY` defined as docs-only; risks/questions reordered |
| 17 | minor | Status lines disagreed across READMEs | A | Aligned: v1.1 frozen, awaiting author sign-off |
| 18 | minor | Claim-wording rule stated three different ways | A | One canonical rule in claims.md §2; exact match after normalisation |
| 19 | minor | Instagram hashtag limit (30) and reel bottom safe zone (420 px) likely outdated | A | Verified via secondary sources: **5 hashtags** since Dec 2025; reel margins 14 % / 35 % / 6 % (instagram_formats.md, S06 QA-FMT-04) |
| 20 | minor | Croatian wording: "Just Whey okus… favorit", ambiguous title, "u komentar"; denylist false positives; »…« wrongly flagged; guessed claim translation in docs | A | Hook "Koji vam je omiljeni okus proteina Just Whey?"; "u komentaru"; `deny`/`prefer` tiers; »…« accepted; claim text replaced by a placeholder until EUR-Lex HR is checked |
| 21 | minor | Silent reel may look unfinished | M | Designed for sound-off viewing (all information on screen); delivery README recommends in-app audio. No bundled music track — licensing risk outweighs the benefit |
| 22 | minor | Demo brief shows no inspiration or upload | A | Author fills 1–2 inspirations (Q6); logo provided as an uploaded file (S01 §4) |
| 23 | minor | Brand colours guessed by vision | A | Palette quantised in code incl. screenshots; vision only assigns roles (S02 step 11, S03 step B) |
| 24 | minor | PDF has no length budget | A | ≤ 1,000 words; generator fails above 2 pages; numbers filled from the manifest (S08 §1) |

**Rejected:** none. Two items were modified (#6, #21) for the safety and licensing reasons stated.

## 3. Strengths confirmed by the independent AI review

- Requirement traceability (task → IDs → evidence); the Croatian transcription matches the PDF.
- Real, unmodified product assets with HTML/CSS typography — the right answer to label accuracy and diacritics.
- Verbatim-quote verification of facts (D14); facts kept separate from health claims.
- CLI flags verified against `--help`; the `--bare` pitfall correctly identified; API details in S07 §3 match current docs.
- Quick course corrections (D15, D16, S08, MVP table).

## 4. Open after review (for the author)

- Sign off v1.1 (or request changes).
- Q1 (≈ 5 € API credit to test the experimental path?), Q2 (creatine vs Just Whey reel — Gate A), Q6 (inspirations).
- Q5 applied by default: no personal language background in submitted docs — the author may change this.
