#!/bin/bash
# usage: gen.sh <name> <shape wide|tall> <promptfile> [refs...]
cd "/c/Users/HP/OneDrive/Desktop/ZIK/Ojasnoor/ojasnoor website/asset-studio"
name=$1; shape=$2; pf=$3; shift 3
args=()
for r in "$@"; do args+=(-i "$(cygpath -w "$(realpath "$r")")"); done
if [ "$shape" = wide ]; then
  fmt="FORMAT: a wide landscape 16:9 frame (generate at landscape size, e.g. 1536x1024 or wider), composed natively for a wide cinematic banner."
else
  fmt="FORMAT: a vertical portrait 4:5 frame (generate at portrait size, e.g. 1024x1280 or 1024x1536), composed natively for a tall vertical banner."
fi
common="STYLE: luxury skincare campaign photography, cinematic, editorial, shot on a real camera (named below), natural light, fine film grain, true-to-life textures, no AI gloss, no waxy skin, no CGI look. ABSOLUTELY NO TEXT, no letters, no watermark, no logo anywhere in the image other than the printed bottle label if a bottle is present. Do not write or edit any files in the workspace; just generate the image with your image generation tool (if a call fails, retry it)."
comp=""; [ -f "$pf.$shape" ] && comp=$(cat "$pf.$shape"); prompt="Use your image generation tool to create ONE photograph. $(cat "$pf") COMPOSITION: $comp $fmt $common"
log=out/pagebreaks/_work/$name-$shape.log
printf "%s" "$prompt" | codex exec --skip-git-repo-check --sandbox workspace-write -c approval_policy=never "${args[@]}" - > "$log" 2>&1
sid=$(grep -m1 -o 'session id: [0-9a-f-]*' "$log" | awk '{print $3}')
f=$(ls -t "$HOME/.codex/generated_images/$sid"/*.png 2>/dev/null | head -1)
if [ -n "$f" ]; then cp "$f" "out/pagebreaks/_raw/$name-$shape.png"; echo "OK $name-$shape $sid"; else echo "FAIL $name-$shape $sid"; fi
