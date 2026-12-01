#!/bin/sh
# Re-render the README images from these HTML sources (macOS, Google Chrome). Usage: sh docs/assets/src/render.sh
set -e
cd "$(dirname "$0")"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
shot() {  # name width height
  for theme in light dark; do
    "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
      --default-background-color=00000000 --window-size="$2,$3" --virtual-time-budget=2000 \
      --screenshot="../$1-$theme.png" "file://$PWD/$1.html#$theme" >/dev/null 2>&1
  done
  uv run --quiet --with pillow python trim.py "../$1-light.png" "../$1-dark.png"
  echo "rendered $1"
}
shot banner 1280 330
[ -f guards.html ] && shot guards 1040 900
[ -f guards-zh.html ] && shot guards-zh 1040 900
[ -f scoreboard.html ] && shot scoreboard 1040 320
[ -f pipeline.html ] && shot pipeline 1040 560
uv run --project ../../.. python terminal.py > ../demo.svg && echo "rendered demo.svg"
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --window-size=1280,640 \
  --virtual-time-budget=2000 --screenshot=../social-preview.png "file://$PWD/social.html" >/dev/null 2>&1 && echo "rendered social-preview"
uv run --quiet --project ../../.. --with markdown python shots.py
for n in shot-chat shot-edition shot-chat-zh shot-edition-zh; do
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 --default-background-color=00000000 \
    --window-size=820,1000 --virtual-time-budget=2000 --screenshot="../$n.png" "file://$PWD/$n.html" >/dev/null 2>&1
done
for n in shot-edition-finance shot-edition-finance-zh; do
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 --default-background-color=00000000 \
    --window-size=820,860 --virtual-time-budget=2000 --screenshot="../$n.png" "file://$PWD/$n.html" >/dev/null 2>&1
done
echo "rendered product shots"
true
