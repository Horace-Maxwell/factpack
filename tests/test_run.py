"""`factpack run`: whole days simulated on a fake clock (outages, a machine that was off, backoff, give-up)."""
import json
import os
import signal
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from factpack import cli, config, ops
from factpack import run as R

NY = ZoneInfo("America/New_York")
DAY = "2026-12-03"


def at(hhmm: str, day: str = DAY) -> datetime:
    h, m = map(int, hhmm.split(":"))
    return datetime.strptime(day, "%Y-%m-%d").replace(hour=h, minute=m, tzinfo=NY)


class World:
    """Fakes for the network, the build, delivery, alerts and heartbeat pings, with a record of every call."""

    def __init__(self, s: config.Settings):
        self.s = s
        self.online = True
        self.build_rc = 0
        self.deliver_rc = [0]
        self.calls: list[tuple] = []
        self.alerts: list[str] = []
        self.pings: list[str] = []
        self.build_alert_text: str | None = None

    def network(self) -> bool:
        return self.online

    def build(self, s, day, out_dir: Path, alert):
        self.calls.append(("build", day))
        if self.build_alert_text:
            alert(s, self.build_alert_text)
        if self.build_rc:
            return None, None, self.build_rc
        digest = {"cards": [], "meta": {}}
        (out_dir / "digest.json").write_text(json.dumps(digest))
        return digest, out_dir / "x.md", 0

    def deliver(self, s, day, out_dir: Path, digest, md_path, label=None):
        rc = self.deliver_rc.pop(0) if len(self.deliver_rc) > 1 else self.deliver_rc[0]
        self.calls.append(("send", day, label))
        if rc == 0:
            (out_dir / "delivered.ok").write_text("{}")
        return rc, {"ok": rc == 0, "targets": {"telegram": {"ok": rc == 0}}}

    def alert(self, s, text: str) -> bool:
        if not self.online:
            return False
        self.alerts.append(text)
        return True

    def ping(self, url, suffix):
        self.pings.append(suffix)

    def tick(self, now: datetime, **kw):
        return R.reconcile(self.s, now=now, build_fn=self.build, deliver_fn=self.deliver, alert_fn=self.alert,
                           network_fn=self.network, ping_fn=self.ping, after_fn=lambda s, d, task: True, **kw)

    def sends(self):
        return [c for c in self.calls if c[0] == "send"]

    def builds(self):
        return [c for c in self.calls if c[0] == "build"]


@pytest.fixture
def world(monkeypatch):
    s = config.load()
    s.raw["output"] = {"language": "zh"}
    return World(s)


def every(start: str, end: str, minutes: int = 5):
    t, stop = at(start), at(end)
    while t <= stop:
        yield t
        t += timedelta(minutes=minutes)


def test_normal_morning(world):
    assert world.tick(at("08:00"))[1]["action"] == "wait"
    rc, r = world.tick(at("08:30"))
    assert rc == 0 and r["action"] == "hold" and len(world.builds()) == 1 and not world.sends()
    assert world.tick(at("08:35"))[1]["action"] == "hold"
    rc, r = world.tick(at("09:00"))
    assert r["action"] == "sent" and world.sends() == [("send", DAY, None)]  # on time: no late note
    for t in every("09:05", "22:55", 30):
        assert world.tick(t)[1]["action"] == "done"
    assert len(world.builds()) == 1 and len(world.sends()) == 1 and not world.alerts


def test_network_outage_until_after_the_last_old_slot(world):
    """The reported bug: the network comes back at 12:47, after every fixed slot; the next tick finishes the day."""
    world.online = False
    for t in every("08:30", "12:45"):
        rc, r = world.tick(t)
        assert rc == R.EXIT_NETWORK and r["kind"] == "network"
    assert not world.builds() and not world.alerts  # alerts can't get out while offline, and nothing is spammed
    world.online = True
    rc, r = world.tick(at("12:47"))
    assert rc == 0 and r["action"] == "sent"
    (_, _, label), = world.sends()
    assert label.startswith("⏰") and "3 小时 47 分" in label and "网络中断" in label
    assert world.tick(at("12:52"))[1]["action"] == "done" and len(world.sends()) == 1


def test_overdue_alert_once_then_late_note(world):
    world.build_rc = R.EXIT_GATED
    for t in every("08:30", "10:30"):
        world.tick(t)
    assert len(world.alerts) == 1 and "还没发出去" in world.alerts[0] and "抓取失败" in world.alerts[0]
    world.build_rc = 0
    for t in every("10:35", "12:00"):
        if world.tick(t)[1]["action"] == "sent":
            break
    (_, _, label), = world.sends()
    assert "抓取失败" in label and len(world.alerts) == 1


def test_machine_was_off_until_afternoon(world):
    rc, r = world.tick(at("13:10"))  # first call of the day
    assert r["action"] == "sent"
    (_, _, label), = world.sends()
    assert "电脑关机或休眠" in label and "4 小时 10 分" in label


def test_backoff_spaces_out_failed_builds(world):
    world.build_rc = R.EXIT_GATED
    world.tick(at("08:30"))
    assert world.tick(at("08:35"))[1]["action"] == "backoff"
    assert len(world.builds()) == 1
    world.tick(at("08:40"))  # 10 min after the first failure
    assert len(world.builds()) == 2
    assert world.tick(at("08:55"))[1]["action"] == "backoff"  # second failure: 20 min
    world.tick(at("09:00"))
    assert len(world.builds()) == 3


def test_give_up_once_at_the_end_of_the_day(world):
    world.online = False
    for t in every("22:30", "22:55"):
        world.tick(t)
    world.online = True
    world.deliver_rc = [R.EXIT_DELIVERY]
    rc, r = world.tick(at("23:00"))
    assert r["action"] == "give_up" and len(world.alerts) == 1 and "没能发出" in world.alerts[0]
    assert world.tick(at("23:30"))[1]["action"] == "gave_up" and len(world.alerts) == 1
    assert "/fail" in world.pings


def test_partial_delivery_retries_with_the_same_note(world):
    world.deliver_rc = [R.EXIT_DELIVERY, 0]
    world.tick(at("10:00"))  # late: builds and tries to send
    world.tick(at("10:02"))  # 2-minute delivery backoff: not yet
    world.tick(at("10:05"))
    labels = [c[2] for c in world.sends()]
    assert len(labels) == 2 and labels[0] == labels[1] and labels[0]  # identical note keeps the send ledger valid


def test_build_alerts_go_out_once_per_day(world):
    world.build_alert_text = "DeepSeek 余额只剩 ¥3.00"
    world.build_rc = R.EXIT_LLM_ACCOUNT
    world.tick(at("08:30"))
    world.tick(at("09:00"))
    assert sum("余额" in a for a in world.alerts) == 1


def test_config_error_is_recorded_and_retried_slowly(world):
    def broken(*a, **k):
        raise config.ConfigError("no API key for LLM provider 'deepseek'")
    world.build = broken
    rc, r = world.tick(at("09:30"))
    assert rc == R.EXIT_CONFIG and r["kind"] == "config" and "API key" in r["error"]
    assert len(world.alerts) == 1 and "配置有问题" in world.alerts[0]
    assert world.tick(at("09:45"))[1]["action"] == "backoff"  # 30 min: a person has to fix it


def test_now_flag_ignores_the_clock(world):
    rc, r = world.tick(at("06:23"), ignore_schedule=True)
    assert r["action"] == "sent" and world.sends()[0][2] is None


def test_heartbeat_start_then_success(world):
    world.tick(at("08:30"))
    world.tick(at("09:00"))
    assert world.pings == ["/start", "/start", ""]


def test_after_delivery_tasks_run_once(world):
    world.s.raw["schedule"] = {"after_delivery": ["archive", "reports", "bogus"]}
    ran = []
    kw = dict(build_fn=world.build, deliver_fn=world.deliver, alert_fn=world.alert, network_fn=world.network,
              ping_fn=world.ping, after_fn=lambda s, d, task: ran.append(task) or True)
    R.reconcile(world.s, now=at("09:00"), **kw)
    R.reconcile(world.s, now=at("09:05"), **kw)
    assert ran == ["archive", "reports"]


def test_stuck_run_is_stopped_by_the_next_call(world):
    import fcntl
    s = world.s
    s.data_dir.mkdir(parents=True, exist_ok=True)
    victim = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], start_new_session=True)
    try:
        (s.data_dir / "daily.lock.json").write_text(json.dumps({"pid": victim.pid, "pgid": victim.pid,
                                                                  "started": time.time() - 4 * 3600}))
        with (s.data_dir / "daily.lock").open("w") as f:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)  # the stuck run still holds the lock
            rc, r = world.tick(at("09:30"))
            assert rc == R.EXIT_BUSY and "stuck" in r["detail"]
        assert victim.wait(timeout=10) == -signal.SIGTERM
    finally:
        if victim.poll() is None:
            victim.kill()


def test_status_reports_the_next_step(world, capsys):
    assert cli.main(["status"]) == 0
    st = json.loads(capsys.readouterr().out)
    assert st["next_action"] in ("wait", "build", "hold", "send", "give_up", "gave_up", "done")
    assert st["send_at"].endswith("09:00-05:00") and st["heartbeat"] is False


def test_env_file_fills_missing_keys_only(tmp_path, monkeypatch):
    inst = tmp_path / "inst"
    inst.mkdir()
    (inst / ".env").write_text('# keys\nFACTPACK_DEEPSEEK_API_KEY="sk-test"\nexport FACTPACK_LANGUAGE=en\nBAD LINE\n')
    monkeypatch.setenv("FACTPACK_INSTANCE", str(inst))
    monkeypatch.setenv("FACTPACK_LANGUAGE", "zh")  # already set: the file must not override it
    monkeypatch.delenv("FACTPACK_DEEPSEEK_API_KEY", raising=False)
    s = config.load()
    assert os.environ["FACTPACK_DEEPSEEK_API_KEY"] == "sk-test" and s["output"]["language"] == "zh"
    monkeypatch.delenv("FACTPACK_DEEPSEEK_API_KEY")


def test_send_at_override_from_env(monkeypatch):
    monkeypatch.setenv("FACTPACK_SEND_AT", "07:15")
    tm = R.times_for(config.load(), DAY)
    assert (tm.prepare.strftime("%H:%M"), tm.send.strftime("%H:%M")) == ("06:45", "07:15")  # prep moves earlier
    monkeypatch.setenv("FACTPACK_PREPARE_AT", "05:00")
    tm = R.times_for(config.load(), DAY)
    assert (tm.prepare.strftime("%H:%M"), tm.send.strftime("%H:%M")) == ("05:00", "07:15")
    monkeypatch.setenv("FACTPACK_SEND_AT", "7am")
    with pytest.raises(config.ConfigError):
        config.load()


@pytest.mark.parametrize("system", ["Darwin", "Linux"])
def test_schedule_files(monkeypatch, system):
    monkeypatch.setattr(ops.platform, "system", lambda: system)
    monkeypatch.setattr(ops, "factpack_exe", lambda: "/opt/factpack/bin/factpack")
    files = ops.schedule_files(config.load())
    text = "\n".join(files.values())
    assert "/opt/factpack/bin/factpack" in text
    if system == "Darwin":
        assert "<key>StartInterval</key>\n\t<integer>300</integer>" in text and "<key>RunAtLoad</key>\n\t<true/>" in text
    else:
        assert "Persistent=true" in text and "OnUnitActiveSec=5min" in text and "America/New_York" in text


def test_uvx_path_is_refused(monkeypatch):
    monkeypatch.setattr(ops.shutil, "which", lambda name: "/Users/x/.cache/uv/archive-v0/abc/bin/factpack")
    with pytest.raises(config.ConfigError):
        ops.factpack_exe()
