# Inputs needed to repeat

- `inputs/gymbeam-hr/brief.yaml` (brief answers)
- `inputs/gymbeam-hr/instagram/` (screenshots + posts.yaml with URLs and captions: pasted = VERIFIED, transcribed = ASSUMPTION)
- `rules/` (claims allow/denylist — Croatian claim wording is entered from EUR-Lex by a human; until then claims stay unused — and language rules)

## Brief

```json
{
  "audience": "Rekreativni i napredni vježbači u Hrvatskoj (približno 18–40 godina) koji kupuju dodatke prehrani online; žele jasne, provjerene informacije i dobar omjer cijene i kvalitete.\n",
  "audience_source": "user",
  "brand_name": "GymBeam Hrvatska",
  "brand_slug": "gymbeam-hr",
  "competitors": [],
  "created_at": "2026-11-28T21:23:21+01:00",
  "formats_allowed": [
    "reel",
    "carousel",
    "image"
  ],
  "goals": [
    "purchase_interest",
    "saves",
    "comments"
  ],
  "inspirations": [
    {
      "note": "ilustracija sa @zanamari, najviše sviđanja u uzorku (2.149) — posudi: jedna smjela vizualna ideja umjesto katalognog prikaza",
      "ref": "https://www.instagram.com/gymbeamhr/p/Df7kb_8Cg5L/"
    },
    {
      "note": "reel sa @zanamari (222 sviđanja, 10 komentara) — posudi: kratka rečenica po kadru, jedna riječ istaknuta narančastom bojom",
      "ref": "https://www.instagram.com/gymbeamhr/reel/DgQK3B4AZ1p/"
    },
    {
      "note": "Black Friday reel (207 sviđanja) — posudi: izravno obraćanje i brzi rezovi; bez cijena i popusta",
      "ref": "https://www.instagram.com/gymbeamhr/reel/DgAt967iNVi/"
    }
  ],
  "instagram_grid": "inputs/instagram/00_grid.jpg",
  "instagram_handle": "gymbeamhr",
  "instagram_posts_file": "inputs/instagram/posts.yaml",
  "instagram_screenshots": [
    "inputs/instagram/01.jpg",
    "inputs/instagram/02.jpg",
    "inputs/instagram/03.jpg",
    "inputs/instagram/04.jpg",
    "inputs/instagram/05.jpg",
    "inputs/instagram/06.jpg",
    "inputs/instagram/07.jpg",
    "inputs/instagram/08.jpg",
    "inputs/instagram/09.jpg",
    "inputs/instagram/10.jpg",
    "inputs/instagram/11.jpg",
    "inputs/instagram/12.jpg",
    "inputs/instagram/13.jpg",
    "inputs/instagram/14.jpg",
    "inputs/instagram/15.jpg"
  ],
  "locale": "hr-HR",
  "logo": null,
  "must_avoid": [
    "cijene, popusti i rokovi akcija",
    "zdravstvene tvrdnje izvan EU popisa odobrenih tvrdnji",
    "osobe na vizualima"
  ],
  "must_include": [],
  "post_count": 3,
  "product_images": [],
  "products": [
    {
      "slug": "kreatin1-monohidrat-gymbeam",
      "url": "https://gymbeam.hr/kreatin1-monohidrat-gymbeam.html"
    },
    {
      "slug": "protein-just-whey-gymbeam",
      "url": "https://gymbeam.hr/protein-just-whey-gymbeam.html"
    }
  ],
  "schema": "brief",
  "schema_version": "1.0.0",
  "tone_override": null,
  "url_checks": {
    "https://gymbeam.hr/": 200,
    "https://gymbeam.hr/kreatin1-monohidrat-gymbeam.html": 200,
    "https://gymbeam.hr/protein-just-whey-gymbeam.html": 200
  },
  "warnings": [],
  "website_url": "https://gymbeam.hr/"
}
```
