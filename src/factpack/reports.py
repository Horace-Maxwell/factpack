"""Deliver weekly/monthly reports (summaries/{weekly,monthly}/*.md, written by archive → summaries.py).

The AI-written overview (本周综述 / 本月综述) is the message body; the full report goes out as the last
message (.md attachment). Each report is sent once per platform (ledger in data/reports-sent.json).
"""
from __future__ import annotations

import json
import logging
import re
import shutil
from datetime import date as Date, datetime, timedelta
from pathlib import Path
from typing import Any

from . import summaries
from .config import Settings
from .deliver import send_messages, targets
from .render import _pack, _wa

log = logging.getLogger(__name__)
MAX_AGE_DAYS = 6  # never backfill old reports; only ones whose period ended in the last 6 days


def report_blocks(key: str, text: str) -> list[str]:
    kind, start, end = summaries.period_range(key)
    name = "周报" if kind == "weekly" else "月报"
    lines = text.splitlines()
    title = lines[0].lstrip("# ").strip() if lines else f"{key} {name}"
    cover = next((l for l in lines[1:6] if l.startswith(">")), "")
    m = re.search(r"^## 本(周|月)综述[^\n]*\n(.*?)(?:<!-- llm:done -->|^## )", text, re.S | re.M)
    body = m.group(2) if m else ""
    body = re.sub(r"<sub>.*?</sub>", "", body, flags=re.S)
    body = re.sub(r"^### (.+)$", r"**\1**", body, flags=re.M)
    body = re.sub(r"\n{3,}", "\n\n", body).strip()
    head = f"## 🗓️ {title}" + (f"\n{cover}" if cover else "")
    blocks = [head] + [part.strip() for part in re.split(r"\n+(?=\*\*)", body) if part.strip()]
    tail = "每日主题、AI 分栏热度、深读清单、前瞻日历" + ("、财报预览" if kind == "monthly" else "")
    blocks.append(f"-# 完整{name}（{tail}）见下方附件")
    return blocks


def due_reports(today: Date, repo: Path) -> list[str]:
    out = []
    for kind in ("weekly", "monthly"):
        for p in sorted((repo / "summaries" / kind).glob("*.md")):
            key = p.stem
            try:
                end = summaries.period_range(key)[2]
            except Exception:
                continue
            if timedelta(0) <= today - end <= timedelta(days=MAX_AGE_DAYS) and "<!-- llm:done -->" in p.read_text():
                out.append(key)
    return out


def send_reports(s: Settings, today: Date, keys: list[str] | None = None, dry_run: bool = False) -> dict[str, Any]:
    from .archive import load_config
    repo = load_config(s).repo  # summaries live in the archive repo
    ledger_path = s.data_dir / "reports-sent.json"
    ledger: dict[str, dict[str, str]] = json.loads(ledger_path.read_text()) if ledger_path.exists() else {}
    day = today.isoformat()
    out_dir = s.data_dir / "out" / day
    out_dir.mkdir(parents=True, exist_ok=True)
    results: dict[str, Any] = {}
    for key in keys if keys is not None else due_reports(today, repo):
        src = repo / summaries.summary_rel(key)
        if not src.exists():
            continue
        text = src.read_text()
        kind = summaries.period_range(key)[0]
        attach = out_dir / f"{'周报' if kind == 'weekly' else '月报'}-{key}.md"
        shutil.copy2(src, attach)
        blocks = report_blocks(key, text)
        for name, tgt in targets(s).items():
            if ledger.get(key, {}).get(name):
                continue
            msgs = _pack(blocks, 1900) if name in ("discord", "discord_webhook") else [_wa(m) for m in _pack(blocks, 3500)]
            try:
                r = send_messages(s, day, msgs, attach, tag=f"report-{key}-{name}", dry_run=dry_run, target=tgt)
            except Exception as e:
                r = {"ok": False, "error": f"{type(e).__name__}: {e}"}
            results[f"{key}/{name}"] = {"ok": r.get("ok"), "messages": r.get("messages"), "error": r.get("error")}
            if r.get("ok") and not dry_run:
                ledger.setdefault(key, {})[name] = datetime.now().isoformat(timespec="seconds")
                ledger_path.write_text(json.dumps(ledger, ensure_ascii=False, indent=1))
    return results
