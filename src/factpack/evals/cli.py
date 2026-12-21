"""`factpack eval …` subcommands."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from ..config import ROOT

GOLDEN = ROOT / "eval" / "golden"  # in a source checkout; pass --golden otherwise


def _archive_days() -> Path | None:
    """Default D±1 context for recall: the archive repo's v3/days, if an archive is configured."""
    try:
        from ..archive import load_config
        from ..config import load
        d = load_config(load()).repo / "v3" / "days"
        return d if d.exists() else None
    except Exception:
        return None


def add_parser(sub: argparse._SubParsersAction) -> None:
    ev = sub.add_parser("eval", help="score digests: metrics, recall, claim audit, A/B (see eval/README.md)")
    es = ev.add_subparsers(dest="eval_cmd", required=True)

    m = es.add_parser("metrics", help="deterministic metrics for digests (archive tree, out tree or files)")
    m.add_argument("paths", nargs="+")
    m.add_argument("--days", help="comma-separated YYYY-MM-DD (default: all loaded)")
    m.add_argument("--history", nargs="*", default=[], help="extra digests used only as repeat history")
    m.add_argument("--out", help="write metrics.json + metrics.md here")

    r = es.add_parser("recall", help="must-include recall against eval/golden labels")
    r.add_argument("paths", nargs="+")
    r.add_argument("--golden", default=str(GOLDEN))
    r.add_argument("--context", nargs="*", default=None, help="digests for D±1 boundary days (default: archive)")
    r.add_argument("--adjudicated", help="adjudicated.json from a judge")
    r.add_argument("--prepare", help="write adjudication tasks to this dir and stop")
    r.add_argument("--out")

    cp = es.add_parser("claims-prepare", help="sample cards, fetch their sources, write judge tasks")
    cp.add_argument("paths", nargs="+")
    cp.add_argument("--days", required=True)
    cp.add_argument("--per-day", type=int, default=8)
    cp.add_argument("--seed", type=int, default=7)
    cp.add_argument("--out", required=True)
    cr = es.add_parser("claims-recheck", help="re-judge flagged sentences of cards with sources the judge did not see")
    cr.add_argument("dir")
    cr.add_argument("paths", nargs="+", help="the digests the tasks were built from")
    cs = es.add_parser("claims-score", help="score judged claim tasks")
    cs.add_argument("dir")

    g = es.add_parser("guards", help="grounding guards: cuts on published cards and planted errors caught")
    g.add_argument("paths", nargs="+")
    g.add_argument("--days", help="comma-separated YYYY-MM-DD (default: all loaded)")
    g.add_argument("--seed", type=int, default=7)
    g.add_argument("--out", required=True, help="writes guards.json, guards.md and the fetched sources (keep private)")

    sp = es.add_parser("guards-semantic-prepare", help="tasks for the optional semantic check, in its production prompt")
    sp.add_argument("paths", nargs="+")
    sp.add_argument("--days")
    sp.add_argument("--out", required=True)
    ss = es.add_parser("guards-semantic-score", help="score judged semantic-check tasks")
    ss.add_argument("dir")

    pp = es.add_parser("pairwise-prepare", help="blinded A/B tasks for two digest versions")
    pp.add_argument("--a", nargs="+", required=True)
    pp.add_argument("--b", nargs="+", required=True)
    pp.add_argument("--days", help="default: all days present in both")
    pp.add_argument("--seed", type=int, default=7)
    pp.add_argument("--out", required=True)
    ps = es.add_parser("pairwise-score", help="score judged A/B tasks")
    ps.add_argument("dir")


def _write(out: str | None, name: str, data: dict[str, Any], md: str) -> None:
    if out:
        d = Path(out)
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
        (d / f"{name}.md").write_text(md + "\n")
    print(md)


def _days(s: str | None) -> list[str] | None:
    return [x.strip() for x in s.split(",") if x.strip()] if s else None


def _need(digests: dict[str, Any], paths: list[str]) -> None:
    if not digests:
        raise SystemExit(f"no digests found under {', '.join(map(str, paths))} "
                         "(expected digest.json files or an archive tree with v3/days/)")


def run(args: argparse.Namespace) -> int:
    from . import claims, guards, pairwise, recall, report
    from .data import load_digests
    from .metrics import evaluate
    cmd = args.eval_cmd
    if cmd == "metrics":
        from ..config import load
        try:
            st = load()
            quotas = {s["key"]: s.get("quota", 0) for s in st.sections}
            n_subs = len(st.subsections("ai"))
        except Exception:
            quotas, n_subs = None, None
        digests = load_digests(args.paths)
        _need(digests, args.paths)
        history = load_digests(args.history) if args.history else {}
        res = evaluate({**history, **digests}, _days(args.days) or sorted(digests), quotas, n_subs)
        _write(args.out, "metrics", res, report.metrics_md(res["summary"]))
        return 0
    if cmd == "recall":
        digests = load_digests(args.paths)
        _need(digests, args.paths)
        ctx_paths = args.context if args.context is not None else [p for p in [_archive_days()] if p]
        context = load_digests(ctx_paths) if ctx_paths else {}
        labels = recall.load_labels(Path(args.golden))
        if args.prepare:
            paths = recall.prepare_adjudication(labels, digests, Path(args.prepare), context)
            print(json.dumps({"tasks": [str(p) for p in paths]}, ensure_ascii=False))
            return 0
        adj = json.loads(Path(args.adjudicated).read_text()) if args.adjudicated else None
        res = recall.score(labels, digests, context, adj)
        _write(args.out, "recall", res, report.recall_md(res))
        return 0
    if cmd == "claims-prepare":
        res = claims.prepare(load_digests(args.paths), _days(args.days) or [], Path(args.out), args.per_day, args.seed)
        print(json.dumps(res, ensure_ascii=False))
        return 0
    if cmd == "claims-recheck":
        print(json.dumps(claims.prepare_recheck(Path(args.dir), load_digests(args.paths)), ensure_ascii=False))
        return 0
    if cmd == "claims-score":
        res = claims.score(Path(args.dir))
        _write(args.dir, "claims", res, report.claims_md(res))
        return 0
    if cmd == "guards":
        digests = load_digests(args.paths)
        _need(digests, args.paths)
        res = guards.run(digests, _days(args.days) or sorted(digests), Path(args.out), args.seed)
        _write(args.out, "guards", res, guards.report_md(res))
        return 0
    if cmd == "guards-semantic-prepare":
        digests = load_digests(args.paths)
        _need(digests, args.paths)
        print(json.dumps(guards.semantic_prepare(digests, _days(args.days) or sorted(digests), Path(args.out))))
        return 0
    if cmd == "guards-semantic-score":
        print(json.dumps(guards.semantic_score(Path(args.dir)), ensure_ascii=False, indent=1))
        return 0
    if cmd == "pairwise-prepare":
        a, b = load_digests(args.a), load_digests(args.b)
        _need(a, args.a)
        _need(b, args.b)
        days = _days(args.days) or sorted(set(a) & set(b))
        print(json.dumps(pairwise.prepare(a, b, days, Path(args.out), args.seed), ensure_ascii=False))
        return 0
    if cmd == "pairwise-score":
        res = pairwise.score(Path(args.dir))
        _write(args.dir, "pairwise", res, report.pairwise_md(res))
        return 0
    return 2
