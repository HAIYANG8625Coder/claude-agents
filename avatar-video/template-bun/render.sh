#!/bin/bash
# build, check and render side by side, mix the sound -> renders/<folder>.mp4 (or -preview.mp4 while there is no voice)
#   MIX=1 bash render.sh   only the sound again
set -e; cd "$(dirname "$0")"; export PATH="$HOME/.local/node/bin:$PATH"; mkdir -p renders
F=$(ls ../../node_modules/@ffmpeg-installer/*/ffmpeg ../node_modules/@ffmpeg-installer/*/ffmpeg 2>/dev/null | head -1)
if [ -z "$MIX" ]; then python3 build.py
  npx --yes hyperframes@0.9.33 check > renders/check.log 2>&1 & C=$!
  npx --yes hyperframes@0.9.33 render --output renders/silent.mp4 > renders/render.log 2>&1 & R=$!
  wait $C && echo "check ok" || { echo "CHECK FAILED"; grep "✗" renders/check.log | cut -c1-220; wait $R || true; exit 1; }
  grep -E "is on screen .* under its" renders/check.log | cut -c1-150 | sed 's/^/too quick: /' || true
  wait $R && echo "rendered" || { echo "RENDER FAILED"; tail -5 renders/render.log; exit 1; }
fi
N=$(basename "$PWD"); grep -q '"preview": true' music/plan.json && N=$N-preview; python3 sound.py "$F" "renders/$N.mp4"
