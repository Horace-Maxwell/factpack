"""Editorial pipeline from a frozen pool to digest.json. Shared by `factpack daily` and `factpack replay`, so a
replay measures exactly the code that ships."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Callable
from zoneinfo import ZoneInfo

from .config import Settings
from .editorial import editor, enrich, merge_events, triage, wrap, write_cards
from .llm import LLM
from .pool import Pool
from .process import cluster, triage_pool
from .render import build_digest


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

    events = merge_events(kept)
    plan, events = editor(settings, llm, events, pool.recent_heads)
    by_id = {c.id: c for c in events}
    chosen = [by_id[i] for i in plan.ordered_ids()]
    lap("editor")

    texts = enrich(settings, chosen, text_cache)
    lap("fulltext")
    cards = write_cards(settings, llm, chosen, texts, plan.followups)
    # 人物与观点 must carry a traceable quote; otherwise it is not a "statement" item
    # (interviews/podcasts from people-sources may stand without a verbatim quote; news items may not)
    people_src = {x.id for x in settings.sources if x.subsection == "people"}
    people = plan.lineup.get("ai", {}).get("people", [])
    plan.lineup["ai"]["people"] = [i for i in people if cards.get(i, {}).get("quote") or by_id[i].lead.source_id in people_src]
    lap("cards")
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
        "llm": llm.stats.as_dict(), "timings_s": timings,
    }
    return build_digest(settings, pool.day, plan, by_id, cards, meta)
