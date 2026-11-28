# S03 — Phase 3: Brand analysis

| | |
|---|---|
| **Input** | `02_sources/`, `facts.json`, `instagram_posts.json`, screenshots, `assets/`, palette/font candidates, `01_brief.json` |
| **Does** | Computes hard statistics in code, then has Claude interpret text + visuals into evidence-linked findings and machine-usable brand tokens |
| **Output** | `03_stats.json`, `03_analysis.json`, `03_brand_analysis.md`, `brand_tokens.json` |
| **AI** | `analysis.visual` (vision, batched screenshots + assets; also reads post type and visible counts), `analysis.synthesis` (findings + tokens) |
| **Covers** | R-05, R-07, R-08, R-14 (tokens drive all renders) |

---

## 1. Step A — Statistics (code, no AI)

The model never counts. Code computes and hands over (statistics over verbatim captions inherit `VERIFIED`; statistics over machine-read counts inherit `ASSUMPTION`):

| Stat | From |
|---|---|
| Format mix (reel / carousel / photo), posting cadence | `instagram_posts.json` |
| Caption length (chars; min/median/max) | captions |
| Emoji per caption (min/median/max) + top emoji | captions |
| Hashtags: frequency table, per-post count | captions |
| Address-form signals: counts of `vi`-forms vs `ti`-forms (regex lists from [../11_rules/croatian_language.md](../11_rules/croatian_language.md)) | captions |
| CTA phrases (lines containing imperative + link/comment/save verbs) | captions |
| Likes / comments per post, per format | posts |
| Collab posts (author ≠ brand) | posts |
| Caption length range for the brand tokens: P20–P80 of the brand's own captions, rounded (D42; replaces the model's choice) | captions |
| Publication times of the brand's own posts: hours per format, weekdays, share published on the hour (`posting_times`, D43) | the media ID in each post's link (VERIFIED, no request to Instagram) |

→ `03_stats.json`

## 2. Step B — Visual analysis (Claude vision)

- Screenshots and product assets are sent in batches of ≤ 6 images, together with the measured `palette_candidates.json`.
- Per screenshot the model returns: post type (reel/carousel/photo), visible like/comment counts and date, collab author if shown (all `ASSUMPTION`); which measured palette colours appear and in which role (background, text, accent) — it does not estimate hex values; text-on-image (yes/no, language, style), layout pattern, photo vs graphic, product presence & framing, people presence, logo presence & position, mood.
- From the grid screenshot: bio, follower count, highlight names (`ASSUMPTION`).
- Product assets: confirm `kind` (packshot / lifestyle), transparent background, label legibility.
- Output stored inside `03_analysis.json` → `visual_observations[]`, each linked to its `S-` id.

## 3. Step C — Synthesis (Claude)

Inputs: stats, visual observations, captions, facts, brief. Output: findings per dimension.

| # | Dimension | Must answer |
|---|---|---|
| DIM-01 | Audience | Who the content addresses; does the brief's audience match the evidence? |
| DIM-02 | Tone of voice | Address form, energy, humour, emoji, caption structure |
| DIM-03 | Content pillars | Recurring topics and their share |
| DIM-04 | Formats & cadence | Mix, frequency, what performs (with sample-size caveat) |
| DIM-05 | Visual style | Colours, typography, layouts, photo/graphic balance |
| DIM-06 | Product depiction | How products appear (packshot, in use, flat-lay…) |
| DIM-07 | People depiction | Presence, role (athletes, influencers, collabs) |
| DIM-08 | Engagement | Likes/comments pattern; gaps |
| DIM-09 | Hashtags & CTA | Fixed set, audience tags, CTA phrasing |
| DIM-10 | Opportunities | Gaps the three posts can address (evidence-based) |
| DIM-11 | Unavailable / conflicts | What could not be checked; contradictions between sources |

### Finding schema (`03_analysis.json → findings[]`)

```jsonc
{ "id": "A-009", "dimension": "DIM-02",
  "statement": "Captions consistently use formal/plural address (vi-forms).",
  "evidence": ["S-021", "S-022", "S-023", "stats.address_form"],
  "status": "VERIFIED",           // VERIFIED only if based on VERIFIED data: a code statistic over it, or ≥ 5 VERIFIED evidence items; else ASSUMPTION
  "confidence_note": "12/12 captions; 0 ti-forms detected" }
```

Rules:
- The model returns findings **without** IDs; code validates them and assigns `A-###` (S00 §1).
- No finding without evidence IDs.
- `VERIFIED` needs either a code statistic over `VERIFIED` data or ≥ 5 independent `VERIFIED` evidence items; otherwise `ASSUMPTION`.
- Findings based on machine-read counts, vision observations or alt-text are `ASSUMPTION`.
- Contradictions are listed in DIM-11, never resolved silently.

## 4. Step D — Brand tokens (`brand_tokens.json`)

Machine-readable output that every template and QA check consumes.

```jsonc
{
  "schema": "brand_tokens", "schema_version": "1.0.0",
  "colors": {
    "brand":    { "hex": "#FF4100", "evidence": ["stats.css_top_colors"], "status": "VERIFIED" },  // large colour blocks
    "ink":      { … },   // text and dark surfaces
    "paper":    { … },   // light surface
    "neutral":  { … },   // quiet secondary surface
    "on_brand": { … }, "on_ink": { … }   // text colours readable on brand / ink (D24)
  },
  "typography": {
    "heading": { "family": "…", "source": "css|observed|fallback", "license_ok": true },
    "body":    { … },
    "fallback_stack": ["…", "sans-serif"]
  },
  "logo": { "asset_id": "AS-001", "placement": "top-left|bottom-center|none", "min_width_px": 120 },
  "voice": {
    "address_form": "vi",
    "emoji_per_caption": [2, 5],
    "caption_chars": [60, 600],
    "cta_patterns": ["Kliknite na link u opisu profila!"],
    "hashtags": { "always": ["#gymbeamhr", "#gbfit"], "audience": ["#gbmen", "#gbwomen", "#gbig"], "topical_max": 1, "total": [4, 5] }
  },
  "visual": {
    "layout_patterns": ["…"], "photo_style": "…",
    "do": ["…"], "dont": ["…"]
  },
  "locale": "hr-HR"
}
```

Values above are illustrative, from preliminary research; the run determines the real ones.

Code checks on tokens:
- Text/background pairs meet WCAG AA contrast (≥ 4.5:1 body, ≥ 3:1 large text). **MVP:** failing pairs are reported and the art-direction step must not use them for body text; *deferred:* automatic adjustment to the nearest compliant shade.
- Fonts: if the brand font is not available under a licence that allows use, fall back to an open-licence font with full Croatian glyph coverage (č ć š ž đ Č Ć Š Ž Đ) and mark `source: "fallback"`.

## 5. Human-readable report — `03_brand_analysis.md`

Generated from the JSON (template, not free text):
1. Summary (5 bullets)
2. One section per dimension: findings with status badges and links to sources/posts
3. Brand tokens table (with colour swatches)
4. Unavailable sources & conflicts
5. Implications for the plan

## 6. Acceptance criteria

- [ ] Every dimension DIM-01…DIM-11 has ≥ 1 finding or an explicit `UNAVAILABLE` entry.
- [ ] Every finding has evidence; status rules applied.
- [ ] `brand_tokens.json` validates; contrast check passes or adjustments are logged.
- [ ] Report renders with working source links.
