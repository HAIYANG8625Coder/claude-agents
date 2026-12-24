#!/bin/bash
# check every chapter, render it, join them and add the voice -> renders/<folder name>.mp4
#   bash render.sh                      everything          bash render.sh seg/ch2 seg/ch3   only these, then join again
#   CHECK=1 bash render.sh              check only          PREVIEW=1 bash render.sh          silent video from estimated times
set -e; cd "$(dirname "$0")"; export PATH="$HOME/.local/node/bin:$PATH"; mkdir -p renders
F=$(ls ../../node_modules/@ffmpeg-installer/*/ffmpeg ../node_modules/@ffmpeg-installer/*/ffmpeg 2>/dev/null | head -1)
if grep -q '"preview": true' timing.json && [ -z "$PREVIEW$CHECK" ]; then echo "timing.json is only an estimate: make the voice first (or PREVIEW=1)"; exit 1; fi
ALL=$(ls -d seg/ch* | sort -V); DO=${*:-$ALL}
echo $DO | tr ' ' '\n' | xargs -P3 -I{} bash -c 'cd {} && { npx --yes hyperframes@0.9.33 check > check.log 2>&1 && echo "{} check ok" || { echo "{} CHECK FAILED"; grep "✗" check.log | cut -c1-220; exit 1; }; }'
[ -n "$CHECK" ] && exit 0
echo $DO | tr ' ' '\n' | xargs -P2 -I{} caffeinate -is bash -c 'cd {} && npx --yes hyperframes@0.9.33 render --output out.mp4 > render.log 2>&1 && echo "{} rendered" || { echo "{} RENDER FAILED"; tail -5 render.log; exit 1; }'
for p in $ALL; do echo "file '$PWD/$p/out.mp4'"; done > renders/list.txt; O=renders/$(basename "$PWD").mp4
if [ -n "$PREVIEW" ]; then $F -v error -y -f concat -safe 0 -i renders/list.txt -c copy "$O"
else $F -v error -y -f concat -safe 0 -i renders/list.txt -i assets/vo.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$O"; fi
echo "$O"; $F -hide_banner -i "$O" 2>&1 | grep -E "Duration|Stream" | cut -c1-140
