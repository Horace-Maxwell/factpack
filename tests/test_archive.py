import json
import subprocess

import pytest

from factpack import archive
from factpack.config import Settings

DAY = "2026-10-15"


def digest(day=DAY, theme="主题", n_ai=2):
    cards = [{"id": f"c{i}", "section": "ai", "subsection": "llm", "subsection_name": "大模型", "title": f"T{i}",
              "title_zh": f"标题{i}", "lede": "l", "why": "w", "confidence": "H", "importance": 8.0,
              "followup": "", "quote": "", "speaker": "", "facts": [],
              "sources": [{"name": "S", "url": f"https://example.com/{i}", "tier": "editorial"}]} for i in range(n_ai)]
    cards.append({"id": "g1", "section": "global", "subsection": None, "title": "G", "title_zh": "全球", "lede": "",
                  "why": "", "confidence": "M", "importance": 6.0, "followup": "", "quote": "", "speaker": "",
                  "sources": [{"name": "S", "url": "https://example.com/g", "tier": "wire"}]})
    return {"schema": "factpack.digest/v3", "date": day, "theme": theme, "ai_theme": "AI 句", "headline": "c0",
            "guide": [], "risks": [], "lineup": {"ai": {"llm": [f"c{i}" for i in range(n_ai)], "people": []},
                                                 "global": ["g1"], "finance": [], "tech": []},
            "cards": cards, "meta": {"generated_at": f"{day}T08:06:33-07:00", "sources_total": 3, "sources_ok": 1,
                                     "source_failures": {"a": "ReadTimeout: /Users/someone/x", "b": "HTTP 502"}}}


def run_git(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True).stdout


@pytest.fixture
def env(tmp_path, monkeypatch):
    origin = tmp_path / "origin.git"
    run_git(tmp_path, "init", "--quiet", "--bare", "-b", "main", str(origin))
    repo = tmp_path / "repo"
    run_git(tmp_path, "clone", "--quiet", str(origin), str(repo))
    run_git(repo, "checkout", "--quiet", "-B", "main")
    (repo / "README.md").write_text("# news-archive\n\nv1 intro\n\n## 总览\nold stuff\n")
    (repo / "digests").mkdir()
    (repo / "digests" / "old.md").write_text("v1\n")
    run_git(repo, "add", ".")
    run_git(repo, "-c", "user.name=Tester", "-c", "user.email=t@example.com", "commit", "--quiet", "-m", "init")
    run_git(repo, "push", "--quiet", "origin", "main")
    vault = tmp_path / "vault"
    vault.mkdir()
    data = tmp_path / "data"
    monkeypatch.setenv("FACTPACK_ARCHIVE_REPO", str(repo))
    monkeypatch.setenv("FACTPACK_VAULT", str(vault))
    s = Settings(raw={"timezone": "America/Los_Angeles", "paths": {"data_dir": str(data)},
                      "sections": [{"key": "ai", "subsections": [{"key": "llm", "name": "大模型"},
                                                                 {"key": "people", "name": "人物与观点"}]}]},
                 sources=[])
    return s, repo, origin, vault, data


def write_day(data, day=DAY, delivered=True, **kw):
    d = data / "out" / day
    d.mkdir(parents=True, exist_ok=True)
    (d / "digest.json").write_text(json.dumps(digest(day, **kw), ensure_ascii=False))
    (d / f"{day}-早报.md").write_text(f"# 早报 · {day}\n\nbody\n")
    if delivered:
        (d / "delivered.ok").write_text("{}")


# ------------------------------------------------------------------ unit


def test_sanitizer_drops_failure_strings_paths_ids_and_tokens():
    d = digest()
    d["meta"]["delivery"] = {"target": "channel:1234567890"}
    d["meta"]["note"] = "see /Users/someone/.openclaw/x and channel:42 and sk-" + "a" * 32
    d["cards"][0]["lede"] = "SK hynix sk-hynix risk-free Bearer bonds"
    clean = archive.sanitize_digest(d)
    assert "source_failures" not in clean["meta"] and clean["meta"]["source_failures_count"] == 2
    assert "delivery" not in clean["meta"]
    blob = json.dumps(clean, ensure_ascii=False)
    assert "/Users/" not in blob and "channel:4" not in blob and "sk-aaaa" not in blob
    assert clean["cards"][0]["lede"] == "SK hynix sk-hynix risk-free Bearer bonds"  # no false positives
    assert d["meta"]["source_failures"]  # input untouched
    assert archive.secret_scan("+" + blob) == []


def test_secret_scan_hits_only_added_lines():
    diff = "+++ b/x\n-old ghp_" + "x" * 30 + "\n+token ghp_" + "y" * 30 + "\n+/Users/me\n+fine SK hynix\n"
    hits = archive.secret_scan(diff)
    assert len(hits) == 2 and hits[0].startswith("github token") and hits[1].startswith("local path")


def test_jsonl_merge_is_idempotent_and_replaces_day():
    rows = archive.story_rows(digest())
    a = archive.merge_jsonl("", DAY, rows)
    assert archive.merge_jsonl(a, DAY, rows) == a
    other = archive.merge_jsonl(a, "2026-10-14", archive.story_rows(digest("2026-10-14")))
    assert [json.loads(x)["date"] for x in other.splitlines()][:3] == ["2026-10-14"] * 3
    replaced = archive.merge_jsonl(other, DAY, rows[:1])
    assert sum(1 for x in replaced.splitlines() if json.loads(x)["date"] == DAY) == 1
    assert set(json.loads(a.splitlines()[0])) == set(archive.STORY_FIELDS)


def test_readme_marker_insert_and_replace():
    v1 = "# news-archive\n\nv1 intro\n\n## 最新一期：2026-10-14\nkeep me\n"
    b1 = archive.readme_block([archive.sanitize_digest(digest())], title="## My Brief", note="> 旧日报原文件冻结")
    once = archive.replace_block(v1, b1)
    assert once.startswith("# news-archive\n\n<!-- v3:start -->\n## My Brief")
    assert once.endswith("<!-- v3:end -->\n\nv1 intro\n\n## 最新一期：2026-10-14\nkeep me\n")
    assert "原文件冻结" in once and "AI 2 / 全球 1 / 金融 0 / 技术 0" in once
    assert archive.readme_block([archive.sanitize_digest(digest())]).splitlines()[1] == "## FactPack"  # generic default
    b2 = archive.readme_block([archive.sanitize_digest(digest("2026-10-16")), archive.sanitize_digest(digest())])
    twice = archive.replace_block(once, b2)
    assert twice.count("<!-- v3:start -->") == 1 and "[2026-10-16](v3/digests/2026/10/2026-10-16.md)" in twice
    assert twice.split("<!-- v3:end -->")[1] == once.split("<!-- v3:end -->")[1]
    assert archive.replace_block(twice, b2) == twice


def test_commit_message_and_feed():
    d = digest()
    assert archive.commit_message(d).splitlines()[0] == "data(daily): 2026-10-15 · AI 2 · 全球 1 · 金融 0 · 技术 0"
    assert archive.commit_message(d).startswith("data(daily): ") and "Co-Authored-By" not in archive.commit_message(d)
    xml = archive.feed_xml([d], "https://github.com/o/r")
    assert "<title>早报 · 2026-10-15</title>" in xml and "blob/main/v3/digests/2026/10/2026-10-15.md" in xml
    import xml.etree.ElementTree as ET
    ET.fromstring(xml)


def test_daily_note_upsert():
    block = archive.daily_note_block(DAY, "T")
    assert archive.upsert_daily_note(None, block) == block + "\n"
    existing = "## AI News Digest\n- old\n"
    once = archive.upsert_daily_note(existing, block)
    assert once.startswith(existing) and "- [[2026-10-15 早报]]" in once
    assert archive.upsert_daily_note(once, block) == once


# ------------------------------------------------------------------ end to end (temp repos, no network)


def test_skip_when_not_delivered(env):
    s, repo, origin, vault, data = env
    write_day(data, delivered=False)
    head = run_git(repo, "rev-parse", "HEAD")
    assert archive.run(s, date=DAY, push_backoff=0) == 0
    assert run_git(repo, "rev-parse", "HEAD") == head
    assert not (repo / "v3").exists() and not list(vault.rglob("*.md"))


def test_archive_commits_pushes_and_is_idempotent(env):
    s, repo, origin, vault, data = env
    write_day(data)
    assert archive.run(s, date=DAY, push_backoff=0) == 0
    log = run_git(repo, "log", "--format=%an <%ae>|%s")
    assert log.splitlines()[0] == "Tester <t@example.com>|data(daily): 2026-10-15 · AI 2 · 全球 1 · 金融 0 · 技术 0"
    assert run_git(origin, "rev-parse", "main") == run_git(repo, "rev-parse", "HEAD")
    for rel in ("v3/digests/2026/10/2026-10-15.md", "v3/days/2026/10/2026-10-15.json",
                "v3/stories/2026/2026-10.jsonl", "v3/feed.xml"):
        assert (repo / rel).exists(), rel
    day = json.loads((repo / "v3/days/2026/10/2026-10-15.json").read_text())
    assert "source_failures" not in day["meta"]
    assert (repo / "digests" / "old.md").read_text() == "v1\n"
    readme = (repo / "README.md").read_text()
    assert readme.index("<!-- v3:start -->") < readme.index("v1 intro")
    assert (vault / "AI/News Digests/2026/2026-10-15 早报.md").read_text().startswith("# 早报")
    assert "- [[2026-10-15 早报]]" in (vault / "2026-10-15.md").read_text()
    n = run_git(repo, "rev-list", "--count", "HEAD")
    assert archive.run(s, date=DAY, push_backoff=0) == 0
    assert run_git(repo, "rev-list", "--count", "HEAD") == n
    assert run_git(repo, "status", "--porcelain") == ""


def test_secret_in_markdown_is_redacted(env):
    s, repo, origin, vault, data = env
    write_day(data)
    md = data / "out" / DAY / f"{DAY}-早报.md"
    md.write_text(md.read_text() + "\n-----BEGIN PRIVATE KEY-----\nlog at /Users/someone/.openclaw/x\n")
    assert archive.run(s, date=DAY, push_backoff=0) == 0
    archived = (repo / archive.md_rel(DAY)).read_text()
    assert "-----BEGIN" not in archived and "/Users/" not in archived and "~/.openclaw/x" in archived
    # the local Obsidian copy is the untouched original
    assert "/Users/someone" in (vault / "AI/News Digests/2026/2026-10-15 早报.md").read_text()


def test_secret_scan_aborts_commit_and_unstages(env):
    s, repo, origin, vault, data = env
    cfg = archive.load_config(s)
    (repo / "v3").mkdir()
    (repo / "v3" / "leak.txt").write_text("token ghp_" + "z" * 36 + "\n")
    head = run_git(repo, "rev-parse", "HEAD")
    with pytest.raises(archive.ArchiveError, match="secret scan"):
        archive.commit_staged(cfg, "msg")
    assert run_git(repo, "rev-parse", "HEAD") == head
    assert run_git(repo, "diff", "--cached", "--name-only") == ""


def test_refuses_to_commit_outside_scope(env):
    s, repo, origin, vault, data = env
    (repo / "digests" / "old.md").write_text("tampered\n")
    run_git(repo, "add", "digests/old.md")
    write_day(data)
    assert archive.run(s, date=DAY, push_backoff=0) == 1  # preflight: pre-staged foreign change
    assert run_git(repo, "log", "-1", "--format=%s") == "init\n"


def test_default_run_catches_up_missed_delivered_days(env, monkeypatch):
    s, repo, origin, vault, data = env
    from datetime import datetime
    from zoneinfo import ZoneInfo
    today = datetime.now(ZoneInfo("America/Los_Angeles")).date()
    y = (today.fromordinal(today.toordinal() - 1)).isoformat()
    write_day(data, day=y)
    write_day(data, day=today.isoformat(), delivered=False)
    assert archive.run(s, push=False) == 0
    assert (repo / archive.md_rel(y)).exists() and not (repo / archive.md_rel(today.isoformat())).exists()


# ---------------------------------------------------------------- summaries (周报 / 月报)

from datetime import date as _Date  # noqa: E402

from factpack import summaries  # noqa: E402


class FakeLLM:
    def __init__(self, out):
        self.out, self.calls = out, 0

    def json(self, role, system, user, max_tokens=4000):
        self.calls += 1
        if isinstance(self.out, Exception):
            raise self.out
        return self.out


GOOD = {"main_lines": ["主线一，模型发布密集。" * 3, "主线二，算力价格下降。" * 3, "主线三，监管收紧。" * 3],
        "changes": ["变化一", "变化二", "变化三"], "follow_ups": ["看 A 的信号", "看 B 的信号", "看 C 的信号"],
        "one_liner": "一句话总结"}


def put_v3_day(repo, day, **kw):
    p = repo / archive.json_rel(day)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(archive.sanitize_digest(digest(day, **kw)), ensure_ascii=False))


def test_period_keys_and_due():
    assert summaries.period_range("2026-W45") == ("weekly", _Date(2026, 11, 2), _Date(2026, 11, 8))
    assert summaries.period_range("2026-10")[2] == _Date(2026, 10, 31)
    assert summaries.previous_key("2026-W01") == "2025-W52"
    assert summaries.previous_key("2026-11") == "2026-10"
    keys = summaries.complete_keys(_Date(2026, 11, 13))
    assert keys == ["2026-W42", "2026-W43", "2026-W44", "2026-W45", "2026-10"]
    assert "2026-W46" not in summaries.complete_keys(_Date(2026, 11, 15))  # Sunday: week not over yet
    assert "2026-W46" in summaries.complete_keys(_Date(2026, 11, 16))


def test_build_summary_with_narrative_then_kept(tmp_path):
    repo = tmp_path
    for d in ("2026-11-02", "2026-11-04"):
        put_v3_day(repo, d, theme=f"主题{d[-2:]}")
    text, oc = summaries.build(repo, "2026-W45", FakeLLM(GOOD), "m-pro")
    assert oc.llm == "generated" and oc.days == 2
    assert "# 2026 年第 45 周周报（2026-11-02 → 2026-11-08）" in text
    assert "### 本周主线" in text and summaries.LLM_DONE in text and "m-pro" in text
    assert "(../../v3/digests/2026/11/2026-11-02.md)" in text
    assert "| 大模型 | 4 |" in text
    (repo / "summaries" / "weekly").mkdir(parents=True)
    (repo / "summaries" / "weekly" / "2026-W45.md").write_text(text)
    llm = FakeLLM(GOOD)
    again, oc2 = summaries.build(repo, "2026-W45", llm, "m-pro")
    assert again == text and oc2.llm == "kept" and llm.calls == 0


def test_build_summary_llm_failure_leaves_pending(tmp_path):
    put_v3_day(tmp_path, "2026-11-03")
    text, oc = summaries.build(tmp_path, "2026-W45", FakeLLM(RuntimeError("402")), "m")
    assert oc.llm == "failed" and summaries.LLM_PENDING in text
    bad, oc = summaries.build(tmp_path, "2026-W45", FakeLLM({"main_lines": ["http://x"]}), "m")
    assert oc.llm == "failed" and summaries.LLM_PENDING in bad


def test_transition_week_reads_frozen_v1_days(tmp_path):
    v1 = tmp_path / "data" / "stories" / "2026" / "10" / "2026-10-13.json"
    v1.parent.mkdir(parents=True)
    v1.write_text(json.dumps({"date": "2026-10-13", "stories": [
        {"lane": "ai", "rank": 1, "title": "V1 AI", "why": "因为", "sources": [{"name": "S1"}]},
        {"lane": "trend", "rank": 1, "title": "趋势"}]}, ensure_ascii=False))
    put_v3_day(tmp_path, "2026-10-16")
    text, oc = summaries.build(tmp_path, "2026-W42", None, "")
    assert oc.days == 2
    assert "(../../digests/2026/10/2026-10-13-ai-news.md)" in text and "趋势" not in text


def test_archive_run_writes_and_pushes_summaries(env, monkeypatch):
    s, repo, origin, vault, data = env
    monkeypatch.setattr(summaries, "make_llm", lambda _s: (FakeLLM(GOOD), "m-pro"))
    for d in ("2026-11-02", "2026-11-03"):
        put_v3_day(repo, d)
    h = archive.write_summaries(s, archive.load_config(s), "2026-11-13", keys=["2026-W45"])
    assert h
    assert (repo / "summaries" / "weekly" / "2026-W45.md").exists()
    readme = (repo / "README.md").read_text()
    assert "### 周报 / 月报" in readme and "summaries/weekly/2026-W45.md" in readme
    assert "data(summaries): 2026-W45" in run_git(repo, "log", "-1", "--format=%B")
    with pytest.raises(archive.ArchiveError):
        archive.write_summaries(s, archive.load_config(s), "2026-11-13", keys=["2026-W41"])


def test_forward_calendar_drops_past_and_relative():
    rec = summaries.DayRecord("2026-11-03", "", "", "", "x", [], calendar=[
        {"when": "11-03", "what": "已过去"}, {"when": "36小时内", "what": "相对"}, {"when": "11-15", "what": "将来"},
        {"when": "12月", "what": "模糊"}, {"when": "2027-01-30", "what": "明年"}, {"when": "11-15", "what": "将 来"}])
    got = [x["what"] for x in summaries.forward_calendar([rec], _Date(2026, 11, 8))]
    assert got == ["将来", "明年", "模糊"]


# ---------------------------------------------------------------- site pages (README 月历 / 月目录 / 索引)

from factpack import entities, site  # noqa: E402


def test_entity_matcher_word_boundaries():
    m = entities.EntityMatcher({"Meta": ["Meta"], "OpenAI": ["OpenAI", "ChatGPT"], "Google": ["谷歌"]})
    card = summaries.Card("ai", "谷歌与 OpenAI 合作", "", 1.0, [], match_text="Metaverse ChatGPT")
    assert entities.EntityMatcher.of(m, card) == ["OpenAI", "Google"]
    v1 = summaries.Card("ai", "x", "", 1.0, [], entity="chatgpt")
    assert m.of(v1) == ["OpenAI"]


def test_site_build_covers_v1_and_v3(tmp_path):
    v1 = tmp_path / "data" / "stories" / "2026" / "10" / "2026-10-13.json"
    v1.parent.mkdir(parents=True)
    v1.write_text(json.dumps({"date": "2026-10-13", "stories": [
        {"lane": "ai", "rank": 1, "title": "V1 AI", "why": "因为", "entity": "OpenAI", "theme": "产品/模型",
         "sources": [{"name": "S1"}]}]}, ensure_ascii=False))
    for d in ("2026-10-16", "2026-11-02"):
        put_v3_day(tmp_path, d)
    ents = tmp_path / "entities.yaml"
    ents.write_text("min_mentions: 1\nentities:\n  OpenAI: [OpenAI]\n")
    pages, block = site.build(tmp_path, ents)
    cal = pages["indexes/calendar.md"]
    assert "[13](../digests/2026/10/2026-10-13-ai-news.md)" in cal
    assert "[16](../v3/digests/2026/10/2026-10-16.md)" in cal and "~~14~~" in cal
    oct_page = pages["digests/2026/10/README.md"]
    assert "](../../../v3/digests/2026/10/2026-10-16.md)" in oct_page and "共 2 期日报" in oct_page
    assert "digests/2026/11/README.md" in pages
    assert "indexes/by-entity/OpenAI.md" in pages
    assert "indexes/by-theme/大模型.md" in pages and "indexes/by-theme/产品-模型.md" in pages
    assert "### [2026-11](digests/2026/11/README.md)" in block and "v1 1 · v3 2" in block
    readme = "# t\n\n<!-- v3:start -->x<!-- v3:end -->\n\n<!-- layout:start -->old<!-- layout:end -->\n\n## 最新一期：old\n"
    out = site.apply_readme(readme, block)
    assert "## 最新一期：old" not in out and "<!-- v3:start -->x<!-- v3:end -->" in out
    assert site.apply_readme(out, block) == out
