"""Which sources a card may cite: merges across subjects are refused; links into an organization's own site count
as that organization's publication, whoever surfaced them."""
from types import SimpleNamespace as NS

from factpack import config
from factpack.editorial import Plan, compatible, confirmed, merge_events, wrap
from factpack.llm import LLMError
from factpack.render import official_name, official_places


def cluster(title_zh, title="", entity="", url="https://a.example/x"):
    return NS(title_zh=title_zh, entity=entity, lead=NS(title=title, url=url))


def test_merges_across_different_subjects_are_refused():
    tanker = cluster("伊朗称两艘油轮触雷起火", entity="Iran")
    lab = cluster("", "Explosion at Russian research facility kills five", entity="Russia", url="https://b.example/y")
    assert not compatible(tanker, lab)
    # same subject in another language, or English headlines that share the story: allowed
    assert compatible(cluster("英伟达承诺改革芯片销售", entity="英伟达"),
                      cluster("", "Nvidia pledges chip sales overhaul", entity="NVIDIA", url="https://b.example/y"))
    assert compatible(cluster("", "Kestrel raises $320 million for cooling hardware", url="https://a.example/1"),
                      cluster("", "Cooling startup Kestrel raises $320 million", url="https://b.example/2"))
    # unknown subjects never block a merge
    assert compatible(cluster("Kestrel 完成融资"), cluster("Orrin 获投资", url="https://b.example/y"))


def event(i, title_zh, entity, key="same-event"):
    return NS(id=f"c{i}", title_zh=title_zh, entity=entity, event_key=key, importance=9 - i, domains={f"{i}.example"}, items=[i],
              lead=NS(title="", url=f"https://{i}.example/x"))


def test_one_event_under_two_names_still_merges():
    # the country, the county, and a later report that only fits the second one
    quake = [event(1, "中国东部地震致至少 40 人遇难", "China"), event(2, "临江县 5.1 级地震致 40 人遇难", "Linjiang"),
             event(3, "临江县 5.1 级地震搜救结束", "Linjiang County")]
    refused = []
    assert [len(e.items) for e in merge_events(quake, refused)] == [3] and not refused
    # the subject counts even when the headline also names another company, and in either language
    assert compatible(cluster("Oracle 与 OpenAI 合办开发者日", entity="Oracle"),
                      cluster("甲骨文开发者日定档", entity="甲骨文", url="https://b.example/y"))
    # a form two funding stories share is not a story they share, even when the table knows neither company
    refused = []
    rounds = [event(1, "Kestrel 完成 2 亿美元 B 轮融资，估值 30 亿美元", "Kestrel"), event(2, "Orrin 完成 3 亿美元 B 轮融资，估值 40 亿美元", "Orrin")]
    assert len(merge_events(rounds, refused)) == 2 and len(refused) == 1
    assert not compatible(cluster("", "Kestrel raises $200 million in funding at $3 billion valuation", entity="Kestrel"),
                          cluster("", "Orrin raises $300 million in funding at $4 billion valuation", entity="Orrin", url="https://b.example/y"))


def cover(reply, editor_theme=""):
    class FakeLLM:
        def json(self, *a, **k):
            if isinstance(reply, Exception):
                raise reply
            return reply
    plan = Plan(theme=editor_theme, headline="c1", lineup={"finance": ["c1"]}, followups={}, risks=["Kestrel 将裁员 900 人"],
                guide=[{"id": "c1", "judgment": "Kestrel 营收增长 48%"}], ai_theme="")
    cards = {"c1": {"title_zh": "Kestrel 营收增长 12%", "body": "Kestrel 第三季度营收增长 12%，达到 5 亿美元。"}}
    by_id = {"c1": NS(section="finance", subsection=None, title_zh="Kestrel 营收增长 12%", importance=8)}
    return wrap(config.load(), FakeLLM(), plan, cards, by_id)


def test_cover_lines_say_only_what_the_cards_say():
    good = cover({"theme": "Kestrel 营收增长 12%", "ai_theme": "Kestrel 达到 5 亿美元"})
    assert good.theme == "Kestrel 营收增长 12%" and good.ai_theme == "Kestrel 达到 5 亿美元"
    bad = cover({"theme": "Kestrel 营收增长 48%", "ai_theme": "Orrin 营收增长 12%"})
    assert bad.theme == "" and bad.ai_theme == ""
    # the editor's own line takes over only if it passes the same check
    assert cover({"theme": "Kestrel 营收增长 48%"}, editor_theme="Kestrel 增长 12%").theme == "Kestrel 增长 12%"
    assert cover({"theme": "Kestrel 营收增长 48%"}, editor_theme="Kestrel 增长 21%").theme == ""


def test_the_editors_cover_is_checked_when_the_wrap_up_fails():
    for failed in (LLMError("down"), "not an object"):
        plan = cover(failed, editor_theme="Kestrel 营收增长 48%")
        assert plan.theme == "" and plan.guide == [] and plan.risks == []


def test_links_into_an_official_site_are_named_and_labelled_by_it():
    places = official_places(config.load())
    assert official_name("https://openai.com/index/some-post", places) == "OpenAI News"
    assert official_name("https://github.com/someone/some-repo", places) is None
    assert official_name("https://huggingface.co/blog/someone/post", places) is None


def test_same_event_when_triage_names_the_parent_body():
    # triage called one "EU" and the other "Vexa"; both headlines name Vexa and the fine
    fine_a = cluster("欧盟罚 Vexa 19 亿欧元，要求关闭无限滚动", entity="EU")
    fine_b = cluster("Vexa 被罚 19 亿欧元并被要求停止成瘾性设计", entity="Vexa", url="https://b.example/y")
    assert compatible(fine_a, fine_b) and compatible(fine_b, fine_a)
    # the name alone is not enough: another Vexa story the same day stays apart
    other = cluster("Vexa 发布新款推荐算法", entity="Vexa", url="https://c.example/z")
    assert not compatible(fine_a, other)
    # "AI" says nothing about which story it is
    assert not compatible(cluster("报告称 AI 致入门岗位流失", entity="Orrin Labs"),
                          cluster("Orrin Labs 发布 AI 招聘工具", entity="AI", url="https://b.example/y"))


def test_two_countries_named_together_count_as_both():
    assert compatible(cluster("商务部：中美落实经贸磋商延期安排", entity="商务部"),
                      cluster("中国释放延长中美贸易休战信号", entity="China", url="https://b.example/y"))


def test_the_editor_is_told_how_each_story_is_confirmed():
    def story(tier, *hosts):
        return NS(domains=set(hosts), lead=NS(tier=tier))
    assert confirmed(story("editorial", "a.example", "b.example")) == "多源"
    assert confirmed(story("official", "lab.example")) == "官方"
    assert confirmed(story("editorial", "a.example")) == "单源"
    assert confirmed(story("community", "forum.example")) == "单源"
