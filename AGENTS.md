# AGENTS.md

Guidance for AI coding agents (Claude Code, Codex, Cursor, …) working in this repository.

**Read [COMPASS.md](COMPASS.md) first**: what FactPack is for, how it fits together, the few fixed points, what is open
to invention, and what comes next. This file is the practical part: commands, layout and rules. Before you call a change
done, ask whether it made anything in COMPASS.md untrue or taught something the next agent should know, and update it in
the same change.

## Setup and checks

```bash
uv sync
uv run ruff check src tests
uv run pytest -q
uv run factpack demo          # end-to-end, offline, no key: must print "6/6 guards held"
uv run factpack demo --lang zh
```

All of them must pass before you call a change done.

## Layout

- `src/factpack/`: the package. The map of its modules is in [COMPASS.md](COMPASS.md), generated from their docstrings;
  a new module needs a docstring and a place in `scripts/compass.py`.
- `src/factpack/reader/`: the app (`factpack open`). `__init__.py` builds its files and serves them; `app/` is plain HTML,
  CSS and JavaScript, with no build step and no outside request. Story text is only ever set as text, never as HTML.
- `src/factpack/defaults/`: shipped settings, the source catalog and prompts. A user's own settings live in their
  instance directory (`$FACTPACK_INSTANCE`), never here.
- `scripts/compass.py`: rewrites the generated part of COMPASS.md and checks the rest (the tests run it too).
- `eval/`: golden days, the baseline report and the eval harness docs. `eval/runs/` is git-ignored.
- `skills/factpack/SKILL.md`: the agent skill (source of truth for agent-facing usage); `.claude-plugin/` and
  `.codex-plugin/` package it.
- `docs/assets/src/`: sources of the README images; `sh docs/assets/src/render.sh` re-renders them.
- `.github/workflows/daily-brief.yml`: the no-server daily run for forks (guide: `docs/github-actions.md`); it is
  guarded to never run in the upstream repo.
- `site/`: the live demo site. `uv run python site/build.py _site` runs the real demo (en + zh) and writes a page with
  the app beside it; `.github/workflows/pages.yml` deploys it to GitHub Pages on every push to main.

## Rules

- Guards are deterministic code. Don't weaken a check to make a test pass; add a test for the case instead.
- Model output is untrusted: it goes through `clean_llm_text` and the grounding checks before anything is published.
- Changes to selection, prompts, clustering or grounding need an eval run (see CONTRIBUTING.md). For the guards,
  `factpack eval guards` reports cuts on published cards and planted errors caught; a rule that cuts correct
  sentences gets a test in `tests/test_grounding.py` along with the fix.
- Network code uses `factpack.net` (public hosts only, robots.txt, per-host limits). Never send a credential to a
  host matched by substring.
- No real collected news in this repository: no digests, cards or archive content. The demo uses fictional
  publishers on `.example` domains.
- Keep plugin and skill versions equal to `pyproject.toml` (a test checks this). A new minor version also needs
  COMPASS.md reread and its review line updated; the tests fail until it is.
