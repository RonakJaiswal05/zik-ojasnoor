# usage: ready.sh <slot> <shape> <refs> <notes> [fx fy]
cd "/c/Users/HP/OneDrive/Desktop/ZIK/Ojasnoor/ojasnoor website/asset-studio"
r=$(python out/pagebreaks/_work/fin.py out/pagebreaks/_raw/$1-$2.png out/pagebreaks/$1-$2.jpg $2 ${5:-.5} ${6:-.5})
echo "$r"
echo "READY out/pagebreaks/$1-$2.jpg | codex gen ($2 composed natively), crop+lanczos [$r] | $3 | $4" >> logs/pagebreaks.md
