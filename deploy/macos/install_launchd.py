"""Install/refresh the launchd job. The schedule is defined in America/New_York (send 09:00 ET);
launchd fires on the Mac's local clock, so ET times are converted to local time here.
Re-run after changing the Mac's time zone:  uv run python deploy/macos/install_launchd.py"""
import os
import plistlib
import subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
SLOTS_ET = [(8, 30), (10, 0), (11, 30)]  # 08:30 prepare (warm+build, hold until 09:00 send); 10:00/11:30 catch-ups
HERE = Path(__file__).resolve().parent  # deploy/macos
LOGS = Path.home() / "Library/Logs/factpack"
LOGS.mkdir(parents=True, exist_ok=True)
LABEL = os.environ.get("FACTPACK_LAUNCHD_LABEL", "dev.factpack.daily")
DEST = Path.home() / "Library/LaunchAgents" / f"{LABEL}.plist"

today = datetime.now(ET).date()
local = []
for h, m in SLOTS_ET:
    t = datetime(today.year, today.month, today.day, h, m, tzinfo=ET).astimezone()  # → local tz
    local.append({"Hour": t.hour, "Minute": t.minute})
plist = {
    "Label": LABEL,
    "ProgramArguments": ["/bin/zsh", str(HERE / "run_daily.sh")],
    "StartCalendarInterval": local,
    "RunAtLoad": False,
    "StandardOutPath": str(LOGS / "daily.out.log"),
    "StandardErrorPath": str(LOGS / "daily.err.log"),
}
DEST.write_bytes(plistlib.dumps(plist))
uid = os.getuid()
subprocess.run(["launchctl", "bootout", f"gui/{uid}/{LABEL}"], capture_output=True)
subprocess.run(["launchctl", "bootstrap", f"gui/{uid}", str(DEST)], check=True)
print("ET slots", SLOTS_ET, "→ local", [(x["Hour"], x["Minute"]) for x in local], datetime.now().astimezone().tzname())

# watchdog: re-runs and alerts if the day is still undelivered at 09:20 / 12:00 ET
WD_LABEL, WD_SLOTS_ET = LABEL + "-watchdog", [(9, 20), (12, 0)]
wd_local = []
for h, m in WD_SLOTS_ET:
    t = datetime(today.year, today.month, today.day, h, m, tzinfo=ET).astimezone()
    wd_local.append({"Hour": t.hour, "Minute": t.minute})
wd = {"Label": WD_LABEL, "ProgramArguments": ["/bin/zsh", str(HERE / "watchdog.sh")], "StartCalendarInterval": wd_local,
      "RunAtLoad": True,  # after a reboot/login, catch up a missed day immediately
      "StandardOutPath": str(LOGS / "watchdog.out.log"),
      "StandardErrorPath": str(LOGS / "watchdog.err.log")}
wd_dest = Path.home() / "Library/LaunchAgents" / f"{WD_LABEL}.plist"
wd_dest.write_bytes(plistlib.dumps(wd))
subprocess.run(["launchctl", "bootout", f"gui/{uid}/{WD_LABEL}"], capture_output=True)
subprocess.run(["launchctl", "bootstrap", f"gui/{uid}", str(wd_dest)], check=True)
print("watchdog ET", WD_SLOTS_ET, "→ local", [(x["Hour"], x["Minute"]) for x in wd_local])
