# Reference study: what makes d'you, Mauli and Ranavat imagery premium

Captured 11 Dec 2026 with headless Chromium (Playwright chromium-1255). The files are in `reference/sites/`:

| File | What it is |
|---|---|
| `dyou-hustle.png`, `dyou-defence.png` (1440 wide), `dyou-hustle-m.png` (390 wide) | d'you product pages (a promo pop-up dims part of the capture) |
| `dyou-gallery-grid.png` | the 11 product-gallery images (= their A+ modules) of hustle and in my defence |
| `mauli-home.png` | Mauli home page |
| `ranavat-home.png` | Ranavat home page |
| `mauli-ranavat-gallery-grid.png` | gallery images of Mauli Supreme Skin Face Serum (8) and Ranavat Brightening Saffron Serum (8) |

Not captured: the d'you home page and the Ranavat product page, which hang headless on endless animations.
The product galleries were captured instead, through each store's public product JSON. The images in the client's plan doc have not been pulled yet. Getting them means exporting or downloading the doc, which needs the user's go-ahead. The doc's text was read and gives these briefs:
- **"Daily ritual":** a big line, the product and 3 benefits with icons.
- **"Why it's the best":** two close-up circles comparing our ingredient with a lower-quality one, plus badges.
- **"Key ingredients":** lines to each ingredient, with how much of each is inside.
- **Page breaks:**
  1. Text on one side and a close-up face on the other.
  2. A model holding the products, with a big line beside her.
  3. A full-width picture with the title on top.
  4. Text on the left, with two ingredient pictures on the right.

## 1. What they do (observed)

**Lighting.** One clear key light, physically consistent across product, props and skin.
- **d'you:** soft and high-key, with a big diffused source and gentle gradient falloff on the backdrop.
- **Mauli and Ranavat:** directional and warmer. They use hard rim light on black (Mauli hero: hand and product on black), a warm ochre gel light on skin, and a cool slate gradient behind glass.
- **Glass and liquid:** these always carry real speculars and caustics. This is what we lacked: our pasted bottles kept the shoot's light, not the scene's.

**Colour.**
- **d'you:** each product owns one monochrome colour field (hustle = powder blue, in my defence = pink). The backdrop, swatch, type and props are all the product's own hue, a tone-on-tone world.
- **Mauli:** amber glass on warm neutrals, with terracotta and ochre fields and deep black.
- **Ranavat:** saffron-orange glass against cream, slate blue and charcoal.
- **Saturation:** confident in the product hue and restrained everywhere else. No rainbow props.

**Crop and composition.**
- **Scale:** close and bold. The product often fills 60 to 80% of the frame height, tilted 10 to 30 degrees, floating, grouped in threes with depth of field, or dripping its own texture.
- **Faces:** cropped tight (forehead to chin, or half-face), often off-centre with the product touching the cheek.
- **Graphics:** ingredient callouts use thin dashed or solid connectors around a tilted product.
- **Space:** there is always one calm zone for type.

**Model casting and skin.**
- **Mauli:**
  - A warm-toned South Asian woman, eyes closed, dropper above her face, on an ochre ground.
  - A tanned woman holding the bottle at her jaw, with real pores, peach fuzz and uneven tone left in.
- **Ranavat:**
  - Freckled, unretouched before/after crops.
  - A woman with braids, with an oil drip on her skin.
- **d'you:** clean beauty headshots with very real skin (pores visible at full size) and natural brows. Minimal makeup, relaxed expressions, no glam.

**Texture macros.**
- **d'you:** cream smears in the product colour, shot top-down with a soft shadow, and the product dripping cream over its shoulder.
- **Mauli and Ranavat:** oil drops and bubbles with real refraction.
- **Our version:** this becomes opaque, milk-white, creamy lotion (SPEC 3a), with smears, swirls, a pump bead and drops on skin.

**A+ module structure (d'you gallery = A+).** 4:5 portrait tiles that alternate between:
1. A model holding the product, with a headline and 5 benefit bullets with bold keywords.
2. A hero-ingredient story: a big two-line headline, an ingredient macro overlapping the product, and 3 explanation bullets.
3. A multi-active list beside the product plus a raw-ingredient still life.
4. Product beauty shots with no text (grouped or tilted).
5. A texture swatch with no text.
6. A model beauty shot with no text.
7. "Key ingredients" with a % per ingredient beside a dripping product.

Mauli adds an outlined claim-box column beside the model, a 3-step ritual with numbered circles, and testimonial cards. Ranavat adds a sizes module, ingredient callouts and big-number stat modules.

**Typography scale and density.**
- **Headlines:** huge, 10 to 18% of tile height, in the product colour. d'you uses a condensed display face with lowercase italic accents.
- **Bullets:** small (about 2% of tile height) but there are many of them: 4 to 6 per tile, each with a bold keyword.
- **Hierarchy:** headline, then a sub-line in small caps with letter-spacing, then bullets.
- **Our constraint:** we have only Instrument Sans and Nunito, so we get the scale and contrast from size, weight (Instrument Sans 600/700 at display sizes) and tight tracking (-0.02 to -0.03em), not from a serif.

## 2. What we were doing wrong

- **Pasted look:** a pasted bottle keeps the shoot's dark-studio light (navy rim, grey shadow side), so it never sits in the scene.
- **Plain grounds:** flat ivory grounds with small centred type read as a spec sheet. There was no colour world, no scale contrast and no people.
- **Props:** too small and seen from too high (the verifier's FAILs).
- **Wrong texture:** golden honey and clear gel. The real serum is milk-white and creamy.

## 3. How each deliverable will match that level

**Common rules**
- Each product gets its own colour world:
  - **Aura:** warm. Golden light, blush, cream and saffron accents. The bottle stays blush ivory.
  - **Bloom:** night. Deep blue and lilac, moonlight, with a powder-blue bottle.
- The bottle is generated in the scene with Codex from 2 to 3 shoot angles, so its light is real.
- Every chosen image gets the **real label warped onto the generated bottle**: a cylinder or perspective fit of the shoot label, then relit. The text is therefore always real pixels, never model-drawn. 4 to 5 variants are made per asset, stored in `_variants/`, and the best is picked.
- I ask Codex for the largest size it offers. The finals are cropped, not upscaled beyond about 1.15x.

**E. Home showcase (4).** Keep the composition language the client likes from the live panels, as described by the client:
- **Shared elements:** a thin, softly glowing white frame rectangle behind the bottle; botanicals wrapping around it; droplets on the bottle; a dark water surface with reflections and ripples; floating bubbles.
- **Aura:** warm golden light, with centella leaves, aloe slices, white jasmine and bubbles, on black.
- **Bloom:** a deep blue night with a full moon and stars, edelweiss, violet flowers, dewy leaves and water.
- **Layout:** the bottle is in the left third on desktop and the upper half on mobile. The right side (desktop) and lower part (mobile) stay dark and calm for the site's white text.
- **Old packaging:** the old panels show the old bottle (SPEC rule 4), so they are not fed to the model as images. The composition is described in words.

**C. A+ (6 per product, 2000x2000, safe at 4:5).** These are d'you-style modules, as bold colour fields with big type:
1. **Ritual:** the model holding the bottle at her cheek and a big headline, with 3 benefits and line icons.
2. **Why:** two macro circles (our ingredient vs the generic form), with badges.
3. **Key ingredients:** a tilted or dripping bottle with callout lines. The % values are left out until the client supplies them.
4. **How to use:** a hand pressing milk-white serum, with 3 steps.
5. **Texture:** a milk-white cream swatch or swirl in the product's colour world, with one big line.
6. **Pair:** both bottles in a day-to-night scene.

All copy is verbatim from the site.

**B. Gallery and F. Cards.** The gallery is regenerated in the scene at eye level with true-scale props. The cards stay as clean packshots (composite allowed), with rebuilt cut-outs checked at 400% on white, black and grey.

**Page breaks (8 slots, wide and tall).** These are campaign-grade frames:
- South Asian women with real skin texture (pores, vellus hair), shot with a specific camera and lens and natural window or hard sun light.
- Macro botanicals (saffron, edelweiss), frozen water and milk-white serum.
- Dramatic crops, with calm space where the copy sits.
- They follow the four layouts named in the plan doc.
