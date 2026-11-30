#!/bin/zsh
# FactPack daily runner (reference macOS/launchd deployment). Slots 08:30 / 10:00 / 11:30 ET (see deploy/macos/install_launchd.py):
# 08:30 warms + builds, then holds until delivery.send_at (09:00 ET); later slots are catch-ups and send at once.
# Hardening: every step has a timeout (whole process group is killed), the run has a 3h ceiling, git never prompts,
# and a final failure posts an alert to Discord. deploy/macos/watchdog.sh independently re-runs a missed day.
#
# Configuration (deploy/macos/env, see env.example): FACTPACK_INSTANCE, FACTPACK_SEND,
# RSSHUB_LAUNCHD_LABEL, OPENCLAW_GATEWAY_LABEL, OPENCLAW_CHANNELS, and the LLM key (FACTPACK_DEEPSEEK_API_KEY).
set -u
HERE="${0:A:h}"
ROOT="${HERE:h:h}"
[[ -f "$HERE/env" ]] && source "$HERE/env"
SEND="${FACTPACK_SEND:-0}"
RSSHUB_LABEL="${RSSHUB_LAUNCHD_LABEL:-ai.openclaw.rsshub}"
GATEWAY_LABEL="${OPENCLAW_GATEWAY_LABEL:-ai.openclaw.gateway}"
CHANNELS="${OPENCLAW_CHANNELS:-Discord default|WhatsApp default}"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/bin:/bin"
export GIT_TERMINAL_PROMPT=0 GIT_ASKPASS=/usr/bin/false SSH_ASKPASS=/usr/bin/false
cd "$ROOT"
T="$HERE/timeout.pl"
# the engine is the single source of truth for "today" (settings.timezone) and where data lives
ST=$("$T" 120 uv run factpack status 2>/dev/null) || { echo "factpack status failed" >&2; exit 2; }
field() { print -r -- "$ST" | python3 -c 'import json,sys; v=json.load(sys.stdin)[sys.argv[1]]; print(str(v).lower() if isinstance(v,bool) else v)' "$1"; }
DAY=$(field day); DATA=$(field data_dir)
LOG="$DATA/logs/$DAY.log"; mkdir -p "${LOG:h}"
log() { echo "$(date '+%F %T') [run_daily] $*" >>"$LOG"; }

# 3h ceiling for the whole run: a hung step can never block tomorrow's launchd slot again
( sleep 10800; echo "$(date '+%F %T') [run_daily] 3h ceiling hit, terminating" >>"$LOG"; kill -TERM -$$ 2>/dev/null; kill -TERM $$ ) &
CEILING=$!
trap 'kill $CEILING 2>/dev/null' EXIT

publish_git() {  # commit + push self-evolution state in the private instance repo; never blocks the run
  local INST="${FACTPACK_INSTANCE:-}"
  [[ -n "$INST" && -d "$INST/.git" ]] || { log "no git instance; evolve state left uncommitted"; return 0; }
  if [[ -n "$(git -C "$INST" status --porcelain state/)" ]]; then
    git -C "$INST" add state/ && git -C "$INST" commit -qm "chore(evolve): $DAY auto source/people updates" -- state/ >>"$LOG" 2>&1
  fi
  "$T" 120 git -C "$INST" pull -q --rebase --autostash >>"$LOG" 2>&1 || log "git pull failed/timed out"
  "$T" 120 git -C "$INST" push -q >>"$LOG" 2>&1 || log "git push failed/timed out (will retry next run)"
}

if [[ "$(field delivered)" == "true" ]]; then
  log "already delivered $DAY"
  "$T" 900 uv run factpack archive >>"$LOG" 2>&1 || log "archive catch-up failed"
  "$T" 600 uv run factpack reports >>"$LOG" 2>&1 || log "reports catch-up failed"
  exit 0
fi
log "start (pid $$)"
for i in {1..40}; do   # wait up to 20 min for network (Mac may have just woken up)
  /usr/bin/host -W 3 discord.com >/dev/null 2>&1 && "$T" 10 curl -sS -m 8 -o /dev/null https://discord.com && break
  sleep 30
done
# ---- self-heal dependencies before doing any work ----
UIDN=$(id -u)
if ! "$T" 20 curl -s -o /dev/null -m 15 http://127.0.0.1:1200/; then
  log "RSSHub not responding → restarting"
  launchctl kickstart -k gui/$UIDN/$RSSHUB_LABEL; sleep 25
fi
if ! "$T" 60 openclaw health </dev/null >/dev/null 2>&1; then
  log "OpenClaw gateway unhealthy → restarting"
  launchctl kickstart -k gui/$UIDN/$GATEWAY_LABEL; sleep 30
fi
CH=$("$T" 60 openclaw channels status </dev/null 2>/dev/null)
for name in "${(@s:|:)CHANNELS}"; do
  if ! print -r -- "$CH" | grep "$name" | grep -q ", connected"; then
    log "$name not connected → restarting gateway once"
    launchctl kickstart -k gui/$UIDN/$GATEWAY_LABEL; sleep 40
    CH=$("$T" 60 openclaw channels status </dev/null 2>/dev/null)
    break
  fi
done
if print -r -- "$CH" | grep "WhatsApp default" | grep -qE "not linked|logged.?out"; then
  log "WhatsApp logged out — needs a QR re-link"
  "$T" 120 uv run factpack alert "WhatsApp 已掉线（需要重新扫码）：在终端运行 openclaw channels login --channel whatsapp。今天的早报会照常发 Discord，WhatsApp 等重新连上后由补发时段自动补发。" >>"$LOG" 2>&1
fi
# ---- build ----
[[ -f "$DATA/out/$DAY/digest.json" ]] || "$T" 900 uv run factpack warm >>"$LOG" 2>&1 || log "warm failed"
ARGS=(daily)
[[ "$SEND" == "1" ]] && ARGS+=(--send --hold)
rc=1
for attempt in 1 2 3; do
  # `factpack daily` is idempotent: an existing edition is re-sent only to targets that haven't received it
  "$T" 3600 uv run factpack "${ARGS[@]}" --date "$DAY" >>"$LOG" 2>&1 && { rc=0; break; }
  rc=$?
  log "attempt $attempt rc=$rc"
  [[ $rc -eq 13 || $rc -eq 2 || $rc -eq 14 ]] && break   # account/config problem, or another run in progress
  [[ $rc -eq 10 || $rc -eq 11 ]] && sleep 600 || sleep 120
done
if [[ $rc -eq 0 && "$SEND" == "1" ]]; then
  "$T" 900 uv run factpack evolve >>"$LOG" 2>&1 || log "evolve failed"
  publish_git
  "$T" 900 uv run factpack archive >>"$LOG" 2>&1 || log "archive failed"
  "$T" 600 uv run factpack reports >>"$LOG" 2>&1 || log "reports delivery failed"   # 周报 (Mon) / 月报 (1st), once each
elif [[ $rc -ne 0 && $rc -ne 13 ]]; then
  "$T" 120 uv run factpack alert "早报 $DAY 发送失败（rc=$rc，已重试 3 次）。最后日志：$(grep -v trafilatura "$LOG" | tail -4 | cut -c1-200)" >>"$LOG" 2>&1
fi
log "end rc=$rc"
exit $rc
