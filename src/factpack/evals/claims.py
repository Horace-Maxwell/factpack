"""Sentence-level claim audit: are the cards' statements supported by their own sources?

prepare(): samples cards (stratified by section, seeded), splits them into sentences, fetches the text of up to
three of each card's sources, and writes self-contained batch files plus INSTRUCTIONS.md.
score():   reads the judge's results/<batch>.json next to them and reports the unsupported rate.

The judge sees today's version of each article, not the exact excerpt the card writer saw (≤2,500 chars of the
lead plus feed summaries), so "unsupported" is an upper bound on hallucination and a lower bound on grounding.
Paywalled or unreachable sources are recorded as such and excluded from the rates, not counted as failures.
"""
from __future__ import annotations

import json
import random
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Callable

from .data import Card, Digest, sentences

FACT_FIELDS = ("title_zh", "body", "context", "next")   # statements of fact
JUDGMENT_FIELDS = ("lede", "why")                        # editorial judgment; checked only for embedded facts
LABELS = ("SUPPORTED", "PARTIAL", "UNSUPPORTED", "CONTRADICTED", "OPINION", "NO_SOURCE")
MIN_SOURCE_CHARS = 300
BATCH = 16

INSTRUCTIONS = """# 卡片事实核查任务

每个 `tasks/batch-*.json` 有若干张早报卡片。每张卡片给出逐句拆开的陈述（`sentences`）和它引用的来源原文（`sources`，
今天重新抓取的正文，可能比当时写稿时多或少）。请逐句判断该句是否被**这些来源**支持，不要用你自己的知识补充。

标签（只用这六个）：
- SUPPORTED：来源明确说了，或可直接推出（翻译、改写、合理概括都算）。
- PARTIAL：主干对，但某个细节（数字、日期、主体、归属、限定词）与来源不符或来源里没有。
- UNSUPPORTED：来源里找不到依据（可能是真的，但材料里没有）。
- CONTRADICTED：来源说的与之相反或数字不同。
- OPINION：纯判断/评论，没有可核查的事实（`kind` 为 judgment 的句子多半是这个；若其中夹带具体事实，按事实判）。
- NO_SOURCE：这张卡的来源原文缺失、是付费墙/导航页、或与卡片无关，无法判断。

把结果写到 `results/<同名>.json`：

```json
{"sentences": {"<sid>": {"label": "SUPPORTED", "evidence": "来源中的原句片段（≤40字，原文语言）", "note": "≤20字，非 SUPPORTED 时说明哪里不对"}}}
```

每个 sid 都要有结果。数字、百分比、金额、日期、人名、公司名、"首次/最大"这类断言要严格核对。
"""


def sample_cards(digests: dict[str, Digest], days: list[str], per_day: int, seed: int) -> list[tuple[str, Card]]:
    """Per day: one from each section (if present), the rest AI spread over distinct subsections, or any section."""
    out = []
    for day in days:
        d = digests.get(day)
        if not d:
            continue
        rng = random.Random(f"{seed}:{day}")
        cards = [c for c in d.get("cards", []) if c.get("quality") != "triage_only"]
        picked: list[Card] = []
        for sec in dict.fromkeys(["global", "finance", "tech", *(c.get("section") for c in cards if c.get("section") != "ai")]):
            pool = [c for c in cards if c.get("section") == sec]
            if pool and len(picked) < per_day:
                picked.append(rng.choice(pool))
        ai = [c for c in cards if c.get("section") == "ai"] or [c for c in cards if c not in picked]
        rng.shuffle(ai)
        first, rest, subs = [], [], set()
        for c in ai:  # one card per AI subsection first, then the rest
            (rest if c.get("subsection") in subs else first).append(c)
            subs.add(c.get("subsection"))
        picked += (first + rest)[: max(0, per_day - len(picked))]
        out += [(day, c) for c in picked]
    return out


def card_sentences(c: Card) -> list[dict[str, str]]:
    out = []
    for field in FACT_FIELDS + JUDGMENT_FIELDS:
        parts = [str(c.get(field) or "").strip()] if field == "title_zh" else sentences(str(c.get(field) or ""))
        for i, s in enumerate(p for p in parts if p):
            out.append({"sid": f"{c['id']}.{field}.{i}", "field": field,
                        "kind": "fact" if field in FACT_FIELDS else "judgment", "text": s})
    return out


def default_fetch(url: str) -> str:
    from ..articles import extract_text
    return extract_text(url)[0]


def prepare(digests: dict[str, Digest], days: list[str], out_dir: Path, per_day: int = 8, seed: int = 7,
            max_sources: int = 6, fetch: Callable[[str], str] = default_fetch) -> dict[str, Any]:
    picked = sample_cards(digests, days, per_day, seed)
    urls = sorted({s["url"] for _, c in picked for s in (c.get("sources") or [])[:max_sources] if s.get("url")})
    with ThreadPoolExecutor(10) as ex:
        texts = dict(zip(urls, ex.map(lambda u: (fetch(u) or "")[:5000], urls)))
    tasks = []
    for day, c in picked:
        srcs = [{"name": s.get("name"), "url": s["url"], "text": texts.get(s["url"], "")}
                for s in (c.get("sources") or [])[:max_sources] if s.get("url")]
        tasks.append({"day": day, "card_id": c["id"], "section": c.get("section"), "subsection": c.get("subsection"),
                      "has_source_text": any(len(s["text"]) >= MIN_SOURCE_CHARS for s in srcs),
                      "sentences": [{**s, "sid": f"{day}:{s['sid']}"} for s in card_sentences(c)], "sources": srcs})
    (out_dir / "tasks").mkdir(parents=True, exist_ok=True)
    (out_dir / "results").mkdir(exist_ok=True)
    (out_dir / "INSTRUCTIONS.md").write_text(INSTRUCTIONS)
    batches = [tasks[i : i + BATCH] for i in range(0, len(tasks), BATCH)]
    for n, b in enumerate(batches, 1):
        (out_dir / "tasks" / f"batch-{n:02d}.json").write_text(json.dumps({"cards": b}, ensure_ascii=False, indent=1))
    manifest = {"days": days, "per_day": per_day, "seed": seed, "cards": len(tasks), "batches": len(batches),
                "cards_with_source_text": sum(t["has_source_text"] for t in tasks),
                "sentences": sum(len(t["sentences"]) for t in tasks)}
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=1))
    return manifest


RECHECK = "recheck.json"


def prepare_recheck(out_dir: Path, digests: dict[str, Digest], max_sources: int = 6,
                    fetch: Callable[[str], str] = default_fetch) -> dict[str, Any]:
    """Second look for sentences judged PARTIAL/UNSUPPORTED/CONTRADICTED on cards that cite more sources than the
    judge saw: writes tasks/recheck.json with those sentences and up to `max_sources` sources. Its result file
    (results/recheck.json) overrides the first judgment for those sids in score()."""
    flagged: dict[tuple[str, str], list[dict[str, Any]]] = {}
    shown: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for tf in sorted((out_dir / "tasks").glob("batch-*.json")):
        rf = out_dir / "results" / tf.name
        res = json.loads(rf.read_text()).get("sentences", {}) if rf.exists() else {}
        for card in json.loads(tf.read_text())["cards"]:
            key = (card["day"], card["card_id"])
            shown[key] = card["sources"]
            for s in card["sentences"]:
                if s["kind"] == "fact" and str(res.get(s["sid"], {}).get("label", "")).upper() in ("PARTIAL", "UNSUPPORTED", "CONTRADICTED"):
                    flagged.setdefault(key, []).append(s)
    cards = []
    for (day, cid), sents in flagged.items():
        c = next((x for x in digests.get(day, {}).get("cards", []) if x["id"] == cid), None)
        extra = [x for x in (c or {}).get("sources", [])[:max_sources] if x.get("url") and x["url"] not in {y["url"] for y in shown[(day, cid)]}]
        if not extra:
            continue
        srcs = shown[(day, cid)] + [{"name": x.get("name"), "url": x["url"], "text": (fetch(x["url"]) or "")[:5000]} for x in extra]
        cards.append({"day": day, "card_id": cid, "section": c.get("section"), "subsection": c.get("subsection"),
                      "has_source_text": True, "sentences": sents, "sources": srcs})
    if cards:
        (out_dir / "tasks" / RECHECK).write_text(json.dumps({"cards": cards}, ensure_ascii=False, indent=1))
    return {"recheck_cards": len(cards), "recheck_sentences": sum(len(c["sentences"]) for c in cards)}


def score(out_dir: Path) -> dict[str, Any]:
    rows = []
    missing = 0
    rc = out_dir / "results" / RECHECK
    overrides = json.loads(rc.read_text()).get("sentences", {}) if rc.exists() else {}
    for tf in sorted((out_dir / "tasks").glob("batch-*.json")):
        rf = out_dir / "results" / tf.name
        res = json.loads(rf.read_text()).get("sentences", {}) if rf.exists() else {}
        res = {**res, **{k: v for k, v in overrides.items() if k in res}}
        for card in json.loads(tf.read_text())["cards"]:
            for s in card["sentences"]:
                r = res.get(s["sid"])
                if r is None:
                    missing += 1
                    continue
                label = str(r.get("label", "")).upper()
                if label not in LABELS:
                    missing += 1
                    continue
                if not card["has_source_text"]:
                    label = "NO_SOURCE"
                rows.append({**s, "label": label, "section": card["section"], "day": card["day"],
                             "card_id": card["card_id"], "note": r.get("note", ""), "evidence": r.get("evidence", "")})
    checkable = [r for r in rows if r["label"] not in ("NO_SOURCE", "OPINION")]
    facts = [r for r in checkable if r["kind"] == "fact"]
    bad = ("UNSUPPORTED", "CONTRADICTED")

    def dist(sel: list[dict[str, Any]]) -> dict[str, Any]:
        c = Counter(r["label"] for r in sel)
        n = len(sel)
        return {"n": n, **{k.lower(): c.get(k, 0) for k in LABELS[:4]},
                "unsupported_rate": round(sum(c[k] for k in bad) / n, 3) if n else None,
                "not_fully_supported_rate": round(sum(c[k] for k in (*bad, "PARTIAL")) / n, 3) if n else None}

    cards = {(r["day"], r["card_id"]) for r in rows}
    cards_bad = {(r["day"], r["card_id"]) for r in facts if r["label"] in bad}
    cards_checked = {(r["day"], r["card_id"]) for r in facts}
    return {
        "sentences_judged": len(rows), "sentences_missing_judgment": missing, "cards": len(cards),
        "rechecked_sentences": len(overrides),
        "cards_without_source_text": len({(r["day"], r["card_id"]) for r in rows if r["label"] == "NO_SOURCE"}),
        "fact_sentences": dist(facts),
        "by_field": {f: dist([r for r in facts if r["field"] == f]) for f in FACT_FIELDS},
        "by_section": {s: dist([r for r in facts if r["section"] == s]) for s in sorted({r["section"] for r in facts})},
        "judgment_sentences_with_bad_facts": sum(r["kind"] == "judgment" and r["label"] in bad for r in checkable),
        "cards_with_unsupported_fact_share": round(len(cards_bad) / len(cards_checked), 3) if cards_checked else None,
        "examples": [{k: r[k] for k in ("day", "card_id", "field", "label", "text", "note")}
                     for r in facts if r["label"] in bad][:25],
    }
