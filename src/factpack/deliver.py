"""Delivery to chat channels, with a per-message ledger so retries never double-send.

Built-in channels (enable any number in settings `delivery.*`):

- `discord_webhook` — a Discord channel webhook (URL from `delivery.discord_webhook.url` or FACTPACK_DISCORD_WEBHOOK_URL);
  mentions are disabled, so nothing in a brief can ping anyone.
- `telegram` — a Telegram bot (token from FACTPACK_TELEGRAM_BOT_TOKEN, chat from `delivery.telegram.chat_id` or
  FACTPACK_TELEGRAM_CHAT_ID).
- `discord` / `whatsapp` — through the OpenClaw CLI (`openclaw message send`), for deployments that already run it.
  WhatsApp via OpenClaw uses a linked WhatsApp Web session, which is not an official API; use it at your own risk.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any

import httpx

from .config import Settings, expand
from .util import atomic_write

log = logging.getLogger(__name__)


# ---------------------------------------------------------------- channel senders: (text, media|None) -> error|None

def _openclaw(target: dict[str, Any], text: str, media: Path | None, dry_run: bool) -> str | None:
    cmd = ["openclaw", "message", "send", "--channel", target["channel"], "--account", target["account_id"],
           "--target", target["target"], "--message", text]
    if media:
        cmd += ["--media", str(media)]
        if target.get("force_document"):
            cmd.append("--force-document")
    if dry_run:
        cmd.append("--dry-run")
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    return None if r.returncode == 0 else (r.stderr or r.stdout)[-300:]


def _discord_webhook(target: dict[str, Any], text: str, media: Path | None, dry_run: bool) -> str | None:
    if dry_run:
        return None
    payload = {"content": text[:2000], "allowed_mentions": {"parse": []}}
    if media:
        with media.open("rb") as f:
            r = httpx.post(target["url"], data={"payload_json": json.dumps(payload)}, files={"files[0]": (media.name, f)},
                           timeout=60)
    else:
        r = httpx.post(target["url"], json=payload, timeout=30)
    return None if r.status_code < 300 else f"HTTP {r.status_code}: {r.text[:200]}"


def _telegram(target: dict[str, Any], text: str, media: Path | None, dry_run: bool) -> str | None:
    if dry_run:
        return None
    base = f"https://api.telegram.org/bot{target['token']}"
    plain = re.sub(r"\*\*|__|(?<!\w)\*(?!\s)|(?<!\s)\*(?!\w)", "", text)  # no parse_mode: strip markdown emphasis
    if media:
        with media.open("rb") as f:
            r = httpx.post(f"{base}/sendDocument", data={"chat_id": target["chat_id"], "caption": plain[:1000]},
                           files={"document": (media.name, f)}, timeout=60)
    else:
        r = httpx.post(f"{base}/sendMessage", json={"chat_id": target["chat_id"], "text": plain[:4096],
                                                    "disable_web_page_preview": True}, timeout=30)
    return None if r.status_code < 300 else f"HTTP {r.status_code}: {r.text[:200]}"


SENDERS = {"openclaw": _openclaw, "discord_webhook": _discord_webhook, "telegram": _telegram}


def targets(settings: Settings) -> dict[str, dict[str, Any]]:
    """Enabled delivery targets by name. Each has a `kind` (a SENDERS key) and that sender's fields."""
    cfg = settings["delivery"]
    out: dict[str, dict[str, Any]] = {}
    if cfg.get("discord", {}).get("enabled", False):
        out["discord"] = {"kind": "openclaw", **settings.discord_target()}
    wa = cfg.get("whatsapp") or {}
    if wa.get("enabled") and wa.get("target"):
        out["whatsapp"] = {"kind": "openclaw", "channel": "whatsapp", "account_id": wa.get("account", "default"),
                           "target": wa["target"], "force_document": True}
    dw = cfg.get("discord_webhook") or {}
    url = dw.get("url") or os.environ.get("FACTPACK_DISCORD_WEBHOOK_URL")
    if dw.get("enabled") and url:
        out["discord_webhook"] = {"kind": "discord_webhook", "url": url}
    tg = cfg.get("telegram") or {}
    token, chat = os.environ.get("FACTPACK_TELEGRAM_BOT_TOKEN"), tg.get("chat_id") or os.environ.get("FACTPACK_TELEGRAM_CHAT_ID")
    if tg.get("enabled") and token and chat:
        out["telegram"] = {"kind": "telegram", "token": token, "chat_id": chat}
    return out


def messages_for(name: str, settings: Settings, digest: dict[str, Any]) -> list[str]:
    from .render import discord_messages, whatsapp_messages
    return discord_messages(settings, digest) if name in ("discord", "discord_webhook") else whatsapp_messages(settings, digest)


def send_messages(settings: Settings, day: str, messages: list[str], attachment: Path | None, *, tag: str = "daily",
                  dry_run: bool = False, target: dict[str, Any]) -> dict[str, Any]:
    """Send messages (+ the full Markdown as the last message) to one target; the ledger skips what already went."""
    ledger_path = settings.data_dir / "out" / day / f"delivery-{tag}.json"
    ledger = json.loads(ledger_path.read_text()) if ledger_path.exists() else {"sent": []}
    send = SENDERS[target.get("kind", "openclaw")]
    media = None
    if attachment and settings["delivery"].get("discord", {}).get("attach_full_markdown", True):
        if target.get("kind", "openclaw") == "openclaw":  # OpenClaw only reads attachments from its media dir
            root = expand(settings["paths"]["outbound_media"])
            root.mkdir(parents=True, exist_ok=True)
            media = root / attachment.name
            shutil.copy2(attachment, media)
        else:
            media = attachment
        messages = list(messages) + [f"📎 完整版 · {attachment.name.rsplit('.', 1)[0]}"]
    results = []
    for n, text in enumerate(messages):
        key = hashlib.sha1(f"{n}:{text}".encode()).hexdigest()[:12]
        if key in ledger["sent"]:
            results.append({"n": n, "skipped": "already sent"})
            continue
        last = len(messages) - 1
        ok, err = False, ""
        for attempt in range(3):
            try:
                e = send(target, text, media if n == last else None, dry_run)
            except Exception as exc:  # network errors are retried like failed sends
                e = f"{type(exc).__name__}: {exc}"[:300]
            if e is None:
                ok = True
                break
            err = e
            time.sleep(5 * (attempt + 1))
        results.append({"n": n, "ok": ok, "error": err if not ok else None})
        if not ok:
            break
        if not dry_run:
            ledger["sent"].append(key)
            atomic_write(ledger_path, json.dumps(ledger))
    ok = all(r.get("ok") or r.get("skipped") for r in results) and len(results) == len(messages)
    return {"ok": ok, "dry_run": dry_run, "messages": len(messages), "results": results}


send_discord = send_messages  # backwards-compatible name


def send_all(settings: Settings, day: str, digest: dict[str, Any], md_path: Path, *, tag: str = "daily",
             dry_run: bool = False, label: str | None = None, only: list[str] | None = None) -> dict[str, Any]:
    results: dict[str, Any] = {}
    out_dir = settings.data_dir / "out" / day
    for name, tgt in targets(settings).items():
        if only and name not in only:
            continue
        done = out_dir / f"delivered-{name}.ok"
        if tag == "daily" and done.exists():  # this platform already got today's edition
            results[name] = {"ok": True, "skipped": "already delivered"}
            continue
        msgs = messages_for(name, settings, digest)
        if label:
            msgs[0] = f"{label}\n{msgs[0]}"
        try:
            results[name] = send_messages(settings, day, msgs, md_path, tag=f"{tag}-{name}" if name != "discord" else tag,
                                          dry_run=dry_run, target=tgt)
        except Exception as e:  # one platform failing must not block the others
            results[name] = {"ok": False, "error": f"{type(e).__name__}: {e}"}
        if tag == "daily" and not dry_run and results[name].get("ok"):
            atomic_write(done, json.dumps({"day": day, "messages": len(msgs)}))
    return {"ok": bool(results) and all(r.get("ok") for r in results.values()), "targets": results}


def send_alert(settings: Settings, text: str) -> bool:
    """Operational alert to the first configured target. Never raises; returns False if nothing could be sent."""
    try:
        tg = targets(settings)
    except Exception as e:
        log.warning("alert not sent (no usable target: %s): %s", e, text)
        return False
    for name in ("discord", "discord_webhook", "telegram", "whatsapp"):
        if name in tg:
            try:
                return SENDERS[tg[name]["kind"]](tg[name], f"🛠️ FactPack 运维提醒\n{text}"[:1900], None, False) is None
            except Exception as e:
                log.warning("alert via %s failed: %s", name, e)
    log.warning("alert not sent (no delivery target configured): %s", text)
    return False
