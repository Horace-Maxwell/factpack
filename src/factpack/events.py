"""Is this the same event? Which reports belong to one story, and which only look alike."""
from __future__ import annotations

import logging
import re

from .entities import known
from .process import Cluster
from .text import canonical_url, title_sim

log = logging.getLogger(__name__)


def same_event(a: Cluster, b: Cluster) -> bool:
    if a.event_key and a.event_key == b.event_key:
        return True
    if canonical_url(a.lead.url) == canonical_url(b.lead.url):
        return True
    wa, wb = set(a.event_key.split("-")) - {""}, set(b.event_key.split("-")) - {""}
    if len(wa) >= 3 and len(wb) >= 3 and len(wa & wb) / len(wa | wb) >= 0.6:
        return True
    return bool(a.title_zh and b.title_zh and title_sim(a.title_zh, b.title_zh) >= 0.45)


def _subjects(c: Cluster) -> tuple[set[str], set[str]]:
    """Who the story is about: the names the entity table knows (aliases in any language), and those plus the triage
    entity, which is free text and may be a name the table doesn't have."""
    m = known()
    text = f"{c.title_zh} {c.lead.title} {c.entity}"
    names = {name for name, pat in m.patterns if pat.search(text)}
    e = (c.entity or "").strip().lower()
    if e in m.canon:
        names.add(m.canon[e])
    return names, names | ({m.canon.get(e, e)} if e else set())


_STOP = {"the", "and", "for", "with", "from", "that", "this", "into", "after", "over", "says", "said", "will", "have",
         "more", "than", "about", "what", "why", "how", "new", "its", "his", "her", "their", "amid", "video", "news"}


def _words(title: str) -> set[str]:
    return {w for w in re.findall(r"[a-z][a-z0-9]{2,}", (title or "").lower()) if w not in _STOP}


# What kind of story a headline tells, not which one: two startups' funding rounds share most of these words.
_FORM = re.compile(r"融资|估值|营收|收入|利润|财报|季度|同比|环比|[百千万亿]+|美元|人民币|元|收购|完成|发布|推出|上线|开源|模型|参数|激活|任务|成本"
                   r"|宣布|公布|表示|首次|首个|最大|最新|新增|全球|一句话|生成|公司|人工智能|轮|\d+(?:\.\d+)?%?"
                   r"|\b(?:ai|raises?|funding|valuation|round|revenue|billion|million|launch(?:es)?|releases?|models?|series)\b", re.I)


def _story_words(title: str) -> set[str]:
    """What a headline says beyond its form: English words, and character pairs within each run of Chinese."""
    t = _FORM.sub("|", title or "")
    return _words(t) | {run[i:i + 2] for run in re.findall(r"[\u4e00-\u9fff]+", t) for i in range(len(run) - 1)}


def compatible(a: Cluster, b: Cluster) -> bool:
    """A merge is refused when the two stories are plainly about different subjects (one startup's funding round is
    not another's; an Iran tanker strike is not a Russian lab explosion). When the entity table doesn't know one of
    the subjects (a province, a central bank's nickname), the headlines have to share the story itself. A story with
    no subject never blocks a merge, and neither does an error here."""
    try:
        return _compatible(a, b)
    except Exception:  # noqa: BLE001 - a bug in this check must never stop the edition
        log.warning("merge check failed", exc_info=True)
        return True


# subjects too broad to say two stories are one ("AI" is in half the headlines)
_GENERIC_SUBJECTS = {"ai", "人工智能", "llm", "大模型", "模型", "agent", "agents", "ai agent", "智能体", "机器人", "robotics",
                     "芯片", "chips", "startup", "startups", "初创公司", "研究", "research", "市场", "market", "markets",
                     "政府", "government", "科技", "tech", "technology", "综合", "未明确", "n/a"}


def _named_in(a: Cluster, b: Cluster) -> bool:
    """`a`'s triage subject, when the entity table doesn't know it, appears in `b`'s headlines."""
    e = (a.entity or "").strip()
    if len(e) < 2 or e.lower() in known().canon or e.lower() in _GENERIC_SUBJECTS:
        return False
    text = f"{b.title_zh} {b.lead.title}".lower()
    if re.search(r"[A-Za-z]", e):
        named = re.search(r"(?<![a-z0-9])" + re.escape(e.lower()) + r"(?![a-z0-9])", text) is not None
    else:
        named = e in text
    if not named:
        return False
    # and the headlines share something besides that name: a number, or two story words
    ta, tb = (f"{c.title_zh} {c.lead.title}" for c in (a, b))
    nums = set(re.findall(r"\d+(?:\.\d+)?", ta)) & set(re.findall(r"\d+(?:\.\d+)?", tb))
    nums = {n for n in nums if n not in e}
    words = {w for w in _story_words(ta) & _story_words(tb) if w not in e.lower()}
    return bool(nums) or len(words) >= 2


def _compatible(a: Cluster, b: Cluster) -> bool:
    if canonical_url(a.lead.url) == canonical_url(b.lead.url):
        return True
    story_a, story_b = (_story_words(c.title_zh or c.lead.title) for c in (a, b))
    shared = story_a & story_b
    if shared and a.title_zh and b.title_zh and title_sim(a.title_zh, b.title_zh) >= 0.3:  # alike beyond their form
        return True
    wa, wb = (_words(_FORM.sub("|", c.lead.title or "")) for c in (a, b))
    if len(wa & wb) >= 2 and len(wa & wb) / min(len(wa), len(wb)) >= 0.3:  # the English headlines share the story
        return True
    (known_a, all_a), (known_b, all_b) = _subjects(a), _subjects(b)
    if not all_a or not all_b or all_a & all_b:
        return True
    if _named_in(a, b) or _named_in(b, a):  # triage called one "EU" and the other "TikTok"; both headlines say TikTok
        return True
    if known_a and known_b:
        return False
    return len(shared) >= 3 and len(shared) / min(len(story_a), len(story_b)) >= 0.35


def merge_events(clusters: list[Cluster], rejected: list[list[str]] | None = None) -> list[Cluster]:
    """Union same-event clusters (LLM slug, fuzzy slug, same lead URL, similar Chinese title). Cross-language safe.
    Merges between stories about different subjects are refused and listed in `rejected`; a story has to fit one of
    those already in the event, not only its first (the third report of a quake may name just the town)."""
    clusters = sorted(clusters, key=lambda c: (c.importance, len(c.domains)), reverse=True)
    out: list[Cluster] = []
    members: dict[str, list[Cluster]] = {}
    for c in clusters:
        head = next((h for h in out if same_event(h, c)), None)
        if head is not None and not any(compatible(m, c) for m in members[head.id]):
            if rejected is not None:
                rejected.append([head.title_zh or head.lead.title, c.title_zh or c.lead.title])
            head = None
        if head is None:
            out.append(c)
            members[c.id] = [c]
        else:
            members[head.id].append(c)
            head.items.extend(c.items)
            head.importance = max(head.importance, c.importance)
    return out
