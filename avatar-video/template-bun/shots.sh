#!/bin/bash
# the last moment of every caption, from the rendered video -> review/cards-1.jpg ... (15 per sheet, in caption order). Look at every one.
set -e; cd "$(dirname "$0")"; F=$(ls ../../node_modules/@ffmpeg-installer/*/ffmpeg ../node_modules/@ffmpeg-installer/*/ffmpeg 2>/dev/null | head -1); mkdir -p review; rm -f review/f*.png review/cards-*.jpg
python3 -c "import json;print(*('%02d %s'%(i,t) for i,t in enumerate(json.load(open('music/plan.json'))['marks'])),sep='\n')" | xargs -P4 -L1 bash -c '"$0" -v error -y -ss $2 -i renders/silent.mp4 -frames:v 1 -vf scale=640:-1 review/f$1.png' "$F"
k=$(ls review/f*.png | wc -l); W=640; T=3x5; grep -q '^FORMAT = "9:16"' content.py && W=360 && T=5x3
for ((p=0; p*15<k; p++)); do "$F" -v error -y -start_number $((p*15)) -i review/f%02d.png -vf "scale=$W:-1,tile=$T:padding=6" -frames:v 1 -q:v 3 review/cards-$((p+1)).jpg; done; rm review/f*.png; echo "$k captions -> review/"
