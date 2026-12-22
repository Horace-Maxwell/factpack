"""The grounding rules one by one, plus the false alarms found on real editions (each has a test so it stays fixed)."""
import pytest

from factpack.grounding import SENT_SPLIT, Material, check_names, check_sentence, evidence, numbers, quote_supported, speaker_supported

SRC = ("Revenue rose 34% to $6.1 billion while net profit fell 12%. AMD revenue rose 20%; Nvidia revenue rose 50%. "
       "Three people were killed and 12 were injured. The company cut 2,000 jobs. Shares were 5% higher.")


def ok(sentence: str, source: str = SRC) -> bool:
    return not check_sentence(sentence, Material(source))


@pytest.mark.parametrize("sentence, kept", [
    ("营收增长 34% 至 61 亿美元。", True),          # 6.1 billion = 61 亿, same currency
    ("营收 61 亿欧元。", False),                    # currency differs
    ("营收增长 34 个百分点。", False),              # 34% is not 34 points
    ("Revenue grew 34.0 percent.", True),
    ("净利润增长 34%。", False),                    # the source gives 34% for revenue
    ("营收下降 34%。", False),                      # the source says it rose
    ("英伟达营收增长 20%。", False),                # 20% belongs to AMD
    ("英伟达营收增长 50%。", True),
    ("3 人死亡。", True),                           # "Three people were killed"
    ("5 人死亡。", False),
    ("12 人受伤。", True),
    ("12 人死亡。", False),                         # 12 were injured, not killed
    ("裁员 2000 人。", True),
    ("股价上涨 5%。", True),                        # "5% higher"
])
def test_numbers_value_kind_currency_and_binding(sentence, kept):
    assert ok(sentence) is kept


@pytest.mark.parametrize("sentence, source, kept", [
    ("占比九成。", "about 90% of users", True),                      # 成 = tenths
    ("占比三成。", "about 90% of users", False),
    ("利润翻倍。", "profit rose 100.6% from a year earlier", True),  # 翻倍 = +100%
    ("利润翻倍。", "profit doubled", True),
    ("概率约 10% 至 20%。", "a 10-20% chance", True),                # the range's first number is a percent too
    ("增长百分之四十八。", "sales grew 48%", True),
    ("融资十二亿美元。", "raised $1.2 billion", True),
    ("Wren-3.8-27B适配器上线。", "lab/Wren-3.8-27B-pi-adapted", True),  # B right before a Chinese character
    ("仅激活 3B 参数。", "Heron-Med-35B-A3B, a 35B model", True),     # 3B written after a letter in the source
    ("下调 25 个基点。", "the bank cut rates by 25 basis points", True),
    ("降息 0.25 个百分点。", "the bank cut rates by 25 basis points", True),  # 25 bp = 0.25 points
    ("两人都认为应停止对抗。", "Morrow and Castell agree", True),       # a count of named people is not checked
    ("两名工作人员身亡。", "two staff members were killed", True),
    ("三名工作人员身亡。", "two staff members were killed", False),  # casualty counts are checked
    ("10 人死亡。", "Ten people died. The 10 a.m. briefing was delayed.", True),
    ("10 人死亡。", "Eight people died. The 10 a.m. briefing was delayed.", False),  # an unrelated 10 is not support
    ("爆炸致10死110余伤。", "at least 10 dead and more than 110 injured", True),
    ("至少9人死亡、59人受伤。", "strikes killed at least nine people and injured 59 in Arden", True),
    ("至少59人死亡。", "strikes killed at least nine people and injured 59 in Arden", False),
])
def test_number_forms(sentence, source, kept):
    assert ok(sentence, source) is kept


@pytest.mark.parametrize("sentence, source", [
    ("又一家软件公司把裁员和AI转型绑在一起。", "Another software company cut jobs."),      # 一 is not a count
    ("开源小模型统一三种模态。", "a small open model for text, images and audio"),      # 统一三 is not 13
    ("与车企及零部件厂商一并追责。", "carmakers and parts suppliers"),                  # 零部件
    ("下院席位将增加50%。", "will increase the size of the lower house by 50%"),     # "lower house"
    ("Kestrel 5月融资时整体估值近40亿美元。", "比Kestrel 5月融资时近40亿美元的整体估值高出将近九成"),
    ("分 MAX、Pro、SE 三个版本。", "MAX, Pro and SE trims"),                          # the sentence lists the three
    ("排名第1。", "ranked first"),
    ("11月26日发布。", "Released this week."),
])
def test_false_alarms_found_on_real_editions_stay_fixed(sentence, source):
    assert ok(sentence, source)


@pytest.mark.parametrize("sentence, source, kept", [
    ("OpenAI 营收 61 亿美元。", SRC, False),                         # OpenAI is not in the source
    ("Lumen 把默认模型换成 Orca。", "Lumen switched everyone to Orca", True),
    ("英伟达发布新芯片。", "Nvidia unveiled a chip", True),           # a known Chinese name matches its English form
    ("英伟达发布新芯片。", "AMD unveiled a chip", False),
    ("据 BBC 报道，瓦尔多利亚拒绝执行裁决。", "Valdoria refuses to comply", True),  # attribution is not checked
    ("计算机科学家 Ada Morrow 表示。", "Morrow said she would stop", True),   # one person, surname found
    ("欧盟称 DMA 是优先事项。", "the EU said the Digital Markets Act is a priority", True),  # acronym
    ("英伟达发布 CUA 教程。", "Nvidia tutorial for computer use agents", True),
    ("新版加入无冲突复制数据类型（CRDT）。", "adds conflict-free replicated data types", True),
    ("索尼娅·瓦尔德斯表示。", "Judge Sonia Valdes said", True),  # 索尼娅 is not 索尼 (Sony)
    ("非中美团队也验证了这条路线。", "a team outside the US and China", True),  # 中美团队 is not 美团
    ("Hugging Face 上线新模型。", "now on HuggingFace", True),
    ("L4 级自动驾驶。", "Level 4 autonomous vehicles", True),
    # an English sentence from a Chinese source translates names: those cannot be checked, Latin ones still are
    ("Kestrel Semiconductor unveiled the KS-900.", "飞隼半导体今天发布了 7 纳米推理芯片 KS-900，每瓦性能提升 2 倍。", True),
    ("Kestrel Semiconductor unveiled the KS-950.", "飞隼半导体今天发布了 7 纳米推理芯片 KS-900，每瓦性能提升 2 倍。", False),
])
def test_names(sentence, source, kept):
    assert ok(sentence, source) is kept


def test_quotes_word_for_word_with_ellipsis_and_split_sentences():
    src = Material('"The results do not have practical consequences for today\'s customers," Kestrel said. '
                   '"These results do, however, lower our long-term confidence." Morrow said: "The value of this chip '
                   'is not in training. It is most useful for serving many users at once."')
    assert quote_supported("（The results do not have practical consequences for today's customers. These results do, "
                           "however, lower our long-term confidence.）", src)
    assert quote_supported("（The value of this chip is not in training... It is most useful for serving many users at "
                           "once.）", src)
    assert not quote_supported("（The results do not have practical consequences and that will change everything）", src)
    assert not quote_supported("“完全是另一句话”", src)


def test_speaker_needs_every_name():
    src = Material("Lumen president Mira Castell said everyone now uses Orca.")
    assert speaker_supported("Mira Castell，Lumen 总裁", src)
    assert not speaker_supported("Wexford Castell，Lumen 总裁", src)
    assert speaker_supported("伊朗海军司令", src)  # no checkable name


def test_unchecked_numbers_are_marked():
    marks = {n.tok: n.checked for n in numbers("2026年11月26日，第3季度，一家公司，9点开会，增长12%")}
    assert marks == {"2026": False, "11": False, "26": False, "3": False, "一": False, "9": False, "12": True}


# ---------------------------------------------------------------- found by an independent review (each stays fixed)

@pytest.mark.parametrize("sentence, source, kept", [
    ("3 人死亡。", "three hundred people were killed", False),                       # "three hundred" is 300
    ("300 人死亡。", "three hundred people were killed", True),
    ("瓦尔多利亚、阿登和北岸共有 3 人死亡。", "Five people were killed in Valdoria", False),  # a list does not excuse a death toll
    ("Police arrested 3 suspects for theft and fraud.", "Police arrested five suspects.", False),  # "for" is not "or"
    ("英伟达营收增长 20%，AMD 营收增长 50%。", "Nvidia revenue rose 50%. AMD revenue rose 20%.", False),
    ("英伟达营收增长 50%，AMD 营收增长 20%。", "Nvidia revenue rose 50%. AMD revenue rose 20%.", True),
    ("Huang told analysts that Kelvara would buy the unit.", "Huang told analysts the unit is not for sale.", False),
    ("据称 Kelvara 将收购该部门，交易明年完成。", "The unit is not for sale.", False),     # 据称 names no outlet
    ("融资 400 亿美元。", "raised $40 billion at a $300 billion valuation", True),        # the funding-round sentence
    ("估值 3000 亿美元。", "raised $40 billion at a $300 billion valuation", True),
    ("营收和净利润分别增长 10% 和 20%。", "Revenue rose 10% and net profit rose 20%.", True),
    ("用户达 200 多万。", "more than 2 million users", True),
    ("营收 1000 多亿元。", "revenue of more than 100 billion yuan", True),
    ("估值 1.2 万亿美元。", "valued at $1.2tn", True),
    ("融资 3.5 亿美元。", "raised $350m", True),
    ("融资 30 亿元。", "raised RMB3 billion", True),
    ("降息 25 个基点。", "a 25-basis-point cut", True),
    ("经济增长放缓至 2%。", "economic growth fell to 2%", True),
    ("GDP 增速降至 2%。", "GDP growth slowed to 2%", True),
    ("Meta 发布 Llama-3.1-70B。", "Meta released Llama 3.1 70B", True),
    ("12 人死亡。", "12人在空袭中遇难", True),
    ("Bloomberg 报道称该交易已完成。", "The deal closed on Friday.", True),            # a media outlet is attribution
    ("GDP 增长 -0.5%。", "the economy grew 0.5%", False),                              # the sign is a direction
    ("GDP 萎缩 0.5%。", "growth of -0.5%", True),
    ("会议 21:30 开始。", "The meeting starts tonight.", True),
    ("道指下跌 500 点。", "The Dow fell 500 points.", True),
    ("The Dow fell 500 points.", "道指下跌500点", True),
    ("三分之一的用户。", "one-third of users", True),
    ("四分之三的用户。", "one-third of users", False),
    ("成本降到二十分之一。", "drilling becomes 20x cheaper", True),
    ("英伟达向中国出售 H20 芯片。", "Nvidia sells the H200 chip", False),               # letter + digits names are checked
    ("$NVDA 上涨。", "Nvidia shares rose", True),                                       # a ticker is not a name
])
def test_review_findings(sentence, source, kept):
    assert ok(sentence, source) is kept


def test_review_speaker_and_negated_quote():
    src = Material("Lumen president Mira Castell said everyone now uses Orca.")
    for fake in ("Wexford Castell, Lumen president", "Kelvara", "Mr. Wexford"):
        assert not speaker_supported(fake, src), fake
    q = Material('"We will raise prices next year and keep hiring engineers across Europe," she said.')
    assert quote_supported("（We will raise prices next year and keep hiring engineers across Europe）", q)
    assert not quote_supported("（We will not raise prices next year and keep hiring engineers across Europe）", q)
    assert not quote_supported("（We won't raise prices next year and keep hiring engineers across Europe）", q)


def test_review_many_repeats_stay_fast():
    import time
    src = Material(" ".join(["revenue rose 5% in the quarter while costs"] * 3000))
    t = time.process_time()  # the code's own time, so a busy machine can't fail it
    check_sentence("利润增长 5%。", src)
    assert time.process_time() - t < 2.0


# false alarms on the 2026-12-05 production edition, the first built with 0.3.0 (fictional names here)
@pytest.mark.parametrize("sentence, source, kept", [
    # a list marker ① before a name: NFKC turned "①Kestrel" into "1Kestrel"
    ("Kestrel 称训练算力较低。", "快讯丨①Kestrel称今年训练算力较低", True),
    # an exponent: 10²⁶ is 10^26, not 1026, and a name may follow it with no space
    ("Kestrel 称训练算力低于 10²⁶ FLOPs。", "①Kestrel称训练算力低于10²⁶FLOPs", True),
    ("Kestrel 称训练算力低于 10²⁶ FLOPs。", "training compute below 10^26 FLOPs, Kestrel said", True),
    ("Kestrel 称训练算力低于 10²⁶ FLOPs。", "training compute below 10^25 FLOPs, Kestrel said", False),
    # "one million" / "a billion" are numbers
    ("上下文窗口 100 万 token。", "It has a context window of one million tokens.", True),
    ("上下文窗口 200 万 token。", "It has a context window of one million tokens.", False),
    ("融资 10 亿美元。", "It raised a billion dollars.", True),
    ("100 人死亡。", "One hundred people were killed.", True),
    # a name glued to a number ("5GW") is still found; a form that starts with a digit is not found inside a number
    ("Orca 建设的项目容量为 5GW。", "容量达到5GW，由Orca建设", True),
    ("3M 营收增长。", "Revenue was 13M yuan.", False),
])
def test_production_false_alarms_2026_12_05(sentence, source, kept):
    assert ok(sentence, source) is kept


def test_one_alone_is_not_a_number():
    assert numbers("This is one of the best models", claim=False) == []
    assert [n.value for n in numbers("a million users")] == [1e6]


# ---------------------------------------------------------------- causes and attributions (fact fields)

CAUSE_SRC = ("Vexa Q3 results\nVexa Blog: Q3 results\nVexa revenue rose 34% to $6.1 billion on strong data-center demand. "
             "Orrin shares fell 5% after the report. Mira Castell said demand is strong. Orrin declined to comment.")


@pytest.mark.parametrize("sentence, kept", [
    ("Vexa 营收增长 34%，因为数据中心需求强劲。", True),     # the source states a cause for the same number
    ("Orrin 股价下跌 5%，原因是 Vexa 的财报导致市场担忧。", True),  # "after the report"
    ("Orrin shares fell 5% because of weak guidance.", True),  # a cause is stated; which one is for the semantic check
    ("Mira Castell 称需求强劲。", True),
    ("Vexa 称营收增长 34%。", True),                           # the source is Vexa's own blog
    ("Orrin 称需求疲软。", False),                              # Orrin is never quoted
])
def test_cause_and_attribution(sentence, kept):
    assert ok(sentence, CAUSE_SRC) is kept


def test_cause_needs_a_causal_source_sentence():
    src = "Vexa revenue rose 34% to $6.1 billion. The company also hired 200 engineers."
    assert not ok("Vexa 营收增长 34%，因为数据中心需求强劲。", src)
    assert ok("Vexa 营收增长 34%。", src)


def test_judgment_fields_skip_cause_and_attribution():
    from factpack.cards import grounded
    card = {"title_zh": "", "lede": "Orrin 称这会拖累行业。", "body": "Vexa 营收增长 34%，因为需求强劲。",
            "why": "这说明需求因为 AI 而扩张。", "context": "", "next": ""}
    out = grounded(card, "Vexa revenue rose 34% to $6.1 billion. Orrin was not mentioned otherwise.")
    assert out["why"] == "这说明需求因为 AI 而扩张。" and out["lede"] == "Orrin 称这会拖累行业。"
    assert out["body"] == "" and out["_drop_reasons"] == ["cause: 因为"]


@pytest.mark.parametrize("sentence, source", [
    ("Vexa is due to report results on Nov. 20.", "Vexa reports on November 20."),          # "due to" = scheduled
    ("Vexa 股价下跌 5%，因为投资者担忧需求。", "Vexa shares fell 5% as investors worried about demand."),
    ("Vexa shares fell 5% because of fears of weak demand.", "Vexa shares fell 5% on fears of weak demand."),
    ("Vexa 营收下降 5%，由于芯片供应不足。", "Vexa 营收下降 5%，原因是芯片供应不足。"),
    ("Vexa 营收下降 5%，因为芯片短缺。", "Vexa 营收下降 5%，因芯片短缺而减产。"),
    ("Vexa revenue fell 5% due to slowing ad growth.", "Vexa revenue fell 5%, citing slowing ad growth."),
    ("Vexa shares rose 5% because demand was strong.", "Vexa shares rose 5%. The gain came on strong demand."),
])
def test_review_cause_phrasings(sentence, source):
    assert ok(sentence, source)


ROUND_SRC = ("The Orrin index fell 7.57% on Tuesday, its worst day in two years.\n"
             "Kestrel reported revenue of $115.8 billion and cut 1,234 jobs.\n"
             "Shares of Vexa lost $952 billion in market value. The storm killed 62 people.")


@pytest.mark.parametrize("sentence, kept", [
    ("Orrin 指数暴跌逾 7%。", True),
    ("Orrin 指数暴跌 7% 以上。", True),
    ("Orrin 指数暴跌近 8%。", True),
    ("Orrin 指数暴跌约 7.6%。", True),
    ("The Orrin index fell more than 7%.", True),
    ("The Orrin index fell nearly 8%.", True),
    ("Kestrel 营收逾 1100 亿美元。", True),
    ("Kestrel 营收 1100 多亿美元。", True),
    ("Kestrel revenue topped $110 billion.", True),
    ("Kestrel 裁员 1200 余人。", True),
    ("Vexa 市值蒸发近 1 万亿美元。", True),
    ("风暴造成逾 60 人死亡。", True),
    ("Orrin 指数暴跌 7%。", False),           # no rounding word: the number itself is wrong
    ("Orrin 指数暴跌逾 6%。", False),         # true, but nobody rounds 7.57 to 6
    ("Orrin 指数暴跌逾 8%。", False),         # the wrong side
    ("Orrin 指数暴跌近 7%。", False),
    ("Orrin 指数暴跌约 7%。", False),
    ("Orrin 指数跌幅不超过 7%。", False),     # the opposite of 超过
    ("The Orrin index fell no more than 7%.", False),
    ("Orrin 指数上涨逾 7%。", False),         # everything else about it is still checked: direction…
    ("Kestrel 净利润逾 1100 亿美元。", False),  # …metric…
    ("Kestrel 营收逾 1100 亿欧元。", False),    # …currency…
    ("Kestrel 裁员逾 1200%。", False),         # …unit…
    ("Vexa 指数暴跌逾 7%。", False),           # …and whose number it is
    ("风暴造成近 70 人死亡。", False),         # 62 is not nearly 70
])
def test_rounded_numbers(sentence, kept):
    assert ok(sentence, ROUND_SRC) is kept


def test_rounded_number_on_the_cover():
    from factpack.grounding import Material, numbers_supported
    mat = Material("Orrin 指数暴跌 7.57%，触发熔断。")
    assert numbers_supported("债务担忧引爆抛售，Orrin 指数暴跌逾 7%", mat)
    assert not numbers_supported("债务担忧消退，Orrin 指数上涨逾 7%", mat)
    assert not numbers_supported("债务担忧引爆抛售，Orrin 指数暴跌逾 8%", mat)


@pytest.mark.parametrize("sentence, source, kept", [
    ("Orrin 在逾 20 个国家开店。", "Orrin now runs stores in 23 countries.", True),
    ("Orrin 在逾 20 个国家开店。", "Orrin opened stores abroad on November 23.", False),   # a day
    ("Orrin 在逾 20 个国家开店。", "Orrin 11 月 23 日起在海外开店。", False),
    ("Orrin 在逾 20 个国家开店。", "Orrin opened stores abroad and grew 23%.", False),     # a percentage
    ("Orrin 雇了逾 2000 人。", "Orrin hired 2,140 people.", True),
    ("Orrin 雇了逾 2000 人。", "Orrin hired people in 2026.", False),                     # a year
    ("Orrin 雇了逾 2000 人。", "Orrin hired people, a 2026 survey says.", False),
    ("Orrin will open stores around 2030.", "Orrin will open stores in 2027.", False),
])
def test_a_rounded_count_is_backed_by_a_count(sentence, source, kept):
    assert ok(sentence, source) is kept


@pytest.mark.parametrize("claim, source, ok", [
    ("The US Food and Drug Administration approved Orlistan.", "FDA approves Orlistan", True),
    ("The Revolutionary Guards said they struck an air base.", "IRGC says it struck an air base", True),
    ("The Food and Drug Administration warned of a new strain.", "The CDC warned of a new strain", False),
    ("The World Health Organization warned of a new strain.", "Doctors who saw it warned of a new strain", False),
    ("The Wall Street Journal also reports higher forecasts.", "WSJ World: Korea raises its forecasts", True),
    ("It bars CFTC-regulated markets such as Kestrel.", "The CFTC will bar markets such as Kestrel", True),
    ("It bars Vexa-regulated markets.", "The CFTC will bar such markets", False),
    ("Orrin released GPT-5-turbo.", "Orrin released GPT-5", False),
    ("The plant emits 2 tonnes of CO2e.", "The plant emits 2 tonnes of carbon dioxide equivalent", True),
])
def test_an_abbreviation_in_the_source_supports_the_full_name(claim, source, ok):
    assert (not check_names(claim, Material(source))) is ok


@pytest.mark.parametrize("claim, source, ok", [
    ("One patient has died and two other cases have been reported.",
     "One patient has died and two other cases of the virus, which can cause pneumonia, have been reported.", True),
    ("One patient has died and four other cases have been reported.",
     "One patient has died and two other cases of the virus, which can cause pneumonia, have been reported.", False),
    ("The fire killed two men and 10 women.", "The fire killed two men and 8 women, and 10 were injured.", False),
    ("国会连续 65 年通过该法案的纪录面临中断。", "The vote puts Congress' 65-year streak of passing the bill at risk.", True),
    ("国会连续 60 年通过该法案的纪录面临中断。", "The vote puts Congress' 65-year streak of passing the bill at risk.", False),
    ("本周发生 65 起中断。", "The vote puts Congress' 65-year streak of passing the bill at risk.", False),
])
def test_a_count_beside_a_death_is_not_a_death_toll(claim, source, ok):
    assert (not check_sentence(claim, Material(source))) is ok


@pytest.mark.parametrize("claim, source, ok", [
    ("Wexford said it bought the plant.", "Kestrel said it bought the plant", False),  # an English sentence starts with who did it
    ("Wexford Labs bought the plant.", "Kestrel bought the plant", False),
    ("Kestrel's plant was sold.", "The plant of Kestrel was sold", True),
    ("Officials said the plant was sold.", "The ministry said the plant was sold", True),
    ("Planned layoffs were called off.", "The company called off its layoffs", True),
])
def test_the_name_an_english_sentence_starts_with_is_checked(claim, source, ok):
    assert (not check_names(claim, Material(source))) is ok


def test_an_abbreviation_does_not_end_a_sentence():
    text = "Gov. Ada Vale picked Rep. J. Marlow for the U.S. Senate. The vote is on Jan. 5. She agreed."
    assert [x.strip() for x in SENT_SPLIT.split(text)] == [
        "Gov. Ada Vale picked Rep. J. Marlow for the U.S. Senate.", "The vote is on Jan. 5.", "She agreed."]
    got = evidence("Ada Vale picked J. Marlow for the Senate.", Material("It rained. Gov. Ada Vale said she had picked Rep. J. Marlow. It was cold."))
    assert got and got.text.startswith("Gov. Ada Vale said she had picked Rep. J. Marlow")
