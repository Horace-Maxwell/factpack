"""The optional semantic re-check: what it sends, what it cuts, and that a failure changes nothing."""
from factpack import config
from factpack.grounding import Material, evidence
from factpack.verify import collect, risky, verify_cards

SRC = ("Vexa Q3 results\nVexa said it has not yet launched the Orca chip and plans to ship it next year. "
       "Revenue rose 34% to $6.1 billion.")


class FakeLLM:
    def __init__(self, answer=None, fail=False):
        self.answer, self.fail, self.prompts = answer, fail, []

    def json(self, role, system, user, max_tokens=4000):
        self.prompts.append((role, user))
        if self.fail:
            raise RuntimeError("down")
        return self.answer(user) if callable(self.answer) else self.answer


def settings(mode="llm"):
    s = config.load()
    s.raw["verify"] = {"mode": mode, "max_sentences": 50, "batch": 20}
    return s


def cards():
    return {"c1": {"title_zh": "Vexa 营收增长 34%", "body": "Vexa 已推出 Orca 芯片。营收增长 34% 至 61 亿美元。",
                   "context": "", "next": "", "_evidence": []}}


def test_only_risky_sentences_are_sent():
    mat = Material(SRC)
    assert risky("Vexa 已推出 Orca 芯片。", mat)            # done vs planned: the rules cannot judge it
    assert not risky("营收增长 34% 至 61 亿美元。", mat)      # anchored by its number, nothing the rules miss
    items = collect(cards(), {"c1": mat}, 50)
    assert [i.sentence for i in items] == ["Vexa 已推出 Orca 芯片。"] and "Orca" in items[0].excerpt


def test_contradicted_sentence_is_cut_and_supported_gets_a_quote():
    def answer(user):
        import json as js
        rows = [x for line in user.splitlines() if line.startswith("{\"card\"") for x in js.loads(line)["sentences"]]
        out = []
        for r in rows:
            if "已推出" in r["sentence"]:
                out.append({"id": r["id"], "verdict": "contradicted", "quote": "has not yet launched the Orca chip"})
            else:
                out.append({"id": r["id"], "verdict": "supported", "quote": "Revenue rose 34% to $6.1 billion"})
        return {"results": out}
    cs = cards()
    cs["c1"]["body"] = "Vexa 已推出 Orca 芯片。Vexa 称营收增长 34% 至 61 亿美元。"
    counts = verify_cards(settings(), FakeLLM(answer), cs, {"c1": Material(SRC)}, "sys")
    assert counts["cut"] == 1 and "已推出" not in cs["c1"]["body"]
    assert cs["c1"]["_drop_reasons"] == ["meaning: contradicted"]
    assert counts["confirmed"] >= 1
    assert any(e["source"].startswith("Revenue rose 34%") for e in cs["c1"]["_evidence"])


def test_supported_without_a_real_quote_proves_nothing():
    cs = cards()
    cs["c1"]["body"] = "Vexa 计划明年推出 Orca 芯片。"
    ans = lambda user: {"results": [{"id": "v0", "verdict": "supported", "quote": "a sentence that is not in the source"}]}
    counts = verify_cards(settings(), FakeLLM(ans), cs, {"c1": Material(SRC)}, "sys")
    assert counts["bad_quote"] == 1 and cs["c1"]["body"] == "Vexa 计划明年推出 Orca 芯片。"


def test_off_by_default_and_failures_change_nothing():
    cs = cards()
    llm = FakeLLM({"results": []})
    assert verify_cards(settings("off"), llm, cs, {"c1": Material(SRC)}, "sys") == {} and llm.prompts == []
    cs2 = cards()
    counts = verify_cards(settings(), FakeLLM(fail=True), cs2, {"c1": Material(SRC)}, "sys")
    assert cs2["c1"]["body"] == cards()["c1"]["body"] and counts["cut"] == 0


def test_evidence_needs_the_same_number():
    mat = Material("Wren-Web 2 refuses 95.5% of harmful requests. It is open source.")
    assert evidence("Wren-Web 2 完成 46% 的复杂浏览任务。", mat) is None
    assert evidence("Wren-Web 2 拒绝 95.5% 的有害请求。", mat).text.startswith("Wren-Web 2 refuses 95.5%")


# ---------------------------------------------------------------- found by an independent review (each stays fixed)

def test_new_counters_do_not_crash_the_stats():
    from factpack.llm import LLMStats
    st = LLMStats()
    st.add(verify_checked=3, verify_cut=1)
    assert st.as_dict()["verify_cut"] == 1


def test_null_results_and_foreign_ids_change_nothing():
    cs = cards()
    cs["c1"]["body"] = "Vexa 已推出 Orca 芯片。"
    assert verify_cards(settings(), FakeLLM({"results": None}), cs, {"c1": Material(SRC)}, "sys")["cut"] == 0
    assert verify_cards(settings(), FakeLLM(["not", "a", "dict"]), cs, {"c1": Material(SRC)}, "sys")["cut"] == 0
    # an answer for an id outside this batch is ignored
    s = settings()
    s.raw["verify"]["batch"] = 1
    cs2 = cards()
    cs2["c1"]["body"] = "Vexa 已推出 Orca 芯片。Vexa 计划明年推出 Orca。"
    always_v0 = lambda user: {"results": [{"id": "v0", "verdict": "contradicted", "quote": ""}]}
    counts = verify_cards(s, FakeLLM(always_v0), cs2, {"c1": Material(SRC)}, "sys")
    assert counts["cut"] == 1 and "计划明年推出" in cs2["c1"]["body"]


def test_a_repeated_sentence_is_cut_once():
    from factpack.verify import Item, apply
    cs = cards()
    cs["c1"]["body"] = "Vexa 已推出 Orca 芯片。Vexa 已推出 Orca 芯片。"
    items = [Item("c1", "body", "Vexa 已推出 Orca 芯片。", "", "v0", 0), Item("c1", "body", "Vexa 已推出 Orca 芯片。", "", "v1", 1)]
    apply({"v1": {"verdict": "unsupported"}}, items, cs, {"c1": Material(SRC)})
    assert cs["c1"]["body"] == "Vexa 已推出 Orca 芯片。"


def test_receipt_is_the_sources_own_text_and_long_enough():
    from factpack.verify import source_span
    mat = Material("The company said: Revenue rose 34% to $6.1 billion, a record.")
    assert source_span("revenue rose 34% to $6.1 billion", mat) == "Revenue rose 34% to $6.1 billion"
    assert source_span("the company", mat) == ""                 # too short to prove anything
    assert source_span("revenue fell 34% to $6.1 billion", mat) == ""


def test_title_cut_by_meaning_falls_back_to_the_headline():
    from types import SimpleNamespace
    from factpack.render import _title
    lead = SimpleNamespace(title="Vexa Q3 results", summary="")
    c = SimpleNamespace(lead=lead, title_zh="Vexa 已推出 Orca 芯片")
    assert _title({"title_zh": "", "_title_cut_by_meaning": True}, c) == "Vexa Q3 results"


def test_evidence_markdown_is_plain():
    from factpack.render import _md_plain
    assert _md_plain("1. second ~$5 to ~$10 \\\\") == "1\\. second  $5 to  $10"
