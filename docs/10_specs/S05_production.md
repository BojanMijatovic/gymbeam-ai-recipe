# S05 — Phase 5: Production

| | |
|---|---|
| **Input** | `04_plan.approved.json`, `brand_tokens.json`, `facts.json`, claims snapshot, `assets/`, `templates/` |
| **Does** | Per post: one AI call writes Croatian copy with references and picks a template per slide/scene (D19) → code checks, typesets and renders final PNG/MP4 deterministically |
| **Output** | `05_posts/P<n>/` with media, `caption.txt`, `copy.json`, `render.json`, `html/` (rendered sources) |
| **AI** | `production.copy` only (image provider for backgrounds: deferred) |
| **Covers** | R-12, R-13, R-14, R-15, R-17, I-03, I-06 |

---

## 1. Per-post pipeline

```
plan post ─▶ (1) copy + template choice (AI) ─▶ copy.json ─▶ (2) code checks, scene timing, typesetting ─▶ (3) render ─▶ media + render.json
```

### (1) Copy — `production.copy`

- Writes: caption, on-image texts for every slide/scene, hashtags, alt text.
- Every sentence with factual or health content is a **copy block with refs**; decorative lines (hook, CTA) have `refs: []` and `kind` set accordingly.
- Follows [../11_rules/brand_voice.md](../11_rules/brand_voice.md), [../11_rules/croatian_language.md](../11_rules/croatian_language.md), [../11_rules/claims.md](../11_rules/claims.md).
- Gets the brand's caption length range and up to three of the brand's own captions as tone examples. Code picks them: posted by the brand alone, no promotion, no effect or health wording, within the range, pasted captions first (D42).
- Marks one keyword per headline as `*word*`; templates set headlines in capitals and the keyword in the accent colour (D42). Alt text follows each template's layout description, not the plan's visual direction.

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

### (2) Code checks, timing and typesetting (no AI — D19, D26, D28)

- `check_copy`: template allowed for the format, slot limits (without the keyword markers), required assets, refs valid, claims caption-only in reels, every on-screen key message of the approved plan present on a slide/scene, hashtags ≤ 5, hook ≤ 125 chars. D42 adds: the caption within the brand's maximum; one marked keyword (exactly one on the cover and reel hook); a carousel opens with `T-photo_cover` when a usable photo exists; every carousel fact card carries a product asset; no asset on more than half of the slides or scenes when several are usable; a reel product scene states a fact. Violations → one repair call with the violations fed back.
- Reel timing: each scene gets 1.5 s + 0.3 s per word (labels and numbers excluded; a chip counts as one word), scaled to a 12–15 s reel; more text than ~15 s of reading is a violation (D26, D31, D42).
- Typesetting before render: non-breaking space between number and unit and after ≥/≤, non-breaking hyphen inside words, hand-written numbering removed from list items (D28); a separator (·, –, |) never starts a line, a short number stays with the word it counts, a spaced hyphen becomes an en dash (D37), and a one-letter word (s, u, i, a, o, k, z, v) never ends a line (D40).
- Numbering and counts (D37): when a reel numbers its fact scenes, every content scene (fact or list) gets the next number and list items show bullets. If the hook promises a count ("3 činjenice"), it must equal the numbered scenes or fact slides; otherwise the copy gets its repair round.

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
- First candidate: `higgsfield` (D34, [../03_tech_stack.md §3.3](../03_tech_stack.md)). It returns a still or a short video per frame or scene into `05_posts/P<n>/generated/`. In the reel, the video is the layer under the product stage. The packshot, logo and text are still rendered by the templates, so the generated layer never carries them.

## 2. Template catalog (initial)

| Template | Use | Slots (max chars) |
|---|---|---|
| `T-photo_cover` | Carousel/image cover on a real photo (D42): the photo as-is at full width, the canvas above continues its top edge, headline in capitals with the keyword in an accent box, the sub line as a label top right | headline (40), sub (36), a lifestyle photo |
| `T-cover_hook` | Carousel/image cover without a usable photo | headline (44), sub (60), asset optional |
| `T-fact_card` | One numbered statement per slide, text on top and the product stage below (D27, D33); the asset is required in a carousel when usable assets exist, and every other card is set on the brand colour (D42) | label (3), headline (48), body (110), asset |
| `T-product_hero` | Product + message | headline (44), body (110), asset |
| `T-flavour_grid` | Comments post: hero packshot + numbered **text** tiles (the shop's variant names); four or fewer options form a 2 × 2 board (D42) | headline (40), sub (60), items[≤ 9] (26 each), cta (34), asset optional |
| `T-cta_end` | Closing slide | headline (44), cta (32), logo, asset optional |
| `T-scene_hook` / `T-scene_fact` | Reel opener / one fact per scene, both on the dark background of the reel's rhythm (dark hook and content scenes, brand-colour CTA; headlines word by word, a brand-colour wipe between scenes, D42); every reel scene carries the product stage (the post's first image when the scene has none, D33) | headline (34 / 46), sub (46 / 60), asset optional |
| `T-scene_list` | Reel enumeration: ≤ 3 equal-weight items per scene, numbered and continuing across scenes (D26); in a reel with numbered fact scenes the scene itself takes the next number and its items get bullets (D37) | headline (30), items[≤ 3] (28 each) |
| `T-scene_chips` | Names such as flavours or variants as chips, glanced rather than read (D42) | headline (30), items[≤ 9] (22 each), asset optional |
| `T-scene_product` / `T-scene_cta` | Product hero, only with a fact (D42) / closing scene | headline (34), asset / cta (30) |

Health claims never appear on reel scenes (D18). Typography: headline line-heights 1.06–1.12 and auto-fit boxes that never clip carons or descenders (D30); headlines in capitals with one keyword in the accent colour, or in ink on an orange background (D42).

MVP builds only these templates (the ones the three planned posts need). Limits are initial and get tuned during visual polish.

## 3. Folder per post

```
05_posts/P2/
├── slide_01.png … slide_06.png      # or reel.mp4 + cover.png, or image.png
├── caption.txt
├── copy.json
├── render.json
└── html/                            # rendered HTML sources of each slide/reel (exact prompts: runs/<id>/prompts/)
```

## 4. Acceptance criteria

- [ ] Media files exist at exact canvas sizes; reel plays (ffprobe: codec, fps, duration).
- [ ] Every copy block with `kind` `fact`/`claim` has valid refs.
- [ ] No slot overflow; every character of the copy is covered by the chosen font (QA-BRD-02, glyph check with `fontTools`).
- [ ] Packshots used are the original assets (hash recorded in `render.json`), only scaled down (QA-AST-02).
- [ ] Reel duration within the reading-time budget ([../11_rules/instagram_formats.md](../11_rules/instagram_formats.md) §3).
- [ ] Rendered prompts saved per post.
