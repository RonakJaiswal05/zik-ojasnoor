# Direction round, 21 Dec 2026: "Same window, two lights"

Six key frames to approve before the 22-image rollout. This round is for approval only: nothing was uploaded to Shopify, the theme wasn't touched and git wasn't touched.

## Outputs

| File | What it is |
|---|---|
| `aura-01-hero.jpg` | Aura hero |
| `aura-03-texture.jpg` | Aura texture |
| `bloom-01-hero.jpg` | Bloom hero |
| `bloom-03-texture.jpg` | Bloom texture |
| `bloom-04-shilpa.jpg` | Shilpa |
| `pair-10-ritual.jpg` | Ritual pair |
| `qa-bottles.jpg` | Every bottle crop beside the reference crop, with lit-side Lab, swatches and ΔE00 before and after |
| `direction-board.jpg` | The six frames in a 3×2 grid, 2400×2182 |
| `_variants/raw/` | Every Codex generation, with its `.log` |
| `_variants/up/` | The Topaz upscales of the picks |
| `_variants/proc/` | Intermediates: `*-cl` colour lock, `*-lf` label, `*-rf` reflection, `*-mask` bottle masks, `*-lfdbg` before/after label crops |
| `_work/` | Contact sheets, the QA script and `qa-bottles.json` |

The six frames are 1600×2000 JPEG at quality 92, sRGB with an embedded ICC profile, and 4:4:4 chroma.

No saffron, Tulasi, Njavara or Shatavari appears in any frame or prompt. The coordinator's corrections reached me mid-round. I checked every variant already generated: none had saffron props. I also removed the word "saffron" from every prompt, including colour words: the Aura palette now reads "turmeric gold" and Bloom's serum reads "lemon-yellow". `DIRECTION-21Dec.md` §2.6 was rewritten to match the client's ingredient list, and table rows 05 and 06 were updated to match.

## Pipeline (reusable for the rollout)

All scripts are in `out/_work/`.

1. **Jaali master.** I generated one master photo of the carved sandstone jaali first (`_work/jaali-master.png`): a pointed arch with an 8-point-star and cross lattice. Every prompt attaches it, so every frame shows the same window pattern.
2. **Generation: `gen21.sh` + `prompts21.sh` + `run21.sh`.** Codex CLI image generation, with real opencap studio photos attached as references.
   - Aura cap on: `oc-7440`, `oc-7429`. Aura pump: `oc-7432`, `oc-7434`.
   - Bloom cap on: `oc-7421`, `oc-7428`. Bloom pump: `oc-7422`, `oc-7425`.
   - Shilpa: `shilpa-1`, `shilpa-2`.
   - Codex returns 1122×1402 only.
3. **Upscale: `upscale21.sh`.** Higgsfield Topaz "High Fidelity V2" takes the frame to 1600×2000.
   - It is a non-generative upscale, 1.43×. That is above the ≤1.15× rule, because Codex can't output larger. The 100% crops are sharp and show no invented detail.
   - The real label is applied after the upscale, so the print is never upscaled.
   - Cost: 2 credits per frame, 8 upscales, 16 credits. The account had credits already: 1619.49 before, 1603.49 after. Nothing was bought.
4. **Colour lock: `colorlock.py`, new.**
   - Mask: GrabCut inside a bbox, or a mask PNG you pass in.
   - Measure: the lit side is the upper 45% of L\* inside the eroded mask, with label ink and speculars removed. Its median Lab is compared with the reference albedo re-exposed to the same L\*, so only hue and chroma count.
   - Correct: one hue rotation plus one chroma ratio in LCh, with L untouched. Low-chroma highlights barely move, so they never turn cyan. Core shadows get 45% of the correction, so they keep some scene bounce.
   - Default: it keeps just enough of the scene's light tint to land at ΔE00 ≈ 3.5 (`--aim`), always within the 4.0 limit. A full lock (`--keep 0`) turned the bottles grey and pasted-looking in the golden scenes.
   - Usage: `python colorlock.py fix in out aura|bloom --bbox x0,y0,x1,y1 [--aim 3.5] [--save-mask m.png]`. It prints ΔE before and after. `measure` and `ref` subcommands are also available.
5. **Real label: `labelfix21.py`, new; replaces `labelfix.py` for these frames.**
   - Why the old script failed: on the first frame, `labelfix.py` left ghost double text under the jaali shadows (its occlusion test treated the shadows as occluders), turned the ink navy-purple, and misaligned the print by a few pixels.
   - Reference: the label crop from `oc-7440` (Aura) or `oc-7421` (Bloom), turned into an ink-reflectance layer (photo ÷ text-free plastic).
   - Alignment: SIFT on the label only, then a homography and an ECC refinement.
   - The model's own lettering is removed with a Telea inpaint, limited to the bottle body.
   - The real print is applied as a multiplier, so the scene's light and lattice shadows shade it. Every label in the finals is real pixels, including the pale sub-line, which the model usually leaves out.
6. **Water reflection: `reflfix21.py`, new.** It rebuilds the reflection from the fixed bottle, mirrored and passed through a low-frequency gain map measured from the generated reflection. The reflected label is the real print, vertically mirrored. Used on bloom-01.

## Reference colour (measured; also in `out/_work/colorlock_ref.json`)

The reference is the lit-side median Lab of each bottle as shot, taken from the opencap frames on dark charcoal paper. CIELAB D65 from sRGB.

| Product | Frames | Reference Lab | Spread across frames |
|---|---|---|---|
| Aura | oc-7429, 7431, 7432, 7434, 7435, 7436, 7439, 7440 | **L 62.7, a\* −3.06, b\* +9.53** (warm ivory cream) | b\* ranges +7.1 to +15.8 by session; max frame-to-median ΔE00 is 5.6 (the oc-7429/7431 session is yellower) |
| Bloom | oc-7421, 7422, 7424, 7425, 7427, 7428 | **L 66.3, a\* −6.46, b\* −0.30** | max frame-to-median ΔE00 is 2.4 |

The backdrop reads L\* 12–16 with |a\*| and |b\*| ≤ 2.8.

I tried white-balancing each frame on the backdrop and rejected it. The correction is amplified about 5× from an L\*14 backdrop to an L\*65 bottle. It turns Aura pink-peach (a\* +3) and Bloom almost grey (C\* 2.4), which contradicts both the photos and the brief. So the paper is a slightly cool slate, not a neutral target.

`shoot/*` and `bottle-studio-*` aren't used for colour. They sit on a navy backdrop (b\* −3 to −5), and Aura is clipped there (L\* 88–90): that is where the old "pink-white Aura" came from. Under that light, Bloom measures b\* −11.

**Open point.** The opencap Bloom is a soft blue-grey with an aqua lean (hue ≈ 183°). The navy-backdrop shoot shows a bluer powder blue. If the client sees the physical bottle as bluer than the opencap photos, set the Bloom reference from a neutral-light photo of the bottle.

## Per frame

### aura-01-hero (pick: v2 of 4)

- **Shows:** the cream bottle, cap on, on a carved sandstone plinth. Hard morning sun throws a crisp lattice over the plinth and the cap. The jaali itself glows softly out of focus at the upper left, establishing "the window".
- **Other variants:** v1 had a strong wall pattern but almost no lattice on the bottle. v3 had the bottle too small. v4 was close but flatter.
- **Colour lock:** ΔE00 **14.97 → 3.32**. Lit Lab went from (77.7, +7.1, +34.0) to (77.4, −2.2, +15.3).
- **Label:** real (labelfix21). 253 SIFT inliers.

### aura-03-texture (pick: v5 of 7)

- **Shows:** a coin-sized pool of opaque, silky, pale-golden lotion and a small pearl on travertine in crisp lattice sun. The pump bottle stands behind on the right with a bead of lotion on the spout.
- **Other variants:**
  - Round 1 (v1–v4) read as stiff buttercream or frosting, which is the wrong texture for a serum. v3 also had a tilted bottle floating with no support.
  - I regenerated with "lotion that settles, never holds a peak", to match the bead in the `ugc-ritu/p1-*` on-skin frames. v6 (finger swipe) and v7 (three dabs) were the alternatives.
- **Colour lock:** ΔE00 **16.01 → 3.45**.
- **Label:** real.

### bloom-01-hero (pick: v2 of 4)

- **Shows:** the bottle on a dark indigo stone plinth. The same jaali glows pale moon-blue in the background, a soft lattice falls over the plinth and the cap, and a small brass diya flame sits at the lower left. A still black pool in front carries the reflection.
- **Pairing:** it mirrors aura-01 directly.
- **Reflection:** the model had drawn its own mirrored lettering. It was rebuilt from the fixed bottle, so the reflected print is the real label, vertically flipped (`reflfix21.py`).
- **Colour lock:** ΔE00 **8.08 → 3.54**.
- **Label:** real.

### bloom-03-texture (pick: v4 of 4)

- **Shows:** a flowing smear and beads of serum on dark slate in soft moonlit lattice. The serum is yellow, translucent and glossy, clearly more liquid than Aura's lotion. The Bloom pump bottle stands on the right.
- **Other variants:** v1 was too amber/oily. v2 had the bottle floating at a tilt. v3 had no bottle and a gel-like ribbon.
- **Colour lock:** ΔE00 **8.63 → 3.64**.
- **Label:** real, including the pale French sub-line.

### bloom-04-shilpa (pick: v9 of 9 + 2 edit attempts)

- **Shows:** Shilpa in near profile, eyes closed. Soft moonlit lattice falls on her cheek, jaw and neck, with a dark garment and an indigo background. A short glossy swipe of yellow serum sits on the outer cheekbone. Skin is clean, with real pores at 100%, no makeup and her own deep skin tone.
- **Rejected along the way:**
  - v1–v4: the lattice rendered as chalky white "stencil paint" on the skin, which looked AI.
  - I regenerated with "soft-edged moonlight, lit openings are her own skin a little brighter, never white". v5 had a drip with a trail that read as a tear. v6 (a round bead under the eye) also read as a tear. v7 showed a woven-fabric texture in the skin at 100%.
  - v6e1 and v6e2 were Codex edits of v6. They introduced a crackle/reptile skin texture at 100%, so I rejected them. `v6p` is a manual patch attempt, not used.
- **Pick:** v9 places the serum away from the eye.
- **No colour lock:** there is no bottle in this frame.

### pair-10-ritual (pick: v5 of 7)

- **Shows:** one frame made of two honest halves.
  - Left: warm sandstone, a hard golden lattice and Aura.
  - Right: the same wall in indigo moonlight, a softer lattice, Bloom, and a diya at the far right edge.
  - The light comes from the same direction on both sides, only its colour and hardness change. Each bottle carries the lattice and casts its own shadow to the right.
- **Other variants:** v1–v4 were round 1.
  - v1: the bottles stood in front of a backlit jaali but were front-lit, which is physically inconsistent.
  - v2: a diptych with no shadows on the bottles, so they looked pasted.
  - v3: dusk rather than moon.
  - v4: bottles too small.
  - v6: sun and moon both in the jaali, a cliché, with front-lit bottles.
  - v7: an overhead angle.
- **Colour lock:** Aura **10.89 → 3.69**, Bloom **6.58 → 3.58**.
- **Labels:** both real.

## Frames I'm not fully happy with

- **bloom-04-shilpa**
  - The lattice highlights on her neck and cheek still lean whitish-grey. They read as light, not paint, but a real photo would show more of her skin colour in the lit openings.
  - Likeness to Shilpa is close but not certain, since the generation is AI. The client should confirm it's her.
- **Aura in the golden scenes (aura-01, aura-03, pair-10 left)**
  - With the lock, Aura reads as cool ivory against the orange stone, especially in pair-10. That is the cost of locking albedo under hard golden sun.
  - If the client wants it warmer, the only lever within the rule is a higher `--aim`. The spread between the opencap sessions (b\* +7 to +16) means a warmer Aura reference would also be defensible, but that is a client call.
- **Upscale ratio:** 1.43× is above the ≤1.15× rule, as explained in pipeline step 3.
- **Bloom reference hue:** see the open point under "Reference colour" above.
