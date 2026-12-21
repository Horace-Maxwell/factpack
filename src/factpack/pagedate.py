"""When an article was really published, read from its own page.

Feeds can put a fresh date on old news: a news search re-lists last spring's article with today's date, and nothing in
the feed gives it away. The page itself says when it was published, in the fields publishers fill in for search engines
(JSON-LD `datePublished` of the article, `article:published_time`). Only those count. Dates guessed from the visible
text are wrong too often to throw a story out: a footer, a related video or a repository's first commit.

One exception, for items that came through a news search, whose own date means nothing: a printed date with a clock
time ("2026-08-04 09:12") is an article's time stamp, not a footer, and the newest one on the page counts."""
from __future__ import annotations

import json
import re
from datetime import date, datetime, timezone
from html import unescape
from typing import Any, Iterator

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
