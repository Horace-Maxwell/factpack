# Changelog

## 0.1.0 — unreleased

First public release. The engine has produced a daily brief in production since 2026-10-15.

- Editorial pipeline: triage → editor-in-chief → code-enforced quotas → cards → grounding checks → cover.
- `factpack demo`: the real pipeline on fictional news, offline and without an API key; checks that every planted
  mistake (invented number, wrong headline, misquote, prompt injection) is caught. Also runs in CI as the end-to-end test.
- Frozen daily pools and `factpack replay` for reproducible comparisons.
- Evaluation harness: deterministic metrics, recall against blind golden days, claim audit, blinded A/B.
- Instance overlay: public defaults in the repo, private settings and evolve state elsewhere; LLM keys from the environment.
- Safety: one honest User-Agent, robots.txt for article pages, per-host limits, SSRF-safe fetching, exact-host token
  handling, untrusted-data prompts and sanitized model output, quarantined source discovery, broader archive scrubbing.
- Robustness: account failures stop the run (no edition of empty cards), LLM replies are shape-checked with split retries,
  number grounding compares values with scale words at token boundaries, `daily` is locked and idempotent.
- Delivery: Discord webhooks and Telegram built in; OpenClaw (Discord/WhatsApp) optional.
- Packaging: defaults and prompts ship in the wheel; `factpack status`, `--version`.
