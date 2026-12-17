#!/bin/bash
# usage: run.sh <set> <startver> <promptfile> ref...
SET=$1; START=$2; PF=$3; shift 3
AS="C:/Users/HP/OneDrive/Desktop/ZIK/Ojasnoor/ojasnoor website/asset-studio"
SB="C:/Users/HP/AppData/Local/Temp/claude/c4892cdab14b6feb/d18ed02d-2fb9-4c45-b3d3-71baa24203fb/scratchpad/sb"
cd "$AS"
ARGS=()
for r in "$@"; do ARGS+=(-i "$r"); done
LOG="$SB/$SET-$START.log"
cat "$PF" | codex exec --skip-git-repo-check --sandbox workspace-write "${ARGS[@]}" > "$LOG" 2>&1
SID=$(grep -m1 -i "session id:" "$LOG" | sed 's/.*session id: *//I' | tr -d '\r ')
DIR="/c/Users/HP/.codex/generated_images/$SID"
echo "SID=$SID"
python "$SB/save.py" "$DIR" "$AS/out/sets" "$SET" "$START" "$AS/logs/sets-b.md" "$(basename "$PF")"
