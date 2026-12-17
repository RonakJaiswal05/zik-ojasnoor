# Google Flow: 1:1 product videos (Aura, Bloom)

Flow (Veo) renders 16:9 or 9:16. Generate **9:16** with the subject centred, then centre-crop to **1080×1080** with ffmpeg.
Use **Frames to Video**, with an approved still as the START frame. That keeps the bottle and label close to the real ones; keep camera motion small so the label doesn't melt.

Shared ending for every prompt:
"Photorealistic commercial product film, shot on ARRI Alexa with a 100mm macro lens, shallow depth of field, soft natural light, fine film grain. The bottle stays exactly as in the start frame: same shape, colour and label text, sharp and unchanged. No text overlays, no logos added, no people unless described. Slow, calm, premium pacing."

## Aura (warm gold)
A1. Start frame `approved/showcase/aura-mobile.jpg`.
"Slow push-in towards the serum bottle. Water droplets glisten and one slides down the bottle; golden light slowly sweeps across the scene from the left; tiny bubbles drift upward; gentle ripples on the dark water surface. The camera moves less than 10%."

A2. Start frame `approved/gallery/aura-1-front.jpg`.
"A woman's hand with natural, un-manicured nails enters from the right and presses the pump of the bottle once. A small dollop of opaque, creamy, milk-white lotion-like serum lands on her two fingertips. She lifts the fingers slightly to show the soft creamy texture. Warm soft daylight. The bottle stays still and in focus."

## Bloom (night blue)
B1. Start frame `approved/showcase/bloom-mobile.jpg`.
"Slow push-in towards the powder-blue serum bottle at night. Moonlight shimmers on the water, which ripples softly; edelweiss petals tremble in a light breeze; dew drops catch the light; thin mist drifts past. The camera moves less than 10%."

B2. Start frame `approved/gallery/bloom-1-front.jpg`.
"A woman's hand with natural nails presses the pump of the powder-blue bottle once. A small dollop of opaque, creamy, milk-white serum lands on her fingertips. Cool, calm evening light. The bottle stays still and in focus."

## Edit
Per product: clip 1 (8 s) then clip 2 (8 s), with a 0.5 s crossfade. Centre-crop to 1080×1080, H.264, no audio (or Flow's ambient sound, muted). Output: `out/video/<p>-flow-1x1.mp4`.
