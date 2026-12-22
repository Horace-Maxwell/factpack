"""Story memory: has the reader already been told this?

Comparing headlines misses most repeats, because the next outlet words the story differently. So for every new card the
rules look up the most similar cards of the last two weeks (`Memory.similar`: rare words, names and figures count more
than common ones), and a model says whether one of them told the same event and what the new card adds (`judge`). The
model only proposes. The rules decide (`decide`): what it calls new has to be in the new card and missing from the old
one, a story is dropped only when nothing is new, and any doubt keeps the card."""
from __future__ import annotations

import json
import logging
import math
import re
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from types import SimpleNamespace
from typing import Any

from .config import Settings
from .editorial import Plan, leave_out
from .entities import known
from .events import compatible
from .i18n import lang_of, t
from .llm import LLM, LLMFatal
from .process import recent_editions
from .prompts import prompt, system_prompt

log = logging.getLogger(__name__)
BIG = 8.0  # a story this important is only ever labelled: missing it costs more than reading it twice

_LATIN = re.compile(r"[a-z][a-z0-9]*(?:[.\-+][a-z0-9]+)*|\d+(?:[.,]\d+)*")
_CJK_RUN = re.compile(r"[\u4e00-\u9fff]+")


def terms(card: dict[str, Any]) -> Counter[str]:
    """What a card is about: Latin names and words, figures, and character pairs of its Chinese text. The headline
    counts twice; the original headline helps when two outlets were translated differently."""
    out: Counter[str] = Counter()
    for key, weight in (("title_zh", 2), ("title", 1), ("lede", 1), ("body", 1)):
        text = str(card.get(key) or "").lower()
        for word in _LATIN.findall(text):
            if len(word) > 1:
                out[word] += weight
        for run in _CJK_RUN.findall(text):
            for i in range(len(run) - 1):
                out[run[i:i + 2]] += weight
    return out


class Memory:
    """The delivered cards of the last days, searchable by story. `cards` = (day, card) pairs; `bags` = their `terms`,
    for a caller who has them already."""

    def __init__(self, cards: list[tuple[str, dict[str, Any]]], bags: list[Counter[str]] | None = None):
        self.cards = cards
        bags = bags or [terms(c) for _, c in cards]
        df = Counter(t for b in bags for t in b)
        n = max(1, len(bags))
        self._idf = {t: math.log(1 + n / k) for t, k in df.items()}
        self._rare = math.log(1 + n)
        self._where: dict[str, list[tuple[int, float]]] = defaultdict(list)  # term → the cards that use it, and how much
        for i, b in enumerate(bags):
            for term, x in self._vector(b).items():
                self._where[term].append((i, x))

    def _vector(self, bag: Counter[str]) -> dict[str, float]:
        v = {t: (1 + math.log(k)) * self._idf.get(t, self._rare) for t, k in bag.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {t: x / norm for t, x in v.items()}

    def similar(self, card: dict[str, Any], k: int = 4, floor: float = 0.1) -> list[tuple[float, str, dict[str, Any]]]:
        """The `k` most similar earlier cards, best first, as (similarity, day, card)."""
        score = [0.0] * len(self.cards)
        for term, x in self._vector(terms(card)).items():
            for i, w in self._where.get(term, ()):
                score[i] += x * w
        best = sorted(((s, i) for i, s in enumerate(score) if s >= floor), key=lambda s: (-s[0], -s[1]))[:k]
        return [(s, *self.cards[i]) for s, i in best]


# ------------------------------------------------------------------ the question and the decision

@dataclass
class Case:
    """One new card and the earlier cards it might repeat."""
    card: dict[str, Any]
    old: list[tuple[str, dict[str, Any]]]


@dataclass
class Verdict:
    action: str                     # keep | label | drop
    day: str = ""                   # when the reader was told
    old: dict[str, Any] | None = None
    new: str = ""                   # what the new card adds, in its own words


def cases(cards: list[dict[str, Any]], recent: list[tuple[str, dict[str, Any]]], today: str, k: int = 4,
          floor: float = 0.04) -> list[Case]:
    """For each new card, its most similar cards among the delivered ones and among today's more important ones (so of
    two write-ups in one edition only the lesser can go)."""
    order = sorted(cards, key=lambda c: -float(c.get("importance") or 0))
    place = {str(c["id"]): i for i, c in enumerate(order)}
    mem = Memory([*recent, *((today, c) for c in order)])
    out = []
    for c in order:
        hits = [(day, old) for _, day, old in mem.similar(c, k=k + len(order), floor=floor)
                if not (day == today and place.get(str(old.get("id")), -1) >= place[str(c["id"])])]
        if hits:
            out.append(Case(c, hits[:k]))
    return out


def question(batch: list[Case], settings: Settings | None = None) -> str:
    """The prompt for a batch of cases (prompts/memory.md, or its general version)."""
    def told(c: dict[str, Any], body: int) -> dict[str, str]:
        return {"title": str(c.get("title_zh") or c.get("title") or ""), "body": str(c.get("body") or c.get("lede") or "")[:body]}

    rows = "\n".join(json.dumps({"new": {"id": str(x.card["id"]), **told(x.card, 400)},
                                 "old": [{"n": n, "day": day[5:], **told(o, 260)} for n, (day, o) in enumerate(x.old, 1)]},
                                ensure_ascii=False) for x in batch)
    return prompt(settings, "memory", items=rows)


def _plain(s: str) -> str:
    return re.sub(r"[\W_]+", "", s or "").lower()


def same_subject(a: dict[str, Any], b: dict[str, Any]) -> bool:
    """The check that stops wrong merges (events.compatible), on finished cards: one company's launch is never a
    repeat of another's, whatever the model says."""
    def story(c: dict[str, Any]) -> Any:
        first = next(iter(c.get("sources") or []), {})
        return SimpleNamespace(title_zh=str(c.get("title_zh") or ""), entity="",
                               lead=SimpleNamespace(title=str(c.get("title") or ""), url=str(first.get("url") or c.get("id"))))

    return compatible(story(a), story(b))


_COMMON = {"ai", "agent", "agents", "token", "tokens", "api", "app", "ceo", "cto", "cfo", "gb", "tb", "mw", "gw", "usd", "llm",
           "gpu", "cpu", "pc", "ipo", "the", "and", "for", "with", "of", "to", "in", "on", "at", "by", "from", "its", "is"}


def names_more(card: dict[str, Any], old: dict[str, Any]) -> bool:
    """The headline names someone or something the old card never mentions ("X files for an IPO; Y joins Z" after a
    card about X's IPO), in Latin letters or, in any language, from the entity table."""
    head = str(card.get("title_zh") or card.get("title") or "")
    before = " ".join(str(old.get(f) or "") for f in ("title_zh", "title", "lede", "body", "context"))
    rest = head
    for _, pat in known().patterns:
        if pat.search(head):
            if not pat.search(before):
                return True
            rest = pat.sub(" ", rest)  # known in some language: compared through the table, not letter by letter
    plain = _plain(before)
    return any(re.search(r"[a-z]", w) and w not in _COMMON and _plain(w) not in plain
               for w in _LATIN.findall(rest.lower()) if len(w) > 1)


def decide(case: Case, answer: dict[str, Any], today: str = "") -> Verdict:
    """What to do with a card, given the model's answer. Dropping needs a clear answer: the same event as a card that
    was really shown to the model, about the same subject, nothing new, and no new name in the headline; and the day's
    big stories are never dropped. Everything else keeps the card, labelled when it continues an earlier one."""
    same = answer.get("same")
    picks = [case.old[n - 1] for n in (same if isinstance(same, list) else [])
             if isinstance(n, int) and not isinstance(n, bool) and 1 <= n <= len(case.old)
             and same_subject(case.card, case.old[n - 1][1])]
    if not picks or not isinstance(answer.get("new"), str):
        return Verdict("keep")
    day, old = max(picks, key=lambda p: p[0])  # the last time the reader heard of it
    new = answer["new"].strip()
    if not new and float(case.card.get("importance") or 0) < BIG and not names_more(case.card, old):
        return Verdict("drop", day, old)
    if day == today:  # another side of a story in the same edition: nothing to follow up on
        earlier = [p for p in picks if p[0] != today]
        if not earlier:
            return Verdict("keep")
        day, old = max(earlier, key=lambda p: p[0])
    text = _plain(" ".join(str(case.card.get(f) or "") for f in ("title_zh", "title", "lede", "body")))
    return Verdict("label", day, old, new if len(_plain(new)) >= 4 and _plain(new) in text else "")


def check(llm: Any, system: str, cards: list[dict[str, Any]], recent: list[tuple[str, dict[str, Any]]], today: str,
          batch: int = 10, max_drop: float = 0.35, workers: int = 4, settings: Settings | None = None) -> dict[str, Verdict]:
    """A verdict for every card that continues or repeats an earlier one. If a batch fails its cards go out as they
    are; if implausibly many cards look like repeats, none is dropped, only labelled.

    The model sees card text only, and the cards were already checked against their sources."""
    todo = cases(cards, recent, today)
    out: dict[str, Verdict] = {}

    def ask(chunk: list[Case]) -> dict[str, Verdict]:
        try:
            r = llm.json("editor", system, question(chunk, settings), max_tokens=3000)
        except LLMFatal:
            raise
        except Exception as e:  # noqa: BLE001 - never worth losing an edition over
            log.warning("story memory skipped for %d cards: %s", len(chunk), e)
            return {}
        rows = r.get("results") if isinstance(r, dict) else None
        mine = {str(c.card["id"]): c for c in chunk}
        got: dict[str, Verdict] = {}
        for row in rows if isinstance(rows, list) else []:
            cid = str(row.get("id")) if isinstance(row, dict) else ""
            if cid in mine and cid not in got:
                got[cid] = decide(mine[cid], row, today)
        return got

    with ThreadPoolExecutor(workers) as ex:
        for got in ex.map(ask, [todo[i:i + batch] for i in range(0, len(todo), batch)]):
            out.update({cid: v for cid, v in got.items() if v.action != "keep"})
    drops = [v for v in out.values() if v.action == "drop"]
    if len(drops) > max_drop * max(1, len(cards)):
        log.warning("story memory called %d of %d cards repeats; labelling them instead", len(drops), len(cards))
        for v in drops:
            v.action = "label"
    return out


def remember(settings: Settings, day: str, llm: LLM, plan: Plan, cards: dict[str, dict[str, Any]],
             by_id: dict[str, Any]) -> dict[str, list[list[str]]]:
    """Drop the stories the reader was already told and say what is new in those that go on. Returns what it
    did, for the edition's meta. A bug here must never stop the edition."""
    log_: dict[str, list[list[str]]] = {"dropped": [], "labelled": []}
    days = int(settings["selection"].get("story_memory_days", 14))
    if days <= 0:
        return log_
    try:
        recent = [(past, c) for past, d in recent_editions(settings, day, days) for c in d.get("cards", [])]
        mine = [{**cards[i], "id": i, "importance": by_id[i].importance, "title": by_id[i].lead.title,
                 "title_zh": cards[i].get("title_zh") or by_id[i].title_zh} for i in plan.ordered_ids() if i in cards]
        verdicts = check(llm, system_prompt(settings), mine, recent, day, workers=settings["llm"]["workers"], settings=settings)
        title = {str(c["id"]): str(c["title_zh"]) for c in mine}
        gone: set[str] = set()
        for cid, v in verdicts.items():
            before = str((v.old or {}).get("title_zh") or (v.old or {}).get("title") or "")
            if v.action == "drop":
                twin = by_id.get(str((v.old or {}).get("id"))) if v.day == day else None
                if twin is not None:  # two write-ups in one edition: the one that stays gets the other's sources
                    twin.items.extend(by_id[cid].items)
                gone.add(cid)
                log_["dropped"].append([title[cid], v.day, before])
            elif v.day != day:
                key = "followup_new" if v.new else "followup_dated"
                plan.followups[cid] = t(lang_of(settings), key, day=v.day[5:], h=before[:40], new=v.new[:50])
                log_["labelled"].append([title[cid], v.day, before, v.new])
        leave_out(plan, gone)
    except LLMFatal:
        raise
    except Exception as e:  # noqa: BLE001
        log.warning("story memory skipped: %s", e)
    return log_
