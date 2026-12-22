# Product gallery spec: d'you, Mauli, Ranavat vs OjasNoor

Contact sheet: `gallery-sheet.jpg` (same folder). It has every image measured below, in gallery order, labelled with slot, role and product height. The last row is our current approved gallery.

## Source and method

- **Images:** the gallery captures from 11 Dec 2026 in `../sites/`: `dyou-gallery-grid.png`, `mauli-ranavat-gallery-grid.png`, and the full-page PDP screenshots `dyou-hustle.png`, `dyou-defence.png` and `dyou-hustle-m.png`. All were captured with headless Chromium from each store's public product data.
- **Live re-capture today was blocked.** Fetching the stores' product data again returned HTTP 429 (rate-limited), and auto mode blocked retrying. Coverage is therefore:
  - d'you: 2 products (hustle serum, in my defence moisturiser).
  - Mauli: 1 product (Supreme Skin Face Serum).
  - Ranavat: 1 product (Brightening Saffron Serum).
- **Measurements:** product bounding boxes were measured on each tile with a 10% grid overlay, plus automatic background-difference boxes on the plain packshots. Values are ±2%. Background hex values are sampled pixels.
  - "h%" is the product's height as a % of frame height, and "w%" its width as a % of frame width. "Top" and "bot" are the gaps to the frame edges.
  - When a dropper is out, h% includes it.
- **Pixel sizes:** the captures are downscaled to 530 px tall. Source sizes are Shopify originals (typically 1500 to 2048 px on the long side).
  - Aspect ratios: d'you 0.84 (about 5:6, near 4:5), Mauli 1:1, Ranavat 0.80 (4:5).
- **Gallery order:** d'you order is confirmed from the live PDP thumbnails. Mauli and Ranavat order is the store's image order.

## How the gallery is displayed (d'you PDP)

- **Desktop:** a vertical thumbnail rail on the left (108x125 px rounded thumbnails) and a main image of 588x640 (0.92 aspect, 24 px radius). The image is shown with object-fit: cover, so about 4% is cropped top and bottom.
- **Mobile:** an edge-to-edge carousel about 366 px wide with a peek of the next slide, and a progress bar instead of dots.
- **Effect:** the hero product reads at about 75% of the visible card height on desktop and still dominates at 108 px thumbnail size.

---

## d'you: hustle (serum, 30 ml), PDP order

| Slot | Role | h% / w% | Top / bot | Angle | Crop | Background | Shadow | Cap | Swatch / hand / model | Text |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **Hero beauty trio** | Group 69 / 87. Standing bottle 48. | 18 / 13 | Slight high, about 20° down | Full products. 2 lie tilted, 1 stands. | Seamless powder blue gradient #9FCEFA to #B0D8FC | Soft contact and ambient occlusion | 1 pump exposed, 2 capped | None | None |
| 2 | Model and benefits | Bottle 21. Face about 50. | n/a | Eye level | Head-and-shoulders. Bottle held at cheek. | #F7FBFE to #CFE5FB | Soft | On | Model, hand | Headline 10 to 22%, 5 bullets right |
| 3 | Hero ingredient (AZ) | 57 / 24 | 35 / 8 | Eye level | Full bottle, right third | Pale blue gradient | Soft | On | Ginger macro wraps the bottle | Big headline 0 to 20%, 3 bullets |
| 4 | 11+ actives | 42 / 27, tilted 20° | 31 / 27 | About 45° high | Full | Pale blue plus driftwood, grapes, ginger, olives (right 45%) | Hard-ish | On | Raw ingredients | Headline and 5 bullets, left 60% |
| 5 | Old vs new pack | 46 (2 bottles, tilted ±20°, floating) | 34 / 20 | Eye level | Full | Pale blue gradient | Soft drop | On | None | Headline, 2 pill labels |

## d'you: in my defence (moisturiser, 50 ml), PDP order (slots 5 and 6 inferred)

| Slot | Role | h% / w% | Top / bot | Angle | Crop | Background | Shadow / surface | Cap | Extras | Text |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **Hero trio, close** | Front bottle 78 / 42. Group w 95, bleeds right. | 14 / 8 | Eye level, lens at about 1/3 bottle height | Back bottle cropped by the right edge | Sky blue #B4DCFD to #CFEAF7 | Glossy reflective floor, shallow depth of field (back bottles blurred) | On | None | None |
| 2 | Hero colourway | 77 | 15 / 8 | Eye level | Same | Pink #FCDDEC to #F8B6CE | Same | On | None | None |
| 3 | Model | Bottle 26. Face 65. | n/a | Eye level | Forehead to chest, hands framing the face | Cool grey #DAE4EE | Soft | On | Model, hands | None |
| 4 | Key ingredients | 62 (bottle at 40°, diagonal x 20 to 95) | 28 / 10 | Slight high | Full, cream oozing from cap to frame bottom | Pink gradient #FCE6F2 | Soft | Off (cream pours out) | Product texture | Headline and 3 "%" bullets, top-left |
| 5 | Tube with texture | 63 tube, 76 with swirl | 10 / 0 (reflection bleeds) | Eye level | Full | White #FFFFFF | Mirror reflection | Swirl crowns the cap | Swatch | None |
| 6 | Texture | Swatches fill 90% | 5 / 5 | Top-down | Macro | #FFF8FD | Soft drop | n/a | 4 cream smears | None |

## Mauli: Supreme Skin Face Serum (30 ml dropper), 1:1

| Slot | Role | h% / w% | Top / bot | Angle | Crop | Background | Shadow | Cap | Extras | Text |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **Hero packshot** | 71 / 20 | 18 / 11 | Eye level (top ellipse barely visible) | Full, centred | Seamless #EEEEEE | Soft contact | Dropper on | None | None |
| 2 | Cap-off benefits | 57 incl. dropper, body 40. x 48 to 95. | 34 / 9 | About 10° high | Full | White to grey #E5E6E8 to #F3F3F3, glossy surface with reflection | Reflection | **Off**: dropper laid across the neck, oil dripping | Oil | Script headline and 5 icon bullets, left 55% |
| 3 | Model and claims | Bottle 36. Face 75. | n/a | Eye level | Shoulder-up | Warm grey #AFAA9E | Soft | On | Model holds bottle at jaw | 6 outlined claim boxes, left |
| 4 | Ritual | 22 to 35 each (3 products) | 30 / 30 | Eye level | Full | #F6F7F2 | Contact | On | None | Title, steps 1 to 3 |
| 5 and 7 | Reviews | None | n/a | n/a | n/a | #F6F7F2 | n/a | n/a | n/a | 3 reviews each |
| 6 | Celebrity quote | None | n/a | n/a | B&W portrait | Dark | n/a | n/a | n/a | Italic quote |
| 8 | Lifestyle | Dropper only | n/a | Low, close | Face macro, eyes closed | Ochre #9F5F46 to dark | Warm hard light | Dropper above face | Model | None |

## Ranavat: Brightening Saffron Serum (30 ml dropper), 4:5

| Slot | Role | h% / w% | Top / bot | Angle | Crop | Background | Shadow | Cap | Extras | Text |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **Hero packshot** | 73 / 44 | 17 / 10 | Eye level, about 5 to 8° high (base ellipse visible) | Full, centred (x 29 to 73) | Seamless #EEEEEE | Contact plus crisp cast shadow to the right | On | None | None |
| 2 | Sizes / value | 42, 38, 25 | 31 / 27 | Eye level | Full | Cream #F7EEE5 | Contact | On | None | Headline, size and duration chips |
| 3 | Claim (4 years younger) | 64 / 38 (x 52 to 90) | 11 / 25 | Slight low and tilted | Full | Slate gradient #6F7A7E to #BDC7C9 | Soft, oil bubbles in front | On | Floating oil droplets | Big serif claim, left 45% |
| 4, 6, 8 | Before / after | None | n/a | n/a | Face macro, split | Real skin | n/a | n/a | Dashed focus circles | Labels and a 1-line claim on a cream band, bottom 15% |
| 5 | Ingredient callouts | 61 incl. dropper (x 33 to 75) | 22 / 17 | Slight high | Full, dropper lifted and tilted, drip | Slate #0F1821 to #98A3A9 | Soft | **Off** | Drip | 3 callouts with dashed connectors |
| 7 | Stats and model | Bottle cropped at bottom-right | n/a | Close | Model with dropper on face | Dark #0D1716 | Hard | Off | Model, drip | Big stats (100% / 96% / 93%) |

## OjasNoor current gallery (approved, 1:1, 2000 px), for comparison

| Slot | h% / w% | Top / bot | Notes |
|---|---|---|---|
| 1 front | 54 / 22 | 24 / 22 | Too far away: 17 to 24 points smaller than the competitors' heroes, with 24% dead space on top |
| 2 dark | 64 / 27 | 19 / 17 | Closest, but on near-black, which no competitor uses for a hero |
| 3 props | 38 / 12 | 39 / 23 | The bottle is the smallest object of interest, with props at equal weight |
| 4 texture | 48 / 18 | 22 / 30 | The swatch is far from the bottle, and no cap is off |

Every slot is cap-on, at the same distance, with no hand, no model, no motion and no text.

---

## OjasNoor gallery recipe

**Bottle geometry:** our bottle is 2.4:1 (h:w, about 10.5 x 4.4 cm). At 76% frame height it is about 40% of a 4:5 frame's width, and 31% at 72% in 1:1.

**Format:** 4:5, 1600x2000 (generate at least 2000x2500 and downscale).

**Safe zone:** keep everything that matters in y 8 to 92%, because PDP cards crop about 4% top and bottom. The hero must still read at 108 px thumbnail size. For 1:1 use, subtract 4 points from the h% targets and split the margins evenly.

**Shared rules for all slots**
- **Light:** one soft key at 45° from camera-left, plus a broad fill.
- **Glass and finish:** the bottle has real speculars from the scene.
- **Label:** faces camera within ±10°, and always uses the real label pixels.
- **No borders and no frames.**
- **Colour world, seamless gradient (light top to slightly deeper bottom):**
  - Aura: warm ivory to blush, #F4ECE4 to #EBDDD2.
  - Bloom: pale powder blue, #E3EDF4 to #CCDDEA.

| Slot | Role | Product h% (w%) | Top / bot margin | Horizontal position | Camera | Background / set | Shadow | Cap | Hand / model / texture | Text |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **HERO packshot** | **74 to 78 (38 to 41)** | 12 to 14 / 9 to 12 | Centred, x 30 to 70 | Eye level, 3 to 6° high, 85 to 100 mm look, no distortion | Seamless colour-world gradient, no props | Tight contact shadow and a soft 30% cast shadow to the right | **On** | None | None |
| 2 | **Cap-off "in action"** | **66 to 72**, including the cap leaning at the base | 14 / 10 | Bottle x 35 to 75, cap lying front-right | 8 to 12° high | Same gradient with a glossy or stone surface and a faint reflection | Contact and reflection | **Off.** Use the photo-shoot open-cap frames. A milk-white serum bead sits on the opening and 1 drip runs down the shoulder. | Texture bead | None |
| 3 | Close trio, depth | Front bottle **76 to 82**, bleeding to y 92 | 10 / 8 | Front bottle x 5 to 45. Second at 60%. Third partly cropped right. | Eye level, lens at about 1/3 bottle height | Colour world on a glossy reflective floor, f/2.8 falloff | Mirror reflection | Front off, others on | None | None |
| 4 | Model and product | Bottle 28 to 34. Face (forehead to chin) 60 to 70. | n/a | Face off-centre, bottle at cheek or jaw | Eye level, 85 mm | Soft colour-world wall | Soft window light | On | South Asian model, real skin texture, hand holds the bottle at a ¾ angle | None, or one 2-line headline in the top 15% |
| 5 | Hero ingredient and benefits | **58 to 64** | 30 / 8 | Right half, x 52 to 92 | Eye level | Colour world. Macro ingredient overlaps the bottle base (Aura: saffron and centella; Bloom: edelweiss). | Soft | On | Ingredient | Headline at 10 to 14% of h, top-left (y 6 to 24). 3 to 4 bullets, left 45%. |
| 6 | Texture "ooze" | Bottle **58 to 66**, diagonal at 35 to 45° | 25 / 0 (drip bleeds off the bottom) | Diagonal x 18 to 92 | 15° high | Colour-world gradient | Soft | **Off.** Milk-white serum flows from the opening to the frame edge. | Texture | Optional "Key ingredients" list, top-left |
| 7 | Texture swatch | No bottle, or bottle 40 at the edge. Swirl or smears fill 75 to 90%. | 5 / 5 | Centred | Top-down, 90° | Colour-world flat lay | Soft drop | n/a | Milk-white smears with 2 to 3 beads | None |
| 8 | How to use / ritual | Bottle 50 to 58 in hand | 15 / 15 | Centre | Eye level, close | Colour world | Soft | Off (pumping) | Hand pumps a bead onto fingertips | 3 numbered steps, bottom 25% |

- **Short gallery (6 slots):** use slots 1, 2, 3, 4, 5 and 7.
- **Do not repeat** the same distance twice in a row. The sequence goes far-close-closest-person-text-texture.
- **Before/after or stats slots:** add one only if the client supplies real study data.

## A+ module patterns (below the fold)

These are from the d'you PDP, Mauli and Ranavat gallery tiles that double as A+, and the d'you page sections.

1. **Benefit accordion and hero visual** (d'you "Why your skin will *love* hustle")
   - Layout: a 45/55 split. On the left, a serif headline with an italic accent word and 6 benefit rows. On the right, a rounded image card with an extreme product macro (the cap from above), where the product fills more than 80% of the card.
2. **Pull-quote review:** a centred serif quote at 3 to 4% of viewport width, 5 stars, the name, and a carousel dash.
3. **Before/after slider:** real skin macro, about 50% width, rounded, with a "Real skin, Real results" text block beside it.
   - Ranavat and Mauli use dashed focus circles and a cream caption band.
4. **Routine lineup (AM/PM toggle):** 4 products in a row on white. Each is about 60% of its column height and stands on one baseline, with step labels and icons.
5. **Ingredient cards:** a horizontal scroll of macro ingredient photos (ginger, droplet) with pill tags. The ingredient fills the card and the product is absent. A headline block sits on the left.
6. **How and when to use:** 3 portrait video or photo cards of the model applying the product. The product is partly cropped in the hand at about 40 to 50% of the card. Numbered titles go below.
7. **Callout diagram** (Ranavat slot 5, d'you slot 4)
   - The product at 60% h, tilted or with the dropper out, with 3 dashed connector lines to ingredient notes.
   - Type is small: a 2.5% label size and a 2% body size.
8. **Stats module** (Ranavat slot 7): 2 to 3 big numerals at 12 to 15% of tile height in a light serif, with a 3-line explanation each and a model photo bleeding off the right edge.
9. **Ritual 1-2-3** (Mauli slot 4): 3 products, each at 22 to 35%, with numbered circles, script names and small-caps verbs.

**Type placement:** always in one calm zone (the top 25% or the left 45%). The product never sits under text.

**Headlines:** 10 to 18% of tile height. Bullets are about 2%, with bold keywords.
