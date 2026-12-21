"""Deterministic digest metrics: no network, no LLM. Same inputs → same numbers.

Every metric is computed per day from digest.json (plus the previous days for repeat detection) and then
aggregated. The definitions are the contract for comparing pipeline versions, so change them only together with
a note in eval/README.md.
"""
from __future__ import annotations

import math
import re
import statistics as st
from collections import Counter
from datetime import date, datetime, timedelta
from typing import Any

from ..text import bigrams, jaccard
from .data import Card, Digest, lead_source

REPEAT_SIM = 0.5          # title_zh char-bigram Jaccard at which two cards count as the same story
REPEAT_LOOKBACK_DAYS = 3  # matches the engine's window.recent_days_for_dedup
SEND_AT = "09:00"

# Card field limits from prompts/card.md, in "字": CJK = 1, other characters = 0.5 (the usual Chinese count)
LIMITS = {"title_zh": 30, "lede": 50, "body": 120, "why": 60, "context": 50, "next": 40}
BANNED = ("值得关注", "具有重要意义", "或将影响", "引发热议", "有直接参考价值", "引发关注", "意义深远", "重磅", "震惊")
RESIDUE = ("http://", "https://", "跳到主要内容", "首先出现在", "npm install", "点击查看", "Read more")
AI_TERMS = ("代币", "特工")  # token / agent mistranslations; only counted in the AI section (代币 is fine in crypto)
CJK = re.compile(r"[㐀-鿿豈-﫿]")

DEFAULT_QUOTAS = {"ai": 44, "global": 10, "finance": 5, "tech": 5}


def zh_len(s: str) -> float:
    s = "".join((s or "").split())  # spaces are not counted (0.5.0 puts one between Chinese and Latin text)
    n_cjk = len(CJK.findall(s))
    return n_cjk + (len(s) - n_cjk) / 2


def _parse_time(s: str | None) -> datetime | None:
    try:
        return datetime.fromisoformat(s) if s else None
    except ValueError:
        return None


def _style(c: Card) -> Counter:
    v: Counter = Counter()
    for k, lim in LIMITS.items():
        if zh_len(str(c.get(k) or "")) > lim:
            v[f"over_length.{k}"] += 1
    text = " ".join(str(c.get(k) or "") for k in ("title_zh", "lede", "body", "why", "context", "next"))
    for w in BANNED:
        if w in text:
            v["banned_phrase"] += 1
    for w in RESIDUE:
        if w in text:
            v["page_residue"] += 1
    if c.get("section") == "ai":
        for w in AI_TERMS:
            if w in text:
                v["term_error"] += 1
    return v


def day_metrics(d: Digest, history: list[Digest], quotas: dict[str, int] | None = None,
                n_subsections: int | None = None) -> dict[str, Any]:
    """Metrics for one digest. `history` = earlier digests (any order); only the last REPEAT_LOOKBACK_DAYS
    calendar days before d['date'] are used."""
    quotas = quotas or DEFAULT_QUOTAS
    cards: list[Card] = d.get("cards") or []
    n = len(cards)
    meta = d.get("meta") or {}
    day = date.fromisoformat(d["date"])
    m: dict[str, Any] = {"date": d["date"], "cards": n}

    # volume and layout
    by_sec = Counter(c.get("section") for c in cards)
    m["by_section"] = dict(by_sec)
    m["quota_fill"] = {s: round(by_sec.get(s, 0) / q, 3) for s, q in quotas.items() if q}
    subs = {c.get("subsection") for c in cards if c.get("section") == "ai" and c.get("subsection")}
    m["ai_subsections_covered"] = len(subs)
    if n_subsections:
        m["ai_subsection_coverage"] = round(len(subs) / n_subsections, 3)

    # evidence strength
    nd = [int(c.get("n_domains") or len(c.get("sources") or []) or 1) for c in cards]
    m["single_source_share"] = round(sum(x == 1 for x in nd) / n, 3) if n else 0.0
    m["mean_domains"] = round(st.mean(nd), 2) if nd else 0.0
    conf = Counter(c.get("confidence") or "?" for c in cards)
    m["confidence"] = {k: conf.get(k, 0) for k in ("H", "M", "L")}
    m["low_confidence_share"] = round(conf.get("L", 0) / n, 3) if n else 0.0

    # grounding guard activity (sentences the engine removed because their numbers were not in the material)
    dropped = [len(c.get("dropped_facts") or []) for c in cards]
    m["cards_with_dropped_facts"] = sum(x > 0 for x in dropped)
    m["dropped_sentences"] = sum(dropped)
    m["triage_only_cards"] = sum(c.get("quality") == "triage_only" for c in cards)

    # repeats: across days (story already delivered recently) and within the day
    start = day - timedelta(days=REPEAT_LOOKBACK_DAYS)
    prev = [c for h in history if start <= date.fromisoformat(h["date"]) < day for c in h.get("cards") or []]
    prev_b = [bigrams(c.get("title_zh") or "") for c in prev]
    rep_l = rep_u = 0
    examples = []
    for c in cards:
        b = bigrams(c.get("title_zh") or "")
        best = max((jaccard(b, pb) for pb in prev_b), default=0.0)
        if best >= REPEAT_SIM:
            if c.get("followup"):
                rep_l += 1
            else:
                rep_u += 1
                examples.append(c.get("title_zh"))
    m["repeats_labelled_followup"] = rep_l
    m["repeats_unlabelled"] = rep_u
    m["repeat_examples"] = examples[:5]
    cb = [bigrams(c.get("title_zh") or "") for c in cards]
    m["within_day_dup_pairs"] = sum(jaccard(cb[i], cb[j]) >= REPEAT_SIM for i in range(n) for j in range(i + 1, n))

    # source mix
    leads = Counter(lead_source(c).get("name", "?") for c in cards)
    m["distinct_lead_sources"] = len(leads)
    m["top_lead_source_share"] = round(leads.most_common(1)[0][1] / n, 3) if n else 0.0
    m["lead_source_hhi"] = round(sum((v / n) ** 2 for v in leads.values()), 4) if n else 0.0
    m["google_news_links"] = sum("news.google.com" in str(lead_source(c).get("url", "")) for c in cards)

    # freshness and timeliness
    gen = _parse_time(meta.get("generated_at"))
    ages = sorted((gen - p).total_seconds() / 3600 for c in cards
                  if gen and (p := _parse_time(c.get("published"))) and p.tzinfo)
    m["age_h_median"] = round(st.median(ages), 1) if ages else None
    m["age_h_p90"] = round(ages[min(len(ages) - 1, int(len(ages) * 0.9))], 1) if ages else None
    if gen:
        hh, mm = map(int, SEND_AT.split(":"))
        m["generated_local"] = gen.strftime("%H:%M")
        m["late"] = gen.date().isoformat() != d["date"] or (gen.hour, gen.minute) > (hh, mm)

    # writing rules from the prompts
    style: Counter = Counter()
    for c in cards:
        style += _style(c)
    m["style_violations"] = dict(style)
    m["style_violations_per_card"] = round(sum(style.values()) / n, 3) if n else 0.0

    # cover / wrap completeness
    wrap = d.get("wrap") or {}
    m["tldr_items"] = len(d.get("guide") or [])
    m["calendar_items"] = len(wrap.get("calendar") or [])
    m["numbers_items"] = len(wrap.get("numbers") or [])
    m["has_take"] = bool(wrap.get("take"))

    # cost and runtime
    llm = meta.get("llm") or {}
    m["llm_calls"] = llm.get("calls")
    m["llm_failed"] = llm.get("failed")
    m["prompt_tokens"] = llm.get("prompt_tokens")
    m["completion_tokens"] = llm.get("completion_tokens")
    timings = meta.get("timings_s") or {}
    m["runtime_s"] = round(sum(timings.values()), 1) if timings else None
    m["editor_fallback"] = bool(meta.get("editor_fallback"))
    if meta.get("sources_total"):
        m["source_success"] = round((meta.get("sources_ok") or 0) / meta["sources_total"], 3)
    return m


def evaluate(digests: dict[str, Digest], days: list[str] | None = None, quotas: dict[str, int] | None = None,
             n_subsections: int | None = None) -> dict[str, Any]:
    """Per-day metrics for `days` (default: all) using every loaded digest as history, plus an aggregate."""
    ordered = sorted(digests)
    days = [x for x in (days or ordered) if x in digests]
    per_day = [day_metrics(digests[x], [digests[h] for h in ordered if h < x], quotas, n_subsections) for x in days]
    return {"days": per_day, "summary": summarize(per_day)}


def _mean(xs: list[float]) -> float | None:
    xs = [x for x in xs if x is not None and not (isinstance(x, float) and math.isnan(x))]
    return round(st.mean(xs), 3) if xs else None


def _int(x: float | None) -> int | None:
    return None if x is None else int(round(x))


def summarize(per_day: list[dict[str, Any]]) -> dict[str, Any]:
    if not per_day:
        return {}
    total_cards = sum(m["cards"] for m in per_day)
    style: Counter = Counter()
    for m in per_day:
        style.update(m["style_violations"])
    return {
        "days": len(per_day),
        "first_day": per_day[0]["date"], "last_day": per_day[-1]["date"],
        "cards_total": total_cards,
        "cards_per_day": _mean([m["cards"] for m in per_day]),
        "late_days": sum(bool(m.get("late")) for m in per_day),
        "single_source_share": round(sum(m["single_source_share"] * m["cards"] for m in per_day) / total_cards, 3),
        "low_confidence_share": round(sum(m["low_confidence_share"] * m["cards"] for m in per_day) / total_cards, 3),
        "mean_domains": _mean([m["mean_domains"] for m in per_day]),
        "dropped_sentences_per_100_cards": round(100 * sum(m["dropped_sentences"] for m in per_day) / total_cards, 2),
        "cards_with_dropped_facts_share": round(sum(m["cards_with_dropped_facts"] for m in per_day) / total_cards, 3),
        "repeats_unlabelled_per_day": _mean([m["repeats_unlabelled"] for m in per_day]),
        "repeats_labelled_followup_per_day": _mean([m["repeats_labelled_followup"] for m in per_day]),
        "within_day_dup_pairs_per_day": _mean([m["within_day_dup_pairs"] for m in per_day]),
        "distinct_lead_sources_per_day": _mean([m["distinct_lead_sources"] for m in per_day]),
        "lead_source_hhi": _mean([m["lead_source_hhi"] for m in per_day]),
        "google_news_links": sum(m["google_news_links"] for m in per_day),
        "ai_subsections_covered_per_day": _mean([m["ai_subsections_covered"] for m in per_day]),
        "ai_quota_fill": _mean([m["quota_fill"].get("ai") for m in per_day]),
        "age_h_median": _mean([m["age_h_median"] for m in per_day]),
        "style_violations_per_card": round(sum(style.values()) / total_cards, 3),
        "style_violations": dict(style.most_common()),
        "tldr_complete_share": round(sum(m["tldr_items"] == 5 for m in per_day) / len(per_day), 3),
        "prompt_tokens_per_day": _int(_mean([m["prompt_tokens"] for m in per_day])),
        "completion_tokens_per_day": _int(_mean([m["completion_tokens"] for m in per_day])),
        "runtime_s_per_day": round(_mean([m["runtime_s"] for m in per_day]) or 0, 1),
        "llm_failed_calls": sum(m["llm_failed"] or 0 for m in per_day),
        "editor_fallback_days": sum(m["editor_fallback"] for m in per_day),
        "source_success": _mean([m.get("source_success") for m in per_day]),
    }
