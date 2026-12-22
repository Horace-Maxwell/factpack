"""Choosing: a fast model scores every story (triage), the editor model picks the lineup, and code enforces the quotas."""
from __future__ import annotations

import json
import math
import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Any

from .config import Settings
from .events import compatible, same_event
from .i18n import lang_of, t
from .interests import Interests, rule
from .llm import LLM, LLMError, LLMFatal
from .process import Cluster
from .prompts import cap, editor_brief, is_original, num, prompt, reader, reply_rows, split_retry, system_prompt, triage_brief
from .sections import LIVES_IN
from .text import bigrams, clean_llm_text, jaccard, title_sim


def ai_subs(settings: Settings) -> list[str]:
    return [s["key"] for s in settings.subsections("ai")]


TRIAGE_READER = "读者是一位关注 AI、开发者平台、芯片与云基础设施、监管、网络安全、影响市场的科技与宏观事件的技术型投资人/开发者"


def triage(settings: Settings, llm: LLM, pool: list[Cluster], who: Interests | None = None) -> list[Cluster]:
    brief = {"reader": reader(settings, who, TRIAGE_READER)} | ({
        "subsections": "\n".join(f"  - {s['key']}（{s['name']}）：{s['desc']}" for s in settings.subsections("ai"))}
        if is_original(settings) else triage_brief(settings))
    batch = settings["llm"]["triage_batch"]
    chunks = [pool[i : i + batch] for i in range(0, len(pool), batch)]
    by_id = {c.id: c for c in pool}

    def run_one(chunk: list[Cluster]) -> list[dict[str, Any]]:
        lines = "\n".join(json.dumps(c.brief(), ensure_ascii=False) for c in chunk)
        return reply_rows(llm.json("triage", system_prompt(settings), prompt(settings, "triage", **brief, items=lines), max_tokens=8000), "items")

    with ThreadPoolExecutor(settings["llm"]["workers"]) as ex:
        results = [r for rs in ex.map(lambda ch: split_retry(run_one, ch, "triage"), chunks) for r in rs]
    keys, subs_ok = set(settings.section_keys), set(ai_subs(settings))
    kept = []
    for r in results:
        c = by_id.get(str(r.get("id")))
        if not c or r.get("section") in (None, "drop"):
            continue
        sec, sub = str(r["section"]), r.get("subsection")
        if sec == "paper":  # papers live in AI › 研究前沿
            sec, sub = "ai", "research"
        c.section = sec if sec in keys else LIVES_IN.get(c.lead.section, c.lead.section)
        c.subsection = (sub if sub in subs_ok else ai_subs(settings)[0]) if c.section == "ai" and subs_ok else None
        c.importance = max(0.0, min(10.0, num(r.get("importance"))))
        if len(c.domains) == 1 and c.lead.tier == "community":
            c.importance = min(c.importance, 7.0)  # one forum post can't claim front-page importance on its own say-so
        c.event_key = re.sub(r"[^a-z0-9-]", "", str(r.get("event", "")).lower())
        # the general English prompt asks for a headline only when the source's own can't be used
        c.title_zh = clean_llm_text(r.get("title_zh") or r.get("headline"), cap(settings, 60))
        if not c.title_zh and "headline" in r:
            c.title_zh = clean_llm_text(c.lead.title, cap(settings, 60))
        c.entity = str(r.get("entity") or "").strip().lower()
        c.raw_subsection = str(sub or "")
        c.people = [str(x).strip() for x in (r.get("people") or []) if str(x).strip()][:4]
        kept.append(c)
    return kept


def final_score(c: Cluster) -> float:
    return c.importance * 3 + c.score * 0.5 + math.log2(1 + len(c.domains)) * 2


@dataclass
class Plan:
    theme: str
    headline: str
    lineup: dict[str, Any]
    followups: dict[str, str]
    guide: list[dict[str, str]]
    risks: list[str]
    ai_theme: str = ""
    subs: list[str] = field(default_factory=list)
    take: str = ""
    calendar: list[dict[str, str]] = field(default_factory=list)
    numbers: list[dict[str, str]] = field(default_factory=list)
    used_fallback: bool = False

    def ordered_ids(self) -> list[str]:
        ids: list[str] = []
        for sec, v in self.lineup.items():
            if isinstance(v, dict):
                for sub in self.subs:
                    ids.extend(v.get(sub, []))
            else:
                ids.extend(v)
        return ids


def editor(settings: Settings, llm: LLM, events: list[Cluster], recent: list[str],
           rejected: list[list[str]] | None = None,
           accepted: list[list[str]] | None = None, who: Interests | None = None) -> tuple[Plan, list[Cluster]]:
    ranked = sorted(events, key=final_score, reverse=True)
    top = ranked[: settings["selection"]["editor_pool"]]
    # reserve slots so small sections (papers, tech) always reach the editor
    def bucket(c: Cluster) -> str:
        return f"ai/{c.subsection}" if c.section == "ai" else c.section

    reserve = {f"ai/{k}": 6 for k in ai_subs(settings)} | {s["key"]: s["reserve"] for s in settings.sections if s.get("reserve") and not s.get("subsections")}
    for b, n in reserve.items():
        have = sum(bucket(c) == b for c in top)
        top += [c for c in ranked if bucket(c) == b and c not in top][: max(0, n - have)]
    events = top
    by_id = {c.id: c for c in events}
    classic = is_original(settings)

    def heading(c: Cluster) -> dict[str, Any]:
        if classic:
            return {"subsection": c.subsection, "importance": c.importance, "title_zh": c.title_zh, "title": c.lead.title}
        return {**({"subsection": c.subsection} if c.subsection else {}), "importance": c.importance, "title": c.title_zh or c.lead.title}

    rows = "\n".join(json.dumps({
        "id": c.id, "section": c.section, **heading(c), "entity": c.entity, "n_domains": len(c.domains),
        "sources": sorted({i.source_name for i in c.items})[:5], "published": c.published.strftime("%m-%d %H:%M"),
        "engagement": {k: int(v) for k, v in c.engagement.items()}, **({"followed": c.followed} if c.followed else {}),
    }, ensure_ascii=False) for c in events)
    subs = ai_subs(settings)
    if classic:
        caps = {s["key"]: s["max"] for s in settings.subsections("ai")}
        brief = {"followed": rule(events), "sub_caps": json.dumps(caps, ensure_ascii=False),
                 "ai_lineup": json.dumps({k: ["ids"] for k in subs}, ensure_ascii=False).replace('["ids"]', "[ids]").replace('"', ""),
                 "sub_names": "；".join(f"{x['key']}={x['name']}" for x in settings.subsections("ai")),
                 **{f"{s['key']}_quota": str(s.get("quota", 0)) for s in settings.sections}}
    else:
        brief = editor_brief(settings, any(c.followed for c in events))
    p = prompt(settings, "editor", reader=reader(settings, who), **brief,
               recent="\n".join(recent[-150:]) or t(lang_of(settings), "none"), events=rows)
    merged: set[str] = set()
    try:
        r = llm.json("editor", system_prompt(settings), p, max_tokens=8000)
        if not isinstance(r, dict) or not isinstance(r.get("lineup"), dict):
            raise LLMError(f"editor reply has no lineup object: {type(r).__name__}")
        followups = r.get("followups") if isinstance(r.get("followups"), dict) else {}
        c_ = lambda n: cap(settings, n)  # noqa: E731
        plan = Plan(theme=clean_llm_text(r.get("theme"), c_(80)), headline=str(r.get("headline", "")), lineup=r["lineup"],
                    followups={str(k): clean_llm_text(v, c_(120)) for k, v in followups.items()},
                    guide=[{"id": str(g.get("id")), "judgment": clean_llm_text(g.get("judgment"), c_(100))} for g in reply_rows(r, "guide")],
                    risks=[clean_llm_text(x, c_(100)) for x in r.get("risks") or [] if isinstance(x, str)],
                    ai_theme=clean_llm_text(r.get("ai_theme"), c_(80)), subs=subs)
        for grp in r.get("merge") or []:
            if not isinstance(grp, list):
                continue
            keep = by_id.get(str(grp[0])) if grp else None
            for oid in grp[1:]:
                o = by_id.get(str(oid))
                if keep and o and o is not keep:
                    if not compatible(keep, o):  # the editor merged two different stories: keep the first alone
                        if rejected is not None:
                            rejected.append([keep.title_zh or keep.lead.title, o.title_zh or o.lead.title])
                        merged.add(o.id)
                        continue
                    keep.items.extend(o.items)
                    merged.add(o.id)
                    if accepted is not None:
                        accepted.append([keep.title_zh or keep.lead.title, o.title_zh or o.lead.title])
    except LLMFatal:
        raise
    except LLMError:
        plan = fallback_plan(settings, events)
    for m in merged:
        by_id.pop(m, None)
    # a follow-up must actually resemble something already delivered (models over-label "延续")
    heads = [re.sub(r"^\[[0-9-]+\]\s*", "", h) for h in recent]
    plan.followups = {k: v for k, v in plan.followups.items()
                      if k in by_id and heads and max(title_sim(by_id[k].title_zh or by_id[k].lead.title, h) for h in heads) >= 0.3}
    plan = enforce(settings, plan, by_id)
    label_repeats(plan, by_id, heads, lang_of(settings))
    return plan, [c for c in events if c.id not in merged]


REPEAT_SIM = 0.5  # same threshold as the eval's cross-day repeat metric (char-bigram Jaccard of the headlines)


def leave_out(plan: Plan, ids: set[str]) -> None:
    """Take stories out of a finished lineup."""
    for sec, v in plan.lineup.items():
        plan.lineup[sec] = ({k: [i for i in x if i not in ids] for k, x in v.items()} if isinstance(v, dict)
                            else [i for i in v if i not in ids])
    plan.followups = {k: v for k, v in plan.followups.items() if k not in ids}
    plan.guide = [g for g in plan.guide if str(g.get("id")) not in ids]
    if plan.headline in ids:
        plan.headline = next(iter(plan.ordered_ids()), "")


def label_repeats(plan: Plan, by_id: dict[str, Cluster], heads: list[str], lang: str = "zh") -> None:
    """A selected story that matches a headline delivered in the last days is a follow-up, whether or not the editor
    said so: label it, naming the earlier headline, so the reader never gets yesterday's news as new."""
    if not heads:
        return
    hb = [(h, bigrams(h)) for h in heads]
    for cid in plan.ordered_ids():
        if cid in plan.followups or cid not in by_id:
            continue
        c = by_id[cid]
        title = c.title_zh or c.lead.title
        tb = bigrams(title)
        best, score = "", 0.0
        for h, b in hb:
            sim = max(jaccard(tb, b), title_sim(title, h))
            if sim > score:
                best, score = h, sim
        if score >= REPEAT_SIM:
            plan.followups[cid] = t(lang, "followup_auto", h=best[:60])


def fallback_plan(settings: Settings, events: list[Cluster]) -> Plan:
    """Deterministic lineup when the editor model is unavailable."""
    caps = {s["key"]: s["max"] for s in settings.subsections("ai")}
    lineup: dict[str, Any] = {"ai": {s: [] for s in caps}} if caps else {}
    for c in sorted(events, key=final_score, reverse=True):
        if c.section == "ai" and caps:
            if len(lineup["ai"][c.subsection]) < caps.get(c.subsection, 2):
                lineup["ai"][c.subsection].append(c.id)
        else:
            lineup.setdefault(c.section, []).append(c.id)
    top = max(events, key=final_score) if events else None
    return Plan(theme="", headline=top.id if top else "", lineup=lineup, followups={}, guide=[], risks=[], subs=ai_subs(settings), used_fallback=True)


def enforce(settings: Settings, plan: Plan, by_id: dict[str, Cluster]) -> Plan:
    """Hard constraints regardless of what the model returned: known ids, no repeats, quotas, caps."""
    used: set[str] = set()
    taken: list[Cluster] = []

    ent_count: dict[tuple[str, str], int] = {}

    def dup(i: str, bucket: str = "", cap: int = 99) -> bool:
        """Same event anywhere, or too many items about one entity in a bucket (diversity)."""
        c = by_id[i]
        if any(same_event(x, c) for x in taken):
            return True
        key = (bucket, c.entity)
        if c.entity and ent_count.get(key, 0) >= cap:
            return True
        taken.append(c)
        ent_count[key] = ent_count.get(key, 0) + 1
        return False

    q = {s["key"]: s.get("quota", 0) for s in settings.sections}
    caps = {s["key"]: s["max"] for s in settings.subsections("ai")}
    clean: dict[str, Any] = {sec: [] for sec in settings.section_keys}
    plan.subs = ai_subs(settings)
    if caps:
        _enforce_ai(plan, by_id, clean, caps, q["ai"], used, dup)
    for sec in settings.section_keys:
        if sec == "ai" and caps:
            continue
        for i in _ids(plan.lineup.get(sec)):
            if i in by_id and i not in used and len(clean[sec]) < q[sec] and not dup(i, sec, 2):
                clean[sec].append(i); used.add(i)
                by_id[i].section, by_id[i].subsection = sec, None
    if caps:  # 研究前沿: papers are judged by community signal (HF upvotes) when the editor underfills
        research, ai_total = clean["ai"].setdefault("research", []), sum(map(len, clean["ai"].values()))
        papers = sorted((c for c in by_id.values() if c.subsection == "research" and c.id not in used),
                        key=lambda c: (c.engagement.get("upvotes", 0), c.importance), reverse=True)
        for c in papers:
            if len(research) >= caps.get("research", 3) or ai_total >= q["ai"]:
                break
            if not dup(c.id, "ai/research", 1):
                research.append(c.id); used.add(c.id); ai_total += 1
    plan.lineup = clean
    if plan.headline not in used:
        plan.headline = next(iter(plan.ordered_ids()), "")
    plan.guide = [g for g in plan.guide if str(g.get("id")) in used and str(g.get("id")) != plan.headline][:5]
    plan.followups = {k: v for k, v in plan.followups.items() if k in used}
    return plan


def _ids(v: Any) -> list[str]:
    """The ids of one section in the editor's reply, whatever shape it chose: a list, or lists under names of its own."""
    if isinstance(v, dict):
        v = [i for x in v.values() if isinstance(x, list) for i in x]
    return [str(i) for i in v] if isinstance(v, list) else []


def _enforce_ai(plan: Plan, by_id: dict[str, Cluster], clean: dict[str, Any], caps: dict[str, int], quota: int,
                used: set[str], dup: Any) -> None:
    ai_total = 0
    ai = plan.lineup.get("ai", {}) if isinstance(plan.lineup.get("ai"), dict) else {}
    clean["ai"] = {sub: [] for sub in plan.subs}
    queues = {sub: [str(i) for i in (ai.get(sub) or [])] for sub in plan.subs}
    # round-robin: every sub-section gets its best item before any gets a second (keeps all branches covered)
    for _round in range(max(caps.values(), default=3)):
        for sub in plan.subs:
            keep = clean["ai"][sub]
            while queues[sub] and len(keep) < caps.get(sub, 2) and len(keep) <= _round and ai_total < quota:
                i = queues[sub].pop(0)
                if i in by_id and i not in used and not dup(i, f"ai/{sub}", 1):
                    keep.append(i); used.add(i); ai_total += 1
                    by_id[i].section, by_id[i].subsection = "ai", sub
