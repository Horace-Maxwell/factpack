# Changelog

## 0.2.0 — unreleased

- Run without a server: `.github/workflows/daily-brief.yml` builds and sends the brief every morning in a fork or a
  private copy. State (what was sent, the last 14 days, feed health) lives in the Actions cache, so a re-run never sends
  twice; the schedule keeps itself switched on. Setup guide: `docs/github-actions.md` (and `.zh-CN.md`).
- Delivery to Feishu/Lark, WeCom (企业微信) and DingTalk group bots, with optional signing; messages are split to each
  bot's size limit.
- `FACTPACK_DELIVERY` switches channels on from the environment; `FACTPACK_LANGUAGE`, `FACTPACK_TIMEZONE` and
  `FACTPACK_RSSHUB_URL` override settings. An explicit `enabled: false` in settings still wins.
- `factpack send-test` sends one short test message to every enabled channel.
- Chat footers and the alert/attachment lines follow the output language.
- The Pages and PyPI release workflows no longer run in forks.

## 0.1.0 — 2026-12-01

First public release. The engine has produced a daily brief in production since 2026-10-15.

- Editorial pipeline: triage → editor-in-chief → code-enforced quotas → cards → grounding checks → cover.
- `factpack demo`: the real pipeline on fictional news, offline and without an API key; checks that every planted
  mistake (invented number, wrong headline, misquote, prompt injection) is caught. Also runs in CI as the end-to-end test.
- Frozen daily pools and `factpack replay` for reproducible comparisons.
- `factpack check`: the guards as a standalone tool for any AI-written text, with `--json` output and exit codes
  (0 pass, 3 flagged, 1 bad input); also `factpack.check.check_text` from Python.
- Agent skill (`skills/factpack/SKILL.md`) with Claude Code and Codex plugin manifests.
- Live demo site (GitHub Pages), rebuilt from `factpack demo` on every push, in English and Chinese.
- English output (preview): `output.language: en` switches labels, section names, length caps and the model
  instruction; English sentences are checked one at a time. `factpack demo` defaults to English (`--lang zh` for Chinese).
- Evaluation harness: deterministic metrics, recall against blind golden days, claim audit, blinded A/B.
- Instance overlay: public defaults in the repo, private settings and evolve state elsewhere; LLM keys from the environment.
- Safety: one honest User-Agent, robots.txt for article pages, per-host limits, SSRF-safe fetching, exact-host token
  handling, untrusted-data prompts and sanitized model output, quarantined source discovery, broader archive scrubbing.
- Robustness: account failures stop the run (no edition of empty cards), LLM replies are shape-checked with split retries,
  number grounding compares values with scale words at token boundaries, `daily` is locked and idempotent.
- Delivery: Discord webhooks and Telegram built in; OpenClaw (Discord/WhatsApp) optional.
- Packaging: defaults and prompts ship in the wheel; `factpack status`, `--version`.
