# OjasNoor asset studio: spec

Goal: replace every old bottle image on the OjasNoor Shopify site with new assets that show the
**new packaging exactly as photographed** (shoot, 10 Dec 2026), and make the new product-page,
page-break and video assets listed below.

Two agents only:
- **Generator** makes and revises assets into `out/`.
- **Verifier** checks every asset in `out/` against this spec and the shoot photos. It passes
  approved files into `approved/` and writes the reasons for each rejection into `review/`.

Nothing goes on the website from this folder directly. The lead session uploads approved files.

---

## 1. Ground truth: the new packaging

Source photos: `shoot/aura-1..3.jpg` and `shoot/bloom-1..3.jpg` (1333x2000, dark backdrop).
These are compressed copies. Full-resolution originals may be added to `shoot/originals/`;
if they are, use them instead.

| | Oja Timeless Aura | Oja Midnight Bloom |
|---|---|---|
| Label line 1 | `oja TIMELESS AURA` ("oja" in a small Devanagari-style mark with a dot above the j) | `oja MIDNIGHT BLOOM` |
| Label line 2 | `Firming Radiance Serum` | `Tone Perfecting Serum` |
| Logo | `OjasNoor` wordmark, `ओजस · नूर` below | same |
| Actives line | `Aloesin-Peptide` | `Eladi-SpringSnow-TXA` |
| Small sub-line | faint white text under the actives (illegible, keep as in photo) | faint white text under the actives |
| Bottle | pill-shaped bottle with a tall cylindrical cap; matte, **blush ivory / warm off-white** | same shape; matte **powder blue / misty blue-grey** |
| Ink | deep maroon-brown (product name, wordmark) | same |

**Hard rules for anything showing a bottle:**
1. The label text, layout, colours and proportions must match the shoot photo. No invented,
   missing, misspelt or warped letters. The Devanagari `ओजस · नूर` must be present and correct.
2. **(Updated 11 Dec, client's direction)** Generate the bottle IN the scene with the image model,
   using the shoot photos as references, so the lighting is real. Make 4 to 5 variations per asset
   and pick the best. Compositing cut-outs is only for plain packshots or cards.
3. Every generated bottle still has to pass the label check. If an image is strong but has a small
   label error, repair only the label: warp the real label onto the bottle, then re-light it.
3a. **The serum texture (both products) is an opaque, creamy, milk-white, lotion-like serum.**
    Never show it golden, honey-coloured, clear or as a gel.
3b. Models: realistic Indian and South Asian women with natural skin texture and minimal makeup,
    shot in a calm, editorial way. Nothing may look AI-made.
3d. **True bottle scale** (about 10.5 cm × 4.5 cm): about palm length in a hand, about half the face height next to a face, and small inside a set.
3e. **Models: only the client's cast**, Shilpa A and Ritu M R (`reference/models/`). Keep their real features and real skin tone, with no lightening or smoothing. **No makeup.**
3c. The quality bar is d'you (dyou.co), Mauli (maulirituals.com) and Ranavat (ranavat.com). Study
    them first; screenshots are in `reference/sites/` and notes in `reference/STUDY.md`.
4. Never show the old packaging. It looks like the theme's `assets/ojas-shot-aura.webp` and
   `ojas-shot-bloom.webp` and the `aura-desktop.png` / `bloom-desktop.png` panels. These are the
   images being replaced.
5. Only these two products. Rice Milk Spray has been dropped, so never show it.

## 2. Brand rules

- Palette (from `../ojasnoor-theme/assets/base.css` `:root`): brown `#57311F` (text/ink),
  ivory `#FBF8F4` (page background), sand, blush, sage and mist tones. Product tints:
  Aura `#DBE7E8` card tint (existing), Bloom `#E8CDC4`. Prefer warm ivory, sand, soft daylight
  and deep night tones that suit each bottle (Aura is morning/day, Bloom is night).
- Typography inside images: **only the site's fonts**, Instrument Sans (headings) and Nunito
  (body). No serif or italic display fonts. Any text in an image should be set by code (HTML/CSS
  rendered to PNG, or Pillow with the font files), not drawn by an image model.
- Look: quiet, premium, Ayurvedic-modern, in the spirit of d'you (dyou.co), Mauli
  (maulirituals.com) and Ranavat (ranavat.com). Do not copy their images, layouts or text.
- Props allowed: saffron threads, turmeric root, kansa/brass bowl, stone, linen, water drops,
  botanicals named in the product's ingredient list. No clutter, no stock-photo feel.
- **No made-up claims.** Text may only use facts already on the site: product names, the label
  lines above, ingredient names and the descriptions in `../ojasnoor-theme/templates/`
  (`page.pdp-aura.json`, `page.pdp-bloom.json`, `index.json` showcase blocks). No percentages,
  clinical numbers, "No.1", "dermatologist tested" or comparison claims unless the user supplies
  them. Where a design calls for one (for example ingredient %), leave a clearly marked gap and
  list it in `review/NEEDS-CLIENT.md`.

## 3. Deliverables

All files are saved in `out/<group>/` with the exact name given. PNG for anything with
transparency, otherwise high-quality JPG (quality 90+). sRGB.

### A. Cut-outs (do first; everything else depends on them)
- `cutouts/aura.png`, `cutouts/bloom.png`: transparent PNG of the bottle from the cleanest
  front-on shoot photo, tight edge, no backdrop halo, label untouched. Keep a soft original
  shadow layer separately if useful (`*-shadow.png`).

### B. Product gallery packshots (top of each product page; replace `ojas-shot-*.webp`)
Per product, 1:1, 2000x2000:
- `gallery/<p>-1-front.jpg`: bottle centred on warm ivory, soft studio light, contact shadow
- `gallery/<p>-2-dark.jpg`: bottle on the deep tone of the shoot, rim light (close to the shoot)
- `gallery/<p>-3-props.jpg`: bottle with 2 to 3 of its own botanicals
- `gallery/<p>-4-texture.jpg`: bottle with a serum drop or swatch on stone or glass

### C. Product-page A+ images (6 per product = 12)
1:1, 2000x2000 (they also crop safely to 4:5). From the content plan:
1. `aplus/<p>-1-ritual.jpg` **Daily ritual**: a big line on top, the product, and 3 simple
   benefits with small line icons
2. `aplus/<p>-2-why.jpg` **Why it's different**: two close-up circles comparing the real
   ingredient with a lesser form, plus small badges at the bottom. Any badge text must come
   from the site; otherwise leave it blank and list it
3. `aplus/<p>-3-ingredients.jpg` **Key ingredients**: the product with thin lines pointing to
   4 ingredients (names from the site). The % gaps are marked, as in section 2
4. `aplus/<p>-4-howto.jpg` **How to use**: 3 numbered steps (morning for Aura, night for
   Bloom), using the wording already on the site
5. `aplus/<p>-5-texture.jpg` **Texture**: a macro of the serum with the bottle, plus a short
   descriptor from the site
6. `aplus/<p>-6-pair.jpg` **The ritual pair**: both bottles together, "By day, Aura. By night,
   Bloom."

### D. Page breaks (8 slots already on the site)
Each slot needs a **wide** image (`<slot>-wide.jpg`, 2400x1350, 16:9) and a **tall** image
(`<slot>-tall.jpg`, 1200x1500, 4:5). Text is set by the site on top of or beside the picture,
so **no text in these images**. Leave calm space where the copy sits.

| slot | page | layout | line shown by the site | picture idea |
|---|---|---|---|---|
| pb-home | Home | split, picture right | "Light, made visible." | close-up face, glowing skin, soft daylight |
| pb-ingredients | Ingredients | duo (2 pictures), right | "What goes inside." | 2 ingredient still lifes (saffron, turmeric/centella); needs `-a` and `-b` |
| pb-ritual | Ritual | full width, title on top | "Two steps. One ritual." | both bottles, morning-to-night light, wide, calm space bottom-left |
| pb-shop | Shop | statement, picture right | "Made in India, for skin everywhere." | model holding both products |
| pb-story-1 | Our Story | statement, picture left | "Old Ayurvedic wisdom, modern science." | hands, kansa bowl, botanicals, one bottle |
| pb-story-2 | Our Story | full width, title on top | "Ojas is strength. Noor is light." | warm light across skin or water, abstract, premium |
| pb-aura | Aura product page | duo, right | "What goes inside." | Aura botanicals: saffron, turmeric; `-a`, `-b` |
| pb-bloom | Bloom product page | split, picture left | "While you rest." | Bloom at night, lamp light, linen |

### E. Home showcase panels (replace `aura-desktop.png` etc.)
Per product: `showcase/<p>-desktop.jpg` 1672x941 and `showcase/<p>-mobile.jpg` 1086x1448.
Full-bleed photographic scene. The bottle sits in the left third on desktop and the upper half
on mobile. The right side on desktop (bottom on mobile) is naturally dark and calm, because the
site lays white text over it. No text in the image.

### F. Product cards and banners (replace `oja-timeless-aura*.jpg`, `oja-midnight-bloom*.jpg`)
Per product: `cards/<p>-card.jpg` at 4:5, 1600x2000, bottle centred on its tint colour, soft
shadow. These are used in the home grid, banners, results card and pairings.

### G. 1:1 product video (content plan item 4)
Per product: `video/<p>-showcase.mp4`, 1080x1080, 8 to 12 s, no sound needed, loopable.
Product close-up, the pump being pressed, a drop of serum, ingredients drifting in, calm
camera. Same label rules: the bottle in every frame must match the shoot. Prefer
image-to-video from the real photo or cut-out. Reject any frame where the label morphs.
Reference mood: d'you product gallery video.

## 4. Workflow and file states

1. The generator saves to `out/<group>/<name>` and adds a line to `LOG.md`:
   `READY <path> | method | notes`.
2. The verifier picks up each READY file and checks section 5. If it passes, the verifier copies
   it to `approved/<group>/<name>` and writes `PASS <path>`. If it fails, it writes
   `FAIL <path> | exact reasons | how to fix` and adds a crop or zoom that shows the problem to
   `review/`.
3. The generator fixes every FAIL and marks it READY again. This repeats until everything
   passes. Up to 4 rounds per asset; after that, escalate in `review/NEEDS-CLIENT.md`.

## 5. Verification checklist (verifier)

For every asset:
- [ ] Label check at 100% and 200% zoom against the shoot photo: every word, the Devanagari,
      the line order, the ink colour and the bottle colour. Any difference fails.
- [ ] Bottle shape and proportions: the cap-to-body ratio and rounded base match. No warping
      and no extra or missing parts.
- [ ] Composite realism: the light direction matches, there's a contact shadow, no halo or
      fringe, no floating.
- [ ] Exact size and aspect, sRGB, file under 1.5 MB (JPG) after optimisation.
- [ ] Text in images uses only Instrument Sans or Nunito, is spelt correctly and makes only
      allowed claims (section 2).
- [ ] Site fit: simulate the site's crops. Showcase: does the right side stay dark enough for
      white text? Page breaks: is there calm space for copy, and does it work at both 16:9 and
      4:5? Cards: is it centred in 4:5?
- [ ] Brand feel: premium, calm, consistent across the set, not generic stock or AI gloss
      (waxy skin, extra fingers, mushy botanicals).
- [ ] Video: check frames every 0.5 s for label drift. Is the loop seamless and is it 1:1?

## 17-Dec updates (override earlier rules)
- 3a REPLACED: the serum is an opaque creamy lotion in a PALE WARM BEIGE (café-au-lait / light nude foundation, approx #EAD5B4), thick enough to hold a drop. Source: client video `reference/video-1217/` (white-balanced against the paper towel). Not milk-white, not golden, not gel.
- Bottle accuracy: use `reference/bottle-sheet-<p>.jpg` (real studio + open-pump photos) on every job. Cap ≈44% of height, same diameter as body, thin seam, flat top; straight body; deep pill base. Aura = soft pearl ivory, Bloom = matte powder blue. Label order: ōja + name (bold serif caps) / descriptor (bold sans) / OjasNoor wordmark / ओजस · नूर / ingredient line / faint French line.
- Models: Ritu M R holds Timeless Aura; Shilpa A holds Midnight Bloom.
- No frames/outlines/light boxes anywhere.
