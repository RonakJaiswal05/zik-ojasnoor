#!/usr/bin/env bash
# usage: gen.sh <name> <promptfile-line>  -> out23/_sets/<name>.png
set -u
cd "/c/Users/HP/OneDrive/Desktop/ZIK/Ojasnoor/ojasnoor website/asset-studio"
CODEX="/c/Users/HP/AppData/Local/Programs/OpenAI/Codex/bin/codex"
D=out23/_sets
name="$1"; prompt="$2"; log="$D/$name.log"
[ -f "$D/$name.png" ] && { echo "SKIP $name"; exit 0; }
printf '%s' "Use your image generation tool to create exactly one image, portrait 4:5. $prompt" | "$CODEX" exec --enable image_generation --skip-git-repo-check --sandbox workspace-write > "$log" 2>&1
sid=$(grep -oiE "session id: *[0-9a-f-]{36}" "$log" | head -1 | grep -oE "[0-9a-f-]{36}")
png=$(ls -t "/c/Users/HP/.codex/generated_images/$sid"/*.png 2>/dev/null | head -1)
if [ -n "$png" ]; then cp "$png" "$D/$name.png"; echo "OK $name"; else echo "NO IMAGE $name"; fi
