#!/bin/bash
# usage: gen.sh <name> <promptfile> <ref1> [ref2...]
A="C:/Users/HP/OneDrive/Desktop/ZIK/Ojasnoor/ojasnoor website/asset-studio"; OUT="C:/Users/HP/AppData/Local/Temp/claude/c4892cdab14b6feb/d18ed02d-2fb9-4c45-b3d3-71baa24203fb/scratchpad/sa/cand"
S="C:/Users/HP/AppData/Local/Temp/claude/c4892cdab14b6feb/d18ed02d-2fb9-4c45-b3d3-71baa24203fb/scratchpad/sa"
name=$1; pf=$2; shift 2
args=()
for r in "$@"; do args+=(-i "$A/$r"); done
cd "$A"
timeout 900 codex exec --skip-git-repo-check --sandbox workspace-write "${args[@]}" > "$S/$name.log" 2>&1 < "$S/$pf"
sid=$(grep -m1 -o 'session id: [0-9a-f-]*' "$S/$name.log" | awk '{print $3}')
echo "SID $sid" >> "$S/$name.log"
d="C:/Users/HP/.codex/generated_images/$sid"
png=$(ls -t "$d"/*.png 2>/dev/null | head -1)
if [ -z "$png" ]; then echo "$name NOIMG $sid" >> "$S/status.txt"; exit 1; fi
cp "$A/out/sets/$name.jpg" "$S/bak/$name.$(date +%H%M%S).jpg" 2>/dev/null; cp "$png" "$S/$name.png"
python "$S/crop.py" "$S/$name.png" "$OUT/$name.jpg" && echo "$name DONE $sid $png" >> "$S/status.txt"
