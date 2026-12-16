"""The `factpack` command line.

  factpack daily [--date D] [--send | --dry-run]     build today's brief (and deliver it); safe to re-run
  factpack status [--date D]                         what exists for a day (JSON), for scripts and humans
  factpack replay --date D --out DIR                 re-run the editorial pipeline on a saved day
  factpack eval metrics|recall|claims-*|pairwise-*   measure digests (see eval/README.md)
  factpack evolve | archive | summaries | site | reports | warm | alert | pool   operations
"""
from __future__ import annotations

import argparse
import asyncio
import fcntl
import json
import logging
import os
import sys
import time
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Iterator
from zoneinfo import ZoneInfo

from . import __version__, config
from .deliver import send_alert, send_all
from .evolve import last_evolve_summary
from .fetch import PREFLIGHT_HOSTS, Fetcher, network_ok, prune_cache
from .llm import LLM, LLMFatal
from .pipeline import edit
from .pool import POOL_FILE, TEXTS_FILE, build_pool, save_texts
from .process import Seen
from .render import discord_messages, edition_filename, markdown
from . import run as run_mod
from .util import atomic_write

log = logging.getLogger("factpack")

EXIT_OK, EXIT_USAGE, EXIT_CONFIG, EXIT_NETWORK, EXIT_GATED, EXIT_DELIVERY, EXIT_LLM_ACCOUNT, EXIT_BUSY = 0, 1, 2, 10, 11, 12, 13, 14
EXIT_FINDINGS = 3  # factpack check: at least one sentence has an unsupported number or quote
LOW_BALANCE_CNY = 10.0


def today(s: config.Settings) -> str:
    return datetime.now(ZoneInfo(s["timezone"])).strftime("%Y-%m-%d")


@contextmanager
def run_lock(s: config.Settings) -> Iterator[bool]:
    """One run at a time per data dir (scheduler ticks and a manual run must not race). The holder's pid and start
    time go to daily.lock.json, so a later call can stop a run that is stuck (see run.stop_if_stuck)."""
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


def _write_edition(s: config.Settings, day: str, out_dir: Path, digest: dict) -> tuple[Path, list[str]]:
    atomic_write(out_dir / "digest.json", json.dumps(digest, ensure_ascii=False, indent=1))
    md_path = out_dir / edition_filename(s, day)
    atomic_write(md_path, markdown(s, digest))
    msgs = discord_messages(s, digest)
    atomic_write(out_dir / "discord.txt", "\n\n=====\n\n".join(msgs))
    return md_path, msgs


def build(s: config.Settings, day: str, out_dir: Path, args: argparse.Namespace,
          alert=send_alert) -> tuple[dict | None, int]:
    """Fetch → pool → editorial → digest. Returns (digest, exit code)."""
    tz = ZoneInfo(s["timezone"])
    t0 = time.time()
    timings: dict[str, float] = {}

    def lap(name: str) -> None:
        timings[name] = round(time.time() - t0 - sum(timings.values()), 1)

    llm = LLM(s)  # resolves the API key now, before minutes of fetching
    if not args.replay and not network_ok():
        log.error("network preflight failed (no answer from %s); behind a proxy set HTTPS_PROXY, or skip the check "
                  "with FACTPACK_SKIP_NETWORK_CHECK=1", ", ".join(h.split("/")[2] for h in PREFLIGHT_HOSTS))
        return None, EXIT_NETWORK

    # 1. fetch
    log.info("fetching %d sources…", sum(x.enabled for x in s.sources))
    results = asyncio.run(Fetcher(s, day, replay=args.replay).fetch_all(s.sources))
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
        alert(s, f"DeepSeek 余额只剩 ¥{balance:.2f}，快用完了，请尽快充值，否则早报会发不出去。")
    text_cache: dict = {}
    try:
        digest = edit(s, pool, llm, out_dir, lap, timings, text_cache)
    except LLMFatal as e:
        log.error("llm account failure: %s", e)
        alert(s, f"早报 {day} 暂时发不出去：{e}。修好之后会自动重试（已生成的部分不会重复）。")
        return None, EXIT_LLM_ACCOUNT
    if digest is None:
        log.error("triage produced no stories")
        return None, EXIT_GATED
    save_texts(out_dir / TEXTS_FILE, text_cache)  # replays reuse the same article text
    digest["meta"]["evolve"] = last_evolve_summary(s)
    written = sum(c.get("quality") == "llm" for c in digest["cards"])
    if written < s["quality_gate"]["min_total_items"]:  # count written cards, not just selected stories
        atomic_write(out_dir / "digest.gated.json", json.dumps(digest, ensure_ascii=False, indent=1))
        log.error("gated: only %d written stories (of %d selected)", written, len(digest["cards"]))
        return None, EXIT_GATED
    lap("render")
    _ = tz
    return digest, EXIT_OK


def build_edition(s: config.Settings, day: str, out_dir: Path, *, replay: bool = False,
                  alert=send_alert) -> tuple[dict | None, Path | None, int]:
    """Build the day's edition and write digest.json, the Markdown edition and the chat text."""
    digest, rc = build(s, day, out_dir, argparse.Namespace(replay=replay), alert=alert)
    if digest is None:
        return None, None, rc
    md_path, msgs = _write_edition(s, day, out_dir, digest)
    m = digest["meta"]
    print(json.dumps({"day": day, "messages": [len(x) for x in msgs], "stories": len(digest["cards"]),
                      **{k: m.get(k) for k in ("sources_ok", "items_fresh", "timings_s")}, "llm": m.get("llm")},
                     ensure_ascii=False))
    return digest, md_path, EXIT_OK


def deliver_edition(s: config.Settings, day: str, out_dir: Path, digest: dict, md_path: Path | None, *,
                    label: str | None = None, tag: str = "daily", dry_run: bool = False) -> tuple[int, dict]:
    """Send the edition to every target that hasn't had it; on a full daily send, mark the day delivered."""
    if md_path is None:
        md_path = out_dir / edition_filename(s, day)
        if not md_path.exists():
            md_path, _ = _write_edition(s, day, out_dir, digest)
    res = send_all(s, day, digest, md_path, tag=tag, dry_run=dry_run, label=label)
    atomic_write(out_dir / f"delivery-{tag}-result.json", json.dumps(res, ensure_ascii=False, indent=1))
    if not res["targets"]:
        log.error("no delivery target is configured (see docs/configuration.md#delivery)")
        return EXIT_DELIVERY, res
    if not res["ok"]:
        log.error("delivery failed: %s", res)
        return EXIT_DELIVERY, res
    if not dry_run and tag == "daily":
        tz = ZoneInfo(s["timezone"])
        Seen(s.data_dir / "seen.sqlite").delivered([x["url"] for c in digest["cards"] for x in c["sources"]], day)
        atomic_write(out_dir / "delivered.ok", json.dumps({"day": day, "at": datetime.now(tz).isoformat(timespec="seconds")}))
    return EXIT_OK, res


def daily(args: argparse.Namespace) -> int:
    s = config.load()
    tz = ZoneInfo(s["timezone"])
    day = args.date or today(s)
    out_dir = s.data_dir / "out" / day
    out_dir.mkdir(parents=True, exist_ok=True)
    with run_lock(s) as got:
        if not got:
            log.warning("another `factpack daily` is running for %s; exiting", s.data_dir)
            return EXIT_BUSY
        if args.send and args.tag == "daily" and (out_dir / "delivered.ok").exists():
            log.info("%s already delivered; nothing to do", day)
            return EXIT_OK
        existing = out_dir / "digest.json"
        if args.rebuild and (out_dir / "delivered.ok").exists() and not args.force:
            log.error("%s was already delivered; --rebuild would replace the sent edition (add --force to do it anyway)", day)
            return EXIT_USAGE
        if existing.exists() and not args.rebuild:  # an edition exists: (re)send it, never regenerate silently
            log.info("reusing %s (pass --rebuild to regenerate)", existing)
            digest = json.loads(existing.read_text())
            md_path = out_dir / edition_filename(s, day)
            if not md_path.exists():
                md_path, _ = _write_edition(s, day, out_dir, digest)
        else:
            digest, md_path, rc = build_edition(s, day, out_dir, replay=args.replay)
            if digest is None:
                return rc
        if args.send or args.dry_run:
            if args.send and args.hold:
                hold_until_send_time(s)
            rc, _ = deliver_edition(s, day, out_dir, digest, md_path, label=args.label, tag=args.tag,
                                    dry_run=args.dry_run)
            if rc != EXIT_OK:
                return rc
        prune_cache(s)
    _ = tz
    return EXIT_OK


def send_test_cmd(args: argparse.Namespace) -> int:
    """Check a delivery setup without building a brief: one short message per enabled target."""
    from .deliver import send_test
    res = send_test(config.load())
    print(json.dumps(res, ensure_ascii=False, indent=1))
    if not res["targets"]:
        log.error("no delivery target is configured (see docs/configuration.md#delivery)")
    return EXIT_OK if res["ok"] else EXIT_DELIVERY


def check_cmd(args: argparse.Namespace) -> int:
    """Run the guards on any text against its sources; exit 0 if every sentence is supported, 3 if any is flagged."""
    from .check import check_text, load_source, render
    text = sys.stdin.read() if args.draft == "-" else Path(args.draft).expanduser().read_text(encoding="utf-8")
    if not args.source:
        log.error("give at least one --source (a file or an article URL) to check against")
        return EXIT_USAGE
    try:
        sources = [load_source(ref, respect_robots=not args.ignore_robots) for ref in args.source]
    except (OSError, ValueError) as e:
        log.error("check: %s", e)
        return EXIT_USAGE
    report = check_text(text, sources)
    print(json.dumps(report, ensure_ascii=False, indent=1) if args.json else render(report, color=sys.stdout.isatty()))
    return EXIT_OK if report["flagged"] == 0 else EXIT_FINDINGS


def demo_cmd(args: argparse.Namespace) -> int:
    """Fictional news through the real pipeline with a scripted model; checks every guard; see factpack/demo."""
    from .demo import run
    logging.getLogger("factpack").setLevel(logging.WARNING)
    return run(Path(args.out) if args.out else None, lang=args.lang)


def _has_key(s: config.Settings) -> bool:
    try:
        config.llm_provider(s["llm"]["provider"])
        return True
    except (KeyError, config.ConfigError):
        return False


def _targets(s: config.Settings) -> list[str]:
    from .deliver import targets
    try:
        return list(targets(s))
    except Exception:
        return []


def status(args: argparse.Namespace) -> int:
    s = config.load()
    day = args.date or today(s)
    out = s.data_dir / "out" / day
    print(json.dumps({"day": day, "timezone": s["timezone"], "data_dir": str(s.data_dir),
                      "instance": str(config.instance_dir() or ""), "digest": (out / "digest.json").exists(),
                      "pool": (out / POOL_FILE).exists(), "delivered": (out / "delivered.ok").exists(),
                      "llm_provider": s["llm"].get("provider"), "llm_key": _has_key(s),
                      "sources_enabled": sum(x.enabled for x in s.sources),
                      "rsshub": bool((s.raw.get("rsshub") or {}).get("base_url")),
                      "targets": sorted(_targets(s)), "version": __version__,
                      **run_mod.status_fields(s, day)}, ensure_ascii=False))
    return EXIT_OK


def run_cmd(args: argparse.Namespace) -> int:
    """One step of the self-recovering daily run (see run.py). Meant to be called every few minutes."""
    s = config.load()
    now = datetime.fromisoformat(args.at).astimezone(ZoneInfo(s["timezone"])) if args.at else None
    rc, report = run_mod.reconcile(s, day=args.date, now=now, ignore_schedule=args.now)
    print(json.dumps(report, ensure_ascii=False))
    if report.get("action") == "sent":
        prune_cache(s)
    return rc


def doctor_cmd(args: argparse.Namespace) -> int:
    """Check this machine and configuration for what would stop the daily run; print fixes."""
    from . import ops
    checks = ops.doctor(config.load())
    print(json.dumps(checks, ensure_ascii=False, indent=1) if args.json else ops.render_doctor(checks))
    return EXIT_OK if all(c["level"] != "fail" for c in checks) else 1


def schedule_cmd(args: argparse.Namespace) -> int:
    """Install, show or remove the scheduler that calls `factpack run` (launchd on macOS, systemd on Linux)."""
    from . import ops
    s = config.load()
    if args.action == "show":
        for path, text in ops.schedule_files(s).items():
            print(f"# {path}\n{text}")
        return EXIT_OK
    if args.action == "install":
        print(ops.install_schedule(s))
        return EXIT_OK
    print(ops.uninstall_schedule())
    return EXIT_OK


def rerender(args: argparse.Namespace) -> int:
    """Re-render brief/markdown from an existing digest.json (no fetch, no LLM)."""
    s = config.load()
    tz = ZoneInfo(s["timezone"])
    day = args.date or today(s)
    out_dir = s.data_dir / "out" / day
    if not (out_dir / "digest.json").exists():
        log.error("no digest for %s in %s (run `factpack daily --date %s` first)", day, out_dir, day)
        return EXIT_USAGE
    digest = json.loads((out_dir / "digest.json").read_text())
    md_path = out_dir / edition_filename(s, day)
    sent_md = out_dir / edition_filename(s, day)
    if (out_dir / "delivered.ok").exists() and not args.force:  # never rewrite what was already sent/archived
        md_path = out_dir / edition_filename(s, day, preview=True)
    atomic_write(md_path, markdown(s, digest))
    msgs = discord_messages(s, digest)
    atomic_write(out_dir / ("discord.preview.txt" if md_path.name.endswith(".preview.md") else "discord.txt"),
                 "\n\n=====\n\n".join(msgs))
    print(json.dumps({"messages": [len(m) for m in msgs]}))
    if args.send or args.dry_run:
        attach = sent_md if sent_md.exists() and md_path != sent_md else md_path  # re-sends attach the original edition
        res = send_all(s, day, digest, attach, tag=args.tag, dry_run=args.dry_run, label=args.label,
                       only=args.only.split(",") if args.only else None)
        atomic_write(out_dir / f"delivery-{args.tag}-result.json", json.dumps(res, ensure_ascii=False, indent=1))
        if res["ok"] and args.send and args.tag == "daily" and not (out_dir / "delivered.ok").exists():
            Seen(s.data_dir / "seen.sqlite").delivered([x["url"] for c in digest["cards"] for x in c["sources"]], day)
            atomic_write(out_dir / "delivered.ok", json.dumps({"day": day, "at": datetime.now(tz).isoformat(timespec="seconds")}))
        return EXIT_OK if res["ok"] else EXIT_DELIVERY
    return EXIT_OK


def pool_cmd(args: argparse.Namespace) -> int:
    """Rebuild a past day's frozen pool from its raw feed cache (no network), so the day can be replayed."""
    from .pool import rebuild_from_cache
    s = config.load()
    path = Path(args.out) if args.out else s.data_dir / "out" / args.date / POOL_FILE
    if path.exists() and not args.force:
        log.error("%s exists (use --force)", path)
        return 1
    now = datetime.fromisoformat(args.now) if args.now else None
    try:
        pool = rebuild_from_cache(s, args.date, now)
    except (FileNotFoundError, ValueError) as e:
        log.error("pool: %s", e)
        return 1
    pool.save(path)
    print(json.dumps({"pool": str(path), "now": pool.now.isoformat(), "items": len(pool.items), **{
        k: pool.fetch_meta.get(k) for k in ("sources_total", "sources_ok", "items_fetched")}}, ensure_ascii=False))
    return EXIT_OK


def replay_cmd(args: argparse.Namespace) -> int:
    """Re-run the editorial pipeline on saved pools into --out/<day>/. Never sends, never touches delivery state,
    seen.sqlite or data/out; reuses the day's saved article texts unless --fresh-text."""
    import subprocess
    from .pool import Pool, load_texts
    s = config.load()
    tz = ZoneInfo(s["timezone"])
    pools = [Path(p) for p in (args.pool or [])] + [s.data_dir / "out" / d / POOL_FILE for d in (args.date or [])]
    if not pools:
        log.error("give --date or --pool")
        return EXIT_CONFIG
    missing = [str(p) for p in pools if not p.exists()]
    if missing:
        log.error("no saved pool: %s (pools are saved by `factpack daily`; `factpack pool --date D` rebuilds one "
                  "while the feed cache still has that day)", ", ".join(missing))
        return 1
    try:
        rev = subprocess.run(["git", "describe", "--always", "--dirty"], cwd=config.ROOT, capture_output=True,
                             text=True, timeout=10).stdout.strip()
    except Exception:
        rev = ""
    llm = LLM(s)
    rc = EXIT_OK
    for pool_path in pools:
        try:
            pool = Pool.load(pool_path)
        except ValueError as e:
            log.error("%s", e)
            rc = 1
            continue
        out_dir = Path(args.out) / pool.day
        out_dir.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        timings: dict[str, float] = {}

        def lap(name: str) -> None:
            timings[name] = round(time.time() - t0 - sum(timings.values()), 1)

        texts = {} if args.fresh_text else load_texts(pool_path.parent / TEXTS_FILE)
        try:
            digest = edit(s, pool, llm, out_dir, lap, timings, texts, generated_at=pool.now)
        except LLMFatal as e:
            log.error("llm account failure: %s", e)
            return EXIT_LLM_ACCOUNT
        if digest is None:
            log.error("%s: triage produced no stories", pool.day)
            rc = EXIT_GATED
            continue
        digest["meta"]["replay"] = {"pool": str(pool_path), "pool_origin": pool.origin, "label": args.label,
                                    "git": rev, "at": datetime.now(tz).isoformat(timespec="seconds")}
        atomic_write(out_dir / "digest.json", json.dumps(digest, ensure_ascii=False, indent=1))
        atomic_write(out_dir / edition_filename(s, pool.day), markdown(s, digest))
        print(json.dumps({"day": pool.day, "cards": len(digest["cards"]), "out": str(out_dir),
                          "llm": digest["meta"]["llm"], "timings_s": timings}, ensure_ascii=False))
    return rc


def _archive_cfg(s: config.Settings):
    from . import archive
    if not (s.raw.get("archive") or {}).get("repo") and not __import__("os").environ.get("FACTPACK_ARCHIVE_REPO"):
        log.info("archive is not configured (archive.repo); skipping")
        return None
    return archive.load_config(s)


def archive_cmd(args: argparse.Namespace) -> int:
    """Archive delivered days to your archive repo (and optional Obsidian vault); see archive.py."""
    from . import archive
    s = config.load()
    if _archive_cfg(s) is None:
        return EXIT_OK
    return archive.run(s, date=args.date, push=not args.no_push)


def summaries_cmd(args: argparse.Namespace) -> int:
    """Write weekly/monthly summaries (all due ones, or --period) into the archive repo and push."""
    from . import archive
    s = config.load()
    cfg = _archive_cfg(s)
    if cfg is None:
        return EXIT_OK
    keys = [k.strip() for k in args.period.split(",")] if args.period else None
    try:
        with archive.Lock(cfg.lock_path):
            archive.preflight(cfg)
            archive.sync_from_remote(cfg)
            if args.cmd == "site":
                h = archive.write_site(s, cfg)
            else:
                h = archive.write_summaries(s, cfg, today(s), keys, use_llm=not args.no_llm, force=args.force)
            if not args.no_push and archive.has_remote(cfg) and archive.ahead_count(cfg) > 0:
                archive.push_with_retry(cfg)
    except archive.ArchiveError as exc:
        log.error("summaries: %s", exc)
        return 1
    print(json.dumps({"commit": h}, ensure_ascii=False))
    return EXIT_OK


def reports_cmd(args: argparse.Namespace) -> int:
    from datetime import date as Date
    from . import reports
    s = config.load()
    if _archive_cfg(s) is None:
        return EXIT_OK
    day = Date.fromisoformat(args.date) if args.date else datetime.now(ZoneInfo(s["timezone"])).date()
    res = reports.send_reports(s, day, keys=args.key, dry_run=args.dry_run)
    print(json.dumps(res, ensure_ascii=False))
    return EXIT_OK if all(v.get("ok") for v in res.values()) else EXIT_DELIVERY


def warm_cmd(args: argparse.Namespace) -> int:
    s = config.load()
    day = args.date or today(s)
    base = str((s.raw.get("rsshub") or {}).get("base_url") or "")
    local = [x for x in s.sources if x.enabled and base and x.url.startswith(base)]
    res = asyncio.run(Fetcher(s, day, local_timeout=120, local_concurrency=3, local_attempts=2).fetch_all(local))
    print(json.dumps({"warmed": sum(r.ok for r in res), "failed": [r.source.id for r in res if not r.ok]}, ensure_ascii=False))
    return EXIT_OK


def evolve_cmd(args: argparse.Namespace) -> int:
    from . import evolve
    day = args.date or today(config.load())
    print(json.dumps(evolve.run(day), ensure_ascii=False, indent=1))
    return EXIT_OK


def _parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="factpack", description="A self-hosted AI news brief: every story sourced, numbers "
                                 "checked against the sources, and an evaluation harness that measures its own errors.")
    ap.add_argument("--version", action="version", version=f"factpack {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True, metavar="COMMAND")

    d = sub.add_parser("daily", help="build the day's brief into <data>/out/<day>/ and optionally deliver it")
    d.add_argument("--date", help="YYYY-MM-DD (default: today in settings.timezone)")
    dm = d.add_mutually_exclusive_group()
    dm.add_argument("--send", action="store_true", help="deliver to every enabled target")
    dm.add_argument("--dry-run", action="store_true", help="go through delivery without sending")
    d.add_argument("--rebuild", action="store_true", help="regenerate even if the day's digest.json exists")
    d.add_argument("--force", action="store_true", help="with --rebuild: allow replacing an edition that was already delivered")
    d.add_argument("--replay", action="store_true", help="use only feeds already in the day's cache (no network)")
    d.add_argument("--label", help="prefix for the first message (e.g. [SAMPLE])")
    d.add_argument("--tag", default="daily", help="delivery ledger tag (use 'sample' for previews)")
    d.add_argument("--hold", action="store_true", help="wait until delivery.send_at before sending")
    d.set_defaults(func=daily)

    rn = sub.add_parser("run", help="take the next step for today's brief (build, wait, or send); call it every few "
                        "minutes from a scheduler, and it recovers after reboots, sleep and network outages")
    rn.add_argument("--date", help="YYYY-MM-DD (default: today in settings.timezone)")
    rn.add_argument("--now", action="store_true", help="treat the schedule as reached: build and send now if not "
                    "delivered (for CI runners and manual catch-up)")
    rn.add_argument("--at", help=argparse.SUPPRESS)  # simulate the clock (ISO-8601), for tests and dry reasoning
    rn.set_defaults(func=run_cmd)
    dr = sub.add_parser("doctor", help="check this machine and config for what would stop the daily run")
    dr.add_argument("--json", action="store_true")
    dr.set_defaults(func=doctor_cmd)
    sc = sub.add_parser("schedule", help="install/show/remove the scheduler that calls `factpack run` every 5 minutes")
    sc.add_argument("action", choices=["install", "show", "uninstall"])
    sc.set_defaults(func=schedule_cmd)

    st = sub.add_parser("status", help="print what exists for a day (JSON)")
    st.add_argument("--date")
    st.set_defaults(func=status)

    r = sub.add_parser("render", help="re-render (and optionally re-send) an existing digest.json")
    r.add_argument("--date")
    rm = r.add_mutually_exclusive_group()
    rm.add_argument("--send", action="store_true")
    rm.add_argument("--dry-run", action="store_true")
    r.add_argument("--label")
    r.add_argument("--tag", default="sample")
    r.add_argument("--force", action="store_true", help="allow rewriting a delivered day")
    r.add_argument("--only", help="comma-separated target names, e.g. telegram")
    r.set_defaults(func=rerender)

    rpl = sub.add_parser("replay", help="re-run the editorial pipeline on saved pools (never sends)")
    rpl.add_argument("--date", action="append", help="day whose <data>/out/<day>/pool.json.gz to replay (repeatable)")
    rpl.add_argument("--pool", action="append", help="path to a pool.json.gz (repeatable)")
    rpl.add_argument("--out", required=True, help="output root; digests go to <out>/<day>/digest.json")
    rpl.add_argument("--label", help="free-text name of the variant being tested")
    rpl.add_argument("--fresh-text", action="store_true", help="refetch article text instead of the saved texts")
    rpl.set_defaults(func=replay_cmd)

    po = sub.add_parser("pool", help="rebuild a past day's frozen pool from the feed cache (for replay)")
    po.add_argument("--date", required=True)
    po.add_argument("--now", help="fetch time ISO-8601 (default: from that day's digest.json)")
    po.add_argument("--out", help="default: <data>/out/<date>/pool.json.gz")
    po.add_argument("--force", action="store_true")
    po.set_defaults(func=pool_cmd)

    from .evals.cli import add_parser as add_eval_parser
    add_eval_parser(sub)

    ev = sub.add_parser("evolve", help="self-maintenance: source health, source and people discovery")
    ev.add_argument("--date")
    ev.set_defaults(func=evolve_cmd)
    ar = sub.add_parser("archive", help="commit delivered days to your archive repo (archive.repo)")
    ar.add_argument("--date", help="YYYY-MM-DD (default: today + catch-up of missed delivered days)")
    ar.add_argument("--no-push", action="store_true", help="commit locally, do not push")
    ar.set_defaults(func=archive_cmd)
    sm = sub.add_parser("summaries", help="write weekly/monthly reports into the archive repo")
    sm.add_argument("--period", help="e.g. 2026-W45 or 2026-10 (comma-separated); default: all due periods")
    sm.add_argument("--no-llm", action="store_true", help="skeleton only; narrative left pending")
    sm.add_argument("--force", action="store_true", help="regenerate the narrative even if already done")
    sm.add_argument("--no-push", action="store_true", help="commit locally, do not push")
    sm.set_defaults(func=summaries_cmd)
    si = sub.add_parser("site", help="rebuild the archive repo's README calendar, month pages and indexes")
    si.add_argument("--no-push", action="store_true", help="commit locally, do not push")
    si.set_defaults(func=summaries_cmd, period=None, no_llm=True, force=False)
    rp = sub.add_parser("reports", help="deliver newly written weekly/monthly reports")
    rp.add_argument("--date")
    rp.add_argument("--key", action="append", help="specific report key, e.g. 2026-W48 or 2026-11")
    rp.add_argument("--dry-run", action="store_true")
    rp.set_defaults(func=reports_cmd)
    w = sub.add_parser("warm", help="pre-fetch slow RSSHub routes into today's cache")
    w.add_argument("--date")
    w.set_defaults(func=warm_cmd)
    ck = sub.add_parser("check", help="check any text's numbers and quotes against its sources (the pipeline's guards)")
    ck.add_argument("draft", help="file with the text to check, or - for stdin")
    ck.add_argument("--source", "-s", action="append", help="a source file or article URL (repeatable)")
    ck.add_argument("--json", action="store_true", help="machine-readable report (for agents and CI)")
    ck.add_argument("--ignore-robots", action="store_true", help="fetch source URLs even if robots.txt disallows it")
    ck.set_defaults(func=check_cmd)
    de = sub.add_parser("demo", help="run the real pipeline on fictional news: offline, no API key, ~2 seconds")
    de.add_argument("--out", help="output directory (default: <data dir>/demo)")
    de.add_argument("--lang", choices=["en", "zh"], default="en", help="output language of the demo brief (default: en)")
    de.set_defaults(func=demo_cmd)
    al = sub.add_parser("alert", help="post a short operational alert to the first delivery target")
    al.add_argument("text")
    al.set_defaults(func=lambda a: EXIT_OK if send_alert(config.load(), a.text) else EXIT_DELIVERY)
    tst = sub.add_parser("send-test", help="send a one-line test message to every enabled delivery target")
    tst.set_defaults(func=send_test_cmd)
    return ap


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    if args.cmd == "eval":
        from .evals.cli import run as run_eval
        return run_eval(args)
    try:
        return args.func(args)
    except config.ConfigError as e:
        print(f"factpack: configuration error: {e}", file=sys.stderr)
        return EXIT_CONFIG


if __name__ == "__main__":
    sys.exit(main())
