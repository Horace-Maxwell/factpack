"""Editorial pipeline from a frozen pool to digest.json. Shared by `factpack daily` and `factpack replay`, so a
replay measures exactly the code that ships."""
from __future__ import annotations

import copy
import json
import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Callable
from zoneinfo import ZoneInfo

from . import __version__, memory
from .config import Settings
from .editorial import Plan, editor, enrich, leave_out, merge_events, system_prompt, triage, wrap, write_cards
from .llm import LLM, LLMFatal
from .pool import Pool
from .i18n import lang_of, t
from .polish import polish
from .process import cluster, recent_editions, triage_pool
from .render import build_digest

log = logging.getLogger(__name__)


def remember(settings: Settings, pool: Pool, llm: LLM, plan: Plan, cards: dict[str, dict[str, Any]],
             by_id: dict[str, Any]) -> dict[str, list[list[str]]]:
    """Drop the stories the reader was already told and say what is new in those that go on (memory.py). Returns what
    it did, for the edition's meta. A bug here must never stop the edition."""
    log_: dict[str, list[list[str]]] = {"dropped": [], "labelled": []}
    days = int(settings["selection"].get("story_memory_days", 14))
    if days <= 0:
        return log_
    try:
        recent = [(day, c) for day, d in recent_editions(settings, pool.day, days) for c in d.get("cards", [])]
        mine = [{**cards[i], "id": i, "importance": by_id[i].importance, "title": by_id[i].lead.title,
                 "title_zh": cards[i].get("title_zh") or by_id[i].title_zh} for i in plan.ordered_ids() if i in cards]
        verdicts = memory.check(llm, system_prompt(settings), mine, recent, pool.day)
        title = {str(c["id"]): str(c["title_zh"]) for c in mine}
        gone: set[str] = set()
        for cid, v in verdicts.items():
            before = str((v.old or {}).get("title_zh") or (v.old or {}).get("title") or "")
            if v.action == "drop":
                twin = by_id.get(str((v.old or {}).get("id"))) if v.day == pool.day else None
                if twin is not None:  # two write-ups in one edition: the one that stays gets the other's sources
                    twin.items.extend(by_id[cid].items)
                gone.add(cid)
                log_["dropped"].append([title[cid], v.day, before])
            elif v.day != pool.day:
                key = "followup_new" if v.new else "followup_dated"
                plan.followups[cid] = t(lang_of(settings), key, day=v.day[5:], h=before[:40], new=v.new[:50])
                log_["labelled"].append([title[cid], v.day, before, v.new])
        leave_out(plan, gone)
    except LLMFatal:
        raise
    except Exception as e:  # noqa: BLE001
        log.warning("story memory skipped: %s", e)
    return log_


def edit(settings: Settings, pool: Pool, llm: LLM, out_dir: Path, lap: Callable[[str], None],
         timings: dict[str, float], text_cache: dict[str, Any] | None = None,
         generated_at: datetime | None = None) -> dict[str, Any] | None:
    """Cluster → pre-rank → LLM triage → event merge → editor → full text → cards → wrap → digest dict.
    Returns None when triage yields nothing. LLMFatal propagates to the caller."""
    tz = ZoneInfo(settings["timezone"])
    clusters = cluster(pool.items)
    pool_ = triage_pool(settings, clusters, now=pool.now)
    lap("process")

    triaged = triage(settings, llm, pool_)
    if not triaged:
        return None
    with (out_dir / "triage.jsonl").open("w") as f:  # input for self-evolution (source & people discovery)
        for c in triaged:
            f.write(json.dumps({"id": c.id, "section": c.section, "subsection": c.subsection, "raw_subsection": c.raw_subsection,
                                "importance": c.importance, "entity": c.entity, "people": c.people, "title_zh": c.title_zh,
                                "items": [{"source_id": i.source_id, "url": i.url, "title": i.title} for i in c.items]},
                               ensure_ascii=False) + "\n")
    kept = [c for c in triaged if c.importance >= settings["selection"]["min_importance"]]
    lap("triage")

    rejected: list[list[str]] = []
    editor_merged: list[list[str]] = []  # every merge the editor made, so a week of them can be read
    events = merge_events(kept, rejected)
    plan, events = editor(settings, llm, events, pool.recent_heads, rejected, editor_merged)
    by_id = {c.id: c for c in events}
    chosen = [by_id[i] for i in plan.ordered_ids()]
    lap("editor")

    # the article's own page has the last word on its age: a news search re-lists old articles with today's date
    old: dict[str, str] = {}
    texts = enrich(settings, chosen, text_cache, today=pool.now.date(), old=old,
                   max_age=int(settings["window"].get("page_max_age_days", 7)))
    old_news = [[by_id[i].title_zh or i, day] for i, day in old.items()]
    leave_out(plan, set(old))
    chosen = [c for c in chosen if c.id not in old]
    lap("fulltext")
    cards = write_cards(settings, llm, chosen, texts, plan.followups)
    # 人物与观点 must carry a traceable quote; otherwise it is not a "statement" item
    # (interviews/podcasts from people-sources may stand without a verbatim quote; news items may not)
    people_src = {x.id for x in settings.sources if x.subsection == "people"}
    people = plan.lineup.get("ai", {}).get("people", [])
    plan.lineup["ai"]["people"] = [i for i in people if cards.get(i, {}).get("quote") or by_id[i].lead.source_id in people_src]
    lap("cards")
    # before the cover is written, so yesterday's stories cannot lead it
    told = remember(settings, pool, llm, plan, cards, by_id)
    lap("memory")
    plan = wrap(settings, llm, plan, cards, by_id)
    lap("wrap")

    fm = pool.fetch_meta
    meta = {
        "generated_at": (generated_at or datetime.now(tz)).astimezone(tz).isoformat(timespec="seconds"),
        "sources_total": fm.get("sources_total"), "sources_ok": fm.get("sources_ok"),
        "source_failures": fm.get("source_failures", {}),
        "items_fetched": fm.get("items_fetched"), "items_fresh": len(pool.items), "filter": fm.get("filter", {}),
        "clusters": len(clusters), "triage_pool": len(pool_), "triage_kept": len(kept), "events": len(events),
        "selected": len(chosen), "cards_llm": len(cards), "editor_fallback": plan.used_fallback,
        "llm": llm.stats.as_dict(), "timings_s": timings, "merge_rejected": rejected[:50], "editor_merged": editor_merged[:50],
        "old_news": old_news, "story_memory": told,
        "engine": __version__,  # which release wrote this edition
    }
    digest = build_digest(settings, pool.day, plan, by_id, cards, meta)
    # last pass over what the reader sees: hollow cards, repeats, empty fields, the one-minute version, spacing
    try:
        recent = recent_editions(settings, pool.day, 7)
        recent_cards = [(day, c) for day, d in recent for c in d.get("cards", [])]
        recent_numbers = {re.sub(r"\s+", "", str(n.get("value", ""))) for _, d in recent[:3]
                          for n in (d.get("wrap") or {}).get("numbers", [])}
        return polish(copy.deepcopy(digest), recent_cards, recent_numbers, lang_of(settings))
    except Exception as e:  # noqa: BLE001 - a bug in the last pass must never stop the edition
        log.warning("polish pass skipped: %s", e)
        digest.setdefault("meta", {})["polish"] = {"error": str(e)[:200]}
        return digest
