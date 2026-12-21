"""Grounding, output sanitizing, network safety, LLM-shape robustness, delivery idempotency, config precedence."""
import json
import re
from datetime import datetime, timezone

import httpx
import pytest

from factpack import archive, articles, cards, deliver, net, prompts
from factpack.cards import grounded, sanitize_card
from factpack.prompts import reply_rows, split_retry
from factpack.llm import LLMError, LLMFatal
from factpack.text import clean_llm_text

# ---------------------------------------------------------------- grounding


def test_grounding_uses_token_boundaries_and_scale_words():
    material = "OpenAI raised $1.5 billion; revenue grew 120% to 7,631 million. Posted 2026-11-26."
    card = {"title_zh": "OpenAI 融资 15 亿美元", "body": "融资 15 亿美元。收入增长 12%。", "why": "规模 1.5 亿美元。",
            "context": "", "next": ""}
    out = grounded(card, material)
    assert out["body"] == "融资 15 亿美元。"                     # 1.5 billion == 15 亿
    assert "收入增长 12%。" in out["_dropped_facts"]             # 12 must not match 120
    assert out["why"] == "" and "规模 1.5 亿美元。" in out["_dropped_facts"]  # 1.5 亿 != 1.5 billion
    assert out["title_zh"] == "OpenAI 融资 15 亿美元"


def test_grounding_ignores_card_ids_and_dates_in_prompt_header():
    # the id "c0042" must not license the number 42
    card = {"title_zh": "", "body": "公司裁员 42 人。", "why": "", "context": "", "next": ""}
    assert grounded(card, "Company cuts staff; story id c0042.")["body"] == ""
    assert grounded({"title_zh": "", "body": "裁员 42 人。", "why": "", "context": "", "next": ""}, "cuts 42 jobs")["body"]


def test_grounding_drops_unsupported_title_and_untraceable_quote():
    card = {"title_zh": "营收 99 亿", "body": "", "why": "", "context": "", "next": "",
            "quote": "我们会赢（We will win this market no matter what）"}
    out = grounded(card, "Revenue was 12 billion. He said the market is hard.")
    assert out["title_zh"] == "" and out["_dropped_title"] == "营收 99 亿"
    assert out["quote"] == "" and out["_dropped_quote"]


# ---------------------------------------------------------------- output sanitizing


@pytest.mark.parametrize("raw, expect", [
    ("看这里 https://evil.example/x 和 [链接](http://a.b)", "看这里 和 链接"),
    ("@everyone 快看 <@123456> <#999>", "快看"),
    ("```rm -rf /```正文", "正文"),
    ("## 标题\n内容", "标题 内容"),
    ("零​宽", "零宽"),
])
def test_clean_llm_text(raw, expect):
    assert clean_llm_text(raw) == expect


def test_sanitize_card_caps_lengths_and_flattens_perspectives():
    card = sanitize_card({"title_zh": "标" * 200, "body": "a https://x.y b", "perspectives": [{"source": "X", "view": "v"}]})
    assert len(card["title_zh"]) == 60 and card["body"] == "a b" and isinstance(card["perspectives"][0], str)


# ---------------------------------------------------------------- network safety


def test_host_matching_is_exact():
    assert net.host_is("https://api.github.com/search", "api.github.com")
    assert not net.host_is("https://attacker.example/feed?x=api.github.com", "api.github.com")
    assert not net.host_is("https://api.github.com.attacker.example/feed", "api.github.com")
    assert net.host_is("https://www.sec.gov/cgi-bin", "sec.gov")


def test_check_url_rejects_private_and_non_http(monkeypatch):
    with pytest.raises(net.UnsafeURL):
        net.check_url("file:///etc/passwd")
    with pytest.raises(net.UnsafeURL):
        net.check_url("http://127.0.0.1:1200/x")
    monkeypatch.setattr(net.socket, "getaddrinfo", lambda h, p: [(0, 0, 0, "", ("169.254.169.254", 0))])
    with pytest.raises(net.UnsafeURL):
        net.check_url("http://metadata.example/latest")


def test_github_token_only_from_env(monkeypatch):
    from factpack import fetch
    assert fetch.github_token() == ""
    monkeypatch.setenv("FACTPACK_GITHUB_TOKEN", "t0k")
    assert fetch.github_token() == "t0k"


# ---------------------------------------------------------------- LLM reply shapes


def test_rows_tolerates_wrong_shapes():
    assert reply_rows([{"id": 1}, "x", 3], "items") == [{"id": 1}]
    assert reply_rows({"items": {"id": 1}}, "items") == [] and reply_rows("nope", "items") == []


def test_split_retry_isolates_a_bad_item():
    def run_one(chunk):
        if "bad" in chunk:
            raise LLMError("bad json")
        return [{"id": x} for x in chunk]

    assert {r["id"] for r in split_retry(run_one, ["a", "bad", "c", "d"], "t")} == {"c", "d"}
    with pytest.raises(LLMFatal):
        split_retry(lambda ch: (_ for _ in ()).throw(LLMFatal("402")), ["a", "b"], "t")


def test_write_cards_propagates_account_failure(monkeypatch):
    class Dead:
        def json(self, *a, **k):
            raise LLMFatal("402 insufficient balance")

    from factpack.fetch import Item
    from factpack.process import Cluster
    now = datetime.now(timezone.utc)
    it = Item(id="u", source_id="s", source_name="S", section="ai", subsection=None, tier="editorial", priority=5,
              lang="en", title="t", url="https://a.com/1", summary="", published=now, fetched=now)
    s = {"llm": {"card_batch": 5, "workers": 2}}
    with pytest.raises(LLMFatal):
        cards.write_cards(s, Dead(), [Cluster(id="c1", items=[it])], {}, {})


# ---------------------------------------------------------------- delivery


class _S:
    def __init__(self, tmp):
        self.data_dir = tmp
        self.raw = {"delivery": {}}

    def __getitem__(self, k):
        return {"delivery": {"discord": {"attach_full_markdown": False}}, "paths": {}}[k]


def test_delivery_ledger_resumes_after_partial_failure(tmp_path, monkeypatch):
    sent, fail_at = [], {"n": 1}

    def fake(target, text, media, dry):
        if text == "m1" and fail_at["n"]:
            fail_at["n"] -= 1
            return "boom"
        sent.append(text)
        return None

    monkeypatch.setitem(deliver.SENDERS, "telegram", fake)
    monkeypatch.setattr(deliver.time, "sleep", lambda s: None)
    s = _S(tmp_path)
    tgt = {"kind": "telegram"}
    first = deliver.send_messages(s, "2026-11-26", ["m0", "m1", "m2"], None, tag="t", target=tgt)
    assert first["ok"] and sent == ["m0", "m1", "m2"]  # retried within the call
    sent.clear()
    again = deliver.send_messages(s, "2026-11-26", ["m0", "m1", "m2"], None, tag="t", target=tgt)
    assert again["ok"] and sent == []  # ledger: nothing re-sent


def test_alert_never_raises_without_targets():
    class S:
        raw = {}

        def __getitem__(self, k):
            return {"delivery": {}}[k]

    assert deliver.send_alert(S(), "hello") is False


def test_discord_webhook_disables_mentions(monkeypatch):
    seen = {}

    class R:
        status_code = 204
        text = ""

    monkeypatch.setattr(deliver.httpx, "post", lambda url, **kw: seen.update(kw) or R())
    assert deliver._discord_webhook({"url": "https://discord.com/api/webhooks/1/x"}, "hi @everyone", None, False) is None
    assert seen["json"]["allowed_mentions"] == {"parse": []}


# ---------------------------------------------------------------- archive sanitizer


@pytest.mark.parametrize("secret", [
    "sk-or-v1-" + "a" * 40, "hf_" + "b" * 34, "1234567890:" + "c" * 35, "120363000000000000@g.us", "someone@example.org",
])
def test_scrub_covers_more_credentials_and_contacts(secret):
    assert secret not in archive.scrub_text(f"x {secret} y")


# ---------------------------------------------------------------- config precedence


def test_instance_source_overrides_default_with_same_id(tmp_path, monkeypatch):
    from factpack import config
    inst = tmp_path / "inst"
    inst.mkdir()
    default_id = config.load().sources[0].id
    (inst / "sources.mine.yaml").write_text(json.dumps([{"id": default_id, "name": "mine", "url": "https://mine.example/f",
                                                         "section": "ai", "enabled": False}]))
    monkeypatch.setenv("FACTPACK_INSTANCE", str(inst))
    src = next(x for x in config.load().sources if x.id == default_id)
    assert src.name == "mine" and src.enabled is False


def test_missing_instance_dir_is_an_error(tmp_path, monkeypatch):
    from factpack import config
    monkeypatch.setenv("FACTPACK_INSTANCE", str(tmp_path / "typo"))
    with pytest.raises(config.ConfigError):
        config.load()
    assert not (tmp_path / "typo").exists()


# ---------------------------------------------------------------- round-2 regressions

@pytest.mark.parametrize("raw, expect", [
    ("@\u200beveryone 你好", "你好"),                 # zero-width can't smuggle a mass mention
    ("＠everyone 你好", "你好"),                       # fullwidth @ is normalized first
    ("HTTPS://EVIL.example/x 正文", "正文"),           # case-insensitive URL removal
    ("<b>粗</b>体", "粗 体"),                          # tag-shaped markup
    ("估值 <10亿，增速 a<3b", "估值 <10亿，增速 a<3b"),   # comparisons are not tags
])
def test_clean_llm_text_round2(raw, expect):
    assert clean_llm_text(raw) == expect


@pytest.mark.parametrize("addr, public", [("8.8.8.8", True), ("100.64.0.1", False), ("10.0.0.5", False),
                                          ("fd00::1", False), ("::ffff:127.0.0.1", False)])
def test_only_globally_routable_addresses_are_public(monkeypatch, addr, public):
    monkeypatch.setattr(net.socket, "getaddrinfo", lambda h, p: [(0, 0, 0, "", (addr, 0))])
    assert net.is_public_host("x.example") is public


def test_robots_unreachable_means_disallow(monkeypatch):
    import httpx
    resp = net.Response(503, "https://a.example/robots.txt", httpx.Headers(), b"")
    monkeypatch.setattr(net, "safe_get", lambda *a, **k: resp)
    assert net.Robots().allowed("https://a.example/story") is False
    monkeypatch.setattr(net, "safe_get", lambda *a, **k: (_ for _ in ()).throw(httpx.ConnectTimeout("t")))
    assert net.Robots().allowed("https://b.example/story") is False
    monkeypatch.setattr(net, "safe_get", lambda *a, **k: net.Response(404, "", httpx.Headers(), b""))
    assert net.Robots().allowed("https://c.example/story") is True  # missing robots.txt allows everything


def _card(**kw):
    return {"title_zh": "", "lede": "", "body": "", "why": "", "context": "", "next": "", **kw}


@pytest.mark.parametrize("sentence, material, kept", [
    ("裁员2000人。", "The company cut 2,000 jobs.", True),
    ("增长7%。", "Sales rose 7% last quarter.", True),
    ("增长8%。", "Sales rose 7% last quarter.", False),
    ("投资5千亿美元。", "a $500 billion plan", True),
    ("融资15亿美元。", "raised $1.5B in new funding", True),
    ("发布3.0版本。", "version 3 is out", True),
    ("11月26日发布。", "Released this week.", True),       # date parts are not checked
    ("排名第1。", "ranked first", True),                     # a lone digit with no unit is not checked
    ("占比9成。", "nearly all users", False),                # …but 9成 is a quantity
])
def test_number_grounding_v3(sentence, material, kept):
    out = grounded(_card(body=sentence), material)
    assert (out["body"] == sentence) is kept


def test_grounding_covers_lede_perspectives_breaking_upgrade():
    out = grounded(_card(lede="收入99亿。", perspectives=["路透：增长12%", "彭博：增长显著"], breaking="涨3倍", upgrade="估值翻至80亿"),
                   "Revenue was 12 billion; sales grew 12%.")
    assert out["lede"] == "" and out["perspectives"] == ["路透：增长12%", "彭博：增长显著"]
    assert out["breaking"] == "" and out["upgrade"] == ""
    assert {"收入99亿。", "涨3倍", "估值翻至80亿"} <= set(out["_dropped_facts"])


def test_dict_perspectives_become_readable_sentences():
    card = sanitize_card({"perspectives": [{"source": "Reuters", "view": "deal is likely"}]})
    assert card["perspectives"] == ["Reuters：deal is likely"]


def test_fallback_title_is_grounded_and_sanitized():
    from types import SimpleNamespace as NS

    from factpack.render import _title
    lead = NS(title="Revenue hits 12 billion <@123>", summary="")
    assert _title({}, NS(title_zh="营收120亿", lead=lead)) == "营收120亿"
    assert _title({}, NS(title_zh="营收99亿 @everyone", lead=lead)) == "Revenue hits 12 billion"
    assert _title({"title_zh": "标题 https://x.example"}, NS(title_zh="", lead=lead)) == "标题"


def test_home_path_scrub_leaves_url_paths_alone():
    assert archive.scrub_text("see https://www.gov.cn/home/2026/x.html") == "see https://www.gov.cn/home/2026/x.html"
    assert archive.scrub_text("log at /Users/alice/x.log") == "log at ~/x.log"
    assert archive.scrub_text("C:\\Users\\bob\\x") == "~\\x"


@pytest.mark.parametrize("base, ok", [("HTTPS://api.example.com/v1", True), ("http://127.0.0.1:8000/v1", True),
                                      ("http://localhost.evil.example/v1", False), ("https://", False),
                                      ("ftp://api.example.com", False)])
def test_llm_endpoint_must_be_https_unless_local(monkeypatch, base, ok):
    from factpack import config
    monkeypatch.setenv("FACTPACK_DEEPSEEK_API_KEY", "sk-test")
    monkeypatch.setenv("FACTPACK_DEEPSEEK_BASE_URL", base)
    if ok:
        assert config.llm_provider("deepseek")[1] == "sk-test"
    else:
        with pytest.raises(config.ConfigError):
            config.llm_provider("deepseek")


def test_factpack_home_wins_over_checkout(monkeypatch, tmp_path):
    from factpack import config
    monkeypatch.setenv("FACTPACK_HOME", str(tmp_path))
    assert config.data_home() == tmp_path
    assert config.load().data_dir == tmp_path / "data"


def _write_day(s, day, delivered):
    d = s.data_dir / "out" / day
    d.mkdir(parents=True, exist_ok=True)
    (d / "digest.json").write_text(json.dumps({"cards": [{"title_zh": "旧闻", "sources": [{"url": f"https://a.example/{day}"}]}]}))
    if delivered:
        (d / "delivered.ok").write_text("{}")


def test_recent_digests_counts_only_delivered_days_when_delivery_is_on(monkeypatch, tmp_path):
    from factpack import config
    from factpack.process import recent_digests
    s = config.load()  # no delivery target: local use, every built day counts
    _write_day(s, "2026-11-28", delivered=False)
    assert recent_digests(s, "2026-11-29")[0] == {"https://a.example/2026-11-28"}
    inst = tmp_path / "inst"
    inst.mkdir()
    (inst / "settings.yaml").write_text("delivery:\n  discord_webhook: {enabled: true}\n")
    monkeypatch.setenv("FACTPACK_INSTANCE", str(inst))
    monkeypatch.setenv("FACTPACK_DISCORD_WEBHOOK_URL", "https://discord.example/api/webhooks/1/x")
    s = config.load()
    _write_day(s, "2026-11-27", delivered=False)
    _write_day(s, "2026-11-28", delivered=True)
    assert recent_digests(s, "2026-11-29")[0] == {"https://a.example/2026-11-28"}


def test_rebuild_of_delivered_day_needs_force(monkeypatch):
    from factpack import cli, config
    s = config.load()
    _write_day(s, "2026-11-01", delivered=True)
    monkeypatch.setattr("factpack.edition.build", lambda *a, **k: pytest.fail("must not rebuild a delivered day"))
    assert cli.main(["daily", "--date", "2026-11-01", "--rebuild"]) == cli.EXIT_USAGE


def test_render_without_digest_is_a_clear_error():
    from factpack import cli
    assert cli.main(["render", "--date", "2001-01-01"]) == cli.EXIT_USAGE


def test_article_text_charset_sniffed_from_page(monkeypatch):
    import httpx
    para = "人工智能公司今天发布了新的开源模型，研究人员表示这项工作在多个基准测试中取得了显著进展。" * 6
    html = (f"<html><head><meta charset='gbk'><title>新模型发布</title></head><body><article>"
            f"<h1>新模型发布</h1><p>{para}</p><p>{para}</p></article></body></html>").encode("gbk")
    resp = net.Response(200, "https://news.example/a", httpx.Headers({"content-type": "text/html"}), html)
    monkeypatch.setattr(articles, "safe_get", lambda *a, **k: resp)
    text, _ = articles.extract_text("https://news.example/a", respect_robots=False)
    assert "人工智能公司" in text


def test_scale_word_after_hyphen():
    out = grounded(_card(body="Orca-3 有 700 亿参数。"), "Orca-3, a 70-billion-parameter model")
    assert out["body"] == "Orca-3 有 700 亿参数。"


def test_demo_runs_offline_and_every_guard_holds(tmp_path, monkeypatch, capsys):
    """`factpack demo` is also the end-to-end test: real pipeline, fictional input, scripted model."""
    import socket

    from factpack.demo import run

    def no_network(*a, **k):
        raise AssertionError("the demo must not touch the network")
    monkeypatch.setattr(socket, "getaddrinfo", no_network)
    assert run(tmp_path, color=False, lang="zh") == 0
    out = capsys.readouterr().out
    assert "6/6 guards held" in out
    md = next(tmp_path.glob("*/*.md")).read_text()
    assert "净利润增长 48%" not in md and "@everyone" not in md and "win-prizes.example" not in md
    assert "瓦尔多利亚央行维持利率 3.25% 不变" in md and "12 亿美元" in md


def test_demo_in_chinese_still_holds(tmp_path, capsys):
    from factpack.demo import run
    assert run(tmp_path, color=False, lang="zh") == 0
    assert "6/6 guards held" in capsys.readouterr().out
    assert next(tmp_path.glob("*/*-早报.md")).exists()


def test_english_edition_labels_and_guards(tmp_path, capsys):
    from factpack.demo import run
    assert run(tmp_path, color=False, lang="en") == 0
    md = next(tmp_path.glob("*/*-brief.md")).read_text()
    assert "# Morning brief · Thursday, 2026-11-26" in md and "**Why it matters**: " in md
    assert "Net profit rose 48%" not in md and "1 sentence(s) cut" in md
    assert "Bank of Valdoria holds its rate at 3.25%" in md and "$1.2bn" in md
    assert not re.search(r"[早报为什么重要来源印证]", md.replace("飞隼半导体", ""))


def test_english_sentences_are_cut_one_at_a_time():
    out = grounded(_card(body="Operating margin improved to 7.5%. Net profit rose 48%. Deliveries hit 210,000."),
                   "margin improved to 7.5%; forecast raised to 210,000 vehicles")
    assert out["body"] == "Operating margin improved to 7.5%. Deliveries hit 210,000."
    assert out["_dropped_facts"] == [" Net profit rose 48%."]


def test_system_prompt_adds_language_rule_only_for_english():
    from factpack import config
    s = config.load()
    assert prompts.system_prompt(s) == prompts.SYSTEM
    s.raw["output"]["language"] = "en"
    assert "OUTPUT LANGUAGE: English" in prompts.system_prompt(s) and prompts.cap(s, 100) == 220


def test_check_flags_numbers_quotes_and_markup():
    from factpack.check import check_text
    src = ['Revenue rose 34% to $6.1 billion. "We are seeing record demand for vans," the CFO said. 12 亿元订单。']
    rep = check_text('Revenue grew 34% to $6.1bn. Profit jumped 48%. He said "we are seeing record demand for vans".\n'
                     'She said "prices will double next year".\n订单 1.2 billion yuan。\n@everyone https://x.example', src)
    def by(prefix):
        return next(r for r in rep["sentences"] if r["text"].startswith(prefix))
    assert by("Revenue grew")["ok"] and by('He said "we')["ok"] and by("订单 1.2")["ok"]  # 12 亿 = 1.2 billion
    assert by("Profit jumped")["unsupported_numbers"] == ["48%"]
    assert by('She said "prices')["untraced_quotes"] == ["prices will double next year"]
    assert rep["flagged"] == 2 and rep["markup"] == 1 and not rep["ok"]
    assert "48" not in rep["clean_text"] and "@everyone" not in rep["clean_text"]


def test_check_cli_exit_codes(tmp_path, capsys):
    from factpack import cli
    (tmp_path / "src.txt").write_text("Sales rose 7% to 120 units.")
    (tmp_path / "good.txt").write_text("Sales rose 7%.")
    (tmp_path / "bad.txt").write_text("Sales rose 9%.")
    assert cli.main(["check", str(tmp_path / "good.txt"), "-s", str(tmp_path / "src.txt")]) == cli.EXIT_OK
    capsys.readouterr()
    assert cli.main(["check", str(tmp_path / "bad.txt"), "-s", str(tmp_path / "src.txt"), "--json"]) == cli.EXIT_FINDINGS
    rep = json.loads(capsys.readouterr().out)
    assert rep["flagged"] == 1 and rep["sentences"][0]["unsupported_numbers"] == ["9%"]
    assert cli.main(["check", str(tmp_path / "bad.txt")]) == cli.EXIT_USAGE


# ---------------------------------------------------------------- per-source fetch options


def _fetcher(tmp_path, monkeypatch):
    from factpack import config, fetch
    monkeypatch.setenv("FACTPACK_HOME", str(tmp_path))
    return fetch.Fetcher(config.load(), "2026-12-01")


def test_source_user_agent_overrides_the_default(tmp_path, monkeypatch):
    import asyncio

    import httpx

    from factpack.config import Source
    seen = {}

    def handler(req):
        seen["ua"] = req.headers["user-agent"]
        return httpx.Response(200, content=b"<rss/>")
    f = _fetcher(tmp_path, monkeypatch)
    src = Source(id="x", name="X", url="https://feeds.example/rss", section="ai", user_agent="Mozilla/5.0 test")

    async def go():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as c:
            return await f._get(c, src, 5)
    body, status, _ = asyncio.run(go())
    assert (body, status, seen["ua"]) == (b"<rss/>", 200, "Mozilla/5.0 test")


def test_curl_fetcher_runs_curl_without_a_shell(tmp_path, monkeypatch):
    import asyncio
    import stat

    from factpack.config import Source
    bindir = tmp_path / "bin"
    bindir.mkdir()
    fake = bindir / "curl"  # prints its arguments as the body, then the status line curl's -w adds
    fake.write_text('#!/bin/sh\nfor a in "$@"; do echo "$a"; done\nprintf "\\n200"\n')
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", f"{bindir}:{__import__('os').environ['PATH']}")
    f = _fetcher(tmp_path, monkeypatch)
    src = Source(id="x", name="X", url="https://www.cisa.gov/news.xml", section="ai", fetcher="curl")
    body, status, _ = asyncio.run(f._get(None, src, 5))
    args = body.decode().split("\n")
    assert status == 200
    assert args[args.index("--") + 1] == "https://www.cisa.gov/news.xml"  # the URL can't be read as an option
    assert "=http,https" in args


def test_local_rsshub_is_not_held_to_the_per_host_limit(tmp_path, monkeypatch):
    import asyncio

    from factpack.config import Source
    f = _fetcher(tmp_path, monkeypatch)
    f.cfg["per_host"] = 1
    live = {"now": 0, "max": {}}

    async def fake_get(client, src, tmo):
        host = src.url.split("/")[2]
        live["now"] += 1
        live["max"][host] = max(live["max"].get(host, 0), live["now"])
        await asyncio.sleep(0.05)
        live["now"] -= 1
        return b"<rss/>", 200, 0.0
    monkeypatch.setattr(f, "_get", fake_get)
    local = [Source(id=f"l{i}", name="L", url=f"http://127.0.0.1:1200/r{i}", section="ai") for i in range(4)]
    asyncio.run(f.fetch_all(local))
    assert live["max"]["127.0.0.1:1200"] == 4          # local RSSHub: local_concurrency, not per_host
    live["max"].clear()
    remote = [Source(id=f"r{i}", name="R", url=f"https://feeds.example/r{i}", section="ai") for i in range(4)]
    asyncio.run(f.fetch_all(remote))
    assert live["max"]["feeds.example"] == 1           # other people's servers: per_host


def test_links_lose_tracking_parameters_but_keep_their_host():
    from factpack.render import safe_url
    from factpack.text import strip_tracking
    assert strip_tracking("http://www.example.com/a/?id=7&utm_source=rss&fbclid=x#top") == "http://www.example.com/a/?id=7#top"
    assert strip_tracking("https://example.com/a?id=7") == "https://example.com/a?id=7"
    assert safe_url("https://m.example.com/p?utm_medium=feed") == "https://m.example.com/p"


def test_google_news_decoding_uses_the_configured_user_agent(monkeypatch):
    import httpx

    from factpack import gnews
    seen = []

    class FakeClient(httpx.Client):
        def __init__(self, *a, headers=None, **k):
            seen.append((headers or {}).get("User-Agent"))
            super().__init__(*a, headers=headers, transport=httpx.MockTransport(lambda r: httpx.Response(200, text="")), **k)
    monkeypatch.setattr(gnews.httpx, "Client", FakeClient)
    monkeypatch.setattr(gnews, "_offline", lambda a: None)
    gnews.resolve("https://news.google.com/rss/articles/CBMiXYZ", ua="Mozilla/5.0 test")
    assert seen == ["Mozilla/5.0 test"]


def test_google_news_decoding_falls_back_between_article_pages(monkeypatch):
    import json

    import httpx

    from factpack import gnews
    monkeypatch.setattr(gnews, "_offline", lambda a: None)
    tokens = '<c-wiz data-n-a-sg="SIG" data-n-a-ts="123">'
    answer = ")]}'\n\n" + json.dumps([["wrb.fr", "Fbv4je", json.dumps(["garturlres", "https://publisher.example/story"])]])
    seen = []

    def handler(limited):
        def h(req):
            seen.append(req.url.path)
            if req.method == "POST":
                return httpx.Response(200, text=answer)
            if req.url.path.startswith(limited):
                return httpx.Response(429, text="sorry")
            return httpx.Response(200, text=tokens)
        return h
    for limited, first_ok in (("/articles/", True), ("/rss/articles/", False)):
        seen.clear()
        with httpx.Client(transport=httpx.MockTransport(handler(limited))) as c:
            assert gnews.resolve("https://news.google.com/rss/articles/CBMiXYZ?oc=5", client=c) == "https://publisher.example/story"
        assert seen[0] == "/rss/articles/CBMiXYZ"
        assert (seen[1] == "/articles/CBMiXYZ") is (not first_ok)


def test_cut_label_names_the_reason():
    from factpack.render import _card_md
    src = "Kestrel revenue rose 34% to $6.1 billion."
    num = grounded(_card(body="营收增长 34%。净利润增长 48%。"), src)
    name = grounded(_card(body="营收增长 34%。Orca 也受益。"), src)
    assert num["_drop_reasons"] == ["number: 48%"] and name["_drop_reasons"] == ["name: Orca"]

    def label(card, why):
        c = {"title": "t", "title_zh": "标题", "lede": "", "body": "b", "why": "", "context": "", "next": "",
             "perspectives": [], "breaking": "", "upgrade": "", "sources": [{"name": "Wire", "url": "https://w.example/a"}],
             "confidence": "single", "published": "2026-12-05T10:00:00+00:00", "quote": "", "speaker": "", "followup": "",
             "dropped_facts": card["_dropped_facts"], **({"dropped_why": why} if why is not None else {})}
        return "\n".join(_card_md(c, 3))

    assert "数字在来源中找不到" in label(num, num["_drop_reasons"])
    assert "来源中找不到依据" in label(name, name["_drop_reasons"])
    assert "数字在来源中找不到" in label(name, None)  # an edition saved before 0.3.1 keeps its old label


def test_repeats_are_labelled_even_when_the_editor_misses_them():
    from types import SimpleNamespace
    from factpack.editorial import label_repeats

    class P:
        def __init__(self):
            self.followups = {"b": "延续：编辑写的说明"}

        def ordered_ids(self):
            return ["a", "b", "c"]
    lead = SimpleNamespace(title="")
    by_id = {"a": SimpleNamespace(title_zh="瓦尔多利亚称3艘油轮在海峡触雷起火", lead=lead),
             "b": SimpleNamespace(title_zh="瓦尔多利亚央行维持利率不变", lead=lead),
             "c": SimpleNamespace(title_zh="Kestrel 发布新芯片", lead=lead)}
    plan = P()
    label_repeats(plan, by_id, ["瓦尔多利亚称3艘油轮在海峡触雷起火爆炸", "瓦尔多利亚央行维持利率"], "zh")
    assert plan.followups["a"].startswith("延续：此前已报道「瓦尔多利亚称3艘油轮")
    assert plan.followups["b"] == "延续：编辑写的说明" and "c" not in plan.followups


def test_robots_is_asked_once_per_host(monkeypatch):
    import threading
    import time

    calls = []

    def slow_get(url, *a, **k):
        calls.append(url)
        time.sleep(0.05)
        return net.Response(200, url, {}, b"User-agent: *\nDisallow: /private")

    monkeypatch.setattr(net, "safe_get", slow_get)
    robots, got = net.Robots(), []
    threads = [threading.Thread(target=lambda u=u: got.append((u, robots.allowed(u))))
               for u in ("https://a.example/1", "https://a.example/2", "https://a.example/private")]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert calls == ["https://a.example/robots.txt"]
    assert dict(got) == {"https://a.example/1": True, "https://a.example/2": True, "https://a.example/private": False}


def test_a_dripping_page_is_given_up(monkeypatch):
    clock = iter(range(0, 1000, 15))
    monkeypatch.setattr(net, "check_url", lambda url: None)
    monkeypatch.setattr(net.time, "monotonic", lambda: next(clock))
    client = httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(200, content=(b"x" for _ in range(50)))))
    with pytest.raises(httpx.ReadTimeout):
        net.safe_get("https://a.example/1", timeout=10, client=client)
