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

from . import __version__, interests
from .articles import enrich
from .cards import wrap, write_cards
from .config import Settings
from .editorial import editor, leave_out, triage
from .events import merge_events
from .i18n import lang_of
from .llm import LLM
from .memory import remember
from .pool import Pool
from .polish import polish
from .process import cluster, recent_editions, triage_pool
from .render import build_digest

log = logging.getLogger(__name__)


def edit(settings: Settings, pool: Pool, llm: LLM, out_dir: Path, lap: Callable[[str], None],
         timings: dict[str, float], text_cache: dict[str, Any] | None = None,
         generated_at: datetime | None = None, who: interests.Interests | None = None) -> dict[str, Any] | None:
    """Cluster → pre-rank → LLM triage → event merge → editor → full text → cards → wrap → digest dict.
    Returns None when triage yields nothing. LLMFatal propagates to the caller."""
    tz = ZoneInfo(settings["timezone"])
    who = who or interests.load(settings)
    everything = cluster(pool.items)
    clusters = interests.without_hidden(who, everything)
    interests.mark_followed(who, clusters)
    pool_ = triage_pool(settings, clusters, now=pool.now)
    lap("process")

    log.info("sorting %d stories…", len(pool_))
    # again on the translated headlines: a hidden or followed word may only show there
    triaged = interests.without_hidden(who, found := triage(settings, llm, pool_, who))
    interests.mark_followed(who, triaged, interests.LIFT)
    hidden = len(everything) - len(clusters) + len(found) - len(triaged)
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

    log.info("choosing from %d…", len(kept))
    rejected: list[list[str]] = []
    editor_merged: list[list[str]] = []  # every merge the editor made, so a week of them can be read
    events = merge_events(kept, rejected)
    plan, events = editor(settings, llm, events, pool.recent_heads, rejected, editor_merged, who)
    by_id = {c.id: c for c in events}
    chosen = [by_id[i] for i in plan.ordered_ids()]
    lap("editor")

    log.info("reading the %d chosen articles…", len(chosen))
    # the article's own page has the last word on its age: a news search re-lists old articles with today's date
    texts, old = enrich(settings, chosen, text_cache, today=pool.now.date(),
                        max_age=int(settings["window"].get("page_max_age_days", 7)))
    old_news = [[by_id[i].title_zh or i, day] for i, day in old.items()]
    leave_out(plan, set(old))
    chosen = [c for c in chosen if c.id not in old]
    lap("fulltext")
    log.info("writing and checking %d stories…", len(chosen))
    cards = write_cards(settings, llm, chosen, texts, plan.followups, who)
    # 人物与观点 must carry a traceable quote; otherwise it is not a "statement" item
    # (interviews/podcasts from people-sources may stand without a verbatim quote; news items may not)
    if settings.subsections("ai"):
        people_src = {x.id for x in settings.sources if x.subsection == "people"}
        people = plan.lineup["ai"].get("people", [])
        plan.lineup["ai"]["people"] = [i for i in people if cards.get(i, {}).get("quote") or by_id[i].lead.source_id in people_src]
    lap("cards")
    # before the cover is written, so yesterday's stories cannot lead it
    told = remember(settings, pool.day, llm, plan, cards, by_id)
    lap("memory")
    log.info("writing the cover…")
    plan = wrap(settings, llm, plan, cards, by_id, who)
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
        **({"hidden": hidden} if who.hide else {}),
        "engine": __version__,  # which release wrote this edition
    }
    digest = build_digest(settings, pool.day, plan, by_id, cards, meta)
    # last pass over what the reader sees: hollow cards, repeats, empty fields, the one-minute version, spacing
    try:
        recent = recent_editions(settings, pool.day, 7)
        recent_cards = [(day, c) for day, d in recent for c in d.get("cards", [])]
        recent_numbers = {re.sub(r"\s+", "", str(n.get("value", ""))) for _, d in recent[:3]
                          for n in (d.get("wrap") or {}).get("numbers", [])}
        return polish(copy.deepcopy(digest), recent_cards, recent_numbers, lang_of(settings), cover=settings.cover_keys)
    except Exception as e:  # noqa: BLE001 - a bug in the last pass must never stop the edition
        log.warning("polish pass skipped: %s", e)
        digest.setdefault("meta", {})["polish"] = {"error": str(e)[:200]}
        return digest
