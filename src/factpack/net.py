"""Good-citizen HTTP helpers for fetching third-party pages (article text, feed discovery, redirect resolution).

- Only http(s), and only hosts that resolve to public addresses (checked again after every redirect): no SSRF into
  localhost, private networks or cloud metadata endpoints.
- Bodies are streamed and capped.
- robots.txt is respected (cached per host for the life of the process).
- One honest User-Agent that names the project.

Feeds and APIs in the source catalog are fetched by fetch.py, which applies the same User-Agent and per-host limits.
"""
from __future__ import annotations

import ipaddress
import socket
import threading
import time
from dataclasses import dataclass
from functools import lru_cache
from http.cookiejar import CookieJar, DefaultCookiePolicy
from urllib import robotparser
from urllib.parse import urljoin, urlsplit

import httpx

DEFAULT_UA = "FactPack/0.1 (+https://github.com/Horace-Maxwell/factpack)"
MAX_REDIRECTS = 5


class UnsafeURL(ValueError):
    pass


def host_of(url: str) -> str:
    return (urlsplit(url).hostname or "").lower()


def host_is(url: str, *hosts: str) -> bool:
    """Exact host match (or a subdomain of one of `hosts`). Never use substring checks for this."""
    h = host_of(url)
    return any(h == x or h.endswith("." + x) for x in hosts)


def is_public_host(host: str) -> bool:
    try:
        infos = socket.getaddrinfo(host, None)
    except (socket.gaierror, UnicodeError):
        return False
    for info in infos:
        ip = ipaddress.ip_address(info[4][0].split("%")[0])
        if not ip.is_global or ip.is_multicast:  # also rejects CGNAT 100.64/10 (cloud metadata, tailnets)
            return False
    return True


def check_url(url: str) -> None:
    p = urlsplit(url)
    if p.scheme not in ("http", "https") or not p.hostname:
        raise UnsafeURL(f"not an http(s) URL: {url[:80]}")
    if not is_public_host(p.hostname):
        raise UnsafeURL(f"host does not resolve to a public address: {p.hostname}")


@dataclass
class Response:
    status: int
    url: str
    headers: httpx.Headers
    content: bytes

    @property
    def text(self) -> str:
        enc = None
        ct = self.headers.get("content-type", "")
        if "charset=" in ct:
            enc = ct.split("charset=")[-1].split(";")[0].strip()
        try:
            return self.content.decode(enc or "utf-8", errors="replace")
        except LookupError:
            return self.content.decode("utf-8", errors="replace")


@lru_cache(maxsize=1)
def _shared() -> httpx.Client:
    """One client for every page, so robots.txt and the article behind it share a connection. It keeps no cookies."""
    return httpx.Client(follow_redirects=False, cookies=CookieJar(DefaultCookiePolicy(allowed_domains=[])))


def safe_get(url: str, ua: str = DEFAULT_UA, timeout: float = 10, max_bytes: int = 4_000_000,
             client: httpx.Client | None = None) -> Response:
    """GET with public-host checks on every hop and a body cap. Raises UnsafeURL or httpx errors."""
    client = client or _shared()
    deadline = time.monotonic() + 4 * timeout
    for _ in range(MAX_REDIRECTS + 1):
        check_url(url)
        with client.stream("GET", url, headers={"User-Agent": ua}, timeout=timeout, follow_redirects=False) as r:
            if r.is_redirect and r.headers.get("location"):
                url = urljoin(url, r.headers["location"])
                continue
            buf = bytearray()
            for chunk in r.iter_bytes():
                buf += chunk
                if len(buf) > max_bytes:
                    break
                if time.monotonic() > deadline:  # `timeout` is per read, so a server that drips could hold us for hours
                    raise httpx.ReadTimeout("too slow")
            return Response(r.status_code, str(r.url), r.headers, bytes(buf[:max_bytes]))
    raise UnsafeURL("too many redirects")


class Robots:
    """robots.txt cache. A missing or unreadable robots.txt allows everything (the usual convention)."""

    def __init__(self, ua: str = DEFAULT_UA):
        self.ua = ua
        self._rules: dict[str, robotparser.RobotFileParser | None] = {}
        self._gates: dict[str, threading.Lock] = {}
        self._lock = threading.Lock()

    def allowed(self, url: str) -> bool:
        p = urlsplit(url)
        host = f"{p.scheme}://{p.netloc}"
        with self._lock:
            gate = self._gates.setdefault(host, threading.Lock())
        with gate:  # one request per host, however many of its pages are waiting
            if host not in self._rules:
                self._rules[host] = self._read(host)
        rules = self._rules[host]
        return rules is None or rules.can_fetch(self.ua, url)

    def _read(self, host: str) -> robotparser.RobotFileParser | None:
        rules = robotparser.RobotFileParser()
        try:
            r = safe_get(host + "/robots.txt", self.ua, timeout=6, max_bytes=500_000)
        except UnsafeURL:
            return None
        except Exception:  # RFC 9309: an unreachable robots.txt means "assume disallow"
            rules.disallow_all = True
            return rules
        if 400 <= r.status < 500:
            return None
        if r.status >= 500:
            rules.disallow_all = True
        else:
            rules.parse(r.text.splitlines())
        return rules


ROBOTS = Robots()
