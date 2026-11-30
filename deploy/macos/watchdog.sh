#!/bin/zsh
# FactPack watchdog (separate launchd job, 09:20 and 12:00 ET). If today's brief is not delivered:
# kill a stuck run_daily (older than 150 min), start a fresh run in the background, and alert on Discord.
set -u
HERE="${0:A:h}"
ROOT="${HERE:h:h}"
[[ -f "$HERE/env" ]] && source "$HERE/env"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/bin:/bin"
cd "$ROOT"
ST=$("$HERE/timeout.pl" 120 uv run factpack status 2>/dev/null) || exit 0
field() { print -r -- "$ST" | python3 -c 'import json,sys; v=json.load(sys.stdin)[sys.argv[1]]; print(str(v).lower() if isinstance(v,bool) else v)' "$1"; }
DAY=$(field day); DATA=$(field data_dir); TZNAME=$(field timezone)
LOG="$DATA/logs/$DAY.log"; mkdir -p "${LOG:h}"
[[ "$(field delivered)" == "true" ]] && exit 0
# Also runs at login (RunAtLoad): before 09:20 ET the normal schedule still owns the day
(( 10#$(TZ="$TZNAME" date +%H%M) < 920 )) && exit 0
note=""
for pid in $(pgrep -f "deploy/macos/run_daily.sh"); do
  started=$(ps -o lstart= -p $pid 2>/dev/null) || continue
  age=$(( $(date +%s) - $(date -j -f "%a %b %d %T %Y" "$started" +%s 2>/dev/null || date +%s) ))
  if [[ -n "$age" && $age -gt 9000 ]]; then
    pkill -TERM -g $(ps -o pgid= -p $pid | tr -d ' ') 2>/dev/null; kill -TERM $pid 2>/dev/null
    note="已终止卡住 ${age}s 的上一次运行；"
  else
    exit 0   # a healthy run is in progress
  fi
done
echo "$(date '+%F %T') [watchdog] not delivered; ${note}starting run_daily" >>"$LOG"
nohup /bin/zsh "$HERE/run_daily.sh" >/dev/null 2>&1 &
"$HERE/timeout.pl" 120 uv run factpack alert "⚠️ 早报 $DAY 到 $(TZ="$TZNAME" date +%H:%M) 仍未送达。${note}已自动重新运行，送达后会照常出现在这里。" >>"$LOG" 2>&1
exit 0
