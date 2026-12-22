"""Canonical digest JSON → Discord brief (≤N messages) and full Markdown, in the output language (see i18n.py)."""
from __future__ import annotations

import re
from urllib.parse import urlparse
from typing import Any

from .config import Settings
from .editorial import Plan
from .grounding import Material, check_names, numbers_supported
from .i18n import lang_of, month_day, name, t, weekday
from .process import Cluster
from .prompts import cap
from .text import canonical_url, clean_llm_text, strip_tracking



def edition_filename(settings: Settings, day: str, preview: bool = False) -> str:
    """'<day>-早报.md' (zh) or '<day>-brief.md' (en)."""
    return t(lang_of(settings), "edition_preview" if preview else "edition_file", day=day)


def confidence(c: Cluster, lead_tier: str | None = None) -> str:
    tier = lead_tier or c.lead.tier
    if len(c.domains) >= 2 or tier == "official":
        return "H"
    return "M" if tier in ("editorial", "aggregator") else "L"


# hosts many people publish on: an official source there is a path ("github.com/vllm-project"), not the host
_SHARED_HOSTS = {"github.com", "huggingface.co", "medium.com", "substack.com", "youtube.com", "www.youtube.com", "x.com",
                 "twitter.com", "arxiv.org", "reddit.com", "www.reddit.com", "news.google.com", "rsshub.app",
                 "feeds.feedburner.com", "blogspot.com", "wordpress.com", "github.io", "dev.to", "linkedin.com",
                 "www.linkedin.com", "news.ycombinator.com", "lobste.rs", "www.alphaxiv.org", "alphaxiv.org"}


def official_places(settings: Settings) -> list[tuple[str, str]]:
    """(host or host/path prefix, source name) for every official source: where that organization publishes."""
    out = []
    for src in settings.sources:
        if src.tier != "official" or not src.url:
            continue
        u = urlparse(src.url)
        host = (u.hostname or "").lower()
        if not host:
            continue
        segs = [x for x in u.path.split("/") if x and "." not in x]
        if host in _SHARED_HOSTS or any(host.endswith("." + h) for h in _SHARED_HOSTS if "." in h):
            # Hugging Face's blog also hosts community articles under the same path: never promoted
            if not segs or "rsshub" in host or "feedburner" in host or "news.google" in host or host == "huggingface.co":
                continue
            out.append((f"{host}/{segs[0].lower()}", src.name))
        else:
            out.append((host.removeprefix("www."), src.name))
    return sorted(out, key=lambda p: -len(p[0]))


def official_name(url: str, places: list[tuple[str, str]]) -> str | None:
    """The official source whose place `url` is in, if any (a Hacker News item that links to anthropic.com/news)."""
    try:
        u = urlparse(url or "")
        host = (u.hostname or "").lower().removeprefix("www.")
    except ValueError:
        return None
    first = next((x.lower() for x in u.path.split("/") if x), "")
    for place, who in places:
        if "/" in place:
            h, seg = place.split("/", 1)
            if h.removeprefix("www.") == host and seg == first:
                return who
        elif host == place or host.endswith("." + place):
            return who
    return None


def _title(card: dict[str, Any], c: Cluster) -> str:
    """The card's grounded title; else the triage title if its numbers are in the source headline/summary; else the
    source headline itself."""
    if card.get("title_zh"):
        return clean_llm_text(card["title_zh"], 120)
    if card.get("_title_cut_by_meaning"):  # the triage title states the same claim the semantic check rejected
        return clean_llm_text(c.lead.title, 200)
    src = Material(f"{c.lead.title}\n{c.lead.summary or ''}")
    if c.title_zh and numbers_supported(c.title_zh, src) and not check_names(c.title_zh, src):
        return clean_llm_text(c.title_zh, 120)
    return clean_llm_text(c.lead.title, 200)


def build_digest(settings: Settings, day: str, plan: Plan, by_id: dict[str, Cluster], cards: dict[str, dict[str, Any]], meta: dict[str, Any]) -> dict[str, Any]:
    """Assemble the canonical digest. Every text field passes through clean_llm_text once more here, whatever path
    produced it (card writer, triage fallback, source headline), so no renderer or sender has to trust its input."""
    t = clean_llm_text
    c_ = lambda n: cap(settings, n)  # noqa: E731 - lengths are meant for Chinese characters; English gets more
    subname = {s["key"]: s for s in settings.subsections("ai")}
    out_cards = []
    places = official_places(settings)
    for rank, cid in enumerate(plan.ordered_ids(), 1):
        c, card = by_id[cid], cards.get(cid, {})
        srcs, seen = [], set()
        for i in sorted(c.items, key=lambda i: (i is not c.lead, -i.priority)):
            u = canonical_url(i.url)
            if u not in seen:
                seen.add(u)
                name_, tier = t(i.source_name, 80), i.tier
                if tier != "official" and (off := official_name(i.url, places)):
                    name_, tier = off, "official"  # reached through an aggregator, but published by the organization
                srcs.append({"name": name_ or (urlparse(i.url).hostname or "").removeprefix("www."), "url": i.url,
                             "tier": tier, "title": t(i.title, 200)})
        out_cards.append({
            "id": cid, "rank": rank, "section": c.section, "subsection": c.subsection,
            "subsection_name": name(lang_of(settings), subname.get(c.subsection, {})) or None if c.subsection else None,
            "title": t(c.lead.title, 200), "title_zh": _title(card, c),
            "lede": t(card.get("lede")), "body": t(card.get("body")),
            "why": t(card.get("why")), "context": t(card.get("context")), "next": t(card.get("next")),
            "perspectives": [{"source": t(p.get("source"), 40), "view": t(p.get("view"), c_(150))} if isinstance(p, dict)
                             else {"source": "", "view": t(p, c_(150))} for p in card.get("perspectives") or []],
            "breaking": t(card.get("breaking")), "upgrade": t(card.get("upgrade")),
            "followup": t(plan.followups.get(cid), c_(120)), "importance": c.importance, "confidence": confidence(c, srcs[0]["tier"] if srcs else None),
            "n_domains": len(c.domains), "engagement": c.engagement, "published": c.published.isoformat(),
            "sources": srcs[:6], "quality": "llm" if card else "triage_only",
            "quote": t(card.get("quote")), "speaker": t(card.get("speaker"), 40),
            "dropped_facts": card.get("_dropped_facts", []),
            "dropped_why": card.get("_drop_reasons", []),  # "number: 12%", "name: Acme", one per dropped sentence
            # receipts: each fact sentence with the source sentence that supports it
            "evidence": [{"sentence": t(e.get("sentence"), 300), "source": t(e.get("source"), 240)}
                         for e in card.get("_evidence") or []],
            **({"followed": t(c.followed, 60)} if c.followed else {}),
        })
    return {
        "schema": "factpack.digest/v3", "date": day, "theme": t(plan.theme, c_(80)), "ai_theme": t(plan.ai_theme, c_(80)),
        "headline": plan.headline, "guide": [{"id": str(g.get("id")), "judgment": t(g.get("judgment"), c_(100))} for g in plan.guide],
        "risks": [t(x, c_(100)) for x in plan.risks], "lineup": plan.lineup, "cards": out_cards, "meta": meta,
        "wrap": {"take": t(plan.take), "calendar": [{**c, "when": t(c.get("when"), 20), "what": t(c.get("what"), c_(80))} for c in plan.calendar],
                 "numbers": [{**n, "value": t(n.get("value"), 30), "what": t(n.get("what"), c_(40))} for n in plan.numbers]},
    }


# ------------------------------------------------------------------ Discord

def safe_url(url: str) -> str:
    """The original http(s) URL without tracking parameters, escaped so it can't break out of Markdown link syntax;
    "" for anything else."""
    url = str(url or "").strip()
    if not url.lower().startswith(("http://", "https://")):
        return ""
    url = strip_tracking(url)
    return url.replace("<", "%3C").replace(">", "%3E").replace("(", "%28").replace(")", "%29").replace(" ", "%20")


def short_name(name: str) -> str:
    """'Hacker News — last 24h stories (Algolia)' → 'Hacker News'; 'HF: deepseek-ai models' → 'Hugging Face'."""
    if name.startswith(("HF", "Hugging Face")):
        return "Hugging Face"
    if name.startswith("GitHub"):
        return "GitHub"
    return re.split(r" — | \(|：|·", name)[0].strip()[:24]


def _link(card: dict[str, Any]) -> str:
    s = card["sources"][0]
    more = f" +{len(card['sources']) - 1}" if len(card["sources"]) > 1 else ""
    url = safe_url(s.get("url", ""))
    return f"[{short_name(s['name'])}{more}](<{url}>)" if url else f"{short_name(s['name'])}{more}"


def _line(card: dict[str, Any], lede_chars: int) -> str:
    tag = "↪ " if card["followup"] else ""
    lede = card["lede"] or card["why"]
    if lede_chars and lede:
        lede = lede if len(lede) <= lede_chars else lede[: lede_chars - 1] + "…"
        return f"- {tag}**{card['title_zh']}** — {lede} {_link(card)}"
    return f"- {tag}**{card['title_zh']}** {_link(card)}"


def _tag(settings: Settings, c: dict[str, Any]) -> str:
    if c["section"] == "ai" and settings.subsections("ai"):
        return f"AI·{c.get('subsection_name') or ''}".rstrip("·")
    lang = lang_of(settings)
    return {s["key"]: name(lang, s) for s in settings.sections}.get(c["section"], c["section"])


def discord_messages(settings: Settings, d: dict[str, Any], attached: bool = True) -> list[str]:
    """Cover (一分钟版) → the sections → 收尾. The full .md is sent last by deliver."""
    cfg = settings["delivery"]["discord"]
    limit = cfg.get("max_messages", 10)
    k = 1 if lang_of(settings) == "zh" else 2.2  # ledes are cut by characters; English needs ~2.2x as many
    for lede_chars in (int(60 * k), int(44 * k), int(32 * k), 0):
        blocks = (_cover_blocks(settings, d) + _section_blocks(settings, d, lede_chars)
                  + _closing_blocks(d, settings.raw.get("brand", "FactPack"), lang_of(settings), attached))
        msgs = _pack(blocks, cfg["max_chars"], lang_of(settings))
        if len(msgs) <= limit:
            break
    readable = re.sub(r"\]\(<[^>]+>\)|\]\([^)]+\)|[*`>#\-\[]", "", "".join(msgs))  # drop link targets & markup
    minutes = max(1, round(len(readable) / (600 if k == 1 else 1500)))
    return [m.replace("{MIN}", str(minutes)) for m in msgs]


def _cover_blocks(settings: Settings, d: dict[str, Any]) -> list[str]:
    cards = {c["id"]: c for c in d["cards"]}
    lang = lang_of(settings)
    head = [t(lang, "chat_head", md=month_day(lang, d["date"]), wd=weekday(lang, d["date"]))]
    if d.get("theme"):
        head.append(f"> {d['theme']}")
    if d.get("guide"):
        head += ["", f"**{t(lang, 'one_minute')}**"]
        for n, g in enumerate(d["guide"], 1):
            c = cards.get(str(g["id"]))
            if c:
                head.append(f"{n}. **{c['title_zh']}** — {g.get('judgment') or c['lede']} `{_tag(settings, c)}` {_link(c)}")
    return ["\n".join(head)]


def _ai_line(card: dict[str, Any], lede_chars: int, lang: str = "zh") -> str:
    if card.get("quote") and lede_chars and card.get("subsection") == "people":
        q = re.sub(r"[（(][A-Za-z][^）)]*[）)]", "", card["quote"]).strip() if lang == "zh" else card["quote"]  # zh: Chinese only
        q = q if len(q) <= 70 else q[:69] + "…"
        return f"- **{card['title_zh']}** — {t(lang, 'chat_quote', q=q, speaker=card.get('speaker', ''))} {_link(card)}"
    return _line(card, lede_chars)


def _ai_blocks(settings: Settings, d: dict[str, Any], lede_chars: int) -> list[str]:
    cards = {c["id"]: c for c in d["cards"]}
    in_cover = {str(g["id"]) for g in d.get("guide", [])}
    sec = settings.section("ai")
    lang = lang_of(settings)
    subs = {s["key"]: s for s in settings.subsections("ai")}
    head = [f"## {sec['emoji']} AI"]
    if d.get("ai_theme"):
        head.append(f"> {d['ai_theme']}")
    blocks = ["\n".join(head)]
    quiet = []
    for g in sec.get("groups") or [{"name": "", "subs": list(subs)}]:
        lines = [f"### {name(lang, g)}"] if g["name"] else []
        for key in g["subs"]:
            all_ids = [i for i in d["lineup"]["ai"].get(key, []) if i in cards]
            ids = [i for i in all_ids if i not in in_cover]
            if not all_ids:
                quiet.append(f"{subs[key]['emoji']} {name(lang, subs[key])}")
            if not ids:
                continue
            lines.append(f"**{subs[key]['emoji']} {name(lang, subs[key])}**")
            lines += [_ai_line(cards[i], lede_chars, lang) for i in ids]
        if len(lines) > 1:
            blocks.append("\n".join(lines))
    if quiet:
        blocks.append("-# " + t(lang, "quiet") + " · ".join(quiet))
    return blocks


def _section_blocks(settings: Settings, d: dict[str, Any], lede_chars: int) -> list[str]:
    cards = {c["id"]: c for c in d["cards"]}
    in_cover = {str(g["id"]) for g in d.get("guide", [])}
    blocks = []
    for sec in settings.sections:
        if sec.get("subsections"):
            blocks += _ai_blocks(settings, d, lede_chars)
            continue
        ids = [i for i in d["lineup"].get(sec["key"], []) if i in cards and i not in in_cover]
        if ids:
            blocks.append("\n".join([f"## {sec['emoji']} {name(lang_of(settings), sec)}"] + [_line(cards[i], lede_chars) for i in ids]))
    return blocks


def _closing_blocks(d: dict[str, Any], brand: str = "FactPack", lang: str = "zh", attached: bool = True) -> list[str]:
    w = d.get("wrap") or {}
    sep = t(lang, "label_sep")
    lines = [f"## {t(lang, 'closing')}"]
    if w.get("take"):
        lines.append(f"**{t(lang, 'take')}**{sep}{w['take']}")
    if w.get("calendar"):
        lines += [f"**{t(lang, 'next')}**"] + [f"- `{c.get('when', '')}` {c['what']}" for c in w["calendar"]]
    if w.get("numbers"):
        lines += [f"**{t(lang, 'numbers')}**"] + [f"- **{n['value']}**{sep}{n.get('what', '')}" for n in w["numbers"]]
    m = d["meta"]
    evo = m.get("evolve") or {}
    evo_txt = t(lang, "evolve", s=evo.get("sources_added", 0), p=evo.get("people_added", 0)) if evo else ""
    lines.append(t(lang, "chat_foot", brand=brand, ok=m.get("sources_ok"), total=m.get("sources_total"),
                   fresh=m.get("items_fresh"), n=len(d["cards"]), evo=evo_txt,
                   attached=t(lang, "attached") if attached else ""))
    return ["\n".join(lines)]


def _pack(blocks: list[str], max_chars: int, lang: str = "zh") -> list[str]:
    """Greedy line packing; a block that does not fit continues on the next message (with a （续） header)."""
    msgs: list[str] = []
    cur = ""
    for b in blocks:
        if b.startswith("## 🧭") and cur and len(cur) + 2 + len(b) > max_chars and len(b) <= max_chars:
            msgs.append(cur)  # the closing is read as one piece: never split it
            cur = b
            continue
        if not cur or len(cur) + 2 + len(b) <= max_chars:
            if len(b) <= max_chars or not cur:
                parts = [b] if len(b) <= max_chars else _split_lines(b, max_chars, lang)
                for k, p in enumerate(parts):
                    if k:
                        msgs.append(cur)
                        cur = p
                    else:
                        cur = f"{cur}\n\n{p}" if cur else p
                continue
        # block does not fit: fill the remaining room with its first lines, carry the rest
        lines = b.split("\n")
        header = lines[0] + t(lang, "cont") if lines[0].startswith(("## ", "### ")) else ""
        head_part = []
        while lines and len(cur) + 2 + len("\n".join(head_part + [lines[0]])) <= max_chars:
            head_part.append(lines.pop(0))
        if len(head_part) >= 2:  # only split when at least a header + one item fit
            cur = f"{cur}\n\n" + "\n".join(head_part)
            rest = "\n".join(([header] if header else []) + lines)
        else:
            rest = "\n".join(head_part + lines)
        msgs.append(cur)
        parts = _split_lines(rest, max_chars, lang) if len(rest) > max_chars else [rest]
        msgs.extend(parts[:-1])
        cur = parts[-1]
    if cur:
        msgs.append(cur)
    # don't leave a tiny tail message: merge into the previous one if Discord's hard limit (2000) allows
    if len(msgs) >= 2 and len(msgs[-1]) < 400 and not msgs[-1].startswith("## 🧭"):
        both = msgs[-2] + "\n\n" + msgs[-1]
        if len(both) <= 2000:
            msgs[-2:] = [both]
        else:  # rebalance the last two messages at a line boundary instead of leaving a one-line tail
            lines, half, acc, cut = both.split("\n"), len(both) // 2, 0, 0
            for k, line in enumerate(lines):
                acc += len(line) + 1
                if acc >= half:
                    cut = k + 1
                    break
            msgs[-2:] = ["\n".join(lines[:cut]).strip(), "\n".join(lines[cut:]).strip()]
    return msgs


def _split_lines(block: str, max_chars: int, lang: str = "zh") -> list[str]:
    out, cur = [], ""
    lines = block.split("\n")
    header = lines[0] + t(lang, "cont") if lines and lines[0].startswith("## ") else ""
    for line in lines:
        if cur and len(cur) + 1 + len(line) > max_chars:
            out.append(cur)
            cur = f"{header}\n{line}" if header else line
        else:
            cur = f"{cur}\n{line}" if cur else line
    if cur:
        out.append(cur)
    return out


# ------------------------------------------------------------------ Markdown (full)

def markdown(settings: Settings, d: dict[str, Any]) -> str:
    """Full edition: 封面 → 一分钟版 → the sections (AI: 分组/子栏目) → 收尾 → 采编脚注."""
    cards = {c["id"]: c for c in d["cards"]}
    lang = lang_of(settings)
    sep = t(lang, "label_sep")
    counts = " · ".join(f"{name(lang, s)} {len(ids) if isinstance(ids := d['lineup'].get(s['key'], []), list) else sum(map(len, ids.values()))}"
                        for s in settings.sections)
    body_chars = sum(len(c.get("body", "")) + len(c.get("why", "")) + len(c["title_zh"]) for c in d["cards"])
    per_min = 500 if lang == "zh" else 1200  # characters a reader gets through in a minute
    L = [t(lang, "md_title", date=d["date"], wd=weekday(lang, d["date"], long=True)), "",
         f"<sub>{t(lang, 'md_sub', m=max(1, round(body_chars / per_min)), counts=counts)}</sub>", ""]
    if d.get("theme"):
        L += [f"> **{t(lang, 'theme')}**{sep}{d['theme']}", ""]
    if d.get("guide"):
        L += [f"## {t(lang, 'one_minute')}", ""]
        for n, g in enumerate(d["guide"], 1):
            c = cards.get(str(g["id"]))
            if c:
                L.append(f"{n}. **{c['title_zh']}** — {g.get('judgment') or c['lede']}{t(lang, 'tag', tag=_tag(settings, c))}")
        L.append("")
    for sec in settings.sections:
        key = sec["key"]
        if sec.get("subsections"):
            L += [f"## {sec['emoji']} AI", ""]
            if d.get("ai_theme"):
                L += [f"> **{t(lang, 'ai_theme')}**{sep}{d['ai_theme']}", ""]
            subs = {x["key"]: x for x in settings.subsections("ai")}
            for g in sec.get("groups") or [{"name": "", "subs": list(subs)}]:
                if g["name"] and any(d["lineup"]["ai"].get(k) for k in g["subs"]):
                    L += [f"### {name(lang, g)}", ""]
                for k in g["subs"]:
                    ids = [i for i in d["lineup"]["ai"].get(k, []) if i in cards]
                    if ids:
                        L += [f"#### {subs[k]['emoji']} {name(lang, subs[k])}", ""]
                        for i in ids:
                            L += _card_md(cards[i], level=5, lang=lang) + [""]
        else:
            ids = [i for i in d["lineup"].get(key, []) if i in cards]
            if ids:
                L += [f"## {sec['emoji']} {name(lang, sec)}", ""]
                for i in ids:
                    L += _card_md(cards[i], level=4, lang=lang) + [""]
    w = d.get("wrap") or {}
    if w:
        L += [f"## {t(lang, 'closing')}", ""]
        if w.get("take"):
            L += [f"**{t(lang, 'take')}**{sep}{w['take']}", ""]
        if w.get("calendar"):
            L += [f"**{t(lang, 'next')}**", ""] + [f"- `{c.get('when', '')}` {c['what']}" for c in w["calendar"]] + [""]
        if w.get("numbers"):
            L += [f"**{t(lang, 'numbers')}**", ""] + [f"- **{n['value']}**{sep}{n.get('what', '')}" for n in w["numbers"]] + [""]
    m = d["meta"]
    foot = t(lang, "md_foot", brand=settings.raw.get("brand", "FactPack"), gen=m.get("generated_at", ""), ok=m.get("sources_ok"),
             total=m.get("sources_total"), fresh=m.get("items_fresh"), n=len(d["cards"]),
             prov=settings["llm"].get("provider", "LLM"), calls=(m.get("llm") or {}).get("calls", 0))
    L += ["---", "", f"<sub>{foot}</sub>", ""]
    return "\n".join(L)


def _trust(c: dict[str, Any], lang: str = "zh") -> str:
    if c["confidence"] == "H":
        official = c["sources"] and c["sources"][0].get("tier") == "official" and c["n_domains"] < 2
        return t(lang, "official") if official else t(lang, "agree", n=c["n_domains"])
    return t(lang, "single") if c["confidence"] == "M" else t(lang, "community")


def _card_md(c: dict[str, Any], level: int, lang: str = "zh") -> list[str]:
    """Inverted pyramid: headline → 2–3 sentences of fact → one line of judgment → optional context/next → source line."""
    out = [f"{'#' * level} {c['title_zh']}", ""]
    if c["followup"]:
        out += [f"> ↪ {c['followup']}", ""]
    if c.get("quote"):
        out += [t(lang, "quote", q=c["quote"], speaker=c.get("speaker", "")), ""]
    body = c.get("body") or c.get("happened") or c["lede"]
    if body:
        out += [body, ""]
    sep = t(lang, "label_sep")
    lines = [f"**{t(lang, key)}**{sep}{c[key]}" for key in ("why", "context", "next") if c.get(key)]
    if c.get("breaking"):
        lines.append(f"**{t(lang, 'breaking')}**{sep}{c['breaking']}{'；' if lang == 'zh' else '; '}{c.get('upgrade', '')}")
    for p in c.get("perspectives") or []:
        src_, view = (p.get("source"), p.get("view")) if isinstance(p, dict) else ("", str(p))
        lines.append(f"**{src_ or t(lang, 'other_view')}**{sep}{view}")
    if lines:
        out += ["  \n".join(lines), ""]
    src = " · ".join(f"[{short_name(s['name'])}]({u})" if (u := safe_url(s.get("url", ""))) else short_name(s["name"])
                     for s in c["sources"][:4])
    checked = ""
    if c.get("dropped_facts"):  # say "number" only when every cut was a number
        numbers_only = all(w.startswith("number:") for w in c.get("dropped_why") or ["number:"])
        checked = t(lang, "cut" if numbers_only else "cut_any", n=len(c["dropped_facts"]))
    out.append(f"<sub>{src} · {_trust(c, lang)} · {month_day(lang, c['published'][:10])}{checked}</sub>")
    ev = [e for e in c.get("evidence") or [] if e.get("source")]
    if ev:
        items = "\n".join(f"- {_md_plain(e['sentence'])}\n  > {_md_plain(e['source'])}" for e in ev)
        out += ["", f"<details markdown=\"1\"><summary>{t(lang, 'evidence', n=len(ev))}</summary>", "", items, "", "</details>"]
    return out


def _md_plain(text: str) -> str:
    """Source text shown as a quote: no Markdown or HTML of its own."""
    text = re.sub(r"[<>*_`\[\]#|~\\]", " ", text).strip()
    return re.sub(r"^(\d+)\.(\s)|^([+-])(\s)", lambda m: f"{m.group(1)}\\.{m.group(2)}" if m.group(1) else f"\\{m.group(3)}{m.group(4)}", text)


# ------------------------------------------------------------------ WhatsApp

def _wa(text: str) -> str:
    """Discord/Markdown → WhatsApp markup (*bold*, _italic_), no link syntax."""
    text = re.sub(r"\[([^\]]+)\]\(<?[^)>]+>?\)", r"\1", text)
    return text.replace("**", "*").replace("`", "")


def whatsapp_messages(settings: Settings, d: dict[str, Any], max_chars: int = 3500) -> list[str]:
    """Same order as Discord; compact lines, links only for 一分钟版."""
    cards = {c["id"]: c for c in d["cards"]}
    lang = lang_of(settings)
    sep = t(lang, "label_sep")
    in_cover = {str(g["id"]) for g in d.get("guide", [])}

    def line(c: dict[str, Any]) -> str:
        lede = c["lede"] or c["why"]
        cap = 48 if lang == "zh" else 110
        lede = lede if len(lede) <= cap else lede[: cap - 1] + "…"
        return f"• *{c['title_zh']}* — {lede}{t(lang, 'src_paren', src=short_name(c['sources'][0]['name']))}"

    blocks = []
    cover = [t(lang, "wa_head", md=month_day(lang, d["date"]), wd=weekday(lang, d["date"]))]
    if d.get("theme"):
        cover.append(f"_{d['theme']}_")
    if d.get("guide"):
        cover += ["", f"*{t(lang, 'one_minute')}*"]
        for n, g in enumerate(d["guide"], 1):
            c = cards.get(str(g["id"]))
            if c:
                cover.append(f"{n}. *{c['title_zh']}* — {g.get('judgment') or c['lede']}\n   {safe_url(c['sources'][0]['url'])}")
    blocks.append("\n".join(cover))

    for s_ in settings.sections:
        if s_.get("subsections"):
            subs = {x["key"]: x for x in s_["subsections"]}
            ai = [f"*{s_['emoji']} AI*"] + ([f"_{d['ai_theme']}_"] if d.get("ai_theme") else [])
            for g in s_.get("groups") or [{"name": "", "subs": list(subs)}]:
                for key in g["subs"]:
                    ids = [i for i in d["lineup"]["ai"].get(key, []) if i in cards and i not in in_cover]
                    if ids:
                        ai += ["", f"*{subs[key]['emoji']} {name(lang, subs[key])}*"] + [line(cards[i]) for i in ids]
            blocks.append("\n".join(ai))
            continue
        ids = [i for i in d["lineup"].get(s_["key"], []) if i in cards and i not in in_cover]
        if ids:
            blocks.append("\n".join([f"*{s_['emoji']} {name(lang, s_)}*"] + [line(cards[i]) for i in ids]))

    w = d.get("wrap") or {}
    close = [f"*{t(lang, 'closing')}*"]
    if w.get("take"):
        close.append(f"*{t(lang, 'take')}*{sep}{w['take']}")
    if w.get("calendar"):
        close += ["", f"*{t(lang, 'next')}*"] + [f"• {c.get('when', '')}{sep}{c['what']}" for c in w["calendar"]]
    if w.get("numbers"):
        close += ["", f"*{t(lang, 'numbers')}*"] + [f"• *{n['value']}*{sep}{n.get('what', '')}" for n in w["numbers"]]
    close += ["", t(lang, "wa_full")]
    blocks.append("\n".join(close))
    return [_wa(m) for m in _pack(blocks, max_chars, lang)]
