#!/bin/zsh
# FactPack runner for the reference macOS/launchd deployment. launchd calls it every 5 minutes, at login, and at the
# prepare and send times (deploy/macos/install_launchd.py). The engine decides what to do (`factpack status` →
# next_action), so a call with nothing to do returns in about a second, and a reboot, sleep or network outage is
# recovered by the first call after the machine and the network are back.
#
# What this script adds around `factpack run`:
# - self-heal a local RSSHub and the OpenClaw gateway, only right before real work;
# - shadow mode (FACTPACK_SEND=0): build the day's edition, never send;
# - after delivery, once a day: evolve, commit evolve's state in your instance repo, archive, reports.
#
# Configuration (deploy/macos/env, see env.example): FACTPACK_INSTANCE, FACTPACK_SEND,
# RSSHUB_LAUNCHD_LABEL, OPENCLAW_GATEWAY_LABEL, OPENCLAW_CHANNELS. Keys go in <instance>/.env (chmod 600).
set -u
HERE="${0:A:h}"
ROOT="${HERE:h:h}"
[[ -f "$HERE/env" ]] && source "$HERE/env"
SEND="${FACTPACK_SEND:-0}"
RSSHUB_LABEL="${RSSHUB_LAUNCHD_LABEL:-}"
GATEWAY_LABEL="${OPENCLAW_GATEWAY_LABEL:-}"
CHANNELS="${OPENCLAW_CHANNELS:-}"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/bin:/bin"
export GIT_TERMINAL_PROMPT=0 GIT_ASKPASS=/usr/bin/false SSH_ASKPASS=/usr/bin/false
cd "$ROOT"
T="$HERE/timeout.pl"
FP=(uv run --frozen factpack)

ST=$("$T" 60 "${FP[@]}" status 2>/dev/null) || { echo "$(date '+%F %T') factpack status failed" >&2; exit 2; }
field() { print -r -- "$ST" | python3 -c 'import json,sys; v=json.load(sys.stdin)[sys.argv[1]]; print(str(v).lower() if isinstance(v,bool) else v)' "$1"; }
DAY=$(field day); DATA=$(field data_dir); NEXT=$(field next_action)
OUT="$DATA/out/$DAY"
LOG="$DATA/logs/$DAY.log"; mkdir -p "${LOG:h}"
log() { echo "$(date '+%F %T') [run_daily] $*" >>"$LOG"; }

publish_git() {  # commit + push evolve's state in the private instance repo; never blocks the run
  local INST="${FACTPACK_INSTANCE:-}"
  [[ -n "$INST" && -d "$INST/.git" ]] || { log "no git instance; evolve state left uncommitted"; return 0; }
  if [[ -n "$(git -C "$INST" status --porcelain state/)" ]]; then
    git -C "$INST" add state/ && git -C "$INST" commit -qm "chore(evolve): $DAY auto source/people updates" -- state/ >>"$LOG" 2>&1
  fi
  "$T" 120 git -C "$INST" pull -q --rebase --autostash >>"$LOG" 2>&1 || log "git pull failed/timed out"
  "$T" 120 git -C "$INST" push -q >>"$LOG" 2>&1 || log "git push failed/timed out (will retry tomorrow)"
}

after_delivery() {  # once per day; later calls see post.ok and skip
  [[ "$SEND" == "1" && ! -f "$OUT/post.ok" ]] || return 0
  log "after delivery: evolve, git, archive, reports"
  "$T" 900 "${FP[@]}" evolve >>"$LOG" 2>&1 || log "evolve failed"
  publish_git
  "$T" 900 "${FP[@]}" archive >>"$LOG" 2>&1 || log "archive failed"
  "$T" 600 "${FP[@]}" reports >>"$LOG" 2>&1 || log "reports delivery failed"   # weekly (Mon) / monthly (1st), once each
  date '+%F %T' >"$OUT/post.ok"
}

case "$NEXT" in
  done) after_delivery; exit 0 ;;
  wait|hold|backoff|gave_up) exit 0 ;;   # nothing to do on this call
esac
[[ "$SEND" != "1" && "$NEXT" != build ]] && exit 0   # shadow mode only ever builds

# ---- build | send | give_up: real work on this call ----
log "next: $NEXT"
UIDN=$(id -u)
if [[ "$NEXT" != give_up ]]; then
  if [[ -n "$RSSHUB_LABEL" ]] && ! "$T" 20 curl -s -o /dev/null -m 15 http://127.0.0.1:1200/; then
    log "RSSHub not responding → restarting"
    launchctl kickstart -k gui/$UIDN/$RSSHUB_LABEL; sleep 25
  fi
  if [[ -n "$GATEWAY_LABEL" ]]; then
    if ! "$T" 60 openclaw health </dev/null >/dev/null 2>&1; then
      log "OpenClaw gateway unhealthy → restarting"
      launchctl kickstart -k gui/$UIDN/$GATEWAY_LABEL; sleep 30
    fi
    CH=$("$T" 60 openclaw channels status </dev/null 2>/dev/null)
    for name in "${(@s:|:)CHANNELS}"; do
      [[ -z "$name" ]] && continue
      if ! print -r -- "$CH" | grep "$name" | grep -q ", connected"; then
        log "$name not connected → restarting gateway once"
        launchctl kickstart -k gui/$UIDN/$GATEWAY_LABEL; sleep 40
        CH=$("$T" 60 openclaw channels status </dev/null 2>/dev/null)
        break
      fi
    done
    if print -r -- "$CH" | grep "WhatsApp default" | grep -qE "not linked|logged.?out" && [[ ! -f "$OUT/whatsapp-alerted" ]]; then
      log "WhatsApp logged out — needs a QR re-link"
      "$T" 120 "${FP[@]}" alert "WhatsApp 已掉线（需要重新扫码）：在终端运行 openclaw channels login --channel whatsapp。其他渠道照常发送；WhatsApp 重新连上后，之后的检查会自动补发。" >>"$LOG" 2>&1 && touch "$OUT/whatsapp-alerted"
    fi
  fi
  [[ "$NEXT" == build && -n "$RSSHUB_LABEL" ]] && { "$T" 900 "${FP[@]}" warm >>"$LOG" 2>&1 || log "warm failed"; }
fi

if [[ "$SEND" == "1" ]]; then
  "$T" 14400 "${FP[@]}" run >>"$LOG" 2>&1; rc=$?   # the engine stops a run stuck past schedule.max_run_min
else
  rc=0
  [[ "$NEXT" == build ]] && { "$T" 3600 "${FP[@]}" daily >>"$LOG" 2>&1; rc=$?; }   # shadow mode: build only
fi
log "rc=$rc"
[[ $rc -eq 0 && -f "$OUT/delivered.ok" ]] && after_delivery
exit $rc
