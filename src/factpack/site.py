"""Browsable pages of the archive repo, rebuilt on every archive run.

  Covers the older v1 layout (days up to 2026-10-14) as well as v3.

  README.md                 overview / 月历 / 近 30 天高频主体 / 周报月报 / 导航 (between <!-- site:start/end -->)
  digests/YYYY/MM/README.md month page: calendar, one row per day, weekly/monthly reports, earnings previews
  indexes/calendar.md       full calendar
  indexes/README.md         index home
  indexes/by-entity|by-source|by-theme/*.md

All pages are pure functions of the archived day files (v3/days, frozen v1 data/stories) plus summaries/ and the
weekly-earnings files, so re-running with unchanged inputs changes nothing. v1 day files themselves are never
touched (they are pinned in data/manifest.json); only these generated pages are.
"""
from __future__ import annotations

import calendar
import re
from datetime import date as Date
from datetime import timedelta
from pathlib import Path
from typing import Any

import yaml

from . import summaries
from .config import DEFAULTS_DIR
from .summaries import Card, DayRecord

LABEL = {**summaries.SECTION_LABEL, "trend": "趋势"}
ORDER = (*summaries.SECTION_ORDER, "trend")
GENERIC = {"", "市场", "原文未明确", "未明确", "N/A", "n/a", "综合"}
SITE_START, SITE_END = "<!-- site:start -->", "<!-- site:end -->"
LAYOUT_START, LAYOUT_END = "<!-- layout:start -->", "<!-- layout:end -->"
PAGE_CAP = 500
SOURCE_MIN = 3
INDEX_DIRS = ("by-entity", "by-source", "by-theme")

LAYOUT_BODY = """## 仓库结构

| 目录 | 内容 |
|---|---|
| `v3/` | 早报存档：`digests/` 完整版 md、`days/` 结构化 json、`stories/` 条目表、`feed.xml` |
| `digests/` | 每月目录页 `digests/YYYY/MM/README.md`（每日更新） |
| `indexes/` | 日历与按主体 / 来源 / 主题的索引（每日更新） |
| `summaries/` | 周报 / 月报（每周一、每月 1 日自动生成） |"""
LAYOUT = f"{LAYOUT_START}\n{LAYOUT_BODY}\n{LAYOUT_END}"
INTRO = "每日早报的完整归档：原文、结构化数据、日历与索引、周报/月报。下方总览、月历与索引覆盖全部日期，每次归档自动更新。"


# ---------------------------------------------------------------- inputs


def _day_dirs(repo: Path) -> list[str]:
    days = [p.stem for p in (repo / "v3" / "days").glob("*/*/*.json")]
    days += [p.stem for p in (repo / "data" / "stories").glob("*/*/*.json")]
    return sorted(d for d in days if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d))


def all_records(repo: Path) -> list[DayRecord]:
    days = _day_dirs(repo)
    if not days:
        return []
    return summaries.load_records(repo, Date.fromisoformat(days[0]), Date.fromisoformat(days[-1]), include_trend=True)


def earnings(repo: Path) -> list[tuple[str, str]]:
    """[(date, repo-relative path)] of weekly-earnings previews (v1 digests/ + v3/weekly/), oldest first."""
    found: dict[str, str] = {}
    for p in sorted((repo / "digests").glob("*/*/*-weekly-earnings.md")) + sorted(
            (repo / "v3" / "weekly").glob("*/*-weekly-earnings.md")):
        found.setdefault(p.name[:10], str(p.relative_to(repo)))
    return sorted(found.items())


def gap_days(records: list[DayRecord]) -> list[str]:
    if not records:
        return []
    have = {r.date for r in records}
    d, end, out = Date.fromisoformat(records[0].date), Date.fromisoformat(records[-1].date), []
    while d <= end:
        if d.isoformat() not in have:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def files_for(repo: Path, r: DayRecord) -> list[tuple[str, str]]:
    """[(label, repo-relative path)] for one day."""
    if r.link.startswith("v3/"):
        return [("早报", r.link), ("数据", f"v3/days/{r.date[:4]}/{r.date[5:7]}/{r.date}.json")]
    out = [("日报", r.link)]
    trends = f"digests/{r.date[:4]}/{r.date[5:7]}/{r.date}-ai-trends.md"
    if (repo / trends).exists():
        out.append(("趋势", trends))
    out.append(("数据", f"data/stories/{r.date[:4]}/{r.date[5:7]}/{r.date}.json"))
    return out


# ---------------------------------------------------------------- entities / grouping


def slug(name: str) -> str:
    """Same as v1, so existing index URLs keep working."""
    cleaned = re.sub(r"[\\/:*?\"<>|\s#%]+", "-", (name or "").strip()).strip("-.")
    return cleaned[:80] or "unknown"


class EntityMatcher:
    def __init__(self, table: dict[str, list[str]]):
        self.canon = {}
        self.patterns: list[tuple[str, re.Pattern[str]]] = []
        for name, aliases in table.items():
            self.canon[name.lower()] = name
            for a in {name, *(aliases or [])}:
                self.canon[str(a).lower()] = name
            parts = []
            for a in sorted({name, *(aliases or [])}, key=len, reverse=True):
                a = str(a)
                if re.search(r"[A-Za-z]", a):
                    parts.append(r"(?<![A-Za-z0-9])" + re.escape(a) + r"(?![A-Za-z0-9])")
                else:
                    parts.append(re.escape(a))
            self.patterns.append((name, re.compile("|".join(parts))))

    def of(self, card: Card) -> list[str]:
        if card.entity:  # v1
            e = card.entity.strip()
            return [] if e in GENERIC else [self.canon.get(e.lower(), e)]
        text = f"{card.title} {card.match_text}"
        return [name for name, pat in self.patterns if pat.search(text)]


def load_entities(path: Path | None = None) -> tuple[EntityMatcher, int]:
    p = path or DEFAULTS_DIR / "entities.yaml"
    raw = yaml.safe_load(p.read_text(encoding="utf-8")) if p.exists() else {}
    raw = raw or {}
    return EntityMatcher(raw.get("entities") or {}), int(raw.get("min_mentions", 5))


def theme_of(card: Card) -> str:
    if card.theme:
        return card.theme
    return f"{LABEL.get(card.section, card.section)}动态" if card.section else ""


Item = tuple[DayRecord, Card]


def group(records: list[DayRecord], key_fn) -> dict[str, list[Item]]:
    out: dict[str, list[Item]] = {}
    for r in records:
        for c in r.cards:
            keys = key_fn(c)
            for k in [keys] if isinstance(keys, str) else keys:
                k = (k or "").strip()
                if k and k not in GENERIC:
                    out.setdefault(k, []).append((r, c))
    return out


# ---------------------------------------------------------------- renderers


def _cell(s: str, limit: int = 0) -> str:
    return summaries._cell(s, limit)


def month_table(year: int, month: int, links: dict[str, str], gaps: set[str], prefix: str) -> list[str]:
    out = ["| 一 | 二 | 三 | 四 | 五 | 六 | 日 |", "|---|---|---|---|---|---|---|"]
    for week in calendar.Calendar().monthdayscalendar(year, month):
        cells = []
        for d in week:
            if not d:
                cells.append("  ")
                continue
            iso, dd = f"{year:04d}-{month:02d}-{d:02d}", f"{d:02d}"
            cells.append(f"[{dd}]({prefix}{links[iso]})" if iso in links else (f"~~{dd}~~" if iso in gaps else dd))
        out.append("| " + " | ".join(cells) + " |")
    return out


def months_of(records: list[DayRecord]) -> list[tuple[int, int]]:
    return sorted({(int(r.date[:4]), int(r.date[5:7])) for r in records})


def counts_cell(r: DayRecord) -> str:
    n = {k: sum(1 for c in r.cards if c.section == k) for k in ORDER}
    parts = [f"{LABEL[k]} {n[k]}" for k in summaries.SECTION_ORDER]
    if n["trend"]:
        parts.append(f"趋势 {n['trend']}")
    return " / ".join(parts)


def render_month(repo: Path, year: int, month: int, records: list[DayRecord], gaps: set[str],
                 earn: list[tuple[str, str]], reports: dict[str, list[str]]) -> str:
    key = f"{year:04d}-{month:02d}"
    recs = [r for r in records if r.date.startswith(key)]
    up = "../../../"
    out = [f"# {year} 年 {month} 月", "", f"共 {len(recs)} 期日报 · {sum(len(r.cards) for r in recs)} 条", ""]
    out += month_table(year, month, {r.date: r.link for r in recs}, gaps, up)
    out += ["", "| 日期 | 主题 / 头条 | 版面 | 文件 |", "|---|---|---|---|"]
    for r in recs:
        files = " · ".join(f"[{lab}]({up}{p})" for lab, p in files_for(repo, r))
        out.append(f"| {r.date} | {_cell(r.theme or r.headline or '—', 90)} | {counts_cell(r)} | {files} |")
    first, last = Date(year, month, 1), Date(year, month, calendar.monthrange(year, month)[1])
    weeks = [k for k in reports.get("weekly", []) if (lambda rg: rg[1] <= last and rg[2] >= first)(summaries.period_range(k))]
    monthly = [k for k in reports.get("monthly", []) if k == key]
    if weeks or monthly:
        out += ["", "## 周报 / 月报", ""]
        out += [f"- 月报 [{k}]({up}summaries/monthly/{k}.md)" for k in monthly]
        out += [f"- 周报 [{k}]({up}summaries/weekly/{k}.md)" for k in weeks]
    month_earn = [(d, p) for d, p in earn if d.startswith(key)]
    if month_earn:
        out += ["", "## 周度财报预览", ""]
        out += [f"- {d} · [文件]({up}{p})" for d, p in month_earn]
    return "\n".join(out).rstrip() + "\n"


def render_calendar(records: list[DayRecord], gaps: list[str]) -> str:
    links = {r.date: r.link for r in records}
    out = ["# 日历", "",
           f"覆盖 {records[0].date} → {records[-1].date} · {len(records)} 期 · 缺报 {len(gaps)} 天（删除线）"
           "；2026-10-15 起为 v3 早报。", ""]
    for y, m in months_of(records):
        out += [f"## [{y:04d}-{m:02d}](../digests/{y:04d}/{m:02d}/README.md)", ""]
        out += month_table(y, m, links, set(gaps), "../") + [""]
    return "\n".join(out).rstrip() + "\n"


def render_group_page(name: str, kind: str, items: list[Item]) -> str:
    items = sorted(items, key=lambda it: (it[0].date, -it[1].importance), reverse=True)
    out = [f"# {name}", "", f"{kind} · 共 {len(items)} 条 · 首次 {items[-1][0].date} · 最近 {items[0][0].date}"]
    if len(items) > PAGE_CAP:
        out.append(f"（仅列最近 {PAGE_CAP} 条）")
    month = None
    for r, c in items[:PAGE_CAP]:
        if r.date[:7] != month:
            month = r.date[:7]
            out += ["", f"## {month}", ""]
        why = _cell(c.why, 110)
        src = f" （{_cell(c.sources[0])}）" if c.sources else ""
        out.append(f"- {r.date[5:]} · [{LABEL.get(c.section, c.section)}] [{_cell(c.title, 100)}](../../{r.link})"
                   + (f" — {why}" if why else "") + src)
    return "\n".join(out) + "\n"


def _count_table(rows: list[tuple[str, int]], head: str, link_dir: str, prefix: str) -> list[str]:
    out = [f"| {head} | 条数 |", "|---|---|"]
    out += [f"| [{_cell(k)}]({prefix}{link_dir}/{slug(k)}.md) | {n} |" for k, n in rows]
    return out


def _recent(records: list[DayRecord], days: int) -> list[DayRecord]:
    if not records:
        return []
    cut = (Date.fromisoformat(records[-1].date) - timedelta(days=days - 1)).isoformat()
    return [r for r in records if r.date >= cut]


def _ranked(groups: dict[str, list[Item]], n: int, allowed: set[str] | None = None) -> list[tuple[str, int]]:
    rows = [(k, len(v)) for k, v in groups.items() if allowed is None or k in allowed]
    return sorted(rows, key=lambda kv: (-kv[1], kv[0]))[:n]


def render_index_home(ent: dict[str, list[Item]], src: dict[str, list[Item]], thm: dict[str, list[Item]],
                      recent_ent: dict[str, list[Item]]) -> str:
    out = ["# 索引", "", f"- [按主体](by-entity/)：{len(ent)} 个", f"- [按来源](by-source/)：{len(src)} 个",
           f"- [按主题](by-theme/)：{len(thm)} 个", "- [日历](calendar.md)", "",
           "按主体的归类：用实体表（FactPack 自带 entities.yaml）里的别名匹配标题与导语。", "",
           "## 近 30 天高频主体", ""]
    out += _count_table(_ranked(recent_ent, 20, set(ent)), "主体", "by-entity", "")
    out += ["", "## 高频主体（全周期）", ""] + _count_table(_ranked(ent, 40), "主体", "by-entity", "")
    out += ["", "## 主题", ""] + _count_table(_ranked(thm, 200), "主题", "by-theme", "")
    out += ["", "## 高频来源（全周期前 40）", ""] + _count_table(_ranked(src, 40), "来源", "by-source", "")
    return "\n".join(out) + "\n"


def render_site_block(repo: Path, records: list[DayRecord], gaps: list[str], earn: list[tuple[str, str]],
                      reports: dict[str, list[str]], ent: dict[str, list[Item]],
                      recent_ent: dict[str, list[Item]]) -> str:
    n_v3 = sum(1 for r in records if r.link.startswith("v3/"))
    sources = {c.sources[0] for r in records for c in r.cards if c.sources}
    gap_txt = f"{len(gaps)}" + (f"（{'、'.join(gaps[:8])}{' 等' if len(gaps) > 8 else ''}）" if gaps else "")
    out = [SITE_START, "## 总览", "", "| 指标 | 值 |", "|---|---|",
           f"| 覆盖天数 | {len(records)}" + (f"（v1 {len(records) - n_v3} · v3 {n_v3}）" if n_v3 != len(records) else "") + " |",
           f"| 条目总数 | {sum(len(r.cards) for r in records)} |",
           f"| 来源数 | {len(sources)} |",
           f"| 最早 / 最新 | {records[0].date} / {records[-1].date} |",
           f"| 缺报天数 | {gap_txt} |",
           f"| 周报 / 月报 | {len(reports.get('weekly', []))} / {len(reports.get('monthly', []))} 期 |",
           f"| 周度财报预览 | {len(earn)} 期 |", "",
           "## 月历", "", "点击日期打开当日日报；删除线为缺报日。完整日历：[indexes/calendar.md](indexes/calendar.md)。", ""]
    links = {r.date: r.link for r in records}
    for y, m in reversed(months_of(records)):
        out += [f"### [{y:04d}-{m:02d}](digests/{y:04d}/{m:02d}/README.md)", ""]
        out += month_table(y, m, links, set(gaps), "") + [""]
    out += ["## 近 30 天高频主体", ""]
    out += _count_table(_ranked(recent_ent, 15, set(ent)), "主体", "by-entity", "indexes/") + [""]
    out += ["## 周报 / 月报", ""]
    out += [f"- 月报 [{k}](summaries/monthly/{k}.md)" for k in reports.get("monthly", [])[-6:][::-1]]
    out += [f"- 周报 [{k}](summaries/weekly/{k}.md)" for k in reports.get("weekly", [])[-8:][::-1]]
    out += ["- 全部：[summaries/weekly/](summaries/weekly/) · [summaries/monthly/](summaries/monthly/)", "",
            "## 导航", "",
            "- [索引：按主体 / 来源 / 主题](indexes/README.md) · [日历](indexes/calendar.md)",
            "- v3 数据：[v3/days/](v3/days/)（每日结构化 JSON）· [v3/stories/](v3/stories/)（每月一行一条 JSONL）· [v3/SCHEMA.md](v3/SCHEMA.md) · 订阅 [v3/feed.xml](v3/feed.xml)",
            *(["- v1 数据：[data/](data/)：`stories/`（每日 JSON）、`index/`、`weekly/`、`runs/`、`manifest.json`、`schema/`"]
              if (repo / "data" / "manifest.json").exists() else []),
            "- 由 [FactPack](https://github.com/Horace-Maxwell/factpack) 生成",
            SITE_END]
    return "\n".join(out)


# ---------------------------------------------------------------- driver


def _swap(text: str, start: str, end: str, block: str) -> str | None:
    if start in text and end in text:
        a = text.index(start)
        b = text.index(end, a) + len(end)
        return text[:a] + block + text[b:]
    return None


def apply_readme(text: str, site_block: str, layout_body: str | None = None, intro: str | None = None) -> str:
    """`layout_body` / `intro` override the defaults (archive.readme_layout / archive.readme_intro in settings)."""
    LAYOUT = f"{LAYOUT_START}\n{layout_body}\n{LAYOUT_END}" if layout_body else globals()["LAYOUT"]
    INTRO = intro or globals()["INTRO"]
    """Refresh the layout block and the site block; on first run drop the frozen v1 tail after the layout block."""
    text = _swap(text, LAYOUT_START, LAYOUT_END, LAYOUT) or text
    swapped = _swap(text, SITE_START, SITE_END, site_block)
    if swapped is not None:
        return swapped
    if LAYOUT_END in text:
        text = text[: text.index(LAYOUT_END) + len(LAYOUT_END)]
    else:
        text = text.rstrip() + "\n\n" + LAYOUT
    return f"{text}\n\n{INTRO}\n\n{site_block}\n"


def build(repo: Path, entities_path: Path | None = None) -> tuple[dict[str, str], str | None]:
    """(pages {repo-relative path: markdown}, README site block or None when there are no days)."""
    records = all_records(repo)
    if not records:
        return {}, None
    gaps = gap_days(records)
    earn = earnings(repo)
    reports = summaries.listing(repo)
    matcher, min_ent = load_entities(entities_path)
    def keep(dirname: str, groups: dict[str, list[Item]], minimum: int) -> dict[str, list[Item]]:
        # thresholds only gate new pages; a page that already exists is always kept up to date
        return {k: v for k, v in groups.items()
                if len(v) >= minimum or (repo / "indexes" / dirname / f"{slug(k)}.md").exists()}

    ent = keep("by-entity", group(records, matcher.of), min_ent)
    recent_ent = group(_recent(records, 30), matcher.of)
    src = keep("by-source", group(records, lambda c: c.sources[:1]), SOURCE_MIN)
    thm = group(records, theme_of)
    pages: dict[str, str] = {}
    for y, m in months_of(records):
        pages[f"digests/{y:04d}/{m:02d}/README.md"] = render_month(repo, y, m, records, set(gaps), earn, reports)
    pages["indexes/calendar.md"] = render_calendar(records, gaps)
    pages["indexes/README.md"] = render_index_home(ent, src, thm, recent_ent)
    for dirname, kind, groups in (("by-entity", "按主体", ent), ("by-source", "按来源", src), ("by-theme", "按主题", thm)):
        for k, items in groups.items():
            pages[f"indexes/{dirname}/{slug(k)}.md"] = render_group_page(k, kind, items)
    return pages, render_site_block(repo, records, gaps, earn, reports, ent, recent_ent)


def stale_pages(repo: Path, pages: dict[str, Any]) -> list[Path]:
    """Index pages on disk that the current build no longer produces (e.g. a renamed entity)."""
    out = []
    for d in INDEX_DIRS:
        for p in (repo / "indexes" / d).glob("*.md"):
            if str(p.relative_to(repo)) not in pages:
                out.append(p)
    return out
