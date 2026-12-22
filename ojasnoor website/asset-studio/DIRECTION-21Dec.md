# OjasNoor image redo: direction (21 Dec 2026)

Why we're redoing this:
- **Client meeting (21 Dec)**
  - Ritu's two shots look like AI.
  - The Midnight Bloom texture is wrong everywhere: both products used the same beige cream.
  - An AI flower (edelweiss) is "everywhere" and nobody could tell what it is.
  - Shilpa's face has too many marks.
  - Shatavari is out of both products.
- **The user's own verdict**
  - "None were up to the mark."
  - "The bottle has a different colour in every other image."
  - "The home page section didn't look clean."
  - We need the best output, with quality and creative ideas in every image.

## 1. One idea for the whole set: "Same window, two lights"

Both products live in the same Indian heritage room, beside one carved stone jaali window (an arched lattice). The pattern of the jaali's shadow is the brand's signature, and it appears in almost every frame.

- **Timeless Aura (AM): morning sun.** Hard, warm, low sunlight comes through the jaali and lays crisp lattice shadows on:
  - warm limestone or travertine;
  - plaster;
  - skin.

  The palette is honey, sandstone, soft blush and turmeric gold. The light is golden and the shadows are sharp.
- **Midnight Bloom (PM): moonlight.** Cool blue moonlight comes through the same jaali and lays soft lattice shadows on:
  - dark indigo stone;
  - still water;
  - linen.

  One small warm accent, a brass diya flame or a kansa bowl, adds contrast. The palette is deep indigo, slate, powder blue and moon-silver. It is calm, quiet and expensive.
- **Mood:** editorial and real, like a campaign shot on a medium-format camera. Think d'you's tone-on-tone colour fields and Mauli's directional light. Not a stock "spa".
- **Style rules:** no rainbow props, no glitter, no floating CGI petals, no fake bokeh orbs. One idea per frame, with generous calm space.

## 2. Non-negotiables

1. **Bottle colour is locked** to the real studio photos (`reference/opencap/*`, `reference/bottle-studio-*.jpg`, `reference/shoot/*`).
   - **Aura:** warm ivory or cream. This is NOT pink-white or grey, and the pump and cap are the same cream. The label ink is maroon.
   - **Bloom:** matte powder blue, cap and pump included, with maroon label ink.
   - Light can shade the bottle, but its albedo (hue and chroma) must match the reference in every image. Measure it: take the bottle mask, find the median a\*/b\* in Lab on the lit side, and keep it within ΔE00 ≤ 4 of the reference. If it's outside that, correct the hue and chroma (keep L). Put every final bottle on one QA sheet to prove they match.
2. **The label is real pixels.** Use the warp/relight label fix (`out/_work/labelfix.py`). The model never draws text.
3. **Bottle scale is true:** a 30 ml bottle about 9–10 cm tall next to hands, bowls and botanicals.
4. **Texture is real.**
   - **Aura:** a creamy pale-golden lotion. It's opaque and silky. Match the UGC frames in `reference/ugc-ritu/ritu-2*.jpg`, where the serum is on skin.
   - **Bloom:** **yellow, and slightly more liquid**. It's a fluid serum that flows, beads and drips, with a glossy surface and soft translucent edges. It is not a stiff cream and not clear gel.
   - The two textures must look clearly different from each other.
5. **People.**
   - **No AI Ritu at all.** Aura uses hands-only ritual shots, with real-looking hands and natural nails. We also have real footage in `reference/ugc-ritu/` (real product in hand) that can be graded or cropped where it suits.
   - **Shilpa (Bloom) is allowed**, but her skin must be clean: no marks or blemish spots. Keep real skin texture and pores. Don't lighten her skin tone, don't add makeup, don't change her face shape. Reference: `reference/models/faces/shilpa-*.jpg`.
6. **Ingredients are only the real ones** (client's own ingredient list, `Ojasnoor/Ingredient Lists`; corrected 21 Dec after the meeting).
   - **Not in the products, never shown in images or text:** Saffron (the client: "Saffron is not in our Timeless Aura"; it exists only inside the Eladi complex and is never shown as an ingredient), Shatavari, Tulasi, Njavara rice. No saffron threads, no saffron spoon, no saffron props anywhere.
   - **Aura botanicals allowed:** Aloe (Aloesin, *Aloe barbadensis*) and turmeric root (tetrahydrocurcuminoids), both sparingly.
   - **Bloom botanicals allowed:** Edelweiss (*Leontopodium alpinum*, accurate, at most once) and centella leaves.
   - **Also on the list, if a frame needs one:** viola flowers, green tea leaves, licorice root.
   - **Default is product-forward:** light, stone, water, brass/kansa vessels, linen, no herbs. A pure light-and-stone frame is fine and often stronger.
   - **Edelweiss:** at most once in the Bloom set, as an accurate macro of the real alpine plant (grey-white woolly star bracts, a yellow centre cluster), with a small label, "Edelweiss", so people know what it is. Never generic decoration.
7. **Copy:**
   - Use only copy that already exists on the site, from the product templates in `ojasnoor-theme/templates/product.*.json`.
   - Never invent claims, percentages or results. Keep any `[X]` placeholders as they are.
   - Type is set in HTML/CSS: Instrument Sans for display, Nunito for body. Render it with headless Chromium (`out/_work/render.py` / `html/`).
8. **Output:** 1600×2000 (4:5) JPEG, quality 92, sRGB. Native resolution or ≤1.15× upscale. Sharp.

## 3. Gallery: 11 per product (both sets mirror each other)

| # | Frame | Aura (sun) | Bloom (moon) |
|---|---|---|---|
| 01 | Hero packshot | Bottle on a sandstone plinth, with jaali sun shadow across it and the background | Bottle on an indigo stone plinth, with moonlit jaali shadow and a still-water edge |
| 02 | Open pump + cap | Cap off, pump visible, low sun, crisp shadow | The same, in moonlight |
| 03 | Texture macro | A pale-golden cream swirl and pump bead on travertine in lattice light | Yellow fluid serum flowing and beading on dark glass or stone, with moon highlights |
| 04 | Hands ritual | Hands dispensing onto the fingertips in sun shadow (no face) | Shilpa, clean skin, eyes closed, serum on her cheek, moon jaali light (face crop, editorial) |
| 05 | Ingredients still life + callouts | Aloe and turmeric root at true scale; thin-line callouts | Edelweiss (labelled) and centella; thin-line callouts |
| 06 | Hero-ingredient macro | Aloe leaf cut open (gel) or turmeric root on brass, in a shaft of sun | One accurate edelweiss macro with moon rim light |
| 07 | Benefits panel (4 points) | The four benefit lines from the site, large type, product colour field | The same, for Bloom |
| 08 | Lifestyle in-scene | A morning vanity by the jaali window: brass, linen, a glass of water | A night vanity: diya, linen, the bottle |
| 09 | How to use (3 steps) | Steps from the site + a hands macro | Steps from the site + a hands or face macro |
| 10 | Ritual story | "By day, Aura. By night, Bloom." Both bottles, split sun/moon through the same jaali | The same frame (shared) or a mirrored composition |
| 11 | Texture on skin | A pale-golden cream smear on the back of a hand or cheek, real skin | A yellow fluid serum bead on skin |

The two-product home cards and the home showcase banners get cut from this same world afterwards, so the home page matches the PDP.
