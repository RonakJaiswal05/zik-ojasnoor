#!/usr/bin/env bash
# usage: upscale21.sh <in.png> <out.png>   Topaz "High Fidelity V2" (non-generative) to 1600x2000 via Higgsfield (2 credits).
set -u
cd "/c/Users/HP/OneDrive/Desktop/ZIK/Ojasnoor/ojasnoor website/asset-studio"
j=$(higgsfield generate create topaz_image --image "$1" --output_width 1600 --output_height 2000 --variant "High Fidelity V2" --wait --wait-timeout 15m --json 2>&1)
url=$(printf '%s' "$j" | python -c "import sys,json; d=json.load(sys.stdin); d=d[0] if isinstance(d,list) else d; print(d['result_url'])" 2>/dev/null)
if [ -z "$url" ]; then echo "UPSCALE FAILED $1"; printf '%s\n' "$j" | tail -5; exit 1; fi
curl -s -o "$2" "$url" && echo "OK $2"
