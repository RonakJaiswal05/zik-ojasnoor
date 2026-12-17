cd "/c/Users/HP/OneDrive/Desktop/ZIK/Ojasnoor/ojasnoor website/asset-studio"
cat out/pagebreaks/_work/queue.txt | xargs -P 3 -L 1 bash out/pagebreaks/_work/gen.sh
