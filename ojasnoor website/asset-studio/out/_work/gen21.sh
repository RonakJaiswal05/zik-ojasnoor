#!/usr/bin/env bash
# usage: gen21.sh <name> "<prompt>" [ref ...]   -> out21-direction/_variants/raw/<name>.png (+ .log)
# Codex image generation with real reference photos attached (-i). Same mechanism as gen.sh, separate output dir.
set -u
cd "/c/Users/HP/OneDrive/Desktop/ZIK/Ojasnoor/ojasnoor website/asset-studio"
CODEX="/c/Users/HP/AppData/Local/Programs/OpenAI/Codex/bin/codex"
D=out21-direction/_variants/raw; mkdir -p "$D"
name="$1"; prompt="$2"; shift 2
args=(); for r in "$@"; do args+=(-i "$r"); done
log="$D/$name.log"
printf '%s' "Use your image generation tool to create exactly one image. $prompt" | "$CODEX" exec --skip-git-repo-check --sandbox workspace-write "${args[@]}" > "$log" 2>&1
sid=$(grep -oiE "session id: *[0-9a-f-]{36}" "$log" | head -1 | grep -oE "[0-9a-f-]{36}")
dir="/c/Users/HP/.codex/generated_images/$sid"
png=$(ls -t "$dir"/*.png 2>/dev/null | head -1)
if [ -n "$png" ]; then cp "$png" "$D/$name.png"; echo "OK $name"; else echo "NO IMAGE $name (sid=$sid)"; tail -5 "$log"; fi
