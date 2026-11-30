"""Loading digests and small text helpers shared by the eval modules."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Iterable

Digest = dict[str, Any]
Card = dict[str, Any]

SENT_END = re.compile(r"(?<=[。！？；!?])")
DIGEST_SCHEMAS = ("factpack.digest/", "newsbot.digest/")  # newsbot.* = digests written before the rename


def load_digests(paths: Iterable[str | Path]) -> dict[str, Digest]:
    """Digests by date from any mix of: a digest .json file, an archive tree (v3/days/YYYY/MM/*.json),
    or an engine output tree (data/out/<day>/digest.json). Later paths win on the same date."""
    out: dict[str, Digest] = {}
    for p in map(Path, paths):
        files = [p] if p.is_file() else sorted(p.rglob("*.json"))
        for f in files:
            if f.name not in ("digest.json",) and not re.fullmatch(r"\d{4}-\d{2}-\d{2}\.json", f.name):
                continue
            try:
                d = json.loads(f.read_text())
            except (OSError, json.JSONDecodeError):
                continue
            if isinstance(d, dict) and str(d.get("schema", "")).startswith(DIGEST_SCHEMAS) and d.get("date"):
                out[d["date"]] = d
    return dict(sorted(out.items()))


def card_text(c: Card) -> str:
    """Everything a reader sees for a card, for keyword matching."""
    return " ".join(str(c.get(k) or "") for k in ("title_zh", "title", "lede", "body", "context", "next"))


def sentences(text: str) -> list[str]:
    return [s.strip() for s in SENT_END.split(text or "") if s.strip()]


def bigrams(s: str) -> set[str]:
    s = re.sub(r"\s+", "", (s or "").lower())
    return {s[i : i + 2] for i in range(len(s) - 1)}


def jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def lead_source(c: Card) -> dict[str, Any]:
    return (c.get("sources") or [{}])[0]
