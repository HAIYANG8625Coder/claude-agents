#!/bin/bash
# Review one generated clip in the Buzzy sandbox.
# usage: review.sh <name> <url> [model]
#   downloads <name>.mp4 (once), writes sheet-<name>.jpg (1 fps contact sheet),
#   prints the duration and a transcript with word timestamps.
#   model: small (default) or medium for doubtful words.
set -e
n=$1; u=$2; model=${3:-small}
[ -f "$n.mp4" ] || curl -sSfo "$n.mp4" "$u"
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$n.mp4")
ffmpeg -y -loglevel error -i "$n.mp4" -vf "fps=1,scale=180:-1,tile=8x2" -frames:v 1 "sheet-$n.jpg"
echo "$n dur=$d"
timeout 110 python3 - "$n.mp4" "$model" <<'EOF'
import sys
from faster_whisper import WhisperModel
f, model = sys.argv[1], sys.argv[2]
m = WhisperModel(model, compute_type='int8')
segs, _ = m.transcribe(f, language='zh', initial_prompt='以下是普通话。', word_timestamps=True)
for s in segs:
    print(f'  {s.start:5.1f}-{s.end:5.1f} {s.text}')
    print('        ' + ' '.join(f'{w.word}@{w.start:.2f}' for w in s.words))
EOF
# Whisper invents text on silent stretches ("请点赞订阅", "Thank you for watching").
# Re-check any doubtful stretch with medium before muting or regenerating:
#   ffmpeg -ss A -t B -i clip.mp4 -vn part.wav  &&  review.sh part <unused> medium
# Look for a dissolve between shots of a multi-shot clip at 5 fps:
#   ffmpeg -ss T -i clip.mp4 -vf "fps=5,scale=160:-1,tile=10x1" -frames:v 1 cut.jpg
