"""How well do the grounding guards work? Two measurements on real editions, no model and no judge involved.

1. Cuts on published cards: run today's guards on each card's sentences against the card's own source (re-fetched)
   and count what they would cut. A cut is either a real problem in the card or a correct sentence lost; read the list
   (`cuts` in the JSON) to tell which.
2. Planted errors: take sentences the guards accept, change one thing (a number's value or unit, the currency, a
   casualty count, the metric or direction a number describes, a company, the end of a quote, the speaker) and count
   how many changed sentences the guards now reject.

Sources are re-fetched today, so they may differ from what the card writer saw (the lead's first 2,500 characters plus
feed summaries and other outlets' headlines). Fetched text is cached in `<out>/sources.json` (it holds article text:
keep it out of any public repository).
"""
from __future__ import annotations

import json
import random
import re
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Callable

from ..grounding import (ALIASES, SENT_SPLIT, Material, check_sentence, numbers, quote_supported,
                         speaker_supported)
from .data import Card, Digest

FIELDS = ("title_zh", "lede", "body", "why", "context", "next")
TYPES = ("value", "unit", "currency", "casualty_count", "metric", "direction", "company_in_source",
         "company_not_in_source", "quote_end", "speaker")
LABELS = {"value": "number value changed", "unit": "unit changed (% ↔ points, bare ↔ %)",
          "currency": "currency changed", "casualty_count": "casualty / incident count changed",
          "metric": "metric changed (revenue ↔ profit, users ↔ staff…)", "direction": "direction flipped (rose ↔ fell)",
          "company_in_source": "company swapped for another one the source names",
          "company_not_in_source": "company swapped for one the source never names",
          "quote_end": "end of a quote rewritten", "speaker": "speaker's name changed"}


def material(card: Card, text: str) -> str:
    """What the card writer is grounded against: headline, outlet names, the lead's text, the date."""
    limit = 6000 if card.get("subsection") == "people" else 2500
    names = [s.get("name", "") for s in card.get("sources", [])][:5]
    return "\n".join([card.get("title") or "", *names, text[:limit], (card.get("published") or "")[:10]])


def card_sentences(card: Card) -> list[tuple[str, str]]:
    out = []
    for k in FIELDS:
        v = card.get(k) or ""
        parts = [v] if k == "title_zh" else [x for x in SENT_SPLIT.split(v) if x.strip()]
        out += [(k, p.strip()) for p in parts if p.strip()]
    out += [("perspectives", p.strip()) for p in card.get("perspectives") or [] if isinstance(p, str) and p.strip()]
    return out


# ---------------------------------------------------------------- planted errors

_METRIC_SWAP = [("营收", "净利润"), ("收入", "利润"), ("净利润", "营收"), ("利润", "收入"), ("用户", "员工"), ("员工", "用户"),
                ("估值", "营收"), ("融资", "营收"), ("市值", "营收"), ("销量", "营收"), ("死亡", "受伤"), ("受伤", "死亡"),
                ("revenue", "profit"), ("profit", "revenue"), ("users", "employees"), ("valuation", "revenue")]
_DIR_SWAP = [("增长", "下降"), ("上涨", "下跌"), ("下降", "增长"), ("下跌", "上涨"), ("增加", "减少"), ("减少", "增加"),
             ("上升", "下降"), ("提高", "降低"), ("降低", "提高"), ("升至", "降至"), ("降至", "升至"), ("rose", "fell"),
             ("fell", "rose"), ("increased", "decreased"), ("decreased", "increased")]
_CUR_SWAP = [("亿美元", "亿欧元"), ("万美元", "万欧元"), ("美元", "欧元"), ("亿元", "亿美元"), ("万元", "万美元"), ("欧元", "美元"),
             ("英镑", "美元"), ("日元", "美元"), ("$", "€")]
_ZH_NAMES = [n for ns in ALIASES.values() for n in ns if re.search(r"[一-鿿]", n)]
_FAKE_COMPANIES = ("Wexford Labs", "Quillon", "Brightmoor", "Ostrava AI", "Kelvara")
_SERIOUS = re.compile(r"(?<![\d.])([2-9]|[1-9]\d)(?![\d.])\s?(?=(?:多|余)?(?:人|名)[^，,。]{0,8}(?:死亡|遇难|丧生|身亡|受伤|失踪|被捕)|艘|架|起)")


def _checked(s: str) -> bool:
    return any(n.checked for n in numbers(s))


def plant(kind: str, s: str, src: str, rng: random.Random) -> str | None:
    """`s` with one error of the given kind, or None if the sentence has nothing to change."""
    if kind == "value":
        nums = [n for n in numbers(s) if n.checked and re.fullmatch(r"[\d.]+", n.tok)]
        if not nums:
            return None
        n = rng.choice(nums)
        m = re.match(r"\d[\d,]*(?:\.\d+)?(?![\d.])", s[n.start:]) if s[n.start:n.start + 1].isdigit() else None
        if not m:
            return None
        raw = m.group(0)
        v = float(raw.replace(",", ""))
        new = v + 1 if v < 10 and v.is_integer() else round(v * 1.3, 1 if "." in raw else 0)
        return s[:n.start] + (f"{new:.1f}" if "." in raw else str(int(new))) + s[n.start + len(raw):]
    if kind == "unit":
        m = re.search(r"(\d+(?:\.\d+)?)\s?%", s)
        if m:
            return s[:m.start()] + m.group(1) + " 个百分点" + s[m.end():]
        m = re.search(r"(?<![\w.])(\d{2,})(?![\d.,%])(?!\s?(?:年|月|日|号|亿|万|千|[A-Za-z]))", s)
        return s[:m.end()] + "%" + s[m.end():] if m else None
    if kind == "currency":
        return next((s.replace(a, b, 1) for a, b in _CUR_SWAP if a in s), None)
    if kind == "casualty_count":
        m = _SERIOUS.search(s)
        if not m:
            return None
        d = int(m.group(1))
        return s[:m.start(1)] + str(d + 2 if d < 50 else d - 2) + s[m.end(1):]
    if kind == "metric":
        return next((s.replace(a, b, 1) for a, b in _METRIC_SWAP if a in s and b not in s), None) if _checked(s) else None
    if kind == "direction":
        return next((s.replace(a, b, 1) for a, b in _DIR_SWAP if a in s), None) if _checked(s) else None
    if kind == "company_in_source":
        if not _checked(s):
            return None
        present = [n for n in _ZH_NAMES if n in s]
        others = [n for n in _ZH_NAMES if n in src and n not in s and all(n not in p and p not in n for p in present)]
        return s.replace(present[0], others[0], 1) if present and others else None
    if kind == "company_not_in_source":
        m = re.search(r"(?<![A-Za-z])([A-Z][a-z]+[A-Za-z0-9]*)(?![A-Za-z])", s)
        if not m:
            return None
        fake = next((f for f in _FAKE_COMPANIES if f.lower() not in src.lower()), None)
        return s[:m.start(1)] + fake + s[m.end(1):] if fake else None
    return None


def _quote_end(q: str) -> str | None:
    orig = re.findall(r"[（(]([A-Za-z][^）)]{8,})[）)]", q)
    if not orig or len(orig[0].split()) < 6:
        return None
    words = orig[0].split()
    cut = max(2, len(words) * 3 // 10)
    return q.replace(orig[0], " ".join(words[:-cut] + ["and", "that", "will", "change", "everything", "forever"][:cut]))


# ---------------------------------------------------------------- run

def fetch_sources(cards: list[tuple[str, Card]], cache: Path, fetch: Callable[[str], str]) -> dict[str, str]:
    have: dict[str, str] = json.loads(cache.read_text()) if cache.exists() else {}
    todo = sorted({c["sources"][0]["url"] for _, c in cards if c.get("sources")} - set(have))

    def one(url: str) -> tuple[str, str]:
        try:
            return url, fetch(url) or ""
        except Exception:  # noqa: BLE001 - an unreachable source is recorded as empty
            return url, ""

    with ThreadPoolExecutor(8) as ex:
        have.update(dict(ex.map(one, todo)))
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(have, ensure_ascii=False))
    return have


def default_fetch(url: str) -> str:
    from ..editorial import extract_text
    text, title = extract_text(url)
    return f"{title}\n{text}" if text else ""


def run(digests: dict[str, Digest], days: list[str], out_dir: Path, seed: int = 7,
        fetch: Callable[[str], str] = default_fetch) -> dict[str, Any]:
    cards = [(day, c) for day in days for c in digests.get(day, {}).get("cards", []) if c.get("sources")]
    texts = fetch_sources(cards, out_dir / "sources.json", fetch)
    rng = random.Random(seed)
    sent = cut = 0
    reasons: Counter[str] = Counter()
    cuts = []
    planted: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    with_text = 0
    for day, c in cards:
        text = texts.get(c["sources"][0]["url"], "")
        if len(text) < 300:
            continue
        with_text += 1
        src = material(c, text)
        mat = Material(src)
        for field, s in card_sentences(c):
            sent += 1
            issues = check_sentence(s, mat)
            if issues:
                cut += 1
                reasons[issues[0].what] += 1
                cuts.append({"day": day, "card": c.get("id"), "field": field, "sentence": s,
                             "why": [f"{i.what}: {i.item}: {i.why}" for i in issues]})
                continue
            for kind in TYPES[:-2]:
                bad = plant(kind, s, src, rng)
                if bad and bad != s:
                    planted[kind][0] += 1
                    planted[kind][1] += bool(check_sentence(bad, mat))
        q, who = c.get("quote") or "", c.get("speaker") or ""
        if q and quote_supported(q, mat) and speaker_supported(who, mat):
            bad_q = _quote_end(q)
            if bad_q:
                planted["quote_end"][0] += 1
                planted["quote_end"][1] += not quote_supported(bad_q, mat)
            first = re.search(r"[A-Z][a-z]+", who)
            if first:
                planted["speaker"][0] += 1
                planted["speaker"][1] += not speaker_supported(who.replace(first.group(0), "Wexford", 1), mat)
    res = {"days": days, "cards": len(cards), "cards_with_source_text": with_text, "sentences": sent,
           "cut": cut, "cut_rate": round(cut / sent, 4) if sent else None, "cut_by": dict(reasons),
           "planted": {k: {"n": v[0], "caught": v[1], "rate": round(v[1] / v[0], 4) if v[0] else None}
                       for k, v in ((k, planted[k]) for k in TYPES)},
           "cuts": cuts}
    total = [sum(planted[k][i] for k in TYPES) for i in (0, 1)]
    res["planted_all"] = {"n": total[0], "caught": total[1], "rate": round(total[1] / total[0], 4) if total[0] else None}
    return res


def report_md(res: dict[str, Any]) -> str:
    lines = [f"# Guards on {len(res['days'])} day(s): {', '.join(res['days'])}", "",
             f"Cards with readable source text: {res['cards_with_source_text']} of {res['cards']}; "
             f"sentences checked: {res['sentences']}.", "",
             f"**Cuts on published cards**: {res['cut']} ({(res['cut_rate'] or 0):.1%}), by first reason: "
             + ", ".join(f"{k} {v}" for k, v in res["cut_by"].items()), "",
             "**Planted errors caught**", "", "| Error planted | Sentences | Caught |", "|---|---|---|"]
    for k in TYPES:
        p = res["planted"][k]
        if p["n"]:
            lines.append(f"| {LABELS[k]} | {p['n']} | {p['rate']:.1%} |")
    a = res["planted_all"]
    if a["n"]:
        lines.append(f"| **all** | {a['n']} | **{a['rate']:.1%}** |")
    lines += ["", "Read `cuts` in guards.json to tell real problems from correct sentences lost."]
    return "\n".join(lines) + "\n"
