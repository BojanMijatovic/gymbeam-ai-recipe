# Brand analysis — GymBeam Hrvatska (@gymbeamhr)

_Generated 2026-11-28T19:47:26+01:00 · labels describe a finding's evidence, not its reading: VERIFIED = it cites a code statistic or at least 5 verified items; ASSUMPTION = fewer verified items. The wording of every finding is the AI analyst's reading of that evidence; the verified data itself is in facts.json and 03_stats.json._

## Summary

- The @gymbeamhr feed in this sample is mostly promotion: 9 of 15 captions mention Black Friday. The brief bans prices, discounts and deadlines, so the three posts cannot reuse the feed's main content type (IG-02, IG-11, stats.hashtag_frequency).
- The voice is consistent: formal plural 'vi', upbeat question hooks, a median of 4 emoji and about 230 characters per caption, with 'link u opisu profila' as the standard CTA (stats.posts_with_vi_form, stats.emoji_per_caption, stats.caption_chars, stats.cta_lines).
- The signature orange #FF4100 is used with white and black, plus bold uppercase sans headlines (white with an orange keyword, or white text on an orange box). Inter is the only font declared on the website (stats.css_top_colors, VIS-11, VIS-15, stats.css_font_families).
- People appear in 13 of 15 brand visuals and the feed relies on creators. The brief's 'no people' rule moves the posts to packshots and graphics. Clean assets exist: VIS-22, VIS-23, VIS-24 and VIS-30.
- The biggest opening is detailed, save-worthy content on testing and composition, which is a gap in the feed: Cologne List, batch-by-batch tests in German labs, CoA documents, the WPC/WPI/WPH blend (F-028, F-030, F-089, F-074). Of the brief's goals, saves cannot be measured from the inputs, and only some visuals show likes or comments.

**Profile (machine-read from the grid screenshot, ASSUMPTION):** GymBeam - Fitness, lifestyle i prehrana. Najveći europski one-stop shop za svaki sport. Više od 10.000 proizvoda na zalihi. Prehrana • Oprema • Odjeća. Pratite... linkin.bio/gymbeamhr · followers: 42,2 хиљ. · highlights: Zajednica, Novosti, Članci, Recepti, Outfiti, GymBeam A..., YouTube

## DIM-01 Audience

- **A-001** `VERIFIED` — The inputs cannot confirm the brief's audience (ages 18–40, recreational and advanced lifters, online buyers) because there is no demographic data. The feed actually speaks to a broader lifestyle audience: #gbwomen is tagged more often than #gbmen, and content covers sports apparel, a beauty-oriented supplement, festive gifts and nut butters as well as core supplements.  
  _Evidence:_ stats.hashtag_frequency, IG-06, IG-07, IG-15, VIS-15, IG-03 · ASSUMPTION-level: inferred from 15 posts and hashtag counts (#gbwomen 4 vs #gbmen 1); no age, gender or location data was provided.
- **A-002** `VERIFIED` — The product facts support the brief's 'clear, verified information' need. Both products have independent lab-test and Cologne List facts, and there are 28 (creatine) and 45 (whey) usable facts. The feed already hints at this value once ('provjerenog kvalitetnog kreatina') but never explains it.  
  _Evidence:_ F-014, F-028, F-030, F-066, F-089, F-090, stats.facts_usable_per_product, IG-11 · Facts are verified from the website; the link between this need and the audience comes from the brief and is not measured.

## DIM-02 Tone of voice

- **A-003** `VERIFIED` — The brand uses the formal or plural 'vi' form consistently: 9 posts use 'vi' and only 1 uses 'ti', and that one is a creator's post, not brand copy. Captions open with rhetorical questions ('Volite božićne okuse?', 'Tražite idealan poklon?') and use exclamation marks and playful wordplay.  
  _Evidence:_ stats.posts_with_vi_form, stats.address_vi_hits, IG-03, IG-07, IG-12, IG-06, IG-04 · VERIFIED pattern across 12 brand captions; matches the seed (3/3 'vi').
- **A-004** `VERIFIED` — Emoji use is moderate to high (median 4, range 1–10), often as bullet points in product lists. Brand captions contain typos ('Klinite' in IG-03, 'stogs' in IG-08), so new copy needs proofreading.  
  _Evidence:_ stats.emoji_per_caption, IG-03, IG-08 · Captions may be transcribed, so the typos could come from transcription. Treat as likely, not certain.

## DIM-03 Content pillars

- **A-005** `VERIFIED` — Promotion is the main content pillar: 9 of 15 captions refer to Black Friday or discount codes, and #blackfriday is the second most-used hashtag (7). The brief bans prices, discounts and deadlines, so this pillar cannot be reused.  
  _Evidence:_ IG-02, IG-05, IG-06, IG-10, IG-11, IG-15, IG-01, IG-04, IG-09, stats.hashtag_frequency · VERIFIED count within a 15-post sample taken during the Black Friday period, so it may not reflect the rest of the year.
- **A-006** `VERIFIED` — Secondary pillars: seasonal or new product launches (holiday nut butters, advent calendar), ingredient education (manuka honey/MGO), a service message (free BOX NOW delivery) and pop-culture or meme posts (GTA-style illustration). No post is dedicated to product testing, composition or how to use a product.  
  _Evidence:_ IG-03, IG-07, IG-12, IG-14, IG-08, IG-13, VIS-13 · Qualitative coding of 15 captions; the observed absence applies only to this sample.

## DIM-04 Formats & cadence

- **A-007** `VERIFIED` — Reels dominate: 10 of 15 posts are reels and 5 are photo or carousel posts. Visuals confirm carousels (VIS-01, VIS-05, VIS-09) and single images (VIS-08, VIS-13). This matches the seed's estimate of about two-thirds reels.  
  _Evidence:_ stats.format_from_url, VIS-01, VIS-05, VIS-08, VIS-13 · VERIFIED from URLs (15 posts); the carousel/photo split is machine-read from screenshots.
- **A-008** `VERIFIED` — Posting is frequent. Visible dates run from 18 November (VIS-15) to 'a few hours ago' (VIS-01), which suggests roughly 15 posts in about 10 days, i.e. at least one post a day during the campaign period.  
  _Evidence:_ VIS-15, VIS-14, VIS-12, VIS-01, stats.instagram_posts_provided · ASSUMPTION: dates are machine-read relative timestamps (Serbian-locale screenshots) and the period is peak season.

## DIM-05 Visual style

- **A-009** `VERIFIED` — #FF4100 is the signature colour: it is the most frequent website CSS colour (28 hits) and appears as text, accent, product or background in almost every visual. It is paired with white and black, with light-grey studio backgrounds (#EEEFEF / #E9E9E9). Orange full-bleed backgrounds with a faint large G mark appear in the product assets.  
  _Evidence:_ stats.css_top_colors, [S-002](https://gymbeam.hr/api/v1/fe-assets/_astro/_slug_.Cur_Or4a.css), VIS-06, VIS-05, VIS-16, VIS-31, VIS-32 · VERIFIED from CSS plus consistent visual observations; the visual colour hexes are machine-estimated.
- **A-010** `VERIFIED` — On-image text style: bold, often uppercase sans-serif headlines, either white with one orange-highlighted word or white text on an orange label box. Headlines usually sit at the top or lower-left of the frame. Inter is the only font declared on the website; the packaging uses a condensed display face that is not available for rendering.  
  _Evidence:_ VIS-11, VIS-12, VIS-14, VIS-15, VIS-02, VIS-30, stats.css_font_families, [S-003](https://gymbeam.hr/api/v1/fe-assets/_astro/_slug_.xTh2hX-w.css) · Text style is consistent across 10+ machine-described visuals; the font in the visuals is not identified, only the CSS font.

## DIM-06 Product depiction

- **A-011** `ASSUMPTION` — In the feed, products are mostly held by presenters or grouped on a table in front of creators. Clean, people-free assets exist on the website: the orange creatine pouch on white (front and three-quarter views), a wet lifestyle shot with a shaker and ice, and the Just Whey jar on white.  
  _Evidence:_ VIS-01, VIS-04, VIS-10, VIS-11, VIS-15, VIS-22, VIS-23, VIS-24, VIS-30, [S-006](https://gymbeam.hr/media/catalog/product/c/r/creatine-monohydrate-unflavoured-mockup-250-500-view1_9.jpg), [S-007](https://gymbeam.hr/media/catalog/product/c/r/creatine-monohydrate-unflavoured-mockup-250-500-view2_9.jpg), [S-008](https://gymbeam.hr/media/catalog/product/c/r/creatine-monohydrate-unflavoured-lifestyle_14.png), [S-015](https://gymbeam.hr/media/catalog/product/j/u/just_whey_chocolate_milkshake_2_kg_gymbeam_4.png) · Visual observations are machine-read; the asset URLs are VERIFIED.
- **A-012** `ASSUMPTION` — Some assets should not be used. VIS-25 carries a 'Rapid effect' claim badge (a health/performance-claim risk). VIS-26 to VIS-34 are gift bundles with socks or T-shirts (promotional). VIS-27 and VIS-28 show the old white creatine pouch rather than the current orange one.  
  _Evidence:_ VIS-25, VIS-26, VIS-27, VIS-28, VIS-29, VIS-31, VIS-34, [S-009](https://gymbeam.hr/media/catalog/product/c/r/creatine-monohydrate-unflavoured-01_6.jpg) · Badge text and the 'old pouch' label are machine-read; regulatory status of the badge was not checked.

## DIM-07 People depiction

- **A-013** `ASSUMPTION` — People are central: 13 of 15 brand visuals show people (creators, presenters, models, hands). Only the CGI gingerbread reel (VIS-12) and the manuka nature reel (VIS-14) have none. The brief's 'no people' rule is a clear break from the feed's usual style.  
  _Evidence:_ VIS-01, VIS-02, VIS-03, VIS-07, VIS-09, VIS-10, VIS-13, VIS-15, VIS-12, VIS-14 · Machine-read people_presence across 15 visuals; hand-only frames are counted as people.

## DIM-08 Engagement

- **A-014** `ASSUMPTION` — Visible likes vary widely: the GTA-style illustration has 2149, a creator collab reel 222, and the humorous presenter reel 207. Most other posts have 9–92. The two people-free reels have the lowest visible likes (15 and 9), but the sample is too small to show that the absence of people caused this.  
  _Evidence:_ VIS-13, VIS-02, VIS-11, VIS-15, VIS-07, VIS-12, VIS-14, VIS-05 · Counts are machine-read from screenshots and missing on 3 visuals; no follower or reach data to normalise against.
- **A-015** `ASSUMPTION` — Visible comments cluster on creator posts with discount codes (38 and 19). The brand's own comment prompt ('Koji okus prvi isprobavate?') shows no comment count and 18 likes. This contradicts the seed's claim of 0 comments on sampled posts. Saves, the brief's goal, are not visible anywhere.  
  _Evidence:_ VIS-09, VIS-01, VIS-13, VIS-02, VIS-03, IG-03 · Machine-read; comment counts are shown for only 6 of 15 visuals.

## DIM-09 Hashtags & CTA

- **A-016** `VERIFIED` — Hashtag system: #gymbeamhr (8), #gbfit (6), #gbig (6) and the segment tags #gbwomen (4) and #gbmen (1), plus one or two topical tags (#gbnutrition, #adventcalendar). Most posts carry 2–5 tags; 2 posts carry none and IG-13 carries 6, which breaks the 5-tag limit.  
  _Evidence:_ stats.hashtag_frequency, stats.hashtags_per_post, IG-13, IG-03, IG-12 · VERIFIED from 15 captions; this is consistent with the seed.
- **A-017** `VERIFIED` — The dominant CTA is 'link u opisu profila' (IG-03, IG-06, IG-07, IG-10, IG-11, IG-15), often with urgency ('Ne čekajte zadnji trenutak'). Only one brand caption asks for comments (IG-03). The urgency framing conflicts with the brief's ban on deadlines.  
  _Evidence:_ stats.cta_lines, IG-03, IG-07, IG-11, IG-15 · VERIFIED from captions; the counts come from a small sample.

## DIM-10 Opportunities

- **A-018** `VERIFIED` — Opportunity for saves: a testing and transparency explainer in Croatian. Creatine is on the Cologne List, each batch is independently tested in accredited German labs, it is HPLC-tested and 200-mesh micronised. Just Whey has CoA documents and lab-tested amino acid and protein content. None of this is explained in the current feed.  
  _Evidence:_ F-028, F-030, F-029, F-033, F-089, F-062, F-064, F-088 · Facts are VERIFIED; that this content will earn saves is an assumption.
- **A-019** `VERIFIED` — Opportunity for comments: Just Whey comes in 9 flavours plus an unflavoured version suitable for baking. This fits the brand's existing 'Koji okus…? Napišite nam u komentarima!' pattern without needing people or prices.  
  _Evidence:_ F-051, F-052, F-053, F-054, F-055, F-056, F-057, F-058, F-048, F-094, IG-03 · Facts are VERIFIED; the comment response is unproven (IG-03 has no visible comment count).
- **A-020** `VERIFIED` — Opportunity for saves: practical how-to content from label facts. Creatine: 5 g in 250–300 ml of liquid, 3 g/day as a base. Whey: 30 g scoop in a shaker with 200–300 ml. Composition can be stated as numbers: at least 22 g protein per 30 g, 6.5 g BCAA, WPC+WPI+WPH, six digestive enzymes, no fillers.  
  _Evidence:_ F-036, F-037, F-093, F-075, F-076, F-077, F-074, F-078, F-084 · VERIFIED label facts; wording must stay factual and must not imply health or performance effects.

## DIM-11 Unavailable / conflicts

- **A-021** `VERIFIED` — Unavailable: follower counts, reach, saves and shares, audience demographics, Stories and Highlights. Likes are missing on VIS-01, VIS-04 and VIS-09, and comments on most visuals. Only one competitor was provided. There is no visual observation of the logo asset; the palette's #000000 is sourced from it, and S-004 is an inline SVG.  
  _Evidence:_ stats.instagram_posts_provided, VIS-01, VIS-04, VIS-09, [S-004](https://gymbeam.hr/ (inline SVG in header)), [S-036](https://www.instagram.com/polleosport.hr/) · Statement about what the inputs lack.
- **A-022** `VERIFIED` — Conflict: stats.collab_posts = 3 covers only the creator-authored posts (IG-01, IG-04, IG-09). Screenshots also show collab authors on the @gymbeamhr posts IG-02, IG-07 and IG-13, so the true collab share is probably higher (about 6/15). Also, the seed's '0 comments' does not match the visible comment counts.  
  _Evidence:_ stats.collab_posts, VIS-02, VIS-07, VIS-13, VIS-09, VIS-01 · Machine-read collab_author fields; the discrepancy is not resolved.
- **A-023** `VERIFIED` — Conflicts with the brief: existing posts state discounts and deadlines (up to -80%, 'do 30.11.'). They also use health-type wording ('Podržite svoj imunološki sustav', 'prirodnim antibakterijskim djelovanjem'), and an asset carries a 'Rapid effect' badge. All of these need checking against the EU list of authorised claims and must not be carried into new posts.  
  _Evidence:_ IG-02, IG-04, IG-11, IG-10, IG-14, VIS-25 · The wording is VERIFIED from captions; compliance status has not been assessed and is not legal advice.

## DIM-12 Competition

- **A-024** `VERIFIED` — Polleo Sport uses the informal 'ti' form (posts_with_ti_form 2, vi 0), longer captions (median 419 vs GymBeam's 230) and fewer emoji (median 2 vs 4). It has a recurring 'Against Easy' mindset theme with gritty, motivational training reels. GymBeam's voice is formal 'vi' and promotion-led, with no recurring brand idea.  
  _Evidence:_ stats.competitors.polleosport.hr.posts_with_ti_form, stats.competitors.polleosport.hr.caption_chars, stats.competitors.polleosport.hr.emoji_per_caption, stats.competitors.polleosport.hr.hashtag_frequency, CP1-06, CP1-07, VIS-20, stats.posts_with_vi_form · Only 7 competitor posts, some months old (VIS-20, VIS-21).
- **A-025** `VERIFIED` — Polleo Sport already posts trust and composition content: one post explains third-party testing (written in English) and another breaks down a bestseller protein. GymBeam can stand out with its own verified facts written in Croatian, such as batch-by-batch tests in German labs and accessible CoA documents, presented as a factual explainer with no comparison to competitors.  
  _Evidence:_ CP1-01, CP1-02, F-030, F-089, F-028, F-090 · Competitor content is described, not reused; the differentiation is a strategic assumption.
- **A-026** `VERIFIED` — Polleo Sport's highest visible likes are on a partner giveaway with a tag-in-comments CTA (614) and a mock-news humour reel (435). A people-free product-hero post with witty copy got 96. It shows no collabs (collab_posts 0), while GymBeam relies heavily on creators. The witty product-only format shows a people-free route that GymBeam could do in its own orange visual style.  
  _Evidence:_ VIS-19, VIS-17, VIS-18, CP1-04, CP1-05, stats.competitors.polleosport.hr.cta_lines, stats.competitors.polleosport.hr.collab_posts, stats.collab_posts · Likes are machine-read; there are no follower counts, so engagement cannot be compared on a normalised basis.

## Brand tokens

| Role | Colour | Status | Rationale |
|---|---|---|---|
| brand | `#FF4100` | VERIFIED | The most frequent CSS colour (28 hits) and the orange used on packaging, highlights and full-bleed backgrounds across the feed and assets. |
| ink | `#000000` | ASSUMPTION | Palette candidate used for dark backgrounds and text in Black Friday and headline visuals. |
| paper | `#FFFFFF` | ASSUMPTION | The highest-scoring palette candidate; the background of official packshots. |
| neutral | `#EEEFEF` | VERIFIED | Light-grey studio background used in reels and product-claim assets; a quiet secondary surface. |
| on_brand | `#FFFFFF` | ASSUMPTION | The brand convention is white on orange. The contrast is about 3.5:1, so use it only for large bold headlines and labels (≥24 px), not small body text. |
| on_ink | `#FFFFFF` | ASSUMPTION | White text on black is used in headline visuals; maximum contrast. |

Contrast (WCAG): ink_on_paper 21.0:1 ✓, ink_on_neutral 18.23:1 ✓, on_brand 3.5:1 ✗, on_ink 21.0:1 ✓

Typography: heading **Inter 800**, body **Inter 400**
Voice: address **vi**, emoji 2–6, hashtags 3–5 (always: #gymbeamhr), CTA: Koji okus prvi isprobavate? Napišite nam u komentarima! 👇 / Saznajte više na linku u opisu profila. / Kliknite na link u opisu profila! 🛒 / Spremite objavu za sljedeći trening. 📌

## Implications for the plan

- Post 1 (carousel, goal: saves): creatine 'what tested means' explainer. Cologne List (F-028), each batch tested in accredited German labs for active ingredient, heavy metals and microbiology (F-030), HPLC (F-029), 200 mesh micronised (F-033), vegan (F-031), made in Germany (F-025). Use VIS-22 and VIS-23 packshots; never use the VIS-25 badge image.
- Post 2 (image or carousel, goals: saves and purchase interest): Just Whey composition card. WPC+WPI+WPH (F-074), at least 22 g protein per 30 g (F-076), 6.5 g BCAA (F-077), six digestive enzymes (F-078), grass-fed milk (F-073), no fillers or thickeners (F-084). State NRV numbers only, with no function claims. Use the VIS-30 jar on white or #FF4100.
- Post 3 (reel, goal: comments): people-free motion graphic or product-only reel cycling through Just Whey flavours (F-051 to F-058) plus the unflavoured version for baking (F-094). End with the brand's own 'Koji okus…? Napišite nam u komentarima! 👇' CTA, taking the people-free witty product-hero approach (VIS-18, VIS-12) in GymBeam orange.
- All three captions: 'vi' form, about 120–500 characters, 2–6 emoji, #gymbeamhr + #gbfit + one segment tag + at most 2 topical tags (maximum 5). Use link-in-bio or save CTAs without urgency, and proofread (IG-03 and IG-08 contain typos).
- Strip every promotion cue the current feed relies on (Black Friday, -80%, codes, 'ne čekajte'). Do not reuse the immune or antibacterial wording from IG-10 or IG-14. Any performance wording must use exact EU-authorised claim text, and none is included in the provided facts.
- There is no baseline for saves, so reviewers should set one for these posts. People-free reels in the sample had low visible likes (VIS-12, VIS-14), which makes a strong first-frame hook (orange block plus a bold factual headline) essential.

## Brand vs competitors (code statistics, same method)

| Account | Posts | Reels | Median caption chars | Median emoji | Collab posts | Posts with 'vi' / 'ti' |
|---|---|---|---|---|---|---|
| @gymbeamhr (brand) | 15 | 10 | 230 | 4 | 3 | 9 / 1 |
| @polleosport.hr | 7 | 3 | 419 | 2 | 0 | 0 / 2 |

## Statistics (code)

```json
{
  "instagram_posts_provided": 15,
  "format_from_url": {
    "post (photo or carousel)": 5,
    "reel": 10
  },
  "collab_posts": 3,
  "caption_chars": {
    "min": 76,
    "median": 230,
    "max": 639
  },
  "emoji_per_caption": {
    "min": 1,
    "median": 4,
    "max": 10
  },
  "hashtags_per_post": {
    "0": 2,
    "4": 4,
    "5": 3,
    "2": 4,
    "6": 1,
    "3": 1
  },
  "hashtag_frequency": {
    "#gymbeamhr": 8,
    "#blackfriday": 7,
    "#gbfit": 6,
    "#gbig": 6,
    "#gbwomen": 4,
    "#adventcalendar": 2,
    "#christmas": 2,
    "#gbnutrition": 2,
    "#gymbeam": 1,
    "#suplementi": 1,
    "#boxnow": 1,
    "#gbmen": 1,
    "#christmasflavors": 1,
    "#gbmotivation": 1,
    "#gta": 1
  },
  "address_vi_hits": 13,
  "address_ti_hits": 3,
  "posts_with_vi_form": 9,
  "posts_with_ti_form": 1,
  "cta_lines": [
    "Povodom @gymbeamhr Black Friday-a podijelit ću s vama nove GymBeam proizvode koji su me oduševili 🤩",
    "Koji okus prvi isprobavate? Napišite nam u komentarima! 👇",
    "🔗Klinite na link u opisu profila",
    "Ne čekajte zadnji trenutak, jer kad vaši favoriti nestanu, nema ih do sljedećeg Black Fridaya! Kliknite na link u opisu profila! 🛒"
  ],
  "facts_usable_per_product": {
    "kreatin1-monohidrat-gymbeam": 28,
    "protein-just-whey-gymbeam": 45
  },
  "css_font_families": {
    "Inter": 8
  },
  "css_top_colors": {
    "#FF4100": 28,
    "#E9E9E9": 24,
    "#A8A69F": 21,
    "#959595": 19,
    "#EF4A2B": 10,
    "#757779": 9,
    "#DB3700": 8,
    "#E8A806": 8,
    "#F2F2F2": 7,
    "#575757": 7
  },
  "competitors": {
    "polleosport.hr": {
      "instagram_posts_provided": 7,
      "format_from_url": {
        "post (photo or carousel)": 4,
        "reel": 3
      },
      "collab_posts": 0,
      "caption_chars": {
        "min": 121,
        "median": 419,
        "max": 817
      },
      "emoji_per_caption": {
        "min": 1,
        "median": 2,
        "max": 4
      },
      "hashtags_per_post": {
        "5": 4,
        "4": 1,
        "1": 2
      },
      "hashtag_frequency": {
        "#polleosport": 5,
        "#againsteasy": 3,
        "#colognelist": 1,
        "#thirdpartytested": 1,
        "#backedbyscience": 1,
        "#safesupplements": 1,
        "#whey": 1,
        "#protein": 1,
        "#1stwhey": 1,
        "#bestseller": 1,
        "#blackfriday": 1,
        "#discounts": 1,
        "#superdeals": 1,
        "#store": 1,
        "#proteinbar": 1
      },
      "address_vi_hits": 0,
      "address_ti_hits": 4,
      "posts_with_vi_form": 0,
      "posts_with_ti_form": 2,
      "cta_lines": [
        "2. U komentar označi koga vodiš na pretpremijeru."
      ]
    }
  }
}
```
