"""Self-evolution: source health (auto-disable / re-enable), source discovery, people discovery, taxonomy signals.

Runs after each delivered daily (`factpack evolve`). Every change is written to the instance's state/ directory
(sources.auto.yaml, overrides.yaml, people.yaml, sources.people.yaml — never to hand-edited files) and logged in
state/CHANGELOG-evolve.md, so it is reviewable and reversible with git. Without an instance, state/ is <data home>/data/state.
"""
from __future__ import annotations

import json
import logging
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus, urljoin

import feedparser
import httpx
import yaml

from .config import DEFAULTS_DIR, Settings, load, state_dir
from .net import DEFAULT_UA, ROBOTS, Response, safe_get
from .text import domain, has_cjk
from .util import atomic_write, load_yaml

log = logging.getLogger(__name__)
UTC = timezone.utc

# domains that are platforms/aggregators, not publishers worth a feed of their own
PLATFORM = {
    "github.com", "huggingface.co", "x.com", "twitter.com", "youtube.com", "youtu.be", "google.com", "reddit.com",
    "arxiv.org", "alphaxiv.org", "linkedin.com", "medium.com", "substack.com", "wikipedia.org", "ycombinator.com",
    "techmeme.com", "t.co", "bit.ly", "apple.com", "threads.net", "bsky.app", "facebook.com", "instagram.com",
    "tiktok.com", "weibo.com", "weixin.qq.com", "qq.com", "bilibili.com", "zhihu.com", "notion.site", "docs.google.com",
}
# sources whose items point at third-party publishers (discovery evidence)
AGGREGATOR_KINDS = {"hn_algolia", "follow_builders", "github_search", "hf_spaces", "hf_models", "hf_papers", "alphaxiv"}
FEED_PATHS = ["/feed", "/rss", "/rss.xml", "/feed.xml", "/atom.xml", "/index.xml", "/blog/rss.xml", "/blog/feed",
              "/news/rss.xml", "/blog/atom.xml", "/feed/"]

def _state(name: str) -> Path:
    """Evolve-managed files live in the instance's state/ dir (or <data home>/data/state without an instance)."""
    return state_dir() / name


def _people_registry() -> Path:
    """The evolved people list if it exists, else the hand-made seed shipped in defaults/."""
    p = _state("people.yaml")
    return p if p.exists() else DEFAULTS_DIR / "people.yaml"


def _yaml(p: Path, default: Any) -> Any:
    return (load_yaml(p) or default) if p.exists() else default


def _write_yaml(p: Path, data: Any, header: str) -> None:
    text = header + yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=200)
    if not (p.exists() and p.read_text() == text):  # write only on change (no churn), atomically
        atomic_write(p, text)


def _days(settings: Settings, day: str, n: int) -> list[Path]:
    d0 = datetime.strptime(day, "%Y-%m-%d")
    out = []
    for k in range(n):
        p = settings.data_dir / "out" / (d0 - timedelta(days=k)).strftime("%Y-%m-%d")
        if p.exists():
            out.append(p)
    return out


def _triage_rows(settings: Settings, day: str, n: int) -> list[tuple[str, dict[str, Any]]]:
    rows = []
    for d in _days(settings, day, n):
        f = d / "triage.jsonl"
        if f.exists():
            rows += [(d.name, json.loads(line)) for line in f.read_text().splitlines() if line.strip()]
    return rows


# ------------------------------------------------------------------ 1. source health

def update_health(settings: Settings, day: str) -> dict[str, list[str]]:
    hp = settings.data_dir / "health.json"
    health: dict[str, dict[str, Any]] = json.loads(hp.read_text()) if hp.exists() else {}
    fh = settings.data_dir / "out" / day / "fetch_health.json"
    if fh.exists():
        for sid, r in json.loads(fh.read_text()).items():
            h = health.setdefault(sid, {"fails": 0, "runs": 0})
            if h.get("last_day") == day:
                continue  # one count per day
            h["last_day"], h["runs"] = day, h["runs"] + 1
            if r["ok"]:
                h["fails"], h["last_ok"] = 0, day
                if r.get("newest"):
                    h["newest"] = max(h.get("newest") or "", r["newest"])
            else:
                h["fails"] += 1
                h["last_error"] = r.get("error")
    hp.write_text(json.dumps(health, indent=1))

    ov = _yaml(_state("overrides.yaml"), {"disabled": {}})
    ov.setdefault("disabled", {})
    changes: dict[str, list[str]] = {"disabled": [], "reenabled": []}
    now = datetime.now(UTC)
    for sid, h in health.items():
        if sid in ov["disabled"]:
            continue
        stale = h.get("newest") and (now - datetime.fromisoformat(h["newest"])).days > 60 and h["runs"] >= 3
        if h["fails"] >= 7 or stale:
            reason = f"{h['fails']} consecutive failures ({h.get('last_error')})" if h["fails"] >= 7 else f"no new items since {h['newest'][:10]}"
            ov["disabled"][sid] = {"since": day, "reason": reason}
            changes["disabled"].append(f"{sid}: {reason}")
    _write_yaml(_state("overrides.yaml"), ov, "# managed by factpack evolve — auto-disabled sources (delete an entry to re-enable)\n")
    return changes


def probe_disabled(settings: Settings) -> list[str]:
    """Weekly: re-test auto-disabled sources; re-enable those that work and are fresh again."""
    ov = _yaml(_state("overrides.yaml"), {"disabled": {}})
    by_id = {s.id: s for s in load().sources}
    rsshub = ((settings.raw.get("rsshub") or {}).get("base_url") or "").rstrip("/")
    back = []
    for sid in list(ov.get("disabled", {})):
        src = by_id.get(sid)
        if not src or src.kind not in ("rss", "atom"):
            continue
        ok, newest = _probe_feed(src.url, trusted=bool(rsshub) and src.url.startswith(rsshub + "/"))
        if ok and newest and (datetime.now(UTC) - newest).days <= 21:
            ov["disabled"].pop(sid)
            back.append(sid)
    _write_yaml(_state("overrides.yaml"), ov, "# managed by factpack evolve — auto-disabled sources (delete an entry to re-enable)\n")
    return back


# ------------------------------------------------------------------ 2. source discovery

def _probe_feed(url: str, trusted: bool = False) -> tuple[bool, datetime | None]:
    """`trusted`: the URL is on the user's own RSSHub (rsshub.base_url), which may be localhost or a compose service
    name, so it skips the public-address check that guards third-party URLs."""
    try:
        if trusted:
            h = httpx.get(url, headers={"User-Agent": DEFAULT_UA}, timeout=12, follow_redirects=False)
            r = Response(h.status_code, str(h.url), h.headers, h.content)
        else:
            r = safe_get(url, DEFAULT_UA, timeout=12)
        if r.status >= 400:
            return False, None
        fp = feedparser.parse(r.content)
        if len(fp.entries) < 5:
            return False, None
        dates = [datetime(*e.published_parsed[:6], tzinfo=UTC) for e in fp.entries if e.get("published_parsed")]
        dates += [datetime(*e.updated_parsed[:6], tzinfo=UTC) for e in fp.entries if e.get("updated_parsed")]
        return True, max(dates) if dates else None
    except Exception:
        return False, None


def find_feed(dom: str) -> tuple[str, str] | None:
    """RSS autodiscovery on the homepage, then common feed paths. Returns (feed_url, feed_title).
    Only https feeds on the candidate's own domain are accepted, and robots.txt is respected."""
    for base in (f"https://{dom}", f"https://www.{dom}"):
        if not ROBOTS.allowed(base + "/"):
            continue
        try:
            r = safe_get(base, DEFAULT_UA, timeout=12)
        except Exception:
            continue
        cands = []
        if r.status < 400:
            for m in re.finditer(r"<link[^>]+>", r.text[:200000], re.I):
                tag = m.group(0)
                if re.search(r"rel=[\"']?alternate", tag, re.I) and re.search(r"(rss|atom)\+xml", tag, re.I):
                    href = re.search(r"href=[\"']([^\"']+)", tag, re.I)
                    if href:
                        cands.append(urljoin(r.url, href.group(1)))
        cands += [base + p for p in FEED_PATHS]
        for u in dict.fromkeys(cands):
            if "comments" in u or not u.startswith("https://") or domain(u) != dom or not ROBOTS.allowed(u):
                continue
            ok, newest = _probe_feed(u)
            if ok and newest and (datetime.now(UTC) - newest).days <= 21:
                try:
                    title = feedparser.parse(safe_get(u, DEFAULT_UA, timeout=12).content).feed.get("title", dom)
                except Exception:
                    title = dom
                return u, re.sub(r"\s+", " ", title).strip()[:60] or dom
    return None


def discover_sources(settings: Settings, day: str, max_new: int = 5) -> list[str]:
    srcs = load().sources
    kinds = {s.id: s.kind for s in srcs}
    tiers = {s.id: s.tier for s in srcs}
    known = {domain(s.url) for s in srcs}
    rows = _triage_rows(settings, day, 14)
    # domains reached directly by a registered (non-aggregator) feed are already covered
    for _, r in rows:
        for it in r["items"]:
            if kinds.get(it["source_id"]) not in AGGREGATOR_KINDS and tiers.get(it["source_id"]) != "aggregator" \
                    and "news.google.com" not in it["url"]:
                known.add(domain(it["url"]))
    ev: dict[str, dict[str, Any]] = defaultdict(lambda: {"n": 0, "days": set(), "imp": [], "secs": Counter()})
    for d, r in rows:
        if r["importance"] < 6:
            continue
        for it in r["items"]:
            dom = domain(it["url"])
            if not dom or dom in known or dom in PLATFORM or "news.google.com" in it["url"] or dom.startswith("127.0.0"):
                continue
            e = ev[dom]
            e["n"] += 1
            e["days"].add(d)
            e["imp"].append(r["importance"])
            e["secs"][(r["section"], r.get("subsection"))] += 1
    tried = _yaml(settings.data_dir / "discovery_tried.yaml", {})
    cands = sorted(((dom, e) for dom, e in ev.items() if e["n"] >= 3 and len(e["days"]) >= 2 and tried.get(dom) != "nofeed"),
                   key=lambda x: (len(x[1]["days"]), x[1]["n"]), reverse=True)
    # New publishers go to a review queue unless evolve.review_new_sources is false (then they go live directly).
    review = bool((settings.raw.get("evolve") or {}).get("review_new_sources", True))
    target = _state("sources.pending.yaml" if review else "sources.auto.yaml")
    auto = _yaml(target, [])
    have = {a["id"] for a in auto} | {a["id"] for a in _yaml(_state("sources.auto.yaml"), [])}
    added = []
    for dom, e in cands[: max_new * 3]:
        if len(added) >= max_new:
            break
        sid = "auto-" + re.sub(r"[^a-z0-9]+", "-", dom).strip("-")
        if sid in have:
            continue
        found = find_feed(dom)
        tried[dom] = "ok" if found else "nofeed"
        if not found:
            continue
        url, title = found
        (sec, sub), _ = e["secs"].most_common(1)[0]
        entry = {"id": sid, "name": title, "url": url, "kind": "rss", "section": sec or "ai",
                 "tier": "editorial", "lang": "zh" if has_cjk(title) else "en", "priority": 4,
                 "notes": f"auto-discovered {day}: {e['n']} important items over {len(e['days'])} days via aggregators; "
                          f"avg importance {sum(e['imp']) / len(e['imp']):.1f}"}
        if sec == "ai" and sub:
            entry["subsection"] = sub
        auto.append(entry)
        added.append(f"{title} ({url}) → {sec}/{sub or ''}")
    _write_yaml(settings.data_dir / "discovery_tried.yaml", tried, "")
    header = ("# managed by factpack evolve — discovered publishers awaiting review: move approved entries to\n"
              "# sources.auto.yaml (or your own sources file); this file is never loaded\n" if review else
              "# managed by factpack evolve — auto-discovered sources (set enabled: false to veto)\n")
    _write_yaml(target, auto, header)
    return added


# ------------------------------------------------------------------ 3. people discovery

def _norm_person(name: str) -> str:
    name = re.split(r"[，,（(]", name)[0].strip()
    return name if has_cjk(name) else " ".join(w.capitalize() if w.islower() else w for w in name.split())


def discover_people(settings: Settings, day: str) -> list[str]:
    if not settings.subsections("ai"):  # people are followed by the AI edition's "people" sub-section
        return []
    reg = _yaml(_people_registry(), [])
    known = {a.lower() for p in reg for a in [p["name"], *p.get("aliases", [])]}
    mentions: dict[str, set[str]] = defaultdict(set)
    count: Counter = Counter()
    for d, r in _triage_rows(settings, day, 14):
        if r["section"] != "ai":
            continue
        for p in r.get("people") or []:
            n = _norm_person(p)
            if 2 <= len(n) <= 40:
                mentions[n].add(d)
                count[n] += 1
    for d in _days(settings, day, 14):
        f = d / "digest.json"
        if f.exists():
            for c in json.loads(f.read_text()).get("cards", []):
                if c.get("speaker") and c.get("section") == "ai":
                    n = _norm_person(c["speaker"])
                    mentions[n].add(d.name)
                    count[n] += 2  # quoted speakers weigh more
    cands = [(n, k) for n, k in count.most_common() if k >= 3 and len(mentions[n]) >= 2 and n.lower() not in known][:20]
    verdict = verify_people(settings, [n for n, _ in cands])
    added = []
    for n, k in cands:
        v = verdict.get(n)
        if not v:
            continue
        reg.append({"name": n, "aliases": v.get("aliases", []), "role": v.get("role", ""), "auto": True, "since": day, "mentions_14d": k})
        known.add(n.lower())
        added.append(f"{n}（{v.get('role', '')}）")
        if len(added) >= 8:
            break
    _write_yaml(_state("people.yaml"), reg, "# tracked AI people — seeded by hand, extended by factpack evolve (auto: true)\n")
    regenerate_people_feeds(reg)
    return added


def verify_people(settings: Settings, names: list[str]) -> dict[str, dict[str, Any]]:
    """LLM gate: only real people who matter for AI (founders, researchers, executives, investors, policymakers on AI)."""
    if not names:
        return {}
    from .llm import LLM, LLMError
    p = ("下面是新闻里反复出现的人名。判断每个人是否是 AI 行业的关键人物（AI 公司创始人/高管、AI 研究者、AI 投资人、"
         "主导 AI 政策的官员、AI 领域知名评论者）。政治人物、体育/娱乐人物、只是偶然出现在 AI 新闻里的人都不算。"
         '输出 JSON：{"people":[{"name":"原样","is_ai_figure":true/false,"role":"一句话身份","aliases":["常见中英文别名"]}]}\n'
         + "\n".join(names))
    try:
        r = LLM(settings).json("triage", "你是严谨的事实核查编辑，只输出 JSON。", p, max_tokens=2000)
    except LLMError:
        return {}
    return {x["name"]: x for x in r.get("people", []) if x.get("is_ai_figure")}


def regenerate_people_feeds(reg: list[dict[str, Any]], batch: int = 6) -> None:
    """Google News search feeds, batched OR-queries of tracked people (en and zh)."""
    en = [p["name"] for p in reg if not has_cjk(p["name"]) and p.get("enabled", True)]
    zh = [p["name"] for p in reg if has_cjk(p["name"]) and p.get("enabled", True)]
    feeds = []
    for lang, names, loc in (("en", en, "hl=en-US&gl=US&ceid=US:en"), ("zh", zh, "hl=zh-CN&gl=CN&ceid=CN:zh-Hans")):
        for i in range(0, len(names), batch):
            group = names[i : i + batch]
            q = " OR ".join(f'"{n}"' for n in group)
            feeds.append({"id": f"people-gnews-{lang}-{i // batch + 1}", "name": f"Google News 人物追踪 {lang} #{i // batch + 1}",
                          "url": f"https://news.google.com/rss/search?q={quote_plus(q)}+when:1d&{loc}", "kind": "rss",
                          "section": "ai", "subsection": "people", "tier": "aggregator", "lang": lang, "priority": 5,
                          "notes": "generated from people.yaml: " + ", ".join(group)})
    _write_yaml(_state("sources.people.yaml"), feeds, "# generated by factpack evolve from people.yaml — do not edit by hand\n")


# ------------------------------------------------------------------ 4. taxonomy signal

def taxonomy_signal(settings: Settings, day: str) -> dict[str, Any]:
    rows = [r for _, r in _triage_rows(settings, day, 7) if r["section"] == "ai"]
    other = [r["title_zh"] for r in rows if r.get("raw_subsection") == "other"]
    by_sub = Counter(r["subsection"] for r in rows)
    return {"ai_items_7d": len(rows), "by_subsection_7d": dict(by_sub), "unclassified_7d": len(other), "unclassified_samples": other[:15]}


# ------------------------------------------------------------------ entry

def run(day: str) -> dict[str, Any]:
    s = load()
    health = update_health(s, day)
    reenabled = probe_disabled(s) if datetime.strptime(day, "%Y-%m-%d").weekday() == 6 else []
    added = discover_sources(s, day)
    people = discover_people(s, day)
    report = {"day": day, "sources_added": added, "sources_disabled": health["disabled"], "sources_reenabled": reenabled,
              "people_added": people, "taxonomy": taxonomy_signal(s, day)}
    ev = s.data_dir / "evolve"
    ev.mkdir(exist_ok=True)
    (ev / f"{day}.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
    (ev / "latest.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
    lines = [f"- 新增信源：{a}" for a in added] + [f"- 停用信源：{d}" for d in health["disabled"]] + \
            [f"- 恢复信源：{r}" for r in reenabled] + [f"- 新增人物：{p}" for p in people]
    if lines:
        with _state("CHANGELOG-evolve.md").open("a") as f:
            f.write(f"\n## {day}\n" + "\n".join(lines) + "\n")
    return report


def last_evolve_summary(settings: Settings) -> dict[str, int]:
    p = settings.data_dir / "evolve" / "latest.json"
    if not p.exists():
        return {}
    r = json.loads(p.read_text())
    return {"day": r["day"], "sources_added": len(r["sources_added"]), "people_added": len(r["people_added"]),
            "sources_disabled": len(r["sources_disabled"])}
