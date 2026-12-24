#!/usr/bin/env bash
cd "/c/Users/HP/OneDrive/Desktop/ZIK/Ojasnoor/ojasnoor website/asset-studio/out23/_work"
while IFS=$'\t' read -r n p src; do
  while [ "$(jobs -rp | wc -l)" -ge 7 ]; do sleep 3; done
  ./genedit.sh "$n" "$p" "$(cygpath -w "$(realpath ${src:-../_base/$n.jpg})")" &
  sleep 2
done < "${1:-jobs4.tsv}"
wait; echo ALLDONE
