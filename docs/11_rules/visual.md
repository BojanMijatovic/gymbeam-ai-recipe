# Rules — Visual

Rules for templates, rendering and (optional) generated backgrounds. Brand-specific values (colours, fonts, logo placement) come from `brand_tokens.json`; this file defines the invariants.

---

## 1. Product assets (R-15)

| Rule | Detail |
|---|---|
| Use originals only | Packshots/lifestyle images from `assets/` (downloaded from the official webshop) |
| No pixel edits | No recolouring, retouching, warping, AI inpainting/outpainting, or label edits |
| Allowed | Scale **down**, position, rotate ≤ 5° for dynamism, drop shadow *outside* the product silhouette |
| No upscaling | Rendered size ≤ source size (QA-AST-02, MVP) |
| Background | Transparent PNG packshots go on token backgrounds; non-transparent packshots sit on a card that matches their own background (no cut-outs made by us) |
| Label | Fully visible and legible; nothing overlaps it (QA-AST-03) |
| Consistency | The same product looks identical across slides/scenes (same asset or official variant) |

## 2. Logo

- Official file from the website (or brief); never redrawn or recoloured beyond official variants found on the site.
- Minimum width 120 px on 1080-wide canvases; clear space ≥ 0.5 × logo height on all sides.
- Placement per `brand_tokens.logo.placement`; on fact slides the logo takes the side opposite the product stage, which alternates between neighbouring slides (D33).

## 3. Typography

| Rule | Value |
|---|---|
| Typefaces | Max 2 (heading + body) from tokens |
| Headline size | ≥ 64 px (feed), ≥ 72 px (reel) |
| Body size | ≥ 36 px |
| Line length | ≤ 28 characters headline, ≤ 40 body |
| Words per slide | ≤ 25 (excluding counter/CTA) |
| Glyph coverage | Must include č ć š ž đ Č Ć Š Ž Đ „ “ – € — checked against the font file with `fontTools` (QA-BRD-02, MVP) |
| Hyphenation | Off; no words split across lines; number + unit and intra-word hyphens are non-breaking (D28) |
| Line-height | Headlines ≥ 1.06 so carons/acutes on Š Č Ć Ž never touch the line above; text boxes never clip glyphs (D30) |
| Lists | Templates number list items; copy never carries hand-written numbers (D28) |

## 4. Colour & contrast

- Only token colours for backgrounds, text and shapes; product photos keep their own colours.
- Flavour tiles use token colours and the official flavour name only. A tile's colour cue comes from a fixed mapping of words in the shop's flavour name (D46) and is illustrative only; never reuse one flavour's packshot under another flavour's name (R-15).
- Contrast: ≥ 4.5:1 body text, ≥ 3:1 large/bold text (≥ 48 px).

## 5. Layout

- Outer margin 64 px (feed); reel/story safe zones per [instagram_formats.md](instagram_formats.md).
- Carousel: consistent header/counter position; last slide = product + CTA; slide 1 works as a standalone thumbnail.
- One message per slide/scene.
- Text and product cards never overlap (QA-FMT-05, D27); the fact card puts the text on top and the product stage below it (D33).

## 6. People

- No people on visuals (decision D7). Lifestyle images from the webshop that contain people are excluded during asset selection.

## 7. Generated backgrounds (optional provider only — deferred, not in MVP; first candidate: Higgsfield, D34)

The rules apply to still images and to generated video alike: every frame of a video background must meet them.

| Must | Must not |
|---|---|
| Abstract texture, gradient, environment (gym surface, kitchen counter, light) in token colours | Products, packaging, logos, text/letters, people, body parts, brand marks of any company |
| Leave a clear area for the product and text | Photoreal claims of results (e.g. muscular bodies) |

Every generated image is checked by QA-AST-04 before use.
