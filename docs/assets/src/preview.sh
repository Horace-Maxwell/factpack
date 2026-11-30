#!/bin/sh
# Opaque previews (page background filled in) for checking by eye: sh preview.sh banner 1280 330 OUTDIR
cd "$(dirname "$0")"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
for theme in light dark; do
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --window-size="$2,$3" \
    --virtual-time-budget=2000 --screenshot="$4/$1-$theme-preview.png" "file://$PWD/$1.html#$theme-preview" >/dev/null 2>&1
done
