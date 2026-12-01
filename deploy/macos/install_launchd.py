"""Install or refresh the launchd job for the reference macOS deployment.

One LaunchAgent runs deploy/macos/run_daily.sh every 5 minutes, at login, and at today's prepare and send times
(converted to this Mac's clock). The 5-minute tick is what makes the run recover after a reboot, sleep or a network
outage; the fixed times only start the day's work on the minute. The old separate watchdog job is removed.

    uv run python deploy/macos/install_launchd.py      # re-run after changing schedule times or the Mac's time zone
Then check the machine with `uv run factpack doctor`.
"""
import json
import os
import plistlib
import subprocess
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent  # deploy/macos
ROOT = HERE.parents[1]
LOGS = Path.home() / "Library/Logs/factpack"
LOGS.mkdir(parents=True, exist_ok=True)
LABEL = os.environ.get("FACTPACK_LAUNCHD_LABEL", "dev.factpack.daily")
DEST = Path.home() / "Library/LaunchAgents" / f"{LABEL}.plist"
TICK_SECONDS = 300

# prepare/send times come from the engine (settings.timezone), so this file never hard-codes a time zone
env = dict(os.environ)
envfile = HERE / "env"
if envfile.exists():
    out = subprocess.run(["/bin/zsh", "-c", f"source {envfile} && env -0"], capture_output=True, check=True)
    env.update(dict(x.split("=", 1) for x in out.stdout.decode().split("\0") if "=" in x))
st = json.loads(subprocess.run(["uv", "run", "--frozen", "factpack", "status"], cwd=ROOT, env=env,
                               capture_output=True, text=True, check=True).stdout)
local = []
for key in ("prepare_at", "send_at"):
    t = datetime.fromisoformat(st[key]).astimezone()
    if {"Hour": t.hour, "Minute": t.minute} not in local:
        local.append({"Hour": t.hour, "Minute": t.minute})

plist = {
    "Label": LABEL,
    "ProgramArguments": ["/bin/zsh", str(HERE / "run_daily.sh")],
    "StartInterval": TICK_SECONDS,
    "StartCalendarInterval": local,
    "RunAtLoad": True,  # at login: catch up a day missed while the Mac was off
    "ProcessType": "Background",
    "StandardOutPath": str(LOGS / "daily.out.log"),
    "StandardErrorPath": str(LOGS / "daily.err.log"),
}
DEST.parent.mkdir(parents=True, exist_ok=True)
DEST.write_bytes(plistlib.dumps(plist))
uid = os.getuid()
subprocess.run(["launchctl", "bootout", f"gui/{uid}/{LABEL}"], capture_output=True)
subprocess.run(["launchctl", "bootstrap", f"gui/{uid}", str(DEST)], check=True)
print(f"{LABEL}: every {TICK_SECONDS // 60} min, at login, and at",
      ", ".join(f"{x['Hour']:02d}:{x['Minute']:02d}" for x in local), datetime.now().astimezone().tzname())

# the 5-minute tick replaces the old watchdog job
old = f"{LABEL}-watchdog"
subprocess.run(["launchctl", "bootout", f"gui/{uid}/{old}"], capture_output=True)
old_plist = Path.home() / "Library/LaunchAgents" / f"{old}.plist"
if old_plist.exists():
    old_plist.unlink()
    print(f"removed the old watchdog job {old}")
