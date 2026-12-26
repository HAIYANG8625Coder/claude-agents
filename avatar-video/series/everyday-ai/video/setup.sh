#!/bin/bash
# bash setup.sh 1|2|3|1-claude-code [short] -> avatar-video/videos/<date>-everyday-<n>-full or -short (that folder is not in git; content lives here)
set -e; cd "$(dirname "$0")"; R=$(cd ../../.. && pwd); K=${2:-full}; F=$R/videos/2026-12-26-everyday-$1-$K
mkdir -p $F; cp -R $R/template-tutorial/. $F/; cp pics.py $F/; cat extra.css >> $F/style.css
[ $K = full ] && [ -d clips$1 ] && mkdir -p $F/clips && cp clips$1/*.mp4 $F/clips/   # made by termclip.py
if [ $K = short ]; then cp content$1-short.py $F/content.py; cat short.css >> $F/style-short.css; else cp content$1.py $F/content.py; fi
sed -i.bak 's/| head -1)/| head -1); F=${F:-$(command -v ffmpeg)}/' $F/shots.sh $F/render.sh && rm $F/*.bak   # also works without the Mac ffmpeg package
command -v caffeinate >/dev/null || { sed -i.bak 's/caffeinate -is //' $F/render.sh; rm $F/render.sh.bak; }    # Linux has no caffeinate
echo $F
