"""Text utilities: URL canonicalization, HTML cleanup, CJK-aware tokenization, similarity."""
from __future__ import annotations

import hashlib
import html
import re
from functools import lru_cache
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

TRACKING = re.compile(r"^(utm_|fbclid|gclid|mc_|ref$|ref_|source$|cmpid|smid|guccounter|ncid|taid|sr_share|cid$|syn-|mod$|f$|rss$|from$|spm$)")
CJK = re.compile(r"[㐀-䶿一-鿿]")
WORD = re.compile(r"[a-z0-9][a-z0-9.+#-]*")
STOP = set(
    "a an the of to in on for and or with by from at as is are was were be been it its this that these those "
    "new news says said how why what who will can could after over into about up out more than vs via amid "
    "report reports update updates first just now today".split()
)


@lru_cache(maxsize=65536)
def canonical_url(url: str) -> str:
    try:
        p = urlsplit(url.strip())
    except ValueError:
        return url.strip().lower()
    host = (p.hostname or "").lower().removeprefix("www.").removeprefix("m.")
    q = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=False) if not TRACKING.match(k.lower())]
    path = re.sub(r"/+$", "", p.path) or "/"
    return urlunsplit(("https", host, path, urlencode(sorted(q)), ""))


def strip_tracking(url: str) -> str:
    """The same URL without tracking parameters (utm_*, fbclid, ...). Scheme, host and path are left as they are."""
    try:
        p = urlsplit(url)
        q = parse_qsl(p.query, keep_blank_values=True)
    except ValueError:
        return url
    kept = [(k, v) for k, v in q if not TRACKING.match(k.lower())]
    return url if len(kept) == len(q) else urlunsplit((p.scheme, p.netloc, p.path, urlencode(kept), p.fragment))


def domain(url: str) -> str:
    host = (urlsplit(url).hostname or "").lower().removeprefix("www.")
    parts = host.split(".")
    # registrable-ish domain: keep last 3 labels for co.uk/com.cn style, else last 2
    if len(parts) >= 3 and parts[-2] in {"co", "com", "org", "net", "gov", "ac", "edu"}:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def url_id(url: str) -> str:
    return hashlib.sha1(canonical_url(url).encode()).hexdigest()[:16]


def clean_html(s: str | None, limit: int | None = None) -> str:
    if not s:
        return ""
    s = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"\s+", " ", s).strip()
    if limit and len(s) > limit:
        s = s[:limit].rsplit(" ", 1)[0] + "…"
    return s


def tokens(title: str) -> set[str]:
    """English words (minus stopwords) + CJK character bigrams."""
    t = title.lower()
    out = {w.strip(".-") for w in WORD.findall(t) if w not in STOP and len(w) > 1}
    cjk = "".join(CJK.findall(t))
    out.update(cjk[i : i + 2] for i in range(len(cjk) - 1))
    return {w for w in out if w}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def bigrams(s: str) -> set[str]:
    """Character pairs, spaces aside: the likeness of two headlines in any language."""
    s = re.sub(r"\s+", "", (s or "").lower())
    return {s[i:i + 2] for i in range(len(s) - 1)}


def has_cjk(s: str) -> bool:
    return bool(CJK.search(s or ""))


_title_tokens = lru_cache(maxsize=8192)(tokens)


def title_sim(a: str, b: str) -> float:
    return jaccard(_title_tokens(a), _title_tokens(b))


_INVISIBLE = re.compile(r"[­᠎​-‏‪-‮⁠-⁤⁦-⁩﻿]")


# Full-width Latin letters, digits and ＠＃＜＞ fold to ASCII so they can't dodge the filters below. Chinese punctuation
# (，：；！？（）％) is left as written: NFKC would turn it into ASCII and ruin the typography of a Chinese brief.
_FULLWIDTH_ASCII = {c: c - 0xFEE0 for c in [*range(0xFF10, 0xFF1A), *range(0xFF20, 0xFF3B), *range(0xFF41, 0xFF5B),
                                             0xFF03, 0xFF1C, 0xFF1E]}


def clean_llm_text(s: object, limit: int | None = None) -> str:
    """Model output → plain text safe to publish. Invisible characters and full-width look-alikes go first (so they
    can't hide '@everyone' or a URL), then code fences, Markdown links, tag-shaped markup (<b>, </a>, <@id>, <#id>, <!x>), URLs, @everyone/@here and
    heading markers; whitespace collapsed; hard length cap. Comparisons like '<10亿' or '<3' are left alone."""
    if s is None or isinstance(s, (dict, list)):
        return ""
    s = _INVISIBLE.sub("", str(s)).translate(_FULLWIDTH_ASCII)
    s = re.sub(r"```.*?```", " ", s, flags=re.S)
    s = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"<[@#/!A-Za-z][^<>]{0,200}>", " ", s)
    s = re.sub(r"(?:https?://|www\.)\S+", "", s, flags=re.I)
    s = re.sub(r"@(?:everyone|here)\b", "", s, flags=re.I)
    s = re.sub(r"(?m)^\s{0,3}#{1,6}\s+", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    if limit and len(s) > limit:
        head = s[: limit - 1]
        if s[limit - 1].isascii() and head[-1:].isascii() and head[-1:].isalnum() and s[limit - 1].isalnum() and " " in head[-25:]:
            head = head[: head.rindex(" ")]  # not in the middle of an English word
        s = head.rstrip(" ,;:") + "…"
    return s
