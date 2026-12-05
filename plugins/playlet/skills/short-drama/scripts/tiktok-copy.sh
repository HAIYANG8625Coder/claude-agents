#!/bin/bash
# 2-pass copy small enough for a Claude in Chrome upload (10 MB limit).
# usage: tiktok-copy.sh <in.mp4> <out.mp4> [video_kbps]
#   530k fits about 2:05, 600k about 1:45.
set -e
in=$1; out=$2; kb=${3:-530}
ffmpeg -y -loglevel error -i "$in" -c:v libx264 -b:v ${kb}k -pass 1 -an -f mp4 /dev/null
ffmpeg -y -loglevel error -i "$in" -c:v libx264 -b:v ${kb}k -pass 2 -c:a aac -b:a 96k -movflags +faststart "$out"
rm -f ffmpeg2pass-0.log ffmpeg2pass-0.log.mbtree
ls -la "$out"
[ "$(stat -c %s "$out")" -lt 10000000 ] || echo "WARNING: over 10 MB, lower the bitrate"
