#!/usr/bin/env bash
# usage: gen.sh <name> "<prompt>" [ref.png ...]
# Runs Codex image generation; copies the PNG from that run's session folder to out/_work/gen/<name>.png
set -u
cd "/c/Users/HP/OneDrive/Desktop/ZIK/Ojasnoor/ojasnoor website/asset-studio"
name="$1"; prompt="$2"; shift 2
args=()
for r in "$@"; do args+=(-i "$r"); done
log="out/_work/gen/$name.log"
if [ ${#args[@]} -gt 0 ]; then
  printf '%s' "$prompt" | codex exec --skip-git-repo-check --sandbox workspace-write "${args[@]}" > "$log" 2>&1   # -i is variadic: prompt via stdin
else
  codex exec --skip-git-repo-check --sandbox workspace-write "$prompt" > "$log" 2>&1
fi
sid=$(grep -oiE "session id: *[0-9a-f-]{36}" "$log" | head -1 | grep -oE "[0-9a-f-]{36}")
dir="/c/Users/HP/.codex/generated_images/$sid"
png=$(ls -t "$dir"/*.png 2>/dev/null | head -1)
if [ -n "$png" ]; then cp "$png" "out/_work/gen/$name.png"; echo "OK $name <- $png"; else echo "NO IMAGE for $name (sid=$sid)"; tail -20 "$log"; fi
