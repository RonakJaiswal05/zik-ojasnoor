# HANDOFF — OjasNoor

Updated 2026-12-24 (desktop).

## What we did
- **Product-page images, round 2**, d'you-style, in `ojasnoor website/asset-studio/out23/`.
  - The bottle shape and label are pixel-exact from the studio photo. Codex only relights the bottle so it blends into the scene.
  - Boards to review are in `out23/BOARDS2/`:
    - Aura: 12 creative / 20 relit scenes / 10 benefits / 9 ingredients.
    - Bloom: 12 / 19 / 10 / 9.
  - Finals are in `out23/final/`. Benefit and ingredient tiles with type are in `out23/benefits2/` and `out23/ingredients2/`. Ritu model crops are in `out23/model/`.
- **Pre-launch / password page** (theme, not yet pushed live):
  - `layout/password.liquid`, `sections/main-password.liquid`, `snippets/pl-waitlist.liquid`, `assets/password.css`, `templates/password.json`, `templates/page.prelaunch.json`.

## Pipeline (scripts in `out23/_work/`)
1. `cre.py` or `tiles2.py bases` places the real bottles (`kit.py`). This writes `_base/*.jpg`, a jobs tsv and `_masks/*.pkl`.
2. `runc.sh jobsN.tsv` runs Codex image edits, 7 in parallel. Output goes to `_harm/*.png`.
3. `python harm2.py <names>` registers the exact bottle (SIFT similarity only), relights it with the AI's low-frequency light (chroma cap TINT=0.35), and keeps large AI occluders. Output goes to `final/`, with debug images in `test/`.
4. `python tiles2.py type` renders brand type over the tiles (Playwright).
5. `sheet.py "<glob>" out cols w` makes contact sheets.

`_masks/*.pkl` (~500 MB) is **not on GitHub**; it's gitignored. Re-run step 1 to rebuild it before running harm2 on the other computer.

## What's next
- Waiting on the client/user to pick images from the BOARDS2 boards. Then upload the picks to the Shopify gallery (`ojn28-gal-*`), **only after a go-ahead**.
- Ingredient tiles are 9 per serum, one short of 10. Add one more with tiles2 if asked.
- Known flaw: in `aura-c01` the drip was lost (ivory serum on the ivory bottle).
- Have the client confirm the khadira/asana wood looks right.
- Bloom has no real model footage. The live Bloom model images are AI faces.
- Pre-launch page: polish plus a web-design-guidelines audit. Client to confirm the discount % and the "16 botanicals" count.

## Rules
- Prices stay ₹0.
- No invented claims or INCI.
- Brand fonts only.
- Pull live before a theme push; push with `--only`.
- Never push to main.
