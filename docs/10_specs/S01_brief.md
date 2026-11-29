# S01 — Phase 1: Brief

| | |
|---|---|
| **Input** | Interactive answers *or* `inputs/<brand>/brief.yaml`; optional files (logo, product images, IG screenshots, references) |
| **Does** | Collects and validates what the recipe needs to know about the brand and the request |
| **Output** | `01_brief.json` (+ inputs copied into the run) |
| **AI** | None required (pure code). Free-text answers are stored as given. |
| **Covers** | R-02, R-03, R-04 |

---

## 1. Modes

```bash
recipe brief --interactive --brand-slug gymbeam-hr      # asks the questions below, writes inputs/gymbeam-hr/brief.yaml
recipe run --brief inputs/gymbeam-hr/brief.yaml         # non-interactive: Phase 1 validates the file, then continues
```

Interactive mode writes the answers to `inputs/<brand>/brief.yaml` first, so every interactive session becomes a re-runnable file. The brief file is the **only** place for brand-specific inputs; non-secret run settings live in `recipe.yaml`, secrets and provider switches in `.env` ([S00 §10](S00_conventions.md)).

## 2. Questions

| # | Field | Question (shown to user) | Type | Required | Validation |
|---|---|---|---|---|---|
| 1 | `brand_name` | Brand name? | text | ✅ | non-empty |
| 2 | `instagram_handle` | Exact Instagram profile? | text | ✅ | `^@?[A-Za-z0-9._]{1,30}$` |
| 3 | `website_url` | Official website / webshop URL? | URL | ✅ | reachable (HTTP < 400) |
| 4 | `locale` | Market & language of posts? | enum | ✅ | default `hr-HR` |
| 5 | `products` | Product page URLs to promote (1–5)? | URL list | ✅ ≥1 | same registrable domain as `website_url`; reachable |
| 6 | `audience` | Who is the audience? | text | — | if empty → derived in Phase 3, labelled `ASSUMPTION` |
| 7 | `goals` | Goals for the posts (pick up to 3)? | enum list | ✅ | `education`, `saves`, `comments`, `reactions`, `product_presentation`, `purchase_interest` |
| 8 | `formats_allowed` | Allowed formats? | enum list | — | `image`, `carousel`, `reel`; default all. `story` is accepted by the schema but **not supported in v1** (no story templates) → validation error with a clear message |
| 9 | `post_count` | How many posts? | int | — | default 3, range 1–5 |
| 10 | `inspirations` | Role models / inspiration (handles or URLs)? | list | — | free |
| 11 | `must_include` | Anything that must appear? | text list | — | free |
| 12 | `must_avoid` | Anything to avoid? | text list | — | merged with global denylist |
| 13 | `assets.logo` | Logo file or URL (else auto-detected)? | path/URL | — | PNG/SVG |
| 14 | `assets.product_images` | Extra product images? | paths | — | PNG/JPG ≥ 800 px |
| 15 | `assets.instagram_screenshots_dir` | Folder with screenshots of recent posts + `posts.yaml`? | path | recommended | warn if < 6 images; every screenshot needs a URL and a caption in `posts.yaml` |
| 16 | `tone_override` | Any tone of voice to enforce? | text | — | default: derived in Phase 3 |
| 17 | `assets.fonts` | Brand font files beyond the bundled Inter (D53)? | `{family: path}` | — | missing file → warning, that family falls back to Inter |
| 18 | `desk_research_notes` | Notes from your own desk research (D53)? | text | — | the analysis confirms or contradicts them with evidence and never copies them as facts |
| 19 | `site.description_selector`, `site.manufacturer_property`, `site.gallery_path` | How the shop's product pages are read (D53)? | CSS selector, property name, URL part | — | research always reads the schema.org product data (JSON-LD); these add the long description, the manufacturer field and the gallery images |

## 3. Output schema — `01_brief.json`

```jsonc
{
  "schema": "brief", "schema_version": "1.0.0",
  "brand_name": "GymBeam Hrvatska",
  "brand_slug": "gymbeam-hr",
  "instagram_handle": "gymbeamhr",
  "website_url": "https://gymbeam.hr/",
  "locale": "hr-HR",
  "products": [{ "url": "…", "slug": "kreatin1-monohidrat-gymbeam" }],
  "audience": "…", "audience_source": "user|derived",
  "goals": ["purchase_interest", "saves", "comments"],
  "formats_allowed": ["reel", "carousel", "image"],
  "post_count": 3,
  "inspirations": [], "must_include": [], "must_avoid": ["…"],
  "assets": { "logo": null, "product_images": [], "instagram_screenshots": ["inputs/gymbeam-hr/instagram/01.png", "…"] },
  "tone_override": null,
  "created_at": "…"
}
```

## 4. Demo inputs (GymBeam HR) — `inputs/gymbeam-hr/brief.yaml`

```yaml
brand_name: GymBeam Hrvatska
instagram_handle: gymbeamhr
website_url: https://gymbeam.hr/
locale: hr-HR
products:
  - https://gymbeam.hr/kreatin1-monohidrat-gymbeam.html
  - https://gymbeam.hr/protein-just-whey-gymbeam.html
audience: >
  Rekreativni i napredni vježbači u Hrvatskoj (približno 18–40 godina) koji kupuju
  dodatke prehrani online; žele jasne, provjerene informacije i dobar omjer cijene i kvalitete.
goals: [purchase_interest, saves, comments]
formats_allowed: [reel, carousel, image]
post_count: 3
inspirations:                                  # filled by the author with 1–2 real accounts or posts (Q6)
  - <account or post URL> — <what to borrow: e.g. reel pacing, carousel layout>
must_include: []
must_avoid:
  - cijene, popusti i rokovi akcija
  - zdravstvene tvrdnje izvan EU popisa odobrenih tvrdnji
  - osobe na vizualima
assets:
  logo: inputs/gymbeam-hr/logo.png             # saved by the author from gymbeam.hr — shows the upload input; auto-detect is the fallback
  product_images: []                           # auto-downloaded from the product pages
  instagram_screenshots_dir: inputs/gymbeam-hr/instagram/
tone_override: null
```

The audience line is the author's brief answer (an input, not a fact); Phase 3 checks it against evidence and reports agreement or deviation.

## 5. Human action — Instagram screenshots

The recipe never accesses Instagram automatically: `instagram.com/robots.txt` disallows all automated agents and Meta's terms require written permission for automated collection. A human collects the evidence instead (≈ 25 minutes).

1. Open `https://www.instagram.com/gymbeamhr/` in a normal browser.
2. Screenshot the **profile header + grid** → `inputs/gymbeam-hr/instagram/00_grid.png`.
3. Open each of the **12 most recent posts** (at least; the demo uses all 15 posts from 18 to 28 Nov) and screenshot it with the image/first frame **and** the caption visible (expand "više" first) → `01.png` … `12.png` (newest = `01`).
4. Fill `inputs/gymbeam-hr/instagram/posts.yaml` — URL and a **verbatim copy of the caption** (select the caption text in the browser and paste it):

```yaml
captured_at: 2026-11-27
profile_url: https://www.instagram.com/gymbeamhr/
posts:
  - file: 01.png
    url: https://www.instagram.com/gymbeamhr/reel/DgNl-nPB0ZC/
    caption: |
      <caption pasted exactly as shown, including emoji and hashtags>
  - file: 02.png
    url: https://www.instagram.com/gymbeamhr/p/DgMoJEXlyzs/
    caption: |
      …
  # … one entry per screenshot
```

Captions entered this way are exact inputs with a source URL (`VERIFIED`). Post type, visible counts and visual observations are read from the screenshots by Claude vision in Phase 3 and labelled `ASSUMPTION` (machine-transcribed). The URLs make every Instagram-based conclusion traceable (R-07).

A caption that was not pasted but read from the screenshot (by a person or by Claude) is marked `caption_source: transcribed` and labelled `ASSUMPTION`; the default is `copied`.

**Competitors (optional, D41).** The brief may list up to three competitors, each with `evidence_dir` pointing to a folder that has the same content as the brand's: `posts.yaml` plus screenshots of 6–12 recent posts, captured the same way.

```yaml
competitors:
  - handle: <account>
    evidence_dir: inputs/gymbeam-hr/competitors/<account>/
    note: "why this competitor"
```

Lessons from collecting the demo evidence (2026-11-28):
- **Collaborations count.** A post owned by a partner account (an influencer) appears in the brand's grid. Take the grid as the list of posts; a list of links can miss these posts.
- **Reels need a `/reel/` link with the account** (`instagram.com/<account>/reel/<id>/`). Instagram's "copy link" may give `/p/<id>/` without the account, while the recipe reads the format and the account from the URL.
- **A long caption scrolls inside its box.** Zoom out (Cmd + −) until the whole caption is visible, or paste the caption.
- **Each link encodes its post time** (the Instagram media ID). Comparing it with the date on the screenshot catches a wrong link–screenshot pair. Instagram shows elapsed days rounded down (1.95 days = "1 d").
- **Hide what is personal.** A logged-in browser shows lines such as "X follows this" or "liked by X and others", where X is one of the viewer's contacts. Paint those lines over before the screenshots are packaged.

Phase 1 copies the screenshots into the run as JPG (quality 85, 1080 px wide). The submission ZIP carries these normalised JPGs, not the original PNGs, to stay small ([S08 §2](S08_submission.md)).

## 6. Acceptance criteria

- [ ] `01_brief.json` validates against the schema.
- [ ] All required fields present; all URLs reachable at brief time (status recorded).
- [ ] Every referenced file exists and is copied into the run folder.
- [ ] Warnings (e.g. fewer than 6 screenshots) are printed and stored in the manifest.
