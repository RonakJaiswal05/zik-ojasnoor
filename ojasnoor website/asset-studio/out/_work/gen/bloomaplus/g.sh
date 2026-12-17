#!/usr/bin/env bash
# usage: g.sh <name> "<prompt>" ref...   copies ALL images of this codex session to bloomaplus/<name>-N.png
set -u
cd "/c/Users/HP/OneDrive/Desktop/ZIK/Ojasnoor/ojasnoor website/asset-studio"
name="$1"; prompt="$2"; shift 2
args=(); for r in "$@"; do args+=(-i "$r"); done
D=out/_work/gen/bloomaplus; log="$D/$name.log"
printf '%s' "$prompt" | codex exec --skip-git-repo-check --sandbox workspace-write "${args[@]}" > "$log" 2>&1
sid=$(grep -oiE "session id: *[0-9a-f-]{36}" "$log" | head -1 | grep -oE "[0-9a-f-]{36}")
dir="/c/Users/HP/.codex/generated_images/$sid"; n=0
for p in $(ls -tr "$dir"/*.png 2>/dev/null); do n=$((n+1)); cp "$p" "$D/$name-$n.png"; done
echo "DONE $name sid=$sid images=$n"
