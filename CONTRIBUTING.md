# Contributing

Thanks for helping make FactPack better. [COMPASS.md](COMPASS.md) says what it is for, where it is going and what is
open to invention; add an idea under its Proposals.

## Setup

```bash
uv sync
uv run pytest -q
uv run ruff check src tests
```

## The one rule: measure it

Changes to selection, prompts, clustering, grounding or sources change what readers see, so they need numbers.

The maintainer's frozen pools contain private brief content and are not published, so you replay your own days. Every `factpack daily` run saves that day's input as `data/out/<day>/pool.json.gz` (plus the extracted article text in `texts.json.gz`). Run `daily` on a few days first (no `--send` needed), then:

1. Replay at least two of your days with the current `main` and with your branch:
   `uv run factpack replay --date D1 --date D2 --out eval/runs/<name> --label "<name>"`
2. Run `factpack eval metrics` and `factpack eval recall` on both, and paste the summary tables into the PR.
   Recall needs a golden-day label file for the day; if you label a day of your own, follow the format in [eval/golden/README.md](eval/golden/README.md).
   `python3 scripts/ab_replay.py --base main --test <branch> --date D1 --date D2 --out <dir>` does both steps for a
   pushed branch, runs `main` twice to show the model's own noise, and writes `compare.md`.
3. For larger changes, also run a blinded A/B (`pairwise-prepare` → judge → `pairwise-score`).

Merge rule (same as [eval/README.en.md](eval/README.en.md)): B wins ≥ 60% of the decided blinded comparisons (ties excluded), and no tracked metric regresses: must-cover recall, the unsupported-sentence rate, unlabelled cross-day repeats and the single-source share.

A change that trades one of these for something better on purpose can still merge: say what it costs and what it buys,
and the maintainer decides.

`eval/runs/` holds fetched article text and private content. It is git-ignored; don't commit it.

## Adding sources

Add entries to the right `src/factpack/defaults/sources*.yaml`. Each needs `id`, `name`, `url`, `section`, `tier` and `lang`; give `kind` if it isn't RSS. Prefer official feeds and APIs.

A source must be fetchable under the site's terms and its robots.txt. FactPack sends one honest User-Agent that names the project and respects robots.txt for article pages; don't add sources that need logins, bypass anti-bot measures, or work only with a spoofed browser User-Agent.

## README images

The images in `docs/assets/` are rendered from HTML sources in `docs/assets/src/` (macOS with Google Chrome):
`sh docs/assets/src/render.sh`. The terminal animation is generated from a real `factpack demo` run, so it updates
itself when the demo output changes.

## Style

Small, focused PRs. Keep modules cohesive, match the surrounding code, and add a test for new behaviour.
