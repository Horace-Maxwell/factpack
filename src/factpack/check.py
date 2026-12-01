"""`factpack check`: run FactPack's guards on any AI-written text against the sources it claims to summarize.

The same deterministic checks the pipeline applies to its own cards:
- every number must appear in the sources, compared by value (12 亿 = 1.2 billion = $1.2bn); dates and lone digits
  are not checked;
- quoted passages must be traceable to a source;
- mentions, links and markup are reported (they would be stripped before publishing).

It does not judge claims without numbers or quotes. Use it on a summary, a newsletter draft or an agent's answer.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from .editorial import SENT_SPLIT, _numbers, _trivial, number_supported
from .text import clean_llm_text

QUOTE_RE = re.compile(r"[“\"「『]([^”\"」』]{12,})[”\"」』]")
MARKUP = [("mass mention", re.compile(r"@(?:everyone|here)\b", re.I)), ("link", re.compile(r"(?:https?://|www\.)\S+", re.I)),
          ("mention or tag", re.compile(r"<[@#/!A-Za-z][^<>]{0,200}>")), ("code", re.compile(r"```"))]


@dataclass
class Sentence:
    text: str
    ok: bool
    unsupported_numbers: list[str] = field(default_factory=list)
    untraced_quotes: list[str] = field(default_factory=list)
    markup: list[str] = field(default_factory=list)


def _quote_found(q: str, material: str, mat_words: str) -> bool:
    words = re.findall(r"[A-Za-z']+", q)
    if len(words) >= 5:
        return " ".join(words[:5]).lower() in mat_words
    return q.strip()[:12] in material


def sentences(text: str) -> list[str]:
    out = []
    for line in text.splitlines():
        out += [s for s in SENT_SPLIT.split(line) if s.strip()]
    return out


def check_text(text: str, sources: list[str]) -> dict[str, Any]:
    """Check `text` against the source texts. Returns {ok, checked, flagged, sentences: [...], clean_text}."""
    material = "\n".join(sources)
    mat = _numbers(material)
    mat_words = " ".join(re.findall(r"[A-Za-z']+", material)).lower()
    rows = []
    for s in sentences(text):
        bad_nums = [tok + (" (scaled)" if val is not None else "") for tok, val, after in _numbers(s)
                    if not _trivial(tok, val, after) and not number_supported(tok, val, mat)]
        bad_quotes = [q for q in QUOTE_RE.findall(s) if not _quote_found(q, material, mat_words)]
        markup = [label for label, rx in MARKUP if rx.search(s)]
        rows.append(Sentence(s.strip(), not (bad_nums or bad_quotes), bad_nums, bad_quotes, markup))
    kept = " ".join(clean_llm_text(r.text) for r in rows if r.ok)
    return {"ok": all(r.ok and not r.markup for r in rows), "checked": len(rows),
            "flagged": sum(not r.ok for r in rows), "markup": sum(bool(r.markup) for r in rows),
            "sentences": [asdict(r) for r in rows], "clean_text": kept}


def load_source(ref: str, respect_robots: bool = True) -> str:
    """A local file's text, or an article fetched like the pipeline does (robots.txt, public hosts only)."""
    if ref.startswith(("http://", "https://")):
        from .editorial import extract_text
        text, title = extract_text(ref, respect_robots=respect_robots)
        if not text:
            raise ValueError(f"could not read article text from {ref} (blocked by robots.txt, not HTML, or unreachable)")
        return f"{title}\n{text}"
    return Path(ref).expanduser().read_text(encoding="utf-8")


def render(report: dict[str, Any], color: bool = False) -> str:
    def c(code: str, s: str) -> str:
        return f"\033[{code}m{s}\033[0m" if color else s

    out = []
    for r in report["sentences"]:
        mark = c("32", "✓") if r["ok"] else c("31", "✗")
        out.append(f"{mark} {r['text']}")
        if r["unsupported_numbers"]:
            out.append(c("2", f"    number not in any source: {', '.join(r['unsupported_numbers'])}"))
        if r["untraced_quotes"]:
            out.append(c("2", f"    quote not found in the sources: {'; '.join(q[:60] for q in r['untraced_quotes'])}"))
        if r["markup"]:
            out.append(c("2", f"    would be stripped: {', '.join(r['markup'])}"))
    verdict = c("32", "all sentences supported") if report["ok"] else c("31", f"{report['flagged']} of {report['checked']} sentences flagged")
    out += ["", f"{verdict} · {report['markup']} with mentions/links/markup"]
    return "\n".join(out)
