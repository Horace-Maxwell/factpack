"""What this reader cares about: a line about them, what they follow, and what they never want to see.

It comes from `reader:` in settings; choices made in the app are kept in <data>/interests.json and win over it."""
from __future__ import annotations

import json
import logging
import re
from dataclasses import asdict, dataclass, field
from typing import Any, Iterable

from .config import Settings
from .entities import known
from .process import Cluster
from .util import atomic_write

log = logging.getLogger(__name__)
FILE = "interests.json"
LIFT = 1.5         # what following something adds to a story's importance (out of 10)
MAX_TERMS, MAX_LEN = 100, 60


@dataclass
class Interests:
    about: str = ""
    follow: list[str] = field(default_factory=list)
    hide: list[str] = field(default_factory=list)


def clean(terms: Any) -> list[str]:
    """Short, distinct, single-line terms in the order given."""
    out: dict[str, str] = {}
    for x in terms if isinstance(terms, list) else []:
        s = " ".join(str(x).split())[:MAX_LEN] if isinstance(x, (str, int)) and not isinstance(x, bool) else ""
        if s:
            out.setdefault(s.lower(), s)
    return list(out.values())[:MAX_TERMS]


def load(settings: Settings) -> Interests:
    raw = {**(settings.raw.get("reader") or {})}
    path = settings.data_dir / FILE
    if path.exists():
        try:
            raw.update(json.loads(path.read_text(encoding="utf-8")))
        except (ValueError, TypeError):
            log.warning("%s is not readable; using the interests in settings", path)
    return Interests(" ".join(str(raw.get("about") or "").split())[:400], clean(raw.get("follow")), clean(raw.get("hide")))


def save(settings: Settings, follow: Any, hide: Any) -> Interests:
    new = Interests(load(settings).about, clean(follow), clean(hide))
    data = asdict(new)
    data.pop("about")  # stays in settings: the app doesn't edit it
    atomic_write(settings.data_dir / FILE, json.dumps(data, ensure_ascii=False, indent=1))
    return new


def patterns(terms: Iterable[str]) -> list[tuple[str, re.Pattern[str]]]:
    """How to recognise each term in a text. The name of someone in the entity table brings all their aliases, in every
    language ("Google" or "谷歌" finds Gemini too); an alias means only itself ("iPhone" is not all of Apple). Latin
    words match whole ("Meta" is not in "metal"), Chinese ones anywhere."""
    table = {}
    for name, pat in known().patterns:
        table[name.lower()] = table[known().zh.get(name, name).lower()] = pat
    out = []
    for term in terms:
        if term.lower() in table:
            out.append((term, table[term.lower()]))
        elif re.search(r"[A-Za-z0-9]", term):
            out.append((term, re.compile(r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])", re.I)))
        else:
            out.append((term, re.compile(re.escape(term))))
    return out


def first_match(pats: list[tuple[str, re.Pattern[str]]], *headlines: str) -> str:
    """The first term these headlines mention, or "". Only headlines count: a passing mention is not a subject."""
    text = "\n".join(headlines)
    return next((term for term, pat in pats if pat.search(text)), "")


def without_hidden(who: Interests, clusters: list[Cluster]) -> list[Cluster]:
    """Judged by the story's own headline, not by what one of its other outlets put in theirs."""
    pats = patterns(who.hide)
    return [c for c in clusters if not first_match(pats, c.lead.title, c.title_zh, c.entity)] if pats else clusters


def mark_followed(who: Interests, clusters: list[Cluster], lift: float = 0.0) -> None:
    """Note which stories are about something the reader follows, and lift their importance by `lift`."""
    pats = patterns(who.follow)
    for c in clusters if pats else []:
        c.followed = first_match(pats, c.title_zh, c.entity, *(i.title for i in c.items))
        if c.followed:
            c.importance = min(10.0, c.importance + lift)


# ------------------------------------------------------------------ what the model is told; nothing changes for a reader who set nothing

READER = "目标读者：重度关注 AI 的技术型投资人/开发者"


def introduce(who: Interests, otherwise: str = READER) -> str:
    return f"读者这样介绍自己：{who.about}" if who.about else otherwise


def rule(clusters: list[Cluster]) -> str:
    """One more line for the editor, only when a candidate is about something the reader follows."""
    return ("\n9c. 候选里的 followed 是读者明确关注的主题：只要是真正的新消息就优先入选，但仍须遵守配额、去重和时效规则。"
            if any(c.followed for c in clusters) else "")
