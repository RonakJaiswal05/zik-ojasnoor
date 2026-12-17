# Verifier log (fast review, 14 Dec). Method: 100% view + 200% label crop; scale measured against known objects in the scene (real bottle 10.5 x 4.5 cm).
FAIL out/sets/santorini-v1.jpg | ghost label floating on the white wall (~x1000,y420), a labelfix paste artefact; the bottle is ivory/white yet the label reads MIDNIGHT BLOOM (Bloom must be powder blue); label too small to read at 200% | regenerate; labelfix must paste only inside the located bottle mask, and the bottle colour must match the product
FAIL out/sets/santorini-v2.jpg | oversized: the bottle (178 px) is ~2.5x the step riser (~70 px, ~16 cm) and half the amphora height, so it reads ~30-40 cm; ink navy/black, not maroon | bottle ≈0.6x the riser height (~65 px here), then re-run labelfix with luminance-only ink relight
FAIL out/sets/santorini-v3.jpg | oversized: the bottle (260 px) is about the lantern height (~30 cm lantern) and ~1.5x the cream bowl width, so it reads ~18-20 cm; label lines 2 and 4 smeared at 200% ("Tone Perfecting Serum", "Eladi-SpringSnow-TXA") | bottle ≈ half the lantern body height (~150 px); re-run labelfix
FAIL out/sets/santorini-v4.jpg | oversized: the bottle (211 px) is ~2.5x the step riser height, so it reads ~40 cm; label unreadable at 200%, ink navy | bottle ≈0.6x one riser; re-run labelfix
FAIL out/sets/crater-lake-v2.jpg | oversized: the bottle (236 px) spans ~4 deck planks (~12 cm each), so it reads ~45 cm | bottle ≈ 1 plank width tall (~65-80 px at that depth) or move it to the foreground at the correct ratio
FAIL out/sets/crater-lake-v3.jpg | label garbled (OjasNoor printed twice, top block nonsense); can-shaped bottle with no cap/body split; oversized vs the flower clusters and planks | discard; regenerate with shoot refs, then labelfix
FAIL out/sets/crater-lake-v4.jpg | oversized: the bottle (297 px) is ~3.3x the tealight glass (~6 cm), so it reads ~20 cm; also spans ~4 planks | bottle ≈1.75x the tealight height (~160 px); keep the composition, it is the strongest of the crater-lake set
FAIL out/sets/village-kitchen-v2.jpg | oversized vs the hands: the bottle (452 px) is longer than the whole hand from wrist to fingertip, so it reads ~17-20 cm (client rule: no bigger than palm length); label, ink and the milk-white cream in the bowl are otherwise good | scale the bottle to ~60% (≈270 px, about the length of the fingers plus the palm), keep everything else
FAIL out/sets/village-kitchen-v4.jpg | label garbled at 200%: "OjasNoor" missing the N, Devanagari ओजस · नूर malformed, "Firming Radiance Serum" and "Aloesin-Peptide" smeared; bottle slightly large vs the katoris | run labelfix (the located scale is only 0.21, so warp from the cut-out at 2x then downsample); bottle ≈1.5x the katori diameter in height
FAIL out/sets/boho-pergola-v1.jpg | ghost label floating in the right curtain (~x1060,y320), a labelfix artefact; the Bloom bottle has a second label printed on its cap; both bottles ~14 cm vs the ~40 cm tray | regenerate, or repaint the curtain from the raw generation; labelfix limited to the bottle mask; bottles ≈ a quarter of the tray length
FAIL out/aplus/aura-5-texture.jpg | otherwise excellent (label exact at 200%, maroon ink, milk-white opaque cream, real macro feel), but it is not 4:5-safe (SPEC C): the centre 1600x2000 crop cuts the brand to "OjasNo"/"Aloesin-Peptic", and the headline sits 25 px from the crop edge | move the bottle left so its right edge is ≤1760 px (or scale the photo ~0.9x anchored left), and start the text block at x ≥ 300 px; no regeneration needed. Evidence review/aura-5-texture-issue.png (the 4:5 crop)
## Round 2 (16:00-16:08): new READY files. Earlier lines for village-kitchen-v2 and santorini-v2 referred to the OLD files; the regenerated files (15:58/15:59) supersede them below.
PASS out/sets/village-kitchen-v2.jpg | regenerated: bottle ~0.6x the hand (wrist to fingertip), so true scale; all label lines correct, maroon ink; milk-white cream in the katori; hands natural
PASS out/sets/santorini-v2.jpg | regenerated: bottle ~0.66x the step riser, so true scale; powder blue; label exact and maroon; clean photographic texture
PASS out/sets/bricks-wall-v1.jpg | bottle ~1.5 brick courses (~12 cm), plausible; label correct at 300% incl. ओजस · नूर; warm real light
FAIL out/sets/bricks-wall-v2.jpg | label garbled at 200% ("TIMELESS AURA" and "Firming Radiance Serum" smeared, Devanagari malformed); bottle ~2 brick courses (~16 cm) | labelfix, plus scale the bottle to ~75%
FAIL out/sets/riad-merrakesh-v1.jpg | oversized: the bottle is ~2.5x the step riser, so it reads ~40 cm | bottle ≈0.6x one riser
FAIL out/sets/riad-merrakesh-v2.jpg | Devanagari garbled (reads "ओळस") and "Aloesin-Peptide" smeared at 300%; scale is OK (~0.8x the riser) | labelfix only; then it passes
FAIL out/sets/rajasthan-palace-v1.jpg | oversized: next to the balustrade and columns the bottle reads ~30+ cm | bottle ≤ half its current height
FAIL out/sets/rajasthan-palace-v2.jpg | oversized against the jharokha: the bottle is ~1/3 of the opening height and ~0.4x the colonnettes, so it reads ~40 cm (only the saffron agrees with true scale) | bottle ≈ 1/8 of the opening height
FAIL out/sets/rajasthan-palace-v4.jpg | bottle ~0.75x her face height (limit ~0.5); likeness to Ritu is only partial (narrower, older face, darker under-eyes than the comp card); no makeup, tone OK | shrink the bottle to ~0.5 face height (sits within her palm), regenerate with ritu-1/2 as strong face refs
FAIL out/sets/casa-di-amore-v1.jpg | bottles ~0.75x the adjacent terracotta vases, so they read ~20 cm; Bloom label lines are smeared at 200% | bottles ≈ 0.4x vase height, then labelfix
FAIL out/sets/casa-di-amore-v2.jpg | bottles ≈ vase height, so oversized against the vessels | as v1
FAIL out/sets/casa-di-amore-v3.jpg | bottles ≈ the neighbouring vase height, so oversized | as v1
FAIL out/sets/flames-v1.jpg | oversized: the bottle is ~1.7x a wall sconce and ~1/4 of the arch height, so it reads ~35-50 cm | bottle ≈ half a sconce's height
FAIL out/sets/flames-v2.jpg | same, ~1.6x a sconce | as v1
FAIL out/sets/flames-v3.jpg | same, ~2x a sconce | as v1
FAIL out/sets/shiv-temple-v1.jpg | oversized (~2x the temple step riser); bottle reads grey-white, not powder blue | bottle ≈0.5x a riser; Bloom must be powder blue
FAIL out/sets/shiv-temple-v2.jpg | MIDNIGHT BLOOM label on a WHITE bottle (must be powder blue); bottle ~1/2 the carved deity's height, so oversized | powder-blue bottle from the bloom-1/2 shoot refs at ~1/5 of the current size
PASS out/aplus/aura-6-pair.jpg | both labels exact and maroon; Aura blush ivory and Bloom powder blue; headline and bottles inside the 4:5 safe band; copy verbatim
FAIL out/aplus/bloom-1-ritual.jpg | lilac/violet petals on the slate are not Bloom ingredients (violets are allowed in the showcase only); otherwise it passes (label exact, 4:5 safe, copy from the PDP) | clone the 3 petals out, or swap them for an edelweiss bract
PASS out/aplus/bloom-5-texture.jpg | opaque milk-white cream (blue-lit, not gel or clear); headline inside the 4:5 band (~60 px margin, tight but safe); no bottle
PASS out/aplus/bloom-6-pair.jpg | labels exact and maroon, colours correct, all copy inside the 4:5 band, moon behind (Bloom night)
PASS out/showcase/aura-desktop.jpg | re-frame fixes round 1: bottle 50% H, frame and reflection survive the 1920 crop, copy side clean; label untouched from v4
FAIL out/showcase/bloom-desktop.jpg | ink now maroon and the moon is safe, but the left edelweiss petal still fades into a soft ghost where it crosses the bottle edge at label height (~x240,y650) | paste the raw v1 petal tip back over the bottle (occluder mask must include the petal tip; it was eroded away)
PASS out/showcase/bloom-mobile.jpg | v1: label exact and maroon, readable mirrored label in the water (correct flip), no ghost, bottom eases to #0b1733
FAIL out/pagebreaks/pb-home-wide.jpg | skin lightened: cheek L* ~49 vs ~19-32 in Shilpa's photos (pb-home-tall measures 34 and passes); likeness weaker (narrower nose and lips than the comp card) | regenerate with the pb-home-tall settings/refs, or grade the skin to the tall's tone
PASS out/pagebreaks/pb-home-tall.jpg | recognisably Shilpa (full lips, broad nose, deep tone, cheek L* ~34), no makeup, natural skin texture; works in the 4:5 grid slot
PASS out/pagebreaks/pb-ritual-wide.jpg | both labels exact; bottles plausible vs the katori and folded linen; calm left 55% for overlaid copy; safe at the 1920 crop (loses 136 px top and bottom)
PASS out/pagebreaks/pb-ritual-tall.jpg | same scene in 4:5, labels exact, scale consistent with the wide
PASS out/pagebreaks/pb-aura-a-wide.jpg | saffron + turmeric (Aura ingredients), crisp and photographic, calm left for copy, crop-safe
PASS out/pagebreaks/pb-aura-a-tall.jpg | same subject in 4:5, calm top for copy
FAIL out/pagebreaks/pb-bloom-wide.jpg | oversized against the bedside lamp: the bottle is taller than the lamp base and ~1.5x the shade width, so it reads ~25-30 cm; label and colour OK | bottle at ~55% of its current size, keep the composition
## Round 3 (16:05)
PASS out/aplus/bloom-2-why.jpg | centella + shatavari macros (both Bloom ingredients), crisp and photographic; all type inside the 4:5 band
FAIL out/aplus/bloom-3-ingredients.jpg | not 4:5-safe: the right callouts ("Bio-mimetic peptides / Vayahsthapana · age-sustaining", "Shatavari / Rasayana") run to x≈1930 of 2000, and the 4:5 crop cuts at 1800; the "Liposomal centella" label sits on its own dotted leader | move the right callout block to end at x ≤ 1760 and re-route the centella leader; the photo itself is good (label exact)
PASS out/gallery/aura-1-front.jpg | clean packshot, label exact and maroon, blush ivory, soft real shadow
FAIL out/gallery/aura-3-props.jpg | outpaint/edge-fill strips: the right ~80 px and bottom ~70 px are smeared padding (stone texture stops, see the bottom-right corner); props and scale otherwise fine (aloe, centella, milk-white cream) | crop inside the real pixels (≈1850 px square) and Lanczos up to 2000, or outpaint properly
PASS out/gallery/aura-4-texture.jpg | milk-white creamy swatch, label exact, real stone light
PASS out/gallery/bloom-1-front.jpg | clean packshot, powder blue, label exact incl. the faint French line
PASS out/gallery/bloom-4-texture.jpg | milk-white cream on a glass slab, bottle powder blue, label exact, plausible scale
PASS out/pagebreaks/pb-aura-b-tall.jpg | ivory cream swirl + saffron, photographic; calm space for copy
PASS out/pagebreaks/pb-aura-b-wide.jpg | same, calm left 45% for overlaid copy; safe at 1920 (dollop sits mid-height)
FAIL out/pagebreaks/pb-bloom-tall.jpg | oversized: the bottle is ~5x an edelweiss head and as tall as the lamp's brass base, so it reads ~18-20 cm | bottle at ~55-60% of its current size
FAIL out/pagebreaks/pb-ingredients-a-tall.jpg | the "serum" is a perfect glossy white egg/pearl on the leaf, which reads as a solid object, not a lotion (AI look) | replace it with a soft dollop with a peak and a smear trail, like pb-ingredients-b
FAIL out/pagebreaks/pb-ingredients-a-wide.jpg | same egg-shaped serum drop | same fix
PASS out/pagebreaks/pb-ingredients-b-tall.jpg | edelweiss + shatavari root + milk-white swipe, real texture, calm top
PASS out/pagebreaks/pb-ingredients-b-wide.jpg | same subject, calm right half for copy
FAIL out/pagebreaks/pb-story-1-tall.jpg | oversized: the bottle is as long as her whole hand; curry leaves are not an Aura ingredient; "Aloesin-Peptide" line smeared | bottle ≈0.55x hand length; swap the curry leaves for tulasi or centella; labelfix
FAIL out/pagebreaks/pb-story-1-wide.jpg | oversized (bottle longer than her hand, ~20 cm); "Aloesin-Pepdde" misspelt; curry leaves off-list | same fixes
FAIL out/pagebreaks/pb-story-2-tall.jpg | floating jasmine and marigold petals are not ingredients (jasmine is allowed in the showcase only) | swap for saffron threads or tulasi leaves / edelweiss on the water
FAIL out/pagebreaks/pb-story-2-wide.jpg | same off-list jasmine + marigold | same fix
FAIL out/sets/boho-pergola-v2.jpg | oversized: the bottles are ~2/3 the sofa cushion height and ~half the coffee-table leg height, so they read ~20-30 cm | bottles ≈ 1/4 of the table-leg height
FAIL out/sets/bricks-wall-v3.jpg | bottle ~0.77x her face height and about a full hand length (limit ~0.5 face, palm length); the face matches the rajasthan-v4 identity (partial Ritu likeness) | bottle at ~65% of its current size so it sits within the palm
FAIL out/sets/crater-lake-v1.jpg | oversized: ~4 plank widths tall, so it reads ~45 cm (old version) | as crater-lake-v4 fix
FAIL out/sets/flames-v4.jpg | Devanagari garbled ("ओळल"), oja mark malformed at 300%; scale reads plausible against the bokeh wall | labelfix only; then it passes
FAIL out/sets/rajasthan-palace-v3.jpg | oversized against the floor flagstones (~26 cm); label too small to verify | bottle ≈ 40% of its current height, or move it closer to the camera with true-scale props
FAIL out/sets/riad-merrakesh-v3.jpg | oversized: ~1.1x a step riser (~18 cm) | bottle ≈0.6x a riser
FAIL out/sets/roman-palace-v1.jpg | oversized against the floating flowers and the pool coping; floating pink flowers are not ingredients | bottle ≈ half its size; drop the flowers or use edelweiss
FAIL out/sets/roman-palace-v2.jpg | same | same
FAIL out/sets/roman-palace-v3.jpg | bottle ~2/3 of a hedge plant (~40 cm); pond full of roses/peonies (not ingredients) | regenerate at true scale without off-list flowers
FAIL out/sets/shiv-temple-v3.jpg | bottle ≈ a full temple step riser (~18 cm); colour unreadable | bottle ≈0.5x a riser, powder blue
FAIL out/sets/turkish-carpet-v1.jpg | oversized against the floor cushions and lanterns (~24 cm) | bottles at ~45% of their current size
FAIL out/sets/turkish-carpet-v2.jpg | bottles taller than her face height (foreground perspective does not account for it; ~19 cm vs her foot) | bottles at ~50%; also confirm the model is Shilpa (deep tone is right, likeness partial)
FAIL out/sets/village-kitchen-v1.jpg | oversized against the brass lota (~1.4x) and the turmeric bowl; label garbled at 200% | true scale + labelfix
FAIL out/sets/village-kitchen-v3.jpg | label garbled at 400% ("OjasNoor" broken, lines 1-2 nonsense); scale plausible | labelfix
NOTE casa-di-amore-v4..v6 are listed READY in logs/sets-b.md but the files no longer exist (renamed to v1-v3); not reviewed.
## Round 4 (16:10)
PASS out/aplus/aura-1-ritual.jpg | label exact and maroon, blush-ivory bottle at true scale against saffron threads; all copy found in the theme templates; type inside x 280-1640 (4:5-safe)
PASS out/aplus/aura-2-why.jpg | turmeric macro + milk-white cream swirl; copy from the theme; 4:5-safe
PASS out/aplus/aura-3-ingredients.jpg | saffron, turmeric, mandukaparni and aloe (all on the Aura list), label exact; callouts x 230-1770, inside the 4:5 band (tight on the left)
FAIL out/aplus/aura-4-howto.jpg | the serum on the cheek is a translucent glossy gel smear (skin shows through, beaded clear edge); it must read creamy opaque milk-white. The model reads as Shilpa (deep tone true, cheek L* ~25, no makeup) and the bottle is ~0.5x face, so both are fine | repaint the swipe as an opaque milk-white lotion (like gallery/aura-4-texture); keep everything else
PASS out/aplus/bloom-4-howto.jpg | recognisably Ritu (brows, nose, curls, mole), no makeup, natural skin; powder-blue bottle, label exact; copy from the PDP; 4:5-safe (bottle and type start at x≥260)
PASS out/gallery/bloom-3-props.jpg | edelweiss, cardamom (Eladi) and tulasi (all on the Bloom list), label exact, bottle ~3x an edelweiss head (true scale)
FAIL out/sets/boho-pergola-v3.jpg | both labels garbled at 300% ("TYMELESA ALIA", broken OjasNoor, Devanagari unreadable); the cheek "serum" is a flat pinkish disc like a sticker; the Bloom bottle by her foot reads ~0.75x foot length (oversized); the Shilpa likeness is good, with no makeup | labelfix both bottles, repaint the dab as a milk-white cream swipe, and shrink the floor bottle ~35%
FAIL out/sets/boho-pergola-v4.jpg | the bottles on the floor cushion read ~15-17 cm against the lanterns and sofa; labels unreadable at 200% | bottles at ~65% size, then labelfix
FAIL out/sets/bricks-wall-v4.jpg | label garbled at 250% ("TIMELESA AURA", Devanagari smeared); otherwise strong: recognisably Ritu, no makeup, bottle ~0.56x face (true scale) | labelfix only; then it passes
FAIL out/sets/turkish-carpet-v4.jpg | oversized (~16-18 cm against the brass tray and lanterns); the Aura bottle is pure white, not blush ivory | bottles at ~60% size; Aura bottle in blush ivory per shoot/aura-1
## Round 5 (16:12)
PASS out/cards/aura-card.jpg | 1600x2000 on #DBE7E8, centred; label exact at 100% incl. the faint sub-line, maroon ink, blush ivory
FAIL out/cards/aura-card-stage.jpg | the faint white sub-line under "Aloesin-Peptide" is missing (SPEC 1: keep as in the photo); otherwise clean on white | regenerate or derive from aura-card (as was done for bloom-card-stage) so the sub-line is kept
PASS out/cards/bloom-card.jpg | on #E8CDC4, centred, powder blue, label exact incl. the French sub-line; the darker cap-top rim matches shoot/bloom-1
PASS out/cards/bloom-card-stage.jpg | derived from bloom-card; clean key on pure white with no blush fringe at 200%, neutral shadow, label untouched
NOTE out/sets/bricks-wall-v5.jpg | marked SKIPPED-RESULT by sets-b and the file has been moved away; not reviewed
## Round 6 (16:18): re-review of files REPLACED after my verdict, plus a fresh line for every priority item. Later lines override earlier ones.
PASS out/showcase/bloom-desktop.jpg | (16:07 version) left edelweiss petal now solid and photographic at 300%, label exact, copy zone (right 55%) clean; violets allowed in the showcase per the ruling
PASS out/showcase/bloom-mobile.jpg | (16:07 version, replaces the stale approved copy) label exact at 200%, powder blue, reflection clean
PASS out/gallery/aura-3-props.jpg | (16:10 version) edge-fill strips gone: real stone texture runs to the right and bottom edges; aloe, centella and a bowl of milk-white cream; label exact; bottle warm off-white (cap L 83 a+5 b+2)
PASS out/gallery/bloom-3-props.jpg | (16:10 version, replaces the approved copy) edelweiss, cardamom (Eladi) and tulasi, label exact incl. the sub-line, true scale
PASS out/cards/aura-card-stage.jpg | (16:11 version) the faint sub-line is restored; label exact, centred 4:5 on pure white, soft shadow
PASS out/video/aura-1x1.mp4 | 1080x1080 H.264, 9.5 s, 30 fps; frames at 1 s steps are all from approved stills, labels clean except during the 0.7 s crossfades (expected ghosting); fades in and out to black. Note: it opens on the showcase still, so jasmine appears outside a showcase panel (coordinator to decide)
PASS out/video/bloom-1x1.mp4 | same spec; showcase (violets), bloom-2-dark, santorini-v2, bloom-4-texture; serum milk-white; clean
PASS out/aplus/bloom-1-ritual.jpg | (rev2, 16:06) off-list lilac petals removed; label exact, powder blue on a slate plinth; all copy in the theme; 4:5-safe (x 330-1710)
PASS out/aplus/aura-5-texture.jpg | (rev2, 16:07) the brand panel now sits inside x 220-1780, so the 4:5 crop keeps "OjasNoor" whole; creamy milk-white swirl; copy in the theme
PASS out/aplus/aura-1-ritual.jpg | latest version (16:00) unchanged since my 16:08 PASS
PASS out/aplus/aura-2-why.jpg | latest version (16:03) unchanged since PASS
PASS out/aplus/aura-3-ingredients.jpg | latest version (16:01) unchanged since PASS
FAIL out/aplus/aura-4-howto.jpg | latest version (16:06): the cheek serum is a translucent gel smear (skin shows through); Shilpa likeness, tone and bottle scale are fine | repaint the swipe as an opaque milk-white lotion
PASS out/aplus/bloom-2-why.jpg | latest version (16:02) unchanged since PASS
FAIL out/aplus/bloom-3-ingredients.jpg | latest version (16:02): the right callouts run to x≈1930, past the 4:5 crop at 1800 | pull the callouts to x ≤ 1760
PASS out/aplus/bloom-4-howto.jpg | latest version (15:59) unchanged since PASS (Ritu, no makeup, label exact)
PASS out/pagebreaks/pb-home-wide.jpg | (v2, 16:06) skin no longer lightened: cheek L* 31.8 (Shilpa range); recognisably Shilpa, eyes closed, no visible makeup; calm left 40% for the overlay; face stays in frame at the 1920 cover crop
FAIL out/pagebreaks/pb-story-1-wide.jpg | (v2, 16:07) curry leaves are still in the bottom-left (not an Aura ingredient); "Firming" renders as "Fiming" at 200%; maroon ink and bottle scale are now OK | swap the curry sprig for tulasi or centella and labelfix line 2
PASS out/sets/santorini-v4.jpg | (16:01 regen) bottle 0.6x step riser (true ~10.5 cm), powder blue, label exact at 220%, blue hour
PASS out/sets/crater-lake-v4.jpg | (16:05 regen) bottle ~1.7x the front votive glass; checked by width ratio (bottle 0.87x the glass width with the glass nearer the camera), so it reads as small tealight holders, which is plausible; label exact at 100%
FAIL out/sets/casa-di-amore-v4.jpg | (16:05) scale fine (0.42x vase), but both labels are garbled at 260% (line 1 smudged, Devanagari wrong) | labelfix both bottles
FAIL out/sets/rajasthan-palace-v4.jpg | (hands-only crop, 16:05) no face, so the model rule is moot and the scale reads true in the hand, but the label is garbled at 190% ("AUBA", "Alnesin", Devanagari wrong), plus 1.37x upscale softness | labelfix
FAIL out/sets/village-kitchen-v3.jpg | (16:08 "repaired") still garbled at 360%: line 1 unreadable, Devanagari wrong; scale fine | labelfix at native resolution or a closer framing
FAIL out/sets/crater-lake-v1.jpg | (16:08 regen) still oversized: the bottle is ~0.14x the dock width at its depth (dock ~1.5-2 m, so the bottle reads 21-29 cm) | bottle at ~45% size
FAIL out/sets/boho-pergola-v4.jpg | (16:09) bottles ~13-16 cm against the sofa seat height; labels garbled at 150% | bottles at ~70% size, then labelfix
FAIL out/sets/flames-v4.jpg | latest version (16:02) unchanged: Devanagari garbled | labelfix only
FAIL out/sets/roman-palace-v3.jpg | latest version unchanged: oversized + roses/peonies off-list | regenerate
FAIL out/sets/riad-merrakesh-v3.jpg | latest version unchanged: oversized (~1.1x a step riser) | bottle ≈0.6x a riser
FAIL out/sets/bricks-wall-v3.jpg | latest version unchanged: oversized in the hand (~0.77x face) | ~65% size
FAIL out/sets/bricks-wall-v4.jpg | latest version unchanged: label garbled; Ritu, no makeup and scale are good | labelfix only
FAIL out/sets/shiv-temple-v3.jpg | latest version unchanged: bottle ≈ a full step riser | ~50% size, powder blue
