"""Replay two versions of FactPack on the same saved days and compare what readers would get.

    python3 scripts/ab_replay.py --base main --test my-branch --date 2026-12-13 --date 2026-12-14 --out ~/ab

Runs on the machine that holds the frozen pools and the model key (it reads $FACTPACK_INSTANCE like any factpack
command, and never sends). Each version is installed from GitHub with uvx, so the checkout in use is never touched.
The base version runs twice: the model is not deterministic, and the gap between its two runs is the noise any
difference has to beat. Writes <out>/<name>/<day>/digest.json, metrics, and <out>/compare.md.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

REPO = "git+https://github.com/Horace-Maxwell/factpack"


def factpack(ref: str, *args: str) -> None:
    cmd = ["uvx", "--refresh", "--from", f"{REPO}@{ref}", "factpack", *args]
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def cards(root: Path, day: str) -> list[dict]:
    p = root / day / "digest.json"
    return json.loads(p.read_text())["cards"] if p.exists() else []


def unconfirmed(c: dict) -> bool:
    return len(c.get("sources") or []) <= 1 and c.get("confidence") != "H"


def summary(root: Path, days: list[str]) -> dict:
    all_cards = [c for d in days for c in cards(root, d)]
    ai = [c for c in all_cards if c.get("section") == "ai"]
    n = max(len(all_cards), 1)
    return {
        "cards": len(all_cards),
        "ai cards": len(ai),
        "single-source share": f"{sum(len(c.get('sources') or []) <= 1 for c in all_cards) / n:.0%}",
        "unconfirmed (one outlet, not official)": f"{sum(map(unconfirmed, all_cards)) / n:.0%}",
        "unconfirmed in AI": f"{sum(map(unconfirmed, ai)) / max(len(ai), 1):.0%}",
        "AI importance, mean": round(sum(float(c.get("importance") or 0) for c in ai) / max(len(ai), 1), 2),
        "cut sentences": sum(len(c.get("dropped_why") or []) for c in all_cards),
    }


def changed(a: Path, b: Path, days: list[str]) -> list[str]:
    """AI stories one version picked and the other didn't (by title), with importance and how confirmed."""
    out = []
    for d in days:
        ta = {c.get("title_zh") or c.get("title"): c for c in cards(a, d) if c.get("section") == "ai"}
        tb = {c.get("title_zh") or c.get("title"): c for c in cards(b, d) if c.get("section") == "ai"}

        def line(c: dict) -> str:
            how = "official" if c.get("confidence") == "H" and len(c.get("sources") or []) <= 1 else \
                  f"{len(c.get('sources') or [])} sources"
            return f"{c.get('importance')} · {how} · {(c.get('title_zh') or c.get('title') or '')[:60]}"
        lost = Counter(unconfirmed(c) for t, c in ta.items() if t not in tb)
        out.append(f"\n### {d}: base only {len(set(ta) - set(tb))} ({lost[True]} unconfirmed), "
                   f"test only {len(set(tb) - set(ta))}\n")
        out += [f"- base only: {line(c)}" for t, c in ta.items() if t not in tb]
        out += [f"- test only: {line(c)}" for t, c in tb.items() if t not in ta]
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--base", default="main")
    ap.add_argument("--test", required=True)
    ap.add_argument("--date", action="append", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--compare-only", action="store_true", help="skip the replays, rewrite compare.md")
    a = ap.parse_args()
    out = Path(a.out).expanduser()
    runs = {"base": a.base, "base-again": a.base, "test": a.test}
    if not a.compare_only:
        for name, ref in runs.items():
            dates = [x for d in a.date for x in ("--date", d)]
            factpack(ref, "replay", *dates, "--out", str(out / name), "--label", f"{name} ({ref})")
    rows = {name: summary(out / name, a.date) for name in runs}
    keys = list(rows["base"])
    md = [f"# {a.test} against {a.base}, {len(a.date)} days: {', '.join(a.date)}\n",
          "| | " + " | ".join(f"{n} ({r})" for n, r in runs.items()) + " |", "|---" * (len(runs) + 1) + "|"]
    md += [f"| {k} | " + " | ".join(str(rows[n][k]) for n in runs) + " |" for k in keys]
    md.append("\n## Noise: base against base-again")
    md += changed(out / "base", out / "base-again", a.date)
    md.append("\n## Change: base against test")
    md += changed(out / "base", out / "test", a.date)
    (out / "compare.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[: len(keys) + 3]))
    print(f"\nwritten: {out / 'compare.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
