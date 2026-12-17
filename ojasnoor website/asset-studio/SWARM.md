# SWARM rules (14 Dec): 6 generators + 1 verifier. HARD STOP 16:25.

Workspace: `C:\Users\HP\OneDrive\Desktop\ZIK\Ojasnoor\ojasnoor website\asset-studio\`
Read first: `SPEC.md` (packaging ground truth §1, brand rules §2, sizes §3, rules 3a–3e), then `STATE.md`.
Ground truth: the product photos in `shoot/` (aura-1..3, bloom-1..3).

## How to generate (Codex, ChatGPT image model)
```
codex exec --skip-git-repo-check --sandbox workspace-write -i <ref1.png> -i <ref2.png> "Use your image generation tool to create ... "
```
- Codex prints a `session id:` line. Its images land in `C:\Users\HP\.codex\generated_images\<session id>\*.png`.
  Copy them from THAT folder only. Other agents are generating at the same time, so never grab the "newest file".
- Run up to 3 codex calls in parallel (background them). Send 2–3 shoot photos as `-i` so the bottle comes out right.
- Bottle: a matte pill-shaped body with a tall cylindrical cap. Aura is blush-ivory; Bloom is powder blue. The maroon label reads exactly as in SPEC §1.
- **True scale**: the bottle is about 10.5 × 4.5 cm. It's about palm length in a hand, about half the face height next to a face, and small inside a set.
- **Serum**: an opaque, creamy, milk-white lotion. Never golden, honey-coloured, clear or a gel.
- **Models**: only Shilpa A and Ritu M R (`reference/models/*-compcard.png`; crop the face photos and use them as `-i`).
  Keep their real features and skin tone, with no lightening. NO MAKEUP. Simple ivory, sand or linen styling.
  Discard anything that isn't recognisably her. Never copy comp-card text or logos.
- Photographic realism: name a real camera and lens, natural light, fine grain. No AI gloss and no waxy skin.
- Label repair if a word is wrong: `out/_work/labelfix.py` (warps the real label on). Mask anything that overlaps the bottle
  (petals, fingers) so it isn't pasted over, and keep the ink maroon.
- Codex outputs are about 1100–1400 px. Deliver at the native size, or upscale at most 1.5× with Lanczos and a light unsharp mask.
- Because of the time limit: make **2 variations per asset**, keep the better one, and move on. Don't polish.

## Logging (to avoid write clashes, use YOUR OWN log file)
Append to `logs/<your-agent-name>.md`: `READY <path> | method | refs | notes`.
Write each READY line as soon as that file is saved. The verifier reviews READY files as they come.
If something is impossible in the time, write `SKIPPED <asset> | reason` and keep going.

## Stop
At **16:25** stop generating. Finish the file you're on, then report a short list of READY and SKIPPED files.
Only write inside your own output folder plus `logs/`. No Shopify uploads. Never delete other agents' files.
