"""Markdown rendering of eval results (the JSON is the source of truth; this is for people)."""
from __future__ import annotations

from typing import Any


def _pct(x: float | None) -> str:
    return "—" if x is None else f"{x * 100:.1f}%"


def _num(x: Any) -> str:
    if x is None:
        return "—"
    if isinstance(x, float):
        return f"{x:,.2f}".rstrip("0").rstrip(".")
    return f"{x:,}" if isinstance(x, int) else str(x)


METRIC_ROWS = [
    ("days", "天数", _num), ("cards_per_day", "每天卡片数", _num), ("late_days", "晚于 09:00 的天数", _num),
    ("single_source_share", "单一信源卡片占比", _pct), ("mean_domains", "平均独立域名数", _num),
    ("low_confidence_share", "低置信度（L）占比", _pct),
    ("dropped_sentences_per_100_cards", "数字核验删句 / 100 卡", _num),
    ("cards_with_dropped_facts_share", "被删过句的卡片占比", _pct),
    ("repeats_unlabelled_per_day", "未标延续的跨天重发 / 天", _num),
    ("repeats_labelled_followup_per_day", "标了延续的跨天重发 / 天", _num),
    ("within_day_dup_pairs_per_day", "同日重复对 / 天", _num),
    ("distinct_lead_sources_per_day", "头条信源数 / 天", _num), ("lead_source_hhi", "信源集中度 HHI", _num),
    ("google_news_links", "残留 Google News 链接", _num),
    ("ai_subsections_covered_per_day", "覆盖的 AI 子栏目 / 天", _num), ("ai_quota_fill", "AI 配额填充率", _pct),
    ("age_h_median", "新闻年龄中位数（h）", _num), ("style_violations_per_card", "写作规则违例 / 卡", _num),
    ("tldr_complete_share", "一分钟版满 5 条的天数占比", _pct),
    ("prompt_tokens_per_day", "输入 token / 天", _num), ("completion_tokens_per_day", "输出 token / 天", _num),
    ("runtime_s_per_day", "运行时长（s）/ 天", _num), ("source_success", "信源成功率", _pct),
    ("llm_failed_calls", "LLM 失败调用", _num), ("editor_fallback_days", "总编兜底天数", _num),
]


def metrics_md(summary: dict[str, Any], compare: dict[str, Any] | None = None, names: tuple[str, str] = ("A", "B")) -> str:
    head = "| 指标 | 值 |" if not compare else f"| 指标 | {names[0]} | {names[1]} |"
    rows = [head, "|---|---|---|" if compare else "|---|---|"]
    for key, name, fmt in METRIC_ROWS:
        if key not in summary:
            continue
        rows.append(f"| {name} | {fmt(summary[key])} |" + (f" {fmt(compare.get(key))} |" if compare else ""))
    sv = summary.get("style_violations") or {}
    if sv:
        rows += ["", "写作规则违例明细：" + "，".join(f"{k} {v}" for k, v in sv.items())]
    return "\n".join(rows)


def recall_md(s: dict[str, Any]) -> str:
    out = [f"判定方式：{s.get('source')}；标注日：{', '.join(s.get('labels_days', []))}", "",
           "| 层级 | 事件数 | 当天召回 | 含边界日 | 边界命中 |", "|---|---|---|---|---|"]
    for t, name in (("must", "必收（must）"), ("should", "应收（should）")):
        r = s.get(t) or {}
        out.append(f"| {name} | {r.get('n')} | {_pct(r.get('recall'))} | {_pct(r.get('recall_incl_boundary'))} | {r.get('boundary_hits')} |")
    for t in ("must", "should"):
        bs = s.get(f"{t}_by_section") or {}
        if bs:
            out += ["", f"{t} 分版块：" + "；".join(f"{k} {_pct(v['recall'])}（{v['n']}）" for k, v in bs.items())]
    if s.get("keyword_vs_adjudicated_agreement") is not None:
        out += ["", f"关键词匹配与人工/模型判定一致率：{_pct(s['keyword_vs_adjudicated_agreement'])}"]
    if s.get("misses"):
        out += ["", "漏报："] + [f"- {m['day']} [{m['tier']}/{m['section']}] {m['summary_zh']}" for m in s["misses"]]
    return "\n".join(out)


def claims_md(s: dict[str, Any]) -> str:
    f = s.get("fact_sentences") or {}
    out = [f"抽样 {s.get('cards')} 张卡、{s.get('sentences_judged')} 句；其中 {s.get('cards_without_source_text')} 张拿不到来源正文（付费墙/失效），不计入比率。", "",
           "| 范围 | 句数 | 支持 | 部分 | 无依据 | 矛盾 | 无依据+矛盾 | 未完全支持 |", "|---|---|---|---|---|---|---|---|"]

    def row(name: str, d: dict[str, Any]) -> str:
        return (f"| {name} | {d.get('n')} | {d.get('supported')} | {d.get('partial')} | {d.get('unsupported')} | "
                f"{d.get('contradicted')} | {_pct(d.get('unsupported_rate'))} | {_pct(d.get('not_fully_supported_rate'))} |")

    out.append(row("全部事实句", f))
    for k, v in (s.get("by_field") or {}).items():
        out.append(row(f"字段 {k}", v))
    for k, v in (s.get("by_section") or {}).items():
        out.append(row(f"版块 {k}", v))
    out += ["", f"含无依据/矛盾事实句的卡片占比：{_pct(s.get('cards_with_unsupported_fact_share'))}；"
                f"判断句里夹带的无依据事实：{s.get('judgment_sentences_with_bad_facts')} 句"]
    if s.get("examples"):
        out += ["", "例句："] + [f"- {e['day']} {e['card_id']} [{e['field']}/{e['label']}] {e['text']} —— {e['note']}"
                                for e in s["examples"][:12]]
    return "\n".join(out)


def pairwise_md(s: dict[str, Any]) -> str:
    return "\n".join([
        f"比较 {s.get('comparisons')} 次（缺 {s.get('missing')}）；B 胜率（不含平局）{_pct(s.get('b_win_rate'))}；"
        f"B 得分（平局记 0.5）{_pct(s.get('b_score'))}；两种顺序结论一致的天数 {s.get('order_consistent_days')}",
        "", "| 维度 | A | B |", "|---|---|---|",
        *[f"| {d} | {_num(s['rubric_mean']['A'].get(d))} | {_num(s['rubric_mean']['B'].get(d))} |"
          for d in s.get("rubric_mean", {}).get("A", {})],
    ])
