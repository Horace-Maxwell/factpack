"""The day's frozen editorial input ("pool"): fresh items plus what the run knew when it built the brief.

`factpack daily` saves it as data/out/<day>/pool.json.gz right after the deterministic filters. Everything after
that point (clustering, LLM triage, editor, cards, wrap) can then be re-run on exactly the same input with
`factpack replay`, which is what makes two pipeline versions comparable. `factpack pool --date D` rebuilds the
pool of a past day from the raw feed cache (kept fetch.cache_retention_days days).
"""
from __future__ import annotations

import asyncio
import gzip
import json
import shutil
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .config import Settings
from .fetch import Fetcher, FetchResult, Item
from .process import Seen, fresh_items, recent_digests
from .util import atomic_write

SCHEMA = "factpack.pool/1"
READABLE = (SCHEMA, "newsbot.pool/1")  # pools saved before the rename
POOL_FILE = "pool.json.gz"
TEXTS_FILE = "texts.json.gz"


@dataclass
class Pool:
    day: str
    now: datetime                      # fetch time; item ages and recency are measured from here
    items: list[Item]                  # fresh items after freshness + cross-day URL filters (clustering input)
    recent_heads: list[str]            # recently delivered headlines (the editor's repeat context)
    fetch_meta: dict[str, Any] = field(default_factory=dict)  # sources_total/ok, failures, items_fetched, filter
    origin: str = "daily"              # daily | cache-rebuild

    def save(self, path: Path) -> Path:
        doc = {"schema": SCHEMA, "day": self.day, "now": self.now.isoformat(), "origin": self.origin,
               "recent_heads": self.recent_heads, "fetch_meta": self.fetch_meta,
               "items": [i.to_dict() for i in self.items]}
        atomic_write(path, gzip.compress(json.dumps(doc, ensure_ascii=False).encode()))
        return path

    @classmethod
    def load(cls, path: Path) -> "Pool":
        doc = json.loads(gzip.decompress(path.read_bytes()))
        if doc.get("schema") not in READABLE:
            raise ValueError(f"{path}: not a {SCHEMA} file")
        return cls(day=doc["day"], now=datetime.fromisoformat(doc["now"]), items=[Item.from_dict(i) for i in doc["items"]],
                   recent_heads=doc.get("recent_heads", []), fetch_meta=doc.get("fetch_meta", {}),
                   origin=doc.get("origin", "daily"))


def build_pool(settings: Settings, day: str, results: list[FetchResult], seen: Seen, now: datetime | None = None,
               origin: str = "daily") -> Pool:
    now = now or datetime.now(timezone.utc)
    items = [i for r in results if r.ok for i in r.items]
    failed = [r for r in results if not r.ok]
    recent_urls, recent_heads = recent_digests(settings, day)
    fresh, fstats = fresh_items(settings, items, seen, day, recent_urls, now)
    meta = {"sources_total": len(results), "sources_ok": len(results) - len(failed),
            "source_failures": {r.source.id: r.error for r in failed}, "items_fetched": len(items), "filter": fstats}
    return Pool(day=day, now=now, items=fresh, recent_heads=recent_heads, fetch_meta=meta, origin=origin)


def fetch_time_of(settings: Settings, day: str) -> datetime | None:
    """When `day`'s delivered run fetched its feeds: generated_at minus the recorded stage timings."""
    p = settings.data_dir / "out" / day / "digest.json"
    if not p.exists():
        return None
    meta = json.loads(p.read_text()).get("meta") or {}
    gen = meta.get("generated_at")
    if not gen:
        return None
    return datetime.fromisoformat(gen) - timedelta(seconds=sum((meta.get("timings_s") or {}).values()))


def rebuild_from_cache(settings: Settings, day: str, now: datetime | None = None) -> Pool:
    """Pool of a past day from data/cache/<day>/ only (no network). Uses a scratch copy of seen.sqlite so the
    live store is never written."""
    now = now or fetch_time_of(settings, day)
    if now is None:
        raise ValueError(f"no fetch time known for {day}: pass --now")
    if not (settings.data_dir / "cache" / day).is_dir():
        raise FileNotFoundError(f"no feed cache for {day} (kept {settings['fetch']['cache_retention_days']} days)")
    results = asyncio.run(Fetcher(settings, day, replay=True, now=now).fetch_all(settings.sources))
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "seen.sqlite"
        live = settings.data_dir / "seen.sqlite"
        if live.exists():
            shutil.copy2(live, db)
        seen = Seen(db)
        try:
            return build_pool(settings, day, results, seen, now, origin="cache-rebuild")
        finally:
            seen.db.close()


def save_texts(path: Path, cache: dict[str, Any]) -> None:
    atomic_write(path, gzip.compress(json.dumps(cache, ensure_ascii=False).encode()))


def load_texts(path: Path) -> dict[str, Any]:
    return json.loads(gzip.decompress(path.read_bytes())) if path.exists() else {}
