"""Deterministic grounding: does a model-written sentence say only what its source material says?

No model is involved. Each check is a rule that can be read and tested:

- Numbers are compared by value with their scale word (12 亿 = 1.2 billion = $1.2bn), and must also agree on what kind
  of number they are (48% is not 48; 2 个百分点 is not 2%; 3 倍 is not 3) and on the currency when both sides name one
  ($1.2bn is not ¥1.2bn). Small counts are checked when they count something ("3 killed", "5 家公司"). Chinese
  numerals (十二亿, 三成, 两倍) and English number words ("three", "tripled") are read too.
- A number that exists in the source must also be about the same thing: if the sentence ties it to a metric (revenue,
  profit, users…), a direction (rose/fell) or a company, the place in the source where that number appears must not
  tie it to a different one. Where the source says nothing either way, the number passes.
- Names written in Latin script (companies, products, people) and well-known names written in Chinese must appear in
  the source.
- Quotes must appear in the source word for word (one small slip allowed per twelve words; "…" may join pieces), and a
  named speaker must appear in the source.

What it cannot see: a claim with no number, name or quote in it, a cause turned around, or a fact the source never
mentions that happens to use a number the source does mention elsewhere in an unrelated sense. Those still need a
reader or a model-based check.
"""
from __future__ import annotations

import re
import unicodedata
from bisect import bisect_left, bisect_right
from dataclasses import dataclass, field, replace
from difflib import SequenceMatcher
from functools import cached_property, lru_cache

from .config import DEFAULTS_DIR

# ------------------------------------------------------------------ text helpers

# a full stop after these ends no sentence: "Gov. Abbott", "Ms. Vale", "J. Marlow", "the U.S. Senate", "Kestrel Inc. said"
_NOT_END = "".join(rf"(?<!\b{w}\.)" for w in """Mr Mrs Ms Dr Prof Sen Sens Rep Reps Gov Gen Lt Col Capt Sgt Maj St Jr Sr Rev Hon
    vs No Inc Corp Ltd Co Jan Feb Mar Apr Jun Jul Aug Sept Sep Oct Nov Dec [A-Z]""".split())
SENT_SPLIT = re.compile(rf"(?<=[。！？；])|(?<=[.!?]){_NOT_END}(?=\s+[A-Z0-9“\"(\[])")
# clause boundaries inside a sentence: Chinese commas, semicolons, an English ", " (not 6,100) and contrast words
_CLAUSE_SPLIT = re.compile(r"[。！？!?\n，；;：:、]|\.\s|(?<!\d),|,(?!\d{3})|\s(?:while|whereas|but|compared with|versus|vs\.?)\s|而|但|相比")


_CODE_BEFORE_DIGIT = re.compile(r"\b(USD|RMB|EUR|GBP|JPY|CNY|HKD|INR|KRW)(?=\d)")
# list markers \u2460\u2013\u2473, \u2474, \u2488, \u2776, \u2780, \u278a, \u3251, \u32b1: NFKC would turn "\u2460Anthropic" into "1Anthropic", a number glued to a name
_ENCLOSED_NUM = re.compile(r"[\u2460-\u249b\u24ea-\u24ff\u2776-\u2793\u3251-\u325f\u32b1-\u32bf]")
# an exponent: "10\u00b2\u2076" means 10^26, not 1026
_SUPERSCRIPT = str.maketrans("\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079\u207b", "0123456789-")
_EXPONENT = re.compile(r"(?<=\d)[\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079\u207b]+")


def norm(text: str | None) -> str:
    out = _ENCLOSED_NUM.sub(" ", text or "")
    out = _EXPONENT.sub(lambda m: "^" + m.group(0).translate(_SUPERSCRIPT), out)
    out = unicodedata.normalize("NFKC", out).replace("\u2019", "'").replace("\u2018", "'")
    return _CODE_BEFORE_DIGIT.sub(r"\1 ", out)  # "RMB3 billion" reads like "RMB 3 billion"


@lru_cache(maxsize=256)
def _bounds(text: str, rx: re.Pattern[str]) -> tuple[list[int], list[int]]:
    found = [(m.start(), m.end()) for m in rx.finditer(text)]
    return [a for a, _ in found], [b for _, b in found]


def _clause(text: str, pos: int, rx: re.Pattern[str] | None = None) -> tuple[int, int]:
    """(start, end) of the clause around `pos` (separators found once per text)."""
    starts, ends = _bounds(text, rx or _CLAUSE_SPLIT)
    i = bisect_right(ends, pos)
    j = bisect_left(starts, pos)
    return (ends[i - 1] if i else 0), (starts[j] if j < len(starts) else len(text))


# ------------------------------------------------------------------ numbers

SCALE = {"万亿": 1e12, "千亿": 1e11, "亿": 1e8, "千万": 1e7, "百万": 1e6, "万": 1e4, "千": 1e3,
         "trillion": 1e12, "billion": 1e9, "bn": 1e9, "million": 1e6, "mn": 1e6, "thousand": 1e3, "B": 1e9, "M": 1e6,
         "K": 1e3, "k": 1e3, "b": 1e9, "m": 1e6, "tn": 1e12, "bln": 1e9, "mln": 1e6}
# "1.5 billion", "70-billion-parameter", "12 亿", "$3B": the scale word may follow a space or a hyphen
NUM_RE = re.compile(r"(?<![A-Za-z0-9.])(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?"
                    r"(?:\s*(?:多|余|来)?\s*-?\s*(万亿|千亿|千万|百万|亿|万|千|(?i:trillion|billion|million|thousand|bn|mn|tn|"
                    r"bln|mln)(?![A-Za-z])|[BMKk](?![A-Za-z0-9]))|(b|m)(?![A-Za-z0-9]))?")
# in source text a model size right after a letter counts too ("35B-A3B" states 3B); ids like "c0042" do not
_SIZE_AFTER_LETTER = re.compile(r"(?<=[A-Za-z])(\d+(?:\.\d+)?)([BMK])(?![A-Za-z0-9])")
_KIND_AFTER = [
    ("pct", re.compile(r"[\s-]?(?:%|percent\b|per\s?cent\b|pct\b)", re.I)),
    ("pp", re.compile(r"[\s-]?(?:个?百分点|percentage[-\s]points?\b|ppts?\b|pp\b)", re.I)),
    ("bp", re.compile(r"[\s-]?(?:个?基点|basis[-\s]points?\b|bps?\b)", re.I)),
    ("pts", re.compile(r"[\s-]?(?:points?\b|pts\b)", re.I)),  # "500 points" (an index) or percentage points
    ("times", re.compile(r"[\s-]?(?:倍|x\b|×|times\b|-?fold\b)", re.I)),
    ("tenths", re.compile(r"成(?![为立功本员交就果熟长都年人])")),
]
_CUR_AFTER = re.compile(r"\s?(美元|美金|港元|港币|日元|欧元|英镑|韩元|卢布|卢比|新台币|台币|澳元|加元|瑞郎|人民币|元|"
                        r"(?i:US\s?dollars?|dollars?|USD|euros?|EUR|GBP|yen|JPY|yuan|renminbi|RMB|CNY|HKD|rupees?|INR|KRW)\b)")
_CUR_BEFORE = re.compile(r"(US\$|A\$|C\$|HK\$|NT\$|S\$|\$|€|£|¥|₹|₩|(?:USD|EUR|GBP|JPY|CNY|RMB|HKD|INR|KRW)\s?)\s?$")
_CUR_CODE = {"美元": "USD", "美金": "USD", "us$": "USD", "$": "USD", "usd": "USD", "dollar": "USD", "dollars": "USD",
             "us dollar": "USD", "us dollars": "USD", "usdollar": "USD", "usdollars": "USD",
             "港元": "HKD", "港币": "HKD", "hk$": "HKD", "hkd": "HKD", "日元": "JPY", "yen": "JPY", "jpy": "JPY",
             "欧元": "EUR", "€": "EUR", "eur": "EUR", "euro": "EUR", "euros": "EUR", "英镑": "GBP", "£": "GBP",
             "gbp": "GBP", "韩元": "KRW", "₩": "KRW", "krw": "KRW", "卢布": "RUB", "卢比": "INR", "₹": "INR", "inr": "INR",
             "rupee": "INR", "rupees": "INR", "新台币": "TWD", "台币": "TWD", "nt$": "TWD", "澳元": "AUD", "a$": "AUD",
             "加元": "CAD", "c$": "CAD", "瑞郎": "CHF", "s$": "SGD", "人民币": "CNY", "元": "CNY", "yuan": "CNY",
             "renminbi": "CNY", "rmb": "CNY", "cny": "CNY", "¥": "YEN"}
_DATE_PART = re.compile(r"\s*(年|月|日|号)")
_TIME_AFTER = re.compile(r"\s*(?:点|时(?!间)|:\d\d|(?i:a\.?m\.?|p\.?m\.?)\b)")
# a Chinese count: number + measure word ("3 家", "5 名", "2 艘"); 年/月/日 are left to the date rule
_MEASURE = re.compile(r"\s?(?:多|余|来)?(?:个月|个|季度|小时|分钟|周|天|人|名|位|家|起|次|例|项|款|条|艘|架|辆|枚|座|所|只|头|台|"
                      r"部|篇|份|场|届|轮|批|层|栋|套|种|类|国(?!集团)|省|州|城|支|队|股|笔|件|张|本|首|道|处|片|吨|岁)")
_NOUN_AFTER = re.compile(r"\s+([a-z][a-z-]+)")
_NOT_NOUN = {"of", "to", "and", "or", "in", "on", "at", "for", "by", "the", "a", "an", "is", "are", "was", "were", "be",
             "has", "have", "had", "will", "would", "can", "may", "per", "vs", "than", "from", "with", "as", "that",
             "this", "it", "its", "into", "out", "up", "down", "off", "over", "under", "after", "before", "more",
             "less", "about", "nearly", "almost", "am", "pm", "if", "so", "when", "while", "since", "until"}
_ORDINAL_BEFORE = re.compile(r"(?:第|No\.\s?|#|(?i:top|version|v|gen|series|phase|level|tier|step|chapter|part)\s?)$")

_WORD_NUM = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
             "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
             "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60,
             "seventy": 70, "eighty": 80, "ninety": 90, "hundred": 100, "a hundred": 100, "a dozen": 12, "dozen": 12}
_ORD_NUM = {"second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9,
            "tenth": 10, "half": 0.5, "both": 2, "pair": 2}
_TIMES_WORD = {"twice": 2, "doubled": 2, "doubles": 2, "double": 2, "doubling": 2, "tripled": 3, "triples": 3, "triple": 3,
               "tripling": 3, "quadrupled": 4, "quadruples": 4, "quadruple": 4, "halved": 0.5, "翻倍": 2, "翻番": 2,
               "翻一番": 2, "翻了一番": 2, "翻两番": 4, "翻了两番": 4}
_WORD_RE = re.compile(r"(?<![A-Za-z-])((?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:-(?:one|two|three|four|"
                      r"five|six|seven|eight|nine))?|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|"
                      r"fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|a hundred|hundred|a dozen|"
                      r"(?:one|a|an)(?=\s+(?:hundred|thousand|million|billion|trillion)\b))"  # "one million", "a billion"
                      r"(?:\s+(hundred))?(?:\s+(thousand|million|billion|trillion))?(?![A-Za-z])", re.I)
_ONES = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9}
_ZH_DIGIT = {"零": 0, "〇": 0, "一": 1, "二": 2, "两": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
_ZH_RE = re.compile(r"(百分之)?([零〇一二两三四五六七八九十百千万亿]+)")
_ZH_VAGUE_BEFORE = re.compile(r"[第数几上成近]$")
_ZH_NAMES = ("三星", "五角大楼", "一带一路", "两会", "两岸", "二战", "一战", "双十一", "三体", "三峡", "十一假期", "千方百计",
             "万无一失", "一举两得", "四面八方", "五花八门", "七上八下", "三心二意", "九九")


@dataclass(frozen=True)
class Num:
    tok: str              # digits as written, normalized ("1.5", "2000"); words become digits
    value: float          # with the scale applied (1.5 亿 → 1.5e8); 成 is turned into a percent
    scaled: bool          # a scale word was present: compare with 1% tolerance
    kind: str             # "" | "pct" | "pp" | "times"
    cur: str              # "" or a currency code; "YEN" for a bare ¥ (yen or yuan)
    start: int
    end: int
    checked: bool = True  # False for numbers a sentence may carry without the source (dates, lone ranks…)
    neg: bool = False     # written with a minus sign: compared by size, and counts as "down"
    hedge: str = ""      # in a claim: "over" (逾 7%), "nearly" (近 8%), "about" (约 7.6%): see _rounds
    step: float = 0.0    # the value of one unit in its last written place: 1 for 7, 0.1 for 7.5, 1e10 for 1100 亿


def _zh_value(s: str) -> float | None:
    if not s or not any(ch in _ZH_DIGIT or ch == "十" for ch in s):
        return None
    if "亿" in s:
        left, _, right = s.partition("亿")
        lv = _zh_value(left) if left else 1.0
        return None if lv is None else lv * 1e8 + (_zh_value(right) or 0)
    if "万" in s:
        left, _, right = s.partition("万")
        lv = _zh_value(left) if left else 1.0
        return None if lv is None else lv * 1e4 + (_zh_value(right) or 0)
    total, num = 0.0, 0.0
    for ch in s:
        if ch in _ZH_DIGIT:
            num = _ZH_DIGIT[ch]
        elif ch in "十百千":
            unit = {"十": 10, "百": 100, "千": 1000}[ch]
            total += (num or (1 if ch == "十" else 0)) * unit
            num = 0
        else:
            return None
    return total + num


def _kind(text: str, end: int) -> tuple[str, int]:
    rest = text[end:end + 24]
    for kind, rx in _KIND_AFTER:
        m = rx.match(rest)
        if m:
            return kind, end + m.end()
    return "", end


def _currency(text: str, start: int, end: int) -> str:
    m = _CUR_AFTER.match(text[end:end + 16])
    if m:
        return _CUR_CODE.get(re.sub(r"\s+", " ", m.group(1).lower()), "")
    b = _CUR_BEFORE.search(text[max(0, start - 5):start])
    if b:
        return _CUR_CODE.get(b.group(1).strip().lower(), "")
    return ""


# "over 7%" and "nearly 8%" are both true of 7.57%. 不超过 and "no more than" say the opposite; 高于 / above usually
# compare with a target the source has to name itself, so they are not rounding words; 近 48 小时 is "the past 48 hours".
_MONEY_SIGN = r"\s?(?:US\$|A\$|C\$|HK\$|NT\$|S\$|\$|€|£|¥|₹|₩|(?:USD|EUR|GBP|JPY|CNY|RMB|HKD)\s?)?\s?$"
_HEDGE_BEFORE = {
    "over": re.compile(r"(?:(?<![不未没])(?:逾|超过|超|突破|至少)|(?<!no )(?<!not )\b(?:more than|over|at least|exceed(?:s|ed|ing)?|"
                       r"topp(?:ed|ing)|surpass(?:ed|es|ing)?|upwards of|north of))" + _MONEY_SIGN, re.I),
    "nearly": re.compile(r"(?:(?<![最附临靠])(?:将近|接近|近|不到|不足)|\b(?:nearly|almost|close to|just under|just shy of|"
                         r"approaching|less than))" + _MONEY_SIGN, re.I),
    "about": re.compile(r"(?:(?<![纽预条合签节制])约|大概|\b(?:about|around|roughly|approximately)|~)" + _MONEY_SIGN, re.I),
}
_HEDGE_AFTER = {"over": re.compile(r"\s?(?:多|余|以上)"), "about": re.compile(r"\s?(?:左右|上下)")}
_SPAN = re.compile(r"\s?(?:个?月|年|周|天|日|小时|分钟|季度|(?:hours?|days?|weeks?|months?|years?)\b)")


def _hedge(text: str, n: Num) -> str:
    before, after = text[max(0, n.start - 18):n.start], text[n.end:n.end + 8]
    if not (n.kind or n.cur or n.scaled) and _is_date(text, n):
        return ""  # "around 2030" is a year
    for kind, rx in _HEDGE_BEFORE.items():
        if rx.search(before):
            return "" if kind == "nearly" and _SPAN.match(after) else kind
    if re.search(r"[多余]", text[n.start:n.end]):  # 1200 多亿
        return "over"
    return next((kind for kind, rx in _HEDGE_AFTER.items() if rx.match(after)), "")


def _step(n: Num) -> float:
    """What one more in the last written place is worth: 1 for 7, 0.1 for 7.5, 100 for 1200, 1e10 for 1100 亿."""
    tok = n.tok if _is_float(n.tok) else f"{n.value:.0f}"
    if not float(tok):
        return 0.0
    zeros = len(tok) - len(tok.rstrip("0"))
    unit = 10.0 ** -len(tok.partition(".")[2]) if "." in tok else 10.0 ** zeros
    return unit * abs(n.value) / float(tok)


def _finish(text: str, tok: str, value: float, scaled: bool, start: int, end: int) -> tuple[Num, int]:
    kind, after = _kind(text, end)
    if kind == "bp":
        kind, value = "pp", value / 100
    elif kind == "tenths":
        kind, value = "pct", value * 10
    return Num(tok, value, scaled, kind, _currency(text, start, end), start, after), after


def numbers(text: str, claim: bool = True) -> list[Num]:
    """Every number in `text`. With claim=True, numbers a sentence may use without the source are marked
    checked=False: date parts (2026年, 11月, 26日), clock times, ordinals (第3, No. 2), and single digits that do not
    count anything (a lone "1", "Gemini 3" at the end of a clause)."""
    text = norm(text)
    out: list[Num] = []
    taken: list[tuple[int, int]] = []
    for m in _FRACTION.finditer(text):
        num, den = _frac_part(m.group(1)), _frac_part(m.group(2))
        if num and den:
            out.append(Num(m.group(0), den / num, False, "frac", "", m.start(), m.end()))  # 三分之一: 1 of 3
            taken.append((m.start(), m.end()))
    for m in _FRACTION_EN.finditer(text):
        num = {"a": 1, "one": 1, "two": 2, "three": 3}[m.group(1).lower()]
        den = {"half": 2, "third": 3, "thirds": 3, "quarter": 4, "quarters": 4, "fifth": 5, "fifths": 5}[m.group(2).lower()]
        out.append(Num(m.group(0), num / den, False, "frac", "", m.start(), m.end()))
    powers = []
    for m in _POWER.finditer(text):  # 10^26 (norm turns 10²⁶ into this): one number, not 10 and 26
        out.append(_finish(text, m.group(0), float(m.group(1)) ** int(m.group(2)), True, m.start(), m.end())[0])
        powers.append((m.start(), m.end()))
    for m in NUM_RE.finditer(text):
        if any(s <= m.start() < e for s, e in powers):
            continue
        whole, frac, unit = m.group(1).replace(",", ""), m.group(2), m.group(3) or m.group(4)
        if unit == "m" and not _CUR_BEFORE.search(text[max(0, m.start() - 5):m.start()]):
            unit = None  # "5m" is a million only after a currency sign ("$350m"); otherwise it may be metres
        tok = whole + (f".{frac}" if frac else "")
        scale = SCALE.get(unit, SCALE.get((unit or "").lower(), 1.0)) if unit else 1.0
        n, _ = _finish(text, tok, float(tok) * scale, bool(unit), m.start(), m.end())
        if text[max(0, m.start() - 1):m.start()] in ("-", "\u2212") and not re.search(r"[\w.]", text[max(0, m.start() - 2):m.start() - 1]):
            n = replace(n, neg=True)
        if claim:
            n = replace(n, checked=_worth_checking(text, n, unit))
        out.append(n)
        taken.append((m.start(), n.end))
    for m in _ZH_RE.finditer(text):
        pct_prefix, body = m.group(1), m.group(2)
        if any(s <= m.start() < e for s, e in taken) or _ZH_VAGUE_BEFORE.search(text[max(0, m.start() - 1):m.start()]):
            continue
        if any(name in text[max(0, m.start() - 4):m.end() + 4] for name in _ZH_NAMES):
            continue
        value = _zh_value(body)
        if value is None or value == 0 or re.search(r"[一二两三四五六七八九][一二两三四五六七八九]", body):
            continue  # 零部件; 统一三种 is not "13"
        start = m.start(2)
        if pct_prefix:
            vague = text[m.end():m.end() + 2] in ("量级", "左右")
            out.append(Num(body, value, False, "pct", "", m.start(), m.end(), checked=not vague))
            continue
        kind, after = _kind(text, m.end())
        counted = bool(_MEASURE.match(text[m.end():m.end() + 6]))
        cur = _currency(text, start, m.end())
        if not (kind or counted or cur or value >= 1e4):
            continue  # 一些, 十分, 千万（别）: a numeral that is not a quantity
        if kind == "bp":
            kind, value = "pp", value / 100
        elif kind == "tenths":
            kind, value = "pct", value * 10
        n = Num(body, value, value >= 1e4, kind, cur, start, after)
        if claim and (value < 2 and not (kind or cur) or not (kind or cur or value >= 10 or _serious_count(text, n))):
            n = replace(n, checked=False)  # 一起, 又一家: not a count; 两家, 三个: see _serious_count
        out.append(n)
    for m in _WORD_RE.finditer(text):
        word, hundred, scale = m.group(1).lower(), m.group(2), (m.group(3) or "").lower()
        if word in ("one", "a", "an"):
            base = 1
        elif word in _WORD_NUM:
            base = _WORD_NUM[word]
        else:
            tens, _, ones = word.partition("-")
            base = _WORD_NUM[tens] + _ONES.get(ones, 0)
        base *= 100 if hundred else 1  # "three hundred"
        value = base * SCALE.get(scale, 1.0) if scale else float(base)
        n, _ = _finish(text, str(base), value, bool(scale), m.start(), m.end())
        if claim:
            n = replace(n, checked=bool(scale or n.kind or n.cur or base >= 10 or _serious_count(text, n)))
        out.append(n)
    if not claim:
        for word, value in {**_ORD_NUM, **_TIMES_WORD}.items():
            for m in re.finditer(rf"(?<![A-Za-z]){re.escape(word)}(?![A-Za-z])", text, re.I):
                kind = "times" if word in _TIMES_WORD else ""
                out.append(Num(word, float(value), False, kind, "", m.start(), m.end()))
        for m in re.finditer(r"(?<![A-Za-z])[QH]([1-4])(?![0-9])", text):  # Q3, H1: the digit counts as a source number
            out.append(Num(m.group(1), float(m.group(1)), False, "", "", m.start(1), m.end(1)))
        for m in _SIZE_AFTER_LETTER.finditer(text):
            out.append(Num(m.group(1), float(m.group(1)) * SCALE[m.group(2)], True, "", "", m.start(1), m.end()))
    else:
        for word, value in _TIMES_WORD.items():
            if not re.fullmatch(r"[a-z]+", word):
                for m in re.finditer(re.escape(word), text):
                    out.append(Num(word, float(value), False, "times", "", m.start(), m.end()))
    out = _ranges(text, sorted(out, key=lambda n: n.start))
    return [replace(n, hedge=h, step=_step(n)) if (h := _hedge(text, n)) else n for n in out] if claim else out


_POWER = re.compile(r"(?<![A-Za-z0-9.])(10|2)\s?\^\s?(-?\d{1,3})(?!\d)")
_RANGE_GAP = re.compile(r"\s?(?:-|–|—|~|to|至|到)\s?$")
_FRACTION = re.compile(r"([一二两三四五六七八九十百]+)分之([一二两三四五六七八九十]+)")
_FRACTION_EN = re.compile(r"(?<![A-Za-z-])(a|one|two|three)[-\s](half|thirds?|quarters?|fifths?)(?![A-Za-z])", re.I)


def _frac_part(s: str) -> float | None:
    v = _zh_value(s)
    return v if v else None


def _ranges(text: str, nums: list[Num]) -> list[Num]:
    """In "10-20%", "3 到 5 倍", "$1-2bn" the first number takes the kind, scale and currency of the second."""
    out = list(nums)
    for i in range(len(out) - 1):
        a, b = out[i], out[i + 1]
        after_letter = re.search(r"[A-Za-z]-?$", text[max(0, a.start - 2):a.start])  # Llama-3.1-70B is a name
        if b.start - a.end <= 4 and _RANGE_GAP.search(text[a.end:b.start] or "x") and not (a.kind or a.scaled or after_letter):
            scale = b.value / float(b.tok) if b.scaled and _is_float(b.tok) and float(b.tok) else 1.0
            out[i] = replace(a, kind=b.kind, value=a.value * scale, scaled=b.scaled, cur=a.cur or b.cur)
    return out


def _is_float(tok: str) -> bool:
    try:
        float(tok)
        return True
    except ValueError:
        return False


def _counts_noun(text: str, end: int) -> bool:
    m = _NOUN_AFTER.match(text[end:end + 30])
    return bool(m and m.group(1) not in _NOT_NOUN)


def _worth_checking(text: str, n: Num, unit: str | None) -> bool:
    if unit or n.kind or n.cur:
        return True
    after, before = text[n.end:n.end + 4], text[max(0, n.start - 12):n.start]
    small = n.tok.isdigit() and len(n.tok) <= 2
    if _DATE_PART.match(after) and (re.fullmatch(r"(19|20)\d\d", n.tok) or (small and int(n.tok) <= 31)):
        return False
    if (_TIME_AFTER.match(after) and small and int(n.tok) <= 24) or re.search(r"\d{1,2}:$", before):
        return False  # 9点, 21:30
    if not re.fullmatch(r"\d", n.tok):
        return True
    if n.tok in ("0", "1") or _ORDINAL_BEFORE.search(before):
        return False
    return _serious_count(text, n)


# A single-digit count is checked only where getting it wrong is a serious error: casualties, arrests, ships, aircraft,
# vehicles, incidents. Elsewhere ("两家实验室", "三个版本") such counts usually summarize items the source names one by
# one, and checking them would cut correct sentences.
_SERIOUS_MEASURE = re.compile(r"\s?(?:多|余)?(?:艘|架|辆|起|例|枚)")
_SERIOUS_NOUN = re.compile(r"\s+(?:people|persons|killed|dead|died|injured|wounded|hurt|missing|arrested|detained|"
                           r"hostages|soldiers|troops|civilians|children|deaths|casualties|victims|ships|vessels|"
                           r"tankers|aircraft|planes|jets|drones|missiles|vehicles|cars|trucks)\b", re.I)
_SERIOUS_CONTEXT = re.compile(r"死亡|遇难|丧生|身亡|罹难|受伤|伤亡|失踪|被捕|逮捕|拘留|人质|遇袭|阵亡|killed|dead|died|injur|"
                              r"wounded|missing|arrest|detain|hostage|casualt", re.I)


def _serious_count(text: str, n: Num) -> bool:
    if _SERIOUS_MEASURE.match(text[n.end:n.end + 4]) or _SERIOUS_NOUN.match(text[n.end:n.end + 16]):
        return True
    lo, hi = _clause(text, n.start)
    return bool(_SERIOUS_CONTEXT.search(text, lo, hi)) and bool(_MEASURE.match(text[n.end:n.end + 6]) or
                                                                _counts_noun(text, n.end))


def same_number(c: Num, m: Num) -> bool:
    """The source number `m` backs the claimed number `c`: they are equal, or `c` is a fair rounding of `m`."""
    return _equal(c, m) or bool(c.hedge) and _rounds(c, m)


def _rounds(c: Num, m: Num) -> bool:
    """"逾 7%" and "nearly 8%" for 7.57%: `m` lies on the side the word says, within one step of `c` in its last written
    place ("nearly": closer to `c` than to the step below, so 7.3% is not nearly 8%), and not so far off in proportion
    that it misleads (3.9 is not "over 3"). Fractions are left to _equal."""
    if c.kind == "frac" or not _equal(replace(c, value=m.value), m):
        return False  # another unit or currency
    size = abs(c.value)
    gap = abs(m.value) - size
    if c.hedge == "over":
        return 0 < gap < c.step and gap <= 0.25 * size
    if c.hedge == "nearly":
        return 0 < -gap <= c.step / 2 and -gap <= 0.1 * size
    return abs(gap) <= c.step / 2 and abs(gap) <= 0.06 * size


def _equal(c: Num, m: Num) -> bool:
    """Value, kind and currency agree. A bare number in the sentence may match a percent in the source, never the
    other way round; a currency on only one side is not a conflict ("$1.2bn" vs "1.2 billion")."""
    if "frac" in (c.kind, m.kind):
        f, o = (c, m) if c.kind == "frac" else (m, c)
        if o.kind == "frac":
            return abs(f.value - o.value) < 0.005
        if o.kind == "times" and o.value >= 2:  # 降到二十分之一 = "20x cheaper"
            return abs(1 / f.value - o.value) <= 0.05 * o.value
        return o.kind == "pct" and abs(f.value * 100 - o.value) <= 1.5  # 三分之一 = one-third = 33%
    if c.kind == "times" and m.kind == "pct" or c.kind == "pct" and m.kind == "times":
        t, p = (c, m) if c.kind == "times" else (m, c)
        # 翻倍 = +100%; "doubled" stands for anything from +95% to +110%
        return abs((t.value - 1) * 100 - p.value) <= 5 * max(t.value - 1, 1) or t.value == 1 and abs(p.value - 100) <= 5
    if c.kind == "times" and m.kind == "times" and {c.value, m.value} == {1.0, 2.0}:
        return True  # 多一倍 = twice as much
    cv, mv = abs(c.value), abs(m.value)  # the sign is a direction ("-0.5%" = fell 0.5%), checked with the others
    if c.scaled or m.scaled:
        if abs(mv - cv) > 0.01 * max(cv, 1):
            return False
    elif mv != cv:
        return False
    if "pts" in (c.kind, m.kind):
        return {c.kind, m.kind} <= {"pts", "pp", ""}  # "500 points" matches 500点 and percentage points alike
    if c.kind and c.kind != m.kind:
        return False
    if c.cur and m.cur and c.cur != m.cur:
        pair = {c.cur, m.cur}
        return "YEN" in pair and pair <= {"YEN", "JPY", "CNY"}  # a bare ¥ is yen or yuan
    return True


# ------------------------------------------------------------------ what a number is about

# Each group: words in Chinese and English that name the same quantity. A number tied to one group in the sentence
# must not be tied to a different group where the source states it. Words with two common senses are left out ("raised"
# a forecast vs raised money) or listed in both groups ("sales": revenue or units), so they never cause a conflict.
METRICS: dict[str, tuple[str, ...]] = {
    "revenue": ("营收", "营业收入", "收入", "销售额", "营业额", "revenue", "revenues", "sales", "turnover", "top line"),
    "profit": ("净利润", "净收入", "净利", "纯利", "利润", "盈利", "净收益", "营业利润", "经营利润", "毛利", "profit", "profits",
               "net income", "operating income", "earnings", "ebitda", "gross margin", "bottom line"),
    "loss": ("亏损", "净亏损", "亏", "loss", "losses", "net loss"),
    "valuation": ("估值", "valuation", "valued at", "valuing"),
    "market_cap": ("市值", "market cap", "market value", "market capitalization", "market capitalisation"),
    "funding": ("融资", "募资", "筹集", "筹资", "funding", "funding round", "series a", "series b", "series c"),
    "users": ("用户", "月活", "日活", "订阅用户", "订阅者", "users", "monthly active", "daily active", "subscribers",
              "customers", "客户"),
    "deaths": ("死亡", "遇难", "丧生", "身亡", "罹难", "killed", "dead", "deaths", "died", "death toll", "fatalities"),
    "injured": ("受伤", "伤者", "injured", "wounded", "injuries"),
    "incidents": ("中断", "宕机", "故障", "事故", "袭击", "空袭", "爆炸事件", "爆炸案", "outage", "outages", "incident",
                  "incidents", "attack", "attacks", "airstrikes", "crash", "crashes"),
    "jobs": ("裁员", "岗位", "员工", "职位", "雇员", "jobs", "layoffs", "laid off", "employees", "staff", "workers",
             "positions", "headcount"),
    "price": ("价格", "售价", "定价", "股价", "price", "priced", "prices", "share price", "stock price"),
    "rate": ("利率", "基准利率", "interest rate", "interest rates", "policy rate"),
    "inflation": ("通胀", "通货膨胀", "cpi", "inflation", "consumer prices"),
    "unemployment": ("失业率", "unemployment", "jobless rate"),
    "gdp": ("gdp", "国内生产总值", "经济增长", "economic growth", "economy grew", "economy shrank"),
    "units": ("出货量", "交付量", "交付", "销量", "deliveries", "delivered", "shipments", "shipped", "units sold", "sales"),
    "parameters": ("参数", "parameters", "parameter"),
    "tokens": ("tokens", "context window"),
}
_UP = ("增长", "上升", "上涨", "提高", "增加", "增至", "升至", "涨至", "涨", "攀升", "飙升", "跃升", "大涨", "扩大", "回升",
       "rose", "rise", "rises", "rising", "risen", "up", "increase", "increased", "increases", "grew", "grow", "grows",
       "growth", "gain", "gained", "gains", "jumped", "jumps", "surged", "surges", "soared", "climbed", "climbs",
       "higher", "advanced", "expanded", "boosted", "raised")
_DOWN = ("下降", "下跌", "减少", "降低", "降至", "跌至", "跌", "下滑", "暴跌", "缩减", "收缩", "萎缩", "回落", "下调", "削减",
         "fell", "fall", "falls", "falling", "fallen", "down", "decrease", "decreased", "decreases", "declined",
         "decline", "declines", "dropped", "drops", "drop", "slid", "slipped", "plunged", "plunges", "sank", "tumbled",
         "lower", "cut", "cuts", "shrank", "shrinks", "contracted", "reduced", "slashed", "lowered", "放缓", "降速",
         "slowed", "slowing", "slows", "eased", "cooled")


def _term_rx(terms: tuple[str, ...]) -> re.Pattern[str]:
    alts = sorted(terms, key=len, reverse=True)
    parts = [re.escape(t) if re.search(r"[\u4e00-\u9fff]", t) else rf"(?<![a-z]){re.escape(t)}(?![a-z])" for t in alts]
    return re.compile("|".join(parts), re.I)


_METRIC_RX = {k: _term_rx(v) for k, v in METRICS.items()}
_AFTER_ONLY = {"higher", "lower", "up", "down"}  # "5% higher" is a direction; "lower house", "set up" are not
_UP_RX, _DOWN_RX = _term_rx(tuple(w for w in _UP if w not in _AFTER_ONLY)), _term_rx(tuple(w for w in _DOWN if w not in _AFTER_ONLY))
_UP_AFTER, _DOWN_AFTER = _term_rx(("higher", "up")), _term_rx(("lower", "down"))


def _nearest(text: str, lo: int, hi: int, pos: int, end: int, rxs: dict[str, re.Pattern[str]],
             back: int, ahead: int) -> set[str]:
    """Labels whose words sit nearest to the number within its clause, before it (up to `back` characters) or after it
    (up to `ahead`)."""
    best: tuple[float, set[str]] = (float("inf"), set())
    for label, rx in rxs.items():
        for m in rx.finditer(text, lo, hi):
            if m.end() <= pos and pos - m.end() <= back:
                d = float(pos - m.end())
            elif m.start() >= end and m.start() - end <= ahead:
                d = m.start() - end + 0.5  # on a tie the word before the number wins
            else:
                continue
            if d < best[0]:
                best = (d, {label})
            elif d == best[0]:
                best[1].add(label)
    return frozenset(best[1])


_CASUALTY_AFTER = re.compile(r"\s?(?:余|多)?人?(死|亡|伤)")  # headline style: "10死110余伤"


@lru_cache(maxsize=8192)
def _metrics(text: str, n: Num, both_sides: bool = False) -> set[str]:
    m = _CASUALTY_AFTER.match(text, n.end)
    if m:
        return {"injured"} if m.group(1) == "伤" else {"deaths"}
    lo, hi = _clause(text, n.start)
    if not both_sides:
        return _nearest(text, lo, hi, n.start, n.end, _METRIC_RX, 40, 30)
    # in the source, "融资时近 40 亿美元的整体估值" ties the number to both words: either may be what it measures; the
    # search stops at the neighbouring number ("raised $40 billion at a $300 billion valuation")
    prev = max((d.end() for d in re.finditer(r"\d", text[lo:n.start])), default=None)
    nxt = re.search(r"\d", text[n.end:hi])
    back = min(40, n.start - lo - prev) if prev is not None else 40
    ahead = min(30, nxt.start()) if nxt else 30
    return (_nearest(text, lo, hi, n.start, n.end, _METRIC_RX, back, 0) |
            _nearest(text, lo, hi, n.start, n.end, _METRIC_RX, 0, ahead))


@lru_cache(maxsize=8192)
def _direction(text: str, n: Num) -> set[str]:
    if n.neg:
        return {"down"}
    lo, hi = _clause(text, n.start)
    if _UP_RX.search(text, lo, hi) and _DOWN_RX.search(text, lo, hi):
        return set()  # "经济增长放缓至 2%", "growth slowed to 2%": no single direction
    found = _nearest(text, lo, hi, n.start, n.end, {"up": _UP_RX, "down": _DOWN_RX}, 14, 10)
    return found or _nearest(text, lo, hi, n.start, n.end, {"up": _UP_AFTER, "down": _DOWN_AFTER}, 0, 3)


# For these, a number in the sentence needs positive support: the source sentence where it appears must be about the
# same thing ("10 人死亡" is not supported by an unrelated "10" elsewhere in the article).
_STRICT_METRICS = {"deaths", "injured", "incidents"}
# "连续 65 年的纪录面临中断", "a 3-day outage": a length of time counts nobody and nothing
_DURATION = re.compile(r"[\s-]?(?:年|个?月|周|天|小时|分钟|(?:years?|months?|weeks?|days?|hours?|minutes?)\b)")
_PART_SPLIT = re.compile(r"[。！？!?\n，；;、]|\.\s|,\s|\s(?:and|while|but)\s|和|及|与|并")


@lru_cache(maxsize=8192)
def _strict_label(text: str, n: Num) -> set[str]:
    """Which of deaths / injured / incidents a source number is about: the casualty word right after it ("10人死亡"),
    else the nearest one in its part of the sentence, split at "and"/"和" ("killed at least nine people | and injured
    59", "three were killed | and 12 were injured")."""
    m = _CASUALTY_AFTER.match(text, n.end)
    if m:
        return {"injured"} if m.group(1) == "伤" else {"deaths"}
    start, end = _clause(text, n.start, _PART_SPLIT)
    found = _nearest(text, start, end, n.start, n.end, {k: _METRIC_RX[k] for k in ("deaths", "injured")}, 40, 40)
    return found or _nearest(text, start, end, n.start, n.end, {"incidents": _METRIC_RX["incidents"]}, 40, 40)


def _metrics_conflict(claim: set[str], source: set[str]) -> bool:
    if not claim or not source or claim & source:
        return False
    return True


# ------------------------------------------------------------------ names

# Names a reader would recognize in Chinese and in English; a Chinese name in a sentence must appear in the source in
# either form. Latin-script names are checked as written.
ALIASES: dict[str, tuple[str, ...]] = {
    "nvidia": ("英伟达", "辉达", "Nvidia", "NVIDIA"), "apple": ("苹果公司", "苹果", "Apple"), "microsoft": ("微软", "Microsoft"),
    "google": ("谷歌", "Google", "Alphabet", "DeepMind"), "amazon": ("亚马逊", "Amazon", "AWS"),
    "meta": ("Meta", "脸书", "Facebook"), "tesla": ("特斯拉", "Tesla"), "tsmc": ("台积电", "TSMC"),
    "samsung": ("三星电子", "三星", "Samsung"), "alibaba": ("阿里巴巴", "阿里云", "阿里", "Alibaba", "Qwen", "通义"),
    "tencent": ("腾讯", "Tencent"), "bytedance": ("字节跳动", "ByteDance", "抖音", "TikTok", "豆包", "Doubao"),
    "baidu": ("百度", "Baidu"), "huawei": ("华为", "Huawei"), "xiaomi": ("小米", "Xiaomi"), "byd": ("比亚迪", "BYD"),
    "intel": ("英特尔", "Intel"), "amd": ("超威", "AMD"), "qualcomm": ("高通", "Qualcomm"), "broadcom": ("博通", "Broadcom"),
    "oracle": ("甲骨文", "Oracle"), "softbank": ("软银", "SoftBank"), "openai": ("OpenAI",), "anthropic": ("Anthropic",),
    "deepseek": ("深度求索", "DeepSeek"), "moonshot": ("月之暗面", "Moonshot", "Kimi"), "zhipu": ("智谱", "Zhipu", "GLM"),
    "minimax": ("MiniMax", "稀宇"), "musk": ("马斯克", "Musk"), "trump": ("特朗普", "Trump"), "biden": ("拜登", "Biden"),
    "xi": ("习近平", "Xi Jinping"), "putin": ("普京", "Putin"), "zelensky": ("泽连斯基", "Zelensky", "Zelenskyy"),
    "altman": ("奥特曼", "阿尔特曼", "Altman"), "huang": ("黄仁勋", "Jensen Huang"), "zuckerberg": ("扎克伯格", "Zuckerberg"),
    "powell": ("鲍威尔", "Powell"), "fed": ("美联储", "Federal Reserve", "Fed", "FOMC"), "ecb": ("欧洲央行", "ECB",
    "European Central Bank"), "pboc": ("中国人民银行", "人民银行", "PBOC", "People's Bank of China"),
    "boj": ("日本央行", "日银", "Bank of Japan", "BOJ"), "boe": ("英国央行", "英格兰银行", "Bank of England", "BOE"),
    "sec": ("美国证交会", "证券交易委员会", "SEC"), "ftc": ("联邦贸易委员会", "FTC"), "eu": ("欧盟", "European Union", "EU",
    "European Commission", "欧委会", "Brussels"), "nato": ("北约", "NATO"), "un": ("联合国", "United Nations", "UN"),
    "spacex": ("SpaceX", "星舰", "Starship", "星链", "Starlink"), "netflix": ("奈飞", "网飞", "Netflix"),
    "uber": ("优步", "Uber"), "arm": ("安谋", "Arm"), "asml": ("阿斯麦", "ASML"), "sony": ("索尼", "Sony"),
    "toyota": ("丰田", "Toyota"), "jd": ("京东", "JD"), "pinduoduo": ("拼多多", "PDD", "Temu"), "meituan": ("美团", "Meituan"),
    "xpeng": ("小鹏", "XPeng", "Xpeng"), "nio": ("蔚来", "NIO", "Nio"), "li_auto": ("理想汽车", "Li Auto"),
    "catl": ("宁德时代", "CATL"), "smic": ("中芯国际", "SMIC"), "ibm": ("IBM",), "mistral": ("Mistral",),
    "perplexity": ("Perplexity",), "ai2": ("Ai2", "AI2", "Allen Institute for AI", "Allen Institute"), "xai": ("xAI", "Grok"), "github": ("GitHub",), "hugging_face": ("Hugging Face", "HuggingFace"),
}
# not names: acronyms and words that Chinese tech writing keeps in Latin script
_GENERIC = {w.lower() for w in """AI AGI ASI API APIs GPU GPUs CPU CPUs NPU TPU LLM LLMs VLM SDK SDKs IPO CEO CFO CTO COO
CPO CMO VP SVP EVP PC PCs OS IT UI UX AR VR XR MR R&D B2B B2C SaaS PaaS IaaS App Apps Q1 Q2 Q3 Q4 H1 H2 FY GDP CPI PPI PMI
ETF ETFs ESG KPI ROI EPS M&A US U.S. USA UK EU UN OK TV PDF HTML CSS JSON URL GB TB MB KB GHz MHz kW MW GW TWh km kg mph AM PM
ET PT UTC GMT BST CET Agent Agents Token Tokens Prompt Prompts Skill Skills Benchmark Benchmarks Chatbot Chatbots Bot Bots
Coding Vibe Demo Beta Alpha Pro Max Mini Ultra Plus Lite Flash Nano Air Open Source AIGC RAG MoE RL RLHF SFT Transformer
Diffusion Copilot Chat Studio Cloud Labs Lab Inc Inc. Ltd Corp Co Group Holdings Agentic MCP CLI IDE Web Wi-Fi WiFi 5G 4G 6G
LTE USB HDMI SSD HDD RAM DRAM HBM NAND EUV DUV OTA ADAS SUV EV EVs PHEV BEV ICE Ph.D PhD MBA CBD VC PE LP GP IRR P/E
YoY QoQ MoM Mr Mrs Ms Dr Prof Sr Jr St IC POS CAD CDN PCE NFP DNS VPN SSL TLS SQL GPS IoT NFT ICO KYC AML DAO
DeFi CUDA FPGA ASIC SoC OEM ODM SKU B2G Science AIGC CO2 CO2e""".split()}
_STOPCAP = {w.lower() for w in """The This That These Those It Its He She They We I You A An In On At For But And Or So As If
When While After Before With Without From To By Of Not No Yes Our Their His Her My Your Is Are Was Were Has Have Had Will
Would Can Could May Might Should Also Still Just Only Even More Most Some Many All Both Each Every Other Another Such Here
There What Which Who Whom Whose Why How According Meanwhile However Despite Although Though Because Since Until Unless
Monday Tuesday Wednesday Thursday Friday Saturday Sunday January February March April May June July August September
October November December Jan Feb Mar Apr Jun Jul Aug Sep Sept Oct Nov Dec Today Tomorrow Yesterday New""".split()}
_MEDIA = {w.lower() for w in """Reuters Bloomberg CNBC AP AFP WSJ FT CNN BBC Axios TechCrunch Verge Wired Engadget
9to5Google 9to5Mac MacRumors Politico NPR NYT Guardian Economist Fortune Forbes Nikkei Xinhua SCMP Semafor Information
Gizmodo Ars Technica ZDNet VentureBeat Business Insider Yahoo MarketWatch Barron's Benzinga Seeking Alpha""".split()}
# Institutions whose abbreviation has one meaning in the news: a source that says "FDA" supports a sentence that spells it
# out. (The other way round needs no table: initials() reads the abbreviation off the full name.) No entry for one that
# stands for several bodies ("ICC": a court and a cricket council): there a wrong expansion must still be caught.
INSTITUTIONS: dict[str, tuple[str, ...]] = {
    "FDA": ("Food and Drug Administration",), "CDC": ("Centers for Disease Control and Prevention", "Centers for Disease Control"),
    "NIH": ("National Institutes of Health",), "WHO": ("World Health Organization", "World Health Organisation"),
    "NHS": ("National Health Service",), "EPA": ("Environmental Protection Agency",),
    "NOAA": ("National Oceanic and Atmospheric Administration",), "FAA": ("Federal Aviation Administration",),
    "NTSB": ("National Transportation Safety Board",), "FCC": ("Federal Communications Commission",),
    "FTC": ("Federal Trade Commission",), "SEC": ("Securities and Exchange Commission",),
    "CFTC": ("Commodity Futures Trading Commission",), "FBI": ("Federal Bureau of Investigation",),
    "CIA": ("Central Intelligence Agency",), "NSA": ("National Security Agency",), "DOJ": ("Department of Justice", "Justice Department"),
    "DHS": ("Department of Homeland Security",), "ICE": ("Immigration and Customs Enforcement",),
    "IRGC": ("Islamic Revolutionary Guard Corps", "Islamic Revolutionary Guards Corps", "Revolutionary Guard Corps",
             "Revolutionary Guards", "Revolutionary Guard"),
    "IDF": ("Israel Defense Forces", "Israel Defence Forces", "Israeli Defense Forces"), "IMF": ("International Monetary Fund",),
    "WTO": ("World Trade Organization", "World Trade Organisation"), "ECB": ("European Central Bank",),
    "OECD": ("Organisation for Economic Co-operation and Development", "Organization for Economic Cooperation and Development"),
    "OPEC": ("Organization of the Petroleum Exporting Countries",), "IAEA": ("International Atomic Energy Agency",),
    "ICJ": ("International Court of Justice",), "UNHCR": ("UN Refugee Agency",), "ESA": ("European Space Agency",),
    "ONS": ("Office for National Statistics",), "BLS": ("Bureau of Labor Statistics",), "RBI": ("Reserve Bank of India",),
    "NATO": ("North Atlantic Treaty Organization",), "NBA": ("National Basketball Association",), "NFL": ("National Football League",),
}
_FULL_NAMES = {full: short for short, fulls in INSTITUTIONS.items() for full in fulls}
_FULL_NAME_RX = re.compile(r"\b(?:" + "|".join(sorted(map(re.escape, _FULL_NAMES), key=len, reverse=True)) + r")\b")
# the full names of outlets in _MEDIA: who reported it, not a claim about the world
_OUTLET_RX = re.compile(r"\b(?:Wall Street Journal|New York Times|Washington Post|Financial Times|Associated Press|"
                        r"Los Angeles Times|Straits Times|Agence France-Presse)\b")
# English words that name a country, people or institution in many forms ("Chinese" for a source that says "China");
# they are not checked as names
_PLACE_WORDS = {w.lower() for w in """Chinese American Americans European Europeans Japanese Korean Koreans Indian Indians
British French German Germans Russian Russians Ukrainian Ukrainians Israeli Israelis Iranian Iranians Taiwanese Canadian
Canadians Australian Mexican Brazilian Saudi Turkish Italian Spanish Dutch Swiss Swedish Polish Palestinian Palestinians
Arab Asian Asians African Western Eastern Northern Southern North South East West Middle Gulf Pacific Atlantic Arctic
Republican Republicans Democrat Democrats Democratic Congress Senate House Parliament Government Ministry Department Court
Supreme Federal State States Street Wall White Prime Minister President Chairman Chairwoman Secretary Governor Mayor
Treasury Commerce Justice Defense Pentagon Administration Cabinet Council Commission Committee Union Kingdom Republic
Beijing Washington Brussels Moscow Tokyo Kyiv Kiev London Paris Berlin Seoul Delhi Taipei DC""".split()}
_LATIN = re.compile(r"(?<![A-Za-z0-9])([A-Za-z][A-Za-z0-9]*(?:[-.&'+][A-Za-z0-9]+)*)")


# "CFTC-regulated markets", "Trump-backed bill": the name is the first part. Only words that describe, never one that could
# name a version ("GPT-5-turbo", "R1-distilled")
_DESCRIBES = re.compile(r"-(?:affiliated|aligned|approved|backed|based|built|controlled|designed|era|funded|held|imposed|led|like|"
                        r"linked|listed|made|occupied|only|owned|regulated|run|style|supported|wide)$")


def _compact(s: str) -> str:
    return re.sub(r"[-.\s'&+]", "", s.lower())


_TITLE_BEFORE = re.compile(r"\b(?:Mr|Mrs|Ms|Dr|Prof|Sen|Rep|Gov|Gen|Lt|Col|Capt|St|Jr|Sr)\.\s*$")


@lru_cache(maxsize=1)
def _word_list() -> frozenset[str]:
    return frozenset((DEFAULTS_DIR / "words.en.txt").read_text(encoding="utf-8").split())


_ENDINGS = (("ies", "y"), ("es", ""), ("s", ""), ("ed", ""), ("ed", "e"), ("ing", ""), ("ing", "e"), ("ly", ""), ("er", ""),
            ("er", "e"), ("ers", ""), ("ers", "e"), ("ors", "or"), ("ier", "y"))


@lru_cache(maxsize=4096)
def _ordinary(word: str) -> bool:
    """An everyday English word, not a name. Every English sentence starts with a capital, so there "Kestrel said" and
    "Officials said" look alike; this tells them apart. The list holds words that news and textbooks write in lower case."""
    low = word.lower()
    words = _word_list()
    stems = {low[:-len(a)] + b for a, b in _ENDINGS if low.endswith(a) and len(low) - len(a) >= 3}
    stems |= {x[:-1] for x in stems if len(x) > 3 and x[-1] == x[-2]}  # "planned" → plann → plan
    return low in words or bool(stems & words)


def latin_names(text: str, strict: bool = False) -> list[tuple[str, int]]:
    """Latin-script names in the sentence: capitalized or mixed-case words (at the start of an English sentence only
    those that are no ordinary word; strict=True keeps them all), minus generic acronyms, media outlets and tickers."""
    out = []
    cjk = bool(re.search(r"[\u4e00-\u9fff]", text))
    for m in _LATIN.finditer(text):
        w = m.group(1)
        base = _DESCRIBES.sub("", re.sub(r"'s$", "", w))
        low = base.lower()
        if (low in _GENERIC or low in _STOPCAP or low in _PLACE_WORDS or low in _MEDIA or len(base) < 2
                or re.fullmatch(r"q[1-4]|h[12]|l[0-5]|v\d[\d.]*", low) or text[max(0, m.start() - 1):m.start()] == "$"):
            continue
        has_upper_inside = any(ch.isupper() for ch in base[1:]) or any(ch.isdigit() for ch in base)
        if not (base[0].isupper() or has_upper_inside):
            continue
        if not cjk and not strict:
            before = text[:m.start()]
            at_start = not before.strip() or (re.search(r"[.!?]\s*[\"“(]?$", before) and not _TITLE_BEFORE.search(before))
            if at_start and not has_upper_inside and low not in ALIAS_INDEX and _ordinary(low):
                continue
        out.append((base, m.start()))
    return out


ALIAS_INDEX: dict[str, str] = {}
for _key, _names in ALIASES.items():
    for _n in _names:
        ALIAS_INDEX[_n.lower()] = _key
_TRANSLIT_NEXT = re.compile(r"[娅亚雅尔斯特克夫娃拉达·]")
# a Chinese name that is part of a longer word: 中美团队 is not 美团, 三星级 is not Samsung
_ZH_NOT_NAME = {"美团": ("中", "欧", "英", "日", "韩", "队"), "三星": ("级", "堆"), "阿里": ("斯", "山", "安"),
                "小米": ("粥",), "苹果": ("树", "汁", "园")}


def _zh_aliases(text: str) -> list[re.Match[str]]:
    out = []
    for m in _ZH_ALIAS_RX.finditer(text):
        prev, nxt = text[max(0, m.start() - 1):m.start()], text[m.end():m.end() + 1]
        bad = _ZH_NOT_NAME.get(m.group(0), ())
        if _TRANSLIT_NEXT.match(nxt) or prev == "·" or (prev and prev in bad) or (nxt and nxt in bad):
            continue
        out.append(m)
    return out


_ZH_ALIAS_RX = re.compile("|".join(sorted((re.escape(n) for ns in ALIASES.values() for n in ns
                                           if re.search(r"[\u4e00-\u9fff]", n)), key=len, reverse=True)))


@dataclass
class Issue:
    what: str    # "number" | "name" | "quote" | "speaker"
    item: str
    why: str


@dataclass(eq=False)
class Material:
    """Source text prepared once for many checks."""
    raw: str
    text: str = field(init=False)

    def __post_init__(self) -> None:
        self.text = norm(self.raw)

    @cached_property
    def nums(self) -> list[Num]:
        return numbers(self.text, claim=False)

    @cached_property
    def lower(self) -> str:
        return self.text.lower()

    @cached_property
    def as_written(self) -> dict[str, str]:
        """normalised source sentence → the source's own characters."""
        return {norm(seg): seg for a, b in _sentences(self.raw) if (seg := self.raw[a:b].strip())}

    @cached_property
    def words(self) -> list[str]:
        return re.findall(r"[a-z0-9']+", self.lower)

    @cached_property
    def compact_cjk(self) -> str:
        return re.sub(r"[\W_]+", "", self.text)

    def has_name(self, name: str) -> bool:
        key = ALIAS_INDEX.get(name.lower())
        forms = ALIASES[key] if key else (name,)
        if any(self._has_form(f) for f in forms):
            return True
        return bool(re.fullmatch(r"[A-Z]{2,6}", name)) and name.lower() in self.initials

    def abbreviates(self, full: str) -> bool:
        """The source has the capitalised abbreviation of this institution ("WHO", never the word "who")."""
        return re.search(rf"(?<![A-Za-z]){_FULL_NAMES[full]}(?![A-Za-z])", self.text) is not None

    @cached_property
    def mostly_cjk(self) -> bool:
        """A Chinese source: an English sentence written from it translates names ("飞隼半导体" → "Kestrel
        Semiconductor"), which cannot be matched letter by letter."""
        cjk = len(re.findall(r"[\u4e00-\u9fff]", self.text))
        return cjk > len(re.findall(r"[A-Za-z]", self.text))

    @cached_property
    def initials(self) -> set[str]:
        """Initials of runs of capitalized words ("Digital Markets Act" → dma), so an acronym can match its name."""
        out = set()
        for m in re.finditer(r"(?:[A-Za-z][a-z]+(?:\s+(?:of|and|for|the|on)\s+|[\s-]+)){1,6}[A-Za-z][a-z]+", self.text):
            # a hyphenated word gives one letter or one per part: "conflict-free replicated data types" → crdt, cfrdt
            for split in (r"\s+", r"[\s-]+"):
                words = [w for w in re.split(split, m.group(0)) if w.lower() not in ("of", "and", "for", "the", "on")]
                for i in range(len(words)):
                    for j in range(i + 2, len(words) + 1):
                        out.add("".join(w[0] for w in words[i:j]).lower())
        return out

    def _has_form(self, form: str) -> bool:
        if re.search(r"[\u4e00-\u9fff]", form):
            return form in self.text
        pieces = [re.escape(p) for p in re.split(r"[-.\s'&+]+", form.lower()) if p]
        if not pieces:
            return False
        # letters and digits may be joined or split ("GPT-5" / "GPT 5" / "gpt5"); a plural or possessive may follow
        body = r"[-.\s'&+]?".join(pieces)
        body = re.sub(r"(?<=[a-z])(?=\\?\d)|(?<=\d)(?=[a-z])", r"[-\\s]?", body)
        # a name may follow a digit with no space ("低于10^26FLOPs", "5GW"); a form that starts with a digit may not
        # ("3M" is not in "13M")
        before = r"(?<![a-z0-9])" if pieces[0][0].isdigit() else r"(?<![a-z])"
        return re.search(rf"{before}{body}(?:'?s)?(?![a-z0-9])", self.lower) is not None

    @lru_cache(maxsize=4096)  # noqa: B019 - one Material per card, short-lived
    def names_near(self, n: Num) -> set[str]:
        """Known companies, institutions and people named in the clause before a source number (who it is about).
        Product and model names are left out: "GPT-6 scored 85%" does not make 85% belong to someone else."""
        lo, _ = _clause(self.text, n.start)
        seg = self.text[lo:n.start]
        keys = {ALIAS_INDEX[w.lower()] for w, _ in latin_names(seg) if w.lower() in ALIAS_INDEX}
        keys |= {ALIAS_INDEX[m.group(0).lower()] for m in _zh_aliases(seg)}
        return keys



# "据 BBC 报道", "according to Reuters", "援引彭博": who reported it is attribution, not a claim about the world. Only
# the outlet's name is skipped, never what it reported; 据称 / 据悉 / 据了解 name no outlet.
_ATTR_ZH = re.compile(r"(?:据|援引|引述)\s?([A-Za-z][\w.&' -]{0,30}?|[\u4e00-\u9fff]{2,12}?)\s?的?"
                      r"(?=报道|消息|披露|称|表示|统计|数据|测算|估计|援引|,|，)")
_ATTR_EN = re.compile(r"(?i:according to|reported by|citing)\s+((?:[A-Z][\w.&'-]*(?:\s|$)){1,4})")
_NOT_OUTLET = ("称", "悉", "了解", "报道", "介绍", "说", "统计", "初步")


def _strip_attribution(text: str) -> str:
    def blank(m: re.Match[str]) -> str:
        if m.group(1).startswith(_NOT_OUTLET):
            return m.group(0)
        a, b = m.span(1)
        return m.group(0)[:a - m.start()] + " " * (b - a) + m.group(0)[b - m.start():]
    return _ATTR_EN.sub(blank, _ATTR_ZH.sub(blank, text))


def _claim_names(text: str, mat: Material, strict: bool = False) -> tuple[list[str], set[str]]:
    """(names missing from the source, canonical keys of names the source does have). Names inside an attribution
    are skipped. Adjacent names ("Ada Morrow", "Orca 3 Mini") are one name: it passes if the whole of it or its last
    part is in the source. strict=True (a quote's speaker) needs every part."""
    text = _OUTLET_RX.sub(lambda m: " " * len(m.group(0)), _strip_attribution(text))
    text = _FULL_NAME_RX.sub(lambda m: " " * len(m.group(0)) if mat.abbreviates(m.group(0)) else m.group(0), text)
    missing, found = [], set()
    translated = mat.mostly_cjk and not re.search(r"[\u4e00-\u9fff]", text)  # English sentence, Chinese source
    names = latin_names(text, strict)
    runs: list[list[tuple[str, int]]] = []
    for w, pos in names:
        if runs and re.fullmatch(r"[\s\d.-]{1,4}", text[runs[-1][-1][1] + len(runs[-1][-1][0]):pos]):
            runs[-1].append((w, pos))
        else:
            runs.append([(w, pos)])
    for run in runs:
        if strict:
            hits = [w for w, _ in run if mat.has_name(w)]
            missing.extend(w for w, _ in run if not mat.has_name(w))
            found |= {ALIAS_INDEX.get(w.lower(), _compact(w)) for w in hits}
            continue
        whole = text[run[0][1]:run[-1][1] + len(run[-1][0])]
        last = run[-1][0]
        # the whole run, or its last part (a surname, a model variant), must be in the source
        hits = [w for w, _ in run if mat.has_name(w)] if mat.has_name(last) or len(run) == 1 else []
        if not hits and len(run) > 1 and mat._has_form(whole):
            hits = [whole]
        if hits:
            found |= {ALIAS_INDEX.get(w.lower(), _compact(w)) for w in hits}
        elif not translated:  # a translated name cannot be checked; it is not counted as missing
            missing.extend(w for w, _ in run)
    for m in _zh_aliases(text):
        if text[m.start():m.end()].isspace():
            continue
        key = ALIAS_INDEX[m.group(0).lower()]
        if any(mat._has_form(f) for f in ALIASES[key]):
            found.add(key)
        else:
            missing.append(m.group(0))
    return missing, found


_MONTH = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?"
_DATE_BEFORE = re.compile(rf"(?:\b{_MONTH}\s?|\d[-/:])$")
_DATE_AFTER = re.compile(rf"\s*(?:[年月日号]|(?:st|nd|rd|th)?\s{_MONTH}(?![A-Za-z])|[-/:]\d)")


def _is_date(text: str, n: Num) -> bool:
    """A year, a day, a month or a clock time, which no rounded count describes ("over 20" is not "Nov 21")."""
    after = text[n.end:n.end + 16]
    year = re.fullmatch(r"(?:19|20)\d\d", n.tok) and "," not in text[n.start:n.end]
    return bool(_DATE_AFTER.match(after) or _DATE_BEFORE.search(text[max(0, n.start - 12):n.start])
                or year and not _MEASURE.match(after))


def _same_place(text: str, n: Num, m: Num, mat: Material) -> bool:
    """A rounded number fits more source numbers than an exact one, so more is asked of them: a count is backed only by
    a count, and the source sentence has to share something else with the claim, a name or another number. A claim with
    nothing else to share passes."""
    if not (n.kind or n.cur or n.scaled) and (m.kind or m.cur or _is_date(mat.text, m)):
        return False
    lo, hi = _clause(mat.text, m.start, _SENT_RX)
    others = [x for x in numbers(text) if x.checked and x.start != n.start]
    keys = _claim_names(text, mat)[1]
    return not (others or keys) or _shares_anchor(mat.text[lo:hi], others, keys)


def check_numbers(sentence: str, mat: Material, bind: bool = True) -> list[Issue]:
    text = norm(sentence)
    issues = []
    claim_keys: set[str] | None = None
    for n in numbers(text):
        if not n.checked:
            continue
        cands = [m for m in mat.nums if same_number(n, m)]
        label = text[n.start:n.end].strip()
        cm = _metrics(text, n)
        strict = frozenset() if _DURATION.match(text, n.end) else cm & _STRICT_METRICS
        if not cands and not strict and not _serious_count(text, n) and _enumerated(text, n):
            continue
        if not cands:
            issues.append(Issue("number", label, "not in the sources"))
            continue
        if not bind and any(_equal(n, m) for m in cands):
            continue  # a rounded number has more to match, so what it describes is compared even here
        cd = _direction(text, n)
        if _RESPECTIVELY.search(text):
            cm = frozenset()  # "营收和净利润分别增长 10% 和 20%": which metric goes with which number is positional
        if strict:  # a casualty or incident count needs the source to give this number for the same thing
            # "one patient has died and two other cases": in the sentence and in the source alike, the two are nobody's deaths
            loose = not _strict_label(text, n)
            if not any(_strict_label(mat.text, m) & strict or loose and not _strict_label(mat.text, m)
                       and _metrics(mat.text, m) & strict for m in cands):
                issues.append(Issue("number", label, f"no source sentence gives it for {'/'.join(sorted(strict))}"))
            continue
        if claim_keys is None:
            claim_keys = {k for k in _claim_names(text, mat)[1] if k in ALIASES}
        lo, hi = _clause(text, n.start)
        own = {k for k in _claim_names(text[lo:hi], mat)[1] if k in ALIASES} or claim_keys  # the number's own company
        reasons = []
        ok = False
        for m in cands:
            if not _equal(n, m) and not _same_place(text, n, m, mat):
                reasons.append("the sources have a number that rounds to it, but about something else")
                continue
            mm = _metrics(mat.text, m, both_sides=True)
            if _metrics_conflict(cm, mm):
                reasons.append(f"the sources give it for {'/'.join(sorted(mm))}, not {'/'.join(sorted(cm))}")
                continue
            md = _direction(mat.text, m)
            if cd and md and not (cd & md):
                reasons.append(f"the sources say it went {'/'.join(sorted(md))}")
                continue
            if own:
                near = mat.names_near(m)
                if near and not (near & own):
                    reasons.append("the sources give it for " + ", ".join(sorted(near)))
                    continue
            ok = True
            break
        if not ok:
            issues.append(Issue("number", label, reasons[0] if reasons else "not in the sources"))
    return issues


_ENUM_SEP = re.compile(r"、|,|和|与|及|以及|\band\b|\bor\b")
_RESPECTIVELY = re.compile(r"分别|各自|respectively", re.I)


def _enumerated(text: str, n: Num) -> bool:
    """A small count that the sentence spells out itself: "分 MAX、Pro、SE 三个版本", "three tiers: A, B and C"."""
    if n.scaled or n.kind or n.cur or not 2 <= n.value <= 9:
        return False
    lo, hi = max(0, n.start - 60), min(len(text), n.end + 60)
    for seg in (text[lo:n.start], text[n.end:hi]):
        seg = re.split(r"[。;；:：!?！？]", seg)[-1 if seg is text[lo:n.start] else 0]
        items = [x for x in _ENUM_SEP.split(seg) if x.strip()]
        if len(items) == int(n.value) and ("、" in seg or re.search(r"\b(and|or)\b|和|与|及", seg)):
            return True
    return False


def check_names(sentence: str, mat: Material) -> list[Issue]:
    missing, _ = _claim_names(norm(sentence), mat)
    return [Issue("name", w, "not in the sources") for w in dict.fromkeys(missing)]


# ------------------------------------------------------------------ causes and attributions (fact fields only)

# a cause the sentence states: only unambiguous connectives (English "after" or "since" are usually about time)
_CAUSAL = re.compile(r"因为|由于|因此|所以|导致|致使|使得|从而|以致|归因于|源于|得益于|受[^，,。]{1,8}影响|"
                     r"(?i:\b(?:because|due to(?!\s+(?:report|release|launch|announce|begin|start|open|close|meet|hold|"
                     r"publish|arrive|take|be|go|come|end|expire|visit|speak|testify|vote)\b)|caused|led to|leading to|"
                     r"resulted in|as a result|owing to|thanks to|driven by|blamed|on the back of|therefore|hence)\b)")
# a source may state the same cause more loosely ("shares fell after the report", "amid weak demand")
_CAUSAL_LOOSE = re.compile(_CAUSAL.pattern + r"|原因是|原因在于|主要原因|因[^，,。]{1,12}而|(?i:\b(?:due to|citing|cited|traced to|"
                           r"as (?:investors|traders|analysts|demand|sales|prices|costs|rates|markets|concerns|fears|"
                           r"worries|consumers|buyers|customers|companies|the company|supply|inventories)|"
                           r"on (?:fears|concerns|worries|hopes|news|reports|expectations|data|optimism|pessimism)|"
                           r"after|following|amid|since|boosted by|helped by|hurt by|"
                           r"fueled by|fuelled by|weighed by|on (?:strong|weak|higher|lower|rising|falling|robust|soft|"
                           r"solid|record|surging|slowing)|allowing|enabling|letting|lets|so that|which means|making it|"
                           r"thereby|in turn|triggered|triggering|sparked|prompted|forcing|forced)\b)|之后|随着|"
                           r"在[^，,。]{1,10}下|带动|拖累|推动|让|使|令|引发|引起|触发")
# who said it: the sentence uses a reporting verb right after a name ("X 称", "X said"); the source may show the same
# attribution with any of a wider set of words ("posted", "in a blog", "in a report")
_SAY_ZH = r"称|表示|说|指出|透露|宣布|声明|认为|强调|承认|否认|回应|坦言|写道|警告|预计"
_SAY_ZH_SOURCE = _SAY_ZH + r"|介绍|发文|公告|发布|博客|报告|论文|文章|采访|演讲|帖子"
_SAY_EN_CLAIM = r"said|says|told|announced|stated|claimed|claims|denied|confirmed|warned|argued|insisted|insists"
_SAY_EN = (r"said|says|say|told|tells|announced|announces|stated|wrote|writes|claimed|claims|added|noted|confirmed|"
           r"denied|warned|argued|believes|expects|estimated|reported|according to|posted|published|publishes|"
           r"detailed|explained|explains|revealed|shared|disclosed|unveiled|launched|introduced|released|tweeted|"
           r"responded|commented|insists|insisted|agreed|identified|found|observed|concluded|recommended|"
           r"in an? (?:statement|blog|blog post|post|report|paper|study|interview|filing|letter|thread|video|podcast|"
           r"keynote|presentation|update|advisory|announcement|press release)")
_SAYS_AFTER_NAME = re.compile(rf"\s?(?:在[^，,。]{{0,12}}中)?\s?(?:{_SAY_ZH})|\s(?:{_SAY_EN_CLAIM})\b", re.I)
_SAY_ANY = re.compile(rf"{_SAY_ZH_SOURCE}|(?i:\b(?:{_SAY_EN})\b)|[\"“”「」]")
_NOT_SPEAKERS = {"arxiv", "github", "hugging", "huggingface", "reddit", "x", "youtube", "news", "research", "blog",
                 "hacker", "openreview", "medium", "substack", "chatgpt"}
_SENT_RX = re.compile(rf"[。！？!?\n]|\.{_NOT_END}\s")


def _sentences(text: str) -> list[tuple[int, int]]:
    starts, ends = _bounds(text, _SENT_RX)
    edges = [0, *ends]
    stops = [*starts, len(text)]
    return [(a, b) for a, b in zip(edges, stops) if text[a:b].strip()]


def _anchors(sentence: str, mat: Material) -> tuple[list[Num], set[str]]:
    nums = [n for n in numbers(sentence) if n.checked]
    keys = {k for k in _claim_names(sentence, mat)[1]}
    return nums, keys


def _shares_anchor(seg: str, nums: list[Num], keys: set[str]) -> bool:
    if any(same_number(n, m) for m in numbers(seg, claim=False) for n in nums):
        return True
    low = seg.lower()
    for k in keys:
        forms = ALIASES.get(k, (k,))
        if any((f in seg) if re.search(r"[\u4e00-\u9fff]", f) else (f.lower() in low or _compact(f) in _compact(low))
               for f in forms):
            return True
    return False


def check_causal(sentence: str, mat: Material) -> list[Issue]:
    """A cause stated in the sentence ("因为", "导致", "due to") must be stated in the sources too: some source sentence
    that shares a number or a name with it must also use a causal connective. A sentence with nothing to anchor it
    (no number or name the source has) cannot be checked here and passes."""
    text = norm(sentence)
    m = next((m for m in _CAUSAL.finditer(text)
              if not re.search(r"(?:未|不|没有|并非|并未|not|n't)\s?$", text[max(0, m.start() - 4):m.start()], re.I)), None)
    if not m:
        return []  # no cause stated ("未归因于特定攻击者" states that none was named)
    nums, keys = _anchors(text, mat)
    if not nums and not keys:
        return []
    spans = _sentences(mat.text)
    for i, (a, b) in enumerate(spans):
        if not _shares_anchor(mat.text[a:b], nums, keys):
            continue
        # the cause may sit in the sentence itself or the one right after ("…rose 5%. The gain came on strong demand")
        nxt = mat.text[spans[i + 1][0]:spans[i + 1][1]] if i + 1 < len(spans) else ""
        if _CAUSAL_LOOSE.search(mat.text[a:b]) or _CAUSAL_LOOSE.search(nxt):
            return []
    return [Issue("cause", m.group(0), "the sources do not state this cause")]


def check_attribution(sentence: str, mat: Material) -> list[Issue]:
    """"X 称…", "X said…": the sources must have X saying something (a source sentence with X and a reporting verb or
    a quote mark), or be X's own publication (X named in the headline or the outlet lines). Only names the checker can
    resolve are tested; outlets in an attribution ("据路透报道") are left alone."""
    text = norm(sentence)
    issues = []
    lines = mat.text.split("\n")
    # the headline, then "Outlet: headline" lines: is the source X's own blog, release or post?
    head = " ".join([lines[0], *(ln.split(": ", 1)[0] for ln in lines[1:7] if len(ln) < 160)]).lower()
    for w, pos in latin_names(text) + [(m.group(0), m.start()) for m in _zh_aliases(text)]:
        end = pos + len(w)
        if not _SAYS_AFTER_NAME.match(text, end) or w.lower() in _MEDIA or w.lower() in _NOT_SPEAKERS:
            continue
        key = ALIAS_INDEX.get(w.lower(), _compact(w))
        forms = ALIASES.get(key, (w,))
        if not any(mat._has_form(f) for f in forms):
            continue  # a missing name is reported by check_names
        if any((f in head) if re.search(r"[\u4e00-\u9fff]", f) else f.lower() in head for f in forms):
            continue  # the source is X's own blog, release or post
        spans = _sentences(mat.text)
        if not any(_shares_anchor(mat.text[a:b], [], {key}) for a, b in spans):
            continue  # matched only as an acronym or in another form: cannot locate the speaker, so not tested
        said = False
        for i, (a, b) in enumerate(spans):  # X with a reporting word or a quote in its sentence, or a quote right after
            seg = mat.text[a:b]
            nxt = mat.text[spans[i + 1][0]:spans[i + 1][1]].lstrip() if i + 1 < len(spans) else ""
            if _shares_anchor(seg, [], {key}) and (_SAY_ANY.search(seg) or nxt[:1] in "\"“「") \
                    and not re.search(r"(?i)declined to comment|拒绝置评", seg):
                said = True
                break
        if not said:
            issues.append(Issue("attribution", w, "the sources do not quote or cite this speaker"))
    return issues


def check_sentence(sentence: str, mat: Material, bind: bool = True, facts: bool = True) -> list[Issue]:
    """All checks. facts=False for editorial judgment (why it matters, the lede): causes and attributions are the
    writer's analysis there, not claims about what the sources say."""
    issues = check_numbers(sentence, mat, bind) + check_names(sentence, mat)
    if facts and not issues:
        issues += check_attribution(sentence, mat) + check_causal(sentence, mat)
    return issues


def numbers_supported(text: str, mat: Material, bind: bool = False) -> bool:
    return not check_numbers(text, mat, bind)


# ------------------------------------------------------------------ quotes

_NEGATORS = {"not", "no", "never", "nor", "cannot", "none", "nothing", "neither"}
_ELLIPSIS = re.compile(r"\.{3,}|…+|\[[^\]]*\]")


def _seq_found(words: list[str], hay: list[str]) -> bool:
    """`words` occurs in `hay` in order, allowing one slip (a changed, added or missing word) per twelve words."""
    n = len(words)
    if n == 0:
        return True
    budget = n // 12
    if budget == 0:
        first = words[0]
        return any(hay[i] == first and hay[i:i + n] == words for i in range(len(hay) - n + 1))
    for i in range(len(hay)):
        if hay[i] != words[0] and (i + 1 >= len(hay) or hay[i + 1] != words[1 if n > 1 else 0]):
            continue
        window = hay[i:i + n + budget]
        sm = SequenceMatcher(None, words, window, autojunk=False)
        if n - sum(b.size for b in sm.get_matching_blocks()) > budget:
            continue
        changed = [w for tag, a1, a2, b1, b2 in sm.get_opcodes() if tag != "equal" for w in words[a1:a2] + window[b1:b2]
                   if b2 < len(window) or tag != "insert"]
        if not any(w in _NEGATORS or w.endswith("n't") for w in changed):
            return True
    return False


def quote_supported(quote: str, mat: Material) -> bool:
    """The quote (or, for a translated quote, the original in parentheses) appears in the source: every word in order;
    pieces joined by "…" may be apart. A short quote must match exactly."""
    q = norm(quote)
    orig = re.findall(r"[（(]([A-Za-z][^）)]{8,})[）)]", q)
    probe = orig[0] if orig else q
    # pieces joined by "…" may be apart; so may whole sentences (a source often splits a quote around "she said")
    pieces = [p for chunk in _ELLIPSIS.split(probe) for p in re.split(r"(?<=[.!?。！？])\s*", chunk) if p.strip()]
    if not pieces:
        return False
    if re.search(r"[A-Za-z]", probe) and not re.search(r"[\u4e00-\u9fff]", probe):
        for p in pieces:
            words = re.findall(r"[a-z0-9']+", p.lower())
            if words and not _seq_found(words, mat.words):
                return False
        return True
    for p in pieces:
        c = re.sub(r"[\W_]+", "", p)
        if c and c not in mat.compact_cjk:
            return False
    return True


def speaker_supported(speaker: str, mat: Material) -> bool:
    """Latin-script and well-known names in the speaker line appear in the source. A speaker written only in Chinese
    with no known form cannot be checked and passes."""
    missing, _ = _claim_names(norm(speaker), mat, strict=True)
    return not missing


# ------------------------------------------------------------------ evidence: which source sentence supports this one

_EN_STOP = {"the", "a", "an", "of", "to", "in", "on", "for", "and", "or", "is", "are", "was", "were", "it", "its", "that",
            "this", "with", "by", "as", "at", "from", "be", "has", "have", "had", "will", "would", "said", "says", "new"}


def _grams(text: str) -> set[str]:
    """Content units for overlap: Chinese character pairs and English words, lowercased."""
    t = text.lower()
    out = {w for w in re.findall(r"[a-z][a-z0-9'-]+", t) if w not in _EN_STOP and len(w) > 2}
    for run in re.findall(r"[一-鿿]+", t):
        out |= {run[i:i + 2] for i in range(len(run) - 1)}
    return out


@dataclass
class Evidence:
    text: str     # the source sentence, trimmed
    start: int    # offsets in the normalized material text
    end: int
    score: float


def evidence(sentence: str, mat: Material, limit: int = 220) -> Evidence | None:
    """The source sentence that best supports `sentence`: shared numbers (by value) weigh most, then names, then word
    overlap. A sentence with a number is only matched to a source sentence with that number. None when nothing scores
    at least 2.5 (on 80 judged pairs from real editions, 89% of the pairs above that support the sentence fully or in
    part). Every source line may serve as evidence."""
    text = norm(sentence)
    nums = [n for n in numbers(text) if n.checked]
    keys = {k for k in _claim_names(text, mat)[1]}
    grams = _grams(text)
    best: Evidence | None = None
    for a, b in _sentences(mat.text):
        seg = mat.text[a:b].strip()
        if len(seg) < 12:
            continue
        snums = numbers(seg, claim=False)
        hits = sum(any(same_number(n, m) for m in snums) for n in nums)
        if nums and not hits:
            continue  # "46%" is not supported by a sentence about 95.5%
        score = 3.0 * hits
        low = seg.lower()
        score += 2.0 * sum(any((f in seg) if re.search(r"[一-鿿]", f) else f.lower() in low
                               for f in ALIASES.get(k, (k,))) for k in keys)
        sg = _grams(seg)
        if grams and sg:
            score += 4.0 * len(grams & sg) / len(grams)
        if score >= 2.5 and (best is None or score > best.score):
            best = Evidence(seg, a, b, round(score, 2))
    if best:
        seg = mat.as_written.get(best.text, best.text)
        best.text = seg if len(seg) <= limit else seg[:limit].rstrip() + "…"
    return best
