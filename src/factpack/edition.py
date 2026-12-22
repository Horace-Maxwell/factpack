"""One day's edition: build it, write it to disk, and deliver it once."""
from __future__ import annotations

import asyncio
import json
import logging
import time
from datetime import datetime
from pathlib import Path
from typing import Callable
from zoneinfo import ZoneInfo

from . import config
from .deliver import send_alert, send_all
from .evolve import last_evolve_summary
from .fetch import PREFLIGHT_HOSTS, Fetcher, network_ok
from .i18n import lang_of, t
from .llm import LLM, LLMFatal
from .pipeline import edit
from .pool import POOL_FILE, TEXTS_FILE, build_pool, save_texts
from .process import Seen
from .render import discord_messages, edition_filename, markdown
from .util import EXIT_DELIVERY, EXIT_GATED, EXIT_LLM_ACCOUNT, EXIT_NETWORK, EXIT_OK, atomic_write, stopwatch

log = logging.getLogger("factpack")
LOW_BALANCE_CNY = 10.0


def hold_until_send_time(s: config.Settings) -> None:
    """Content is prepared early; delivery waits for delivery.send_at (in settings timezone). Late runs send at once."""
    at = s["delivery"].get("send_at")
    if not at:
        return
    tz = ZoneInfo(s["timezone"])
    now = datetime.now(tz)
    hh, mm = map(int, at.split(":"))
    target = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if now < target:
        log.info("holding until %s %s", at, s["timezone"])
        time.sleep((target - now).total_seconds())


def write_edition(s: config.Settings, day: str, out_dir: Path, digest: dict) -> tuple[Path, list[str]]:
    atomic_write(out_dir / "digest.json", json.dumps(digest, ensure_ascii=False, indent=1))
    md_path = out_dir / edition_filename(s, day)
    atomic_write(md_path, markdown(s, digest))
    msgs = discord_messages(s, digest)
    atomic_write(out_dir / "discord.txt", "\n\n=====\n\n".join(msgs))
    return md_path, msgs


def build(s: config.Settings, day: str, out_dir: Path, *, replay: bool = False,
          alert: Callable[[config.Settings, str], bool] = send_alert) -> tuple[dict | None, int]:
    """Fetch → pool → editorial → digest. Returns (digest, exit code)."""
    timings: dict[str, float] = {}
    lap = stopwatch(timings)

    llm = LLM(s)  # resolves the API key now, before minutes of fetching
    if not replay and not network_ok():
        log.error("network preflight failed (no answer from %s); behind a proxy set HTTPS_PROXY, or skip the check "
                  "with FACTPACK_SKIP_NETWORK_CHECK=1", ", ".join(h.split("/")[2] for h in PREFLIGHT_HOSTS))
        return None, EXIT_NETWORK

    # 1. fetch
    log.info("fetching %d sources…", sum(x.enabled for x in s.sources))
    results = asyncio.run(Fetcher(s, day, replay=replay).fetch_all(s.sources))
    failed = [r for r in results if not r.ok]
    atomic_write(out_dir / "fetch_health.json", json.dumps({r.source.id: {
        "ok": r.ok, "error": r.error, "n": len(r.items),
        "newest": max((i.published.isoformat() for i in r.items if i.published), default=None)} for r in results}))
    lap("fetch")
    log.info("fetched %d/%d sources, %d items", len(results) - len(failed), len(results), sum(len(r.items) for r in results))
    if len(failed) / max(1, len(results)) > s["quality_gate"]["max_source_failure_ratio"]:
        log.error("gated: %d of %d sources failed", len(failed), len(results))
        return None, EXIT_GATED

    # 2. deterministic filters → the day's frozen pool (`factpack replay` re-runs everything after this point)
    seen = Seen(s.data_dir / "seen.sqlite")
    pool = build_pool(s, day, results, seen)
    pool.save(out_dir / POOL_FILE)

    # 3. LLM editorial
    balance = llm.balance()
    if balance is not None and balance < LOW_BALANCE_CNY:
        alert(s, t(lang_of(s), "low_balance", n=f"{balance:.2f}"))
    text_cache: dict = {}
    try:
        digest = edit(s, pool, llm, out_dir, lap, timings, text_cache)
    except LLMFatal as e:
        log.error("llm account failure: %s", e)
        alert(s, t(lang_of(s), "model_down", day=day, e=e))
        return None, EXIT_LLM_ACCOUNT
    if digest is None:
        log.error("triage produced no stories")
        return None, EXIT_GATED
    save_texts(out_dir / TEXTS_FILE, text_cache)  # replays reuse the same article text
    digest["meta"]["evolve"] = last_evolve_summary(s)
    written = sum(c.get("quality") == "llm" for c in digest["cards"])
    if written < least(s):  # count written cards, not just selected stories
        atomic_write(out_dir / "digest.gated.json", json.dumps(digest, ensure_ascii=False, indent=1))
        log.error("gated: only %d written stories (of %d selected)", written, len(digest["cards"]))
        return None, EXIT_GATED
    lap("render")
    return digest, EXIT_OK


def least(s: config.Settings) -> int:
    """Fewer written stories than this and the edition is held back: half of what its sections ask for, in a short one."""
    return min(int(s["quality_gate"]["min_total_items"]), max(2, sum(x.get("quota", 0) for x in s.sections) // 2))


def build_edition(s: config.Settings, day: str, out_dir: Path, *, replay: bool = False,
                  alert: Callable[[config.Settings, str], bool] = send_alert) -> tuple[dict | None, Path | None, int]:
    """Build the day's edition and write digest.json, the Markdown edition and the chat text."""
    digest, rc = build(s, day, out_dir, replay=replay, alert=alert)
    if digest is None:
        return None, None, rc
    md_path, msgs = write_edition(s, day, out_dir, digest)
    m = digest["meta"]
    print(json.dumps({"day": day, "messages": [len(x) for x in msgs], "stories": len(digest["cards"]),
                      **{k: m.get(k) for k in ("sources_ok", "items_fresh", "timings_s")}, "llm": m.get("llm")},
                     ensure_ascii=False))
    return digest, md_path, EXIT_OK


def mark_delivered(s: config.Settings, day: str, out_dir: Path, digest: dict) -> None:
    """The day is done: its links count as told, and no later run sends it again."""
    Seen(s.data_dir / "seen.sqlite").delivered([x["url"] for c in digest["cards"] for x in c["sources"]], day)
    at = datetime.now(ZoneInfo(s["timezone"])).isoformat(timespec="seconds")
    atomic_write(out_dir / "delivered.ok", json.dumps({"day": day, "at": at}))


def deliver_edition(s: config.Settings, day: str, out_dir: Path, digest: dict, md_path: Path | None, *,
                    label: str | None = None, tag: str = "daily", dry_run: bool = False) -> tuple[int, dict]:
    """Send the edition to every target that hasn't had it; on a full daily send, mark the day delivered."""
    if md_path is None:
        md_path = out_dir / edition_filename(s, day)
        if not md_path.exists():
            md_path, _ = write_edition(s, day, out_dir, digest)
    res = send_all(s, day, digest, md_path, tag=tag, dry_run=dry_run, label=label)
    atomic_write(out_dir / f"delivery-{tag}-result.json", json.dumps(res, ensure_ascii=False, indent=1))
    if not res["targets"] and s["delivery"].get("app"):  # read in the app: written is delivered
        res = {**res, "ok": True, "targets": {"app": {"ok": True}}}
    if not res["targets"]:
        log.error("no delivery target is configured (see docs/configuration.md#delivery)")
        return EXIT_DELIVERY, res
    if not res["ok"]:
        log.error("delivery failed: %s", res)
        return EXIT_DELIVERY, res
    if not dry_run and tag == "daily":
        mark_delivered(s, day, out_dir, digest)
    return EXIT_OK, res
