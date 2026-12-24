#!/usr/bin/env bash
# usage: genref.sh <name> "<prompt>" ref1.jpg [ref2.jpg]  -> out23/_scenes/<name>.png
set -u
cd "/c/Users/HP/OneDrive/Desktop/ZIK/Ojasnoor/ojasnoor website/asset-studio"
CODEX="/c/Users/HP/AppData/Local/Programs/OpenAI/Codex/bin/codex"
D=out23/_scenes; mkdir -p "$D"
name="$1"; prompt="$2"; shift 2; log="$D/$name.log"
[ -f "$D/$name.png" ] && { echo "SKIP $name"; exit 0; }
args=(); for r in "$@"; do args+=(-i "$r"); done
printf '%s' "Use your image generation tool to create exactly one photograph, portrait 4:5, using the attached product photo(s) as the exact reference for the bottle's shape, proportions, colour and material. $prompt" | "$CODEX" exec --enable image_generation "${args[@]}" --skip-git-repo-check --sandbox workspace-write > "$log" 2>&1
sid=$(grep -oiE "session id: *[0-9a-f-]{36}" "$log" | head -1 | grep -oE "[0-9a-f-]{36}")
png=$(ls -t "/c/Users/HP/.codex/generated_images/$sid"/*.png 2>/dev/null | head -1)
if [ -n "$png" ]; then cp "$png" "$D/$name.png"; echo "OK $name"; else echo "NO IMAGE $name"; fi
