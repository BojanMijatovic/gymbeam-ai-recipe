# Rules — Brand voice (GymBeam HR)

> **Seed values** from the preliminary research ([../04_brand_research.md](../04_brand_research.md), 3 captions + webshop). Phase 3 produces `brand_tokens.json` from the full sample; where tokens and this file disagree, **tokens win** and the difference is reported.
> Where it lives: the brand-agnostic parts (caption structure, CTA patterns per goal, address-form rules) are in the prompts (`prompts/`) and the language checks; there is no `brand_voice.yaml`. GymBeam-specific values are never hard-coded — they are derived per run into `brand_tokens.json`; the seeds below are used only to sanity-check that analysis.

---

## 1. Address form

| Rule | Example ✅ | Not ❌ |
|---|---|---|
| Plural/formal **"vi"** forms throughout | "Spremite objavu", "Napišite broj u komentar", "Kliknite na link u opisu profila!" | "Spremi objavu", "Napiši", "Klikni" |
| Possessives/pronouns in vi-form | "vaš favorit", "vam" | "tvoj favorit", "ti" |
| **Lowercase** `vi / vaš / vam` mid-sentence (addressing an audience, as the brand does: "Vaše narudžbe vam stižu") | "Koji vam je omiljeni okus?" | "Koji Vam je omiljeni okus?" |
| Questions with "je li / -li", not "da li" | "Jeste li već probali…?" | "Da li ste probali…?" |
| Avoid English-style noun compounds with brand names | "omiljeni okus proteina Just Whey" | "Just Whey okus", "vaš favorit" |

## 2. Tone

- Energetic, positive, practical; short sentences.
- Confident about **verified facts**, never about results ("garantirano", "sigurno ćete…").
- Light humour is fine; no sarcasm about bodies, weight or appearance.
- Inclusive: no body-shaming, no "summer body" pressure.

## 3. Caption structure

```
<hook — ≤ 125 characters, ends with an emoji>
<blank line>
<1–3 short paragraphs or 3–5 emoji-led lines with facts/claims>
<blank line>
<CTA matching the post goal>
<blank line>
<hashtags>
```

| Goal | CTA pattern |
|---|---|
| purchase_interest | "Kliknite na link u opisu profila! 🛒" (brand's own phrase) |
| saves | "Spremite objavu za kasnije 📌" |
| comments | "Napišite … u komentaru 👇" (one concrete, low-effort answer: a number, an emoji, one word) |
| education | "Spremite i podijelite s ekipom s kojom trenirate 💪" |

## 4. Emoji

- 2–5 per caption (seed range), typically at line ends.
- Prefer the brand's observed set: 💪 🖤 🛒 🎄 🚚 📦 ✨ 😉 🏃‍♀️
- No emoji inside on-image headlines unless the template allows it.

## 5. Hashtags

- Total 4–5 (seed), placed at the end; Instagram allows at most 5 per post since December 2025.
- Always: `#gymbeamhr` `#gbfit`
- Audience (choose 1–2 that fit): `#gbmen` `#gbwomen` `#gbig`
- Topical: max 1 (e.g. `#kreatin`, `#protein`)
- Never invent new brand hashtags.

## 6. Do / don't

| Do | Don't |
|---|---|
| State verified product facts plainly | Prices, discounts, promo deadlines, ratings (D9) |
| Use authorised claim wording with its condition | Promise results, timeframes or quantities (DN-02, DN-03) |
| Address the reader directly with a clear action | Medical language, "liječi", "detoks" |
| Keep product names exact: "100% Kreatin – GymBeam", "Just Whey Grass-Fed Protein" | Shorten/alter product names ("GymBeam kreatin 100") |
| Holiday mood in December | Christmas promos with dates/prices |
| | Quotes or testimonials of real people |
| | Competitor mentions |
