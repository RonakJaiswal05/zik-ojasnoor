#!/usr/bin/env bash
cd "/c/Users/HP/OneDrive/Desktop/ZIK/Ojasnoor/ojasnoor website/asset-studio"
while IFS=$'\t' read -r n p; do
  while [ "$(jobs -rp | wc -l)" -ge 7 ]; do sleep 3; done
  out23/_work/gen.sh "$n" "$p" &
done < out23/_work/jobs2.tsv
wait; echo ALLDONE
