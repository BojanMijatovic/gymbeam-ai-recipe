# S02 — Phase 2: Research

| | |
|---|---|
| **Input** | `01_brief.json`, `inputs/<brand>/instagram/` (screenshots + `posts.yaml`), `rules/claims_*.yaml` |
| **Does** | Fetches and caches the brand's **website** pages, downloads brand assets, extracts **verifiable** facts with provenance, detects conflicts; loads the human-provided Instagram evidence (`posts.yaml`; the screenshots are read in Phase 3) |
| **Output** | `02_sources/` (+ `index.json`), `facts.json`, `assets/` (+ `index.json`), `palette_candidates.json`, `font_candidates.json`, `instagram_posts.json`, claims snapshot |
| **AI** | `research.extract_facts` (every fact backed by a verbatim quote that code verifies). Instagram needs no AI here: captions come verbatim from `posts.yaml`; screenshots are read in Phase 3 |
| **Covers** | R-06, R-07, R-08, R-15 (asset sourcing), R-17, I-05, I-07 |

---

## 1. Fetch policy

| Rule | Value |
|---|---|
| `robots.txt` | Fetched first per host; disallowed paths are **not** fetched and are logged as `UNAVAILABLE (robots)` |
| User-Agent | Generic, identifiable: `content-recipe/1.0 (+demo research)`; no personal data |
| Rate | ≤ 1 request/second per host |
| Timeout / retries | 20 s; 2 retries with exponential backoff on 5xx/timeouts; no retry on 4xx |
| Cache | Raw response saved before parsing (`02_sources/`); a re-run of research fetches the pages again |
| Scope | Only URLs from the brief + URLs discovered on those pages that are needed (images, CSS) |
| Bot protection | A challenge/captcha page means the source is `UNAVAILABLE` — the recipe does not try to get around it. Saving such a page by hand as a substitute source is not built |
| **Instagram** | **Never fetched by the recipe.** `instagram.com/robots.txt` has `User-agent: *` → `Disallow: /` and states that automated collection requires Meta's express written permission (checked 2026-11-27). Instagram data comes only from human-provided screenshots and post URLs ([S01 §5](S01_brief.md)). |

## 2. Steps

1. **Website**: fetch homepage and each product URL → `02_sources/web/<slug>.html` + cleaned text `<slug>.md`.
2. **Structured data first** (deterministic): parse JSON-LD `Product`, `og:*` meta, `<title>`, breadcrumbs. Store as facts with `method: "structured"`.
3. **LLM fact extraction**: one call per product page on the cleaned text. The model returns candidate facts, each with a **verbatim quote**.
4. **Quote verification** (code): the quote must appear in the cleaned source text (whitespace-normalised, exact otherwise). Found → `VERIFIED`; not found → dropped and logged.
5. **Usability classification** (code): `usable_in_copy=false` for attributes in the D9 list (`price`, `discount`, `promo`, `rating`, `review_count`, `stock`) and for any `ASSUMPTION`/`CONFLICT`/`UNAVAILABLE` fact.
6. **Conflict detection** (code): same `subject` + `attribute` with different normalised values → all involved facts become `CONFLICT`, cross-referenced.
7. **Images**: collect main + gallery image URLs from each product page → download originals to `assets/products/<product-slug>/` → record sha256, pixel size, alpha channel, source URL. Filename hints (`mockup`, `lifestyle`) give a provisional `kind` (`packshot` | `lifestyle` | `other`), confirmed by vision in Phase 3.
8. **Logo**: from `brief.assets.logo`, else site header (`img`/`svg` whose class/alt/src contains `logo`), else `UNAVAILABLE` → human action.
9. **Instagram (manual inputs, no fetching)**: read `posts.yaml` → `instagram_posts.json` with one record per post: `url`, `caption` (verbatim, `VERIFIED` — human-provided copy with URL), hashtags parsed from the caption by code, `screenshot` source ID (`type: screenshot`). Post type, visible counts and visual observations are added in Phase 3 by `analysis.visual` and labelled `ASSUMPTION`.
10. **Missing screenshots**: Instagram-derived findings become `UNAVAILABLE`; the phase continues and the report lists the missing human action.
11. **Palette candidates** (code): dominant colours from the logo and packshots (Pillow quantise, k = 6 per image) plus the colours declared in the site's CSS (frequency-weighted; the five most used are always kept) → `palette_candidates.json` with frequency per source. Instagram screenshots are **not** measured (D36): most of their pixels are the app's interface and photos of people. Phase 3 assigns roles to these measured colours and uses the screenshots to see which of them the feed uses; the model does not guess hex values.
12. **Font candidates** (code, D21): fetch linked CSS from the homepage, collect `font-family` and `@font-face` names → `font_candidates.json`; the analysis takes the brand font from them (brand font if identifiable and licensed, else an open-licence fallback with Croatian glyphs), labelled accordingly.
13. **Rules snapshot**: copy `rules/claims_allowlist.yaml`, `rules/claims_denylist.yaml`, `rules/fact_attributes.yaml` and (since D42) `rules/croatian_language.yaml` into `rules_snapshot/` (the run must not change if rules change later, e.g. when `recipe learn apply` adds a language rule).

## 3. Schemas

### `02_sources/index.json` (one entry per source)

```jsonc
{ "id": "S-004", "type": "web|instagram_profile|instagram_post|screenshot|css|image",
  "url": "https://gymbeam.hr/kreatin1-monohidrat-gymbeam.html",
  "fetched_at": "…", "http_status": 200, "sha256": "…",
  "raw_path": "02_sources/web/kreatin1-monohidrat-gymbeam.html",
  "text_path": "02_sources/web/kreatin1-monohidrat-gymbeam.md",
  "status": "VERIFIED|UNAVAILABLE", "note": null }
```

### `facts.json` (one entry per fact)

```jsonc
{ "id": "F-017",
  "subject": "kreatin1-monohidrat-gymbeam",        // product slug | "brand" | "instagram"
  "attribute": "origin",                            // controlled vocabulary, see below
  "value": "proizveden i laboratorijski testiran u Njemačkoj",
  "unit": null,
  "quote": "Mikroniziran je, stoga se savršeno otapa, a proizveden je i laboratorijski testiran u Njemačkoj.",
  "source_id": "S-004",
  "method": "structured|llm",
  "status": "VERIFIED",
  "usable_in_copy": true,
  "conflict_with": [],
  "captured_at": "…" }
```

**Attribute vocabulary** (extendable, kept in `rules/fact_attributes.yaml`): `name`, `category`, `size`, `servings`, `flavour`, `composition`, `protein_per_serving`, `bcaa_per_serving`, `origin`, `testing`, `certification`, `diet` (vegan…), `form` (micronised…), `usage_on_label`, `price`, `discount`, `promo`, `rating`, `review_count`, `marketing_statement`, `brand_claim` (e.g. customer count), `social_stat`.

`marketing_statement` captures sentences like "razliku ćete osjetiti već tijekom prva tri tjedna" **for the record**; it is always `usable_in_copy=false` (see [../05_health_claims_compliance.md](../05_health_claims_compliance.md)).

### `assets/index.json`

```jsonc
{ "id": "AS-003", "product": "kreatin1-monohidrat-gymbeam", "kind": "packshot",
  "path": "assets/products/kreatin1-monohidrat-gymbeam/view1.jpg",
  "source_url": "…", "sha256": "…", "width": 1200, "height": 1200, "has_alpha": false }
```

## 4. LLM task — `research.extract_facts`

- **Input:** cleaned text of one product page (wrapped as untrusted data), attribute vocabulary, product slug.
- **Output schema:** `{ facts: [{attribute, value, unit?, quote}], gaps: [string] }`.
- **Rules:** only facts present in the text; `quote` copied character-for-character; no inference, no translation; marketing sentences → `marketing_statement`; nothing about health effects becomes anything other than `marketing_statement`.
- Model/effort: see [S07](S07_llm_provider.md).

## 5. Acceptance criteria

- [ ] Every source has an index entry (including failed ones with reason).
- [ ] Every fact has `source_id` + verified `quote`; zero facts without provenance.
- [ ] ≥ 3 `VERIFIED`, `usable_in_copy` facts per promoted product.
- [ ] ≥ 1 packshot per promoted product; hashes recorded.
- [ ] Conflicts listed (expected on the demo: product count, Just Whey rating — see [../04_brand_research.md](../04_brand_research.md) §7).
- [ ] Instagram: ≥ 6 posts with URL and verbatim caption from `posts.yaml`, or `UNAVAILABLE` recorded with reason.
- [ ] Zero requests to `instagram.com` in the fetch log.
