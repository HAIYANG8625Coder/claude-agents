#!/bin/bash
# pictures of every card at its last moment -> review/cards-1.jpg ... (10 per sheet, card number = position)
set -e; cd "$(dirname "$0")"; export PATH="$HOME/.local/node/bin:$PATH"
F=$(ls ../../node_modules/@ffmpeg-installer/*/ffmpeg ../node_modules/@ffmpeg-installer/*/ffmpeg 2>/dev/null | head -1); mkdir -p review; rm -f review/*.png review/cards-*.jpg
ls -d seg/ch* | xargs -P3 -I{} bash -c 'cd {} && npx --yes hyperframes@0.9.33 snapshot --at $(python3 -c "import json;print(\",\".join(map(str,json.load(open(\"marks.json\")))))") > snap.log 2>&1'
k=0
for s in $(ls -d seg/ch* | sort -V); do
  D=$(grep -oE '/.*contact-sheet[^ ]*\.jpg' $s/snap.log | head -1 | xargs dirname)
  N=$(python3 -c "import json;print(len(json.load(open('$s/marks.json'))))")   # the tool adds one extra frame at the end: leave it out
  for f in $(ls $D/frame-*.png | sort -V | head -$N); do cp "$f" review/$(printf %02d $k).png; k=$((k+1)); done
done
W=960; T=2x5; grep -q '^FORMAT = "9:16"' content.py && W=400 && T=5x2
for ((p=0; p*10<k; p++)); do $F -v error -y -start_number $((p*10)) -i review/%02d.png -vf "scale=$W:-1,tile=$T:padding=12:color=black" -frames:v 1 -q:v 3 review/cards-$((p+1)).jpg; done
echo "$k cards -> review/"
