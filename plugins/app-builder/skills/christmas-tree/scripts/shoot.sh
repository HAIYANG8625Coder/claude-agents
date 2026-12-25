#!/bin/sh
# Link-preview picture: shoot.sh <page-url> <out.png>   (1200x630, headless Chrome, throwaway profile)
set -eu
[ $# = 2 ] || { echo "usage: shoot.sh <page-url> <out.png>" >&2; exit 2; }
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
profile=$(mktemp -d)
trap 'rm -rf "$profile"' EXIT
"$CHROME" --headless=new --user-data-dir="$profile" --no-first-run --hide-scrollbars \
  --window-size=1200,630 --virtual-time-budget=2500 --screenshot="$2" "$1" 2>/dev/null
[ -s "$2" ] || { echo "shoot.sh: no picture was written" >&2; exit 1; }
echo "$2"
