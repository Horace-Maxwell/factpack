"""Semantic re-check (optional, `verify.mode: llm`): a model judges the sentences the rules cannot.

The deterministic guards (grounding.py) see numbers, names, quotes, stated causes and speakers. They cannot see a
negation, "already happened" turned into "planned", cause and effect swapped, or a claim with nothing to anchor it.
This layer sends only those risky sentences, each with the source excerpt around its evidence, to a model and asks
for a verdict plus a word-for-word quote. The quote is checked by code: a "supported" answer whose quote is not in the
source counts for nothing. A sentence is cut only on "contradicted" or "unsupported"; "unclear" keeps it. If the
model call fails, the edition goes out with the rule-checked cards unchanged.
"""
from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass
from typing import Any

from .config import DEFAULTS_DIR, Settings
from .grounding import SENT_SPLIT, Material, evidence, norm, numbers

log = logging.getLogger(__name__)
PROMPT = DEFAULTS_DIR / "prompts" / "verify.md"
FACT_FIELDS = ("title_zh", "body", "context", "next")
# words where the rules are blind: negation, done vs planned, comparison and firsts, causes, who said it
RISKY = re.compile(r"未|没有|并非|不会|不再|否认|拒绝|尚未|撤回|取消|暂停|叫停|放弃|终止|已经|已|将|计划|拟|预计|首次|首个|第一|最大|最高|最低|超过|领先|落后|反超|"
                   r"因为|由于|导致|使得|从而|称|表示|认为|指出|"
                   r"(?i:\b(?:not|no|never|denied|refused|will|plans?|planned|expects?|first|largest|biggest|record|"
                   r"overtook|surpassed|because|due to|led to|said|says|claims?)\b|n't)")


@dataclass
class Item:
    cid: str
    field: str
    sentence: str
    excerpt: str
    id: str = ""
    index: int = 0  # position among the field's sentences: a repeated sentence is cut once, not everywhere


SOURCE_CHARS = 3500  # the whole material the card was written from (headline, outlets, ≤2,500 chars of the article)


def _excerpt(sentence: str, mat: Material, size: int = SOURCE_CHARS) -> str:
    """The card's whole source: a shorter window misses support that sits elsewhere in the article."""
    return mat.text[:size]


def risky(sentence: str, mat: Material) -> bool:
    """Route to the model: sentences with words the rules cannot judge, sentences with no source sentence to anchor
    them, and Chinese sentences written from an English source with no number in them."""
    if RISKY.search(norm(sentence)):
        return True
    anchored = any(n.checked for n in numbers(sentence))  # its numbers were already checked by the rules
    ev = evidence(sentence, mat)
    if ev is None or (ev.score < 4 and not anchored):
        return True
    cross = re.search(r"[\u4e00-\u9fff]", sentence) and mat.mostly_cjk is False
    return bool(cross and not anchored)


def collect(cards: dict[str, dict[str, Any]], mats: dict[str, Material], limit: int) -> list[Item]:
    items: list[Item] = []
    for cid, card in cards.items():
        mat = mats.get(cid)
        if mat is None:
            continue
        for field in FACT_FIELDS:
            v = card.get(field) or ""
            parts = [v] if field == "title_zh" else [x.strip() for x in SENT_SPLIT.split(v) if x.strip()]
            for idx, s in enumerate(parts):
                if risky(s, mat):
                    items.append(Item(cid, field, s, _excerpt(s, mat), index=idx))
    for i, it in enumerate(items[:limit]):
        it.id = f"v{i}"
    return items[:limit]


def prompt(items: list[Item]) -> str:
    """One block per card: its source once, then the sentences to judge against it."""
    groups: dict[str, list[Item]] = {}
    for it in items:
        groups.setdefault(it.cid, []).append(it)
    rows = "\n".join(json.dumps({"card": cid, "excerpt": its[0].excerpt,
                                 "sentences": [{"id": it.id, "sentence": it.sentence} for it in its]}, ensure_ascii=False)
                     for cid, its in groups.items())
    return PROMPT.read_text().replace("{items}", rows)


def source_span(quote: str, mat: Material) -> str:
    """The source's own text that the model quoted (punctuation and spacing ignored when matching), or "" if the
    quote is not in the source or too short to mean anything (under 4 words, or 12 Chinese characters)."""
    q = norm(quote)
    if len(re.findall(r"[A-Za-z0-9]+", q)) < 4 and len(re.findall(r"[\u4e00-\u9fff]", q)) < 12:
        return ""
    keep = [(i, ch.lower()) for i, ch in enumerate(mat.text) if not re.match(r"[\W_]", ch)]
    hay = "".join(ch for _, ch in keep)
    needle = re.sub(r"[\W_]+", "", q).lower()
    at = hay.find(needle) if needle else -1
    if at < 0:
        return ""
    return mat.text[keep[at][0]:keep[at + len(needle) - 1][0] + 1]


def apply(results: dict[str, dict[str, str]], items: list[Item], cards: dict[str, dict[str, Any]],
          mats: dict[str, Material]) -> dict[str, int]:
    """Cut contradicted/unsupported sentences; use a verified quote as the sentence's evidence. Returns counts."""
    counts = {"checked": len(items), "cut": 0, "confirmed": 0, "unclear": 0, "bad_quote": 0}
    cut_at: dict[tuple[str, str], set[int]] = {}
    for it in items:
        r = results.get(it.id) or {}
        verdict = str(r.get("verdict", "unclear")).lower()
        card, mat = cards[it.cid], mats[it.cid]
        if verdict in ("contradicted", "unsupported"):
            if it.field == "title_zh":
                card["_dropped_title"], card["title_zh"] = card.get("title_zh", ""), ""
                card["_title_cut_by_meaning"] = True  # do not fall back to the triage title: it says the same thing
            else:
                cut_at.setdefault((it.cid, it.field), set()).add(it.index)
            card.setdefault("_dropped_facts", []).append(it.sentence)
            card.setdefault("_drop_reasons", []).append(f"meaning: {verdict}")
            card["_evidence"] = [e for e in card.get("_evidence") or [] if e.get("sentence") != it.sentence]
            counts["cut"] += 1
        elif verdict == "supported":
            span = source_span(str(r.get("quote") or ""), mat)
            if span:
                counts["confirmed"] += 1
                ev = [e for e in card.get("_evidence") or [] if e.get("sentence") != it.sentence]
                card["_evidence"] = [*ev, {"sentence": it.sentence, "source": span[:240]}]  # the source's words
            else:
                counts["bad_quote"] += 1  # a "supported" without a real quote proves nothing; the sentence stays
        else:
            counts["unclear"] += 1
    for (cid, field), idxs in cut_at.items():  # remove by position, once each
        parts = [x for x in SENT_SPLIT.split(cards[cid].get(field) or "") if x.strip()]
        cards[cid][field] = "".join(x for i, x in enumerate(parts) if i not in idxs).strip()
    return counts


def verify_cards(settings: Settings, llm: Any, cards: dict[str, dict[str, Any]], mats: dict[str, Material],
                 system: str) -> dict[str, int]:
    cfg = settings.raw.get("verify") or {}
    if cfg.get("mode", "off") != "llm":
        return {}
    items = collect(cards, mats, max(0, int(cfg.get("max_sentences", 300))))
    results: dict[str, dict[str, str]] = {}
    batch = max(1, int(cfg.get("batch", 20)))
    for i in range(0, len(items), batch):
        chunk = items[i:i + batch]
        mine = {it.id for it in chunk}
        try:
            out = llm.json("verify", system, prompt(chunk), max_tokens=3000)
        except Exception as e:  # noqa: BLE001 - the rule-checked cards go out unchanged
            log.warning("semantic check skipped for %d sentences: %s", len(chunk), e)
            continue
        rows = out.get("results") if isinstance(out, dict) else None
        for r in rows if isinstance(rows, list) else []:
            rid = str(r.get("id")) if isinstance(r, dict) else ""
            if rid in mine and rid not in results:  # only this batch's ids, first answer wins
                results[rid] = r
    counts = apply(results, items, cards, mats)
    log.info("semantic check: %s", counts)
    return counts
