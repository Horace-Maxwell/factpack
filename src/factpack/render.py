"""Canonical digest JSON → Discord brief (≤N messages) and full Markdown."""
from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from .config import Settings
from .editorial import Plan, _numbers, _numbers_ok
from .process import Cluster
from .text import canonical_url, clean_llm_text

WEEKDAY = "一二三四五六日"


def confidence(c: Cluster) -> str:
    if len(c.domains) >= 2 or c.lead.tier == "official":
        return "H"
    return "M" if c.lead.tier in ("editorial", "aggregator") else "L"


def _title(card: dict[str, Any], c: Cluster) -> str:
    """The card's grounded title; else the triage title if its numbers are in the source headline/summary; else the
    source headline itself."""
    if card.get("title_zh"):
        return clean_llm_text(card["title_zh"], 120)
    src = f"{c.lead.title}\n{c.lead.summary or ''}"
    if c.title_zh and _numbers_ok(c.title_zh, _numbers(src)):
        return clean_llm_text(c.title_zh, 120)
    return clean_llm_text(c.lead.title, 200)


def build_digest(settings: Settings, day: str, plan: Plan, by_id: dict[str, Cluster], cards: dict[str, dict[str, Any]], meta: dict[str, Any]) -> dict[str, Any]:
    """Assemble the canonical digest. Every text field passes through clean_llm_text once more here, whatever path
    produced it (card writer, triage fallback, source headline), so no renderer or sender has to trust its input."""
    t = clean_llm_text
    subname = {s["key"]: s for s in settings.subsections("ai")}
    out_cards = []
    for rank, cid in enumerate(plan.ordered_ids(), 1):
        c, card = by_id[cid], cards.get(cid, {})
        srcs, seen = [], set()
        for i in sorted(c.items, key=lambda i: (i is not c.lead, -i.priority)):
            u = canonical_url(i.url)
            if u not in seen:
                seen.add(u)
                srcs.append({"name": t(i.source_name, 80), "url": i.url, "tier": i.tier})
        out_cards.append({
            "id": cid, "rank": rank, "section": c.section, "subsection": c.subsection,
            "subsection_name": subname.get(c.subsection, {}).get("name") if c.subsection else None,
            "title": t(c.lead.title, 200), "title_zh": _title(card, c),
            "lede": t(card.get("lede")), "body": t(card.get("body")),
            "why": t(card.get("why")), "context": t(card.get("context")), "next": t(card.get("next")),
            "perspectives": [{"source": t(p.get("source"), 40), "view": t(p.get("view"), 150)} if isinstance(p, dict)
                             else {"source": "", "view": t(p, 150)} for p in card.get("perspectives") or []],
            "breaking": t(card.get("breaking")), "upgrade": t(card.get("upgrade")),
            "followup": t(plan.followups.get(cid), 120), "importance": c.importance, "confidence": confidence(c),
            "n_domains": len(c.domains), "engagement": c.engagement, "published": c.published.isoformat(),
            "sources": srcs[:6], "quality": "llm" if card else "triage_only",
            "quote": t(card.get("quote")), "speaker": t(card.get("speaker"), 40),
            "dropped_facts": card.get("_dropped_facts", []),
        })
    return {
        "schema": "factpack.digest/v3", "date": day, "theme": t(plan.theme, 80), "ai_theme": t(plan.ai_theme, 80),
        "headline": plan.headline, "guide": [{"id": str(g.get("id")), "judgment": t(g.get("judgment"), 100)} for g in plan.guide],
        "risks": [t(x, 100) for x in plan.risks], "lineup": plan.lineup, "cards": out_cards, "meta": meta,
        "wrap": {"take": t(plan.take), "calendar": [{**c, "when": t(c.get("when"), 20), "what": t(c.get("what"), 80)} for c in plan.calendar],
                 "numbers": [{**n, "value": t(n.get("value"), 30), "what": t(n.get("what"), 40)} for n in plan.numbers]},
    }


# ------------------------------------------------------------------ Discord

def safe_url(url: str) -> str:
    """The original http(s) URL, escaped so it can't break out of Markdown link syntax; "" for anything else."""
    url = str(url or "").strip()
    if not url.lower().startswith(("http://", "https://")):
        return ""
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
    if c["section"] == "ai":
        return f"AI·{c.get('subsection_name') or ''}".rstrip("·")
    return {s["key"]: s["name"] for s in settings.sections}.get(c["section"], c["section"])


def discord_messages(settings: Settings, d: dict[str, Any]) -> list[str]:
    """Cover (一分钟版) → AI → 全球/金融/技术 → 收尾. The full .md is sent last by deliver."""
    cfg = settings["delivery"]["discord"]
    limit = cfg.get("max_messages", 10)
    for lede_chars in (60, 44, 32, 0):
        blocks = (_cover_blocks(settings, d) + _ai_blocks(settings, d, lede_chars)
                  + _section_blocks(settings, d, lede_chars) + _closing_blocks(d, settings.raw.get("brand", "FactPack")))
        msgs = _pack(blocks, cfg["max_chars"])
        if len(msgs) <= limit:
            break
    readable = re.sub(r"\]\(<[^>]+>\)|\]\([^)]+\)|[*`>#\-\[]", "", "".join(msgs))  # drop link targets & markup
    minutes = max(1, round(len(readable) / 600))
    return [m.replace("{MIN}", str(minutes)) for m in msgs]


def _cover_blocks(settings: Settings, d: dict[str, Any]) -> list[str]:
    cards = {c["id"]: c for c in d["cards"]}
    day = datetime.strptime(d["date"], "%Y-%m-%d")
    head = [f"## 📰 早报 · {d['date'][5:]} 周{WEEKDAY[day.weekday()]} · 约 {{MIN}} 分钟"]
    if d.get("theme"):
        head.append(f"> {d['theme']}")
    if d.get("guide"):
        head += ["", "**⚡ 一分钟版**"]
        for n, g in enumerate(d["guide"], 1):
            c = cards.get(str(g["id"]))
            if c:
                head.append(f"{n}. **{c['title_zh']}** — {g.get('judgment') or c['lede']} `{_tag(settings, c)}` {_link(c)}")
    return ["\n".join(head)]


def _ai_line(card: dict[str, Any], lede_chars: int) -> str:
    if card.get("quote") and lede_chars and card.get("subsection") == "people":
        q = re.sub(r"[（(][A-Za-z][^）)]*[）)]", "", card["quote"]).strip()  # brief shows the Chinese only
        q = q if len(q) <= 70 else q[:69] + "…"
        return f"- **{card['title_zh']}** — 「{q}」— {card.get('speaker', '')} {_link(card)}"
    return _line(card, lede_chars)


def _ai_blocks(settings: Settings, d: dict[str, Any], lede_chars: int) -> list[str]:
    cards = {c["id"]: c for c in d["cards"]}
    in_cover = {str(g["id"]) for g in d.get("guide", [])}
    sec = settings.section("ai")
    subs = {s["key"]: s for s in settings.subsections("ai")}
    head = [f"## {sec['emoji']} AI"]
    if d.get("ai_theme"):
        head.append(f"> {d['ai_theme']}")
    blocks = ["\n".join(head)]
    quiet = []
    for g in sec.get("groups") or [{"name": "", "subs": list(subs)}]:
        lines = [f"### {g['name']}"] if g["name"] else []
        for key in g["subs"]:
            all_ids = [i for i in d["lineup"]["ai"].get(key, []) if i in cards]
            ids = [i for i in all_ids if i not in in_cover]
            if not all_ids:
                quiet.append(f"{subs[key]['emoji']} {subs[key]['name']}")
            if not ids:
                continue
            lines.append(f"**{subs[key]['emoji']} {subs[key]['name']}**")
            lines += [_ai_line(cards[i], lede_chars) for i in ids]
        if len(lines) > 1:
            blocks.append("\n".join(lines))
    if quiet:
        blocks.append("-# 今日无重大进展：" + " · ".join(quiet))
    return blocks


def _section_blocks(settings: Settings, d: dict[str, Any], lede_chars: int) -> list[str]:
    cards = {c["id"]: c for c in d["cards"]}
    in_cover = {str(g["id"]) for g in d.get("guide", [])}
    blocks = []
    for sec in settings.sections:
        if sec["key"] == "ai":
            continue
        ids = [i for i in d["lineup"].get(sec["key"], []) if i in cards and i not in in_cover]
        if ids:
            blocks.append("\n".join([f"## {sec['emoji']} {sec['name']}"] + [_line(cards[i], lede_chars) for i in ids]))
    return blocks


def _closing_blocks(d: dict[str, Any], brand: str = "FactPack") -> list[str]:
    w = d.get("wrap") or {}
    lines = ["## 🧭 收尾"]
    if w.get("take"):
        lines.append(f"**今日判断**　{w['take']}")
    if w.get("calendar"):
        lines += ["**接下来**"] + [f"- `{c.get('when', '')}` {c['what']}" for c in w["calendar"]]
    if w.get("numbers"):
        lines += ["**今日数字**"] + [f"- **{n['value']}**　{n.get('what', '')}" for n in w["numbers"]]
    m = d["meta"]
    evo = m.get("evolve") or {}
    evo_txt = f" · 🧬 +{evo.get('sources_added', 0)} 源 / +{evo.get('people_added', 0)} 人物" if evo else ""
    lines.append(f"-# {brand} · {m.get('sources_ok')}/{m.get('sources_total')} 源 · {m.get('items_fresh')} 条候选 → "
                 f"{len(d['cards'])} 条入选{evo_txt} · ↪ 延续报道 · 完整版见下方附件")
    return ["\n".join(lines)]


def _pack(blocks: list[str], max_chars: int) -> list[str]:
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
                parts = [b] if len(b) <= max_chars else _split_lines(b, max_chars)
                for k, p in enumerate(parts):
                    if k:
                        msgs.append(cur)
                        cur = p
                    else:
                        cur = f"{cur}\n\n{p}" if cur else p
                continue
        # block does not fit: fill the remaining room with its first lines, carry the rest
        lines = b.split("\n")
        header = lines[0] + "（续）" if lines[0].startswith(("## ", "### ")) else ""
        head_part = []
        while lines and len(cur) + 2 + len("\n".join(head_part + [lines[0]])) <= max_chars:
            head_part.append(lines.pop(0))
        if len(head_part) >= 2:  # only split when at least a header + one item fit
            cur = f"{cur}\n\n" + "\n".join(head_part)
            rest = "\n".join(([header] if header else []) + lines)
        else:
            rest = "\n".join(head_part + lines)
        msgs.append(cur)
        parts = _split_lines(rest, max_chars) if len(rest) > max_chars else [rest]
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


def _split_lines(block: str, max_chars: int) -> list[str]:
    out, cur = [], ""
    lines = block.split("\n")
    header = lines[0] + "（续）" if lines and lines[0].startswith("## ") else ""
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
    """Full edition: 封面 → 一分钟版 → AI（分组/子栏目）→ 全球/金融/技术 → 收尾 → 采编脚注."""
    cards = {c["id"]: c for c in d["cards"]}
    day = datetime.strptime(d["date"], "%Y-%m-%d")
    counts = " · ".join(f"{s['name']} {len(d['lineup'][s['key']]) if s['key'] != 'ai' else sum(map(len, d['lineup']['ai'].values()))}"
                        for s in settings.sections)
    body_chars = sum(len(c.get("body", "")) + len(c.get("why", "")) + len(c["title_zh"]) for c in d["cards"])
    L = [f"# 早报 · {d['date']} 周{WEEKDAY[day.weekday()]}", "",
         f"<sub>约 {max(1, round(body_chars / 500))} 分钟读完 · {counts}</sub>", ""]
    if d.get("theme"):
        L += [f"> **今日一句话**　{d['theme']}", ""]
    if d.get("guide"):
        L += ["## ⚡ 一分钟版", ""]
        for n, g in enumerate(d["guide"], 1):
            c = cards.get(str(g["id"]))
            if c:
                L.append(f"{n}. **{c['title_zh']}** — {g.get('judgment') or c['lede']}（{_tag(settings, c)}）")
        L.append("")
    for sec in settings.sections:
        key = sec["key"]
        if key == "ai":
            L += [f"## {sec['emoji']} AI", ""]
            if d.get("ai_theme"):
                L += [f"> **AI 一句话**　{d['ai_theme']}", ""]
            subs = {x["key"]: x for x in settings.subsections("ai")}
            for g in sec.get("groups") or [{"name": "", "subs": list(subs)}]:
                if g["name"] and any(d["lineup"]["ai"].get(k) for k in g["subs"]):
                    L += [f"### {g['name']}", ""]
                for k in g["subs"]:
                    ids = [i for i in d["lineup"]["ai"].get(k, []) if i in cards]
                    if ids:
                        L += [f"#### {subs[k]['emoji']} {subs[k]['name']}", ""]
                        for i in ids:
                            L += _card_md(cards[i], level=5) + [""]
        else:
            ids = [i for i in d["lineup"].get(key, []) if i in cards]
            if ids:
                L += [f"## {sec['emoji']} {sec['name']}", ""]
                for i in ids:
                    L += _card_md(cards[i], level=4) + [""]
    w = d.get("wrap") or {}
    if w:
        L += ["## 🧭 收尾", ""]
        if w.get("take"):
            L += [f"**今日判断**　{w['take']}", ""]
        if w.get("calendar"):
            L += ["**接下来**", ""] + [f"- `{c.get('when', '')}` {c['what']}" for c in w["calendar"]] + [""]
        if w.get("numbers"):
            L += ["**今日数字**", ""] + [f"- **{n['value']}**　{n.get('what', '')}" for n in w["numbers"]] + [""]
    m = d["meta"]
    L += ["---", "", f"<sub>{settings.raw.get('brand', 'FactPack')} · {m.get('generated_at', '')} · {m.get('sources_ok')}/{m.get('sources_total')} 个信源 · "
          f"{m.get('items_fresh')} 条新鲜候选 → {len(d['cards'])} 条入选 · 模型 {settings['llm'].get('provider', 'LLM')}（{(m.get('llm') or {}).get('calls', 0)} 次调用）</sub>", ""]
    return "\n".join(L)


def _trust(c: dict[str, Any]) -> str:
    if c["confidence"] == "H":
        return "官方发布" if c["sources"] and c["sources"][0].get("tier") == "official" and c["n_domains"] < 2 else f"{c['n_domains']} 家来源印证"
    return "单一信源" if c["confidence"] == "M" else "社区信源，待核实"


def _card_md(c: dict[str, Any], level: int) -> list[str]:
    """Inverted pyramid: headline → 2–3 sentences of fact → one line of judgment → optional context/next → source line."""
    out = [f"{'#' * level} {c['title_zh']}", ""]
    if c["followup"]:
        out += [f"> ↪ {c['followup']}", ""]
    if c.get("quote"):
        out += [f"> 「{c['quote']}」—— {c.get('speaker', '')}", ""]
    body = c.get("body") or c.get("happened") or c["lede"]
    if body:
        out += [body, ""]
    labels = [("为什么重要", "why"), ("背景", "context"), ("接下来", "next")]
    lines = [f"**{label}**　{c[key]}" for label, key in labels if c.get(key)]
    if c.get("breaking"):
        lines.append(f"**破坏性变更**　{c['breaking']}；{c.get('upgrade', '')}")
    for p in c.get("perspectives") or []:
        src_, view = (p.get("source"), p.get("view")) if isinstance(p, dict) else ("", str(p))
        lines.append(f"**{src_ or '不同说法'}**　{view}")
    if lines:
        out += ["  \n".join(lines), ""]
    src = " · ".join(f"[{short_name(s['name'])}]({u})" if (u := safe_url(s.get("url", ""))) else short_name(s["name"])
                     for s in c["sources"][:4])
    checked = f" · ✂ 核验删去 {len(c['dropped_facts'])} 句（数字在来源中找不到）" if c.get("dropped_facts") else ""
    out.append(f"<sub>{src} · {_trust(c)} · {c['published'][5:10]}{checked}</sub>")
    return out


# ------------------------------------------------------------------ WhatsApp

def _wa(text: str) -> str:
    """Discord/Markdown → WhatsApp markup (*bold*, _italic_), no link syntax."""
    text = re.sub(r"\[([^\]]+)\]\(<?[^)>]+>?\)", r"\1", text)
    return text.replace("**", "*").replace("`", "")


def whatsapp_messages(settings: Settings, d: dict[str, Any], max_chars: int = 3500) -> list[str]:
    """Same order as Discord (封面 → AI → 全球/金融/技术 → 收尾); compact lines, links only for 一分钟版."""
    cards = {c["id"]: c for c in d["cards"]}
    day = datetime.strptime(d["date"], "%Y-%m-%d")
    in_cover = {str(g["id"]) for g in d.get("guide", [])}

    def line(c: dict[str, Any]) -> str:
        lede = c["lede"] or c["why"]
        lede = lede if len(lede) <= 48 else lede[:47] + "…"
        return f"• *{c['title_zh']}* — {lede}（{short_name(c['sources'][0]['name'])}）"

    blocks = []
    cover = [f"*📰 早报 · {d['date'][5:]} 周{WEEKDAY[day.weekday()]}*"]
    if d.get("theme"):
        cover.append(f"_{d['theme']}_")
    if d.get("guide"):
        cover += ["", "*⚡ 一分钟版*"]
        for n, g in enumerate(d["guide"], 1):
            c = cards.get(str(g["id"]))
            if c:
                cover.append(f"{n}. *{c['title_zh']}* — {g.get('judgment') or c['lede']}\n   {safe_url(c['sources'][0]['url'])}")
    blocks.append("\n".join(cover))

    sec = settings.section("ai")
    subs = {s["key"]: s for s in settings.subsections("ai")}
    ai = [f"*{sec['emoji']} AI*"] + ([f"_{d['ai_theme']}_"] if d.get("ai_theme") else [])
    for g in sec.get("groups") or [{"name": "", "subs": list(subs)}]:
        for key in g["subs"]:
            ids = [i for i in d["lineup"]["ai"].get(key, []) if i in cards and i not in in_cover]
            if ids:
                ai += ["", f"*{subs[key]['emoji']} {subs[key]['name']}*"] + [line(cards[i]) for i in ids]
    blocks.append("\n".join(ai))

    for s_ in settings.sections:
        if s_["key"] == "ai":
            continue
        ids = [i for i in d["lineup"].get(s_["key"], []) if i in cards and i not in in_cover]
        if ids:
            blocks.append("\n".join([f"*{s_['emoji']} {s_['name']}*"] + [line(cards[i]) for i in ids]))

    w = d.get("wrap") or {}
    close = ["*🧭 收尾*"]
    if w.get("take"):
        close.append(f"*今日判断*　{w['take']}")
    if w.get("calendar"):
        close += ["", "*接下来*"] + [f"• {c.get('when', '')}　{c['what']}" for c in w["calendar"]]
    if w.get("numbers"):
        close += ["", "*今日数字*"] + [f"• *{n['value']}*　{n.get('what', '')}" for n in w["numbers"]]
    close += ["", "_完整版（含全部原文链接）见下方附件_"]
    blocks.append("\n".join(close))
    return [_wa(m) for m in _pack(blocks, max_chars)]
