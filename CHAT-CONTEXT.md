# Chat context: OjasNoor product-page images and pre-launch page

This is a summary of the Claude Code chat that ended on 2026-12-24 on the home desktop. Read it with `HANDOFF.md`.

The raw chat log is not in this repo. It is 193 MB and contains the store password. It stays on this computer at:
`~/.claude/projects/C--Users-HP-OneDrive-Desktop-ZIK-Ojasnoor-ojasnoor-website/d18ed02d-....jsonl`

## Project
- **Theme:** custom Shopify theme "OjasNoor custom" (#152714117297, live) on `ojasnoor-cuqwacv5.myshopify.com`. The store is password-protected for development.
- **Client:** OjasNoor, Ayurvedic skincare (a Zik Digital client). There are two 30 mL serums:
  - **Oja Timeless Aura**: the AM serum. Warm ivory bottle, label "Aloesin-Peptide". The serum inside is a milky ivory-white lotion.
  - **Oja Midnight Bloom**: the PM serum. Matte powder-blue bottle, label "Eladi-SpringSnow-TXA". The serum inside is a pale buttery-yellow, slightly runny, translucent liquid.
- **Paths:**
  - Theme: `ojasnoor website/ojasnoor-theme`
  - Image work: `ojasnoor website/asset-studio/out23/`

## What the user asked for
1. **Product-page images.** Benefit images, ingredient images and product images in the style of **d'you (dyou.co)**:
   - products lying as if fallen, things balancing, two products in one frame;
   - at least 10 options per product per category;
   - very creative and vibrant.
2. **Fix the AI-looking model** in the Ritu images. Use only the real cast model, with no AI faces.
3. **Make them with Codex, not Canva.** Research d'you's full range and other brands first.
4. **Keep the bottle exact.** The user said: "the bottle should be accurate… you can enhance the color of it to match the background… but no changes to the silhouette or anything of the bottle."
5. **Make the bottle blend into the scene.** The user said earlier rounds looked "cropped and pasted… not blended", and "far more creative than what it is now… nowhere close to the d'you."

## What was built
- **Research.** `asset-studio/reference/web24/` covers 22 brands and includes `RECIPES.md` with 36 shot recipes. `reference/dyou-all/` covers the d'you range.
- **What d'you does:**
  - The product interacts physically with its own texture: oozing, pooling, buried in a swirl, stacked with filling.
  - Tight crops.
  - Clean single-colour sets.
  - Giant real ingredients.
- **Generic podium, silk and splash CGI was rejected.**
- **Round 2 (current), with boards in `out23/BOARDS2/`:**
  - **12 creative concepts per serum** (`cre.py`, c01–c12):
    - c01: a drip from the pump;
    - c02: the bottle in a top-down pool of serum;
    - c03: two bottles stacked like a macaron with serum filling;
    - c04: sunk in a soft-serve swirl;
    - c05: a sky (sunrise for Aura, dusk and moon for Bloom);
    - c06: a giant turmeric root (Aura) or edelweiss (Bloom);
    - c07: a drop falling onto a swatch;
    - c08: balanced on a pearl or droplet;
    - c09: aloe gel on the cap (Aura) or crushed ice (Bloom);
    - c10: the Aura and Bloom pair;
    - c11: half-submerged;
    - c12: a brush-stroke swatch.
  - **10 benefit tiles per serum.** tiles2 tb1–tb9 plus the earlier real Ritu tile.
  - **9 ingredient tiles per serum.** tiles2 ti1–ti8 plus the earlier synergy tile. This is one short of 10.
  - **Earlier scenes, relit:** 20 for Aura and 19 for Bloom.
  - **9 real Ritu crops** in `out23/model/`.

## How the images are made (scripts in `out23/_work/`)
1. **Place the real bottles.** `kit.py` puts the cut-out bottle photos on a simple background. It records each bottle layer to `_masks/<name>.pkl`. These files are gitignored and can be rebuilt.
2. **Codex edits the scene.** The command is `codex exec --enable image_generation -i <base>`. The prompt tells it to keep the bottles exactly where they are. It may relight them and add serum touching them. `runc.sh` runs a tsv of jobs, 7 at a time, with 3 retries.
3. **`harm2.py` puts the exact bottle back.** For each bottle it does four things:
   - **Registers it with SIFT and RANSAC, as a similarity transform only.** The bottle can move, scale and rotate but never change shape. Scale must stay within 0.75–1.33, rotation within 8°, and movement within 160 px.
   - **Relights the real pixels with Codex's lighting.** It uses the low-frequency lighting ratio, with the colour shift capped at TINT=0.35 so Bloom stays blue and Aura stays ivory.
   - **Keeps only large objects in front of the bottle** (satin, gel), and only where they cover the bottle's interior, so the outline stays exact.
   - **Composites the result.**
4. **`tiles2.py type`** renders the brand type over the tiles with Playwright, in Instrument Sans and Nunito.
5. **`sheet.py`** makes the contact sheets.

## Problems fixed along the way
- Whole-image ECC alignment produced ghost bottles. It was replaced by per-bottle SIFT alignment.
- In scenes with two identical bottles, SIFT matched the wrong one. Fixed by limiting scale, rotation and movement.
- The relight turned Bloom almost white. Fixed with the colour cap (TINT).
- Codex sometimes failed with "only 0 images available". Fixed with a retry loop.

## Known issues
- In `aura-c01`, the drip was lost (ivory serum on the ivory bottle).
- The khadira/asana wood is Codex's version of those woods. The client should confirm it looks right.
- Bloom has no real model footage. The live Bloom model images are AI faces.

## Earlier work in the same chat
- **Pre-launch waitlist on the Shopify password page:**
  - Files: `layout/password.liquid`, `sections/main-password.liquid`, `snippets/pl-waitlist.liquid`, `assets/password.css`, `templates/password.json`, `templates/page.prelaunch.json`.
  - The waitlist is email only. Each signup creates a customer tagged `waitlist`. There is also a password field for staff.
  - The page shows no products before launch. It uses the bottle silhouettes `pl-sil-aura.png` and `pl-sil-bloom.png`.
- **Still to do:** a polish and web-design-guidelines audit. The client must confirm the discount % and the "16 botanicals" count.

## Standing rules
- Never enter or store passwords. The user does all sign-ins and approvals.
- Prices stay ₹0.
- Do not invent INCI, clinical figures, reviews, claims or percentages. Use only copy already on the site.
- Brand fonts only: Instrument Sans and Nunito.
- Use only the cast model. No AI faces. Keep the true bottle colour and scale.
- Pull the live theme before pushing. Push with `--only`.
- Upload nothing to the live store without the user's go-ahead.
- Ask before downloading files or spending Higgsfield credits.
- Sync daily work to `wip` only. Publish only when the user says "publish" or "go live".

## Where it stands
The round-2 boards were sent. Next, the user either picks images for the gallery, which then go to Shopify (`ojn28-gal-*`) after a go-ahead, or asks to push the concepts further.
