<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
  <img alt="FactPack: the AI news brief that publishes its own error rate" src="docs/assets/banner-light.png" width="100%">
</picture>

<br>

[![CI](https://github.com/Horace-Maxwell/factpack/actions/workflows/ci.yml/badge.svg)](https://github.com/Horace-Maxwell/factpack/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue.svg)](pyproject.toml)
[![Demo: offline, no key](https://img.shields.io/badge/demo-offline%2C%20no%20API%20key-2a78d6.svg)](#see-the-guards-work)
[![Unsupported fact sentences: 4.9%](https://img.shields.io/badge/unsupported%20facts-4.9%25-orange.svg)](eval/BASELINE.en.md)
[![Must-cover recall: 65%](https://img.shields.io/badge/must--cover%20recall-65%25-yellow.svg)](eval/BASELINE.en.md)

**[Try the demo](#see-the-guards-work)** · [Accuracy](#how-accurate-is-it) · [How it works](#how-it-works) · [Quickstart](#quickstart) · [Evaluation report](eval/BASELINE.en.md) · [简体中文](README.zh-CN.md)

</div>

**Models draft the brief. Deterministic code decides what ships.**

FactPack is a self-hosted Python pipeline that reads ~408 sources by default (627 cataloged) and writes one short daily brief for under US$1 a day. Models choose and write; code enforces quotas and dedup, checks every number and quote against the cited articles, and strips links and markup from model output. Every day's input is frozen, so any change can be replayed on the same news and scored, and the error rate is published.

<p align="center">
  <img src="docs/assets/demo.svg" width="760" alt="A terminal running factpack demo: 12 fictional articles become 9 stories; an invented number, a wrong headline, a misquote and a prompt injection are caught; a cross-language number match is kept; 6 of 6 guards held.">
</p>

> **Output language.** The brief is written in **Simplified Chinese** today; about 80% of the sources are English. Choosing any output language is roadmap item #1. Code, docs and the demo are English.

## Why FactPack

AI news digests are easy to make and hard to trust. You can't check them, they repeat yesterday's story, and now and then they invent a number. FactPack is built around the opposite defaults.

| | Typical AI digest | FactPack |
|---|---|---|
| **Sources** | a handful of feeds | 627 cataloged: ~408 on out of the box, ~485 with a self-hosted RSSHub; dead feeds are disabled and new publishers are proposed automatically |
| **Selection** | one prompt | LLM triage → LLM editor-in-chief → quotas, diversity and dedup enforced in code |
| **Invented numbers** | invisible | the sentence is cut if its numbers aren't in the cited articles; the edition says how many were cut |
| **Prompt injection** | whatever the page says | article text is passed as data; mentions, links and markup are stripped from everything the model writes |
| **Repeats** | frequent | cross-day dedup and explicit follow-up labels |
| **Quality** | "trust us" | a [published evaluation](eval/BASELINE.en.md) with its misses, and a frozen input for every day so any change can be replayed |

## See the guards work

The demo runs the real pipeline on twelve fictional articles, offline, with no API key. A scripted model stands in for the LLM and makes the mistakes real models make. Everything after it is production code, and the demo checks the written edition to confirm each mistake was caught.

```bash
git clone https://github.com/Horace-Maxwell/factpack && cd factpack
uv run factpack demo        # about 2 seconds; writes a full brief to data/demo/
```

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/guards-dark.png">
  <img alt="Before and after the guards: an unsupported 48% profit claim is cut; a headline claiming a 50 bp rate cut is replaced with the supported 'holds at 3.25%'; a fabricated quote is removed; an @everyone mention and a link planted by a press release are stripped; '12 亿美元' is kept because it equals the source's $1.2 billion." src="docs/assets/guards-light.png" width="100%">
</picture>

**What the guards cover today.** Numbers in every written field (headline, lede, body, TL;DR, the closing take) must appear in the cited material, compared by value, so `12 亿` matches `1.2 billion`. Quotes must be traceable to the source. Model output is plain text: no mentions, links, markup or code. Other claims are not yet checked sentence by sentence: a reversed cause, or a statement pinned on the wrong company, still gets through. That is why the published error rate is 4.9%, not 0.

## How accurate is it?

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/scoreboard-dark.png">
  <img alt="Published baseline: must-cover recall 64.7% (target 85%), unsupported fact sentences 4.9% (target 2%), single-source stories 53% (target 35%), unlabelled repeats 0.6 per day (target 0), editions on time 44 of 47 (target 47 of 47)." src="docs/assets/scoreboard-light.png" width="100%">
</picture>

| Metric | Baseline | Target |
|---|---|---|
| Must-cover events reported the same day | 64.7% (51 events) | ≥ 85% |
| Fact sentences unsupported by their own sources | 4.9% (185 sentences) | ≤ 2% |
| Stories backed by a single source | 53% | ≤ 35% |
| Unlabelled cross-day repeats | 0.6 / day | 0 |
| Editions on time | 44 / 47 | 47 / 47 |

Measured on 47 production days, 8 blind-labelled golden days and a sentence audit of 64 sampled cards, on the production engine before this release. The stricter number check here hasn't been re-measured yet. Full report, with confidence intervals and error types: [eval/BASELINE.en.md](eval/BASELINE.en.md).

<details>
<summary>Caveats</summary>

- Golden days were labelled blind by Claude subagents from public references (Techmeme, Wikipedia Current Events, smol AINews, market close summaries), without seeing the brief. The sentence judgments were also made by Claude subagents. Neither has been reviewed by a person yet: treat them as "silver" labels.
- Judges saw the articles refetched later, not the exact text the writer saw.
- The samples are small and the intervals are wide.

</details>

## Quickstart

```bash
git clone https://github.com/Horace-Maxwell/factpack && cd factpack
uv sync
export FACTPACK_DEEPSEEK_API_KEY=sk-...   # or any OpenAI-compatible provider, see docs/configuration.md
uv run factpack status                    # what's configured: key, sources, RSSHub, delivery targets
uv run factpack daily                     # build today's brief into data/out/<date>/ (nothing is sent)
```

Runs on macOS and Linux (or Docker anywhere) with Python 3.12+. A run takes a few minutes and about 220k input and 60k output tokens, well under US$1 a day at DeepSeek's prices. Behind a proxy, set `HTTPS_PROXY`.

| Output in `data/out/<date>/` | What it is |
|---|---|
| `digest.json` | the canonical structured edition |
| `<date>-早报.md` | the full Markdown edition |
| `discord.txt` | the short chat version |
| `pool.json.gz` | the frozen input, for replays |

About 100 sources need a self-hosted [RSSHub](https://github.com/DIYgod/RSSHub) and stay off until you set `rsshub.base_url`; `docker compose` starts one for you ([docs/deployment.md](docs/deployment.md)).

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/pipeline-dark.png">
  <img alt="Pipeline: collect (627 sources, freshness and cross-day dedup, frozen daily pool) → select (clustering, LLM triage, LLM editor-in-chief, quotas enforced in code) → write (full text, LLM card writers, guards for numbers, quotes and markup, cover and take) → ship (digest.json, chat delivery, Markdown, git archive, RSS). An eval loop replays any frozen day through a changed pipeline and scores it." src="docs/assets/pipeline-light.png" width="100%">
</picture>

Models choose and write; code decides what may be published. Quotas, diversity and dedup are enforced after the editor model answers, and the guards run on everything a model writes. Details: [docs/architecture.md](docs/architecture.md).

## Run it every day

- **Deliver** to Discord (webhook), Telegram, or Discord and WhatsApp through OpenClaw: `factpack daily --send`. It is idempotent and never sends twice.
- **Archive** each day into a git repo, with an RSS feed, entity and source indexes, and weekly and monthly reports. An Obsidian vault is optional.
- **Self-maintenance:** `factpack evolve` disables dead feeds and queues newly discovered publishers for your review.
- **Deploy** with Docker Compose, or with the hardened macOS/launchd setup the production instance runs ([docs/deployment.md](docs/deployment.md)).

Your settings, delivery targets and evolve state live in a private instance directory, outside this repo:

```bash
cp -r instance.example ~/my-factpack && export FACTPACK_INSTANCE=~/my-factpack
```

## Measure every change

```bash
uv run factpack replay --date <a-day-you-ran> --out eval/runs/my-idea --label "my idea"   # same news, new pipeline
uv run factpack eval metrics eval/runs/my-idea                                       # quality and cost
uv run factpack eval recall eval/runs/my-idea --golden eval/golden                   # must-cover recall
uv run factpack eval pairwise-prepare --a eval/runs/main --b eval/runs/my-idea --out eval/runs/ab   # blinded A/B
```

`factpack daily` saves a frozen pool for every day it runs, so you can replay your own days. The published golden days come from the maintainer's private instance, so their pools aren't public; label your own days the same way to measure recall ([eval/README.en.md](eval/README.en.md)).

## FAQ

**Which LLMs?** DeepSeek by default: flash models for triage and cards, a pro model for the editor. Any OpenAI-compatible model with JSON mode works; OpenRouter and OpenAI endpoints are built in.

**Can it hallucinate?** Yes. In the baseline, 4.9% of fact sentences were unsupported or contradicted by their own sources. Numbers and quotes are checked deterministically; other claims aren't yet. The eval report lists the error types.

**Why is the demo model scripted?** So it runs anywhere in two seconds with no key, gives the same result every time, and makes known mistakes you can watch get caught. All the publishers, companies, people and places in it are fictional.

**Is it polite to publishers?** One honest User-Agent, robots.txt for article pages, per-host concurrency limits, `Retry-After` honoured. Google News link decoding and SEC sources are opt-in.

**Is it investment advice?** No. It summarizes reporting and links to the sources.

## Roadmap

- [ ] **Any output language.** Verify facts once, then write natively per locale (English, all EU languages, Japanese, Korean, …).
- [ ] **Must-cover checklist.** Earnings, macro and regulatory calendars feed the editor, aimed at the biggest misses in our own eval.
- [ ] **Semantic clustering and story tracking.** Multilingual embeddings and a persistent story graph; a follow-up must say what's new.
- [ ] **Sentence-level evidence.** Every sentence carries a verbatim source span, checked by a second model family.
- [ ] **"What do people think?"** For any story or question: the distinct views in public comments and how many people hold each, built only on official platform APIs.
- [ ] **Scheduled GitHub Actions deployment, and a searchable web archive.**

## Contributing

Issues and PRs are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md). Changes to selection, prompts, clustering or grounding come with an eval run, so we can see whether they help, and `factpack demo` must still report 6/6.

## Acknowledgements

FactPack builds on [RSSHub](https://github.com/DIYgod/RSSHub), [trafilatura](https://github.com/adbar/trafilatura), [feedparser](https://github.com/kurtmckee/feedparser) and [httpx](https://github.com/encode/httpx), and on the publishers who still offer RSS.

## License

Code: [Apache-2.0](LICENSE). Golden-day labels: [CC BY 4.0](eval/golden/LICENSE.md).
