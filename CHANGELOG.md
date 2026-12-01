# Changelog

## 0.2.2 — 2026-12-01

- **Google News links resolve again when Google rate-limits.** Decoding a Google News link first reads the
  `news.google.com/rss/articles/…` page (the form the feeds link to), then `news.google.com/articles/…`. Google often
  answers the second with HTTP 429, which left those sources as Google News redirects in the brief.

## 0.2.1 — 2026-12-01

- **Per-source fetch options.** A source can set its own `user_agent`, and `fetcher: curl` to be fetched with the curl
  binary. The two CISA feeds use it again: they reject Python's TLS handshake, so 0.2.0 got HTTP 403 for them.
- **A local RSSHub is no longer held to `fetch.per_host` (2).** That limit is for other people's servers; RSSHub
  routes are capped by the local concurrency (6) instead.
- **Links in chat messages drop tracking parameters** (`utm_*`, `fbclid`, ...); scheme, host and path stay as
  published.
- **Google News decoding uses `fetch.user_agent`** like the rest of the fetches.
- **`deploy/macos`:** after delivery, a failed step (evolve, archive, reports) is retried on the next two calls, without
  repeating the steps that worked. Evolve's state is committed when the instance is a subdirectory of a git repo, not
  only its root. New opt-in `FACTPACK_UPDATE=release` moves the checkout to the newest release tag once a day, after
  delivery, and goes back if the new version fails to start.

## 0.2.0 — 2026-12-01

- **The daily run recovers by itself.** New `factpack run`, meant to be called every 5 minutes: each call checks whether
  today's brief is delivered and takes the next step (build, hold until `delivery.send_at`, send). A reboot, a long
  sleep or a network outage needs no special case: the first call once the machine and the network are back finishes
  the day. Before, a run missed after the last fixed time slot (for example a network that came back at noon) was not
  retried.
  - Backoff by kind of failure (network, sources, model account, configuration, delivery); one alert when the brief
    is overdue and one when the day is given up (`schedule.give_up_at`), never one per retry.
  - A brief sent more than 30 minutes late says so at the top, with the reason.
  - A run stuck past `schedule.max_run_min` is stopped by the next call.
  - Optional outside check (`monitoring.heartbeat_url`, Healthchecks.io-compatible) for a machine that is off.
  - `factpack schedule install|show|uninstall`: a launchd agent on macOS, a systemd user timer (`Persistent=true`) on
    Linux. `factpack doctor`: checks the scheduler, sleep, restart after power loss, automatic login vs FileVault,
    disk, network, key and channels, and prints fixes. `factpack status` now includes the next step and when.
  - FactPack reads `<instance>/.env` (or `$FACTPACK_HOME/.env`), so scheduled jobs need no secrets in their definition.
  - The reference macOS deployment (`deploy/macos/`) is one 5-minute job; the separate watchdog is gone.
  - The GitHub Actions workflow runs `factpack run --now` and adds three catch-up runs.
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
