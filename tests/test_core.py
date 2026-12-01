from datetime import datetime, timedelta, timezone

from factpack.fetch import Item
from factpack.process import Cluster, cluster
from factpack.render import _pack
from factpack.text import canonical_url, domain, title_sim, tokens

UTC = timezone.utc


def item(title, url, hours_ago=1, tier="editorial", source="S"):
    now = datetime.now(UTC)
    return Item(id=url, source_id=source, source_name=source, section="ai", subsection=None, tier=tier, priority=5,
                lang="en", title=title, url=url, summary="", published=now - timedelta(hours=hours_ago), fetched=now)


def test_canonical_url_strips_tracking():
    assert canonical_url("https://www.ft.com/content/abc?syn-25a6b1a6=1") == "https://ft.com/content/abc"
    assert canonical_url("https://wsj.com/x?mod=rss_markets_main&id=3") == "https://wsj.com/x?id=3"
    assert canonical_url("https://news.ycombinator.com/item?id=1") == "https://news.ycombinator.com/item?id=1"


def test_domain_registrable():
    assert domain("https://feeds.bbci.co.uk/news/world") == "bbci.co.uk"
    assert domain("https://www.bbc.com/news/x") == "bbc.com"


def test_cjk_tokens_are_bigrams():
    t = tokens("美联储维持利率不变")
    assert "美联" in t and "利率" in t
    assert title_sim("美联储维持利率不变", "美联储宣布维持利率不变") > 0.5


def test_cluster_merges_near_duplicates_only():
    cs = cluster([item("OpenAI launches GPT-6 model for developers", "https://a.com/1"),
                  item("OpenAI launches GPT-6 model for developers today", "https://b.com/2"),
                  item("Fed holds rates steady in October", "https://c.com/3")])
    assert sorted(len(c.items) for c in cs) == [1, 2]


def test_lead_never_stale_member():
    old = item("Welcome GPT OSS", "https://huggingface.co/blog/x", hours_ago=24 * 400, tier="official")
    new = item("OpenAI ships new GPT model", "https://news.com/y", hours_ago=2)
    c = Cluster(id="c1", items=[old, new])
    assert c.lead is new


def test_pack_respects_limit_and_continuation_header():
    block = "## 🤖 AI\n" + "\n".join(f"- line {i} " + "x" * 80 for i in range(40))
    msgs = _pack(["head", block], 1000)
    assert all(len(m) <= 1000 for m in msgs)
    assert any(m.startswith("## 🤖 AI（续）") for m in msgs)


def test_gnews_detection_and_passthrough():
    from factpack.gnews import is_gnews, resolve
    assert is_gnews("https://news.google.com/rss/articles/CBMiXYZ?oc=5")
    assert not is_gnews("https://www.ft.com/content/abc")
    assert resolve("https://www.ft.com/content/abc") == "https://www.ft.com/content/abc"


def test_lead_prefers_publisher_over_google_news():
    g = item("Same story", "https://news.google.com/rss/articles/CBMiabc", tier="aggregator")
    p = item("Same story", "https://publisher.com/a", tier="aggregator")
    assert Cluster(id="c", items=[g, p]).lead is p


def test_llm_fatal_on_payment_required(monkeypatch):
    import httpx
    import pytest
    from factpack.llm import LLM, LLMFatal

    llm = LLM.__new__(LLM)
    llm.cfg = {"triage_model": "m", "fallback_model": "m2", "attempts": 3}
    from factpack.llm import LLMStats
    llm.stats = LLMStats()
    calls = []

    def boom(model, system, user, max_tokens):
        calls.append(model)
        req = httpx.Request("POST", "http://x")
        raise httpx.HTTPStatusError("402", request=req, response=httpx.Response(402, request=req))

    llm._call = boom
    with pytest.raises(LLMFatal):
        llm.json("triage", "s", "u")
    assert len(calls) == 1  # no pointless retries


def test_report_blocks_use_overview_and_point_to_attachment():
    from factpack.reports import report_blocks
    text = ("# 2026 年第 48 周周报（2026-11-23 → 2026-11-29）\n\n> 覆盖 7 天 · 397 条\n\n## 本周综述（AI 撰写）\n\n"
            "### 本周主线\n\nA。\n\n### 一句话总结\n\nB。\n\n<sub>由 x 生成</sub>\n\n<!-- llm:done -->\n\n## 每日主题\n\nC\n")
    b = report_blocks("2026-W48", text)
    assert b[0].startswith("## 🗓️ 2026 年第 48 周周报") and "覆盖 7 天" in b[0]
    assert "**本周主线**" in b[1] and "**一句话总结**" in b[2]
    assert "每日主题" not in "\n".join(b[1:-1]) and "附件" in b[-1]


def test_agent_skill_and_plugin_manifests_match_the_package():
    import json
    import re
    import tomllib
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    version = tomllib.loads((root / "pyproject.toml").read_text())["project"]["version"]
    manifests = [json.loads((root / p).read_text()) for p in
                 (".claude-plugin/plugin.json", ".codex-plugin/plugin.json")]
    market = json.loads((root / ".claude-plugin/marketplace.json").read_text())
    skill = (root / "skills/factpack/SKILL.md").read_text()
    front = skill.split("---")[1]
    assert all(m["name"] == "factpack" and m["version"] == version for m in manifests)
    assert market["plugins"][0]["version"] == version
    assert re.search(r'^name: factpack$', front, re.M) and f'version: "{version}"' in front
    assert all("email" not in m["author"] for m in manifests)
