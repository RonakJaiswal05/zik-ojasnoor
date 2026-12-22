# out22-real: real-bottle composite test round (22 Dec)

Four frames at 1600×2000, JPEG q92, plus `board.jpg`. Every bottle pixel comes from the real opencap studio photos. No AI model touched a bottle. The sets are empty Codex generations. Higgsfield was not used.

## Source frames
I looked at all 14 opencap frames and picked the sharpest straight-on frames without clutter:
- **Aura capped:** `oc-7429`. It is sharper than 7440. In 7431 the pump collar is dirty.
- **Aura with the pump open:** `oc-7432`.
- **Bloom with the pump open:** `oc-7422`. It is clean and has no cap in frame.
- **Bloom capped:** `oc-7428`. It has the same framing and scale as 7429, so the two pair together.
- I did not use the frames with the cap lying in front (7424–27, 7434–39).
- `bottle-studio-*` is on navy and Aura is clipped there, so I did not use it.

**Light direction (measured, not guessed):**
- A horizontal luminance profile across the bodies runs from 139 on the left to 171 on the right (7429). In 7422 it runs from 87 to 131.
- So the key light is soft, frontal and from the **right** of camera, not from the front-left.
- Every set was chosen or graded to match: brighter on the right, shadows falling to the left and back. The arch set (`alt-a`) was lit from the left, so it is mirrored. It contains no text.

## Cutout (`_work/cut22.py`)
1. A threshold plus `cv2.grabCut` (mask init) makes the first mask.
2. A matte is solved in a 7-px edge band, I = aF + (1−a)B, with F and B extended from inside and outside by normalised convolution.
3. The base's shadow side melts into the black paper, and the matte lost part of it. The bottle is a body of revolution shot straight on, so the lit right half of the lower 22% is mirrored onto the left. The bottom arc is made monotone, so the footprint ellipse is lowest at its centre.
4. The silhouette contour is smoothed: σ 1.4 px on the sides and up to 12 px at the base. It is re-rasterised with 4× supersampling, given a 0.6 px lens-soft edge and a 4% choke.
5. Edge colour is decontaminated: the interior colour is extended into the outer 2 px, so there is no charcoal fringe.
6. The black-studio rim is neutralised. In linear light the outer ~5.5% of the width is lifted by up to +28%, with a quadratic falloff, and the base by +10%.
7. I checked the edges at 200%: label edges, cap corners, the pump nozzle and the bases. There are no halos or jaggies. One exception: a 1–2 px dark speck stays where the Bloom pump stem enters the collar. That is the real gap.

## Sets (`_work/run22.sh`, `_work/sets/`)
- Codex CLI made 8 empty sets, 1122×1402, using text prompts only. No bottle was attached or generated.
- The prompts asked for a low eye-level camera, one large soft source from the right, no patterns and a single real prop.
- **Used:** `aura-a` (travertine plinth and turmeric root), `alt-a` (plaster arch niche and sandstone block, mirrored), `bloom-a` (blue-grey slate and one edelweiss), `pair-a` (limestone ledge and a warm-to-cool dusk wall).
- **Spare:** `aura-b` (aloe leaf), `alt-b` (curved wall and travertine drum), `bloom-b`, `pair-b`.
- **Set processing:**
  - Lanczos upscale to 1600×2000 and an unsharp mask (σ 1.2, 0.35).
  - Graded in linear light: gain 0.68–0.95, saturation 0.8 on the Aura sets so the warm sand doesn't push the ivory bottle toward green, a left-side falloff, and a vignette.

## Composite (`_work/comp22.py`, parameters in `_work/frames22.json`)
- **Bottle scaling:** INTER_AREA downscale, 0.67–0.91×, so no upscaling, then a σ 0.35 soften to match the set.
- **Global bottle adjustments only:**
  - Exposure: aura-hero ×1.28 (+0.36 EV), alt ×1.30, pair ×1.30, bloom ×0.80 (−0.32 EV).
  - White balance: Aura capped R/G/B 1.002/0.992/1.072; Aura open 1.058/0.989/0.939; Bloom 0.985/1/1.02.
- **Lighting integration:**
  - Surface bounce into the lower 16% of the bottle: up to +30% lift tinted by the stone, fading to 0 at the contact line so the very bottom stays occluded.
  - A light wrap of 18%, 2 px.
- **Shadows (multiplied on the set in linear light):**
  - A contact ellipse (0.92).
  - An occlusion ellipse (0.5).
  - A cast shadow: the real silhouette sheared back and left (kx 0.45, ky 0.10), with blur growing from 4 to 45 px and opacity fading with distance.
- **No reflection:** all surfaces are honed or matte stone.
- **Finish:** one grain layer over the whole frame, luma σ 0.010 plus a little chroma, so the bottle and set share the same noise.

## Colour lock (out/_work/colorlock.py measure, bottle masks in `_work/masks/`)

| Frame | Bottle | Lit-side Lab | Target (re-exposed ref) | ΔE00 |
|---|---|---|---|---|
| aura-hero | Aura (7429) | 73.61 / −1.06 / 13.10 | 73.61 / −3.48 / 10.85 | **3.57** |
| aura-hero-alt | Aura open (7432) | 76.87 / −1.96 / 11.67 | 76.87 / −3.61 / 11.25 | **2.09** |
| bloom-hero | Bloom open (7422) | 60.77 / −6.30 / −2.15 | 60.77 / −6.03 / −0.28 | **1.66** |
| pair | Bloom (7428) | 72.95 / −7.09 / −0.19 | 72.95 / −6.98 / −0.32 | **0.16** |
| pair | Aura (7429) | 73.98 / −1.06 / 13.10 | 73.98 / −3.50 / 10.90 | **3.57** |

All are under 4.
- **Why aura-hero is the highest:** 7429 is already 3.4 from the reference as shot, because it is yellower than the median. Without any shift it reads sage-green on warm stone. I spent most of the budget on a slight warm shift (a* −2.2 to −1.1, b* held).

## Honest weaknesses
- **aura-hero:**
  - In the shaded lower half the bottle still leans a little sage against the warm set. Its true albedo is a greenish ivory (ref a* −3), and the ΔE cap stops more correction.
  - The cast shadow is very soft and short, which is correct for a big soft source but gives little drama.
  - The wall is AI-generated and a touch too clean.
- **aura-hero-alt:**
  - The bottle is small in the niche (about 40% of the frame height), so the niche reads as a miniature set rather than a room.
  - The block top is almost edge-on while the bottle was shot from slightly higher. Only an expert would notice.
- **bloom-hero:**
  - This is the most "composited" frame. The bottle is lit as a studio product while the set is a dim moonlit room, with no cool rim or moon-side highlight on the bottle.
  - The edelweiss is AI-generated and botanically plausible: woolly bracts and a cluster of yellow capitula. It is a bit large and perfect.
- **pair:**
  - This is the strongest frame. The limestone texture is upscaled from 1122 px and is slightly softer than the bottles at 100%.
- **All frames:** the sets are Codex images (1.43× Lanczos upscale), not photographed plates. The bases rely on a mirrored or reconstructed silhouette on the shadow side.
