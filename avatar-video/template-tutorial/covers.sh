#!/bin/bash
# cover/xhs.html -> cover/xhs-cover.png (1080x1440)   cover/yt.html -> cover/yt-thumb.png (1280x720)
cd "$(dirname "$0")/cover"; C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
s(){ "$C" --headless=new --disable-gpu --hide-scrollbars --window-size=$3 --screenshot="$PWD/$2" "file://$PWD/$1" 2>/dev/null; ls -la "$2"; }
s xhs.html xhs-cover.png 1080,1440; s yt.html yt-thumb.png 1280,720
