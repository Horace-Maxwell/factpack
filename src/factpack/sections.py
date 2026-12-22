"""The sections of an edition: which ones, in what order, what belongs in each, and which feeds fill them."""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus

from .util import ConfigError, load_yaml

ORIGINAL = ("ai", "global", "finance", "tech")  # the edition FactPack began as, and still the default
LIVES_IN = {"paper": "ai", "trend": "ai"}       # source groups that are not sections of their own
DEFAULT_QUOTA = 4


def catalogue(path: Path = Path(__file__).parent / "defaults" / "sections.yaml") -> dict[str, dict[str, Any]]:
    """Every section on offer: those in sections.yaml, and one per country as `country-<code>`."""
    doc = load_yaml(path)
    countries = doc.pop("countries", {})
    out = {k: {"key": k, **v} for k, v in doc.items()}
    for code, c in countries.items():
        out[f"country-{code}"] = country(f"country-{code}", **c)
    return out


def country(key: str, name: str, name_en: str, emoji: str = "🏠", sources: list[str] | None = None) -> dict[str, Any]:
    return {"key": key, "name": name, "name_en": name_en, "emoji": emoji, "quota": DEFAULT_QUOTA, "reserve": 14, "cover": True,
            "desc": f"{name}国内的重要新闻：政治、法律、经济、公共服务与社会；主要讲别国的归国际版块，日常小案件不算",
            "desc_en": f"News inside {name_en} that people there would talk about: politics, courts, the economy, public services, society. "
                       "Not stories about other countries, and not routine local crime",
            "sources": list(sources or []),
            **({"search": name, "search_en": name_en} if len(sources or []) < 3 else {})}  # too few feeds: a news search as well


def resolve(wanted: list[Any], known: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """The edition's `sections` setting, written out in full. An entry is the name of a section on offer, or a dict: with
    a known `key` it changes that section (say, its quota), with a new one it makes a section."""
    out: list[dict[str, Any]] = []
    for w in wanted or []:
        own = {"key": w} if isinstance(w, str) else dict(w or {})
        key = str(own.get("key") or "")
        if not re.fullmatch(r"[a-z][a-z0-9_-]*", key) or key == "drop" or key in LIVES_IN:
            raise ConfigError(f"sections: {key or w!r} can't be a section's key: use lower-case letters, digits, - and _")
        if any(s["key"] == key for s in out):
            raise ConfigError(f"sections: {key!r} is listed twice")
        if key not in known and not own.get("name"):
            raise ConfigError(f"sections: there is no {key!r}. On offer: {', '.join(k for k in known if not k.startswith('country-'))}, "
                              "and country-<code>. To make your own, give it a name and a desc (docs/configuration.md#sections)")
        sec = {**known.get(key, {"emoji": "📌", "quota": DEFAULT_QUOTA, "reserve": 12}), **own}
        sec.setdefault("desc", sec["name"])
        out.append(sec)
    if not out:
        raise ConfigError("sections: an edition needs at least one section")
    return out


@lru_cache(maxsize=1)
def _labels() -> dict[str, str]:
    return {k: s["name"] for k, s in catalogue().items()} | {"ai": "AI", "global": "全球", "finance": "金融", "tech": "技术", "trend": "趋势"}


def label(key: str) -> str:
    """The short name of a section in the archive's pages, which are in Chinese."""
    return _labels().get(key) or key.replace("-", " ").capitalize()


def shown(counts: dict[str, int]) -> list[str]:
    """Which sections a page lists: the original four even when one is empty, and any others that have stories."""
    others = [k for k in counts if k not in ORIGINAL and k and counts[k]]
    four = [k for k in ORIGINAL if counts.get(k) or not set(others) - {"trend"}]
    return four + sorted(others, key=lambda k: k == "trend")


def search_url(query: str, lang: str) -> str:
    place = "hl=zh-CN&gl=CN&ceid=CN:zh-Hans" if lang == "zh" else "hl=en-US&gl=US&ceid=US:en"
    return f"https://news.google.com/rss/search?q={quote_plus(query + ' when:1d')}&{place}"


def assign(sources: list[Any], chosen: list[dict[str, Any]], known: dict[str, dict[str, Any]]) -> None:
    """File each feed under the section that asked for it, and switch off the feeds of sections nobody chose. A feed
    under a section of the reader's own making (its key is in no catalogue) is left as it is."""
    keys = {s["key"] for s in chosen}
    home = {sid: s["key"] for s in reversed(chosen) for sid in s.get("sources", [])}  # listed twice: the first section has it
    for src in sources:
        if src.id in home:
            src.section, src.subsection, src.enabled = home[src.id], None, True
        elif (sec := LIVES_IN.get(src.section, src.section)) in known and sec not in keys:
            src.enabled = False


def original(keys: list[str], lang: str) -> bool:
    """The Chinese AI, world, markets and tech edition runs on the prompts it was measured with; every other edition, in
    either language, on the general ones (defaults/prompts/any)."""
    return lang == "zh" and set(keys) == set(ORIGINAL)
