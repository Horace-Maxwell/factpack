"""Writing: the model writes the cards and the cover, and the guards cut what the sources do not support."""
from __future__ import annotations

import json
import re
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from .config import Settings
from .editorial import Plan
from .grounding import (SENT_SPLIT, Material, check_names, check_sentence, evidence, numbers, numbers_supported, quote_supported,
                        speaker_supported)
from .interests import Interests
from .llm import LLM, LLMError, LLMFatal
from .process import Cluster
from .prompts import (cap, card_brief, is_original, leads_with_ai, length_factor, prompt, reader, reply_rows, split_retry, system_prompt,
                      wrap_brief)
from .text import clean_llm_text
from .verify import verify_cards

JUDGMENT_FIELDS = ("lede", "why")  # the editor's reading of the news; checked for numbers and names, not for causes


def grounded(card: dict[str, Any], material: str) -> dict[str, Any]:
    """Drop every sentence the source material does not support (see grounding.py: numbers by value, kind, currency
    and what they describe; names; quotes word for word; the speaker)."""
    mat = Material(material)

    def why_not(sentence: str, facts: bool = True) -> str:
        """"" when the sources support the sentence, else the first problem as "kind: item" ("name: Acme")."""
        issues = check_sentence(sentence, mat, facts=facts)
        return f"{issues[0].what}: {issues[0].item}" if issues else ""

    dropped: list[str] = []
    reasons: list[str] = []  # one per dropped sentence, same order

    def keep(parts: list[str], facts: bool = True) -> list[bool]:
        out = []
        for x in parts:
            w = why_not(x, facts) if isinstance(x, str) else ""
            if w:
                dropped.append(x)
                reasons.append(w)
            out.append(not w)
        return out

    for key in ("lede", "body", "why", "context", "next"):
        parts = [x for x in SENT_SPLIT.split(card.get(key) or "") if x.strip()]
        kept = keep(parts, facts=key not in JUDGMENT_FIELDS)
        card[key] = "".join(x for x, k in zip(parts, kept) if k).strip()
        if kept and not kept[0]:
            card[key] = _opening(card[key])
    persp = card.get("perspectives") or []
    if isinstance(persp, list):
        card["perspectives"] = [x for x, k in zip(persp, keep(persp)) if k]
    for key in ("breaking", "upgrade"):
        if card.get(key) and not keep([card[key]])[0]:
            card[key] = ""
    if card.get("title_zh") and why_not(card["title_zh"]):
        card["_dropped_title"] = card["title_zh"]
        card["title_zh"] = ""  # build_digest falls back to the triage title, which comes from the source headline
    card["_dropped_facts"] = dropped
    card["_drop_reasons"] = reasons
    # quotes must be traceable word for word, and the named speaker must be in the source
    q, who = card.get("quote") or "", card.get("speaker") or ""
    if q and not (quote_supported(q, mat) and speaker_supported(who, mat)):
        card["_dropped_quote"] = q
        card["quote"] = ""
        card["speaker"] = ""
    card["_evidence"] = card_evidence(card, mat)
    return card


_CARRY_ON = re.compile(r"(?:Separately|Meanwhile|However|Additionally|Moreover|Furthermore|In addition|Also|But|And|Still),?\s+|"
                       r"(?:此外|另外|同时|与此同时|不过|然而|而且|但是|但)[，,]?\s*")


def _opening(text: str) -> str:
    """A text whose first sentence was cut starts with the next one: without the "Separately," that led on from it."""
    m = _CARRY_ON.match(text)
    rest = text[m.end():] if m else ""
    return rest[:1].upper() + rest[1:] if rest else text


EVIDENCE_FIELDS = ("title_zh", "body", "context", "next")  # statements of fact; why and lede are the editor's reading


def card_evidence(card: dict[str, Any], mat: Material) -> list[dict[str, str]]:
    """For each fact sentence left on the card, the source sentence that supports it (shown to readers as receipts)."""
    out = []
    parts: list[str] = []
    for key in EVIDENCE_FIELDS:
        v = card.get(key) or ""
        parts += [v] if key == "title_zh" else [x.strip() for x in SENT_SPLIT.split(v) if x.strip()]
    parts += [p for p in card.get("perspectives") or [] if isinstance(p, str)]
    if card.get("quote"):
        parts.append(card["quote"])
    for sentence in parts:
        ev = evidence(sentence, mat)
        if ev:
            out.append({"sentence": sentence, "source": ev.text})
    return out


# Every model-written field is plain text: no links, markup, mentions or code, and a hard length cap.
CARD_LIMITS = {"title_zh": 60, "lede": 120, "body": 400, "why": 160, "context": 140, "next": 120, "quote": 300,
               "speaker": 60, "breaking": 20, "upgrade": 100}


def _persp_text(p: object) -> str:
    """Perspectives are one sentence each; a model that returns {"source": …, "view": …} gets "source：view"."""
    if isinstance(p, dict):
        src, view = str(p.get("source") or "").strip(), str(p.get("view") or p.get("text") or "").strip()
        return f"{src}：{view}" if src and view else view or src
    return str(p)


def sanitize_card(card: dict[str, Any], k: float = 1.0) -> dict[str, Any]:
    """Plain text with hard length caps; `k` scales the caps (2.2 for English output)."""
    for key, lim in CARD_LIMITS.items():
        if key in card:
            card[key] = clean_llm_text(card.get(key), int(lim * k))
    persp = card.get("perspectives") or []
    card["perspectives"] = [clean_llm_text(_persp_text(p), int(150 * k)) for p in persp if p][:4] if isinstance(persp, list) else []
    return card


def _material(c: Cluster, text: str, previous: str) -> tuple[str, str]:
    """(prompt material as a JSON object, source-only text used for grounding)."""
    L = c.lead
    sources = sorted({f"{i.source_name}: {i.title}" for i in c.items})[:5]
    body = text[: 6000 if c.subsection == "people" else 2500]
    obj = {"id": c.id, "section": f"{c.section}/{c.subsection or ''}", "title": L.title, "sources": sources,
           "date": c.published.strftime("%Y-%m-%d"), "summary": L.summary, "text": body, "previous": previous}
    grounding = "\n".join([L.title, *sources, L.summary or "", body, obj["date"]])
    return json.dumps(obj, ensure_ascii=False), grounding


def write_cards(settings: Settings, llm: LLM, clusters: list[Cluster], texts: dict[str, str], followups: dict[str, str],
                who: Interests | None = None) -> dict[str, dict[str, Any]]:
    mats: dict[str, tuple[str, str]] = {c.id: _material(c, texts.get(c.id, ""), followups.get(c.id, "")) for c in clusters}
    size = settings["llm"]["card_batch"]
    batches = [clusters[i : i + size] for i in range(0, len(clusters), size)]
    brief = {} if is_original(settings) else {"reader": reader(settings, who), **card_brief(settings)}

    def run_one(batch: list[Cluster]) -> list[dict[str, Any]]:
        p = prompt(settings, "card", n=str(len(batch)), **brief, items="\n".join(mats[c.id][0] for c in batch))
        return reply_rows(llm.json("card", system_prompt(settings), p, max_tokens=6000), "cards")

    with ThreadPoolExecutor(settings["llm"]["workers"]) as ex:  # LLMFatal propagates: no edition of empty cards
        cards = [c for cs in ex.map(lambda b: split_retry(run_one, b, "card"), batches) for c in cs]
    out = {}
    for card in cards:
        cid = str(card.get("id"))
        if "headline" in card:  # what the English prompt calls it
            card["title_zh"] = card.pop("headline")
        if cid in mats:
            out[cid] = grounded(sanitize_card(card, length_factor(settings)), mats[cid][1])
    # optional second pass: a model re-checks the sentences the rules cannot judge (verify.mode: llm)
    counts = verify_cards(settings, llm, out, {cid: Material(mats[cid][1]) for cid in out}, system_prompt(settings))
    if counts:
        llm.stats.add(**{f"verify_{k}": v for k, v in counts.items()})
    return out


def wrap(settings: Settings, llm: LLM, plan: Plan, cards: dict[str, dict[str, Any]], by_id: dict[str, Cluster],
         who: Interests | None = None) -> Plan:
    """Written after the stories: 今日一句话, 一分钟版 (tldr), 今日判断, 接下来 (calendar), 今日数字."""
    ids = plan.ordered_ids()
    rows = "\n".join(json.dumps({"id": i, "section": by_id[i].section, "subsection": by_id[i].subsection,
                                 "title": cards.get(i, {}).get("title_zh") or by_id[i].title_zh,
                                 "body": cards.get(i, {}).get("body", ""), "why": cards.get(i, {}).get("why", ""),
                                 "next": cards.get(i, {}).get("next", ""), "importance": by_id[i].importance,
                                 "followup": plan.followups.get(i, "")}, ensure_ascii=False) for i in ids)
    # the cover lines may only use numbers and names the (already grounded) cards state
    card_text = {i: " ".join(str(cards.get(i, {}).get(k) or "") for k in ("title_zh", "lede", "body", "why", "context",
                                                                          "next")) for i in ids}
    card_nums = {i: Material(t) for i, t in card_text.items()}
    all_nums = Material(" \n".join(card_text.values()))

    def nums_ok(text: str, pool: Material) -> bool:
        return numbers_supported(text, pool) and not check_names(text, pool)

    # the editor wrote its own cover before there were cards; it stands in when the wrap-up fails, so it is checked too
    plan.theme, plan.ai_theme = (t if nums_ok(t, all_nums) else "" for t in (plan.theme, plan.ai_theme))
    plan.guide = [g for g in plan.guide if nums_ok(g["judgment"], card_nums.get(g["id"], Material("")))]
    plan.risks = [x for x in plan.risks if nums_ok(x, all_nums)]
    brief = {} if is_original(settings) else wrap_brief(settings)
    try:
        r = llm.json("editor", system_prompt(settings), prompt(settings, "wrap", reader=reader(settings, who), **brief, cards=rows), max_tokens=3000)
    except LLMFatal:
        raise
    except LLMError:
        return plan
    if not isinstance(r, dict):
        return plan
    valid = set(ids)
    tldr = [t for t in reply_rows(r, "tldr") if str(t.get("id")) in valid][:5]
    if leads_with_ai(settings):  # stable: AI items lead
        tldr.sort(key=lambda t: by_id[str(t["id"])].section != "ai")
    plan.guide = [{"id": str(t["id"]), "judgment": line} for t in tldr
                  if nums_ok(line := clean_llm_text(t.get("line"), cap(settings, 100)), card_nums.get(str(t["id"]), Material("")))]
    if plan.guide:
        plan.headline = plan.guide[0]["id"]
    theme, ai_theme = (clean_llm_text(r.get(k), cap(settings, 80)) for k in ("theme", "ai_theme"))
    plan.theme = theme if theme and nums_ok(theme, all_nums) else plan.theme
    plan.ai_theme = ai_theme if ai_theme and nums_ok(ai_theme, all_nums) else plan.ai_theme
    take = clean_llm_text(r.get("take"), cap(settings, 300))
    plan.take = take if nums_ok(take, all_nums) else ""
    plan.calendar = [{"when": clean_llm_text(c.get("when"), cap(settings, 20)), "what": what, "id": str(c.get("id") or "")}
                     for c in reply_rows(r, "calendar") if (what := clean_llm_text(c.get("what"), cap(settings, 80))) and nums_ok(what, all_nums)][:6]
    plan.risks = [f"{c.get('when', '')}　{c['what']}" for c in plan.calendar]
    nums = []
    for n in reply_rows(r, "numbers"):
        value = clean_llm_text(n.get("value"), 30)
        if value and numbers(value) and nums_ok(value, card_nums.get(str(n.get("id")), Material(""))):
            nums.append({"value": value, "what": clean_llm_text(n.get("what"), cap(settings, 40)), "id": str(n.get("id"))})
    plan.numbers = nums[:3]
    return plan
