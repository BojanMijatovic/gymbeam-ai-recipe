# Rules — Claims

Operational rules derived from [../05_health_claims_compliance.md](../05_health_claims_compliance.md) (background, legal basis, rationale). This file defines the machine-readable lists and how they are maintained.

---

## 1. Three kinds of statements

| Kind | Allowed source | Reference | Check |
|---|---|---|---|
| **Product fact** (composition, origin, testing, format, flavours, sizes) | `facts.json` entries that are `VERIFIED` and `usable_in_copy` | `F-###` | QA-TRU-01/02 |
| **Health / effect claim** | `claims_allowlist.yaml` entries that are `verified: true` | `HC-##` | QA-TRU-02/04/05 |
| **Non-factual line** (hook, question, CTA, mood) | — | none (`kind: hook|cta|mood`) | QA-TRU-05 (must not imply a fact/effect) |

Anything else is not allowed in copy.

## 2. `rules/claims_allowlist.yaml` (structure)

```yaml
- id: HC-01
  nutrient: creatine
  applies_to: [creatine]                  # product categories it may accompany
  text_en: "Creatine increases physical performance in successive bursts of short-term, high intensity exercise."
  text_hr: null                           # MUST be filled verbatim from EUR-Lex HR before use
  condition_en: "daily intake of 3 g of creatine"
  condition_hr: null
  legal_ref: "Regulation (EU) No 432/2012, Annex"
  source_url: null                        # EUR-Lex URL, filled at verification
  verified: false                         # true only after verbatim check (date below)
  verified_at: null
```

Entries HC-01…HC-05 as listed in [../05_health_claims_compliance.md](../05_health_claims_compliance.md) §2.

**Use rules** (canonical — [../05_health_claims_compliance.md](../05_health_claims_compliance.md) and QA-TRU-04 refer here)
- `verified: false` ⇒ the claim may not be used; QA blocks it.
- Text is used verbatim; allowed edits: sentence-initial capitalisation and joining the claim with its condition (the condition also verbatim from the HR text). QA compares after normalising case, whitespace and punctuation — no fuzzy similarity.
- `applies_to` must match the product category of the post.
- A post that uses an HC also carries the balanced-diet statement (`rules/required_statements.yaml`, Croatian text written once and reviewed at Gate B).
- In reels, HCs appear only in the caption (D18).
- HC-01 carries a restriction ("only for foods targeting adults performing high intensity exercise", EN verified 2026-11-27): a post using it addresses adults who train at high intensity — never minors or a general "everyone" audience.
- HC-02 is excluded for the demo brief (audience 18–40).

## 3. `rules/claims_denylist.yaml` (structure)

```yaml
- id: DN-02
  name: promised timeframe
  patterns_hr:                     # case-insensitive, word-boundary; inflections via stems
    - "\\bza (\\d+|dva|tri|četiri) (dana|tjedna|tjedana|mjesec\\w*)\\b"
    - "\\bveć (nakon|tijekom|za)\\b.*\\b(tjed|dan|mjesec)"
    - "\\brazlik\\w* ćete osjetiti\\b"
  example: "razliku ćete osjetiti već tijekom prva tri tjedna"
```

| ID | Pattern family (Croatian) |
|---|---|
| DN-01 | kreatin + (mozak, pamćenje, koncentracij*, fokus, kognitiv*) |
| DN-02 | promised timeframes (see above) |
| DN-03 | quantified gains: "više ponavljanja", "+\d+ ?% snage", "brži oporavak za" |
| DN-04 | disease/medical: liječ*, sprječava bolest, terapij*, lijek, detoks* |
| DN-05 | prices & promos: `\d+[.,]?\d* ?(€|EUR|kn)`, popust*, akcij*, "-\d+ ?%", "samo do", "do isteka zaliha" |
| DN-06 | ratings/superlatives: zvjezdic*, ocjen*, recenzij*, "najbolji", "broj 1", "#1" |
| DN-07 | testimonials: quotes attributed to named persons, "kaže" + name |
| DN-08 | dosage beyond label/condition: "\d+ ?g dnevno" where value ≠ the claim condition or label fact |
| DN-09 | general non-specific benefits: oporav*, regeneracij*, energij*, performans*, "za zdravlje", "više snage" — allowed only if the same post carries an HC (Art. 10(3) Reg. 1924/2006); then `qa.review` checks they relate to it |
| DN-10 | nutrition-claim wording: "izvor proteina", "bogat\w* proteinima", "visok\w* udio", "bez šećera", "light" — not used in v1 (would need the Annex conditions of Reg. 1924/2006 verified against facts) |

Product-name allowlist is applied before DN-05 (e.g. "100% Kreatin"). Wording that appears inside a verified allowlisted claim is exempt from DN-09.

## 4. Maintenance

- Verification of HC texts is a build task (EUR-Lex HR + EN), recorded with URL and date.
- Any change to these files bumps `rules_version` in the manifest; runs snapshot the files they used.
