#!/bin/sh
# shoot.sh URL OUT.jpg [WIDTH]  - screenshot a live page with headless Chrome, saved as a small JPEG (macOS sips).
URL="$1"; OUT="$2"; W="${3:-800}"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
TMP="${OUT%.*}.png"
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --window-size=1280,800 --virtual-time-budget=6000 --screenshot="$TMP" "$URL" 2>/dev/null
sips -s format jpeg -s formatOptions 70 --resampleWidth "$W" "$TMP" --out "$OUT" >/dev/null && rm -f "$TMP"
ls -la "$OUT"
