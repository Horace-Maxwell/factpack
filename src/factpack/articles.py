"""Article pages: find the publisher's page behind a link, read its text, and check how old the article really is.

Feeds can put a fresh date on old news: a news search re-lists last spring's article with today's date. The page itself
says when it was published, in the fields publishers fill in for search engines (JSON-LD `datePublished` of the article,
`article:published_time`). Only those count: dates guessed from the visible text are too often a footer, a related video
or a repository's first commit. One exception, for what came through a news search, whose own date means nothing: a
printed date with a clock time ("2026-08-04 09:12") is an article's time stamp, and the newest one on the page counts."""
from __future__ import annotations

import json
import re
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from html import unescape
from typing import Any, Iterator

from .config import Settings
from .fetch import Item
from .gnews import is_gnews, resolve
from .net import DEFAULT_UA, ROBOTS, safe_get
from .process import Cluster
from .text import canonical_url, has_cjk

_BLOCK = re.compile(r"<script\b[^>]*application/ld\+json[^>]*>(.*?)</script>", re.I | re.S)
_META = re.compile(r"<meta\b[^>]*>", re.I)
_ATTR = re.compile(r"([a-zA-Z:_-]+)\s*=\s*(?:\"([^\"]*)\"|'([^']*)')")
_META_NAMES = {"article:published_time", "og:article:published_time", "datepublished", "parsely-pub-date", "pubdate",
               "publishdate", "publish-date", "dc.date.issued", "sailthru.date"}
_UPDATED = {"article:modified_time", "og:updated_time", "datemodified"}
_STAMP = re.compile(r"(20\d\d)\s*[-/.年]\s*(\d{1,2})\s*[-/.月]\s*(\d{1,2})\s*日?\s*(?:[(（]?(?:周|星期)?.?[)）]?)?\s*([01]?\d|2[0-3]):[0-5]\d")
_ARTICLE = re.compile(r"(?:Article|BlogPosting|Report)$")


def _day(value: Any) -> date | None:
    """The UTC day of an ISO date or date-time ("2026-04-12T21:03:00-04:00"); None for anything else."""
    s = str(value or "").strip()
    if not re.match(r"\d{4}-\d{2}-\d{2}", s):
        return None
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return (dt.astimezone(timezone.utc) if dt.tzinfo else dt).date()
    except ValueError:
        try:
            return date.fromisoformat(s[:10])
        except ValueError:
            return None


def _articles(node: Any) -> Iterator[dict[str, Any]]:
    """The page's own article objects: top level, in a list, in @graph or as mainEntity. Not what an article merely
    contains (a related video, a list of other stories)."""
    if isinstance(node, list):
        for x in node:
            yield from _articles(x)
    elif isinstance(node, dict):
        types = node.get("@type")
        if any(_ARTICLE.search(str(t)) for t in (types if isinstance(types, list) else [types])):
            yield node
        else:
            for key in ("@graph", "mainEntity"):
                yield from _articles(node.get(key))


def published_day(html: str) -> date | None:
    """The day the page says its article was published or last revised, or None when it does not say when it was
    published. The newest field wins: a fresh story must never be taken for an old one."""
    days: list[date] = []
    updated: list[date] = []
    for raw in _BLOCK.findall(html or ""):
        try:
            data = json.loads(raw.strip(), strict=False)
        except ValueError:
            continue
        for a in _articles(data):
            days += [d for d in [_day(a.get("datePublished"))] if d]
            updated += [d for d in [_day(a.get("dateModified"))] if d]
    for tag in _META.findall(html or ""):
        attrs = {k.lower(): unescape(a or b) for k, a, b in _ATTR.findall(tag)}
        name = (attrs.get("property") or attrs.get("name") or attrs.get("itemprop") or "").lower()
        d = _day(attrs.get("content"))
        if d and name in _META_NAMES:
            days.append(d)
        elif d and name in _UPDATED:
            updated.append(d)
    return max(days + updated) if days else None


def stamped_day(html: str, today: date) -> date | None:
    """The newest date with a clock time printed on the page, up to `today`."""
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", html or "")
    text = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", text)))
    days = []
    for y, m, d, _ in _STAMP.findall(text):
        try:
            days.append(date(int(y), int(m), int(d)))
        except ValueError:
            continue
    return max((d for d in days if d <= today), default=None)


def read_page(url: str, ua: str = DEFAULT_UA, respect_robots: bool = True, today: date | None = None) -> list[str]:
    """[main text, title, published day, printed day] of an article page; "" for what the page does not give (blocked
    by robots.txt, unsafe, non-HTML, unreadable, undated)."""
    import trafilatura  # slow to load, and most commands never read a page
    try:
        if respect_robots and not ROBOTS.allowed(url):
            return ["", "", "", ""]
        r = safe_get(url, ua, timeout=10, max_bytes=3_000_000)
        if r.status >= 400 or "html" not in r.headers.get("content-type", "html"):
            return ["", "", "", ""]
        html = r.text if "charset=" in r.headers.get("content-type", "") else r.content
        text = trafilatura.extract(html, include_comments=False, include_tables=False, favor_precision=True) or ""
        meta = trafilatura.extract_metadata(html)
        published, printed = published_day(r.text), stamped_day(r.text, today or date.today())
        return [text[:8000], (meta.title if meta and meta.title else ""), str(published or ""), str(printed or "")]
    except Exception:
        return ["", "", "", ""]


def extract_text(url: str, ua: str = DEFAULT_UA, respect_robots: bool = True) -> tuple[str, str]:
    """Main text and title of an article page."""
    text, title, *_ = read_page(url, ua, respect_robots)
    return text, title


def old_page(item: Item, page: list[str], searched: bool, today: date, max_age: int) -> str:
    """The day an article is really from, when that is more than `max_age` days ago; else "". Community items (forum
    posts, trending lists) point at older pages on purpose. The printed date only counts for news-search results."""
    if item.tier == "community":
        return ""
    day = (page[2] if len(page) > 2 else "") or (page[3] if searched and len(page) > 3 else "")
    return day if day and (today - date.fromisoformat(day)).days > max_age else ""


def enrich(settings: Settings, clusters: list[Cluster], cache: dict[str, Any] | None = None, today: date | None = None,
           max_age: int = 7) -> tuple[dict[str, str], dict[str, str]]:
    """({story: full text of its lead article}, {story: day} for the stories that are old news).

    With `today`, an article whose own page is more than `max_age` days old is taken off its story, however fresh the
    feed said it was, and the next one is read; a story left with none is old news. `cache` ({"gnews": {url: resolved},
    "texts": {canonical: page}}) is read and filled in place: a daily run saves it, and a replay sees the same pages."""
    cfg = settings["fetch"]
    ua, robots = cfg.get("user_agent") or DEFAULT_UA, bool(cfg.get("respect_robots", True))
    decode = bool(cfg.get("resolve_google_news", False))
    cache = cache if cache is not None else {}
    resolved: dict[str, str] = cache.setdefault("gnews", {})
    pages: dict[str, list[str]] = cache.setdefault("texts", {})
    google = threading.Semaphore(8)  # requests to Google at a time, however many stories are being read
    old: dict[str, str] = {}

    def publisher_url(url: str) -> str:
        if url not in resolved:
            with google:
                resolved[url] = resolve(url, ua=ua)
        return resolved[url]

    def read(c: Cluster) -> str | None:
        searched = {id(i) for i in c.items if is_gnews(i.url)}
        for it in c.items if decode else []:
            if id(it) in searched and (url := publisher_url(it.url)) != it.url:
                it.url = url
                it.source_name = it.source_name.replace("（Google News）", "")
        for _ in range(4):
            it, key = c.lead, canonical_url(c.lead.url)
            if key not in pages:
                pages[key] = read_page(it.url, ua, robots, today)
            page = pages[key]
            day = old_page(it, page, id(it) in searched, today, max_age) if today else ""
            if not day:
                if page[1] and len(it.title.split()) <= 6 and not has_cjk(it.title):  # a sitemap's slug → the real title
                    it.title = page[1]
                return page[0]
            old[c.id] = day
            c.items = [i for i in c.items if canonical_url(i.url) != key]
            if not c.items:
                break
        return None

    with ThreadPoolExecutor(24) as ex:
        texts = {c.id: text for c, text in zip(clusters, ex.map(read, clusters)) if text is not None}
    return texts, {k: day for k, day in old.items() if k not in texts}
