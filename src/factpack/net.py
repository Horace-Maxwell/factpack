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
import ssl
import threading
from dataclasses import dataclass
from functools import lru_cache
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
def _tls() -> ssl.SSLContext:
    """One TLS setup for every request: building it costs more than the rest of a client."""
    return httpx.create_ssl_context()


def safe_get(url: str, ua: str = DEFAULT_UA, timeout: float = 10, max_bytes: int = 4_000_000,
             client: httpx.Client | None = None) -> Response:
    """GET with public-host checks on every hop and a body cap. Raises UnsafeURL or httpx errors."""
    own = client is None
    client = client or httpx.Client(timeout=timeout, follow_redirects=False, verify=_tls())
    try:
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
                return Response(r.status_code, str(r.url), r.headers, bytes(buf[:max_bytes]))
        raise UnsafeURL("too many redirects")
    finally:
        if own:
            client.close()


class Robots:
    """robots.txt cache. A missing or unreadable robots.txt allows everything (the usual convention)."""

    def __init__(self, ua: str = DEFAULT_UA):
        self.ua = ua
        self._cache: dict[str, robotparser.RobotFileParser | None] = {}
        self._lock = threading.Lock()

    def allowed(self, url: str) -> bool:
        p = urlsplit(url)
        key = f"{p.scheme}://{p.netloc}"
        with self._lock:
            known = key in self._cache
            rp = self._cache.get(key)
        if not known:
            rp = None
            try:
                r = safe_get(key + "/robots.txt", self.ua, timeout=6, max_bytes=500_000)
                if r.status < 400:
                    rp = robotparser.RobotFileParser()
                    rp.parse(r.text.splitlines())
                elif r.status >= 500:  # RFC 9309: an unreachable robots.txt means "assume disallow"
                    rp = robotparser.RobotFileParser()
                    rp.disallow_all = True
            except UnsafeURL:
                rp = None
            except Exception:  # timeouts / connection errors: unreachable → disallow
                rp = robotparser.RobotFileParser()
                rp.disallow_all = True
            with self._lock:
                self._cache[key] = rp
        return True if rp is None else rp.can_fetch(self.ua, url)


ROBOTS = Robots()
