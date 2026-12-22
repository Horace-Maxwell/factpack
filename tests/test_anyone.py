"""An edition for anyone: sections of the reader's choosing, the model services, setup, and a whole general edition."""
import copy
import json
import os
import re
import threading
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest
import yaml

from factpack import cli, config, edition, init, ops, prompts, providers, sections
from factpack.cards import grounded
from factpack.demo import ScriptedLLM, load_fixture
from factpack.editorial import Plan
from factpack.fetch import Item
from factpack.i18n import t
from factpack.interests import Interests
from factpack.llm import LLM, LLMFatal, LLMStats
from factpack.pipeline import edit
from factpack.pool import Pool
from factpack.render import build_digest, discord_messages, markdown
from factpack.text import canonical_url, clean_llm_text
from factpack.util import ConfigError

UTC = timezone.utc
KNOWN = sections.catalogue()


def settle(monkeypatch, tmp_path, text: str = "", **env) -> Path:
    """An instance folder with this settings.yaml, in use for the rest of the test."""
    monkeypatch.setenv("FACTPACK_HOME", str(tmp_path))
    if text:
        (tmp_path / "settings.yaml").write_text(text, encoding="utf-8")
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    return tmp_path


# ---------------------------------------------------------------- sections

def test_the_default_edition_is_the_original_one():
    s = config.load()
    assert s.section_keys == list(sections.ORIGINAL) and len(s.subsections("ai")) == 22
    assert prompts.is_original(s) and "你" in prompts.prompt(s, "card")
    assert not {x.section for x in s.sources if x.enabled} - {*sections.ORIGINAL, "paper", "trend"}
    s.raw["output"]["language"] = "en"
    assert not prompts.is_original(s)


def test_every_feed_a_section_borrows_exists_and_is_listed_once():
    ids = {x.id for x in config.load().sources}
    for key, sec in KNOWN.items():
        listed = sec.get("sources", [])
        assert not set(listed) - ids, key
        assert len(listed) == len(set(listed)), key
        assert sec["name"] and sec["name_en"] and sec["desc"] and sec["desc_en"], key


def test_every_section_on_offer_has_enough_enabled_feeds():
    thin, feeds = [], [x for x in config._load_sources(config.source_files(config.DEFAULTS_DIR)) if "{rsshub}" not in x.url]
    for key in KNOWN:
        mine = [copy.copy(x) for x in feeds]
        sections.assign(mine, sections.resolve([key], KNOWN), KNOWN)
        n = sum(x.enabled for x in mine if x.section == key or sections.LIVES_IN.get(x.section) == key)
        n += bool(KNOWN[key].get("search"))
        if n < (2 if key.startswith("country-") else 8):
            thin.append((key, n))
    assert not thin


def test_choosing_sections_switches_feeds_on_and_off(monkeypatch, tmp_path):
    settle(monkeypatch, tmp_path, "sections: [science, country-gb, {key: chess, name: Chess, search: chess}]")
    s = config.load()
    on = [x for x in s.sources if x.enabled]
    assert {x.section for x in on} == {"science", "country-gb", "chess"}
    assert [x.url for x in on if x.section == "chess"] == [sections.search_url("chess", "zh")]
    assert s.section("chess")["emoji"] == "📌" and s.section("ai") == {} and s.subsections("ai") == []


@pytest.mark.parametrize("wanted, says", [
    (["sience"], "there is no 'sience'"), (["world", "world"], "twice"), ([], "at least one"), ([{"key": "My topic"}], "can't be"),
    (["drop"], "can't be"), ([{"key": "chess"}], "give it a name"), ([None], "can't be")])
def test_a_bad_sections_setting_says_what_is_wrong(wanted, says):
    with pytest.raises(ConfigError, match=re.escape(says)):
        sections.resolve(wanted, KNOWN)


def test_a_feed_two_sections_want_goes_to_the_first():
    a, b = ({"key": k, "name": k, "sources": ["shared"]} for k in ("one", "two"))
    src = config.Source(id="shared", name="S", url="https://a.example/feed", section="world")
    sections.assign([src], [a, b], KNOWN)
    assert src.section == "one" and src.enabled


def test_sections_from_the_environment(monkeypatch):
    monkeypatch.setenv("FACTPACK_SECTIONS", "world, science")
    assert config.load().section_keys == ["world", "science"]


def test_archive_pages_name_any_section():
    assert sections.shown({"ai": 3, "trend": 1}) == ["ai", "global", "finance", "tech", "trend"]
    assert sections.shown({"world": 2, "formula-1": 1, "ai": 0}) == ["world", "formula-1"]
    assert sections.label("ai") == "AI" and sections.label("global") == "全球" and sections.label("formula-1") == "Formula 1"


# ---------------------------------------------------------------- prompts

@pytest.mark.parametrize("lang", ["en", "zh"])
@pytest.mark.parametrize("chosen", [["world", "health"], ["ai", "global", "finance", "tech"], ["sport", "ai"]])
def test_general_prompts_leave_no_placeholder(lang, chosen):
    s = config.load()
    s.raw["output"]["language"], s.raw["sections"] = lang, sections.resolve(chosen, KNOWN)
    who = prompts.reader(s, Interests(about="a nurse"))
    filled = {"triage": prompts.triage_brief(s) | {"items": "[]"}, "card": prompts.card_brief(s) | {"n": "2", "items": "[]"},
              "editor": prompts.editor_brief(s, True) | {"recent": "-", "events": "-"}, "wrap": prompts.wrap_brief(s) | {"cards": "-"}}
    if prompts.is_original(s):
        return
    for name, kw in filled.items():
        text = prompts.prompt(s, name, reader=who, **kw)
        assert "a nurse" in text, name
        assert not re.search(r"\{[a-z_]+\}", text), name
        if lang == "en":
            assert not re.search(r"[一-鿿]", text), name


# ---------------------------------------------------------------- model services

class Service(BaseHTTPRequestHandler):
    """A model service on this machine that answers with the statuses and bodies in `script`, in turn."""
    script: list = []
    seen: list = []

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        type(self).seen.append((self.path, body))
        status, headers, out = type(self).script.pop(0)
        data = json.dumps(out).encode()
        self.send_response(status)
        for k, v in {"Content-Length": str(len(data)), **headers}.items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.path, data = self.path, json.dumps({"models": [{"name": "small:1b", "size": 1e9}, {"name": "big:12b", "size": 8e9}, {"name": "nomic-embed-text", "size": 9e9}]}).encode()
        self.send_response(200 if self.path == "/api/tags" else 404)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


@pytest.fixture
def service(monkeypatch):
    server = HTTPServer(("127.0.0.1", 0), Service)
    Service.script, Service.seen = [], []
    threading.Thread(target=server.serve_forever, daemon=True).start()
    slept: list[float] = []
    monkeypatch.setattr("factpack.llm.time.sleep", slept.append)

    def use(name: str, *script, **llm) -> LLM:
        Service.script = list(script)
        monkeypatch.setenv(f"FACTPACK_{name.upper()}_BASE_URL", f"http://127.0.0.1:{server.server_port}")
        monkeypatch.setenv(f"FACTPACK_{name.upper()}_API_KEY", "test")
        monkeypatch.setenv("FACTPACK_LLM_PROVIDER", name)
        s = config.load()
        s.raw["llm"].update(llm)
        client = LLM(s)
        client.slept = slept
        return client
    yield use
    server.shutdown()
    server.server_close()


def says(text: str) -> tuple:
    return 200, {}, {"choices": [{"message": {"content": text}}], "usage": {"prompt_tokens": 5, "completion_tokens": 2}}


def test_naming_a_service_is_enough(monkeypatch, tmp_path):
    settle(monkeypatch, tmp_path, "llm: {provider: gemini}")
    llm = config.load()["llm"]
    assert llm["card_model"] == "gemini-3.5-flash-lite" and llm["editor_model"] == "gemini-3.8-flash" and llm["workers"] == 2
    settle(monkeypatch, tmp_path, "llm: {provider: gemini, model: other, card_model: mine, workers: 9}")
    llm = config.load()["llm"]
    assert (llm["triage_model"], llm["editor_model"], llm["card_model"], llm["workers"]) == ("other", "other", "mine", 9)
    monkeypatch.setenv("FACTPACK_LLM_PROVIDER", "openai")  # the file's models belong to the other service
    assert config.load()["llm"]["card_model"] == "gpt-6-luna"


def test_no_key_says_where_to_get_one():
    with pytest.raises(ConfigError, match="aistudio.google.com"):
        config.llm_provider("gemini")


def test_a_rate_limit_is_waited_out_for_as_long_as_asked(service):
    llm = service("gemini", (429, {"Retry-After": "41"}, {}), says('{"ok": 1}'))
    assert llm.json("card", "s", "u") == {"ok": 1} and llm.slept == [41.0]


def test_a_refused_field_is_left_out_from_then_on(service):
    llm = service("openai", (400, {}, {"error": "Unsupported value: 'temperature'"}), (400, {}, {"error": "'max_tokens' is not supported; use 'max_completion_tokens'"}),
                  says('{"ok": 1}'), says('{"ok": 2}'))
    assert llm.json("card", "s", "u", max_tokens=100) == {"ok": 1} and llm.json("card", "s", "u") == {"ok": 2}
    last = Service.seen[-1][1]
    assert "temperature" not in last and "max_tokens" not in last and last["max_completion_tokens"] == 4000 * 4 and len(Service.seen) == 4


def test_anthropic_is_never_sent_what_it_refuses(service):
    llm = service("anthropic", says('{"ok": 1}'))
    assert llm.json("card", "s", "u") == {"ok": 1}
    assert not {"temperature", "response_format"} & set(Service.seen[0][1])


def test_ollama_gets_its_own_api_and_a_context_that_fits(service):
    llm = service("ollama", (200, {}, {"message": {"content": '{"ok": 1}'}, "prompt_eval_count": 7, "eval_count": 3}))
    assert llm.json("triage", "s", "u", max_tokens=50) == {"ok": 1} and llm.stats.prompt_tokens == 7
    path, body = Service.seen[0]
    assert path == "/api/chat" and body["options"]["num_ctx"] == 16384 and body["format"] == "json" and body["stream"] is False


def test_ollama_without_the_model_or_not_running_stops_at_once(service, monkeypatch):
    with pytest.raises(LLMFatal, match="ollama pull gemma4:12b"):
        service("ollama", (404, {}, {"error": "not found"})).json("card", "s", "u")
    llm = service("ollama")
    llm.base = "http://127.0.0.1:9"
    with pytest.raises(LLMFatal, match="isn't answering"):
        llm.json("card", "s", "u")


def test_the_largest_local_model_that_writes_text_is_picked(service):
    service("ollama")
    have = providers.installed()
    assert providers.best_local(have) == "big:12b" and providers.best_local([]) is None
    os.environ["FACTPACK_OLLAMA_BASE_URL"] = "http://127.0.0.1:9"
    assert providers.installed() is None


# ---------------------------------------------------------------- setup

@pytest.fixture
def offline(monkeypatch):
    monkeypatch.setattr(providers, "installed", lambda base_url=None: None)
    monkeypatch.setattr("factpack.evolve.find_feed", lambda dom: (f"https://{dom}/feed", f"{dom} news") if dom != "none.example" else None)


def run_init(*args: str) -> int:
    return cli.main(["init", "--yes", "--timezone", "Europe/London", *args])


def test_setup_writes_an_edition_that_loads(monkeypatch, tmp_path, offline, capsys):
    home = settle(monkeypatch, tmp_path)
    assert run_init("--language", "en", "--sections", "world, UK, 6, Formula 1, climbing: crag.example none.example",
                    "--about", "a nurse", "--follow", "NHS, crags", "--length", "short") == 0
    s = config.load()
    assert s.section_keys == ["world", "country-gb", "health", "formula-1", "climbing"]
    assert s["timezone"] == "Europe/London" and s["reader"]["follow"] == ["NHS", "crags"] and s["delivery"]["app"]
    assert sum(x["quota"] for x in s.sections) <= 14 and all(x["quota"] >= 2 for x in s.sections)
    own = [x for x in s.sources if x.enabled and x.section in ("formula-1", "climbing")]
    assert {x.url for x in own} == {"https://crag.example/feed", sections.search_url("Formula 1", "en")}
    out = capsys.readouterr().out
    assert "none.example" in out and "factpack key gemini" in out
    assert config.instance_dir() == home


def test_setup_asks_the_model_before_fetching_the_news(monkeypatch, tmp_path, offline, capsys):
    settle(monkeypatch, tmp_path)
    monkeypatch.setenv("FACTPACK_GEMINI_API_KEY", "k")
    monkeypatch.setenv("FACTPACK_GEMINI_BASE_URL", "http://127.0.0.1:9/v1")  # nothing listens there
    monkeypatch.setattr("factpack.run.reconcile", lambda *a, **k: pytest.fail("fetched the news for nothing"))
    assert run_init("--language", "en", "--provider", "gemini", "--now") != 0
    out = capsys.readouterr().out
    assert "didn't answer" in out and "factpack run --now" in out and (tmp_path / "settings.yaml").exists()


def test_running_setup_again_keeps_the_rest(monkeypatch, tmp_path, offline):
    home = settle(monkeypatch, tmp_path)
    run_init("--sections", "world, climbing: crag.example", "--about", "a nurse", "--length", "long", "--provider", "ollama", "--chat", "telegram")
    f = home / "settings.yaml"
    assert config.load()["selection"]["pool_per_section"] == 20
    f.write_text(f.read_text() + "brand: Mine\n")
    run_init("--provider", "openai")
    s = config.load()
    assert s["brand"] == "Mine" and s["reader"]["about"] == "a nurse" and s.section_keys == ["world", "climbing"]
    assert sum(x["quota"] for x in s.sections) == 35 and "search" not in s.section("climbing") and s["delivery"]["telegram"]["enabled"]
    assert s["llm"]["card_model"] == "gpt-6-luna" and s["selection"]["pool_per_section"] == 60
    assert "a nurse" in (home / "settings.yaml.bak").read_text()


@pytest.mark.parametrize("args, says", [(["--sections", "40"], "not in the list"), (["--time", "25:00"], "not a time"),
                                        (["--provider", "nobody"], "unknown model service")])
def test_setup_refuses_nonsense_and_writes_nothing(monkeypatch, tmp_path, offline, capsys, args, says):
    settle(monkeypatch, tmp_path)
    assert run_init(*args) == cli.EXIT_CONFIG and says in capsys.readouterr().err
    assert not (tmp_path / "settings.yaml").exists()


def test_the_questions_can_be_answered(monkeypatch, tmp_path, offline):
    home = settle(monkeypatch, tmp_path)
    answers = iter(["en", "1, science, France", "", "", "", "l", "gemini", "wrong", "none", "6:45", "n"])
    monkeypatch.setattr("builtins.input", lambda *_: next(answers))
    monkeypatch.setattr("sys.stdin.isatty", lambda: True, raising=False)
    keys = iter(["bad", "good"])
    monkeypatch.setattr("getpass.getpass", lambda *_: next(keys))
    monkeypatch.setattr(init, "try_model", lambda llm: "" if os.environ["FACTPACK_GEMINI_API_KEY"] == "good" else "invalid API key")
    monkeypatch.setattr("factpack.run.reconcile", lambda s, ignore_schedule: (7, {"error": "stop here"}))
    monkeypatch.setenv("FACTPACK_GEMINI_API_KEY", "")
    answers = iter([*answers, "y"])
    assert cli.main(["init"]) == 7
    s = config.load()
    assert s.section_keys == ["world", "science", "country-fr"] and s["delivery"]["send_at"] == "06:45" and s["schedule"]["prepare_at"] == "06:15"
    env = home / ".env"
    assert env.read_text().strip() == "FACTPACK_GEMINI_API_KEY=good" and env.stat().st_mode & 0o777 == 0o600
    assert "good" not in (home / "settings.yaml").read_text()


def test_a_key_is_replaced_and_the_rest_of_the_file_kept(tmp_path, monkeypatch):
    f = tmp_path / ".env"
    f.write_text("A=1\nexport B=2\n")
    monkeypatch.setenv("B", "2")
    init.save_env(f, {"B": "3"})
    assert f.read_text() == "A=1\nB=3\n" and f.stat().st_mode & 0o777 == 0o600


@pytest.mark.parametrize("text, keys", [("1, 2", ["world", "health"]), ("Sports，uk、日本", ["sport", "country-gb", "country-jp"]), ("AI", ["ai-news"]),
                                        ("the United States, us", ["country-us"]), ("围棋", ["topic"]), ("围棋, 象棋", ["topic", "topic-2"])])
def test_sections_in_the_readers_own_words(text, keys):
    assert [e["key"] for e in init.parse_sections(text, ["world", "health"], KNOWN)] == keys


def test_the_country_comes_from_the_timezone():
    if Path("/usr/share/zoneinfo/zone.tab").exists():
        assert init.country_of("Europe/London") == "gb" and init.country_of("UTC") == ""


# ---------------------------------------------------------------- reading it in the app is a delivery

def test_app_only_reading_is_a_delivery(monkeypatch, tmp_path, offline):
    settle(monkeypatch, tmp_path)
    run_init("--sections", "world", "--provider", "ollama")
    s = config.load()
    out = s.data_dir / "out" / "2026-12-20"
    out.mkdir(parents=True)
    rc, res = edition.deliver_edition(s, "2026-12-20", out, {"cards": [], "meta": {}}, out / "x.md")
    assert rc == 0 and res["targets"] == {"app": {"ok": True}} and (out / "delivered.ok").exists()
    monkeypatch.setattr("factpack.fetch.network_ok", lambda *a, **k: True)
    checks = {c["check"]: c for c in ops.doctor(s)}
    assert checks["delivery"]["level"] == "ok" and "Ollama isn't running" in checks["model"]["detail"]


# ---------------------------------------------------------------- a whole general edition

STORIES = [("world", "Orrin and Marlow sign a ceasefire after 14 months", "Reuters-like Wire"), ("world", "Quake of magnitude 6.8 hits northern Orrin", "Kestrel Times"),
           ("health", "Pellucid malaria vaccine cuts child deaths 31% in trial", "Vexa Health"), ("health", "Orrin bans flavoured vapes from 1 March", "Kestrel Times"),
           ("chess", "Ida Marlow, 17, wins the Vexa Masters", "Board Weekly")]


class Generalist:
    """Plays every role for a general edition, in the output language; it also slips in one invented figure."""

    def __init__(self, lang: str):
        self.lang, self.stats = lang, LLMStats()

    def json(self, role, system, user, max_tokens=4000):
        rows = [json.loads(x) for x in user.splitlines() if x.startswith('{"id"')]
        en = self.lang == "en"
        if role == "triage":
            return {"items": [{"id": r["id"], "section": r["section_hint"], "importance": 8, "event": f"story-{n}", "entity": r["title"].split()[0],
                               **({"headline": ""} if en else {"title_zh": f"第{n}条：{r['title']}"})} for n, r in enumerate(rows)]}
        if '"same"' in user:
            return {"stories": []}
        if role == "editor" and '"tldr"' not in user:
            line: dict = {}
            for r in rows:
                line.setdefault(r["section"], []).append(r["id"])
            return {"theme": "A ceasefire" if en else "停火", "headline": line["world"][0], "lineup": line}
        if '"tldr"' in user:
            return {"theme": "A quiet day", "tldr": [], "take": "", "calendar": [], "numbers": []}
        rows = re.findall(r'"id":\s*"(c\d+)".*?"title":\s*"([^"]+)"', user, re.S)
        return {"cards": [{"id": i, "headline" if en else "title_zh": title if en else f"新闻：{title}", "lede": "It matters to you." if en else "这与你有关。",
                           "body": f"{title}, the report said. It cost 987654 dollars." if en else f"据报道，{title}。这件事花了987654美元。",
                           "why": "", "context": "", "next": "", "perspectives": []} for i, title in rows]}

    def balance(self):
        return None


@pytest.mark.parametrize("lang", ["en", "zh"])
def test_a_general_edition_from_end_to_end(lang, tmp_path):
    s = config.load()
    s.raw["output"]["language"], s.raw["paths"]["data_dir"] = lang, str(tmp_path)
    s.raw["sections"] = sections.resolve(["world", {"key": "chess", "name": "国际象棋", "name_en": "Chess"}, "health"], KNOWN)
    now = datetime(2026, 12, 20, 12, tzinfo=UTC)
    items = [Item(id=f"u{n}", source_id=src.lower(), source_name=src, section=sec, subsection=None, tier="editorial", priority=8, lang="en", title=title,
                  url=f"https://paper{n}.example/{n}", summary=f"{title}. More was said about it.", published=now - timedelta(hours=2), fetched=now)
             for n, (sec, title, src) in enumerate(STORIES)]
    pool = Pool(day="2026-12-20", now=now, items=items, recent_heads=[], origin="demo")
    texts = {"gnews": {}, "texts": {canonical_url(i.url): [(i.summary + " ") * 20, i.title] for i in items}}
    d = edit(s, pool, Generalist(lang), tmp_path, lambda _: None, {}, texts, generated_at=now, who=Interests(about="a nurse"))
    assert [c["section"] for c in d["cards"]] == ["world", "world", "chess", "health", "health"]
    assert all("987654" not in c["body"] and c["body"] for c in d["cards"])
    page = markdown(s, d) + "\n".join(discord_messages(s, d))
    for name in ("World", "Chess", "Health") if lang == "en" else ("国际", "国际象棋", "健康"):
        assert name in page
    assert "987654" not in page
    if lang == "en":
        assert not re.search(r"[一-鿿]", page), re.findall(r".*[一-鿿].*", page)[:3]


def test_a_short_edition_is_not_held_back(monkeypatch, tmp_path):
    settle(monkeypatch, tmp_path, "sections: [{key: world, quota: 4}, {key: health, quota: 4}]")
    assert edition.least(config.load()) == 4
    settle(monkeypatch, tmp_path, "sections: [ai, global, finance, tech]")
    assert edition.least(config.load()) == 12


def test_the_demo_ignores_the_readers_own_settings(monkeypatch, tmp_path):
    settle(monkeypatch, tmp_path, "sections: [sport]\nbrand: Mine")
    from factpack.demo import settings_for
    s = settings_for(tmp_path, "en")
    assert s.section_keys == list(sections.ORIGINAL) and s["brand"] != "Mine"
    assert ScriptedLLM(load_fixture("en")).key_of_title


def test_settings_written_by_setup_are_plain_yaml(monkeypatch, tmp_path, offline):
    settle(monkeypatch, tmp_path)
    run_init("--sections", "围棋", "--language", "zh")
    doc = yaml.safe_load((tmp_path / "settings.yaml").read_text(encoding="utf-8"))
    assert doc["sections"][0]["name"] == "围棋" and doc["sections"][0]["desc"] == "关于围棋的新闻"


def test_an_opening_that_led_on_from_a_cut_sentence():
    card = grounded({"title_zh": "", "body": "The blast killed 900 people. Separately, the council met on Monday."},
                    "The council met on Monday.")
    assert card["body"] == "The council met on Monday."
    card = grounded({"title_zh": "", "body": "爆炸造成 900 人死亡。此外，理事会周一开会。"}, "理事会周一开会。")
    assert card["body"] == "理事会周一开会。"


def test_english_gets_the_length_it_needs_and_no_half_words():
    line = "Firms that sell or rent computing should expect tighter rules on exports and on cloud access for buyers abroad"
    plan = Plan(headline="", guide=[{"id": "x", "judgment": line}], lineup={}, theme=line, followups={}, risks=[],
                numbers=[{"value": "£920m", "what": "amount the commission says inflated the finances", "id": "x"}])
    d = build_digest(config.load(), "2026-01-02", plan, {}, {}, {})
    assert d["guide"][0]["judgment"].endswith("…")  # the Chinese edition's limit
    s = config.load()
    s.raw["output"]["language"] = "en"
    d = build_digest(s, "2026-01-02", plan, {}, {}, {})
    assert d["guide"][0]["judgment"] == d["theme"] == line and d["wrap"]["numbers"][0]["what"].endswith("finances")
    assert clean_llm_text(line, 60) == "Firms that sell or rent computing should expect tighter…"


def test_one_sentence_is_not_sentences():
    assert "1 sentence cut" in t("en", "cut_any", n=1) and "2 sentences cut" in t("en", "cut_any", n=2)
