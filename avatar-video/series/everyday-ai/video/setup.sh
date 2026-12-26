#!/bin/bash
# bash setup.sh 1|2|3 -> avatar-video/videos/<date>-everyday-<n>-full (that folder is not in git; content lives here)
set -e; cd "$(dirname "$0")"; R=$(cd ../../.. && pwd); F=$R/videos/2026-12-26-everyday-$1-full
mkdir -p $F; cp -R $R/template-tutorial/. $F/; cp content$1.py $F/content.py; cp pics.py $F/; cat extra.css >> $F/style.css
sed -i.bak 's/| head -1)/| head -1); F=${F:-$(command -v ffmpeg)}/' $F/shots.sh $F/render.sh && rm $F/*.bak   # also works without the Mac ffmpeg package
echo $F
