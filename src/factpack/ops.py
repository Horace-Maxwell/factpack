"""Host operations: `factpack doctor` (what would stop the daily run on this machine) and `factpack schedule`
(install the job that calls `factpack run` every 5 minutes: a launchd agent on macOS, a systemd user timer on Linux).

The doctor only reads settings and prints fixes; it never changes system settings.
"""
from __future__ import annotations

import os
import platform
import plistlib
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from . import config, providers, run

LABEL = "dev.factpack.run"
TICK_SECONDS = 300
MAC_PLIST = Path.home() / "Library/LaunchAgents" / f"{LABEL}.plist"
LOG_DIR = Path.home() / "Library/Logs/factpack"
SYSTEMD_DIR = Path.home() / ".config/systemd/user"


def _sh(*cmd: str, timeout: float = 10) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout + p.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return 127, str(e)


def _check(name: str, level: str, detail: str, fix: str = "") -> dict[str, str]:
    return {"check": name, "level": level, "detail": detail, **({"fix": fix} if fix else {})}


# ---- doctor ----

def has_key(s: config.Settings) -> bool:
    try:
        config.llm_provider(s["llm"]["provider"])
        return True
    except (KeyError, config.ConfigError):
        return False


def target_names(s: config.Settings) -> list[str]:
    from .deliver import targets
    try:
        return list(targets(s))
    except Exception:
        return []


def doctor(s: config.Settings) -> list[dict[str, str]]:
    from .fetch import network_ok
    out: list[dict[str, str]] = []
    day = s.today()
    st = run.status_fields(s, day)
    out.append(_check("today", "info", f"{day}: next step {st['next_action']}"
                      + (f" at {st['next_at']}" if st["next_at"] else "")
                      + f"; prepare {st["prepare_at"][11:16]}, send {st["send_at"][11:16]}, give up {st["give_up_at"][11:16]}"
                      + f" ({s['timezone']})"))
    provider = str(s["llm"].get("provider"))
    if providers.about(provider).get("local"):
        have = providers.installed()
        out.append(_check("model", "fail", "Ollama isn't running", "start it, or pick another service with `factpack init`") if have is None else
                   _check("model", "ok", f"Ollama, {s['llm']['card_model']}") if s["llm"]["card_model"] in [m["name"] for m in have] else
                   _check("model", "fail", f"Ollama doesn't have {s['llm']['card_model']}", f"ollama pull {s['llm']['card_model']}"))
    else:
        out.append(_check("model key", "ok", provider) if has_key(s) else
                   _check("model key", "fail", f"no API key for {provider}",
                          f"run `factpack key {provider}`, or set {providers.key_names(provider)[0]} in the environment"))
    tg = target_names(s) or (["app"] if s["delivery"].get("app") else [])
    out.append(_check("delivery", "ok", ", ".join(sorted(tg))) if tg else
               _check("delivery", "fail", "no delivery target is enabled", "run `factpack init` to read it in the app, or see docs/configuration.md#delivery"))
    out.append(_check("network", "ok", "reachable") if network_ok() else
               _check("network", "warn", "no answer from the preflight hosts right now",
                      "the run waits and retries every tick; check the connection or HTTPS_PROXY"))
    s.data_dir.mkdir(parents=True, exist_ok=True)
    free_gb = shutil.disk_usage(s.data_dir).free / 1e9
    out.append(_check("disk", "ok" if free_gb > 2 else "warn" if free_gb > 0.2 else "fail",
                      f"{free_gb:.1f} GB free under {s.data_dir}"))
    out.append(_check("heartbeat", "ok", "configured") if run.heartbeat_url(s) else
               _check("heartbeat", "warn", "no outside check: if this machine is off, nobody is told",
                      "create a check on healthchecks.io (or self-hosted Healthchecks / Uptime Kuma) with a grace "
                      "time past your send time, then set monitoring.heartbeat_url or FACTPACK_HEARTBEAT_URL"))
    h = run.lock_holder(s)
    if h and time.time() - float(h.get("started", 0)) > run.schedule_cfg(s)["max_run_min"] * 60:
        out.append(_check("stuck run", "warn", f"pid {h.get('pid')} has held the lock too long",
                          "the next `factpack run` stops it"))
    system = platform.system()
    if system == "Darwin":
        out += _doctor_macos(s)
    elif system == "Linux":
        out += _doctor_linux()
    else:
        out.append(_check("scheduler", "warn", f"{system}: no built-in scheduler support",
                          "use Docker (cron every 5 minutes) or WSL"))
    return out


def _doctor_macos(s: config.Settings) -> list[dict[str, str]]:
    out = []
    uid = os.getuid()
    loaded = [lab for lab in (LABEL, os.environ.get("FACTPACK_LAUNCHD_LABEL", "dev.factpack.daily"))
              if _sh("launchctl", "print", f"gui/{uid}/{lab}")[0] == 0]
    if not loaded:
        out.append(_check("scheduler", "fail", "no FactPack launchd job is loaded", "factpack schedule install"))
    else:
        rc, txt = _sh("launchctl", "print", f"gui/{uid}/{loaded[0]}")
        interval = re.search(r"run interval = (\d+)", txt)
        last = re.search(r"last exit code = (.+)", txt)
        if not interval:
            out.append(_check("scheduler", "warn", f"{loaded[0]} has no repeating interval: after an outage it waits "
                              "for its next fixed time", "factpack schedule install (or deploy/macos/install_launchd.py)"))
        else:
            out.append(_check("scheduler", "ok", f"{loaded[0]} every {int(interval.group(1)) // 60} min"
                              + (f", last exit {last.group(1).strip()}" if last else "")))
    _, pm = _sh("pmset", "-g")
    m = re.search(r"^\s*sleep\s+(\d+)", pm, re.M)
    sleeps = bool(m and m.group(1) != "0")
    _, sched = _sh("pmset", "-g", "sched")
    wakes = bool(re.search(r"wake(orpoweron)?", sched, re.I))
    prep = run.times_for(s, s.today()).prepare.astimezone()
    wake_at = f"{prep.hour:02d}:{max(0, prep.minute - 10):02d}:00"
    if not sleeps:
        out.append(_check("sleep", "ok", "system sleep is off"))
    elif wakes:
        out.append(_check("sleep", "ok", "sleeps, with a scheduled wake (pmset -g sched)"))
    else:
        out.append(_check("sleep", "warn", "the Mac may be asleep at prepare time and nothing wakes it",
                          f"sudo pmset -a sleep 0   or   sudo pmset repeat wakeorpoweron MTWRFSU {wake_at}"))
    ar = re.search(r"autorestart\s+(\d)", pm)
    if ar is None:
        out.append(_check("power loss", "info", "this Mac does not offer restart after power loss (laptop?)"))
    elif ar.group(1) == "1":
        out.append(_check("power loss", "ok", "restarts by itself after a power cut"))
    else:
        out.append(_check("power loss", "warn", "stays off after a power cut", "sudo pmset -a autorestart 1"))
    _, fv = _sh("fdesetup", "status")
    rc, auto = _sh("defaults", "read", "/Library/Preferences/com.apple.loginwindow", "autoLoginUser")
    auto_user = auto.strip() if rc == 0 else ""
    me = os.environ.get("USER", "")
    if "On" in fv and auto_user != me:
        out.append(_check("unattended restart", "warn",
                          "FileVault is on and no automatic login: after a restart nothing runs until someone logs in",
                          "a dedicated server can turn FileVault off and log in automatically (System Settings → "
                          "Users & Groups); otherwise keep FileVault and rely on the heartbeat to tell you, and use "
                          "`sudo fdesetup authrestart` for planned restarts"))
    elif auto_user == me:
        out.append(_check("unattended restart", "ok", f"logs in automatically as {me}"))
    else:
        out.append(_check("unattended restart", "warn", "no automatic login: after a restart nothing runs until "
                          "someone logs in", "System Settings → Users & Groups → Automatically log in as " + me))
    return out


def _doctor_linux() -> list[dict[str, str]]:
    out = []
    rc, _ = _sh("systemctl", "--user", "is-active", "factpack.timer")
    out.append(_check("scheduler", "ok", "factpack.timer is active") if rc == 0 else
               _check("scheduler", "fail", "factpack.timer is not active", "factpack schedule install"))
    _, linger = _sh("loginctl", "show-user", os.environ.get("USER", ""), "-p", "Linger")
    out.append(_check("runs without login", "ok", "lingering is on") if "Linger=yes" in linger else
               _check("runs without login", "warn", "user services stop when you log out and don't start at boot",
                      f"sudo loginctl enable-linger {os.environ.get('USER', '$USER')}"))
    return out


def render_doctor(checks: list[dict[str, str]]) -> str:
    mark = {"ok": "✓", "warn": "!", "fail": "✗", "info": "·"}
    lines = []
    for c in checks:
        lines.append(f"{mark.get(c['level'], '?')} {c['check']}: {c['detail']}")
        if c.get("fix"):
            lines.append(f"    fix: {c['fix']}")
    return "\n".join(lines)


# ---- schedule ----

def factpack_exe() -> str:
    exe = shutil.which("factpack") or str(Path(sys.argv[0]).resolve())
    if re.search(r"[/\\]\.?cache[/\\]uv[/\\]|archive-v\d", exe):
        raise config.ConfigError(f"factpack is running from a temporary uvx copy ({exe}); a scheduler needs a stable "
                                 "path: `uv tool install factpack`, then run `factpack schedule install` again")
    return exe


def _env() -> dict[str, str]:
    keep = ("FACTPACK_INSTANCE", "FACTPACK_HOME", "HTTPS_PROXY", "HTTP_PROXY", "NO_PROXY")
    env = {k: os.environ[k] for k in keep if os.environ.get(k)}
    env["PATH"] = os.pathsep.join(dict.fromkeys([str(Path(factpack_exe()).parent), str(Path.home() / ".local/bin"),
                                                 "/opt/homebrew/bin", "/usr/local/bin", "/usr/bin", "/bin"]))
    return env


def _local_hm(s: config.Settings) -> list[tuple[int, int]]:
    """Today's prepare and send times on this machine's clock (the tick is the real guarantee; these just start
    the day's work on time)."""
    tm = run.times_for(s, s.today())
    return list(dict.fromkeys((x.astimezone().hour, x.astimezone().minute) for x in (tm.prepare, tm.send)))


def schedule_files(s: config.Settings) -> dict[Path, str]:
    exe = factpack_exe()
    if platform.system() == "Darwin":
        plist = {"Label": LABEL, "ProgramArguments": [exe, "run"], "EnvironmentVariables": _env(),
                 "StartInterval": TICK_SECONDS,
                 "StartCalendarInterval": [{"Hour": h, "Minute": m} for h, m in _local_hm(s)],
                 "RunAtLoad": True, "ProcessType": "Background",
                 "StandardOutPath": str(LOG_DIR / "run.log"), "StandardErrorPath": str(LOG_DIR / "run.log")}
        return {MAC_PLIST: plistlib.dumps(plist).decode()}
    tz = s["timezone"]
    tm = run.times_for(s, datetime.now(ZoneInfo(tz)).strftime("%Y-%m-%d"))
    env = "".join(f"Environment={k}={v}\n" for k, v in _env().items())
    service = (f"[Unit]\nDescription=FactPack: one step of the daily brief\nWants=network-online.target\n"
               f"After=network-online.target\n\n[Service]\nType=oneshot\n{env}ExecStart={exe} run\n"
               "TimeoutStartSec=4h\n")
    cal = "".join(f"OnCalendar=*-*-* {x.strftime('%H:%M')}:00 {tz}\n" for x in dict.fromkeys((tm.prepare, tm.send)))
    timer = ("[Unit]\nDescription=FactPack: call `factpack run` every 5 minutes and at the prepare and send times\n\n"
             f"[Timer]\nOnBootSec=2min\nOnUnitActiveSec={TICK_SECONDS // 60}min\n{cal}Persistent=true\n"
             "AccuracySec=30s\n\n[Install]\nWantedBy=timers.target\n")
    return {SYSTEMD_DIR / "factpack.service": service, SYSTEMD_DIR / "factpack.timer": timer}


def install_schedule(s: config.Settings) -> str:
    system = platform.system()
    if system not in ("Darwin", "Linux"):
        raise config.ConfigError(f"{system}: use Docker with a 5-minute cron (`factpack run`) or WSL")
    files = schedule_files(s)
    for path, text in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    if system == "Darwin":
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        uid = os.getuid()
        _sh("launchctl", "bootout", f"gui/{uid}/{LABEL}")
        rc, err = _sh("launchctl", "bootstrap", f"gui/{uid}", str(MAC_PLIST))
        if rc != 0:
            raise config.ConfigError(f"launchctl bootstrap failed: {err}")
        return (f"installed {MAC_PLIST}: `factpack run` every {TICK_SECONDS // 60} min, at login, and at "
                + ", ".join(f"{h:02d}:{m:02d}" for h, m in _local_hm(s))
                + f" (this Mac's clock). Log: {LOG_DIR / 'run.log'}. Check the machine with `factpack doctor`.")
    for cmd in (("systemctl", "--user", "daemon-reload"), ("systemctl", "--user", "enable", "--now", "factpack.timer")):
        rc, err = _sh(*cmd)
        if rc != 0:
            raise config.ConfigError(f"{' '.join(cmd)} failed: {err}")
    return (f"installed {', '.join(str(p) for p in files)}. To keep it running without a login session: "
            f"sudo loginctl enable-linger {os.environ.get('USER', '$USER')}. Check with `factpack doctor`.")


def uninstall_schedule() -> str:
    if platform.system() == "Darwin":
        _sh("launchctl", "bootout", f"gui/{os.getuid()}/{LABEL}")
        MAC_PLIST.unlink(missing_ok=True)
        return f"removed {MAC_PLIST}"
    _sh("systemctl", "--user", "disable", "--now", "factpack.timer")
    for name in ("factpack.timer", "factpack.service"):
        (SYSTEMD_DIR / name).unlink(missing_ok=True)
    _sh("systemctl", "--user", "daemon-reload")
    return "removed the factpack systemd user units"
