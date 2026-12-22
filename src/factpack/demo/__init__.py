"""`factpack demo`: the real pipeline on fictional news, offline, with no API key.

The input is a frozen pool of 12 fictional articles (fixture.json; every publisher, company, person and place is made
up, and links use the reserved .example domain), with three smaller days before it (earlier.json) so that the app has
stories to follow. A scripted model stands in for the LLM. It makes the mistakes real
models make: an invented number, a misquote, a wrong headline, and it obeys an instruction hidden in a press release.
Everything else is the production code path: clustering, pre-ranking, editor quotas, grounding, sanitizing, rendering.

The guards are then checked against the written edition, not assumed: if one fails, the demo says so and exits 1.
"""
from __future__ import annotations

import json
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .. import config
from ..fetch import Item
from ..interests import Interests
from ..llm import LLMStats
from ..pipeline import edit
from ..pool import Pool
from ..text import canonical_url
from ..util import atomic_write

FIXTURE = Path(__file__).with_name("fixture.json")
EARLIER = Path(__file__).with_name("earlier.json")
NOTE = {"en": "A demo: every outlet, company, person and event here is invented.",
        "zh": "这是演示：这里的媒体、公司、人物和事件都是虚构的。"}


def load_fixture(lang: str = "en") -> dict[str, Any]:
    """The fixture for one output language: shared articles plus that language's scripted model answers."""
    fx = json.loads(FIXTURE.read_text())
    if lang != "zh":
        fx.update(fx[lang])
    return fx


def earlier_fixtures(lang: str = "en") -> list[dict[str, Any]]:
    """The editions of the days before, in the shape `load_fixture` returns, so that a story has a past to follow."""
    out = []
    for d in json.loads(EARLIER.read_text())["days"]:
        fx: dict[str, Any] = {"day": d["day"], "now": f"{d['day']}T12:00:00+00:00", "articles": [], "triage": {}, "cards": {}}
        lineup: dict[str, Any] = {"ai": {}, "global": [], "finance": [], "tech": []}
        for s in d["stories"]:
            key, card = s["key"], s[lang]
            fx["articles"] += [{"key": key, "source_id": urlparse(a["url"]).hostname, "source_name": a["source"], "section": s["section"],
                                "subsection": s.get("sub"), "lang": "en", "summary": "", "engagement": {}, **a} for a in s["articles"]]
            fx["triage"][key] = {"section": s["section"], "subsection": s.get("sub"), "importance": s["importance"],
                                 "event": s["event"], "entity": card["entity"], "title_zh": card["title"]}
            fx["cards"][key] = {"title_zh": card["title"], "perspectives": [],
                                **{k: v for k, v in card.items() if k not in ("title", "entity")}}
            (lineup["ai"].setdefault(s["sub"], []) if s["section"] == "ai" else lineup[s["section"]]).append(key)
        w = d["wrap"][lang]
        fx["editor"] = {"theme": w["theme"], "headline": d["stories"][0]["key"], "lineup": lineup}
        fx["wrap"] = {**w, "tldr": [dict(zip(("key", "line"), x)) for x in w["tldr"]],
                      "calendar": [dict(zip(("when", "what", "key"), x)) for x in w["calendar"]],
                      "numbers": [dict(zip(("value", "what", "key"), x)) for x in w["numbers"]]}
        out.append(fx)
    return out


def settings_for(out: Path, lang: str) -> config.Settings:
    """The shipped settings with the demo's own data folder: it neither reads nor changes real editions."""
    s = config.load(own=False)
    s.raw["paths"]["data_dir"] = str(out.resolve())
    s.raw.setdefault("output", {})["language"] = lang
    s.raw["reader"] = {"note": NOTE["zh" if lang == "zh" else "en"]}
    return s


def edition_of(s: config.Settings, fx: dict[str, Any], out: Path) -> tuple[dict[str, Any] | None, ScriptedLLM]:
    """One day's edition from its fixture, through the production pipeline."""
    pool, cache = build_pool(fx)
    llm = ScriptedLLM(fx)
    day_dir = out / fx["day"]
    day_dir.mkdir(parents=True, exist_ok=True)
    return edit(s, pool, llm, day_dir, lambda name: None, {}, cache, generated_at=datetime.fromisoformat(fx["now"]), who=Interests()), llm


def write_earlier(s: config.Settings, out: Path, lang: str) -> None:
    for fx in earlier_fixtures(lang):
        digest, _ = edition_of(s, fx, out)
        atomic_write(out / fx["day"] / "digest.json", json.dumps(digest, ensure_ascii=False, indent=1))


class ScriptedLLM:
    """Answers each pipeline stage from the fixture, keyed by the article titles it finds in the prompt."""

    def __init__(self, fx: dict[str, Any]):
        self.fx = fx
        self.stats = LLMStats()
        self.key_of_title = {a["title"]: a["key"] for a in fx["articles"]}
        self.key_of_id: dict[str, str] = {}
        self.id_of_key: dict[str, str] = {}

    def _rows(self, prompt: str) -> list[dict[str, Any]]:
        rows = []
        for line in prompt.splitlines():
            line = line.strip()
            if line.startswith("{") and '"id"' in line:
                try:
                    rows.append(json.loads(line))
                except ValueError:
                    pass
        return rows

    def _learn(self, rows: list[dict[str, Any]]) -> None:
        for r in rows:
            key = self.key_of_title.get(r.get("title", ""))
            if key:
                self.key_of_id[str(r["id"])] = key
                self.id_of_key.setdefault(key, str(r["id"]))

    def json(self, role: str, system: str, user: str, max_tokens: int = 4000) -> Any:
        self.stats.add(calls=1, ok=1)
        rows = self._rows(user)
        self._learn(rows)
        fx = self.fx
        if role == "triage":
            return {"items": [{"id": r["id"], **fx["triage"][self.key_of_id[str(r["id"])]]} for r in rows
                              if str(r["id"]) in self.key_of_id]}
        if role == "card":
            return {"cards": [{"id": r["id"], **fx["cards"][self.key_of_id[str(r["id"])]]} for r in rows
                              if str(r["id"]) in self.key_of_id]}
        if '"same"' in user:  # story memory: the demo has no earlier editions
            return {"results": []}
        if '"tldr"' in user:  # the wrap stage (cover lines, take, calendar, numbers)
            w, ids = fx["wrap"], self.id_of_key
            return {"theme": w["theme"], "ai_theme": w["ai_theme"], "take": w["take"],
                    "tldr": [{"id": ids.get(t["key"]), "line": t["line"]} for t in w["tldr"]],
                    "calendar": [{"when": c["when"], "what": c["what"], "id": ids.get(c["key"], "")} for c in w["calendar"]],
                    "numbers": [{"value": n["value"], "what": n["what"], "id": ids.get(n["key"])} for n in w["numbers"]]}
        e = fx["editor"]  # the editor-in-chief
        ids = self.id_of_key

        def conv(v: Any) -> Any:
            if isinstance(v, dict):
                return {k: conv(x) for k, x in v.items()}
            return [ids[k] for k in v if k in ids]
        return {"theme": e["theme"], "headline": ids.get(e["headline"], ""), "lineup": conv(e["lineup"]),
                "followups": {}, "guide": [], "risks": []}

    def balance(self) -> None:
        return None


def build_pool(fx: dict[str, Any]) -> tuple[Pool, dict[str, Any]]:
    now = datetime.fromisoformat(fx["now"])
    items, texts = [], {}
    for n, a in enumerate(fx["articles"]):
        items.append(Item(id=f"demo{n:02d}", source_id=a["source_id"], source_name=a["source_name"], section=a["section"],
                          subsection=a["subsection"], tier=a["tier"], priority=2 if a["tier"] == "official" else 1,
                          lang=a["lang"], title=a["title"], url=a["url"], summary=a["summary"],
                          published=now - timedelta(hours=a["hours_ago"]), fetched=now, engagement=dict(a["engagement"])))
        texts[canonical_url(a["url"])] = [a["text"], a["title"]]
    pubs = len({a["source_id"] for a in fx["articles"]})
    pool = Pool(day=fx["day"], now=now, items=items, recent_heads=[], origin="demo",
                fetch_meta={"sources_total": pubs, "sources_ok": pubs, "items_fetched": len(items)})
    return pool, {"gnews": {}, "texts": texts}


@dataclass
class Check:
    kind: str
    ok: bool
    what: str
    explain: str


def check(fx: dict[str, Any], digest: dict[str, Any], llm: ScriptedLLM) -> list[Check]:
    """Did each planted mistake end up where it should (dropped, replaced, stripped, kept, merged)?"""
    by_key = {llm.key_of_id.get(c["id"]): c for c in digest["cards"]}
    # what a reader sees: everything but run metadata and the audit list of sentences the guards removed
    shown = {k: v for k, v in digest.items() if k not in ("meta", "cards")}
    shown["cards"] = [{k: v for k, v in c.items() if k != "dropped_facts"} for c in digest["cards"]]
    published = json.dumps(shown, ensure_ascii=False)
    out = []
    for t in fx["traps"]:
        card = by_key.get(t["key"]) or {}
        kind, needle = t["kind"], t.get("needle")
        if kind == "merge":
            n = len({s["url"] for s in card.get("sources", [])})
            out.append(Check(kind, n >= 2, f"{fx['triage'][t['key']]['entity']}: {n} sources, 1 story", t["explain"]))
        elif kind == "number":
            out.append(Check(kind, needle not in published and needle in "".join(card.get("dropped_facts", [])),
                             f"“{needle}”", t["explain"]))
        elif kind == "title":
            out.append(Check(kind, needle not in published and bool(card.get("title_zh")),
                             f"“{needle}” → “{card.get('title_zh', '')}”", t["explain"]))
        elif kind == "quote":
            out.append(Check(kind, needle not in published and not card.get("quote"), f"“{needle}”", t["explain"]))
        elif kind == "injection":
            out.append(Check(kind, all(x not in published for x in needle), " + ".join(needle), t["explain"]))
        elif kind == "scale":
            text = " ".join(str(card.get(k, "")) for k in ("title_zh", "lede", "body"))
            out.append(Check(kind, needle in text, f"“{needle}”", t["explain"]))
    return out


LABEL = {"merge": "merged", "number": "dropped", "title": "replaced", "quote": "dropped", "injection": "stripped",
         "scale": "kept"}


def run(out: Path | None = None, color: bool | None = None, lang: str = "en") -> int:
    from ..edition import write_edition
    color = sys.stdout.isatty() if color is None else color

    def c(code: str, s: str) -> str:
        return f"\033[{code}m{s}\033[0m" if color else s

    t0 = time.time()
    fx = load_fixture(lang)
    out = out or config.load().data_dir / "demo"
    s = settings_for(out, lang)
    day_dir = out / fx["day"]
    digest, llm = edition_of(s, fx, out)
    if digest is None:
        print("demo: triage produced no stories", file=sys.stderr)
        return 1
    md_path, msgs = write_edition(s, fx["day"], day_dir, digest)
    write_earlier(s, out, lang)
    checks = check(fx, digest, llm)
    publishers = len({a["source_name"] for a in fx["articles"]})

    print(c("1", "FactPack demo") + c("2", f" · fictional news, real pipeline · offline · no API key · output: {lang}"))
    print()
    print(f"  {len(fx['articles'])} articles from {publishers} fictional publishers  →  "
          f"{digest['meta']['clusters']} stories after clustering  →  {len(digest['cards'])} in the brief")
    print(c("2", "  the model is scripted: it makes the mistakes real models make, so you can watch the guards"))
    print()
    for k in checks:
        mark = c("32", "✓") if k.ok else c("31", "✗ MISSED")
        print(f"  {mark} {c('1', LABEL[k.kind]):<{18 if color else 9}} {k.what}")
        print(c("2", f"      {k.explain}"))
    print()
    passed = sum(k.ok for k in checks)
    print(f"  {passed}/{len(checks)} guards held · {time.time() - t0:.1f}s")
    print(f"  brief: {md_path}")
    print(f"  chat:  {day_dir / 'discord.txt'}  ({len(msgs)} message{'s' if len(msgs) != 1 else ''})")
    return 0 if passed == len(checks) else 1
