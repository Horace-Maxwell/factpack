"""`factpack run`: a level-triggered daily run that recovers by itself.

A scheduler calls it every few minutes (launchd, a systemd timer, cron, GitHub Actions). Each call asks one question,
"is today's brief delivered?", and takes the next step if not: build, wait for `delivery.send_at`, or send. It is
idempotent and returns in well under a second when there is nothing to do. So a reboot, a long sleep or a network
outage needs no special case: the first call after the machine and the network are back finishes the day.

Per-day state lives in <data>/out/<day>/run-state.json: attempts and their failure kind, when the next attempt is
allowed (backoff), which one-off alerts were already sent, the late note chosen for the edition, and which
after-delivery tasks ran.
"""
from __future__ import annotations

import fcntl
import json
import logging
import os
import signal
import time
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Callable, Iterator
from zoneinfo import ZoneInfo

from . import config
from .i18n import lang_of, t
from .util import (EXIT_BUSY, EXIT_CONFIG, EXIT_DELIVERY, EXIT_GATED, EXIT_LLM_ACCOUNT, EXIT_NETWORK, EXIT_OK,
                   atomic_write)

log = logging.getLogger("factpack.run")

STATE_FILE = "run-state.json"
KIND_BY_RC = {EXIT_CONFIG: "config", EXIT_NETWORK: "network", EXIT_GATED: "gated", EXIT_DELIVERY: "delivery",
              EXIT_LLM_ACCOUNT: "llm"}
# minutes to wait before the next attempt, by failure kind and number of failures so far (the last value repeats)
BACKOFF_MIN = {"network": [0], "gated": [10, 20, 40, 60], "llm": [30], "config": [30], "delivery": [2, 5, 10, 20, 30],
               "other": [5, 10, 20, 40, 60]}
AFTER_TASKS = ("evolve", "archive", "reports")
MAX_AFTER_TRIES = 3


@dataclass(frozen=True)
class Times:
    prepare: datetime
    send: datetime
    give_up: datetime


@dataclass(frozen=True)
class Plan:
    action: str  # wait | backoff | build | hold | send | give_up | gave_up | done
    reason: str = ""
    until: datetime | None = None


def _at(day: str, hhmm: str, tz: ZoneInfo) -> datetime:
    hh, mm = map(int, str(hhmm).split(":"))
    return datetime.strptime(day, "%Y-%m-%d").replace(hour=hh, minute=mm, tzinfo=tz)


def schedule_cfg(s: config.Settings) -> dict[str, Any]:
    return {"prepare_at": "08:30", "give_up_at": "23:00", "late_note_after_min": 30, "alert_after_min": 20,
            "max_run_min": 180, "after_delivery": [], **(s.raw.get("schedule") or {})}


def times_for(s: config.Settings, day: str) -> Times:
    """Prepare, send and give-up instants for a day, in settings.timezone. No send_at means send as soon as built."""
    tz = ZoneInfo(s["timezone"])
    cfg = schedule_cfg(s)
    prepare = _at(day, cfg["prepare_at"], tz)
    send_at = (s["delivery"] or {}).get("send_at")
    send = _at(day, send_at, tz) if send_at else prepare
    prepare = min(prepare, send - timedelta(minutes=30)) if send_at else prepare  # an early send time pulls prep forward
    give_up = _at(day, cfg["give_up_at"], tz)
    if give_up <= send:  # a give-up time before the send time would never let the day run
        give_up = send.replace(hour=23, minute=59)
    return Times(prepare, send, give_up)


def load_state(out_dir: Path) -> dict[str, Any]:
    p = out_dir / STATE_FILE
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return {"attempts": [], "alerts": {}, "after": {}}


def save_state(out_dir: Path, st: dict[str, Any]) -> None:
    st["attempts"] = st.get("attempts", [])[-50:]
    atomic_write(out_dir / STATE_FILE, json.dumps(st, ensure_ascii=False, indent=1))


def _dt(v: str | None) -> datetime | None:
    return datetime.fromisoformat(v) if v else None


def decide(s: config.Settings, day: str, out_dir: Path, st: dict[str, Any], now: datetime, *,
           ignore_schedule: bool = False) -> Plan:
    """What the next step is for `day`, given its files and run state. Pure: no side effects."""
    if (out_dir / "delivered.ok").exists():
        return Plan("done", "delivered")
    tm = times_for(s, day)
    if not ignore_schedule:
        if now < tm.prepare:
            return Plan("wait", "before prepare_at", tm.prepare)
        if now >= tm.give_up:
            return Plan("gave_up" if st.get("alerts", {}).get("missed") else "give_up", "past give_up_at")
        nxt = _dt(st.get("next_attempt_at"))
        if nxt and now < nxt:
            return Plan("backoff", f"after a {st.get('last_kind', 'failed')} attempt", nxt)
    if not (out_dir / "digest.json").exists():
        return Plan("build")
    if not ignore_schedule and now < tm.send:
        return Plan("hold", "built; waiting for delivery.send_at", tm.send)
    return Plan("send")


def backoff(kind: str, failures: int) -> timedelta:
    steps = BACKOFF_MIN.get(kind, BACKOFF_MIN["other"])
    return timedelta(minutes=steps[min(failures, len(steps)) - 1] if failures else 0)


def fmt_duration(lang: str, td: timedelta) -> str:
    m = max(1, int(td.total_seconds() // 60))
    return t(lang, "dur_hm", h=m // 60, m=m % 60) if m >= 60 else t(lang, "dur_m", m=m)


def cause_of(st: dict[str, Any], tm: Times) -> str:
    """Why the day is late: the most recent failure kind; no attempt before the send time means the machine was off."""
    before = [a for a in st.get("attempts", []) if a.get("kind")]
    if before:
        return before[-1]["kind"]
    first = _dt(st.get("first_seen"))
    if first is None or first > tm.send + timedelta(minutes=5):
        return "offline"
    return "other"


def ping(url: str | None, suffix: str = "") -> None:
    """Dead man's switch (Healthchecks.io-compatible): <url>/start, <url> for success, <url>/fail. Never raises."""
    if not url:
        return
    try:
        import httpx
        httpx.get(url.rstrip("/") + suffix, timeout=10)
    except Exception as e:  # monitoring must never break the run
        log.warning("heartbeat ping failed: %s", e)


def heartbeat_url(s: config.Settings) -> str | None:
    return os.environ.get("FACTPACK_HEARTBEAT_URL") or (s.raw.get("monitoring") or {}).get("heartbeat_url") or None


# ---- the lock: one run at a time per data dir; a run stuck past max_run_min is stopped by the next call ----

@contextmanager
def run_lock(s: config.Settings) -> Iterator[bool]:
    """One run at a time per data dir (scheduler ticks and a manual run must not race). The holder's pid and start
    time go to daily.lock.json, so a later call can stop a run that is stuck (see stop_if_stuck)."""
    path = s.data_dir / "daily.lock"
    holder = s.data_dir / "daily.lock.json"
    with path.open("w") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            yield False
            return
        try:
            atomic_write(holder, json.dumps({"pid": os.getpid(), "pgid": os.getpgrp(), "started": time.time()}))
            yield True
        finally:
            holder.unlink(missing_ok=True)
            fcntl.flock(f, fcntl.LOCK_UN)


def lock_holder(s: config.Settings) -> dict[str, Any] | None:
    try:
        return json.loads((s.data_dir / "daily.lock.json").read_text())
    except (OSError, ValueError):
        return None


def stop_if_stuck(s: config.Settings, now_ts: float | None = None) -> str | None:
    """If the lock holder has run longer than schedule.max_run_min, terminate its process group. Returns a note."""
    h = lock_holder(s)
    if not h:
        return None
    age = (now_ts or time.time()) - float(h.get("started", 0))
    if age < schedule_cfg(s)["max_run_min"] * 60:
        return None
    pid, pgid = int(h.get("pid", 0)), int(h.get("pgid", 0))
    for target, fn in ((pgid, os.killpg), (pid, os.kill)):
        if target > 1 and target != os.getpgrp():
            try:
                fn(target, signal.SIGTERM)
            except (ProcessLookupError, PermissionError):
                pass
    log.warning("stopped a run stuck for %d min (pid %s)", age // 60, pid)
    return f"stopped a run stuck for {int(age // 60)} min"


# ---- one reconcile step ----

# What a tick needs only when there is work to do. Loading it here keeps the usual tick, with nothing to do, cheap.

def _build(*a: Any, **k: Any) -> tuple[dict | None, Path | None, int]:
    from .edition import build_edition
    return build_edition(*a, **k)


def _deliver(*a: Any, **k: Any) -> tuple[int, dict]:
    from .edition import deliver_edition
    return deliver_edition(*a, **k)


def _alert(s: config.Settings, text: str) -> bool:
    from .deliver import send_alert
    return send_alert(s, text)


def _network_ok() -> bool:
    from .fetch import network_ok
    return network_ok()


def run_after_task(s: config.Settings, day: str, task: str) -> bool:
    from . import cli
    if task == "evolve":
        from . import evolve
        evolve.run(day)
        return True
    if task == "archive":
        return cli.archive_cmd(_Args(date=None, no_push=False)) == EXIT_OK
    if task == "reports":
        return cli.reports_cmd(_Args(date=day, key=None, dry_run=False)) == EXIT_OK
    return False


class _Args:
    def __init__(self, **kw: Any) -> None:
        self.__dict__.update(kw)


def status_fields(s: config.Settings, day: str, now: datetime | None = None) -> dict[str, Any]:
    """What `factpack status` adds about the run: the next step, when, and the day's attempts."""
    tz = ZoneInfo(s["timezone"])
    now = now or datetime.now(tz)
    out_dir = s.data_dir / "out" / day
    st = load_state(out_dir)
    plan = decide(s, day, out_dir, st, now)
    tm = times_for(s, day)
    return {"next_action": plan.action, "next_at": plan.until.isoformat(timespec="minutes") if plan.until else None,
            "attempts": len(st.get("attempts", [])), "last_error": st.get("last_kind"),
            "late_note": st.get("late_note") or None, "delivered_at": st.get("delivered_at"),
            "prepare_at": tm.prepare.isoformat(timespec="minutes"), "send_at": tm.send.isoformat(timespec="minutes"),
            "give_up_at": tm.give_up.isoformat(timespec="minutes"), "heartbeat": bool(heartbeat_url(s))}


def reconcile(s: config.Settings, *, day: str | None = None, now: datetime | None = None, ignore_schedule: bool = False,
              build_fn: Callable[..., tuple[dict | None, Path | None, int]] = _build,
              deliver_fn: Callable[..., tuple[int, dict]] = _deliver,
              alert_fn: Callable[[config.Settings, str], bool] = _alert,
              network_fn: Callable[[], bool] = _network_ok,
              after_fn: Callable[[config.Settings, str, str], bool] = run_after_task,
              ping_fn: Callable[[str | None, str], None] = ping) -> tuple[int, dict[str, Any]]:
    """Take the next step for the day. Returns (exit code, report). Dependencies are injectable for tests."""
    tz = ZoneInfo(s["timezone"])
    now = now or datetime.now(tz)
    today = now.strftime("%Y-%m-%d")
    day = day or today
    out_dir = s.data_dir / "out" / day
    out_dir.mkdir(parents=True, exist_ok=True)
    lang = lang_of(s)
    hb = heartbeat_url(s)

    with run_lock(s) as got:
        if not got:
            note = stop_if_stuck(s)
            return EXIT_BUSY, {"day": day, "action": "busy", "detail": note or "another run is in progress"}
        st = load_state(out_dir)
        for k, v in (("attempts", []), ("alerts", {}), ("after", {})):
            st.setdefault(k, v)
        st.setdefault("first_seen", now.isoformat(timespec="seconds"))
        plan = decide(s, day, out_dir, st, now, ignore_schedule=ignore_schedule)
        report: dict[str, Any] = {"day": day, "action": plan.action, "reason": plan.reason,
                                  "until": plan.until.isoformat(timespec="minutes") if plan.until else None}
        tm = times_for(s, day)

        def fail(rc: int, what: str) -> tuple[int, dict[str, Any]]:
            kind = KIND_BY_RC.get(rc, "other")
            st.setdefault("attempts", []).append({"at": now.isoformat(timespec="seconds"), "step": what, "rc": rc,
                                                  "kind": kind})
            n = sum(1 for a in st["attempts"] if a.get("kind") == kind)
            st["last_kind"] = kind
            st["next_attempt_at"] = (now + backoff(kind, n)).isoformat(timespec="seconds")
            # tell the chat once if the brief is overdue (this may not get through: that is what the heartbeat is for)
            overdue = now >= tm.send + timedelta(minutes=int(schedule_cfg(s)["alert_after_min"]))
            if day == today and overdue and not st["alerts"].get("overdue"):
                if alert_fn(s, t(lang, "overdue", day=day, cause=t(lang, f"cause_{kind}"))):
                    st["alerts"]["overdue"] = now.isoformat(timespec="seconds")
            save_state(out_dir, st)
            report.update(rc=rc, kind=kind, next_attempt_at=st["next_attempt_at"])
            return rc, report

        if plan.action == "done":
            report["after"] = _run_after(s, day, out_dir, st, after_fn)
            save_state(out_dir, st)
            return EXIT_OK, report
        if plan.action in ("wait", "backoff", "hold", "gave_up"):
            save_state(out_dir, st)
            return EXIT_OK, report
        if plan.action == "give_up":
            cause = cause_of(st, tm)
            alert_fn(s, t(lang, "missed", day=day, cause=t(lang, f"cause_{cause}"),
                          at=schedule_cfg(s)["give_up_at"]))
            st["alerts"]["missed"] = now.isoformat(timespec="seconds")
            ping_fn(hb, "/fail")
            save_state(out_dir, st)
            return EXIT_OK, report

        # build and/or send: real work from here on
        if not network_fn():
            return fail(EXIT_NETWORK, plan.action)
        ping_fn(hb, "/start")
        if plan.action == "build":
            try:
                digest, md_path, rc = build_fn(s, day, out_dir, alert=_alert_once(st, alert_fn))
            except config.ConfigError as e:  # e.g. a missing API key: needs a person, so retry slowly and say so
                log.error("configuration error: %s", e)
                report["error"] = str(e)
                return fail(EXIT_CONFIG, "build")
            if digest is None:
                return fail(rc, "build")
            st.pop("next_attempt_at", None)
            if not ignore_schedule and now < tm.send:
                save_state(out_dir, st)
                report.update(action="hold", until=tm.send.isoformat(timespec="minutes"))
                return EXIT_OK, report
        else:
            digest = json.loads((out_dir / "digest.json").read_text())
            md_path = None
        # send. A late edition says so, once decided (the same note on every retry keeps the send ledger consistent)
        if day == today and "late_note" not in st:
            late = now - tm.send
            st["late_note"] = (t(lang, "late_note", dur=fmt_duration(lang, late),
                                 cause=t(lang, f"cause_{cause_of(st, tm)}"))
                               if late >= timedelta(minutes=int(schedule_cfg(s)["late_note_after_min"])) else "")
            save_state(out_dir, st)
        try:
            rc, res = deliver_fn(s, day, out_dir, digest, md_path, label=st.get("late_note") or None)
        except config.ConfigError as e:
            log.error("configuration error: %s", e)
            report["error"] = str(e)
            return fail(EXIT_CONFIG, "send")
        report["delivery"] = {k: v.get("ok") for k, v in (res.get("targets") or {}).items()}
        if rc != EXIT_OK:
            return fail(rc, "send")
        st.pop("next_attempt_at", None)
        st["delivered_at"] = now.isoformat(timespec="seconds")
        ping_fn(hb, "")
        report.update(action="sent", late=st.get("late_note") or None)
        report["after"] = _run_after(s, day, out_dir, st, after_fn)
        save_state(out_dir, st)
        return EXIT_OK, report


def _alert_once(st: dict[str, Any], alert_fn: Callable[[config.Settings, str], bool]):
    """Alerts raised inside a build (low balance, model account) go out once per day, not on every retry."""
    def send(settings: config.Settings, text: str) -> bool:
        key = "build:" + text[:40]
        if st["alerts"].get(key):
            return True
        ok = alert_fn(settings, text)
        if ok:
            st["alerts"][key] = datetime.now().isoformat(timespec="seconds")
        return ok
    return send


def _run_after(s: config.Settings, day: str, out_dir: Path, st: dict[str, Any],
               after_fn: Callable[[config.Settings, str, str], bool]) -> dict[str, Any]:
    """Run schedule.after_delivery tasks once each (a failed one is retried on later calls, up to 3 times)."""
    done: dict[str, Any] = st.setdefault("after", {})
    for task in schedule_cfg(s)["after_delivery"] or []:
        if task not in AFTER_TASKS:
            log.warning("schedule.after_delivery: unknown task %r (known: %s)", task, ", ".join(AFTER_TASKS))
            continue
        rec = done.setdefault(task, {"ok": False, "tries": 0})
        if rec["ok"] or rec["tries"] >= MAX_AFTER_TRIES:
            continue
        rec["tries"] += 1
        try:
            rec["ok"] = bool(after_fn(s, day, task))
        except Exception as e:
            log.warning("after-delivery task %s failed: %s", task, e)
            rec["ok"] = False
        save_state(out_dir, st)
    return {k: v.get("ok") for k, v in done.items()}
