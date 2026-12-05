#!/bin/bash
# Mix dialogue (from cut.mov) with the score and export the episode.
# usage: mix.sh <cut.mov> <score.mp3> <music_start_seconds> <out.mp4> [gain_dB]
#   music_start_seconds: where the title card begins (after the cold open)
#   gain_dB: final trim to land near -15 LUFS (default -2; check the printed value)
set -e
cut=$1; score=$2; ms=$3; out=$4; gain=${5:--2}
T=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$cut")
ML=$(python3 -c "print(round($T-$ms,2))")
FO=$(python3 -c "print(round($ML-3,2))")
DMS=$(python3 -c "print(int($ms*1000))")
ffmpeg -y -loglevel error -i "$cut" -i "$score" -filter_complex \
 "[0:a]volume=1.6,asplit=2[d][sc];\
  [1:a]atrim=0:$ML,asetpts=PTS-STARTPTS,volume=0.28,afade=t=out:st=$FO:d=3,adelay=$DMS|$DMS[m];\
  [m][sc]sidechaincompress=threshold=0.015:ratio=6:attack=20:release=400[md];\
  [d][md]amix=inputs=2:normalize=0:duration=first,volume=${gain}dB,alimiter=limit=0.89:level=false[a]" \
 -map 0:v -map "[a]" -c:v libx264 -crf 20 -preset medium -c:a aac -b:a 192k -movflags +faststart "$out"
ls -la "$out"
ffmpeg -i "$out" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tail -2
# The gain is applied before the limiter, so a positive gain can't clip. Re-voiced (denoised)
# dialogue is quieter than raw Seedance audio: expect a gain near +1 instead of -2.
# A line that is still too quiet: raise just that stretch in the edit, e.g. on its seg:
#   -af "volume=enable='between(t,9.5,13)':volume=4"
