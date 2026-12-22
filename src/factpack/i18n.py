"""Output language for the written brief: labels, dates and section names.

`output.language` in settings picks the language: Simplified Chinese (`zh`), which the maintainer's own edition runs, or
English (`en`). Section names come from `name` (zh) or `name_<lang>` in defaults/sections.yaml.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any


LABELS: dict[str, dict[str, str]] = {
    "zh": {
        "brief": "早报", "edition_file": "{day}-早报.md", "edition_preview": "{day}-早报.preview.md",
        "chat_head": "## 📰 早报 · {md} {wd} · 约 {{MIN}} 分钟", "one_minute": "⚡ 一分钟版",
        "quiet": "今日无重大进展：", "closing": "🧭 收尾", "take": "今日判断", "next": "接下来", "numbers": "今日数字",
        "label_sep": "　", "cont": "（续）", "tag": "（{tag}）", "src_paren": "（{src}）",
        "evolve": " · 🧬 +{s} 源 / +{p} 人物",
        "chat_foot": "-# {brand} · {ok}/{total} 源 · {fresh} 条候选 → {n} 条入选{evo} · ↪ 延续报道{attached}",
        "attached": " · 完整版见下方附件", "full_file": "📎 完整版 · {name}", "alert": "🛠️ FactPack 运维提醒",
        "test_msg": "✅ FactPack 测试消息：这个渠道已经接通。",
        "late_note": "⏰ 今天这份晚了 {dur}（{cause}），恢复后自动补发。",
        "low_balance": "DeepSeek 余额只剩 ¥{n}，快用完了，请尽快充值，否则早报会发不出去。",
        "model_down": "早报 {day} 暂时发不出去：{e}。修好之后会自动重试（已生成的部分不会重复）。",
        "overdue": "早报 {day} 还没发出去（{cause}）。恢复后会自动补发，不用手动处理。",
        "missed": "早报 {day} 今天没能发出（{cause}），{at} 后停止重试，明天照常。",
        "cause_network": "网络中断", "cause_offline": "电脑关机或休眠", "cause_gated": "大部分信息来源抓取失败",
        "cause_llm": "模型账户出了问题", "cause_delivery": "推送渠道发送失败", "cause_config": "配置有问题，运行 factpack doctor 可以查看",
        "cause_other": "运行出错",
        "dur_hm": "{h} 小时 {m} 分", "dur_m": "{m} 分钟",
        "md_title": "# 早报 · {date} {wd}", "md_sub": "约 {m} 分钟读完 · {counts}",
        "theme": "今日一句话", "ai_theme": "AI 一句话",
        "md_foot": "{brand} · {gen} · {ok}/{total} 个信源 · {fresh} 条新鲜候选 → {n} 条入选 · 模型 {prov}（{calls} 次调用）",
        "official": "官方发布", "agree": "{n} 家来源印证", "single": "单一信源", "community": "社区信源，待核实",
        "why": "为什么重要", "context": "背景", "breaking": "破坏性变更", "other_view": "不同说法",
        "evidence": "原文依据（{n} 句）",
        "followup_auto": "延续：此前已报道「{h}」",
        "followup_dated": "延续：{day} 已报道「{h}」",
        "followup_new": "延续：{day} 已报道「{h}」；新进展：{new}",
        "cut": " · ✂ 核验删去 {n} 句（数字在来源中找不到）", "cut_any": " · ✂ 核验删去 {n} 句（来源中找不到依据）",
        "quote": "> 「{q}」—— {speaker}", "chat_quote": "「{q}」— {speaker}",
        "none": "（无）", "wa_head": "*📰 早报 · {md} {wd}*", "wa_full": "_完整版（含全部原文链接）见下方附件_",
    },
    "en": {
        "brief": "Morning brief", "edition_file": "{day}-brief.md", "edition_preview": "{day}-brief.preview.md",
        "chat_head": "## 📰 Morning brief · {wd} {md} · {{MIN}} min read", "one_minute": "⚡ In one minute",
        "quiet": "Quiet today: ", "closing": "🧭 Wrap-up", "take": "Today's take", "next": "What's next",
        "numbers": "By the numbers", "label_sep": ": ", "cont": " (cont.)", "tag": " ({tag})", "src_paren": " ({src})",
        "evolve": " · 🧬 +{s} sources / +{p} people",
        "chat_foot": "-# {brand} · {ok}/{total} sources · {fresh} candidates → {n} selected{evo} · ↪ follow-up{attached}",
        "attached": " · full edition attached", "full_file": "📎 Full edition · {name}", "alert": "🛠️ FactPack ops alert",
        "test_msg": "✅ FactPack test message: this channel works.",
        "late_note": "⏰ {dur} late today ({cause}); sent automatically once things recovered.",
        "low_balance": "Only ¥{n} is left on the DeepSeek account. Top it up soon, or the brief will stop.",
        "model_down": "The brief for {day} can't be written yet: {e}. It retries by itself once that is fixed.",
        "overdue": "The brief for {day} isn't out yet ({cause}). It will go out automatically once things recover.",
        "missed": "The brief for {day} couldn't go out today ({cause}). Retries stopped at {at}; tomorrow runs as usual.",
        "cause_network": "network outage", "cause_offline": "the computer was off or asleep",
        "cause_gated": "most sources failed to load", "cause_llm": "a problem with the model account",
        "cause_delivery": "a delivery channel failed",
        "cause_config": "a configuration problem; run factpack doctor", "cause_other": "an error in the run",
        "dur_hm": "{h}h {m}m", "dur_m": "{m} min",
        "md_title": "# Morning brief · {wd}, {date}", "md_sub": "{m} min read · {counts}",
        "theme": "Today in one line", "ai_theme": "AI in one line",
        "md_foot": "{brand} · {gen} · {ok}/{total} sources · {fresh} fresh candidates → {n} selected · model {prov} ({calls} calls)",
        "official": "official release", "agree": "{n} sources agree", "single": "single source",
        "community": "community source, unverified",
        "why": "Why it matters", "context": "Context", "breaking": "Breaking change", "other_view": "Another view",
        "evidence": "Source evidence ({n} sentence{s})",
        "followup_auto": "Follow-up: reported earlier as “{h}”",
        "followup_dated": "Follow-up: reported on {day} as “{h}”",
        "followup_new": "Follow-up: reported on {day} as “{h}”; new: {new}",
        "cut": " · ✂ {n} sentence{s} cut: number not in any source",
        "cut_any": " · ✂ {n} sentence{s} cut: not supported by the sources",
        "quote": "> “{q}” — {speaker}", "chat_quote": "“{q}” — {speaker}",
        "none": "(none)", "wa_head": "*📰 Morning brief · {wd} {md}*", "wa_full": "_Full edition with every source link attached below_",
    },
}

WEEKDAYS = {"zh": ["周一", "周二", "周三", "周四", "周五", "周六", "周日"],
            "en": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]}
WEEKDAYS_LONG = {"zh": WEEKDAYS["zh"], "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]}
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def lang_of(settings: Any) -> str:
    raw = getattr(settings, "raw", settings) or {}
    lang = str((raw.get("output") or {}).get("language") or "zh").lower()
    return lang if lang in LABELS else "zh"


def t(lang: str, key: str, **kw: Any) -> str:
    text = LABELS.get(lang, LABELS["zh"]).get(key) or LABELS["zh"][key]
    return text.format(**{"s": "" if kw.get("n") == 1 else "s", **kw}) if kw else text


def weekday(lang: str, day: str, long: bool = False) -> str:
    d = datetime.strptime(day, "%Y-%m-%d")
    return (WEEKDAYS_LONG if long else WEEKDAYS).get(lang, WEEKDAYS["zh"])[d.weekday()]


def month_day(lang: str, day: str) -> str:
    """'11-26' in Chinese, 'Nov 26' in English."""
    if lang == "en":
        d = datetime.strptime(day, "%Y-%m-%d")
        return f"{MONTHS[d.month - 1]} {d.day}"
    return day[5:]


def name(lang: str, obj: dict[str, Any]) -> str:
    """A section, group or sub-section name in the output language (falls back to `name`)."""
    return str(obj.get(f"name_{lang}") or obj.get("name") or "")
