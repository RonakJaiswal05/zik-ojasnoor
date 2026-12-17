#!/usr/bin/env bash
# g.sh <name> "<prompt>" refs...  -> copies ALL pngs of that session to out/aplus/_aura/<name>-N.png
set -u
cd "/c/Users/HP/OneDrive/Desktop/ZIK/Ojasnoor/ojasnoor website/asset-studio"
name="$1"; prompt="$2"; shift 2
args=(); for r in "$@"; do args+=(-i "$r"); done
log="out/aplus/_aura/$name.log"
printf '%s' "$prompt" | codex exec --skip-git-repo-check --sandbox workspace-write "${args[@]}" > "$log" 2>&1
sid=$(grep -oiE "session id: *[0-9a-f-]{36}" "$log" | head -1 | grep -oE "[0-9a-f-]{36}")
dir="/c/Users/HP/.codex/generated_images/$sid"
n=0; for p in "$dir"/*.png; do [ -f "$p" ] || continue; n=$((n+1)); cp "$p" "out/aplus/_aura/$name-$n.png"; done
echo "$name: $n images (sid=$sid)"
