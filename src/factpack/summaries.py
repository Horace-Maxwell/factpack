"""Weekly / monthly summaries for the archive repo .

  uv run factpack summaries [--period 2026-W45 | 2026-10] [--no-llm] [--force] [--no-push]

Also runs automatically at the end of every `factpack archive`: each complete ISO week / calendar month that
ended after the v1 freeze and has no summary yet (or still has the LLM-pending marker) is written to
  summaries/weekly/YYYY-Www.md
  summaries/monthly/YYYY-MM.md
continuing the v1 series in the same folder. v1 files (≤ 2026-W41, ≤ 2026-09) are in data/manifest.json and are
never rewritten. Days before V3_START are read from the frozen v1 data/stories/ so the transition week/month is
complete.

The skeleton (daily themes, AI sub-section heat, sources, deep-read list, forward calendar) is a pure function of
the archived days. The narrative comes from the editor model in JSON mode, using only the archived cards; once it
is accepted it is marked `<!-- llm:done -->` and kept verbatim on later runs.
"""
from __future__ import annotations

import calendar
import json
import logging
import re
from dataclasses import dataclass, field
from datetime import date as Date
from datetime import timedelta
from pathlib import Path
from typing import Any

from .config import Settings

log = logging.getLogger("factpack.summaries")

V3_START = Date(2026, 10, 15)
FIRST_V3_PERIOD_END = Date(2026, 10, 12)  # W41 / 2026-09 and earlier are v1 files (manifest-pinned)
SECTION_LABEL = {"ai": "AI", "global": "全球", "finance": "金融", "tech": "技术"}
SECTION_ORDER = ("ai", "global", "finance", "tech")
WEEKDAY = "一二三四五六日"
LLM_DONE = "<!-- llm:done -->"
LLM_PENDING = "<!-- llm:pending -->"
LLM_PENDING_NOTE = "> 综述待生成（模型暂不可用，下次归档时自动补写）。"
DEEP_READ = {"weekly": 5, "monthly": 8}
NARRATIVE_ITEMS_PER_DAY = {"weekly": 14, "monthly": 6}
MAX_INPUT_CHARS = 26000


# ---------------------------------------------------------------- periods


def iso_week_key(day: Date) -> str:
    y, w, _ = day.isocalendar()
    return f"{y}-W{w:02d}"


def period_range(key: str) -> tuple[str, Date, Date]:
    m = re.fullmatch(r"(\d{4})-W(\d{2})", key)
    if m:
        start = Date.fromisocalendar(int(m.group(1)), int(m.group(2)), 1)
        return "weekly", start, start + timedelta(days=6)
    m = re.fullmatch(r"(\d{4})-(\d{2})", key)
    if m:
        y, mo = int(m.group(1)), int(m.group(2))
        return "monthly", Date(y, mo, 1), Date(y, mo, calendar.monthrange(y, mo)[1])
    raise ValueError(f"unknown period key: {key!r} (expected 2026-W45 or 2026-10)")


def previous_key(key: str) -> str:
    kind, start, _ = period_range(key)
    prev = start - timedelta(days=1)
    return iso_week_key(prev) if kind == "weekly" else f"{prev.year:04d}-{prev.month:02d}"


def summary_rel(key: str) -> str:
    kind, _, _ = period_range(key)
    return f"summaries/{kind}/{key}.md"


def complete_keys(today: Date) -> list[str]:
    """Every week / month that ended before `today` and after the v1 series stopped, oldest first."""
    keys = []
    start = Date.fromisocalendar(*FIRST_V3_PERIOD_END.isocalendar()[:2], 1)
    while start + timedelta(days=6) < today:
        keys.append(iso_week_key(start))
        start += timedelta(days=7)
    month = Date(V3_START.year, V3_START.month, 1)
    while True:
        end = Date(month.year, month.month, calendar.monthrange(month.year, month.month)[1])
        if end >= today:
            break
        keys.append(f"{month.year:04d}-{month.month:02d}")
        month = end + timedelta(days=1)
    return keys


# ---------------------------------------------------------------- day records (v3 + frozen v1)


@dataclass
class Card:
    section: str
    title: str
    why: str
    importance: float
    sources: list[str]
    subsection: str = ""
    subsection_name: str = ""
    entity: str = ""  # v1 only (v3 entities are matched by alias in site.py)
    theme: str = ""   # v1 theme; v3 → sub-section name
    match_text: str = ""  # extra text for entity matching (original title, lede)


@dataclass
class DayRecord:
    date: str
    theme: str
    take: str
    headline: str
    link: str  # repo-relative path of the day's full digest
    cards: list[Card]
    calendar: list[dict[str, str]] = field(default_factory=list)


def _v3_record(d: dict[str, Any]) -> DayRecord:
    day = d["date"]
    cards = []
    by_id = {}
    for c in d.get("cards", []):
        card = Card(section=c.get("section") or "", title=c.get("title_zh") or c.get("title") or "",
                    why=c.get("why") or c.get("lede") or "", importance=float(c.get("importance") or 0),
                    sources=[s.get("name", "") for s in c.get("sources") or [] if s.get("name")],
                    subsection=c.get("subsection") or "", subsection_name=c.get("subsection_name") or "",
                    theme=c.get("subsection_name") or "",
                    match_text=f"{c.get('title') or ''} {c.get('lede') or ''}")
        cards.append(card)
        by_id[c.get("id")] = card
    head = by_id.get(d.get("headline"))
    wrap = d.get("wrap") or {}
    return DayRecord(date=day, theme=d.get("theme") or "", take=wrap.get("take") or "",
                     headline=head.title if head else "", link=f"v3/digests/{day[:4]}/{day[5:7]}/{day}.md",
                     cards=cards, calendar=[x for x in wrap.get("calendar") or [] if x.get("what")])


def _v1_record(d: dict[str, Any], include_trend: bool = False) -> DayRecord:
    day = d["date"]
    cards = []
    for s in d.get("stories", []):
        if s.get("lane") not in SECTION_LABEL and not (include_trend and s.get("lane") == "trend"):
            continue  # v1 "trend" lane has no v3 equivalent
        rank = int(s.get("rank") or 10)
        cards.append(Card(section=s["lane"], title=s.get("title_zh") or s.get("title") or "",
                          why=s.get("why") or s.get("happened") or "", importance=max(10.0 - rank, 0.0),
                          sources=[x.get("name", "") for x in s.get("sources") or [] if x.get("name")],
                          entity=s.get("entity") or "", theme=s.get("theme") or ""))
    top = next((c for c in cards if c.section == "ai"), cards[0] if cards else None)
    return DayRecord(date=day, theme="", take="", headline=top.title if top else "",
                     link=f"digests/{day[:4]}/{day[5:7]}/{day}-ai-news.md", cards=cards)


def load_records(repo: Path, start: Date, end: Date, include_trend: bool = False) -> list[DayRecord]:
    out = []
    day = start
    while day <= end:
        iso = day.isoformat()
        v3 = repo / "v3" / "days" / iso[:4] / iso[5:7] / f"{iso}.json"
        v1 = repo / "data" / "stories" / iso[:4] / iso[5:7] / f"{iso}.json"
        try:
            if v3.exists():
                out.append(_v3_record(json.loads(v3.read_text(encoding="utf-8"))))
            elif day < V3_START and v1.exists():
                out.append(_v1_record(json.loads(v1.read_text(encoding="utf-8")), include_trend))
        except (ValueError, KeyError) as exc:
            log.warning("summaries: unreadable day %s: %s", iso, exc)
        day += timedelta(days=1)
    return out


# ---------------------------------------------------------------- narrative (LLM, JSON mode)

SYSTEM = (
    "你是一位资深科技与财经新闻主编，为一位私人读者写周期综述。只依据给定条目写作，不引入条目之外的事实、数字或判断；"
    "不输出 URL；简体中文；一句一个观点，先结论后原因；专有名词和产品名保留英文，不要把 token 译成代币、"
    "不要把 agent 译成特工。只输出 JSON。"
)


def narrative_prompt(kind: str, start: Date, end: Date, records: list[DayRecord], previous: str) -> str:
    label = "本周" if kind == "weekly" else "本月"
    per_day = NARRATIVE_ITEMS_PER_DAY[kind]
    lines = []
    for r in records:
        head = f"## {r.date}"
        if r.theme:
            head += f" 主题：{r.theme}"
        lines.append(head)
        if r.take:
            lines.append(f"当日判断：{r.take}")
        for c in sorted(r.cards, key=lambda c: -c.importance)[:per_day]:
            why = c.why[:140]
            src = c.sources[0] if c.sources else ""
            lines.append(f"- [{SECTION_LABEL.get(c.section, c.section)}] {c.title} — {why}（{src}）")
    body = "\n".join(lines)
    if len(body) > MAX_INPUT_CHARS:
        body = body[:MAX_INPUT_CHARS].rsplit("\n", 1)[0]
    prev = f"上一时段综述（只用于判断“变化”，不要复述）：\n{previous}\n\n" if previous else ""
    return (
        f"时段：{start.isoformat()} 至 {end.isoformat()}（{label}）。下面是这段时间每日早报中按重要度筛选的条目。\n\n"
        f"{prev}条目：\n{body}\n\n"
        "输出 JSON：{\n"
        f'  "main_lines": [3–5 条，每条不超过 70 字，概括{label}最重要的主线及其演变],\n'
        '  "changes": [恰好 3 条，每条一句，指出与上一时段相比真正变化的地方；没有上一时段信息或条目不足时写“条目不足以判断”],\n'
        '  "follow_ups": [3–5 条，每条以“看”开头，写清要跟进的对象和信号],\n'
        '  "one_liner": "一句话总结，不超过 45 字"\n'
        "}"
    )


def narrative_ok(n: Any) -> bool:
    if not isinstance(n, dict):
        return False
    try:
        lists = [n["main_lines"], n["changes"], n["follow_ups"]]
        one = n["one_liner"]
    except KeyError:
        return False
    if not all(isinstance(x, list) and x and all(isinstance(i, str) and i.strip() for i in x) for x in lists):
        return False
    if not isinstance(one, str) or not one.strip():
        return False
    text = json.dumps(n, ensure_ascii=False)
    return "http" not in text.lower() and 150 <= len(text) <= 8000 and 2 <= len(n["main_lines"]) <= 6


def render_narrative(kind: str, n: dict[str, Any], model: str) -> str:
    label = "本周" if kind == "weekly" else "本月"
    out = [f"### {label}主线", ""]
    for x in n["main_lines"]:
        out += [x.strip(), ""]
    out += ["### 三大变化", ""]
    for x in n["changes"][:3]:
        out += [x.strip(), ""]
    out += ["### 值得继续跟进", ""]
    for x in n["follow_ups"][:5]:
        out += [x.strip(), ""]
    out += ["### 一句话总结", "", n["one_liner"].strip(), "",
            f"<sub>由 {model} 依据本页条目生成，未引入外部信息。</sub>"]
    return "\n".join(out)


_NARR_RE = re.compile(r"## (?:本周|本月)综述（AI 撰写）\n\n(.*?)\n\n" + re.escape(LLM_DONE), re.S)


def existing_narrative(text: str) -> str | None:
    m = _NARR_RE.search(text)
    return m.group(1).strip() if m else None


def previous_digest(repo: Path, key: str) -> str:
    """主线 + 一句话总结 of the previous period's summary (v1 or v3 format), for the 'changes' section."""
    p = repo / summary_rel(previous_key(key))
    if not p.exists():
        return ""
    narr = existing_narrative(p.read_text(encoding="utf-8")) or ""
    narr = re.sub(r"### 值得继续跟进.*?(?=### 一句话总结|\Z)", "", narr, flags=re.S)
    narr = re.sub(r"<sub>.*?</sub>", "", narr, flags=re.S)
    return narr.strip()[:2500]


# ---------------------------------------------------------------- skeleton


def _cell(s: str, limit: int = 0) -> str:
    s = re.sub(r"\s+", " ", (s or "").replace("|", "｜")).strip()
    return s[: limit - 1] + "…" if limit and len(s) > limit else s


def _top(items: list[str], n: int) -> list[tuple[str, int]]:
    counts: dict[str, int] = {}
    for i in items:
        if i:
            counts[i] = counts.get(i, 0) + 1
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:n]


def render_summary(key: str, records: list[DayRecord], narrative: str | None, earnings: list[str]) -> str:
    kind, start, end = period_range(key)
    label = "本周" if kind == "weekly" else "本月"
    title = (f"{start.isocalendar()[0]} 年第 {int(key[-2:])} 周周报" if kind == "weekly"
             else f"{start.year} 年 {start.month:02d} 月月报")
    cards = [c for r in records for c in r.cards]
    n = {k: sum(1 for c in cards if c.section == k) for k in SECTION_ORDER}
    up = "../../"
    out = [f"# {title}（{start.isoformat()} → {end.isoformat()}）", "",
           f"> 覆盖 {len(records)} 天 · {len(cards)} 条 · " + " / ".join(f"{SECTION_LABEL[k]} {n[k]}" for k in SECTION_ORDER),
           "", f"## {label}综述（AI 撰写）", ""]
    if narrative:
        out += [narrative.strip(), "", LLM_DONE]
    else:
        out += [LLM_PENDING, LLM_PENDING_NOTE]

    out += ["", "## 每日主题", ""]
    for r in records:
        d = Date.fromisoformat(r.date)
        main = r.theme or r.headline or "—"
        line = f"- {r.date[5:]}（周{WEEKDAY[d.weekday()]}）— {_cell(main, 110)}"
        if r.theme and r.headline:
            line += f" · 头条：{_cell(r.headline, 60)}"
        out.append(line + f" （[早报]({up}{r.link})）")

    subs = _top([c.subsection_name or c.subsection for c in cards if c.section == "ai"], 12)
    srcs = _top([c.sources[0] for c in cards if c.sources], 12)
    out += ["", "## AI 分栏热度 / 高频来源", "", "| AI 分栏 | 条数 | 来源 | 次数 |", "|---|---|---|---|"]
    for i in range(max(len(subs), len(srcs), 1)):
        a = subs[i] if i < len(subs) else ("", "")
        b = srcs[i] if i < len(srcs) else ("", "")
        out.append(f"| {_cell(a[0])} | {a[1]} | {_cell(b[0])} | {b[1]} |")

    top_n = DEEP_READ[kind]
    out += ["", f"## 深读清单（每版块重要度前 {top_n}）", ""]
    for sec in SECTION_ORDER:
        ranked = sorted(((c.importance, r.date, c, r.link) for r in records for c in r.cards if c.section == sec),
                        key=lambda t: (-t[0], t[1]))[:top_n]
        if not ranked:
            continue
        out += [f"### {SECTION_LABEL[sec]}", ""]
        for _, day, c, link in sorted(ranked, key=lambda t: t[1]):
            why = _cell(c.why, 110)
            out.append(f"- {day[5:]} · [{_cell(c.title, 80)}]({up}{link})" + (f" — {why}" if why else ""))
        out.append("")

    cal = forward_calendar(records, end)
    if cal:
        out += ["## 前瞻日历（各日早报汇总）", ""]
        out += [f"- {_cell(x.get('when') or '待定', 30)}　{_cell(x['what'], 100)}" for x in cal[:15]]
        out.append("")

    if earnings:
        out += ["## 财报预览", ""]
        out += [f"- [{Path(p).stem.replace('-weekly-earnings', '')} 周度财报预览]({up}{p})" for p in earnings]
        out.append("")
    return "\n".join(out).rstrip() + "\n"


_RELATIVE_WHEN = re.compile(r"小时|今天|今日|今晚|明天|明日|本周|下周|近期|未来|\d+\s*天内|待定")


def _when_date(when: str, year: int) -> Date | None:
    m = re.search(r"(?:(\d{4})[-/年])?(\d{1,2})[-/月](\d{1,2})", when)
    if not m:
        return None
    try:
        return Date(int(m.group(1) or year), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def forward_calendar(records: list[DayRecord], end: Date, limit: int = 15) -> list[dict[str, str]]:
    """Dated items after `end` (sorted) then undated-but-absolute ones (月/年底/季度); drops past and relative ones."""
    seen: set[str] = set()
    dated, vague = [], []
    for r in records:
        for x in r.calendar:
            k = re.sub(r"\s+", "", x["what"])
            when = (x.get("when") or "").strip()
            if k in seen or not when or _RELATIVE_WHEN.search(when):
                continue
            seen.add(k)
            d = _when_date(when, end.year)
            if d is None:
                vague.append(x)
            elif d > end:
                dated.append((d, x))
    return ([x for _, x in sorted(dated, key=lambda t: t[0])] + vague)[:limit]


def earnings_files(repo: Path, start: Date, end: Date) -> list[str]:
    files = []
    for p in sorted((repo / "v3" / "weekly").glob("*/*-weekly-earnings.md")):
        try:
            d = Date.fromisoformat(p.name[:10])
        except ValueError:
            continue
        if start <= d <= end:
            files.append(str(p.relative_to(repo)))
    return files


# ---------------------------------------------------------------- driver


@dataclass
class Outcome:
    key: str
    days: int
    written: bool
    llm: str  # kept | generated | failed | skipped | empty


def build(repo: Path, key: str, llm: Any | None, model: str, force: bool = False) -> tuple[str | None, Outcome]:
    """Returns (markdown or None, outcome). `llm` is a factpack.llm.LLM (or None for skeleton only)."""
    kind, start, end = period_range(key)
    records = load_records(repo, start, end)
    if not records:
        return None, Outcome(key, 0, False, "empty")
    path = repo / summary_rel(key)
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    narrative = None if force else existing_narrative(old)
    state = "kept" if narrative else "skipped"
    if narrative is None and llm is not None:
        try:
            raw = llm.json("editor", SYSTEM, narrative_prompt(kind, start, end, records, previous_digest(repo, key)),
                           max_tokens=3000)
            if narrative_ok(raw):
                narrative, state = render_narrative(kind, raw, model), "generated"
            else:
                state = "failed"
                log.warning("summaries: %s narrative rejected: %s", key, str(raw)[:300])
        except Exception as exc:  # noqa: BLE001  (LLMError / LLMFatal / network) → skeleton now, retry next run
            state = "failed"
            log.warning("summaries: %s narrative unavailable: %s", key, exc)
    return render_summary(key, records, narrative, earnings_files(repo, start, end)), Outcome(key, len(records), False, state)


def due_keys(repo: Path, today: Date) -> list[str]:
    due = []
    for key in complete_keys(today):
        p = repo / summary_rel(key)
        if not p.exists() or LLM_PENDING in p.read_text(encoding="utf-8"):
            due.append(key)
    return due


def listing(repo: Path) -> dict[str, list[str]]:
    """Existing summary keys (both generations), oldest first."""
    return {k: sorted(p.stem for p in (repo / "summaries" / k).glob("*.md")) for k in ("weekly", "monthly")}


def make_llm(s: Settings) -> tuple[Any | None, str]:
    try:
        from .llm import LLM
        return LLM(s), str(s["llm"]["editor_model"])
    except Exception as exc:  # noqa: BLE001
        log.warning("summaries: LLM unavailable: %s", exc)
        return None, ""
