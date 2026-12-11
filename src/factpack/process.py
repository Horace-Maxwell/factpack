"""Deterministic layer: freshness filter, cross-day dedup, near-duplicate clustering, pre-ranking."""
from __future__ import annotations

import json
import math
import sqlite3
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .config import Settings, expand
from .fetch import Item
from .text import canonical_url, domain, jaccard, tokens

UTC = timezone.utc
TIER_W = {"official": 3.0, "editorial": 2.0, "aggregator": 1.5, "community": 1.0}


@dataclass
class Cluster:
    """Items about the same story (near-duplicate titles or same canonical URL)."""
    id: str
    items: list[Item]
    toks: set[str] = field(default_factory=set)
    # filled by LLM triage
    section: str | None = None
    subsection: str | None = None
    importance: float = 0.0
    event_key: str = ""
    title_zh: str = ""
    entity: str = ""
    people: list[str] = field(default_factory=list)
    raw_subsection: str = ""
    followup_of: str | None = None
    score: float = 0.0

    @property
    def lead(self) -> Item:
        """Representative: best tier/priority among members not >48h older than the newest (no stale takeover)."""
        newest = max((i.published or i.fetched) for i in self.items)
        fresh = [i for i in self.items if (newest - (i.published or i.fetched)) <= timedelta(hours=48)]
        return max(fresh, key=lambda i: ("/video" not in i.url and "/videos/" not in i.url, "news.google.com" not in i.url,
                                         TIER_W.get(i.tier, 1), i.priority, i.published or i.fetched))

    @property
    def published(self) -> datetime:
        return self.lead.published or self.lead.fetched

    @property
    def domains(self) -> set[str]:
        return {domain(i.url) for i in self.items}

    @property
    def engagement(self) -> dict[str, float]:
        out: dict[str, float] = {}
        for i in self.items:
            for k, v in i.engagement.items():
                out[k] = max(out.get(k, 0), v)
        return out

    def brief(self) -> dict[str, Any]:
        L = self.lead
        return {
            "id": self.id, "title": L.title, "source": L.source_name, "tier": L.tier,
            "section_hint": L.section, "published": self.published.strftime("%m-%d %H:%M"),
            "n_domains": len(self.domains), "other_sources": sorted({i.source_name for i in self.items} - {L.source_name})[:4],
            "engagement": {k: int(v) for k, v in self.engagement.items()},
            "summary": L.summary[:220],
        }


# ------------------------------------------------------------- seen store

class Seen:
    """SQLite of URLs already seen/delivered — gives undated items a first-seen date and blocks repeats."""

    def __init__(self, path: Path):
        self.db = sqlite3.connect(path)
        self.db.execute("create table if not exists seen (cid text primary key, first_seen text, delivered text)")
        self.db.execute("create table if not exists source_days (source_id text primary key, first_day text)")

    def source_is_new(self, source_ids: set[str], today: str) -> set[str]:
        """Sources fetched for the first time today (their backlog must not look like news)."""
        known = {r[0]: r[1] for r in self.db.execute("select source_id, first_day from source_days")}
        self.db.executemany("insert or ignore into source_days values (?, ?)", [(sid, today) for sid in source_ids if sid not in known])
        self.db.commit()
        return {sid for sid in source_ids if known.get(sid, today) == today}

    def first_seen(self, items: list[Item], today: str) -> dict[str, str]:
        cids = {canonical_url(i.url): i for i in items}
        known = dict(self.db.execute(
            f"select cid, first_seen from seen where cid in ({','.join('?' * len(cids))})", list(cids)).fetchall()) if cids else {}
        new = [(c, today) for c in cids if c not in known]
        self.db.executemany("insert or ignore into seen (cid, first_seen) values (?, ?)", new)
        self.db.commit()
        return {c: known.get(c, today) for c in cids}

    def delivered(self, urls: list[str], day: str) -> None:
        self.db.executemany("insert into seen (cid, first_seen, delivered) values (?, ?, ?) "
                            "on conflict(cid) do update set delivered=excluded.delivered",
                            [(canonical_url(u), day, day) for u in urls])
        self.db.commit()

    def delivered_before(self, day: str) -> set[str]:
        return {r[0] for r in self.db.execute("select cid from seen where delivered is not null and delivered < ?", (day,))}


def recent_digests(settings: Settings, today: str) -> tuple[set[str], list[str]]:
    """URLs + headlines from the last N published digests (v1 v2.json and v3 json). A built but undelivered day (a
    test run, a gated or failed send) doesn't count, unless no delivery target is configured at all (local use)."""
    from .deliver import targets
    try:
        local_only = not targets(settings)
    except Exception:
        local_only = False
    n = settings["window"]["recent_days_for_dedup"]
    d0 = datetime.strptime(today, "%Y-%m-%d")
    urls, heads = set(), []
    v1 = expand(settings["paths"].get("v1_digest_dir") or "/nonexistent")  # optional legacy digests
    for k in range(1, n + 1):
        day = (d0 - timedelta(days=k)).strftime("%Y-%m-%d")
        for p in (settings.data_dir / "out" / day / "digest.json", v1 / f"{day}.v2.json"):
            if not p.exists():
                continue
            if p.name == "digest.json" and not local_only and not (p.parent / "delivered.ok").exists():
                continue
            d = json.loads(p.read_text())
            for c in d.get("cards", []):
                heads.append(f"[{day}] {c.get('title_zh') or c.get('title')}")
                for s in c.get("sources", []):
                    if s.get("url"):
                        urls.add(canonical_url(s["url"]))
            break
    return urls, heads


def recent_editions(settings: Settings, today: str, days: int = 7) -> list[tuple[str, dict]]:
    """(day, digest) for the editions delivered in the last `days` days (newest first), for the follow-up labels and
    the repeat checks of the polish pass. Same delivery rule as recent_digests."""
    from .deliver import targets
    try:
        local_only = not targets(settings)
    except Exception:
        local_only = False
    d0 = datetime.strptime(today, "%Y-%m-%d")
    out = []
    for k in range(1, days + 1):
        day = (d0 - timedelta(days=k)).strftime("%Y-%m-%d")
        p = settings.data_dir / "out" / day / "digest.json"
        if p.exists() and (local_only or (p.parent / "delivered.ok").exists()):
            try:
                out.append((day, json.loads(p.read_text())))
            except ValueError:
                continue
    return out


# ------------------------------------------------------------- pipeline steps

def fresh_items(settings: Settings, items: list[Item], seen: Seen, today: str, recent_urls: set[str],
                now: datetime | None = None) -> tuple[list[Item], dict[str, int]]:
    now = now or datetime.now(UTC)
    max_age = timedelta(hours=settings["window"]["news_max_age_hours"])
    first = seen.first_seen(items, today)
    new_sources = seen.source_is_new({i.source_id for i in items}, today)
    untrusted_dates = {"sitemap"}  # lastmod is edit time, not publish time
    kinds = {s.id: s.kind for s in settings.sources}
    stats = {"in": len(items), "stale": 0, "undated_old": 0, "repeat": 0, "dup_url": 0, "new_source_backlog": 0}
    out, by_cid = [], {}
    for it in items:
        cid = canonical_url(it.url)
        if cid in recent_urls:
            stats["repeat"] += 1
            continue
        if kinds.get(it.source_id) in untrusted_dates or it.published is None:
            if it.source_id in new_sources:
                stats["new_source_backlog"] += 1
                continue
            if first[cid] != today:
                stats["undated_old"] += 1
                continue
            it.published = None  # keep None; fetched time is used for ordering
        elif now - it.published > max_age or it.published - now > timedelta(hours=6):
            stats["stale"] += 1
            continue
        if cid in by_cid:  # same URL from two feeds → keep both as corroboration only if different domains
            stats["dup_url"] += 1
            prev = by_cid[cid]
            if prev.source_name != it.source_name:
                prev.engagement = {**it.engagement, **prev.engagement}
            continue
        by_cid[cid] = it
        out.append(it)
    stats["out"] = len(out)
    return out, stats


def cluster(items: list[Item], threshold: float = 0.55) -> list[Cluster]:
    """Greedy near-duplicate clustering on CJK-aware token Jaccard (cheap first pass; LLM merges events later)."""
    items = sorted(items, key=lambda i: i.published or i.fetched, reverse=True)
    clusters: list[Cluster] = []
    index: dict[str, list[int]] = {}
    for it in items:
        tk = tokens(it.title)
        cand = {ci for t in tk for ci in index.get(t, [])}
        best, best_s = None, 0.0
        for ci in cand:
            s = jaccard(tk, clusters[ci].toks)
            if s > best_s:
                best, best_s = ci, s
        if best is not None and best_s >= threshold and len(tk) >= 3:
            clusters[best].items.append(it)
            continue
        clusters.append(Cluster(id=f"c{len(clusters):04d}", items=[it], toks=tk))
        for t in tk:
            index.setdefault(t, []).append(len(clusters) - 1)
    return clusters


def prescore(c: Cluster, now: datetime | None = None) -> float:
    L = c.lead
    age_h = ((now or datetime.now(UTC)) - c.published).total_seconds() / 3600
    eng = c.engagement
    e = (math.log1p(eng.get("points", 0)) * 0.6 + math.log1p(eng.get("upvotes", 0)) * 0.8 + math.log1p(eng.get("score", 0)) * 0.4
         + math.log1p(eng.get("stars", 0)) * 0.4 + math.log1p(eng.get("likes", 0)) * 0.3)
    return TIER_W.get(L.tier, 1) * 2 + L.priority * 0.6 + math.log2(1 + len(c.domains)) * 3 + e + max(0.0, 4 - age_h / 6)


def triage_pool(settings: Settings, clusters: list[Cluster], now: datetime | None = None) -> list[Cluster]:
    caps = settings["selection"]["triage_pool"]
    for c in clusters:
        c.score = prescore(c, now)
    out = []
    by_sec: dict[str, list[Cluster]] = {}
    for c in clusters:
        by_sec.setdefault(c.lead.section, []).append(c)
    for sec, cs in by_sec.items():
        cs.sort(key=lambda c: c.score, reverse=True)
        out.extend(cs[: caps.get(sec, 60)])
    return out
