# S05 — Phase 5: Production

| | |
|---|---|
| **Input** | `04_plan.approved.json`, `brand_tokens.json`, `facts.json`, claims snapshot, `assets/`, `templates/` |
| **Does** | Per post: writes Croatian copy with references → art-directs slides/scenes → renders final PNG/MP4 deterministically |
| **Output** | `05_posts/P<n>/` with media, `caption.txt`, `copy.json`, `spec.json`, `render.json`, `prompts/` |
| **AI** | `production.copy`, `production.art_direction` (image provider for backgrounds: deferred) |
| **Covers** | R-12, R-13, R-14, R-15, R-17, I-03, I-06 |

---

## 1. Per-post pipeline

```
plan post ─▶ (1) copy ─▶ copy.json ─▶ (2) art direction ─▶ spec.json ─▶ (3) render ─▶ media + render.json
                                              │
                                              └─▶ (opt) image provider ─▶ assets/generated/
```

### (1) Copy — `production.copy`

- Writes: caption, on-image texts for every slide/scene, hashtags, alt text.
- Every sentence with factual or health content is a **copy block with refs**; decorative lines (hook, CTA) have `refs: []` and `kind` set accordingly.
- Follows [../11_rules/brand_voice.md](../11_rules/brand_voice.md), [../11_rules/croatian_language.md](../11_rules/croatian_language.md), [../11_rules/claims.md](../11_rules/claims.md).

```jsonc
// copy.json
{ "post_id": "P2",
  "caption": {
    "hook": "Kreatin: 4 stvari koje trebate znati 💪",
    "body": [{ "text": "…", "refs": ["HC-01"], "kind": "claim" }, { "text": "…", "refs": ["F-017"], "kind": "fact" },
             { "text": "<balanced-diet sentence>", "refs": [], "kind": "required_statement" }],
    "cta": "Spremite objavu za kasnije 📌",
    "hashtags": ["#gymbeamhr", "#gbfit", "#gbig", "#kreatin"]
  },
  "slides": [
    { "id": "P2-S01", "texts": { "headline": "Kreatin: 4 stvari koje trebate znati", "sub": "Spremite za kasnije" }, "refs": [] },
    { "id": "P2-S02", "texts": { "label": "1", "headline": "…", "body": "…" }, "refs": ["HC-01"] }
  ],
  "alt_text": "…" }
```

`caption.txt` is assembled by code: hook + blank line + body + blank line + CTA + blank line + hashtags.

### (2) Art direction — `production.art_direction`

- Chooses a template per slide/scene from the catalog, maps texts to slots, picks assets, sets emphasis and background.
- Must respect each template's slot limits (characters, lines); code rejects overflow before rendering.

```jsonc
// spec.json
{ "post_id": "P2", "canvas": { "w": 1080, "h": 1350 },
  "slides": [{
    "id": "P2-S02", "template": "T-fact_card",
    "slots": { "label": "1", "headline": "…", "body": "…" },
    "asset": null,
    "background": { "type": "token", "token": "primary" },     // token | gradient(tokens); generated(asset id) only with the deferred image plugin
    "emphasis": ["headline"],
    "counter": "2/6" }] }
```

Reel spec adds per scene: `duration_s`, `enter`/`exit` animation (from a fixed list: `fade`, `slide_up`, `scale_in`, `wipe`), and `hold_s`.

### (3) Render (code)

| Output | Method |
|---|---|
| Still (image/carousel slide) | Jinja2 template + tokens as CSS variables → HTML → Playwright (Chromium) screenshot at exact canvas size, `deviceScaleFactor: 1` → PNG (sRGB) |
| Reel | Same HTML with CSS animations driven by a timeline variable; Playwright renders frame by frame at 30 fps → PNG sequence → ffmpeg: H.264 High, `yuv420p`, 1080×1920, 30 fps, silent AAC track, `+faststart`; the frame folder is deleted after encoding. **Fallback (D17, if no valid MP4 by Sat 13:00):** render each scene as a still and join them with ffmpeg crossfades |
| Reel cover | Frame of the hook scene → `cover.png` (1080×1920) |
| Text geometry | Playwright reads bounding boxes of all text elements → `render.json` (used by safe-zone QA) |

Fonts are loaded locally (no network at render time). Rendering is deterministic: same spec + tokens + assets ⇒ same pixels.

### Optional — image provider (backgrounds only) — *deferred, not in MVP*

- Only when `IMAGE_PROVIDER != none` **and** the spec requests `background.type = generated`.
- Prompt is built from tokens + concept; it must exclude products, logos, text, people (see [../11_rules/visual.md](../11_rules/visual.md)).
- `manual` provider: writes `prompt.txt` to `05_posts/P<n>/generated/` and pauses; the phase resumes when the expected image file appears.

## 2. Template catalog (initial)

| Template | Use | Slots (max chars) |
|---|---|---|
| `T-cover_hook` | Carousel/image cover | headline (40), sub (60) |
| `T-fact_card` | One numbered statement per slide (education carousel) | label (4), headline (60), body (160) |
| `T-product_hero` | Product + message | headline (40), body (120), asset |
| `T-flavour_grid` | Comments post: hero packshot + numbered **text** tiles (official flavour names); per-flavour images only if an official image exists for every flavour | headline (60), items[≤9] (28 each), cta (50), asset |
| `T-cta_end` | Closing slide | headline (40), cta (50), logo |
| `T-scene_hook` / `T-scene_fact` / `T-scene_product` / `T-scene_cta` | Reel scenes (on-screen text only; health claims stay in the caption — D18) | headline (36), sub (60), asset |

MVP builds only these templates (the ones the three planned posts need). Limits are initial and get tuned during visual polish.

## 3. Folder per post

```
05_posts/P2/
├── slide_01.png … slide_06.png      # or reel.mp4 + cover.png, or image.png
├── caption.txt
├── copy.json
├── spec.json
├── render.json
└── prompts/                         # exact prompts sent (rendered), for R-22
```

## 4. Acceptance criteria

- [ ] Media files exist at exact canvas sizes; reel plays (ffprobe: codec, fps, duration).
- [ ] Every copy block with `kind` `fact`/`claim` has valid refs.
- [ ] No slot overflow; every character of the copy is covered by the chosen font (QA-BRD-02, glyph check with `fontTools`).
- [ ] Packshots used are the original assets (hash recorded in `render.json`), only scaled down (QA-AST-02).
- [ ] Reel duration within the reading-time budget ([../11_rules/instagram_formats.md](../11_rules/instagram_formats.md) §3).
- [ ] Rendered prompts saved per post.
