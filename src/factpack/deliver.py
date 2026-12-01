"""Delivery to chat channels, with a per-message ledger so retries never double-send.

Built-in channels (enable any number in settings `delivery.*`):

- `discord_webhook` — a Discord channel webhook (URL from `delivery.discord_webhook.url` or FACTPACK_DISCORD_WEBHOOK_URL);
  mentions are disabled, so nothing in a brief can ping anyone.
- `telegram` — a Telegram bot (token from FACTPACK_TELEGRAM_BOT_TOKEN, chat from `delivery.telegram.chat_id` or
  FACTPACK_TELEGRAM_CHAT_ID).
- `feishu` — a Feishu/Lark group custom bot (URL from FACTPACK_FEISHU_WEBHOOK_URL, optional signing secret from
  FACTPACK_FEISHU_SECRET).
- `wecom` — a WeCom (企业微信) group bot (URL from FACTPACK_WECOM_WEBHOOK_URL).
- `dingtalk` — a DingTalk group custom robot (URL from FACTPACK_DINGTALK_WEBHOOK_URL, optional signing secret from
  FACTPACK_DINGTALK_SECRET).
- `discord` / `whatsapp` — through the OpenClaw CLI (`openclaw message send`), for deployments that already run it.
  WhatsApp via OpenClaw uses a linked WhatsApp Web session, which is not an official API; use it at your own risk.

A target is on when its credential is set and either `delivery.<name>.enabled: true` in settings or its name is listed
in FACTPACK_DELIVERY (comma-separated, e.g. `telegram,feishu`), which is how the GitHub Actions workflow switches
channels on without a settings file. `enabled: false` in settings always wins.
"""
from __future__ import annotations

import base64
import functools
import hashlib
import hmac
import json
import logging
import os
import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus

import httpx

from .config import ConfigError, Settings, expand
from .i18n import lang_of, t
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


def _im_markdown(text: str, kind: str) -> str:
    """Discord-flavoured brief text → the markdown subset a Chinese IM bot renders."""
    text = re.sub(r"\]\(<([^>]+)>\)", r"](\1)", text)  # Discord's no-preview links
    text = re.sub(r"(?m)^-# ", "", text)  # Discord small text
    if kind == "feishu":  # card markdown: no headings, no inline code
        text = re.sub(r"(?m)^#{1,6} +(.+)$", r"**\1**", text).replace("`", "")
    elif kind == "dingtalk":  # needs explicit line breaks
        text = re.sub(r"(?<!\n)\n(?!\n)", "  \n", text)
    return text


def _json_reply(r: httpx.Response) -> str | None:
    """These bots answer HTTP 200 and put the real result in the body: code/errcode/StatusCode 0 means sent."""
    if r.status_code >= 300:
        return f"HTTP {r.status_code}: {r.text[:200]}"
    try:
        body = r.json()
    except ValueError:
        return f"unexpected reply: {r.text[:200]}"
    code = next((body[k] for k in ("code", "errcode", "StatusCode") if k in body), 0)
    return None if code == 0 else f"error {code}: {body.get('msg') or body.get('errmsg') or body}"[:300]


def _feishu(target: dict[str, Any], text: str, media: Path | None, dry_run: bool) -> str | None:
    if dry_run:
        return None
    payload: dict[str, Any] = {"msg_type": "interactive", "card": {"config": {"wide_screen_mode": True},
                               "elements": [{"tag": "markdown", "content": _im_markdown(text, "feishu")}]}}
    if target.get("secret"):
        ts = str(int(time.time()))
        payload["timestamp"] = ts
        payload["sign"] = base64.b64encode(hmac.new(f"{ts}\n{target['secret']}".encode(), digestmod=hashlib.sha256)
                                           .digest()).decode()
    return _json_reply(httpx.post(target["url"], json=payload, timeout=30))


def _wecom(target: dict[str, Any], text: str, media: Path | None, dry_run: bool) -> str | None:
    if dry_run:
        return None
    payload = {"msgtype": "markdown", "markdown": {"content": _im_markdown(text, "wecom")}}
    return _json_reply(httpx.post(target["url"], json=payload, timeout=30))


def _dingtalk(target: dict[str, Any], text: str, media: Path | None, dry_run: bool) -> str | None:
    if dry_run:
        return None
    url = target["url"]
    if target.get("secret"):
        ts = str(round(time.time() * 1000))
        sig = hmac.new(target["secret"].encode(), f"{ts}\n{target['secret']}".encode(), hashlib.sha256).digest()
        url += f"&timestamp={ts}&sign={quote_plus(base64.b64encode(sig))}"
    first = next((ln for ln in text.splitlines() if ln.strip()), "FactPack")
    title = re.sub(r"[#*`>\[\]]", "", re.sub(r"\]\(<?[^)]*>?\)", "]", first)).strip()[:60] or "FactPack"
    payload = {"msgtype": "markdown", "markdown": {"title": title, "text": _im_markdown(text, "dingtalk")}}
    return _json_reply(httpx.post(url, json=payload, timeout=30))


SENDERS = {"openclaw": _openclaw, "discord_webhook": _discord_webhook, "telegram": _telegram,
           "feishu": _feishu, "wecom": _wecom, "dingtalk": _dingtalk}
MEDIA_KINDS = {"openclaw", "discord_webhook", "telegram"}  # can carry the full Markdown edition as a file
# Per-message size limits of the IM bots (WeCom counts UTF-8 bytes); longer messages are split at line breaks.
BYTE_LIMITS = {"wecom": 4000, "dingtalk": 16000, "feishu": 18000}
IM_WEBHOOKS = {  # name: (URL env, secret env)
    "feishu": ("FACTPACK_FEISHU_WEBHOOK_URL", "FACTPACK_FEISHU_SECRET"),
    "wecom": ("FACTPACK_WECOM_WEBHOOK_URL", None),
    "dingtalk": ("FACTPACK_DINGTALK_WEBHOOK_URL", "FACTPACK_DINGTALK_SECRET"),
}


def _wanted(cfg: dict[str, Any], name: str) -> bool:
    """Settings `enabled: true`, or listed in FACTPACK_DELIVERY; an explicit `enabled: false` always wins."""
    block = cfg.get(name) or {}
    if block.get("enabled") is False:
        return False
    return bool(block.get("enabled")) or name in _listed()


ENV_CHANNELS = ("discord_webhook", "telegram", "feishu", "wecom", "dingtalk")


def _listed() -> frozenset[str]:
    return _parse_listed(os.environ.get("FACTPACK_DELIVERY", ""))


@functools.lru_cache(maxsize=8)
def _parse_listed(raw: str) -> frozenset[str]:
    """FACTPACK_DELIVERY as a set; names it can't switch on are reported once."""
    listed = {x.strip().lower() for x in raw.split(",") if x.strip()}
    unknown = sorted(listed - set(ENV_CHANNELS))
    if unknown:
        log.warning("FACTPACK_DELIVERY: ignoring %s (it can switch on: %s)", ", ".join(unknown), ", ".join(ENV_CHANNELS))
    return frozenset(listed)


def split_bytes(text: str, limit: int) -> list[str]:
    """Split at line breaks so every part is at most `limit` UTF-8 bytes (a single over-long line is cut)."""
    parts, cur = [], ""
    for line in text.split("\n"):
        while len(line.encode()) > limit:  # one line longer than the limit: cut at a space if there is one
            cut = line.encode()[:limit].decode(errors="ignore")
            if " " in cut[len(cut) // 2:]:
                cut = cut[:cut.rindex(" ") + 1]
            if cur:
                parts.append(cur)
                cur = ""
            parts.append(cut)
            line = line[len(cut):]
        cand = f"{cur}\n{line}" if cur else line
        if len(cand.encode()) > limit:
            parts.append(cur)
            cur = line
        else:
            cur = cand
    if cur.strip():
        parts.append(cur)
    return parts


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
    if _wanted(cfg, "discord_webhook") and url:
        out["discord_webhook"] = {"kind": "discord_webhook", "url": url}
    tg = cfg.get("telegram") or {}
    token, chat = os.environ.get("FACTPACK_TELEGRAM_BOT_TOKEN"), tg.get("chat_id") or os.environ.get("FACTPACK_TELEGRAM_CHAT_ID")
    if _wanted(cfg, "telegram") and token and chat:
        out["telegram"] = {"kind": "telegram", "token": token, "chat_id": chat}
    for name, (url_env, secret_env) in IM_WEBHOOKS.items():
        block = cfg.get(name) or {}
        url = block.get("url") or os.environ.get(url_env)
        if _wanted(cfg, name) and url:
            if not str(url).startswith("https://"):
                raise ConfigError(f"delivery.{name}: the webhook URL must start with https://")
            secret = block.get("secret") or (os.environ.get(secret_env) if secret_env else None)
            out[name] = {"kind": name, "url": url, **({"secret": secret} if secret else {})}
    return out


def messages_for(name: str, settings: Settings, digest: dict[str, Any]) -> list[str]:
    from .render import discord_messages, whatsapp_messages
    if name in BYTE_LIMITS:  # IM bots: the Discord text (it is markdown), no attachment note, split to the size limit
        return [p for m in discord_messages(settings, digest, attached=False) for p in split_bytes(m, BYTE_LIMITS[name])]
    return discord_messages(settings, digest) if name in ("discord", "discord_webhook") else whatsapp_messages(settings, digest)


def send_messages(settings: Settings, day: str, messages: list[str], attachment: Path | None, *, tag: str = "daily",
                  dry_run: bool = False, target: dict[str, Any]) -> dict[str, Any]:
    """Send messages (+ the full Markdown as the last message) to one target; the ledger skips what already went."""
    ledger_path = settings.data_dir / "out" / day / f"delivery-{tag}.json"
    ledger = json.loads(ledger_path.read_text()) if ledger_path.exists() else {"sent": []}
    kind = target.get("kind", "openclaw")
    send = SENDERS[kind]
    media = None
    if attachment and kind in MEDIA_KINDS and settings["delivery"].get("discord", {}).get("attach_full_markdown", True):
        if kind == "openclaw":  # OpenClaw only reads attachments from its media dir
            root = expand(settings["paths"]["outbound_media"])
            root.mkdir(parents=True, exist_ok=True)
            media = root / attachment.name
            shutil.copy2(attachment, media)
        else:
            media = attachment
        messages = list(messages) + [t(lang_of(settings), "full_file", name=attachment.name.rsplit(".", 1)[0])]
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
        if kind in BYTE_LIMITS and n < last and not dry_run:
            time.sleep(1)  # IM bots rate-limit bursts (DingTalk: 20 messages a minute)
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
    for name in ("discord", "discord_webhook", "telegram", "feishu", "wecom", "dingtalk", "whatsapp"):
        if name in tg:
            try:
                return SENDERS[tg[name]["kind"]](tg[name], f"{t(lang_of(settings), 'alert')}\n{text}"[:1900], None, False) is None
            except Exception as e:
                log.warning("alert via %s failed: %s", name, e)
    log.warning("alert not sent (no delivery target configured): %s", text)
    return False


def send_test(settings: Settings) -> dict[str, Any]:
    """One short test message to every enabled target, so a new setup can be checked without building a brief."""
    text = t(lang_of(settings), "test_msg")
    out: dict[str, Any] = {}
    for name, tgt in targets(settings).items():
        try:
            err = SENDERS[tgt["kind"]](tgt, text, None, False)
        except Exception as e:
            err = f"{type(e).__name__}: {e}"[:300]
        out[name] = {"ok": err is None, **({"error": err} if err else {})}
    return {"ok": bool(out) and all(r["ok"] for r in out.values()), "targets": out}
