<a name="readme-top"></a>

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
  <img alt="FactPack: the AI news brief that publishes its own error rate" src="docs/assets/banner-light.png" width="100%">
</picture>

### Models draft the brief. Deterministic code decides what ships.

[![CI](https://img.shields.io/github/actions/workflow/status/Horace-Maxwell/factpack/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI)](https://github.com/Horace-Maxwell/factpack/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-Apache--2.0-2a78d6?style=for-the-badge&logo=apache&logoColor=white)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![uv](https://img.shields.io/badge/built%20with-uv-de5fe9?style=for-the-badge&logo=uv&logoColor=white)](https://github.com/astral-sh/uv)
[![Demo](https://img.shields.io/badge/demo-offline%20%C2%B7%20no%20key-0b0b0b?style=for-the-badge)](#-see-the-guards-work)
[![Sources](https://img.shields.io/badge/sources-627-eb6834?style=for-the-badge&logo=rss&logoColor=white)](src/factpack/defaults)
[![PRs](https://img.shields.io/badge/PRs-welcome-1baf7a?style=for-the-badge)](CONTRIBUTING.md)

[![Unsupported fact sentences](https://img.shields.io/badge/unsupported%20facts-4.9%25-e34948?style=flat-square)](eval/BASELINE.en.md)
[![Must-cover recall](https://img.shields.io/badge/must--cover%20recall-64.7%25-eda100?style=flat-square)](eval/BASELINE.en.md)
[![Guards](https://img.shields.io/badge/guards-numbers%20%C2%B7%20quotes%20%C2%B7%20injection-2a78d6?style=flat-square)](#-see-the-guards-work)
[![Replay](https://img.shields.io/badge/evals-frozen--input%20replay-6250d6?style=flat-square)](#-measure-every-change)

[![DeepSeek](https://img.shields.io/badge/DeepSeek-default-4d6bfe?style=flat-square&logo=deepseek&logoColor=white)](docs/configuration.md#secrets)
[![OpenRouter](https://img.shields.io/badge/OpenRouter-built--in-94a3b8?style=flat-square&logo=openrouter&logoColor=white)](docs/configuration.md#using-another-llm-provider)
[![OpenAI-compatible](https://img.shields.io/badge/any-OpenAI--compatible%20API-555?style=flat-square)](docs/configuration.md#using-another-llm-provider)
[![Discord](https://img.shields.io/badge/Discord-5865f2?style=flat-square&logo=discord&logoColor=white)](docs/configuration.md#delivery)
[![Telegram](https://img.shields.io/badge/Telegram-26a5e4?style=flat-square&logo=telegram&logoColor=white)](docs/configuration.md#delivery)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-25d366?style=flat-square&logo=whatsapp&logoColor=white)](docs/configuration.md#delivery)
[![Markdown](https://img.shields.io/badge/Markdown-000?style=flat-square&logo=markdown&logoColor=white)](#-quickstart)
[![RSS](https://img.shields.io/badge/RSS%20feed-f99b39?style=flat-square&logo=rss&logoColor=white)](#-run-it-every-day)
[![Obsidian](https://img.shields.io/badge/Obsidian-7c3aed?style=flat-square&logo=obsidian&logoColor=white)](#-run-it-every-day)

**[🚀 Quickstart](#-quickstart)** · **[🔍 Try the demo](#-see-the-guards-work)** · [📊 Accuracy](#-how-accurate-is-it) · [🧭 How it works](#-how-it-works) · [📍 Roadmap](#-roadmap) · [📄 Evaluation report](eval/BASELINE.en.md)

**English** · [简体中文](README.zh-CN.md)

</div>

<details>
<summary><kbd>Table of contents</kbd></summary>

- [📸 Screenshots](#-screenshots)
- [⚡ Why FactPack](#-why-factpack)
- [✨ Features](#-features)
- [🔍 See the guards work](#-see-the-guards-work)
- [📊 How accurate is it?](#-how-accurate-is-it)
- [🚀 Quickstart](#-quickstart)
- [🧭 How it works](#-how-it-works)
- [📬 Run it every day](#-run-it-every-day)
- [🔬 Measure every change](#-measure-every-change)
- [📍 Roadmap](#-roadmap)
- [❓ FAQ](#-faq)
- [🤝 Contributing](#-contributing)

</details>

FactPack is a self-hosted Python pipeline that reads ~408 sources by default (627 cataloged) and writes one short daily brief for under US$1 a day. Models choose and write; code enforces quotas and dedup, checks every number and quote against the cited articles, and strips links and markup from model output. Every day's input is frozen, so any change can be replayed on the same news and scored, and the error rate is published.

## 📸 Screenshots

<table>
  <tr>
    <td width="50%" align="center"><img src="docs/assets/shot-chat.png" alt="The morning brief as delivered to a chat channel: cover line, one-minute version with four stories, then the AI section, each story with its source link."><br><sub><b>In your chat</b>, every morning</sub></td>
    <td width="50%" align="center"><img src="docs/assets/shot-edition.png" alt="The full Markdown edition: one-minute version, then cards with a verbatim quote, body, why it matters, what's next, and the sources that corroborate it."><br><sub><b>The full edition</b>, every card with its sources</sub></td>
  </tr>
</table>

<p align="center"><sub>Chat brief and full Markdown edition, generated by the demo from fictional news.</sub></p>

<details>
<summary><b>More screenshots</b></summary>
<br>
<p align="center"><img src="docs/assets/shot-edition-finance.png" width="70%" alt="Finance section of the edition: a headline the guards replaced with 'Bank of Valdoria holds at 3.25%', and an Arden Motors card whose footer notes one sentence cut because its number is in no source."></p>
<p align="center"><sub>A card's footer says when the guards cut a sentence: here, a profit figure that appears in none of the sources.</sub></p>
</details>

## ⚡ Why FactPack

Most AI news briefs hide mistakes behind fluent prose. FactPack puts deterministic code in charge of what ships, publishes its 47-day error rate, and freezes daily inputs so you can measure every change.

| | Typical AI digest | FactPack |
|---|---|---|
| **Sources** | a handful of feeds | 627 cataloged; dead feeds disabled and new publishers proposed automatically |
| **Selection** | one prompt | LLM triage → LLM editor-in-chief → quotas, diversity and dedup enforced in code |
| **Invented numbers** | invisible | the sentence is cut if its numbers aren't in the cited articles; the edition says how many |
| **Prompt injection** | whatever the page says | article text is passed as data; mentions, links and markup are stripped from model output |
| **Repeats** | frequent | cross-day dedup and explicit follow-up labels |
| **Quality** | "trust us" | a [published evaluation](eval/BASELINE.en.md) with its misses, and a frozen input for every day |

## ✨ Features

<table>
  <tr>
    <td width="33%" valign="top"><h3>🛡️ Deterministic fact guards</h3>Checks numbers by value, traces quotes to sources, and strips markup against prompt injection.</td>
    <td width="33%" valign="top"><h3>✂️ Code-enforced editing</h3>Models choose and write; deterministic code enforces quotas, dedup and diversity before anything publishes.</td>
    <td width="33%" valign="top"><h3>📡 627-source catalog</h3>~408 sources on by default, ~485 with a self-hosted RSSHub, and it maintains itself.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>⏪ Frozen-input replay</h3>Freezes each day's input so you can replay a change and score recall, a sentence audit and a blind A/B.</td>
    <td width="33%" valign="top"><h3>📬 Multi-channel delivery</h3>Discord, Telegram, WhatsApp, Markdown, an RSS feed and a git archive. Idempotent: never sends twice.</td>
    <td width="33%" valign="top"><h3>▶️ 2-second offline demo</h3>No API key: <code>uv run factpack demo</code> verifies all 6 guards on 12 fictional articles.</td>
  </tr>
</table>

<div align="right"><a href="#readme-top"><sub>⬆ back to top</sub></a></div>

## 🔍 See the guards work

The demo runs the real pipeline on twelve fictional articles, offline, with no API key. A scripted model stands in for the LLM and makes the mistakes real models make. Everything after it is production code, and the demo checks the written edition to confirm each mistake was caught.

```bash
git clone https://github.com/Horace-Maxwell/factpack && cd factpack
uv run factpack demo        # about 2 seconds; writes a full brief to data/demo/
```

<p align="center">
  <img src="docs/assets/demo.svg" width="760" alt="A terminal running factpack demo: 12 fictional articles become 9 stories; an invented number, a wrong headline, a misquote and a prompt injection are caught; a cross-language number match is kept; 6 of 6 guards held.">
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/guards-dark.png">
  <img alt="Before and after the guards: an unsupported 48% profit claim is cut; a headline claiming a 50 bp rate cut is replaced with the supported 'holds at 3.25%'; a fabricated quote is removed; an @everyone mention and a link planted by a press release are stripped; '12 亿美元' is kept because it equals the source's $1.2 billion." src="docs/assets/guards-light.png" width="100%">
</picture>

> [!NOTE]
> **What the guards cover today.** Numbers in every written field (headline, lede, body, TL;DR, the closing take) must appear in the cited material, compared by value, so `12 亿` matches `1.2 billion`. Quotes must be traceable to the source. Model output is plain text: no mentions, links, markup or code. Other claims are not yet checked sentence by sentence: a reversed cause, or a statement pinned on the wrong company, still gets through. That is why the published error rate is 4.9%, not 0.

## 📊 How accurate is it?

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
<summary><b>Caveats</b></summary>

- Golden days were labelled blind by Claude subagents from public references (Techmeme, Wikipedia Current Events, smol AINews, market close summaries), without seeing the brief. The sentence judgments were also made by Claude subagents. Neither has been reviewed by a person yet: treat them as "silver" labels.
- Judges saw the articles refetched later, not the exact text the writer saw.
- The samples are small and the intervals are wide.

</details>

<div align="right"><a href="#readme-top"><sub>⬆ back to top</sub></a></div>

## 🚀 Quickstart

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

<details>
<summary><b>With Docker Compose (includes RSSHub)</b></summary>

```bash
cp .env.example .env               # API key, delivery credentials
cp -r instance.example instance    # set rsshub.base_url: http://rsshub:1200 and paths.data_dir: /data
docker compose run --rm factpack daily            # build only
docker compose run --rm factpack daily --send     # build + deliver
```

About 100 sources need a self-hosted [RSSHub](https://github.com/DIYgod/RSSHub) and stay off until you set `rsshub.base_url`. See [docs/deployment.md](docs/deployment.md).

</details>

## 🧭 How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/pipeline-dark.png">
  <img alt="Pipeline: collect (627 sources, freshness and cross-day dedup, frozen daily pool) → select (clustering, LLM triage, LLM editor-in-chief, quotas enforced in code) → write (full text, LLM card writers, guards for numbers, quotes and markup, cover and take) → ship (digest.json, chat delivery, Markdown, git archive, RSS). An eval loop replays any frozen day through a changed pipeline and scores it." src="docs/assets/pipeline-light.png" width="100%">
</picture>

Models choose and write; code decides what may be published. Quotas, diversity and dedup are enforced after the editor model answers, and the guards run on everything a model writes. Details: [docs/architecture.md](docs/architecture.md).

## 📬 Run it every day

- **Deliver** to Discord (webhook), Telegram, or Discord and WhatsApp through OpenClaw: `factpack daily --send`. It is idempotent and never sends twice.
- **Archive** each day into a git repo, with an RSS feed, entity and source indexes, and weekly and monthly reports. An Obsidian vault is optional.
- **Self-maintenance:** `factpack evolve` disables dead feeds and queues newly discovered publishers for your review.
- **Deploy** with Docker Compose, or with the hardened macOS/launchd setup the production instance runs ([docs/deployment.md](docs/deployment.md)).

Your settings, delivery targets and evolve state live in a private instance directory, outside this repo:

```bash
cp -r instance.example ~/my-factpack && export FACTPACK_INSTANCE=~/my-factpack
```

## 🔬 Measure every change

```bash
uv run factpack replay --date <a-day-you-ran> --out eval/runs/my-idea --label "my idea"   # same news, new pipeline
uv run factpack eval metrics eval/runs/my-idea                                       # quality and cost
uv run factpack eval recall eval/runs/my-idea --golden eval/golden                   # must-cover recall
uv run factpack eval pairwise-prepare --a eval/runs/main --b eval/runs/my-idea --out eval/runs/ab   # blinded A/B
```

`factpack daily` saves a frozen pool for every day it runs, so you can replay your own days. The published golden days come from the maintainer's private instance, so their pools aren't public; label your own days the same way to measure recall ([eval/README.en.md](eval/README.en.md)).

<div align="right"><a href="#readme-top"><sub>⬆ back to top</sub></a></div>

## 📍 Roadmap

- [ ] **Any output language.** Verify facts once, then write natively per locale (English, all EU languages, Japanese, Korean, …).
- [ ] **Must-cover checklist.** Earnings, macro and regulatory calendars feed the editor, aimed at the biggest misses in our own eval.
- [ ] **Semantic clustering and story tracking.** Multilingual embeddings and a persistent story graph; a follow-up must say what's new.
- [ ] **Sentence-level evidence.** Every sentence carries a verbatim source span, checked by a second model family.
- [ ] **"What do people think?"** For any story or question: the distinct views in public comments and how many people hold each, built only on official platform APIs.
- [ ] **Scheduled GitHub Actions deployment, and a searchable web archive.**

## ❓ FAQ

<details>
<summary><b>Can FactPack output in English or other languages?</b></summary>

Not yet. The brief is written in Simplified Chinese today, though about 80% of the sources are English. Choosing any output language is roadmap item #1: verify the facts once, then write natively per locale. The code, docs and demo are English.

</details>

<details>
<summary><b>Which models work, and what does daily use cost?</b></summary>

DeepSeek by default: flash models for triage and cards, a pro model for the editor. Any OpenAI-compatible model with JSON mode works; OpenRouter and OpenAI endpoints are built in. A run uses about 220k input and 60k output tokens, well under US$1 a day at DeepSeek's prices.

</details>

<details>
<summary><b>What mistakes can still slip past the guards?</b></summary>

Numbers and quotes are checked deterministically. Other claims aren't yet, so a reversed cause or a statement pinned on the wrong company can get through. In the baseline, 4.9% of fact sentences were unsupported or contradicted by their own sources; the eval report lists the error types.

</details>

<details>
<summary><b>How were the 47-day baseline metrics labeled?</b></summary>

Golden days were labelled blind by Claude subagents from Techmeme, Wikipedia Current Events, smol AINews and market close summaries, without seeing the brief. Sentence judgments were also made by Claude subagents. None of it has been reviewed by a person yet, so treat them as silver labels. The samples are small; the report gives confidence intervals.

</details>

<details>
<summary><b>Do I need a self-hosted RSSHub to run it?</b></summary>

No. About 408 sources work out of the box. Roughly 100 more need RSSHub and stay off until you set `rsshub.base_url`; `docker compose` starts one for you.

</details>

<details>
<summary><b>Why is the demo model scripted?</b></summary>

So it runs anywhere in two seconds with no key, gives the same result every time, and makes known mistakes you can watch get caught. All the publishers, companies, people and places in it are fictional.

</details>

<details>
<summary><b>Is it polite to publishers? Is it investment advice?</b></summary>

One honest User-Agent, robots.txt for article pages, per-host concurrency limits, `Retry-After` honoured; Google News link decoding and SEC sources are opt-in. And no, it isn't investment advice: it summarizes reporting and links to the sources.

</details>

## 🤝 Contributing

Issues and PRs are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md). Changes to selection, prompts, clustering or grounding come with an eval run, so we can see whether they help, and `factpack demo` must still report 6/6.

<a href="https://github.com/Horace-Maxwell/factpack/graphs/contributors"><img src="https://contrib.rocks/image?repo=Horace-Maxwell/factpack" alt="Contributors"></a>

## ⭐ Star History

Star the repo to track multi-language support and future error-rate reports.

<a href="https://star-history.com/#Horace-Maxwell/factpack&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=Horace-Maxwell/factpack&type=Date&theme=dark">
    <img alt="Star history chart" src="https://api.star-history.com/svg?repos=Horace-Maxwell/factpack&type=Date" width="600">
  </picture>
</a>

## 🙏 Acknowledgements

FactPack builds on [RSSHub](https://github.com/DIYgod/RSSHub), [trafilatura](https://github.com/adbar/trafilatura), [feedparser](https://github.com/kurtmckee/feedparser) and [httpx](https://github.com/encode/httpx), and on the publishers who still offer RSS.

## 📄 License

Code: [Apache-2.0](LICENSE). Golden-day labels: [CC BY 4.0](eval/golden/LICENSE.md).

<div align="right"><a href="#readme-top"><sub>⬆ back to top</sub></a></div>
