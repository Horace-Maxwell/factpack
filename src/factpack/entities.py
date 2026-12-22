"""The table of known names (defaults/entities.yaml): companies, people and countries with their aliases in every language."""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path
from typing import TYPE_CHECKING, Iterable

from .config import DEFAULTS_DIR
from .util import load_yaml

if TYPE_CHECKING:
    from .summaries import Card

GENERIC = {"", "市场", "原文未明确", "未明确", "N/A", "n/a", "综合"}


class EntityMatcher:
    def __init__(self, table: dict[str, list[str]], no_zh_name: Iterable[str] = ()):
        self.canon = {}
        self.zh: dict[str, str] = {}  # name → what it is called in Chinese, where that differs
        self.patterns: list[tuple[str, re.Pattern[str]]] = []
        for name, aliases in table.items():
            self.canon[name.lower()] = name
            for a in {name, *(aliases or [])}:
                self.canon[str(a).lower()] = name
            zh = next((str(a) for a in aliases or [] if not re.search(r"[A-Za-z]", str(a))), "")
            if zh and name not in no_zh_name:
                self.zh[name] = zh
            parts = []
            for a in sorted({name, *(aliases or [])}, key=len, reverse=True):
                a = str(a)
                if re.search(r"[A-Za-z]", a):
                    parts.append(r"(?<![A-Za-z0-9])" + re.escape(a) + r"(?![A-Za-z0-9])")
                else:
                    parts.append(re.escape(a))
            self.patterns.append((name, re.compile("|".join(parts))))

    def of(self, card: Card) -> list[str]:
        if card.entity:
            e = card.entity.strip()
            return [] if e in GENERIC else [self.canon.get(e.lower(), e)]
        text = f"{card.title} {card.match_text}"
        return [name for name, pat in self.patterns if pat.search(text)]


def load_entities(path: Path | None = None) -> tuple[EntityMatcher, int]:
    p = path or DEFAULTS_DIR / "entities.yaml"
    raw = load_yaml(p) if p.exists() else {}
    raw = raw or {}
    return EntityMatcher(raw.get("entities") or {}, raw.get("no_zh_name") or ()), int(raw.get("min_mentions", 5))


@lru_cache(maxsize=1)
def known() -> EntityMatcher:
    """The shipped table, loaded once."""
    return load_entities()[0]
