#!/usr/bin/env bash
# usage: shot.sh <name> <url> <w,h>
CH="$LOCALAPPDATA/ms-playwright/chromium-1255/chrome-win64/chrome.exe"
R="C:/Users/HP/OneDrive/Desktop/ZIK/Ojasnoor/ojasnoor website/asset-studio/reference/sites"
timeout 90 "$CH" --headless=new --hide-scrollbars --disable-gpu --virtual-time-budget=8000 --window-size=$3 --screenshot="$R/$1.png" "$2" >/dev/null 2>&1
echo "$1 $(stat -c %s "$R/$1.png" 2>/dev/null)"
