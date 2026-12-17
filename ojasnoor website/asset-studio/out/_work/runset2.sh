#!/usr/bin/env bash
cd "/c/Users/HP/OneDrive/Desktop/ZIK/Ojasnoor/ojasnoor website/asset-studio"; source out/_work/prompts6.sh
n="$1"; shift; prompt="$1"; shift
out/_work/gen.sh "$n" "Use your image generation tool to create this image. $ORDER $REAL $TRUE $prompt" "$@" > "out/_work/gen/$n.status" 2>&1
