"""Story memory (memory.py): what counts as already told, and who decides."""
import json

import pytest

from factpack import memory
from factpack.llm import LLMError, LLMFatal

DAY = "2026-11-26"


def card(cid, title_zh, body="", imp=6.0, **kw):
    return {"id": cid, "title_zh": title_zh, "body": body, "lede": "", "importance": imp,
            "sources": [{"url": f"https://{cid}.example/x"}], **kw}


OLD = card("c0001", "Kestrel 发布开源模型 Vexa 3，参数 2.7 万亿", "Kestrel 发布 Vexa 3，总参数 2.7 万亿，上下文 100 万 token。")
AGAIN = card("c0002", "Vexa 3 开源：2.7 万亿参数、百万上下文", "据论文，Kestrel 的 Vexa 3 总参数 2.7 万亿，上下文窗口 100 万 token。")
OTHER = card("c0003", "Orrin 港口罢工进入第三天", "码头工人继续停工，货轮在港外排队。")


def one(new, old=OLD, day="2026-11-24"):
    return memory.Case(new, [(day, old)])


def test_similar_finds_the_story_told_in_other_words():
    m = memory.Memory([("2026-11-24", OLD), ("2026-11-25", OTHER)])
    best = m.similar(AGAIN)
    assert best[0][2] is OLD and all(c is not OTHER for _, _, c in best)


def test_drop_needs_the_same_event_and_nothing_new():
    v = memory.decide(one(AGAIN), {"same": [1], "new": ""}, DAY)
    assert (v.action, v.day, v.old) == ("drop", "2026-11-24", OLD)


@pytest.mark.parametrize("answer", [
    {}, {"same": []}, {"same": [], "new": ""}, {"same": [1]}, {"same": [1], "new": None}, {"same": "1", "new": ""},
    {"same": [2], "new": ""}, {"same": [0], "new": ""}, {"same": [True], "new": ""}, {"same": ["1"], "new": ""}])
def test_an_unclear_answer_keeps_the_card(answer):
    assert memory.decide(one(AGAIN), answer, DAY).action == "keep"


def test_what_is_new_must_be_in_the_card():
    new = card("c0002", "Vexa 3 登顶编程榜", "Kestrel 的 Vexa 3 在编程榜上排名第一，得分 71.2%。")
    v = memory.decide(one(new), {"same": [1], "new": "在编程榜上排名第一"}, DAY)
    assert (v.action, v.new) == ("label", "在编程榜上排名第一")
    v = memory.decide(one(new), {"same": [1], "new": "售价降到每月 5 美元"}, DAY)  # invented: the label goes out without it
    assert (v.action, v.new) == ("label", "")


def test_big_stories_are_labelled_never_dropped():
    assert memory.decide(one({**AGAIN, "importance": 8.0}), {"same": [1], "new": ""}, DAY).action == "label"


@pytest.mark.parametrize("title", ["Kestrel 开源 Vexa 3，Mara Lune 出任 Pellucid 副总裁", "Vexa 3 登陆 Windows"])
def test_a_new_name_in_the_headline_is_news(title):
    assert memory.decide(one(card("c0002", title, AGAIN["body"])), {"same": [1], "new": ""}, DAY).action == "label"


def test_a_known_name_counts_in_every_language():
    old = card("c0001", "谷歌发布新搜索页", "谷歌更新了搜索页。")
    assert not memory.names_more(card("c0002", "Google 发布新搜索页"), old)
    assert memory.names_more(card("c0002", "微软发布新搜索页"), old)


@pytest.mark.parametrize("one_co,other_co,action", [
    ("谷歌", "微软", "keep"),        # both in the entity table: two stories, whatever the model says
    ("Kestrel", "Orrin", "label")])  # unknown names: never dropped on the model's word
def test_another_company_is_never_dropped_as_a_repeat(one_co, other_co, action):
    a = card("c0001", f"{one_co} 洽谈新一轮融资，估值 320 亿美元", title=f"{one_co} in talks to raise at $32B valuation")
    b = card("c0002", f"{other_co} 完成 15 亿美元融资，估值 206 亿美元", title=f"{other_co} raises $1.5B at $20.6B valuation")
    assert memory.decide(one(b, a), {"same": [1], "new": ""}, DAY).action == action


def test_same_edition_pairs_offer_only_the_more_important_card():
    big, small = {**OLD, "importance": 7.0}, {**AGAIN, "importance": 5.0}
    got = {c.card["id"]: [o["id"] for _, o in c.old] for c in memory.cases([small, big], [], DAY)}
    assert got == {"c0002": ["c0001"]}
    # two sides of one story in one edition: nothing to follow up on
    assert memory.decide(one(small, big, DAY), {"same": [1], "new": "上下文窗口 100 万 token"}, DAY).action == "keep"


class Model:
    def __init__(self, reply):
        self.reply, self.asked = reply, []

    def json(self, role, system, user, max_tokens=4000):
        self.asked.append(user)
        if isinstance(self.reply, Exception):
            raise self.reply
        return self.reply(user) if callable(self.reply) else self.reply


def test_check_reports_only_what_it_changes():
    m = Model({"results": [{"id": "c0002", "same": [1], "new": ""}, {"id": "c0003", "same": [], "new": ""},
                           {"id": "c9999", "same": [1], "new": ""}, "junk"]})
    filler = [card(f"c01{i:02d}", f"Orrin 第 {i} 号码头") for i in range(5)]
    out = memory.check(m, "s", [AGAIN, OTHER, *filler], [("2026-11-24", OLD)], DAY)
    assert {k: v.action for k, v in out.items()} == {"c0002": "drop"}
    rows = [json.loads(x) for x in m.asked[0].splitlines() if x.startswith('{"new"')]
    assert next(r for r in rows if r["new"]["id"] == "c0002")["old"][0]["title"] == OLD["title_zh"]


def test_a_failing_or_wild_model_never_costs_cards():
    recent = [("2026-11-24", OLD)]
    assert memory.check(Model(LLMError("down")), "s", [AGAIN], recent, DAY) == {}
    assert memory.check(Model(["not", "a", "dict"]), "s", [AGAIN], recent, DAY) == {}
    with pytest.raises(LLMFatal):  # no balance: the caller stops, as everywhere else
        memory.check(Model(LLMFatal("402")), "s", [AGAIN], recent, DAY)
    # everything is a repeat, says the model: label, don't drop
    out = memory.check(Model({"results": [{"id": "c0002", "same": [1], "new": ""}]}), "s", [AGAIN], recent, DAY)
    assert out["c0002"].action == "label"
