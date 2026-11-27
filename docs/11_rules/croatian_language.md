# Rules — Croatian language

All post copy is written in **standard Croatian** (hrvatski standardni jezik). LLMs writing Croatian are known to drift towards Serbian/Bosnian vocabulary and ekavian spelling, and no native Croatian proofreader is available for this project; this file defines what is checked.

> Machine-readable version (build): `rules/croatian_language.yaml` — two tiers: `deny` (clearly non-standard in Croatian → QA blocker) and `prefer` (exists in Croatian but the standard/brand form is preferred → minor warning), each with regex (word-boundary, stem-aware) and suggested replacement, plus a `brand_terms` allowlist.

---

## 1. Core rules

| Area | Rule | ✅ | ❌ |
|---|---|---|---|
| Reflex of jat | Ijekavian | lijepo, mlijeko, tijelo, vrijeme, prije, poslije, uvijek, mjesec, dio, cijelo | lepo, mleko, telo, vreme, pre, posle, uvek, mesec, deo, celo |
| Infinitive | Infinitive, not "da + present" | "Želite li trenirati jače?" | "Da li želite da trenirate jače?" |
| Questions | "je li" / verb + "li" | "Jeste li probali?" | "Da li ste probali?" |
| Future tense | Separate clitic | "vidjet ćemo", "probat ćete" | "videćemo", "probaćete" |
| Verbs in -irati | Croatian form | komentirati, organizirati, motivirati, definirati, kontrolirati | komentarisati, organizovati, motivisati, definisati, kontrolisati |
| Decimal | Comma | 3,5 g | 3.5 g |
| Number + unit | Space | 3 g, 22 g | 3g, 22g |
| Quotation marks | Croatian `„…“` preferred; `»…«` also acceptable | „Just Whey“ | straight "Just Whey" (minor warning only) |
| Months | Croatian names | prosinac, siječanj, studeni | decembar, januar, novembar |
| Dates | Ordinal + genitive month | 1. prosinca 2026. | 1. decembar 2026. |
| Diacritics | Always č ć š ž đ | čokoladni, okus, žličica, međuobrok | cokoladni, zlicica, medjuobrok |

## 2. Vocabulary list (Serbian/regional → Croatian)

Selected for fitness, food, nutrition and e-commerce copy. Entries marked **(prefer)** exist in Croatian but the right-hand form is the standard or the brand's own word → `prefer` tier (minor warning). All other entries → `deny` tier (blocker).

| ❌ Do not use | ✅ Use |
|---|---|
| ukus (noun: flavour) — *ukusan/ukusna/ukusno are fine* | okus |
| nedelja (week) | tjedan |
| sedmica (week) **(prefer)** | tjedan |
| hiljada | tisuća |
| hleb | kruh |
| kafa | kava |
| kašika / kašičica | žlica / žličica |
| merica, mera | mjerica, mjera |
| pakovanje | pakiranje |
| kesa / kesica | vrećica |
| flaša | boca |
| šolja | šalica |
| korpa (shop) | košarica |
| kupovina **(prefer)** | kupnja |
| isporuka **(prefer)** | dostava (the webshop's word) |
| procenat | postotak |
| vežba, vežbati, vežbač | vježba, vježbati, vježbač |
| belančevine | bjelančevine |
| sportista | sportaš |
| takmičenje, takmičar | natjecanje, natjecatelj |
| hemija, hemijski | kemija, kemijski |
| tačno, tačka | točno, točka |
| bezbedan, bezbednost | siguran, sigurnost |
| obezbediti | osigurati |
| učestvovati | sudjelovati |
| uraditi | napraviti, učiniti |
| porodica **(prefer)** | obitelj |
| praznici (for the Christmas season) **(prefer)** | blagdani (the brand's own word: "Blagdani su pred vratima") |
| pomorandža | naranča |
| paradajz | rajčica |
| pirinač | riža |
| supa | juha |
| sos | umak |
| so (salt) | sol |
| rerna | pećnica |
| smesa | smjesa |
| vanila | vanilija (webshop form) |
| sačuvati (a post) **(prefer)** | spremiti (Instagram's Croatian UI uses "Spremi") |

## 3. Brand-term allowlist (never flagged)

Product and category names exactly as on gymbeam.hr: `100% Kreatin`, `Just Whey`, `Grass-Fed`, `Pre-workout`, `Creapure®`, `DigeZyme®`, `BCAA`, `HPLC`, `Made in Germany`, `Vegan`, `BOX NOW`, flavour names as listed on the product page (e.g. `cookies & cream`, `gourmet vanilla`).

Rationale: e.g. "Pre-workout" contains `pre` and would be a false positive for the ekavian rule.

## 4. Address-form markers (used by S03 statistics and QA-LNG-02)

| Form | Markers (word-boundary, case-insensitive) |
|---|---|
| **vi** (plural/formal) ✅ | `vi`, `vas`, `vama`, `vam`, `vaš*`; imperatives ending in `-ite`, `-ajte`, `-ijte`, `-jte` on known verbs: spremite, napišite, kliknite, probajte, isprobajte, pogledajte, javite, naručite, iskoristite, pridružite, podijelite, ostavite, označite, recite |
| **ti** (singular/informal) ❌ | `ti` (as pronoun), `tebi`, `tebe`, `te` (as pronoun), `tvoj*`; imperatives on the same verbs: spremi, napiši, klikni, probaj, isprobaj, pogledaj, javi, naruči, iskoristi, pridruži, podijeli, ostavi, označi, reci |

Ambiguity note: `ti`/`te` also occur as particles or in other functions; the code check flags candidates and the LLM review (QA-LNG-03) confirms. Only the verb-list imperatives are treated as certain violations.

## 5. How it is checked

1. **Code (QA-LNG-01, -02):** regex lists (`deny` → blocker, `prefer` → minor) with word boundaries and inflection stems; brand-term allowlist applied first; `ti`-form list for address checks. *Deferred (QA-LNG-04):* dictionary of common words to catch missing diacritics.
2. **LLM (QA-LNG-03):** proofreading prompt that explicitly asks to flag (a) Serbian/Bosnian/ekavian forms, (b) "da + present" constructions, (c) non-Croatian punctuation, (d) spelling/grammar — each with the offending span and a correction.
3. **Optional:** `hunspell` with `hr_HR` dictionary if installed.
4. **Human:** final read-through at Gate B (ideally by a native Croatian speaker; if none is available, this is stated as a limitation).
