"""Source adapters, one per kind of feed, API or page. Every adapter returns list[Item]; failures are recorded, never raised."""
from __future__ import annotations

import asyncio
import calendar
import contextlib
import gzip
import hashlib
import json
import logging
import os
import re
import shutil
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable
from xml.etree import ElementTree as ET

import feedparser
import httpx

from .config import Settings, Source
from .net import DEFAULT_UA, host_is, host_of
from .text import clean_html, url_id

log = logging.getLogger(__name__)
UTC = timezone.utc


@dataclass
class Item:
    id: str
    source_id: str
    source_name: str
    section: str
    subsection: str | None
    tier: str
    priority: int
    lang: str
    title: str
    url: str
    summary: str
    published: datetime | None
    fetched: datetime
    engagement: dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        d = dict(self.__dict__)
        d["published"] = self.published.isoformat() if self.published else None
        d["fetched"] = self.fetched.isoformat()
        return d

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "Item":
        d = dict(d)
        d["published"] = datetime.fromisoformat(d["published"]) if d.get("published") else None
        d["fetched"] = datetime.fromisoformat(d["fetched"])
        return cls(**d)


@dataclass
class FetchResult:
    source: Source
    ok: bool
    items: list[Item]
    error: str | None = None
    status: int | None = None


def _mk(src: Source, title: str, url: str, summary: str, published: datetime | None, now: datetime, **eng: float) -> Item | None:
    title = clean_html(title, 300)
    if not title or not url:
        return None
    return Item(
        id=url_id(url), source_id=src.id, source_name=src.name, section=src.section, subsection=src.subsection,
        tier=src.tier, priority=src.priority, lang=src.lang, title=title, url=url.strip(),
        summary=clean_html(summary, 600), published=published, fetched=now,
        engagement={k: float(v) for k, v in eng.items() if v is not None},
    )


def _ts(struct) -> datetime | None:
    if not struct:
        return None
    try:
        return datetime.fromtimestamp(calendar.timegm(struct), UTC)
    except (OverflowError, ValueError, TypeError):
        return None


def _iso(s: str | None) -> datetime | None:
    if not s:
        return None
    try:
        d = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=UTC)
    except ValueError:
        return None


# ---------------------------------------------------------------- parsers

def parse_feed(src: Source, body: bytes, now: datetime) -> list[Item]:
    # _mk reduces everything to plain text, so feedparser needn't clean the HTML of whole articles first (most of its time)
    fp = feedparser.parse(body, resolve_relative_uris=False, sanitize_html=False)
    if fp.bozo and not fp.entries:
        raise ValueError(f"feed parse error: {fp.bozo_exception!r}"[:200])
    out = []
    for e in fp.entries[:120]:
        pub = _ts(e.get("published_parsed") or e.get("updated_parsed"))
        summ = e.get("summary") or (e.get("content") or [{}])[0].get("value", "")
        title = e.get("title", "")
        publisher = ""
        if "news.google.com" in src.url and " - " in title:  # "Headline - Publisher"
            title, publisher = title.rsplit(" - ", 1)
        it = _mk(src, title, e.get("link", ""), summ, pub, now)
        if it:
            if publisher:
                it.source_name = f"{publisher.strip()[:30]}（Google News）"
            out.append(it)
    return out


def parse_hn_algolia(src: Source, body: bytes, now: datetime) -> list[Item]:
    out = []
    for h in json.loads(body).get("hits", []):
        hn = f"https://news.ycombinator.com/item?id={h['objectID']}"
        it = _mk(src, h.get("title") or "", h.get("url") or hn, f"HN {h.get('points')} points, {h.get('num_comments')} comments. Discussion: {hn}",
                 datetime.fromtimestamp(h["created_at_i"], UTC), now, points=h.get("points"), comments=h.get("num_comments"))
        if it:
            out.append(it)
    return out


def parse_hf_papers(src: Source, body: bytes, now: datetime) -> list[Item]:
    out = []
    for p in json.loads(body):
        paper = p.get("paper", p)
        url = f"https://huggingface.co/papers/{paper.get('id')}"
        it = _mk(src, paper.get("title") or p.get("title", ""), url, paper.get("summary", ""),
                 _iso(p.get("publishedAt") or paper.get("publishedAt")), now, upvotes=paper.get("upvotes"))
        if it:
            out.append(it)
    return out


def parse_reddit(src: Source, body: bytes, now: datetime) -> list[Item]:
    out = []
    for ch in json.loads(body).get("data", {}).get("children", []):
        d = ch.get("data", {})
        if d.get("stickied"):
            continue
        perma = "https://www.reddit.com" + d.get("permalink", "")
        link = d.get("url_overridden_by_dest") or perma
        it = _mk(src, d.get("title", ""), link, (d.get("selftext") or "")[:500] + f" Discussion: {perma}",
                 datetime.fromtimestamp(d.get("created_utc", 0), UTC), now, score=d.get("score"), comments=d.get("num_comments"))
        if it:
            out.append(it)
    return out


def parse_sitemap(src: Source, body: bytes, now: datetime) -> list[Item]:
    """Official sites without RSS: use sitemap <lastmod>; title is humanized slug until full-text fetch."""
    prefix = src.params.get("path_prefix", "")
    root = ET.fromstring(body)
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    out = []
    for u in root.findall("s:url", ns):
        loc = (u.findtext("s:loc", default="", namespaces=ns) or "").strip()
        if prefix and prefix not in loc:
            continue
        if src.params.get("url_re") and not re.search(src.params["url_re"], loc):
            continue
        lm = _iso(u.findtext("s:lastmod", default="", namespaces=ns))
        slug = loc.rstrip("/").rsplit("/", 1)[-1]
        title = re.sub(r"[-_]+", " ", slug).strip().capitalize()
        it = _mk(src, title, loc, "", lm, now)
        if it:
            out.append(it)
    out.sort(key=lambda i: i.published or datetime.min.replace(tzinfo=UTC), reverse=True)
    return out[:40]


def parse_follow_builders(src: Source, body: bytes, now: datetime) -> list[Item]:
    """Pre-fetched X posts of AI builders (free X substitute). Shape tolerant."""
    data = json.loads(body)
    rows = data if isinstance(data, list) else data.get("x") or data.get("tweets") or data.get("items") or data.get("builders") or []
    out = []

    def emit(t: dict[str, Any], who: str = "") -> None:
        text = t.get("text") or t.get("full_text") or t.get("content") or ""
        url = t.get("url") or t.get("link") or ""
        if not text or not url or text.startswith("@") or len(text) < 60:  # skip replies / one-liners
            return
        author = who or t.get("author") or t.get("handle") or t.get("name") or ""
        it = _mk(src, f"{author}: {text[:180]}", url, text, _iso(t.get("created_at") or t.get("date") or t.get("createdAt")), now,
                 likes=t.get("likes") or t.get("favorite_count") or t.get("likeCount"))
        if it:
            out.append(it)

    for r in rows:
        if isinstance(r, dict) and isinstance(r.get("tweets"), list):
            for t in r["tweets"]:
                emit(t, r.get("name") or r.get("handle") or "")
        elif isinstance(r, dict):
            emit(r)
    return out


def parse_html_list(src: Source, body: bytes, now: datetime) -> list[Item]:
    """Listing pages without feeds (e.g. anthropic.com/news): <a href> blocks that contain a <time> and a title span."""
    from urllib.parse import urljoin
    html_text = body.decode("utf-8", "replace")
    out = []
    for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', html_text, re.S):
        href, inner = m.group(1), m.group(2)
        t = re.search(r"<time[^>]*>([^<]+)</time>", inner)
        title = re.search(r'<(?:span|h\d|div)[^>]*(?:title|heading)[^>]*>([^<]{6,200})<', inner)
        if not (t and title):
            continue
        pub = None
        for fmt in ("%b %d, %Y", "%B %d, %Y", "%Y-%m-%d"):
            try:
                pub = datetime.strptime(t.group(1).strip(), fmt).replace(tzinfo=UTC, hour=12)
                break
            except ValueError:
                continue
        it = _mk(src, title.group(1), urljoin(src.url, href), "", pub, now)
        if it:
            out.append(it)
    return out


QUANT = re.compile(r"gguf|fp8|fp4|mlx|int4|int8|awq|gptq|bnb|4bit|8bit|exl2|nvfp4|w4a16|quantized", re.I)


def parse_hf_models(src: Source, body: bytes, now: datetime) -> list[Item]:
    out = []
    for m in json.loads(body):
        mid = m.get("id") or m.get("modelId")
        if not mid or QUANT.search(mid):  # skip quantized re-uploads
            continue
        it = _mk(src, f"New model on Hugging Face: {mid}", f"https://huggingface.co/{mid}",
                 f"pipeline: {m.get('pipeline_tag', '')}; tags: {', '.join((m.get('tags') or [])[:8])}",
                 _iso(m.get("createdAt")), now, likes=m.get("likes"), downloads=m.get("downloads"))
        if it:
            out.append(it)
    return out


def parse_github_search(src: Source, body: bytes, now: datetime) -> list[Item]:
    out = []
    for r in json.loads(body).get("items", []):
        desc = (r.get("description") or "")[:160]
        it = _mk(src, f"GitHub 新热项目 {r['full_name']}: {desc}", r["html_url"],
                 f"{desc} | stars {r.get('stargazers_count')} | topics {', '.join(r.get('topics', [])[:8])} | created {r.get('created_at')}",
                 _iso(r.get("created_at")), now, stars=r.get("stargazers_count"))
        if it:
            out.append(it)
    return out


def parse_hf_spaces(src: Source, body: bytes, now: datetime) -> list[Item]:
    out = []
    for m in json.loads(body):
        sid = m.get("id")
        if not sid:
            continue
        it = _mk(src, f"Hugging Face 热门 Space: {sid}", f"https://huggingface.co/spaces/{sid}",
                 f"sdk: {m.get('sdk', '')}; tags: {', '.join((m.get('tags') or [])[:8])}", _iso(m.get("createdAt")), now, likes=m.get("likes"))
        if it:
            out.append(it)
    return out


def parse_alphaxiv(src: Source, body: bytes, now: datetime) -> list[Item]:
    data = json.loads(body)
    rows = data.get("papers") or data.get("data") or (data if isinstance(data, list) else [])
    out = []
    for p in rows:
        pid = p.get("universal_paper_id") or p.get("id")
        m = p.get("metrics") or {}
        votes = m.get("public_total_votes") or m.get("votes") or (m.get("total_votes") if isinstance(m.get("total_votes"), (int, float)) else 0)
        visits = m.get("visits_count") or m.get("visits") or {}
        visits = visits.get("last_7_days", 0) if isinstance(visits, dict) else visits
        it = _mk(src, p.get("title", ""), f"https://www.alphaxiv.org/abs/{pid}", p.get("abstract", "")[:600],
                 _iso(p.get("first_publication_date")), now, upvotes=votes, visits=visits, stars=p.get("github_stars"))
        if it:
            out.append(it)
    return out


def parse_wp_json(src: Source, body: bytes, now: datetime) -> list[Item]:
    out = []
    for p in json.loads(body):
        it = _mk(src, (p.get("title") or {}).get("rendered", ""), p.get("link", ""),
                 (p.get("excerpt") or {}).get("rendered", ""), _iso(p.get("date_gmt") and p["date_gmt"] + "Z"), now)
        if it:
            out.append(it)
    return out


PARSERS: dict[str, Callable[[Source, bytes, datetime], list[Item]]] = {
    "rss": parse_feed, "atom": parse_feed, "hn_algolia": parse_hn_algolia, "hf_papers": parse_hf_papers,
    "reddit": parse_reddit, "sitemap": parse_sitemap, "follow_builders": parse_follow_builders,
    "html_list": parse_html_list, "hf_models": parse_hf_models, "wp_json": parse_wp_json,
    "github_search": parse_github_search, "hf_spaces": parse_hf_spaces, "alphaxiv": parse_alphaxiv,
}


NSFW = re.compile(r"nsfw|uncensored|porn|hentai|nude|abliterat", re.I)


def apply_filters(src: Source, items: list[Item]) -> list[Item]:
    p = src.params
    inc, exc, url_re, slug_re = p.get("include_re"), p.get("exclude_re"), p.get("url_re"), p.get("date_slug_re")
    out = []
    for it in items:
        if p.get("trending"):  # ranking lists: being on the list today is the news; repeats are blocked by delivered-URL memory
            it.published = it.fetched
        text = f"{it.title} {it.summary}"
        if inc and not re.search(inc, text, re.I):
            continue
        if exc and re.search(exc, it.title, re.I):
            continue
        if NSFW.search(it.title):
            continue
        if url_re and not re.search(url_re, it.url):
            continue
        if slug_re and (m := re.search(slug_re, it.url)):  # e.g. news251013 → 2025-10-13
            try:
                it.published = datetime.strptime(m.group(1), "%y%m%d").replace(tzinfo=UTC, hour=12)
            except ValueError:
                pass
        out.append(it)
    return out


# ---------------------------------------------------------------- fetching

class Fetcher:
    def __init__(self, settings: Settings, run_date: str, replay: bool = False, local_timeout: float = 40,
                 local_concurrency: int = 6, local_attempts: int = 2, now: datetime | None = None):
        self.local_timeout, self.local_concurrency, self.local_attempts = local_timeout, local_concurrency, local_attempts
        self.cfg = settings["fetch"]
        self.rsshub_host = host_of((settings.raw.get("rsshub") or {}).get("base_url") or "")
        self.cache_dir = settings.data_dir / "cache" / run_date
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.replay = replay
        self.now = now or datetime.now(UTC)  # override = rebuild a past day's pool from its cache

    def _cache_path(self, src: Source) -> Path:
        return self.cache_dir / (hashlib.sha256(src.url.encode()).hexdigest()[:24] + ".gz")

    def _url(self, src: Source) -> str:
        return (src.url.replace("{date}", self.now.strftime("%Y-%m-%d"))
                .replace("{date_minus_7d}", (self.now - timedelta(days=7)).strftime("%Y-%m-%d"))
                .replace("{since_epoch}", str(int((self.now - timedelta(hours=26)).timestamp()))))

    async def _get(self, client: httpx.AsyncClient, src: Source, tmo: float) -> tuple[bytes, int, float]:
        """GET one source. Returns (body, status, retry_after_seconds)."""
        url = self._url(src)
        ua = src.user_agent or self.cfg.get("user_agent") or DEFAULT_UA
        if host_is(url, "sec.gov"):
            ua = self.cfg.get("sec_user_agent") or ua
        if src.fetcher == "curl" and shutil.which("curl"):
            return await _curl(url, ua, tmo)
        headers = {"User-Agent": ua}
        if host_is(url, "api.github.com") and (tok := github_token()):  # exact host only: never leak the token
            headers["Authorization"] = f"Bearer {tok}"
        r = await client.get(url, headers=headers, timeout=tmo, follow_redirects=True)
        retry = 0.0
        if r.status_code == 429:
            try:
                retry = min(float(r.headers.get("retry-after", "0")), 30.0)
            except ValueError:
                retry = 5.0
        return r.content, r.status_code, retry

    def _is_local(self, src: Source) -> bool:
        """A local RSSHub is nobody else's server: it gets its own limits instead of the per-host ones."""
        return host_of(src.url) in ("127.0.0.1", "localhost", "::1", self.rsshub_host)

    def _items(self, src: Source, body: bytes, cache: Path | None = None) -> list[Item]:
        items = apply_filters(src, PARSERS[src.kind](src, body, self.now))
        if cache:  # only what parsed is worth keeping
            cache.write_bytes(gzip.compress(body, compresslevel=3))
        return items

    async def fetch_one(self, client: httpx.AsyncClient, src: Source) -> FetchResult:
        if src.kind not in PARSERS:
            return FetchResult(src, False, [], error=f"unsupported kind {src.kind}")
        cache = self._cache_path(src)
        if cache.exists():
            try:
                return FetchResult(src, True, self._items(src, gzip.decompress(cache.read_bytes())))
            except Exception as e:  # corrupt cache → refetch
                log.debug("cache parse failed %s: %s", src.id, e)
        if self.replay:
            return FetchResult(src, False, [], error="not in replay cache")
        if host_is(src.url, "sec.gov") and "@" not in (self.cfg.get("sec_user_agent") or ""):
            return FetchResult(src, False, [], error="skipped: SEC requires fetch.sec_user_agent with a contact email")
        local = self._is_local(src)
        attempts = src.attempts or (self.local_attempts if local else self.cfg["attempts"])
        err, status = None, None
        tmo = src.timeout or (self.local_timeout if local else self.cfg["timeout"])
        for i in range(attempts):
            retry_after = 0.0
            try:
                body, status, retry_after = await asyncio.wait_for(self._get(client, src, tmo), tmo + 5)
                if status == 429 or status >= 500:
                    raise RuntimeError(f"HTTP {status}")
                if status >= 400:
                    err = f"HTTP {status}"
                    break
                items = await asyncio.to_thread(self._items, src, body[: self.cfg["max_body_bytes"]], cache)
                return FetchResult(src, True, items, status=status)
            except Exception as e:
                err = f"{type(e).__name__}: {e}"[:200]
                if i + 1 < attempts:
                    await asyncio.sleep(max(retry_after, 1.5 * (i + 1)))
        return FetchResult(src, False, [], error=err, status=status)

    async def fetch_all(self, sources: list[Source]) -> list[FetchResult]:
        """Every host has one line of feeds and at most `per_host` workers on it. The longest lines start first, so the
        busiest host isn't what everything else ends up waiting for."""
        sources = [s for s in sources if s.enabled]
        lines: dict[str, deque[Source]] = {}
        for s in sources:
            lines.setdefault(host_of(s.url), deque()).append(s)
        slots = asyncio.Semaphore(self.cfg["concurrency"])
        done: dict[str, FetchResult] = {}

        async def work(line: deque[Source], slot: Any) -> None:
            async with slot:
                while line:
                    src = line.popleft()
                    done[src.id] = await self.fetch_one(client, src)

        async with httpx.AsyncClient(limits=httpx.Limits(max_connections=self.cfg["concurrency"] * 2)) as client:
            workers = []
            for line in sorted(lines.values(), key=len, reverse=True):
                local = self._is_local(line[0])
                n = self.local_concurrency if local else int(self.cfg.get("per_host", 2))
                workers += [work(line, contextlib.nullcontext() if local else slots) for _ in range(min(n, len(line)))]
            await asyncio.gather(*workers)
        return [done[s.id] for s in sources]


async def _curl(url: str, ua: str, tmo: float) -> tuple[bytes, int, float]:
    """GET with the curl binary, for the few hosts that reject Python's TLS fingerprint (source option fetcher: curl).
    No shell, and "--" so a URL can never be read as an option."""
    proc = await asyncio.create_subprocess_exec(
        "curl", "-sSL", "--compressed", "--proto", "=http,https", "-m", str(max(1, int(tmo))), "-A", ua,
        "-w", "\n%{http_code}", "--", url, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    try:
        out, err = await proc.communicate()
    except asyncio.CancelledError:  # wait_for timed out: don't leave curl running
        proc.kill()
        raise
    if proc.returncode != 0:
        raise RuntimeError(f"curl exit {proc.returncode}: {err.decode(errors='replace')[:200]}")
    body, _, code = out.rpartition(b"\n")
    return body, int(code or 0), 0.0


def github_token() -> str:
    """Optional GitHub token for the GitHub search sources (higher rate limits). Opt-in via FACTPACK_GITHUB_TOKEN or
    GITHUB_TOKEN; sent only to api.github.com. Use a token without write scopes."""
    return os.environ.get("FACTPACK_GITHUB_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""


PREFLIGHT_HOSTS = ("https://www.cloudflare.com/cdn-cgi/trace", "https://www.baidu.com", "https://www.google.com/generate_204")


def network_ok(timeout: float = 8) -> bool:
    """Preflight: any one of a few unrelated hosts answers (works behind HTTPS_PROXY; skip with FACTPACK_SKIP_NETWORK_CHECK=1)."""
    if os.environ.get("FACTPACK_SKIP_NETWORK_CHECK") == "1":
        return True
    for url in PREFLIGHT_HOSTS:
        try:
            httpx.get(url, timeout=timeout)
            return True
        except Exception:
            continue
    return False


def prune_cache(settings: Settings) -> None:
    root = settings.data_dir / "cache"
    cutoff = datetime.now() - timedelta(days=settings["fetch"]["cache_retention_days"])
    for d in root.glob("*"):
        try:
            if datetime.strptime(d.name, "%Y-%m-%d") < cutoff:
                for f in d.iterdir():
                    f.unlink()
                d.rmdir()
        except ValueError:
            continue
