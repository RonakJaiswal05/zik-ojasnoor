#!/bin/bash
cd "$(dirname "$0")/noframe"
for n in aura-desktop aura-mobile bloom-desktop bloom-mobile; do
 ( printf '%s' "Use your image generation tool to EDIT the attached image $n.jpg. Remove ONLY the thin glowing rectangular neon light frame/border that stands behind the bottle. Where the frame was, continue the existing dark background, light glow and foliage naturally, as if the frame never existed. Keep EVERYTHING else exactly as it is: same bottle, same label text and logo, same plants, flowers, water, reflections, moon, colours, lighting, composition and aspect ratio. Do not add anything. Save the final image into the current directory as $n-noframe.png (copy it from wherever the tool writes it)." | codex exec --skip-git-repo-check --sandbox workspace-write -i "$n.jpg" > ../logs/noframe-$n.log 2>&1 ) &
done
wait
ls -la
