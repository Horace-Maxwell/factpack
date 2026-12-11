# Changelog

## 0.4.0 — 2026-12-11

Receipts, two new guards and an optional semantic check. Measured on the same 8 production days as 0.3 (method and
limits: [eval/README.en.md](eval/README.en.md#guards)).

- **Every fact sentence shows its source.** Each sentence left on a card (headline, body, context, what's next,
  perspectives, the quote) is stored with the source sentence that supports it (`evidence` in the digest) and shown
  under the card in the Markdown edition and on the site. A sentence with a number is only matched to a source
  sentence with the same number. 71% of fact sentences get one; on 80 judged pairs, 79 support the sentence fully or
  in part. `factpack check` returns it too (`evidence` per sentence).
- **Causes and attributions are checked in fact fields.** "因为 / 导致 / due to" needs a source sentence that shares a
  number or a name with the sentence and also states a cause; "X 称 / X said" needs a source sentence where X says
  something, or X's own publication. Not applied to the editor's lines (why it matters, the lede). On published cards
  these cut 5 of 2,009 sentences.
- **Optional semantic check** (`verify.mode: llm`, off by default). Sentences the rules cannot judge (negations, done
  vs planned, causes, who said it, sentences with nothing to anchor them) go to a model with the card's whole source.
  It must quote the source word for word, and code checks the quote; a sentence is cut only on "contradicted" or
  "unsupported", and a failed call changes nothing. With a model judge on 291 sentences, it caught 77–100% of the
  planted errors the rules miss (negation, done ↔ planned, a swapped speaker, an added cause) and cut 4.3% of the real
  sentences it was sent, some of them real mistakes. These rates come from that judge, not yet from DeepSeek.
- **Five new kinds of planted error** in `factpack eval guards`: an added cause, cause and effect swapped, a statement
  put in another party's mouth, a negation, done ↔ planned. The rules catch 92.4% of the 10 earlier kinds (0.3: 92.2%)
  and 23.9% of the new ones, 65.4% of all 2,914; with the semantic check, an estimated 86%.
- New: `factpack eval guards-semantic-prepare` / `guards-semantic-score` build the semantic check's tasks in its
  production prompt and score a judge's answers.

## 0.3.1 — 2026-12-06

Fixes from the first production edition built with 0.3.0 (2026-12-05), where 10 sentences were cut instead of the
usual 3. Two were false alarms, fixed here; the other eight named things or gave numbers that the article text
FactPack could read does not contain. The 8-day guards evaluation is unchanged (92.2% of planted errors caught, 4.1% of sentences cut).

- **List markers and exponents.** A circled list number before a name ("①Kestrel称…") no longer hides the name, and
  `10²⁶` is read as 10^26 instead of 1026. A name may follow a number with no space ("10²⁶FLOPs", "5GW").
- **"one million", "a billion", "one hundred"** are read as numbers, so "100 万 token" matches "one million tokens".
- **The cut note gives the right reason.** It said "number not in any source" for every cut sentence; now it says so
  only when every cut was a number, and "not supported by the sources" otherwise. Each card in the digest JSON has a
  new `dropped_why` list, one reason per dropped sentence ("number: 48%", "name: Acme").

## 0.3.0 — 2026-12-03

The guards were rebuilt (`src/factpack/grounding.py`) so that "checked against its sources" covers more of what a
sentence says, and measured on 8 production days: they caught 92.2% of 1,933 errors planted into published sentences,
against 29.6% for 0.2.2, and would cut 4.1% of published sentences (0.2.2: 3.1%). Method and limits:
[eval/README.en.md](eval/README.en.md#guards).

- **Numbers agree on kind and currency, not only value.** `48%` no longer matches a bare `48`, `2 percentage points`
  no longer matches `2%`, and `$1.2bn` no longer matches `¥1.2bn` (a currency on one side only still matches).
  Basis points convert to points, 成 to percent, 翻倍 to +100%, and the first number of a range takes the second's
  unit ("10-20%"). Chinese numerals (十二亿, 三成, 两倍) and English number words ("three", "tripled") are read.
- **A number must be about the same thing.** When the sentence ties a number to a metric (revenue, profit, users,
  deaths…), a direction (rose, fell) or a known company, the place in the source where that number appears must not
  tie it to a different one. Casualty and incident counts need positive support: the source sentence must give that
  number for the same thing. Single-digit counts are checked where a wrong count is serious (casualties, arrests,
  ships, aircraft, incidents); elsewhere they usually summarize items the source names one by one.
- **Names are checked.** Latin-script names (companies, products, people) and well-known names written in Chinese
  (英伟达 = Nvidia) must appear in the source. Attributions ("据 BBC 报道", "according to Reuters") are skipped; an
  acronym may match its spelled-out name; a run of names ("Ada Morrow") passes if its last part is found; names in an
  English sentence written from a Chinese source are treated as translations and not checked.
- **Quotes are matched word for word**, not by their first five words: one slip is allowed per twelve words, and
  pieces joined by "…" or split around "she said" may be apart. The named speaker must appear in the source, or the
  quote is dropped.
- The cover lines (one-minute version, the take, what's next) may only use numbers and names the grounded cards state.
- `factpack check` reports why a sentence failed (`reasons`) and the names it could not find (`unsupported_names`).
  `unsupported_numbers` now shows the number as written, with its unit ("48%").
- **New: `factpack eval guards`** measures the guards on real editions: cuts on published cards (each listed with its
  reason) and planted errors caught, by error type. Fetched article text stays in the output directory.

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
