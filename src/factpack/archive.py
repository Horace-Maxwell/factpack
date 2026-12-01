"""Archive delivered digests: Obsidian vault (optional, local) + a git archive repo (yours, usually private).

  uv run factpack archive [--date YYYY-MM-DD] [--no-push]

Only days with data/out/<day>/delivered.ok are archived. Everything written is a pure function of the
day outputs plus what is already in the repo, so a re-run with unchanged inputs makes no commit.
Without --date: today (PT) plus any delivered day of the last `catchup_days` that is missing from the repo.

Repo layout (v1 paths are frozen as of 2026-10-14 and never touched):
  v3/digests/YYYY/MM/YYYY-MM-DD.md   full markdown
  v3/days/YYYY/MM/YYYY-MM-DD.json    sanitized digest.json
  v3/stories/YYYY/YYYY-MM.jsonl      one line per card
  v3/feed.xml                        RSS 2.0, last 30 days
  summaries/{weekly,monthly}/*.md   周报 / 月报 (see summaries.py; continues the v1 series)
  digests/YYYY/MM/README.md, indexes/  month pages, calendar, entity/source/theme indexes over v1+v3 (site.py)
  README.md                          block between <!-- v3:start --> / <!-- v3:end -->
"""
from __future__ import annotations

import copy
import fcntl
import json
import logging
import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import date as Date
from datetime import datetime, timedelta
from email.utils import format_datetime
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo

from . import site, summaries
from .config import Settings, expand

log = logging.getLogger("factpack.archive")

DEFAULTS: dict[str, Any] = {
    "repo": None,                    # path of your archive repo clone (required for `factpack archive`)
    "remote": "origin",
    "branch": "main",
    "github_url": "",                # used for links in the RSS feed
    "author": "FactPack <factpack@localhost>",
    "vault": None,                   # Obsidian vault path, or None to skip
    "vault_root": "AI/News Digests",
    "daily_note": True,
    "feed_days": 30,
    "readme_days": 14,
    "catchup_days": 7,
    "readme_title": "## FactPack",  # heading of the auto-generated README section
    "readme_note": "",               # optional line under it
    "feed_guid_prefix": "factpack-", # keep stable once published, or feed readers re-show old items
    "readme_layout": None,           # markdown table describing your archive repo (default: generic)
    "commit_trailer": "",            # e.g. a Co-Authored-By line appended to every archive commit
    "add_paths": None,               # repo paths archive may commit (default: ADD_PATHS)
    "run_verify": False,             # run <repo>/tools/verify_archive.py before committing (executes repo code)
    "readme_intro": None,            # one-line intro above the overview (default: generic)
}
ADD_PATHS = ("v3", "summaries", "digests", "indexes", "README.md")  # default; archive.add_paths overrides
SECTION_LABEL = {"ai": "AI", "global": "全球", "finance": "金融", "tech": "技术"}
SECTION_ORDER = ("ai", "global", "finance", "tech")
V3_START, V3_END = "<!-- v3:start -->", "<!-- v3:end -->"

# ---------------------------------------------------------------- sanitizer / secret scan

# Shapes, not bare prefixes: news text routinely contains "SK hynix", "risk-", "Bearer bonds".
SECRET_PATTERNS: dict[str, re.Pattern[str]] = {
    "openai-style key": re.compile(r"(?<![A-Za-z0-9])sk-(?:proj-|ant-[a-z0-9]+-)?[A-Za-z0-9_]{20,}"),
    "github token": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})"),
    "slack token": re.compile(r"\bxox[abposre]-[A-Za-z0-9-]{8,}"),
    "discord webhook": re.compile(r"discord(?:app)?\.com/api/webhooks", re.I),
    "bearer token": re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{16,}"),
    "api key assignment": re.compile(r"api[_-]?key[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{12,}", re.I),
    "aws key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "google key": re.compile(r"\bAIza[0-9A-Za-z_\-]{30,}"),
    "openrouter key": re.compile(r"\bsk-or-v1-[A-Za-z0-9]{20,}"),
    "huggingface token": re.compile(r"\bhf_[A-Za-z0-9]{30,}"),
    "telegram bot token": re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b"),
    "discord bot token": re.compile(r"\b[MN][A-Za-z\d_-]{23,25}\.[A-Za-z\d_-]{6}\.[A-Za-z\d_-]{27,}"),
    "whatsapp id": re.compile(r"\b\d{8,}(?:-\d+)?@(?:g\.us|s\.whatsapp\.net)\b"),
    "pem block": re.compile(r"-----BEGIN"),
    "discord target": re.compile(r"channel:[0-9]"),
    "local path": re.compile(r"/Users/"),
}
_HOME_RE = re.compile(r"(?<![\w.:/-])(?:(?:/Users|/home)/[^/\s\"'<>)\]]+|/root(?=/))|(?<!\w)[A-Za-z]:\\Users\\[^\\\s\"'<>]+")
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_DISCORD_URL_RE = re.compile(r"https?://(?:www\.)?discord(?:app)?\.com/(?:api/webhooks|channels)/\S+", re.I)
_DISCORD_TARGET_RE = re.compile(r"channel:[0-9]+")
DROP_KEYS = {
    "delivery", "deliveries", "target", "targets", "channel", "channel_id", "account", "account_id",
    "webhook", "webhook_url", "token", "access_token", "api_key", "apikey", "authorization",
    "message_id", "message_ids", "thread_id", "guild_id",
}


def scrub_text(s: str) -> str:
    """Remove local home paths, Discord targets/URLs and anything shaped like a credential."""
    s = _HOME_RE.sub("~", s)
    s = _EMAIL_RE.sub("[email]", s)
    s = _DISCORD_URL_RE.sub("[redacted]", s)
    s = _DISCORD_TARGET_RE.sub("channel:[redacted]", s)
    for name, pat in SECRET_PATTERNS.items():
        if name not in ("local path", "discord target"):
            s = pat.sub("[redacted]", s)
    return s


def _scrub(obj: Any) -> Any:
    if isinstance(obj, str):
        return scrub_text(obj)
    if isinstance(obj, list):
        return [_scrub(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _scrub(v) for k, v in obj.items() if str(k).lower() not in DROP_KEYS}
    return obj


def sanitize_digest(digest: dict[str, Any]) -> dict[str, Any]:
    """Public-safe copy of digest.json: source failure messages collapse to a count; no paths/IDs/tokens."""
    d = copy.deepcopy(digest)
    meta = d.get("meta")
    if isinstance(meta, dict) and "source_failures" in meta:
        fails = meta.pop("source_failures") or {}
        meta["source_failures_count"] = len(fails)
    return _scrub(d)


def secret_scan(diff: str) -> list[str]:
    """Hits in the added lines of a unified diff, as 'pattern: line' (line truncated)."""
    hits = []
    for line in diff.splitlines():
        if not line.startswith("+") or line.startswith("+++"):
            continue
        for name, pat in SECRET_PATTERNS.items():
            if pat.search(line):
                hits.append(f"{name}: {line[:120]}")
    return hits


# ---------------------------------------------------------------- pure builders


def section_counts(digest: dict[str, Any]) -> dict[str, int]:
    n = {k: 0 for k in SECTION_ORDER}
    for c in digest.get("cards", []):
        n[c.get("section", "?")] = n.get(c.get("section", "?"), 0) + 1
    return n


def subsection_counts(digest: dict[str, Any], names: dict[str, str] | None = None) -> list[tuple[str, int]]:
    """[(display name, n)] in lineup order (falls back to card order)."""
    names = dict(names or {})
    for c in digest.get("cards", []):
        if c.get("section") == "ai" and c.get("subsection") and c.get("subsection_name"):
            names.setdefault(c["subsection"], c["subsection_name"])
    order = list((digest.get("lineup") or {}).get("ai") or {})
    n: dict[str, int] = {k: 0 for k in order}
    for c in digest.get("cards", []):
        if c.get("section") == "ai" and c.get("subsection"):
            n[c["subsection"]] = n.get(c["subsection"], 0) + 1
    return [(names.get(k, k), v) for k, v in n.items()]


def counts_line(digest: dict[str, Any], sep: str = " · ") -> str:
    n = section_counts(digest)
    return sep.join(f"{SECTION_LABEL.get(k, k)} {n.get(k, 0)}" for k in SECTION_ORDER)


def commit_message(digest: dict[str, Any]) -> str:
    return f"data(daily): {digest['date']} · {counts_line(digest)}\n"


STORY_FIELDS = ("id", "date", "section", "subsection", "title_zh", "title", "lede", "body", "why", "confidence",
                "importance", "sources", "followup", "quote", "speaker")


def story_rows(digest: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for c in digest.get("cards", []):
        r = {k: c.get(k) for k in STORY_FIELDS}
        r["date"] = digest["date"]
        r["sources"] = [{k: s_.get(k) for k in ("name", "url", "tier") if k in s_} for s_ in c.get("sources") or []]
        rows.append(r)
    return rows


def merge_jsonl(existing: str, day: str, rows: list[dict[str, Any]]) -> str:
    """Replace `day`'s lines, keep other days' lines verbatim, order by date (stable)."""
    keep: list[tuple[str, str]] = []
    for line in existing.splitlines():
        if not line.strip():
            continue
        try:
            d = json.loads(line).get("date", "")
        except json.JSONDecodeError:
            d = ""
        if d != day:
            keep.append((d, line))
    keep += [(day, json.dumps(r, ensure_ascii=False, sort_keys=False)) for r in rows]
    keep.sort(key=lambda t: t[0])
    return "".join(line + "\n" for _, line in keep)


def md_rel(day: str) -> str:
    return f"v3/digests/{day[:4]}/{day[5:7]}/{day}.md"


def json_rel(day: str) -> str:
    return f"v3/days/{day[:4]}/{day[5:7]}/{day}.json"


def stories_rel(day: str) -> str:
    return f"v3/stories/{day[:4]}/{day[:7]}.jsonl"


def readme_block(days: list[dict[str, Any]], n_recent: int = 14, sub_names: dict[str, str] | None = None,
                 reports: dict[str, list[str]] | None = None, title: str = DEFAULTS["readme_title"],
                 note: str = DEFAULTS["readme_note"]) -> str:
    """`days` = sanitized digests, newest first; `reports` = summaries.listing() (oldest first)."""
    out = [V3_START, title, "",
           "本段由 `factpack archive` 在每日送达后自动生成；目录与字段说明见 [v3/SCHEMA.md](v3/SCHEMA.md)，订阅：[v3/feed.xml](v3/feed.xml)。", ""]
    if note:
        out += [note, ""]
    if days:
        d = days[0]
        day = d["date"]
        cards = {c.get("id"): c for c in d.get("cards", [])}
        head = cards.get(d.get("headline")) or {}
        out += [f"### 最新一期：[{day}]({md_rel(day)})", ""]
        if d.get("theme"):
            out += [f"> **今日主题**　{d['theme']}", ">"]
        out += [f"> **AI 一句话**　{d.get('ai_theme') or '—'}", ""]
        if head:
            out.append(f"- 头条：{head.get('title_zh') or head.get('title')}")
        out.append(f"- 版面：{counts_line(d, ' / ')}（共 {len(d.get('cards', []))} 条）")
        subs = subsection_counts(d, sub_names)
        if subs:
            out.append("- AI 分栏：" + " · ".join(f"{name} {n}" for name, n in subs))
        out += [f"- 文件：[早报]({md_rel(day)}) · [结构化数据]({json_rel(day)}) · [卡片 JSONL]({stories_rel(day)})", "",
                f"### 最近 {n_recent} 天", ""]
        for x in days[:n_recent]:
            theme = (x.get("theme") or "").replace("|", "｜")
            out.append(f"- [{x['date']}]({md_rel(x['date'])}) · {counts_line(x, ' / ')} · {theme}".rstrip(" ·"))
        out.append("")
    reports = reports or {}
    weekly, monthly = reports.get("weekly", [])[-6:][::-1], reports.get("monthly", [])[-3:][::-1]
    if weekly or monthly:
        out += ["### 周报 / 月报", ""]
        if monthly:
            out.append("- 月报：" + " · ".join(f"[{k}](summaries/monthly/{k}.md)" for k in monthly))
        if weekly:
            out.append("- 周报：" + " · ".join(f"[{k}](summaries/weekly/{k}.md)" for k in weekly))
        out += ["- 全部：[summaries/weekly/](summaries/weekly/) · [summaries/monthly/](summaries/monthly/)", ""]
    out.append(V3_END)
    return "\n".join(out)


def replace_block(text: str, block: str) -> str:
    """Swap the marker block; if absent, insert it right after the first H1 line (or at the top)."""
    if V3_START in text and V3_END in text:
        a = text.index(V3_START)
        b = text.index(V3_END, a) + len(V3_END)
        return text[:a] + block + text[b:]
    lines = text.splitlines(keepends=True)
    if lines and lines[0].startswith("# "):
        return lines[0] + "\n" + block + "\n\n" + "".join(lines[1:]).lstrip("\n")
    return block + "\n\n" + text


def _pubdate(d: dict[str, Any], tz: ZoneInfo) -> datetime:
    try:
        return datetime.fromisoformat(d["meta"]["generated_at"])
    except Exception:  # noqa: BLE001
        y, m, dd = map(int, d["date"].split("-"))
        return datetime(y, m, dd, 9, 0, tzinfo=tz)


def feed_xml(days: list[dict[str, Any]], base_url: str, branch: str = "main", tz: str = "America/Los_Angeles",
             guid_prefix: str = DEFAULTS["feed_guid_prefix"], brand: str = "FactPack") -> str:
    z = ZoneInfo(tz)
    blob = f"{base_url.rstrip('/')}/blob/{branch}/"
    items = []
    for d in days:
        link = blob + md_rel(d["date"])
        desc = " ／ ".join(x for x in (d.get("theme"), f"AI：{d['ai_theme']}" if d.get("ai_theme") else "") if x)
        items.append(
            "    <item>\n"
            f"      <title>{escape('早报 · ' + d['date'])}</title>\n"
            f"      <link>{escape(link)}</link>\n"
            f"      <guid isPermaLink=\"false\">{guid_prefix}{d['date']}</guid>\n"
            f"      <pubDate>{format_datetime(_pubdate(d, z))}</pubDate>\n"
            f"      <description>{escape(desc)}</description>\n"
            "    </item>\n")
    last = f"    <lastBuildDate>{format_datetime(_pubdate(days[0], z))}</lastBuildDate>\n" if days else ""
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0">\n  <channel>\n'
            f"    <title>{escape(brand)} 早报</title>\n"
            f"    <link>{escape(base_url)}</link>\n"
            f"    <description>{escape(brand)} 每日早报归档</description>\n"
            "    <language>zh-CN</language>\n"
            f"{last}{''.join(items)}  </channel>\n</rss>\n")


def load_days(repo: Path) -> list[dict[str, Any]]:
    """All archived v3 days in the repo, newest first."""
    out = []
    for p in (repo / "v3" / "days").glob("*/*/*.json"):
        try:
            out.append(json.loads(p.read_text(encoding="utf-8")))
        except Exception as exc:  # noqa: BLE001
            log.warning("unreadable day file %s: %s", p.name, exc)
    return sorted((d for d in out if isinstance(d, dict) and d.get("date")), key=lambda d: d["date"], reverse=True)


def daily_note_block(day: str, theme: str) -> str:
    lines = ["## 早报", f"- [[{day} 早报]]"]
    if theme:
        lines.append(f"- 今日主题：{theme}")
    return "\n".join(lines)


def upsert_daily_note(existing: str | None, block: str) -> str:
    """Mirror of v1 sync_obsidian(): replace our section if present, else append it."""
    if existing is None:
        return block + "\n"
    pat = re.compile(r"(?ms)^## 早报\n.*?(?=^#|\Z)")
    if pat.search(existing):
        return pat.sub(lambda _m: block + "\n", existing, count=1).rstrip() + "\n"
    return existing.rstrip() + "\n\n" + block + "\n"


# ---------------------------------------------------------------- config / io helpers


@dataclass
class ArchiveConfig:
    repo: Path
    remote: str
    branch: str
    github_url: str
    author: str
    vault: Path | None
    vault_root: str
    daily_note: bool
    feed_days: int
    readme_days: int
    catchup_days: int
    lock_path: Path
    readme_title: str = DEFAULTS["readme_title"]
    readme_note: str = DEFAULTS["readme_note"]
    feed_guid_prefix: str = DEFAULTS["feed_guid_prefix"]
    readme_layout: str | None = None
    readme_intro: str | None = None
    brand: str = "FactPack"
    commit_trailer: str = ""
    add_paths: tuple[str, ...] = ADD_PATHS
    run_verify: bool = False


def load_config(s: Settings) -> ArchiveConfig:
    raw = {**DEFAULTS, **(s.raw.get("archive") or {})}
    if os.environ.get("FACTPACK_ARCHIVE_REPO"):
        raw["repo"] = os.environ["FACTPACK_ARCHIVE_REPO"]
    if "FACTPACK_VAULT" in os.environ:
        raw["vault"] = os.environ["FACTPACK_VAULT"] or None
    if not raw.get("repo"):
        raise ArchiveError("archive.repo is not set (instance settings or FACTPACK_ARCHIVE_REPO)")
    return ArchiveConfig(
        repo=expand(raw["repo"]), remote=raw["remote"], branch=raw["branch"], github_url=raw["github_url"],
        author=raw["author"], vault=expand(raw["vault"]) if raw.get("vault") else None,
        vault_root=raw["vault_root"], daily_note=bool(raw["daily_note"]), feed_days=int(raw["feed_days"]),
        readme_days=int(raw["readme_days"]), catchup_days=int(raw["catchup_days"]),
        lock_path=s.data_dir / "archive.lock", readme_title=raw["readme_title"], readme_note=raw["readme_note"] or "",
        feed_guid_prefix=raw["feed_guid_prefix"], readme_layout=raw.get("readme_layout"),
        readme_intro=raw.get("readme_intro"), brand=s.raw.get("brand", "FactPack"),
        commit_trailer=raw.get("commit_trailer") or "", add_paths=tuple(raw.get("add_paths") or ADD_PATHS),
        run_verify=bool(raw.get("run_verify")))


def write_if_changed(path: Path, text: str) -> bool:
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)
    return True


class ArchiveError(RuntimeError):
    pass


_GIT_ENV = {"GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C"}


def git(repo: Path, *args: str, check: bool = True, timeout: float = 120, env: dict[str, str] | None = None
        ) -> subprocess.CompletedProcess[str]:
    p = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=timeout,
                       env={**os.environ, **_GIT_ENV, **(env or {})})
    if check and p.returncode != 0:
        raise ArchiveError(f"git {' '.join(args)} failed ({p.returncode}): {(p.stderr or p.stdout).strip()[:500]}")
    return p


class Lock:
    """Exclusive fcntl lock; waits up to `wait` seconds."""

    def __init__(self, path: Path, wait: float = 600):
        self.path, self.wait, self.fh = path, wait, None

    def __enter__(self) -> "Lock":
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.fh = self.path.open("a+")
        deadline = time.monotonic() + self.wait
        while True:
            try:
                fcntl.flock(self.fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return self
            except BlockingIOError:
                if time.monotonic() > deadline:
                    self.fh.close()
                    raise ArchiveError(f"another archive run holds {self.path.name}")
                time.sleep(2)

    def __exit__(self, *exc: object) -> None:
        if self.fh:
            fcntl.flock(self.fh, fcntl.LOCK_UN)
            self.fh.close()


# ---------------------------------------------------------------- steps


def day_dir(s: Settings, day: str) -> Path:
    return s.data_dir / "out" / day


def is_delivered(s: Settings, day: str) -> bool:
    return (day_dir(s, day) / "delivered.ok").is_file()


def load_day(s: Settings, day: str) -> tuple[dict[str, Any], str]:
    d = day_dir(s, day)
    digest = json.loads((d / "digest.json").read_text(encoding="utf-8"))
    if digest.get("date") != day:
        raise ArchiveError(f"{day}: digest.json has date {digest.get('date')!r}")
    from .render import edition_filename
    md_file = d / edition_filename(s, day)
    md = (md_file if md_file.exists() else d / f"{day}-早报.md").read_text(encoding="utf-8")
    return digest, md


def write_obsidian(cfg: ArchiveConfig, day: str, md: str, digest: dict[str, Any]) -> list[str]:
    if not cfg.vault:
        return []
    if not cfg.vault.is_dir():
        raise ArchiveError("Obsidian vault not found")
    changed = []
    target = cfg.vault / cfg.vault_root / day[:4] / f"{day} 早报.md"
    if write_if_changed(target, md):
        changed.append(str(target.relative_to(cfg.vault)))
    if cfg.daily_note:
        note = _daily_note_path(cfg.vault, day)
        old = note.read_text(encoding="utf-8") if note.exists() else None
        new = upsert_daily_note(old, daily_note_block(day, digest.get("theme") or ""))
        if write_if_changed(note, new):
            changed.append(str(note.relative_to(cfg.vault)))
    return changed


def _daily_note_path(vault: Path, day: str) -> Path:
    """Same resolution as v1 detect_daily_note_path()."""
    cfg = vault / ".obsidian" / "daily-notes.json"
    if cfg.exists():
        try:
            dn = json.loads(cfg.read_text())
            if dn.get("format", "YYYY-MM-DD") == "YYYY-MM-DD":
                return vault / dn.get("folder", "") / f"{day}.md"
        except Exception:  # noqa: BLE001
            pass
    return vault / f"{day}.md"


def write_repo_day(cfg: ArchiveConfig, day: str, md: str, digest: dict[str, Any], sub_names: dict[str, str],
                   tz: str) -> None:
    repo = cfg.repo
    clean = sanitize_digest(digest)
    write_if_changed(repo / md_rel(day), scrub_text(md))
    write_if_changed(repo / json_rel(day), json.dumps(clean, ensure_ascii=False, indent=1) + "\n")
    sp = repo / stories_rel(day)
    write_if_changed(sp, merge_jsonl(sp.read_text(encoding="utf-8") if sp.exists() else "", day, story_rows(clean)))
    days = load_days(repo)
    write_if_changed(repo / "v3" / "feed.xml", feed_xml(days[:cfg.feed_days], cfg.github_url, cfg.branch, tz, cfg.feed_guid_prefix, cfg.brand))
    refresh_readme(cfg, sub_names, days)


def refresh_readme(cfg: ArchiveConfig, sub_names: dict[str, str], days: list[dict[str, Any]] | None = None) -> None:
    repo = cfg.repo
    days = load_days(repo) if days is None else days
    readme = repo / "README.md"
    text = readme.read_text(encoding="utf-8") if readme.exists() else f"# {cfg.brand} archive\n"
    block = readme_block(days, cfg.readme_days, sub_names, summaries.listing(repo), cfg.readme_title, cfg.readme_note)
    text = replace_block(text, block)
    pages, site_block = site.build(repo)
    for rel, page in pages.items():
        write_if_changed(repo / rel, scrub_text(page))
    for stale in site.stale_pages(repo, pages):
        stale.unlink()
    if site_block:
        text = site.apply_readme(text, scrub_text(site_block), cfg.readme_layout, cfg.readme_intro)
    write_if_changed(readme, text)


def write_site(s: Settings, cfg: ArchiveConfig) -> str | None:
    """Rebuild README / month pages / calendar / indexes from what is archived; commit if anything changed."""
    refresh_readme(cfg, {x["key"]: x["name"] for x in _subsections(s)})
    return commit_staged(cfg, "data(site): rebuild calendar, month pages and indexes\n")


def write_summaries(s: Settings, cfg: ArchiveConfig, today: str, keys: list[str] | None = None,
                    use_llm: bool = True, force: bool = False) -> str | None:
    """Write due (or the given) weekly/monthly summaries, refresh README, commit. Returns the commit hash."""
    keys = summaries.due_keys(cfg.repo, Date.fromisoformat(today)) if keys is None else keys
    for k in keys:
        if summaries.period_range(k)[2] < summaries.FIRST_V3_PERIOD_END:
            raise ArchiveError(f"{k} is a frozen v1 summary (pinned in data/manifest.json); not rewriting it")
    if not keys:
        return None
    llm, model = summaries.make_llm(s) if use_llm else (None, "")
    done = []
    for k in keys:
        text, oc = summaries.build(cfg.repo, k, llm, model, force=force)
        log.info("archive: summary %s days=%d llm=%s", k, oc.days, oc.llm)
        if text and write_if_changed(cfg.repo / summaries.summary_rel(k), scrub_text(text)):
            done.append(k)
    if not done:
        return None
    refresh_readme(cfg, {x["key"]: x["name"] for x in _subsections(s)})
    return commit_staged(cfg, f"data(summaries): {', '.join(done)}\n")


def preflight(cfg: ArchiveConfig) -> None:
    repo = cfg.repo
    if not (repo / ".git").exists():
        raise ArchiveError("archive repo not found")
    gd = repo / ".git"
    for marker in ("rebase-merge", "rebase-apply", "MERGE_HEAD", "CHERRY_PICK_HEAD"):
        if (gd / marker).exists():
            raise ArchiveError(f"archive repo has an operation in progress ({marker}); fix manually")
    branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    if branch != cfg.branch:
        raise ArchiveError(f"archive repo is on {branch!r}, expected {cfg.branch!r}")
    staged = git(repo, "diff", "--cached", "--name-only").stdout.split()
    if staged:
        raise ArchiveError(f"archive repo already has staged changes: {staged[:5]}")


def has_remote(cfg: ArchiveConfig) -> bool:
    return git(cfg.repo, "remote", "get-url", cfg.remote, check=False).returncode == 0


def sync_from_remote(cfg: ArchiveConfig) -> None:
    """Fast-forward to the remote before writing (best effort, e.g. offline is fine)."""
    if not has_remote(cfg):
        return
    if git(cfg.repo, "fetch", "--quiet", cfg.remote, cfg.branch, check=False).returncode != 0:
        log.warning("archive: fetch failed; continuing with local state")
        return
    up = f"{cfg.remote}/{cfg.branch}"
    if git(cfg.repo, "merge-base", "--is-ancestor", "HEAD", up, check=False).returncode == 0:
        git(cfg.repo, "merge", "--ff-only", "--quiet", up, check=False)


def author_ident(cfg: ArchiveConfig) -> tuple[str, str]:
    p = git(cfg.repo, "log", "-1", "--format=%an%x00%ae", check=False)
    if p.returncode == 0 and "\x00" in p.stdout:
        name, email = p.stdout.strip().split("\x00", 1)
        if name and email:
            return name, email
    m = re.match(r"(.*?)\s*<(.+)>", cfg.author)
    return (m.group(1), m.group(2)) if m else ("FactPack", "factpack@localhost")


def commit_staged(cfg: ArchiveConfig, message: str) -> str | None:
    """Stage the allowed paths, scan, commit. Returns the new commit hash or None if nothing changed."""
    repo = cfg.repo
    present = [p for p in cfg.add_paths if (repo / p).exists()]
    git(repo, "add", "--all", "--", *present)
    names = [n for n in git(repo, "diff", "--cached", "--name-only", "-z").stdout.split("\0") if n]
    if not names:
        return None
    outside = [n for n in names if not any(n == p or n.startswith(p + "/") for p in cfg.add_paths)]
    try:
        if outside:
            raise ArchiveError(f"refusing to commit paths outside v3 scope: {outside[:5]}")
        hits = secret_scan(git(repo, "diff", "--cached", "-U0", "--no-color", "--no-ext-diff").stdout)
        if hits:
            raise ArchiveError("secret scan hit, commit aborted:\n  " + "\n  ".join(hits[:10]))
        verifier = repo / "tools" / "verify_archive.py"
        if cfg.run_verify and verifier.exists():  # opt-in: this runs code from the archive repo
            v = subprocess.run([sys.executable, str(verifier), "--root", str(repo), "--scope", "v3", "--fast"],
                               capture_output=True, text=True, timeout=300)
            if v.returncode == 1:
                raise ArchiveError("verify_archive --scope v3 failed:\n" + v.stdout[-1500:])
    except ArchiveError:
        git(repo, "reset", "--quiet", "--", *present, check=False)  # unstage only; files stay on disk
        raise
    name, email = author_ident(cfg)
    ident = {"GIT_AUTHOR_NAME": name, "GIT_AUTHOR_EMAIL": email, "GIT_COMMITTER_NAME": name,
             "GIT_COMMITTER_EMAIL": email}
    if cfg.commit_trailer:
        message = message.rstrip("\n") + f"\n\n{cfg.commit_trailer}\n"
    p = subprocess.run(["git", "-C", str(repo), "commit", "--quiet", "-F", "-"], input=message, text=True,
                       capture_output=True, timeout=120, env={**os.environ, **_GIT_ENV, **ident})
    if p.returncode != 0:
        raise ArchiveError(f"git commit failed: {(p.stderr or p.stdout).strip()[:500]}")
    return git(repo, "rev-parse", "HEAD").stdout.strip()


def ahead_count(cfg: ArchiveConfig) -> int:
    p = git(cfg.repo, "rev-list", "--count", f"{cfg.remote}/{cfg.branch}..HEAD", check=False)
    return int(p.stdout.strip() or 0) if p.returncode == 0 else 1


def push_with_retry(cfg: ArchiveConfig, tries: int = 3, backoff: float = 10) -> None:
    """fetch → rebase if behind → push; never force. Raises after `tries` failures."""
    repo, up = cfg.repo, f"{cfg.remote}/{cfg.branch}"
    last = ""
    for attempt in range(1, tries + 1):
        try:
            git(repo, "fetch", "--quiet", cfg.remote, cfg.branch)
            if git(repo, "merge-base", "--is-ancestor", up, "HEAD", check=False).returncode != 0:
                r = git(repo, "-c", "rebase.autoStash=true", "rebase", "--quiet", up, check=False)
                if r.returncode != 0:
                    git(repo, "rebase", "--abort", check=False)
                    raise ArchiveError(f"rebase onto {up} failed: {(r.stderr or r.stdout).strip()[:300]}")
            if ahead_count(cfg) == 0:
                return
            git(repo, "push", "--quiet", cfg.remote, f"HEAD:refs/heads/{cfg.branch}", timeout=300)
            return
        except (ArchiveError, subprocess.TimeoutExpired) as exc:
            last = str(exc)
            log.warning("archive: push attempt %d/%d failed: %s", attempt, tries, last[:300])
            if attempt < tries:
                time.sleep(backoff * (3 ** (attempt - 1)))
    raise ArchiveError(f"push failed after {tries} attempts: {last[:300]}")


def days_to_archive(s: Settings, cfg: ArchiveConfig, date: str | None, today: str) -> list[str]:
    if date:
        return [date]
    t = Date.fromisoformat(today)
    days = []
    for back in range(cfg.catchup_days, 0, -1):
        d = (t - timedelta(days=back)).isoformat()
        if is_delivered(s, d) and not (cfg.repo / md_rel(d)).exists():
            days.append(d)
    return days + [today]


def run(s: Settings, date: str | None = None, push: bool = True, push_backoff: float = 10) -> int:
    """Returns 0 when everything requested is archived (or legitimately skipped), 1 on any failure."""
    cfg = load_config(s)
    tz = s.raw.get("timezone", "America/Los_Angeles")
    today = datetime.now(ZoneInfo(tz)).strftime("%Y-%m-%d")
    sub_names = {x["key"]: x["name"] for x in _subsections(s)}
    rc = 0
    with Lock(cfg.lock_path):
        days = days_to_archive(s, cfg, date, today)
        todo = [d for d in days if is_delivered(s, d)]
        for d in days:
            if d not in todo:
                log.info("archive: %s skipped (no delivered.ok)", d)
        repo_ok = True
        try:
            preflight(cfg)
            if todo:
                sync_from_remote(cfg)
        except ArchiveError as exc:
            log.error("archive: repo unavailable: %s", exc)
            repo_ok, rc = False, 1
        committed = []
        for day in todo:
            try:
                digest, md = load_day(s, day)
            except (OSError, ValueError, ArchiveError) as exc:
                log.error("archive: %s unreadable: %s", day, exc)
                rc = 1
                continue
            try:
                ch = write_obsidian(cfg, day, md, digest)
                state = ", ".join(ch) if ch else ("unchanged" if cfg.vault else "disabled")
                log.info("archive: %s obsidian %s", day, state)
            except (OSError, ArchiveError) as exc:
                log.error("archive: %s obsidian failed: %s", day, exc)
                rc = 1
            if not repo_ok:
                continue
            try:
                write_repo_day(cfg, day, md, digest, sub_names, tz)
                h = commit_staged(cfg, commit_message(digest))
                log.info("archive: %s %s", day, f"committed {h[:10]}" if h else "no changes")
                if h:
                    committed.append(h)
            except (OSError, ArchiveError, subprocess.TimeoutExpired) as exc:
                log.error("archive: %s repo step failed: %s", day, exc)
                rc = 1
        if repo_ok and not date:
            try:
                h = write_summaries(s, cfg, today)
                if h:
                    committed.append(h)
                    log.info("archive: summaries committed %s", h[:10])
            except (OSError, ArchiveError, subprocess.TimeoutExpired) as exc:
                log.error("archive: summaries step failed: %s", exc)
                rc = 1
        if repo_ok and push and has_remote(cfg):
            try:
                if committed or ahead_count(cfg) > 0:
                    push_with_retry(cfg, backoff=push_backoff)
                    log.info("archive: pushed %s", git(cfg.repo, "rev-parse", "--short", "HEAD").stdout.strip())
            except (ArchiveError, subprocess.TimeoutExpired) as exc:
                log.error("archive: %s (commits stay local; next run retries)", exc)
                rc = 1
        if repo_ok and committed:
            git(cfg.repo, "gc", "--auto", "--quiet", check=False, timeout=600)
        print(json.dumps({"archived": todo, "commits": committed, "rc": rc}, ensure_ascii=False))
    return rc


def _subsections(s: Settings) -> list[dict[str, Any]]:
    try:
        return s.subsections("ai")
    except (StopIteration, KeyError):
        return []
