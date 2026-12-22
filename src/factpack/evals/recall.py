"""Must-include recall against blind golden-day labels (eval/golden/*.json, format in eval/golden/README.md).

Two passes:
1. keyword: each label's `match` query (AND of OR-groups) against card text — instant, reproducible, can miss
   paraphrases or over-match broad terms;
2. adjudicated: a judge decides, per label, which card (if any) covers it, from a self-contained task file
   (`prepare_adjudication`); `score(..., adjudicated=...)` then uses those decisions.

A hit on day D counts toward recall. A hit only on D-1 / D+1 is a boundary hit (the story broke near the window
edge and was carried the day before or after) and is reported separately, never silently merged.
"""
from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from ..sections import catalogue
from .data import Card, Digest, card_text

OFFSETS = (0, -1, 1)


SECTIONS = set(catalogue())


def validate_label(d: dict[str, Any]) -> list[str]:
    """Problems that would make recall numbers meaningless; empty list = OK."""
    errs = []
    if not d.get("day") or not d.get("events"):
        return ["missing day or events"]
    ids = [e.get("id") for e in d["events"]]
    if len(set(ids)) != len(ids):
        errs.append("duplicate event ids")
    for e in d["events"]:
        where = f"{d['day']}/{e.get('id')}"
        if e.get("tier") not in ("must", "should"):
            errs.append(f"{where}: tier must be must|should")
        if e.get("section") not in SECTIONS:
            errs.append(f"{where}: unknown section {e.get('section')!r}")
        m = e.get("match")
        if not (isinstance(m, list) and m and all(isinstance(g, list) and g and all(isinstance(x, str) and x.strip() for x in g) for g in m)):
            errs.append(f"{where}: match must be a non-empty list of non-empty string lists")
        elif len(m) < 2:
            errs.append(f"{where}: match has a single group (too broad)")
        if not e.get("evidence"):
            errs.append(f"{where}: no evidence URL")
    return errs


def load_labels(golden_dir: Path, strict: bool = True) -> dict[str, dict[str, Any]]:
    out = {}
    for f in sorted(Path(golden_dir).glob("????-??-??.json")):
        d = json.loads(f.read_text())
        errs = validate_label(d)
        if errs and strict:
            raise ValueError(f"{f.name}: " + "; ".join(errs[:5]))
        out[d["day"]] = d
    return out


def query_matches(match: list[list[str]], text: str) -> bool:
    t = text.lower()
    return bool(match) and all(any(alt.lower() in t for alt in group if alt) for group in match)


def _shift(day: str, k: int) -> str:
    return (date.fromisoformat(day) + timedelta(days=k)).isoformat()


def keyword_match(label: dict[str, Any], digests: dict[str, Digest], context: dict[str, Digest] | None = None
                  ) -> dict[str, dict[str, Any]]:
    """{event_id: {"day": hit day or None, "offset": 0/-1/1/None, "cards": [ids on that day]}}.
    Day D comes from `digests`; D±1 from `digests` if present, else from `context`."""
    context = context or {}
    out = {}
    for ev in label["events"]:
        res = {"day": None, "offset": None, "cards": []}
        for k in OFFSETS:
            d = _shift(label["day"], k)
            dg = digests.get(d) if k == 0 else (digests.get(d) or context.get(d))
            if not dg:
                continue
            hits = [c["id"] for c in dg.get("cards", []) if query_matches(ev.get("match") or [], card_text(c))]
            if hits:
                res = {"day": d, "offset": k, "cards": hits}
                break
        out[ev["id"]] = res
    return out


def score(labels: dict[str, dict[str, Any]], digests: dict[str, Digest], context: dict[str, Digest] | None = None,
          adjudicated: dict[str, dict[str, Any]] | None = None) -> dict[str, Any]:
    """Recall per tier and section. `adjudicated` = {day: {event_id: {"day": str|None, "card": str|None}}}
    overrides the keyword result for every event it covers."""
    rows = []
    for day, label in sorted(labels.items()):
        if day not in digests:
            continue
        kw = keyword_match(label, digests, context)
        adj = (adjudicated or {}).get(day, {})
        for ev in label["events"]:
            k = kw[ev["id"]]
            if ev["id"] in adj:
                a = adj[ev["id"]]
                hit_day = a.get("day") if a.get("card") else None
                offset = (date.fromisoformat(hit_day) - date.fromisoformat(day)).days if hit_day else None
                src = "adjudicated"
            else:
                hit_day, offset, src = k["day"], k["offset"], "keyword"
            rows.append({"day": day, "event": ev["id"], "tier": ev["tier"], "section": ev["section"],
                         "summary_zh": ev.get("summary_zh") or ev.get("summary_en"), "offset": offset,
                         "keyword_offset": k["offset"], "source": src})

    def rate(sel: list[dict[str, Any]]) -> dict[str, Any]:
        n = len(sel)
        on_day = sum(r["offset"] == 0 for r in sel)
        boundary = sum(r["offset"] in (-1, 1) for r in sel)
        return {"n": n, "recall": round(on_day / n, 3) if n else None,
                "recall_incl_boundary": round((on_day + boundary) / n, 3) if n else None, "boundary_hits": boundary}

    summary: dict[str, Any] = {"labels_days": sorted({r["day"] for r in rows}), "source": (
        "adjudicated" if adjudicated else "keyword")}
    for tier in ("must", "should"):
        sel = [r for r in rows if r["tier"] == tier]
        summary[tier] = rate(sel)
        summary[f"{tier}_by_section"] = {s: rate([r for r in sel if r["section"] == s])
                                        for s in sorted({r["section"] for r in sel})}
    summary["per_day"] = {d: {t: rate([r for r in rows if r["day"] == d and r["tier"] == t]) for t in ("must", "should")}
                          for d in summary["labels_days"]}
    if adjudicated:
        both = [r for r in rows if r["source"] == "adjudicated"]
        agree = sum((r["offset"] is None) == (r["keyword_offset"] is None) for r in both)
        summary["keyword_vs_adjudicated_agreement"] = round(agree / len(both), 3) if both else None
    summary["misses"] = [{k: r[k] for k in ("day", "event", "tier", "section", "summary_zh")}
                         for r in rows if r["offset"] is None]
    return summary


def _brief(c: Card) -> dict[str, Any]:
    return {"id": c["id"], "section": c.get("section"), "title_zh": c.get("title_zh"), "title": c.get("title"),
            "lede": c.get("lede", "")}


ADJ_INSTRUCTIONS = """# 召回判定任务

每个 `day-*.json` 给出一天的"应收录事件"（来自盲标）和当天及前后一天早报的全部卡片标题。
对每个事件，判断哪一张卡片报道的是**同一件事**（同一事件或它在窗口内的直接进展；只是同一公司的另一件事不算）。

把结果写到同目录的 `adjudicated.json`（所有天合在一个文件）：

```json
{"2026-11-26": {"e01": {"day": "2026-11-26", "card": "c0123", "note": "≤20字理由"},
                "e02": {"day": null, "card": null, "note": "未报道"}}}
```

规则：优先选事件当天（D）的卡片；只有 D 没有时才在 D-1 / D+1 里找。`auto` 字段是关键词匹配的结果，仅供参考，可能错。
"""


def prepare_adjudication(labels: dict[str, dict[str, Any]], digests: dict[str, Digest], out_dir: Path,
                         context: dict[str, Digest] | None = None) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "INSTRUCTIONS.md").write_text(ADJ_INSTRUCTIONS)
    paths = []
    for day, label in sorted(labels.items()):
        if day not in digests:
            continue
        kw = keyword_match(label, digests, context)
        cards = {}
        for k in OFFSETS:
            d = _shift(day, k)
            dg = digests.get(d) if k == 0 else (digests.get(d) or (context or {}).get(d))
            if dg:
                cards[d] = [_brief(c) for c in dg.get("cards", [])]
        task = {"day": day, "events": [{"id": e["id"], "tier": e["tier"], "section": e["section"],
                                        "summary_en": e.get("summary_en"), "summary_zh": e.get("summary_zh"),
                                        "auto": kw[e["id"]]} for e in label["events"]],
                "cards": cards}
        p = out_dir / f"day-{day}.json"
        p.write_text(json.dumps(task, ensure_ascii=False, indent=1))
        paths.append(p)
    return paths
