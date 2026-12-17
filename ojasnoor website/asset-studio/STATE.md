# STATE: where the asset pipeline stopped

The generator agent stopped on **11 Dec at about 18:10** because of a Claude billing error (subscription
"payment past due", HTTP 403), so it never wrote its own checkpoint. The coordinator rebuilt this file from the files on disk.

## Done
- Reference study: `reference/sites/*.png` and `reference/STUDY.md`.
- Cine City references: `reference/set-location/` (catalogue, plus 12 shortlisted sets in `sets/`).
- Cast models: `reference/models/shilpa-a-compcard.png` and `ritu-mr-compcard.png`.
- Showcase (bottle generated in-scene): 4 READY, 20 variants in `out/showcase/_variants/`.
  - The verifier approved `aura-mobile`, now in `approved/showcase/`.
  - `aura-desktop`, `bloom-desktop` and `bloom-mobile` failed; the fixes are in LOG.md:
    occlusion mask in labelfix, ink hue within ΔE00 ≤ 4, bottle at most 55% height with 140 px clear,
    moon inside the safe area, props left of 38% width, bloom-mobile switched to v1, props at true size.

## Set concepts: redo at true scale after the client's feedback (`out/sets/`)
| Set | Redone after 17:50 (true scale) | Still the old, oversized version |
|---|---|---|
| boho-pergola | v1 | v2, v3, v4 |
| crater-lake | v2, v3, v4 | v1 |
| santorini | v1–v4 | (none) |
| village-kitchen | v2, v4 | v1, v3 |
| rajasthan-palace | (none) | v1–v4 |
| turkish-carpet | (none: label repair was running when it stopped) | v1–v4 |

None of the redone sets has been marked READY or verified yet. There are no model shots with Shilpa or Ritu yet.

## Queue (in order)
1. Finish the six-set redo: true bottle scale (about 10.5 × 4.5 cm), with Shilpa or Ritu (no makeup, no distortion)
   in the model frames. Then the verifier reviews them, and the client sees them.
2. Showcase fixes (3 panels).
3. A+ images: 6 per product, d'you level, may use Shilpa and Ritu.
4. Page breaks: 10 images × wide and tall, designed for `sections/page-break.liquid` slots, mixed subjects.
5. Remaining 6 sets, then gallery (8), cards (4), clean cut-outs (2).
6. Two 1:1 product videos.

Rules: SPEC.md (sections 1–5, plus 3a–3e). Old `out/aplus/`, `out/gallery/` and `out/cards/` are the
REJECTED first versions; regenerate them, don't fix them.
