"""`factpack check`: run FactPack's guards on any AI-written text against the sources it claims to summarize.

The same deterministic checks the pipeline applies to its own cards (grounding.py):
- every number must appear in the sources with the same value, kind and currency (12 亿 = 1.2 billion = $1.2bn, but
  48% is not 48 and $1.2bn is not ¥1.2bn), and where the sentence ties it to a metric, a direction or a company, the
  sources must not tie it to a different one; dates, ranks and lone digits that count nothing are not checked;
- names in Latin script, and well-known names in Chinese, must appear in the sources;
- quoted passages must appear in a source word for word;
- mentions, links and markup are reported (they would be stripped before publishing).

It does not judge claims without numbers, names or quotes. Use it on a summary, a newsletter draft or an agent's answer.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from .grounding import SENT_SPLIT, Material, check_attribution, check_causal, check_names, check_numbers, evidence, quote_supported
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
    unsupported_names: list[str] = field(default_factory=list)
    reasons: list[str] = field(default_factory=list)
    markup: list[str] = field(default_factory=list)
    evidence: str = ""  # the source sentence that supports it, for a sentence that passed


def sentences(text: str) -> list[str]:
    out = []
    for line in text.splitlines():
        out += [s for s in SENT_SPLIT.split(line) if s.strip()]
    return out


def check_text(text: str, sources: list[str]) -> dict[str, Any]:
    """Check `text` against the source texts. Returns {ok, checked, flagged, sentences: [...], clean_text}."""
    mat = Material("\n".join(sources))
    rows = []
    for s in sentences(text):
        quotes = QUOTE_RE.findall(s)
        bare = QUOTE_RE.sub(" ", s)  # names and numbers inside a quote are checked by the quote match itself
        num_issues, name_issues = check_numbers(bare, mat), check_names(bare, mat)
        if not (num_issues or name_issues):
            name_issues = check_attribution(bare, mat) + check_causal(bare, mat)
        bad_quotes = [q for q in quotes if not quote_supported(q, mat)]
        markup = [label for label, rx in MARKUP if rx.search(s)]
        reasons = [f"{i.item}: {i.why}" for i in num_issues + name_issues] + [f"quote: {q[:40]}" for q in bad_quotes]
        ok = not (num_issues or name_issues or bad_quotes)
        ev = evidence(bare, mat) if ok else None
        rows.append(Sentence(s.strip(), ok, [i.item for i in num_issues], bad_quotes,
                             [i.item for i in name_issues if i.what == "name"], reasons, markup, ev.text if ev else ""))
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
        for why in r.get("reasons", []):
            if not why.startswith("quote: "):
                out.append(c("2", f"    {why}"))
        if r["untraced_quotes"]:
            out.append(c("2", f"    quote not found in the sources: {'; '.join(q[:60] for q in r['untraced_quotes'])}"))
        if r["markup"]:
            out.append(c("2", f"    would be stripped: {', '.join(r['markup'])}"))
    verdict = c("32", "all sentences supported") if report["ok"] else c("31", f"{report['flagged']} of {report['checked']} sentences flagged")
    out += ["", f"{verdict} · {report['markup']} with mentions/links/markup"]
    return "\n".join(out)
