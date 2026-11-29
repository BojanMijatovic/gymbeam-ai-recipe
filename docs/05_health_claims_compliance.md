# 05 — Health claims & content compliance

GymBeam sells food supplements. In the EU, what may be said about their health effects is regulated. The task also says "do not invent properties". This document defines the standard the recipe applies to every caption and on-image text.

> **Disclaimer:** this is a self-imposed content standard for a demo, not legal advice.
> **Status:** the wording below comes from prior knowledge and secondary sources and was **not** verified against EUR-Lex. v1 uses no health claim: a claim reaches a post only after a person enters its official Croatian wording from EUR-Lex (`rules/claims_allowlist.yaml`, `verified: true`; D22), so none of this text is used. Items marked `TO VERIFY` stay unused until checked.

---

## 1. Legal basis

| Act | What it does | Link |
|---|---|---|
| Regulation (EC) No 1924/2006 | Framework for nutrition and health claims on foods; only authorised health claims may be used | [EUR-Lex](https://eur-lex.europa.eu/eli/reg/2006/1924/oj) |
| Commission Regulation (EU) No 432/2012 | The Union list of permitted (Article 13) health claims — the main allowlist | [EUR-Lex](https://eur-lex.europa.eu/eli/reg/2012/432/oj) |
| Commission Implementing Regulation (EU) 2017/672 | Authorised an additional creatine claim (adults over 55, with resistance training) | [EUR-Lex](https://eur-lex.europa.eu/eli/reg_impl/2017/672/oj/eng) |
| Commission Regulation (EU) 2026/1118 (26 May 2026) | Refuses a health claim relating to creatine; a Council-circulated draft annex lists it as creatine and **cognitive function** — `TO VERIFY` final text | [EUR-Lex](https://eur-lex.europa.eu/eli/reg/2026/1118/oj) |

## 2. Allowlist — authorised claims relevant to the candidate products

| ID | Nutrient | Claim (EN, `TO VERIFY` verbatim) | Conditions of use (`TO VERIFY`) | HR wording |
|---|---|---|---|---|
| HC-01 | Creatine | "Creatine increases physical performance in successive bursts of short-term, high intensity exercise" — **EN verified** on [legislation.gov.uk](https://www.legislation.gov.uk/eur/2012/432/annex) (2026-11-27) | Daily intake of 3 g creatine; consumer informed of that. **Restriction:** "The claim may be used only for foods targeting adults performing high intensity exercise" | `TO VERIFY` — take verbatim from the HR version of 432/2012 (EUR-Lex is bot-protected → human step, D22) |
| HC-02 | Creatine | "Daily creatine consumption can enhance the effect of resistance training on muscle strength in adults above the age of 55." | 3 g/day combined with resistance training (the conditions also specify training frequency and intensity — `TO VERIFY`); target population adults > 55 | **Excluded for this brief** — audience is 18–40 |
| HC-03 | Protein | "Protein contributes to a growth in muscle mass." | Food is at least a "source of protein" | `TO VERIFY` |
| HC-04 | Protein | "Protein contributes to the maintenance of muscle mass." | same | `TO VERIFY` |
| HC-05 | Protein | "Protein contributes to the maintenance of normal bones." | same | `TO VERIFY` |

Rules for using the allowlist:
1. Use the **authorised wording verbatim**. Allowed edits only: sentence-initial capitalisation and joining the claim with its condition. QA compares after normalising case, whitespace and punctuation (canonical rule: [11_rules/claims.md](11_rules/claims.md) §2).
2. Always include the **condition of use** where it applies (e.g. the 3 g daily intake for HC-01).
3. A claim must match the product it appears with (no protein claim on a creatine post).
4. When a health claim is used, the caption also carries a short statement on the importance of a varied and balanced diet and a healthy lifestyle (Art. 10(2) of Reg. 1924/2006 — conservative reading for advertising).
5. General, non-specific benefit wording (e.g. "za bolji oporavak", "više energije") is allowed only next to an authorised specific claim in the same post (Art. 10(3)); see DN-09.
6. In reels, health claims appear in the **caption only** (full wording + condition) — on-screen text is too short to carry them correctly.

## 3. Denylist — what the recipe must never produce

| ID | Pattern | Example | Reason |
|---|---|---|---|
| DN-01 | Cognitive / brain claims for creatine | "kreatin za fokus i pamćenje" | Refused in 2026 (`TO VERIFY`), trending on social media — high risk |
| DN-02 | Promised timeframe of results | "razliku ćete osjetiti za 3 tjedna" | Not an authorised claim |
| DN-03 | Promised quantified performance gain | "više ponavljanja u seriji", "+20 % snage" | Not authorised; invented property |
| DN-04 | Disease prevention / treatment | "liječi", "sprječava bolest" | Prohibited for foods |
| DN-05 | Prices, discounts, promo deadlines | "-80 %", "samo do nedjelje" | Changes daily; D9 |
| DN-06 | Ratings, review counts, "#1", "najbolji" | "4,8 ★ od 9000 kupaca" | Conflicting sources; unverifiable superlatives |
| DN-07 | Statements attributed to real people | invented quotes, fake testimonials | Explicitly forbidden by the task (R-17) |
| DN-08 | Dosage advice beyond the label / authorised condition | "uzmite 10 g dnevno" | Invented property / safety |
| DN-09 | General, non-specific benefits without an accompanying authorised claim | "za brži oporavak", "više energije", "bolje performanse", "za zdravlje" | Art. 10(3) of Reg. 1924/2006 |
| DN-10 | Nutrition-claim wording | "izvor proteina", "bogat proteinima", "bez šećera", "light" | Allowed only if it maps to a verified fact that meets the Annex conditions of Reg. 1924/2006 — not used in v1 |

## 4. Two kinds of statements — kept apart

| Kind | Example | Allowed source | Check |
|---|---|---|---|
| **Product fact** (composition, origin, testing, format) | "Proizveden i laboratorijski testiran u Njemačkoj", "22 g bjelančevina u 30 g", "Vegan" | Official product page → `facts.json` with source + date | Must match a `VERIFIED` fact ID |
| **Health / effect claim** | HC-01 in its official Croatian wording (placeholder until verified on EUR-Lex — no guessed translation is used in prompts) | **Only** the allowlist above | Must match an `HC-xx` ID |

A marketing sentence on the brand's own site is a valid *source of text*, but it is not automatically a valid *claim*. Example from the snapshot:

> Webshop: "Dovoljno je 3–5 g dnevno, a razliku ćete osjetiti već tijekom prva tri tjedna."
> → "3 g dnevno" may appear only as the condition of HC-01; "razliku ćete osjetiti… tri tjedna" is DN-02 and is excluded.

The task's "own refinement of an AI suggestion" (R-29) must be the **author's** edit, so the primary example will be a real change the author makes at Gate A or B in the demo run (stored as a diff). This claims case is the backup example: if the model proposes webshop-derived copy, the author's correction to authorised wording is documented with before/after.

## 5. How the recipe enforces this

1. **Phase 2** builds `facts.json` (product facts with provenance) and loads `claims_allowlist.yaml` / `claims_denylist.yaml`.
2. **Phase 5** prompts require every factual or health statement to carry a fact ID or claim ID.
3. **Phase 6** QA:
   - code check: every ID exists and its status is `VERIFIED`
   - code check: denylist patterns (regex + keyword lists in Croatian)
   - LLM check: "does the text imply any effect not covered by the cited claim?"
   - any failure → regenerate copy (bounded retries) → still failing → block delivery and report
4. **Human gate** reviews the QA report before final delivery.

## 6. Build checklist (status 2026-11-29)

- [ ] Pull HC-01…HC-05 verbatim from EUR-Lex **HR** and **EN** versions; record URLs and access date — not done in v1: EUR-Lex refuses automated requests, and no post uses a health claim (D22)
- [ ] Confirm final text of Regulation 2026/1118 — not done in v1, for the same reason
- [x] Write Croatian denylist patterns (incl. inflected forms) — `rules/claims_denylist.yaml`
