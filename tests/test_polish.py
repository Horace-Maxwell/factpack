"""The polish pass: each rule on a small fictional edition."""
from datetime import date

from factpack.polish import chinese_title, follow_up, hollow, polish, same_day_pairs, spaced, tidy_calendar, tidy_card


def card(cid="c1", **kw):
    base = {"id": cid, "rank": 1, "section": "ai", "subsection": "llm", "importance": 7, "n_domains": 2,
            "title_zh": "Kestrel 发布 KS-900 推理芯片", "lede": "推理芯片开始拼能效。",
            "body": "Kestrel 发布 7 纳米推理芯片 KS-900，每瓦性能是上一代的 2 倍，明年第二季度量产。",
            "why": "能效决定数据中心的电费。", "context": "", "next": "", "perspectives": [], "breaking": "",
            "upgrade": "", "quote": "", "speaker": "", "followup": "", "sources": [{"name": "Kestrel Blog", "url": "u"}],
            "quality": "llm", "published": "2026-11-26T08:00:00+00:00", "evidence": []}
    return {**base, **kw}


def edition(cards, **kw):
    lineup = {"ai": {"llm": [c["id"] for c in cards if c["section"] == "ai"]},
              "global": [c["id"] for c in cards if c["section"] == "global"],
              "finance": [c["id"] for c in cards if c["section"] == "finance"], "tech": []}
    return {"date": "2026-11-26", "cards": cards, "lineup": lineup, "guide": [{"id": c["id"], "judgment": ""} for c in cards[:2]],
            "headline": cards[0]["id"], "meta": {}, "wrap": {"take": "", "calendar": [], "numbers": []}, **kw}


def test_spacing_between_chinese_and_latin():
    assert spaced("OpenAI发布GPT-6，增长48%至12亿美元") == "OpenAI 发布 GPT-6，增长 48% 至 12 亿美元"
    assert spaced("已经有空格的 OpenAI 不变") == "已经有空格的 OpenAI 不变"


def test_tidy_card_fields():
    c = card(section="finance", breaking="是", upgrade="", next="明年第二季度量产。",
             body="Kestrel 发布 KS-900，明年第二季度量产。材料未提供正文细节。",
             perspectives=[{"source": "A", "view": "Kestrel 发布 KS-900"}],
             quote="我们很满意（We are happy）", speaker="Dana…",
             sources=[{"name": "Kestrel Blog", "url": "u"}, {"name": "kestrel blog", "url": "v"}])
    done = tidy_card(c)
    assert c["breaking"] == "" and "材料" not in c["body"] and c["next"] == "" and c["perspectives"] == []
    assert c["quote"] == "" and len(c["sources"]) == 1
    assert {"breaking_off_tech", "chatter:body", "next_repeats_body", "perspectives_not_different", "quote_dropped",
            "duplicate_outlets"} <= set(done)


def test_quotes_from_the_story_and_real_disagreements_stay():
    c = card(quote="我们很满意（We are happy）", speaker="Dana Whitlock，Kestrel 首席执行官",
             perspectives=[{"source": "A", "view": "分析师质疑量产时间"}])
    tidy_card(c)
    assert c["quote"] and c["perspectives"]


def test_hollow_cards_and_english_titles():
    assert hollow(card(body="此举引发关注。"))
    assert hollow(card(body="短。"))
    assert not hollow(card())
    c = card(title_zh="Kestrel unveils KS-900", lede="Kestrel 发布 KS-900 推理芯片")
    assert chinese_title(c) and c["title_zh"] == "Kestrel 发布 KS-900 推理芯片"


def test_same_day_duplicates_keep_the_more_important_card():
    a = card("a", importance=8, title_zh="Kestrel 发布 KS-900 推理芯片")
    b = card("b", importance=6, title_zh="KS-900 量产时间曝光，Kestrel 称明年二季度")
    c = card("c", importance=5, title_zh="瓦尔多利亚央行维持利率不变", section="global",
             body="瓦尔多利亚央行把基准利率维持在 4.25%，符合市场预期，行长称明年一季度再评估。")
    assert [drop for drop, _ in same_day_pairs([a, b, c])] == ["b"]


def test_follow_up_label_and_pure_repeat():
    old = ("2026-11-25", card("x", title_zh="Kestrel 发布 KS-900 推理芯片", body="每瓦性能是上一代的 2 倍。"))
    verdict, label = follow_up(card(title_zh="Kestrel KS-900 开始送样，首批客户为 Orrin"), [old])
    assert verdict == "label" and label.startswith("延续：11-25 已报道「Kestrel 发布 KS-900")
    same = card(title_zh="Kestrel 发布 KS-900 推理芯片", body="Kestrel 发布 KS-900，每瓦性能是上一代的 2 倍。")
    assert follow_up(same, [old])[0] == "drop"           # same headline, no new number
    newer = card(title_zh="Kestrel 发布 KS-900 推理芯片", body="Kestrel 发布 KS-900，售价 1999 美元。")
    assert follow_up(newer, [old])[0] == "label"         # a new number: a development, not a repeat


def test_guide_gets_a_world_story_and_skips_follow_ups():
    a = card("a", importance=9)
    b = card("b", importance=8, title_zh="Orrin 发布 Q4 模型", followup="延续：11-25 已报道「Orrin」")
    g = card("g", section="global", importance=6, title_zh="瓦尔多利亚选出新总理", lede="新总理上任。",
             body="瓦尔多利亚议会以 120 票选出新总理，结束了三个月的僵局。")
    d = polish(edition([a, b, g]), min_guide=3)
    ids = [x["id"] for x in d["guide"]]
    assert "b" not in ids and "g" in ids and ids[0] == "a"


def test_calendar_keeps_dated_future_items():
    cal = [{"when": "本周五", "what": "开会"}, {"when": "11-20", "what": "已过去"}, {"when": "12-17至12-18", "what": "议息"},
           {"when": "2027-02", "what": "提交文件"}, {"when": "2027年1月2日", "what": "停用"}]
    out = tidy_calendar(cal, date(2026, 11, 26))
    assert [(x["when"], x["what"]) for x in out] == [("11-27", "开会"), ("12-17 至 12-18", "议息"), ("2027-01-02", "停用"),
                                                     ("2027-02", "提交文件")]


def test_names_and_cut_off_theme():
    c = card(title_zh="谷歌发布 Gemini，Token 价格下调")
    tidy_card(c)
    assert c["title_zh"] == "Google 发布 Gemini，token 价格下调"
    d = polish(edition([card()], theme="AI 制药融资…", ai_theme="开源模型密集发布"))
    assert d["theme"] == "" and d["ai_theme"] == "开源模型密集发布"


def test_short_complete_bodies_and_bare_speaker_names_stay():
    assert not hollow(card(body="单卡显存 96GB，预计明年第二季度量产。"))
    c = card(quote="我们希望研究者能检查每一层（We want researchers to inspect every layer）", speaker="Dana Whitlock",
             subsection="open_models")
    tidy_card(c)
    assert c["quote"]



def test_review_fixes_on_real_shapes():
    # a single unnamed source survives (renderers index sources[0])
    c = card(sources=[{"name": "", "url": "https://x.example/a"}])
    tidy_card(c)
    assert c["sources"]
    # news that mentions documents is not writer chatter
    c = card(body="法庭材料显示，Orrin 曾两次警告董事会。起诉材料中提到 3 名证人。")
    tidy_card(c)
    assert "法庭材料显示" in c["body"] and "3 名证人" in c["body"]
    c = card(body="材料未提供发布日期。Kestrel 发布 KS-900，每瓦性能翻倍。")
    tidy_card(c)
    assert c["body"].startswith("Kestrel")
    # the speaker's organization with a role glued on still counts as on-topic
    c = card(title_zh="Kestrel 发布 KS-900 推理芯片", body="Kestrel 发布 KS-900。",
             quote="我们先做能效（We start with efficiency）", speaker="Mira Castell，Kestrel芯片业务副总裁")
    tidy_card(c)
    assert c["quote"]
    # a disagreement in other words is kept
    c = card(perspectives=[{"view": "Wren-Web 称该说法是谎言。"}])
    tidy_card(c)
    assert c["perspectives"]
    # English edition: no name table, short complete bodies stay
    c = card(body="Token prices fell. The Token2049 event opens.", title_zh="Token prices fell")
    tidy_card(c, "en")
    assert c["body"].startswith("Token prices") and not hollow(card(body="Vexa shares fell 5% premarket."), "en")
    # calendar: next year's March, month-end, English, later today
    cal = tidy_calendar([{"when": "03-15", "what": "a"}, {"when": "2027-01底", "what": "b"}, {"when": "Dec 17", "what": "c"},
                         {"when": "12-08", "what": "d"}], date(2026, 12, 8))
    assert [x["what"] for x in cal] == ["d", "c", "b", "a"]
    # the headline never stays on a follow-up
    a, b = card("a", followup="延续：12-07 已报道「x」"), card("b", importance=6, title_zh="瓦尔多利亚央行维持利率不变", section="global",
                                                  body="瓦尔多利亚央行把基准利率维持在 4.25%，符合市场预期。")
    d = polish(edition([a, b]))
    assert d["headline"] == "b"


def test_google_spacing_and_quotes_that_repeat_the_headline():
    c = card(title_zh="谷歌Wren 上线终端")
    tidy_card(c)
    assert c["title_zh"] == "Google Wren 上线终端"
    c = card(title_zh="Orrin 称发展对 Valdoria 关系是优先方向", quote="发展对 Valdoria 关系是优先方向", speaker="Orrin，总统")
    tidy_card(c)
    assert c["quote"] == ""


def test_cut_off_role_keeps_the_quote():
    c = card(quote="这看起来可不太妙（This does not look good）", speaker="Mira Castell，Valdoria Ethics Proj…")
    tidy_card(c)
    assert c["quote"] and c["speaker"] == "Mira Castell"


def test_same_event_in_other_words_and_digest_column_items():
    a = card("a", importance=8, title_zh="Vexa 把自动研发风险上调至“不确定”",
             body="Vexa 更新风险报告：自动化研发风险从“低”改为“不确定”，理由是内部模型 Wren 7 已能自主完成可投产的改进。")
    b = card("b", importance=6, title_zh="Vexa 推迟下一代旗舰预训练",
             body="Vexa 在更新版风险报告中把自动化研发风险从“低”上调为“不确定”，称内部模型 Wren 7 已自主完成可投产的改进。")
    assert [drop for drop, _ in same_day_pairs([a, b])] == ["b"]
    old = ("2026-11-24", card("x", title_zh="Kestrel 公布 KS-900 量产计划", body=a["body"]))
    assert follow_up(card(title_zh="Kestrel 推迟 KS-900 送样", body=b["body"]), [old])[0] == "label"
    c = card(body="据 Orrin 日报，Kestrel 计划 2 月初前提交上市文件。同一栏目还提到，Wren 汽车给离职员工发 36 万元。")
    tidy_card(c)
    assert "Wren 汽车" not in c["body"]
    c = card(title_zh="Token Foundry 成立", quote="我们很满意", speaker="Dana Whitlock，Kestrel首席执行官")
    tidy_card(c)
    assert c["title_zh"] == "Token Foundry 成立" and c["speaker"] == "Dana Whitlock，Kestrel 首席执行官"


def test_the_kept_twin_inherits_the_one_minute_slot():
    a = card("a", importance=8, title_zh="Vexa 推迟下一代旗舰预训练",
             body="Vexa 在更新版风险报告中把自动化研发风险从“低”上调为“不确定”，称内部模型 Wren 7 已自主完成可投产的改进。")
    b = card("b", importance=6, title_zh="Vexa 把自动研发风险上调至“不确定”",
             body="Vexa 更新风险报告：自动化研发风险从“低”改为“不确定”，理由是内部模型 Wren 7 已能自主完成可投产的改进。")
    d = edition([a, b])
    d["guide"], d["headline"] = [{"id": "b", "judgment": "模型开始参与造下一代模型。"}], "b"
    d = polish(d)
    assert d["guide"][0]["id"] == "a" and d["headline"] == "a"


def test_dropped_calendar_items_are_logged():
    d = edition([card()])
    d["wrap"]["calendar"] = [{"when": "12-01", "what": "议息会议"}, {"when": "月底", "what": "财报"}, {"when": "11-25", "what": "已过"}]
    d = polish(d)
    assert [x["what"] for x in d["wrap"]["calendar"]] == ["议息会议"]
    assert d["meta"]["polish"]["calendar_dropped"] == 2
    assert d["meta"]["polish"]["calendar_dropped_items"] == ["月底 · 财报", "11-25 · 已过"]
