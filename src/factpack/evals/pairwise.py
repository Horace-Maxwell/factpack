"""Blinded A/B comparison of two digest versions on the same days.

prepare() writes, per day, two tasks with the versions shown as X/Y in both orders (position bias cancels out)
and keeps the X/Y → A/B mapping in key.json, which the judge must not read. score() reads results/<task>.json.
Ship rule used in eval/README.md: B wins ≥60% of decided comparisons and no deterministic metric regresses.
"""
from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

from .data import Digest

RUBRIC = ("coverage", "accuracy", "non_redundancy", "insight", "writing", "balance")

INSTRUCTIONS = """# 早报 A/B 盲评

每个 `tasks/*.json` 是同一天的两份早报（X、Y），读者是重度关注 AI 的技术型投资人/开发者，早上用几分钟扫一遍。
不要猜哪份是新版本。按下列维度各打 1–5 分，再给总判断：

- coverage：当天真正重要的事有没有覆盖，AI 是否为主体
- accuracy：有无可疑数字、张冠李戴、夸大（凭材料内的一致性判断，不用外部知识）
- non_redundancy：同一事件是否重复、旧闻是否重发
- insight：why/判断是否具体、有信息量，而不是套话
- writing：简洁、像人话、标题信息密度
- balance：版块与子栏目分配是否合理

结果写到 `results/<同名>.json`：
```json
{"winner": "X|Y|tie", "scores": {"X": {"coverage": 4, "accuracy": 4, "non_redundancy": 5, "insight": 3, "writing": 4, "balance": 4},
                                  "Y": {"...": 0}}, "reasons": "≤80字"}
```
"""


def render_compact(d: Digest) -> str:
    """What the reader actually reads, minus links and metadata."""
    lines = [f"今日主题：{d.get('theme', '')}", f"AI 一句话：{d.get('ai_theme', '')}", ""]
    by_id = {c["id"]: c for c in d.get("cards", [])}
    if d.get("guide"):
        lines.append("【一分钟版】")
        lines += [f"- {by_id.get(g.get('id'), {}).get('title_zh', '')}：{g.get('judgment', '')}" for g in d["guide"]]
        lines.append("")
    sec = None
    for c in d.get("cards", []):
        head = c.get("subsection_name") or c.get("section")
        if head != sec:
            lines.append(f"【{head}】")
            sec = head
        tag = "（延续）" if c.get("followup") else ""
        lines.append(f"- {tag}{c.get('title_zh', '')}｜{c.get('body', '')}｜为什么重要：{c.get('why', '')}")
    wrap = d.get("wrap") or {}
    if wrap.get("take"):
        lines += ["", f"【今日判断】{wrap['take']}"]
    return "\n".join(lines)


def prepare(a: dict[str, Digest], b: dict[str, Digest], days: list[str], out_dir: Path, seed: int = 7) -> dict[str, Any]:
    (out_dir / "tasks").mkdir(parents=True, exist_ok=True)
    (out_dir / "results").mkdir(exist_ok=True)
    (out_dir / "INSTRUCTIONS.md").write_text(INSTRUCTIONS)
    rng = random.Random(seed)
    key: dict[str, dict[str, str]] = {}
    for day in [d for d in days if d in a and d in b]:
        for order in ("ab", "ba"):
            tid = f"{rng.getrandbits(32):08x}"  # opaque: the file name must not reveal day order or version
            x, y = (a[day], b[day]) if order == "ab" else (b[day], a[day])
            key[tid] = {"day": day, "X": order[0].upper(), "Y": order[1].upper()}
            (out_dir / "tasks" / f"{tid}.json").write_text(json.dumps(
                {"task": tid, "X": render_compact(x), "Y": render_compact(y)}, ensure_ascii=False, indent=1))
    (out_dir / "key.json").write_text(json.dumps(key, indent=1))
    return {"tasks": len(key), "days": sorted({v["day"] for v in key.values()})}


def score(out_dir: Path) -> dict[str, Any]:
    key = json.loads((out_dir / "key.json").read_text())
    per_day: dict[str, list[str]] = {}
    dims = {"A": {k: [] for k in RUBRIC}, "B": {k: [] for k in RUBRIC}}
    missing = 0
    for tid, k in key.items():
        rf = out_dir / "results" / f"{tid}.json"
        if not rf.exists():
            missing += 1
            continue
        r = json.loads(rf.read_text())
        w = str(r.get("winner", "tie"))
        per_day.setdefault(k["day"], []).append(k[w] if w in ("X", "Y") else "tie")
        for pos in ("X", "Y"):
            for dim, v in (r.get("scores", {}).get(pos) or {}).items():
                if dim in RUBRIC and isinstance(v, (int, float)):
                    dims[k[pos]][dim].append(v)
    outcomes = [o for v in per_day.values() for o in v]
    decided = [o for o in outcomes if o != "tie"]
    consistent = sum(len(v) == 2 and v[0] == v[1] for v in per_day.values())
    return {
        "comparisons": len(outcomes), "missing": missing,
        "b_win_rate": round(sum(o == "B" for o in decided) / len(decided), 3) if decided else None,
        "b_score": round((sum(o == "B" for o in outcomes) + 0.5 * outcomes.count("tie")) / len(outcomes), 3) if outcomes else None,
        "ties": outcomes.count("tie"),
        "order_consistent_days": f"{consistent}/{len(per_day)}",
        "rubric_mean": {v: {d: round(sum(x) / len(x), 2) if x else None for d, x in dims[v].items()} for v in ("A", "B")},
        "per_day": per_day,
    }
