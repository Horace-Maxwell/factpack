"""Last pass over a built digest: the details a reader notices, fixed by rules (no model).

Runs after the cards are written and checked, so it can also be run on archived editions to see what it changes.
Found by reading a week of real editions:
- cards left hollow after the guards cut their facts, and writer chatter ("材料未提供正文") reaching the reader;
- fields used where they mean nothing ("破坏性变更" on a non-tech card, "不同说法" that do not differ, "接下来"
  repeating the body, quotes from someone the card is not about);
- the same story twice on one day, and stories from the last days shown again as if new;
- a one-minute version with only AI, or with yesterday's stories; calendar items already past or with no date;
- mixed spacing between Chinese and Latin text, duplicate outlet names.
"""
from __future__ import annotations

import re
from datetime import date, datetime
from typing import Any

from .grounding import numbers

TEXT_FIELDS = ("title_zh", "lede", "body", "why", "context", "next", "followup", "upgrade")
_SENT = re.compile(r"(?<=[。！？；])|(?<=[.!?])(?=\s+[A-Z0-9“\"(\[])")
# the writer talking about its inputs instead of the news
# the writer talking about its inputs instead of the news (not "法庭材料显示", not "materials science")
_CHATTER = re.compile(r"材料(?:中)?(?:未|没有)(?:提供|提及|说明|给出)|未提供正文|正文未|原文未(?:说明|提及|给出)|(?:同一份|这份)?速递(?:中|里)?(?:提到|显示)|"
                      r"尚未在材料|(?i:(?:the )?provided material|the excerpt (?:does not|doesn't)|not (?:stated|given) in the (?:material|excerpt))")
_DANGLING = re.compile(r"^(?:此举|同一份|报道称此举|此外|另外|同时|而且|并且|不过|但是|但|而|与此同时|Meanwhile|Also|However)")
_CONTRAST = re.compile(r"否认|反驳|质疑|不同|相反|却|但|而非|不认同|分歧|下调|上调|低于|高于|反对|谎言|斥|不一致|归因|不代表|出入|矛盾|"
                       r"(?i:denied|disputed|but|however|"
                       r"contradict|unlike|lower|higher|cut|raised|doubt)")
_CJK = r"[一-鿿]"


def bigrams(s: str) -> set[str]:
    s = re.sub(r"\s+", "", (s or "").lower())
    return {s[i:i + 2] for i in range(len(s) - 1)}


def jaccard(a: str, b: str) -> float:
    x, y = bigrams(a), bigrams(b)
    return len(x & y) / len(x | y) if x and y else 0.0


def contained(part: str, whole: str) -> float:
    """Share of `part`'s character pairs that also occur in `whole`."""
    x, y = bigrams(part), bigrams(whole)
    return len(x & y) / len(x) if x else 0.0


# one name per company, as the writer's own rules ask (company names stay in English; token in lower case)
_NAMES = [(re.compile(r"谷歌(?=[A-Za-z0-9])"), "Google "), (re.compile(r"谷歌"), "Google"), (re.compile(r"(?<![A-Za-z])Token(?![A-Za-z])"), "token")]


def named(text: str) -> str:
    for rx, to in _NAMES:
        text = rx.sub(to, text)
    return text


def spaced(text: str) -> str:
    """One space between Chinese and Latin letters or digits ("增长 48%", "OpenAI 发布"), as the demo and most Chinese
    tech writing do; nothing else is touched."""
    if not text:
        return text
    text = re.sub(rf"({_CJK})([A-Za-z0-9$@#(])", r"\1 \2", text)
    text = re.sub(rf"([A-Za-z0-9%)])({_CJK})", r"\1 \2", text)
    return re.sub(r"[ \t]{2,}", " ", text)


def _models(title: str) -> set[str]:
    """Distinctive names in a headline: Latin tokens with a digit ("M4", "Qwen4-35B-A3B", "GPT-6.3")."""
    return {t.lower() for t in re.findall(r"[A-Za-z][A-Za-z0-9.+-]*\d[A-Za-z0-9.+-]*|\d+[A-Za-z][A-Za-z0-9.+-]*", title or "")
            if len(t) >= 2 and not re.fullmatch(r"q[1-4]|h[12]|\d+(?:\.\d+)?(?:[a-z]{1,2}|nm|gb|tb|[a-z]-a)", t.lower())}


def _sentences(text: str) -> list[str]:
    return [x for x in _SENT.split(text or "") if x.strip()]


# ------------------------------------------------------------------ per card

def tidy_card(c: dict[str, Any], lang: str = "zh") -> list[str]:
    """Fix one card in place; returns what was changed (for the edition's meta)."""
    done = []
    for key in ("body", "why", "context", "next", "lede"):
        parts = _sentences(c.get(key) or "")
        kept = [p for p in parts if not _CHATTER.search(p)]
        if len(kept) != len(parts):
            c[key] = "".join(kept).strip()
            done.append(f"chatter:{key}")
    if c.get("section") != "tech" and (c.get("breaking") or c.get("upgrade")):
        c["breaking"], c["upgrade"] = "", ""
        done.append("breaking_off_tech")
    elif c.get("breaking") and not (c.get("upgrade") or "").strip():
        c["breaking"] = ""
        done.append("breaking_without_upgrade")
    if c.get("next") and c.get("body") and contained(c["next"], c["body"]) >= 0.6:
        c["next"] = ""
        done.append("next_repeats_body")
    persp = c.get("perspectives") or []
    if persp:
        body_nums = {n.value for n in numbers(c.get("body") or "") if n.checked}

        def differs(p: Any) -> bool:
            """Kept unless it only repeats the body: a contrast word, a number the body lacks, or new wording."""
            view = p.get("view", "") if isinstance(p, dict) else str(p)
            own = {n.value for n in numbers(view) if n.checked}
            return bool(_CONTRAST.search(view)) or bool(own - body_nums) or contained(view, c.get("body") or "") < 0.6
        if not any(differs(p) for p in persp):
            c["perspectives"] = []
            done.append("perspectives_not_different")
    q, who = c.get("quote") or "", (c.get("speaker") or "").strip()
    if q:
        name = re.split(r"[，,（(]", who)[0].strip() if who else ""
        zh_q = re.sub(r"[（(][A-Za-z][^）)]*[）)]", "", q)
        # dropped: no speaker, a cut-off speaker, or a quote that only repeats the body or the headline. Whether the
        # speaker belongs to the story is left to the writer: outside experts are quoted on purpose.
        repeats = max(contained(zh_q, c.get("body") or ""), contained(zh_q, c.get("title_zh") or ""))
        if name and "…" in who and "…" not in name:
            c["speaker"] = name  # a role cut off mid-word: the name alone reads better
            done.append("speaker_trimmed")
        if not name or "…" in name or repeats >= 0.7:
            c["quote"], c["speaker"] = "", ""
            done.append("quote_dropped")
    seen, srcs = set(), []
    for s in c.get("sources") or []:
        k = (s.get("name") or "").strip().lower()
        if not k or k not in seen:  # an unnamed source is kept: renderers need at least one
            seen.add(k)
            srcs.append(s)
    if srcs and len(srcs) != len(c.get("sources") or []):
        c["sources"] = srcs
        done.append("duplicate_outlets")
    if lang == "zh":  # spacing and the name table are Chinese-edition rules
        for key in TEXT_FIELDS:
            if c.get(key):
                c[key] = spaced(named(c[key]))
        for e in c.get("evidence") or []:
            e["sentence"] = spaced(e.get("sentence", ""))
        c["perspectives"] = [{**p, "view": spaced(p.get("view", ""))} if isinstance(p, dict) else spaced(str(p))
                             for p in c.get("perspectives") or []]
    return done


def hollow(c: dict[str, Any], lang: str = "zh") -> bool:
    """A card with nothing left to read: a written card whose body is gone or starts mid-thought."""
    if c.get("quality") == "triage_only":
        return False
    body = (c.get("body") or "").strip()
    if lang == "en":
        return len(re.findall(r"[A-Za-z0-9]+", body)) < 4 or bool(_DANGLING.match(body))
    size = len(re.findall(_CJK, body)) + len(re.findall(r"[A-Za-z0-9]+", body)) * 2
    if size < 6:  # short but complete ("同期裁员人数下降。") stays
        return True
    return bool(_DANGLING.match(body))


def chinese_title(c: dict[str, Any]) -> bool:
    """A Chinese edition whose card fell back to an English source headline: use the card's Chinese lede instead when
    it reads as a headline (short, no full stop inside). Returns True when it changed the title."""
    title, lede = c.get("title_zh") or "", (c.get("lede") or "").strip().rstrip("。")
    if re.search(_CJK, title) or not re.search(_CJK, lede) or len(lede) > 40 or "。" in lede:
        return False
    c["title_zh"] = lede
    return True


# ------------------------------------------------------------------ across cards and days

def _remove(d: dict[str, Any], cid: str) -> None:
    d["cards"] = [c for c in d["cards"] if str(c["id"]) != cid]
    lineup = d.get("lineup") or {}
    for key, v in lineup.items():
        if isinstance(v, dict):
            for sub in v:
                v[sub] = [i for i in v[sub] if str(i) != cid]
        elif isinstance(v, list):
            lineup[key] = [i for i in v if str(i) != cid]
    d["guide"] = [g for g in d.get("guide") or [] if str(g.get("id")) != cid]
    if d.get("headline") == cid:
        d["headline"] = d["guide"][0]["id"] if d["guide"] else ""


def same_day_duplicates(cards: list[dict[str, Any]]) -> list[str]:
    """Ids to drop: a later, less important card about the same model/product, or with a near-identical headline."""
    drop: list[str] = []
    order = sorted(cards, key=lambda c: (-(c.get("importance") or 0), c.get("rank") or 0))
    kept: list[dict[str, Any]] = []
    for c in order:
        t = c.get("title_zh") or ""
        dup = any(jaccard(t, k.get("title_zh") or "") >= 0.5 or
                  (_models(t) & _models(k.get("title_zh") or "") and jaccard(t, k.get("title_zh") or "") >= 0.3)
                  for k in kept)
        (drop if dup else kept).append(str(c["id"]) if dup else c)
    return drop


def follow_up(c: dict[str, Any], recent: list[tuple[str, dict[str, Any]]], lang: str = "zh") -> tuple[str, str]:
    """("label", "") when the card continues a story delivered in the last days, ("drop", "") when it repeats one with
    nothing new (near-identical headline within 3 days and no number the earlier card lacked), ("", "") otherwise."""
    from .i18n import t
    title = str(c.get("title_zh") or "")
    best: tuple[float, str, dict[str, Any]] | None = None
    for day, old in recent:
        ot = str(old.get("title_zh") or old.get("title") or "")
        sim = jaccard(title, ot)
        if _models(title) & _models(ot):
            sim = max(sim, 0.5 if sim >= 0.25 else sim)
        if sim >= 0.5 and (best is None or sim > best[0]):
            best = (sim, day, old)
    if not best:
        return "", ""
    sim, day, old = best
    old_text = " ".join(str(old.get(k) or "") for k in ("title_zh", "title", "body", "lede", "why"))
    new_nums = {n.value for n in numbers(" ".join(str(c.get(k) or "") for k in ("title_zh", "body"))) if n.checked}
    old_nums = {n.value for n in numbers(old_text, claim=False)}
    try:
        recent_day = (date.fromisoformat(str(c.get("published"))[:10]) - date.fromisoformat(day)).days <= 3
    except ValueError:
        recent_day = False  # unknown date: label, never drop
    if sim >= 0.7 and recent_day and not (new_nums - old_nums):
        return "drop", ""
    return "label", t(lang, "followup_dated", day=day[5:], h=(old.get("title_zh") or old.get("title") or "")[:60])


_RELATIVE = re.compile(r"本周|下周|周[一二三四五六日天]|月底|月初|月中|近期|即将|近日|明天|今天|今晚|稍后|年内|年底|"
                       r"(?i:this week|next week|later|soon|monday|tuesday|wednesday|thursday|friday|saturday|sunday|"
                       r"end of (?:the )?month|tomorrow|today)")


def _when(when: str, today: date) -> tuple[date, str] | None:
    """(the date, how to show it): a full date shows as MM-DD (or YYYY-MM-DD in another year), a month as YYYY-MM."""
    m = re.search(r"(20\d\d)[-/.年](\d{1,2})[-/.月](\d{1,2})", when) or None
    if m:
        return _dated(int(m.group(1)), int(m.group(2)), int(m.group(3)), today)
    elif (mm := re.fullmatch(r"\s*(20\d\d)[-/.年](\d{1,2})月?(?:底|初|中|上旬|中旬|下旬)?\s*", when)):
        y, mo = int(mm.group(1)), int(mm.group(2))
        try:
            last = date(y + (mo == 12), mo % 12 + 1, 1)  # a month counts until it ends
            return last, f"{y}-{mo:02d}"
        except ValueError:
            return None
    else:
        m = re.search(r"(\d{1,2})[-/.月](\d{1,2})", when)
        e = _EN_DATE.search(when)
        if m:
            mo, dd = int(m.group(1)), int(m.group(2))
        elif e:
            mo, dd = _MONTHS[e.group(1)[:3].lower()], int(e.group(2))
            if e.group(3):
                return _dated(int(e.group(3)), mo, dd, today)
        else:
            return None
        y = today.year
        try:
            if (date(y, mo, dd) - today).days < -30:
                y += 1  # "03-15" in a December edition is next year
        except ValueError:
            return None
    return _dated(y, mo, dd, today)


_MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov",
                                        "dec"), 1)}
_EN_DATE = re.compile(r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?"
                      r"(?:,?\s+(20\d\d))?", re.I)


def _dated(y: int, mo: int, dd: int, today: date) -> tuple[date, str] | None:
    try:
        d = date(y, mo, dd)
    except ValueError:
        return None
    return d, d.strftime("%m-%d") if d.year == today.year else d.isoformat()


def tidy_calendar(cal: list[dict[str, Any]], today: date) -> list[dict[str, Any]]:
    """Dated, future items only, in date order; "本周五", "月底" and the like are dropped."""
    out = []
    for item in cal:
        when = str(item.get("when") or "")
        parsed = _when(when, today)
        if parsed is None or parsed[0] < today:  # an event later today still counts
            continue
        d, shown = parsed
        out.append((d, {**item, "when": shown, "what": spaced(str(item.get("what") or ""))}))
    return [x for _, x in sorted(out, key=lambda p: p[0])]


def polish(d: dict[str, Any], recent: list[tuple[str, dict[str, Any]]] | None = None,
           recent_numbers: set[str] | None = None, lang: str = "zh", min_guide: int = 5) -> dict[str, Any]:
    """Fix `d` in place and record what changed in d["meta"]["polish"]. `recent` = (day, card) from editions
    delivered in the last days; `recent_numbers` = their 今日数字 values."""
    log: dict[str, Any] = {"tidied": {}, "hollow": [], "same_day": [], "repeat_dropped": [], "followups": [],
                           "guide": [], "calendar_dropped": 0, "numbers_dropped": 0}
    for c in d["cards"]:
        for what in tidy_card(c, lang):
            log["tidied"][what] = log["tidied"].get(what, 0) + 1
    for c in d["cards"]:
        if lang == "zh" and chinese_title(c):
            log["tidied"]["english_title_replaced"] = log["tidied"].get("english_title_replaced", 0) + 1
    for c in list(d["cards"]):
        if hollow(c, lang):
            log["hollow"].append(c.get("title_zh", "")[:40])
            _remove(d, str(c["id"]))
    for cid in same_day_duplicates(d["cards"]):
        log["same_day"].append(next((c.get("title_zh", "")[:40] for c in d["cards"] if str(c["id"]) == cid), cid))
        _remove(d, cid)
    if recent:
        for c in list(d["cards"]):
            if c.get("followup"):
                continue
            verdict, label = follow_up(c, recent, lang)
            if verdict == "drop":
                log["repeat_dropped"].append(c.get("title_zh", "")[:40])
                _remove(d, str(c["id"]))
            elif verdict == "label":
                c["followup"] = label
                log["followups"].append(c.get("title_zh", "")[:40])
    _fix_guide(d, log, min_guide)
    w = d.get("wrap") or {}
    if w.get("calendar") is not None:
        try:
            today = date.fromisoformat(d["date"])
        except (KeyError, ValueError):
            today = datetime.now().date()
        before = len(w["calendar"])
        w["calendar"] = tidy_calendar(w["calendar"], today)
        log["calendar_dropped"] = before - len(w["calendar"])
    if w.get("numbers") and recent_numbers:
        before = len(w["numbers"])
        w["numbers"] = [n for n in w["numbers"] if re.sub(r"\s+", "", str(n.get("value"))) not in recent_numbers]
        log["numbers_dropped"] = before - len(w["numbers"])
    for key in ("theme", "ai_theme"):
        if d.get(key):
            # a line cut off with "…" says less than no line
            d[key] = "" if d[key].rstrip().endswith(("…", "...")) else spaced(named(d[key]))
    if w.get("take"):
        w["take"] = spaced(w["take"])
    for g in d.get("guide") or []:
        if g.get("judgment"):
            g["judgment"] = spaced(g["judgment"])
    d.setdefault("meta", {})["polish"] = log
    return d


def _fix_guide(d: dict[str, Any], log: dict[str, Any], want: int) -> None:
    """The one-minute version: today's biggest stories, not yesterday's; at least one from the world or markets when
    the edition has any; filled to `want` lines from the most important cards."""
    cards = {str(c["id"]): c for c in d["cards"]}
    guide = [g for g in d.get("guide") or [] if str(g.get("id")) in cards]
    fresh = [g for g in guide if not cards[str(g["id"])].get("followup")]
    if len(fresh) != len(guide):
        log["guide"].append(f"follow-ups moved out: {len(guide) - len(fresh)}")
    guide = fresh
    ranked = sorted(cards.values(), key=lambda c: (-(c.get("importance") or 0), -(c.get("n_domains") or 0), c.get("rank") or 0))
    used = {str(g["id"]) for g in guide}
    if not any(cards[str(g["id"])].get("section") in ("global", "finance") for g in guide):
        world = next((c for c in ranked if c.get("section") in ("global", "finance") and not c.get("followup")), None)
        if world:
            if len(guide) >= want:
                guide = guide[:want - 1]
            guide.append({"id": str(world["id"]), "judgment": world.get("lede") or ""})
            used.add(str(world["id"]))
            log["guide"].append("world/markets story added")
    for c in ranked:
        if len(guide) >= want:
            break
        if str(c["id"]) not in used and not c.get("followup") and c.get("quality") != "triage_only":
            guide.append({"id": str(c["id"]), "judgment": c.get("lede") or ""})
            used.add(str(c["id"]))
            log["guide"].append("filled")
    d["guide"] = guide
    head = str(d.get("headline") or "")
    if guide and (head not in cards or cards[head].get("followup") or head not in {str(g["id"]) for g in guide}):
        d["headline"] = str(guide[0]["id"])  # the headline is today's first story, never a follow-up
        log["guide"].append("headline moved")
