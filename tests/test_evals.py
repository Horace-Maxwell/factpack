import gzip
import json
from datetime import datetime, timedelta, timezone

from factpack import articles
from factpack.evals import claims, metrics, pairwise, recall
from factpack.evals.data import load_digests
from factpack.fetch import Item
from factpack.pool import Pool, load_texts, save_texts
from factpack.process import Cluster, prescore

UTC = timezone.utc


def card(cid, title_zh, section="ai", sub="llm", n_domains=1, followup="", body="正文。", **kw):
    return {"id": cid, "section": section, "subsection": sub if section == "ai" else None, "title": "", "title_zh": title_zh,
            "lede": "", "body": body, "why": "", "context": "", "next": "", "followup": followup, "confidence": "M",
            "n_domains": n_domains, "published": "2026-11-26T10:00:00+00:00", "quality": "llm", "dropped_facts": [],
            "sources": [{"name": "Src", "url": f"https://example.com/{cid}", "tier": "editorial"}], **kw}


def digest(day, cards, gen="T08:40:00-05:00"):
    return {"schema": "factpack.digest/v3", "date": day, "theme": "t", "guide": [{"id": cards[0]["id"]}] * 5,
            "cards": cards, "wrap": {"take": "x"},
            "meta": {"generated_at": day + gen, "llm": {"calls": 3, "prompt_tokens": 10, "completion_tokens": 5}}}


def test_metrics_repeats_style_and_lateness():
    d1 = digest("2026-11-25", [card("a", "示例公司发布辅助驾驶新品牌星河明年搭载")])
    d2 = digest("2026-11-26", [card("b", "示例公司发布辅助驾驶新品牌“星河”，明年搭载"),
                               card("c", "示例实验室修复计费问题", followup="延续", n_domains=3),
                               card("d", "一" * 31, body="值得关注。" + "字" * 130)], gen="T10:05:00-05:00")
    m = metrics.day_metrics(d2, [d1])
    assert m["repeats_unlabelled"] == 1 and m["repeats_labelled_followup"] == 0
    assert m["single_source_share"] == round(2 / 3, 3)
    assert m["style_violations"]["over_length.title_zh"] == 1 and m["style_violations"]["banned_phrase"] == 1
    assert m["late"] is True and m["generated_local"] == "10:05"
    assert metrics.zh_len("ab中文") == 3


def test_load_digests_accepts_archive_and_out_trees(tmp_path):
    (tmp_path / "v3" / "2026" / "11").mkdir(parents=True)
    (tmp_path / "v3" / "2026" / "11" / "2026-11-26.json").write_text(json.dumps(digest("2026-11-26", [card("a", "x")])))
    (tmp_path / "out" / "2026-11-27").mkdir(parents=True)
    (tmp_path / "out" / "2026-11-27" / "digest.json").write_text(json.dumps(digest("2026-11-27", [card("a", "x")])))
    (tmp_path / "out" / "2026-11-27" / "fetch_health.json").write_text("{}")
    assert list(load_digests([tmp_path])) == ["2026-11-26", "2026-11-27"]


def test_recall_keyword_boundary_and_adjudication():
    label = {"day": "2026-11-26", "events": [
        {"id": "e01", "tier": "must", "section": "ai", "match": [["Anthropic"], ["IPO", "上市"]]},
        {"id": "e02", "tier": "must", "section": "global", "match": [["Iran", "伊朗"], ["Hormuz", "霍尔木兹"]]},
        {"id": "e03", "tier": "should", "section": "finance", "match": [["PCE"]]}]}
    ds = {"2026-11-26": digest("2026-11-26", [card("a", "Anthropic 纳斯达克上市首日大涨（虚构测试数据）")]),
          "2026-11-25": digest("2026-11-25", [card("p", "美国 PCE 超预期", section="finance")])}
    kw = recall.keyword_match(label, ds)
    assert kw["e01"]["offset"] == 0 and kw["e02"]["day"] is None and kw["e03"]["offset"] == -1
    s = recall.score({"2026-11-26": label}, ds)
    assert s["must"]["recall"] == 0.5 and s["should"]["recall_incl_boundary"] == 1.0
    adj = {"2026-11-26": {"e02": {"day": "2026-11-26", "card": "a"}}}
    assert recall.score({"2026-11-26": label}, ds, adjudicated=adj)["must"]["recall"] == 1.0
    assert not recall.query_matches([["OpenAI"], ["IPO"]], "OpenAI 发布新模型")


def test_claims_sample_and_score(tmp_path):
    cs = [card(f"a{i}", f"标题{i}", sub=f"s{i % 3}", body="第一句。第二句！") for i in range(6)]
    cs += [card("g", "全球", section="global"), card("f", "金融", section="finance")]
    ds = {"2026-11-26": digest("2026-11-26", cs)}
    picked = claims.sample_cards(ds, ["2026-11-26"], per_day=5, seed=1)
    secs = [c["section"] for _, c in picked]
    assert len(picked) == 5 and secs[:2] == ["global", "finance"]
    assert len({c["subsection"] for _, c in picked if c["section"] == "ai"}) == 3  # distinct subsections first
    man = claims.prepare(ds, ["2026-11-26"], tmp_path, per_day=2, seed=1, fetch=lambda u: "source text " * 50)
    assert man["cards"] == 2 and man["cards_with_source_text"] == 2
    task = json.loads((tmp_path / "tasks" / "batch-01.json").read_text())
    sids = [s["sid"] for c in task["cards"] for s in c["sentences"]]
    res = {sid: {"label": "SUPPORTED"} for sid in sids}
    res[sids[1]] = {"label": "UNSUPPORTED", "note": "数字不符"}
    (tmp_path / "results" / "batch-01.json").write_text(json.dumps({"sentences": res}))
    out = claims.score(tmp_path)
    assert out["fact_sentences"]["unsupported"] == 1 and out["sentences_missing_judgment"] == 0


def test_pairwise_blinding_and_score(tmp_path):
    a = {"2026-11-26": digest("2026-11-26", [card("a", "A 版")])}
    b = {"2026-11-26": digest("2026-11-26", [card("b", "B 版")])}
    pairwise.prepare(a, b, ["2026-11-26"], tmp_path, seed=3)
    key = json.loads((tmp_path / "key.json").read_text())
    assert len(key) == 2 and {v["X"] for v in key.values()} == {"A", "B"}
    for tid, k in key.items():
        assert "2026" not in tid
        winner = "X" if k["X"] == "B" else "Y"
        (tmp_path / "results" / f"{tid}.json").write_text(json.dumps({"winner": winner, "scores": {}}))
    s = pairwise.score(tmp_path)
    assert s["b_win_rate"] == 1.0 and s["order_consistent_days"] == "1/1"


def _item(title, url, hours_ago, now):
    return Item(id=url, source_id="s", source_name="S", section="ai", subsection=None, tier="editorial", priority=5,
                lang="en", title=title, url=url, summary="", published=now - timedelta(hours=hours_ago), fetched=now)


def test_pool_roundtrip_and_now_override(tmp_path):
    now = datetime(2026, 11, 26, 13, 0, tzinfo=UTC)
    p = Pool(day="2026-11-26", now=now, items=[_item("x", "https://a.com/1", 2, now)], recent_heads=["[2026-11-25] 旧"],
             fetch_meta={"sources_total": 3})
    q = Pool.load(p.save(tmp_path / "pool.json.gz"))
    assert q.items[0].published == now - timedelta(hours=2) and q.recent_heads == p.recent_heads and q.now == now
    c = Cluster(id="c1", items=q.items)
    # recency is measured from the pool's own time, not the wall clock
    assert prescore(c, now) == prescore(c, now) and prescore(c, now) > prescore(c, now + timedelta(days=5))


def test_enrich_reuses_text_cache(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(articles, "read_page", lambda url, *a: calls.append(url) or ["full text", "", "", ""])
    now = datetime.now(UTC)
    c = Cluster(id="c1", items=[_item("Some long headline here ok fine", "https://a.com/1", 1, now)])
    s = {"fetch": {"user_agent": "UA"}}
    cache: dict = {}
    assert articles.enrich(s, [c], cache)[0] == {"c1": "full text"} and len(calls) == 1
    save_texts(tmp_path / "t.json.gz", cache)
    again = load_texts(tmp_path / "t.json.gz")
    assert articles.enrich(s, [c], again)[0] == {"c1": "full text"} and len(calls) == 1
    assert json.loads(gzip.decompress((tmp_path / "t.json.gz").read_bytes()))["texts"]


class FakeLLM:
    """Answers each pipeline role from the ids found in its prompt, like a cooperative model would."""

    def __init__(self):
        from factpack.llm import LLMStats
        self.stats = LLMStats()

    def json(self, role, system, user, max_tokens=4000):
        import re
        ids = list(dict.fromkeys(re.findall(r'"id": "(c\d{4})"', user) or re.findall(r"id: (c\d{4})", user)))
        if role == "triage":
            return {"items": [{"id": i, "section": "ai", "subsection": "llm", "importance": 8, "event": f"evt-{i}",
                               "title_zh": f"事件{i}", "entity": f"e{i}", "people": []} for i in ids]}
        if role == "editor" and "lineup" in user:
            return {"headline": ids[0], "lineup": {"ai": {"llm": ids}, "global": [], "finance": [], "tech": []}}
        if role == "card":
            return {"cards": [{"id": i, "title_zh": f"标题{i}", "lede": "l", "why": "w",
                               "body": "这家公司今天发布了新的模型，并说明了它的用途和已知的限制。"} for i in ids]}
        return {"tldr": [], "theme": "主题"}


def test_edit_runs_pool_to_digest(monkeypatch, tmp_path):
    from factpack import config
    from factpack.pipeline import edit
    monkeypatch.setattr(articles, "read_page", lambda url, *a: ["text", "", "", ""])
    s = config.load()
    now = datetime(2026, 11, 26, 13, 0, tzinfo=UTC)
    titles = ["OpenAI ships a new reasoning model", "Nvidia reports record data center revenue",
              "DeepSeek releases open weights for coder"]
    pool = Pool(day="2026-11-26", now=now, items=[_item(t, f"https://x{i}.com/a", 1, now) for i, t in enumerate(titles)],
                recent_heads=[], fetch_meta={"sources_total": 5, "sources_ok": 5, "items_fetched": 9})
    timings: dict = {}
    d = edit(s, pool, FakeLLM(), tmp_path, lambda n: timings.setdefault(n, 0.0), timings, {}, generated_at=now)
    assert d["date"] == "2026-11-26" and [c["id"] for c in d["cards"]] == ["c0000", "c0001", "c0002"]  # 大模型 cap = 3
    assert d["meta"]["generated_at"].startswith("2026-11-26T08:00") and d["meta"]["items_fresh"] == 3
    assert (tmp_path / "triage.jsonl").exists() and set(timings) >= {"process", "triage", "editor", "cards", "wrap"}


def test_claims_recheck_overrides_flagged_sentences(tmp_path):
    c = card("a", "标题", body="第一句。")
    c["sources"] = [{"name": f"S{i}", "url": f"https://s{i}.com/x"} for i in range(5)]
    ds = {"2026-11-26": digest("2026-11-26", [c])}
    claims.prepare(ds, ["2026-11-26"], tmp_path, per_day=1, seed=1, max_sources=2, fetch=lambda u: "t " * 200)
    task = json.loads((tmp_path / "tasks" / "batch-01.json").read_text())
    sids = [s["sid"] for s in task["cards"][0]["sentences"]]
    first = {sid: {"label": "SUPPORTED"} for sid in sids}
    first[sids[0]] = {"label": "UNSUPPORTED"}
    (tmp_path / "results" / "batch-01.json").write_text(json.dumps({"sentences": first}))
    assert claims.score(tmp_path)["fact_sentences"]["unsupported"] == 1
    r = claims.prepare_recheck(tmp_path, ds, fetch=lambda u: "more " * 200)
    assert r == {"recheck_cards": 1, "recheck_sentences": 1}
    rt = json.loads((tmp_path / "tasks" / "recheck.json").read_text())["cards"][0]
    assert len(rt["sources"]) == 5
    (tmp_path / "results" / "recheck.json").write_text(json.dumps({"sentences": {sids[0]: {"label": "SUPPORTED"}}}))
    out = claims.score(tmp_path)
    assert out["fact_sentences"]["unsupported"] == 0 and out["rechecked_sentences"] == 1


def test_instance_overlay_merges_settings_sources_and_state(tmp_path, monkeypatch):
    from factpack import config
    inst = tmp_path / "inst"
    (inst / "state").mkdir(parents=True)
    (inst / "settings.yaml").write_text("brand: Mine\ndelivery:\n  discord:\n    enabled: true\n    target: 'channel:1'\n")
    (inst / "sources.local.yaml").write_text("- {id: my-feed, name: Mine, url: 'https://example.org/feed', section: ai}\n")
    (inst / "state" / "overrides.yaml").write_text("disabled:\n  my-feed: dead\n")
    monkeypatch.setenv("FACTPACK_INSTANCE", str(inst))
    s = config.load()
    assert s.raw["brand"] == "Mine" and s.raw["delivery"]["discord"]["max_chars"] == 1900  # deep merge keeps defaults
    assert s.discord_target()["target"] == "channel:1"
    mine = next(x for x in s.sources if x.id == "my-feed")
    assert mine.enabled is False and config.state_dir() == inst / "state"
    assert s.data_dir == inst / "data"


def test_llm_provider_prefers_environment(monkeypatch, tmp_path):
    from factpack import config
    monkeypatch.setattr(config, "OPENCLAW_HOME", tmp_path)  # no OpenClaw file
    monkeypatch.delenv("FACTPACK_USE_OPENCLAW", raising=False)
    monkeypatch.setenv("FACTPACK_DEEPSEEK_API_KEY", "sk-test")
    assert config.llm_provider("deepseek") == ("https://api.deepseek.com", "sk-test")
    monkeypatch.delenv("FACTPACK_DEEPSEEK_API_KEY")
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    import pytest
    with pytest.raises(config.ConfigError):
        config.llm_provider("deepseek")


def test_a_polish_failure_never_stops_the_edition(monkeypatch, tmp_path):
    from factpack import config
    from factpack import pipeline
    monkeypatch.setattr(articles, "read_page", lambda url, *a: ["text", "", "", ""])

    def boom(*a, **k):
        raise RuntimeError("bug in the last pass")
    monkeypatch.setattr(pipeline, "polish", boom)
    now = datetime(2026, 11, 26, 13, 0, tzinfo=UTC)
    pool = Pool(day="2026-11-26", now=now, items=[_item("OpenAI ships a new reasoning model", "https://x0.com/a", 1, now)],
                recent_heads=[], fetch_meta={})
    timings: dict = {}
    d = pipeline.edit(config.load(), pool, FakeLLM(), tmp_path, lambda n: timings.setdefault(n, 0.0), timings, {},
                      generated_at=now)
    assert d["cards"] and d["meta"]["polish"]["error"].startswith("bug in the last pass")
    import factpack
    assert d["meta"]["engine"] == factpack.__version__


def test_edit_leaves_out_old_news_and_told_stories(monkeypatch, tmp_path):
    from factpack import config
    from factpack.pipeline import edit
    now = datetime(2026, 11, 26, 13, 0, tzinfo=UTC)
    titles = {"c0000": "Kestrel 推出港口引航模型 Vexa 3", "c0001": "Orrin 港口集装箱收入创新高", "c0002": "Pellucid 灯笼召回扩大到全部批次",
              "c0003": "Marlow 议会表决关闭旧桥"}
    body = "这家公司今天发布了新的产品，并说明了它的用途和已知的限制。"
    items = [_item(x, f"https://x{i}.example/a", 1, now) for i, x in enumerate(titles.values())]
    monkeypatch.setattr(articles, "read_page",  # the second one is an April article that a feed dated today
                        lambda url, *a: ["text", "", "2026-04-13" if "x1." in url else "2026-11-26", ""])
    s = config.load()
    before = s.data_dir / "out" / "2026-11-24"
    before.mkdir(parents=True)
    (before / "digest.json").write_text(json.dumps({"date": "2026-11-24", "cards": [
        {"id": "a", "title_zh": "引航员用上新模型：Kestrel 的 Vexa 3 上线", "body": "港口引航员今天开始使用。"},
        {"id": "b", "title_zh": "灯笼有起火风险，Pellucid 宣布召回", "body": "首批涉及春季产品。"}]}, ensure_ascii=False))
    (before / "delivered.ok").write_text("")

    class Model(FakeLLM):
        cover = ""

        def json(self, role, system, user, max_tokens=4000):
            if '"same"' in user:
                rows = {r["new"]["id"]: r["old"] for x in user.splitlines() if x.startswith('{"new"') for r in [json.loads(x)]}

                def n(cid, word):
                    return [o["n"] for o in rows[cid] if word in o["title"]]
                return {"results": [{"id": "c0000", "same": n("c0000", "Vexa"), "new": ""},
                                    {"id": "c0002", "same": n("c0002", "灯笼"), "new": "扩大到全部批次"}]}
            if role == "editor" and "lineup" in user:
                return {"headline": "c0000", "lineup": {"ai": {"llm": ["c0000", "c0001"]}, "tech": ["c0002", "c0003"]}}
            r = super().json(role, system, user, max_tokens)
            if role == "triage":
                r["items"] = [{**x, "importance": 6, "title_zh": titles[x["id"]], "entity": ""} for x in r["items"]]
            elif role == "card":
                r["cards"] = [{**c, "title_zh": titles[c["id"]], "body": body} for c in r["cards"]]
            elif "lineup" not in user:
                self.cover = user
            return r

    pool = Pool(day="2026-11-26", now=now, items=items, recent_heads=[],
                fetch_meta={"sources_total": 5, "sources_ok": 5, "items_fetched": 9})
    llm = Model()
    timings: dict = {}
    d = edit(s, pool, llm, tmp_path, lambda n: timings.setdefault(n, 0.0), timings, {}, generated_at=now)
    ids = [c["id"] for c in d["cards"]]
    assert d["meta"]["old_news"] == [[titles["c0001"], "2026-04-13"]]
    told = d["meta"]["story_memory"]
    assert [x[:2] for x in told["dropped"]] == [[titles["c0000"], "2026-11-24"]]
    assert "c0002" in ids and not {"c0000", "c0001"} & set(ids) and d["headline"] in ids
    assert "新进展：扩大到全部批次" in next(c for c in d["cards"] if c["id"] == "c0002")["followup"]
    assert titles["c0002"] in llm.cover and titles["c0000"] not in llm.cover  # the cover is written from what is left

    monkeypatch.setattr("factpack.memory.check", lambda *a, **k: 1 / 0)  # a bug in it must not cost the edition
    d = edit(s, pool, Model(), tmp_path, lambda n: None, {}, {}, generated_at=now)
    assert "c0000" in [c["id"] for c in d["cards"]]
