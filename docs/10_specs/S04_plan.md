# S04 — Phase 4: Content plan + Gate A

| | |
|---|---|
| **Input** | `03_analysis.json`, `brand_tokens.json`, `facts.json`, claims snapshot, `01_brief.json` |
| **Does** | Proposes N posts (default 3), each with goal, format, concept, grounded key messages and an evidence-based rationale; one alternative per slot; human approves at Gate A |
| **Output** | `04_plan.json`, `04_plan.md` → after Gate A: `04_plan.approved.json` (+ `04_plan.edits.diff` if edited) |
| **AI** | `plan.generate` |
| **Covers** | R-09, R-10, R-11, R-12 |

---

## 1. Planning constraints (enforced in prompt *and* checked in code)

1. Goals come from `brief.goals`; with 3 posts and 3 goals, each goal is used once.
2. Formats come from `brief.formats_allowed`. If analysis finds one format dominant (> 50 % of recent posts), at least one post uses it.
3. Each post promotes or features a product from `brief.products` (education posts may feature it on the closing slide only).
4. Every key message references ≥ 1 `F-` (VERIFIED, `usable_in_copy`) or `HC-` id.
5. Every rationale item references ≥ 1 `A-` finding.
6. No message touches a denylist topic (`DN-`) or a `brief.must_avoid` item.
7. Posts must differ in goal **and** concept; at most two posts may feature the same product.
8. Every `HC-` message names its placement; in reels a health claim may only be placed in the caption, together with its condition (D18).
9. Education concepts use only statements the facts and allowlisted claims can support — no "myth vs fact" framings that require safety or health answers (D18).
10. The plan's Croatian text (concept titles, CTA, the alternative's title) passes the Croatian language list, so a known error never reaches Gate A (L-20261128-1941-05, D42).

## 2. Schema — `04_plan.json`

```jsonc
{
  "schema": "plan", "schema_version": "1.0.0",
  "posts": [{
    "id": "P1",
    "goal": "purchase_interest",
    "primary_kpi": "profile link clicks",
    "format": "reel",
    "format_spec": { "aspect": "9:16", "duration_s": 16, "scenes": 6 },   // carousel: { "aspect": "4:5", "slides": 6 }
    "product": "kreatin1-monohidrat-gymbeam",
    "concept_title_hr": "100% Kreatin u 15 sekundi",
    "concept_title_en": "100% Creatine in 15 seconds",
    "concept_summary": "Three verified product facts as kinetic typography over the real packshot, then the brand CTA; the authorised claim with its condition is in the caption.",
    "key_messages": [
      { "text_en": "Made and lab-tested in Germany", "refs": ["F-017"], "placement": "on_screen" },
      { "text_en": "Authorised creatine claim with the 3 g daily-intake condition", "refs": ["HC-01"], "placement": "caption" }
    ],
    "rationale": [
      { "reason": "Reels are the dominant format on the profile", "evidence": ["A-004"] },
      { "reason": "Creatine is a high-trust bestseller", "evidence": ["A-012", "F-021"] }
    ],
    "visual_direction": "Packshot hero on primary brand colour; bold condensed type; one fact per scene.",
    "cta": "Kliknite na link u opisu profila!",
    "risks": ["Health-claim drift → use HC-01 wording only"],
    "alternative": { "concept_title_hr": "…", "concept_summary": "…", "why_not_primary": "…" }
  }],
  "coverage": { "goals": { "purchase_interest": "P1", "saves": "P2", "comments": "P3" } }
}
```

`04_plan.md` is rendered from the JSON for humans (one section per post + coverage table).

## 3. Gate A — plan approval

```bash
recipe approve --run runs/<id> --gate plan            # shows 04_plan.md, asks: approve / edit / swap-in-alternative / reject
```

| Choice | Effect |
|---|---|
| approve | Copies plan to `04_plan.approved.json` |
| edit | Opens a copy of `04_plan.json` in `$EDITOR` (arguments allowed, e.g. `EDITOR="code --wait"`); on save, re-validates; diff stored as `04_plan.edits.diff`. If the editor exits with an error, nothing is approved |
| swap *(deferred)* | Promotes a post's `alternative` to primary (re-validated). MVP: done by hand via "edit" |
| reject *(deferred)* | Writes feedback to `04_plan.feedback.md`; `plan.generate` re-runs with it (max 1 time). MVP: `--from plan` re-run |

Every decision is recorded in `manifest.gates.A_plan`. Production reads **only** `04_plan.approved.json`.

Unattended runs (`recipe run … --auto-approve`, decision D16) approve the plan as generated and record `decision: "auto"`.

Post IDs `P1…Pn` are assigned by code in plan order; the model does not choose them.

## 4. Acceptance criteria

- [ ] Plan validates; code checks 1–8 pass (9 is reviewed at Gate A).
- [ ] Each post: goal, format, concept, ≥ 2 key messages with valid refs, ≥ 2 rationale items with valid evidence.
- [ ] Gate A decision recorded; any human edit is a stored diff.
