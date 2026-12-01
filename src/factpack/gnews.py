"""Resolve Google News redirect links (news.google.com/rss/articles/CBMi…) to the publisher's real URL.

Opt-in (fetch.resolve_google_news): newer article ids are decoded through Google's internal web endpoint, which is not a
public API. Without it, Google News items keep their redirect link and get no full text."""
from __future__ import annotations

import base64
import json
import re
from urllib.parse import quote, urlsplit

import httpx

from .net import DEFAULT_UA as UA


def is_gnews(url: str) -> bool:
    return "news.google.com" in url and "/articles/" in url


def _offline(article_id: str) -> str | None:
    """Older ids embed the URL directly in the base64 protobuf."""
    try:
        raw = base64.urlsafe_b64decode(article_id + "=" * (-len(article_id) % 4))
    except Exception:
        return None
    m = re.search(rb"https?://[\x21-\x7e]+", raw)
    if m and b"AU_yqL" not in raw[:8]:
        return m.group(0).decode("ascii", "ignore").rstrip("\x01\x02\x03\x04\x05\x06\x07\x08")
    return None


def resolve(url: str, client: httpx.Client | None = None, timeout: float = 10, ua: str | None = None) -> str:
    """Return the publisher URL, or the original URL if it cannot be resolved."""
    if not is_gnews(url):
        return url
    article_id = urlsplit(url).path.rstrip("/").split("/")[-1]
    if direct := _offline(article_id):
        return direct
    own = client is None
    client = client or httpx.Client(headers={"User-Agent": ua or UA}, timeout=timeout, follow_redirects=True)
    try:
        sig = ts = None
        # the /rss/articles/ page (the form the feeds link to) carries the same tokens and is rate-limited less often
        # than /articles/; try it first
        for page_url in (f"https://news.google.com/rss/articles/{article_id}", f"https://news.google.com/articles/{article_id}"):
            r = client.get(page_url)
            sig = re.search(r'data-n-a-sg="([^"]+)"', r.text) if r.status_code == 200 else None
            ts = re.search(r'data-n-a-ts="([^"]+)"', r.text) if r.status_code == 200 else None
            if sig and ts:
                break
        if not (sig and ts):
            return url
        req = ["Fbv4je", f'["garturlreq",[["X","X",["X","X"],null,null,1,1,"US:en",null,1,null,null,null,null,null,0,1],'
                         f'"X","X",1,[1,1,1],1,1,null,0,0,null,0],"{article_id}",{ts.group(1)},"{sig.group(1)}"]']
        r = client.post("https://news.google.com/_/DotsSplashUi/data/batchexecute",
                        content=f"f.req={quote(json.dumps([[req]]))}",
                        headers={"Content-Type": "application/x-www-form-urlencoded;charset=UTF-8"})
        body = r.text.split("\n\n", 1)[1]
        decoded = json.loads(json.loads(body)[0][2])[1]
        return decoded if isinstance(decoded, str) and decoded.startswith("http") else url
    except Exception:
        return url
    finally:
        if own:
            client.close()
