# Rules — Instagram formats

> **Status:** canvases and caption length are common production specs (`ASSUMPTION`). The **hashtag limit** and **reel safe zones** were checked against secondary sources on 2026-11-27 (see Sources) — Meta does not publish pixel values for safe zones, so the reel margins below follow the widely cited figures from Meta's ads guide, which are stricter than typical organic guidance.
> In code: the sizes and limits below are checked by the QA format checks (QA-FMT-*); there is no `instagram_formats.yaml`.

---

## 1. Canvases

| Format | Size (px) | Ratio | Notes |
|---|---|---|---|
| Feed image | 1080 × 1350 | 4:5 | Maximum feed height |
| Carousel slide | 1080 × 1350 | 4:5 | All slides same size; 2–20 slides |
| Reel | 1080 × 1920 | 9:16 | Video |
| Reel cover | 1080 × 1920 | 9:16 | Profile grid shows a centre crop |
| Story frame | 1080 × 1920 | 9:16 | Not used in v1 |

Profile grid thumbnails are cropped to a portrait (≈ 3:4) centre area → keep the key message of slide 1 / the image within the central **1012 px** width of a 4:5 canvas, and within the central **1080 × 1440** area of a reel cover.

## 2. Safe zones (text and key elements must stay inside)

| Format | Top | Bottom | Left | Right |
|---|---|---|---|---|
| Feed / carousel (4:5) | 64 | 64 | 64 | 64 |
| Reel | 270 (≈ 14 %) | 670 (≈ 35 %) | 65 (≈ 6 %) | 140 (action buttons; stricter than 6 %) |

The reel's usable text area is therefore about 875 × 980 px in the upper-middle of the frame — templates are designed for it. Checked by QA-FMT-05 using text bounding boxes from `render.json`.

## 3. Video (reel)

| Property | Value |
|---|---|
| Codec | H.264 (High profile), `yuv420p` |
| Frame rate | 30 fps |
| Duration | 10–20 s allowed; target 12–15 s (D42; was 15–18 s) |
| Audio | AAC track present (silent; designed for sound-off viewing — music is added in-app, licensing out of scope) |
| Container | MP4 with `+faststart` |
| Reading time | Each on-screen text stays ≥ 1.5 s + 0.3 s per word; code computes each scene's duration from its text, and QA-FMT-02 checks the reel's total length |

## 4. Caption

| Property | Value |
|---|---|
| Max length | 2,200 characters |
| Visible before "više" | ≈ 125 characters → the hook must work alone |
| Hashtags | **Max 5 per post** (Instagram limit since December 2025); brand practice 4–5 |
| Mentions | Max 20 (we use none) |
| Line breaks | Plain `\n`; no invisible-character tricks |

## 5. Files

- Stills: PNG, sRGB, 8-bit. (JPG ≥ 90 quality acceptable for delivery if size matters.)
- No transparency in final stills.
- Alt text delivered per post (`copy.json → alt_text`) for accessibility.

## Sources (checked 2026-11-27)

- Hashtag cap: [Social Media Today](https://www.socialmediatoday.com/news/instagrams-implementing-new-limits-on-hashtag-use/808309/), [Business Today](https://www.businesstoday.in/technology/news/story/no-more-hashtag-stuffing-instagram-limits-hashtag-usage-to-just-5-per-reel-and-post-507444-2025-12-19), [Social Samosa](https://www.socialsamosa.com/news-2/instagram-hashtags-five-per-post-10923075)
- Reel safe zones: [Socialync](https://www.socialync.io/tools/safe-zones/instagram-reels), [Lilach Bullock](https://www.lilachbullock.com/instagram-reels-safe-zone/), [Hopper HQ](https://www.hopperhq.com/blog/instagram-reel-size/), [Ignite Social Media](https://www.ignitesocialmedia.com/content-creation/what-are-the-safe-zones-for-tiktoks-and-instagram-reels/)
