#!/bin/bash
# Put a re-voiced dialogue track back on a clip, at the original loudness, over one room-tone bed.
# usage: voice-lock.sh <clip.mp4> <converted.wav> <roomtone.wav|mp3> [roomtone_dB]
#   clip.mp4       the Seedance clip (picture is kept as is)
#   converted.wav  the same clip's audio after speech-to-speech into the character's locked voice
#                  (same length and timing as the original, so lip sync is unchanged)
#   roomtone       one ambience bed per location, used under every clip of that scene
#   roomtone_dB    level of the bed (default -24)
# Writes <clip>-v.mp4 next to the clip. Rename it over the clip before running the edit list.
set -e
clip=$1; vc=$2; rt=$3; rdb=${4:--24}
base=${clip%.mp4}
mv_db() { ffmpeg -i "$1" -af volumedetect -f null - 2>&1 | awk '/mean_volume/{print $5}'; }
ffmpeg -y -loglevel error -i "$clip" -vn -ac 1 -ar 48000 "$base-orig.wav"
o=$(mv_db "$base-orig.wav"); n=$(mv_db "$vc")
g=$(python3 -c "print(round($o-($n),2))")
ffmpeg -y -loglevel error -i "$clip" -i "$vc" -stream_loop -1 -i "$rt" -filter_complex \
 "[1:a]aresample=48000,volume=${g}dB[v];[2:a]aresample=48000,volume=${rdb}dB[r];\
  [v][r]amix=inputs=2:duration=first:normalize=0[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest "$base-v.mp4"
echo "$base: original $o dB, converted $n dB, gain $g dB -> $base-v.mp4"
