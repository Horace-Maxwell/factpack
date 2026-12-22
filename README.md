<a name="readme-top"></a>

**English** · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md)

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
  <img alt="FactPack: your personal daily news briefing agent" src="docs/assets/banner-light.png" width="100%">
</picture>

### Self-hosted. Choose the topics, read it in its own app or in your chat. A free model is enough to start.

[![CI](https://img.shields.io/github/actions/workflow/status/Horace-Maxwell/factpack/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI)](https://github.com/Horace-Maxwell/factpack/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-Apache--2.0-2a78d6?style=for-the-badge&logo=apache&logoColor=white)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![Agent skill](https://img.shields.io/badge/agent%20skill-Claude%20Code%20%C2%B7%20Codex-cc785c?style=for-the-badge&logo=anthropic&logoColor=white)](#-use-it-from-your-ai-agent)

[![Demo](https://img.shields.io/badge/demo-offline%20%C2%B7%20no%20key-0b0b0b?style=flat-square)](#-see-the-guards-work)
[![Gemini](https://img.shields.io/badge/Gemini-free%20tier-4285f4?style=flat-square&logo=googlegemini&logoColor=white)](docs/configuration.md#models)
[![Ollama](https://img.shields.io/badge/Ollama-on%20your%20computer-0b0b0b?style=flat-square&logo=ollama&logoColor=white)](docs/configuration.md#models)
[![Discord](https://img.shields.io/badge/Discord-5865f2?style=flat-square&logo=discord&logoColor=white)](docs/configuration.md#delivery)
[![Telegram](https://img.shields.io/badge/Telegram-26a5e4?style=flat-square&logo=telegram&logoColor=white)](docs/configuration.md#delivery)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-25d366?style=flat-square&logo=whatsapp&logoColor=white)](docs/configuration.md#delivery)
[![RSS](https://img.shields.io/badge/RSS%20feed-f99b39?style=flat-square&logo=rss&logoColor=white)](#-run-it-every-day)

**[🚀 Quickstart](#-quickstart)** · **[🌐 Live demo](https://horace-maxwell.github.io/factpack/)** · **[🔍 Try the demo](#-see-the-guards-work)** · [🧪 Check any text](#-check-any-text) · [🤖 Agent skill](#-use-it-from-your-ai-agent) · [📊 Accuracy](#-how-accurate-is-it) · [🧭 How it works](#-how-it-works)

</div>

**In your AI agent** (Claude Code):

```
/plugin install factpack --marketplace Horace-Maxwell/factpack
```

**Codex, Cursor, Gemini CLI and other [Agent Skills](https://agentskills.io) hosts:** `npx skills add Horace-Maxwell/factpack -g` · **On your machine:** `uv tool install factpack && factpack init`

---

FactPack is a self-hosted briefing agent. You choose what your brief is about: the world, your country, science, sport, AI, a topic of your own. It reads hundreds of sources, picks what matters and writes one short edition a day, in English or Chinese. Every story links to its sources, and a sentence whose numbers, names or quotes aren't in them is cut.

<details>
<summary><kbd>Table of contents</kbd></summary>

- [📸 Screenshots](#-screenshots)
- [💡 What you can do with it](#-what-you-can-do-with-it)
- [⚡ Why FactPack](#-why-factpack)
- [✨ Features](#-features)
- [🔍 See the guards work](#-see-the-guards-work)
- [🧪 Check any text](#-check-any-text)
- [🤖 Use it from your AI agent](#-use-it-from-your-ai-agent)
- [📊 How accurate is it?](#-how-accurate-is-it)
- [🚀 Quickstart](#-quickstart)
- [🌐 Output languages](#-output-languages)
- [🧭 How it works](#-how-it-works)
- [📬 Run it every day](#-run-it-every-day)
- [🔬 Measure every change](#-measure-every-change)
- [📍 Roadmap](#-roadmap)
- [❓ FAQ](#-faq)
- [🤝 Contributing](#-contributing)

</details>

## 📸 Screenshots

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/app-dark.png">
  <img alt="The app on a wide screen: the day's edition with sections at the left; one sentence is highlighted and the line it came from stands beside it, with the name of the source." src="docs/assets/app-light.png" width="100%">
</picture>

<p align="center"><sub>The app, with the demo's invented news. A tick follows each sentence matched to a source; click it to see that line.</sub></p>

<table>
  <tr>
    <td width="50%" align="center"><img src="docs/assets/app-phone.png" alt="Two phone screens: the day's edition, and a story with a source line open and its two earlier days listed below."><br><sub><b>On your phone</b>: an edition, and a story with its earlier days</sub></td>
    <td width="50%" align="center"><img src="docs/assets/shot-chat.png" alt="The morning brief as delivered to a chat channel: cover line, one-minute version, then the AI section, each story with its source link."><br><sub><b>In your chat</b>, every morning</sub></td>
  </tr>
</table>

<details>
<summary><b>In Simplified Chinese</b></summary>
<br>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/app-zh-dark.png">
  <img alt="The same app and edition in Simplified Chinese." src="docs/assets/app-zh-light.png" width="100%">
</picture>
</details>

## 💡 What you can do with it

- **Make it yours.** `factpack init` asks what you want to read about, a line about you and how long it may be, then writes today's edition. Sections, countries and topics are [yours to choose](docs/configuration.md#sections).
- **Read it in an app of your own.** `factpack open` shows every edition you have, in your browser. It runs on your machine, needs no account and uploads nothing ([guide](docs/app.md)).
- **Get it in your chat.** The same edition, short, in Discord, Telegram or WhatsApp each morning. Every story links to its sources.
- **Check an AI summary before you post it.** `factpack check draft.md -s <article-url>` flags each sentence whose numbers, names or quotes the source doesn't support.
- **Give your agent a fact-check step.** The FactPack skill teaches Claude Code, Codex and other agents to run the check and fix what it flags before answering.
- **Measure a prompt or model change.** Replay any frozen day through the changed pipeline and score recall, a sentence audit and a blind A/B.

## ⚡ Why FactPack

Keeping up with the news usually means opening dozens of tabs and feeds before work even starts. FactPack does that reading overnight and puts one short brief with source links in your chat by morning.

| | Typical AI digest | FactPack |
|---|---|---|
| **Topics** | someone else's | 10 general sections, 37 countries, or a topic you name |
| **Sources** | a handful of feeds | 808 cataloged; dead feeds disabled and new publishers proposed automatically |
| **Selection** | one prompt | LLM triage → LLM editor-in-chief → quotas, diversity and dedup enforced in code |
| **Invented numbers** | invisible | the sentence is cut if a number isn't in the cited articles, or is there for another metric, direction or company; the edition says how many |
| **Prompt injection** | whatever the page says | article text is passed as data; mentions, links and markup are stripped from model output |
| **Repeats** | frequent | cross-day dedup and explicit follow-up labels |
| **Quality** | "trust us" | a [published evaluation](eval/BASELINE.en.md) with its misses, and a frozen input for every day |

## ✨ Features

<table>
  <tr>
    <td width="33%" valign="top"><h3>📖 Its own app</h3>Read the one-minute version or the whole edition. Search every day you have, save stories, listen, in light or dark. On your phone too.</td>
    <td width="33%" valign="top"><h3>🔎 The line behind a sentence</h3>Click the tick after a sentence to see the line it came from and open the page. If a sentence was cut, you can see which one and why.</td>
    <td width="33%" valign="top"><h3>🧵 Stories, day by day</h3>A story that goes on says so, and opens to what you read about it before. Follow a name or topic, or hide it.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>📬 Morning brief in chat</h3>One short brief every morning in Discord, Telegram or WhatsApp, plus Markdown, an RSS feed and a git archive. Never sends twice.</td>
    <td width="33%" valign="top"><h3>📡 Hundreds of sources</h3>808 cataloged, from news agencies to journals. Your sections decide which are read, about 50 to 400 a day. Dead feeds are dropped, new ones proposed.</td>
    <td width="33%" valign="top"><h3>🌐 English and Chinese</h3>Each written with its own prompts, from sources in any language.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>✂️ Strict quotas and dedup</h3>Models choose and write; deterministic code enforces quotas, dedup and diversity before anything publishes.</td>
    <td width="33%" valign="top"><h3>🤖 Agent skill</h3>One skill file for Claude Code, Codex and 50+ Agent Skills hosts: check, demo, brief.</td>
    <td width="33%" valign="top"><h3>▶️ 2-second offline demo</h3>No API key: <code>uvx factpack demo</code> verifies all 6 guards on 12 fictional articles.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>🛡️ Deterministic fact guards</h3>Checks numbers by value, unit and currency, names and quotes against the sources, and strips markup against prompt injection.</td>
    <td width="33%" valign="top"><h3>🧪 Check any text</h3>The same guards as a CLI and a Python function, with JSON output and exit codes for agents and CI.</td>
    <td width="33%" valign="top"><h3>⏪ Replayable frozen-input evals</h3>Freezes each day's input so you can replay a change and score recall, a sentence audit and a blind A/B.</td>
  </tr>
</table>

<div align="right"><a href="#readme-top"><sub>⬆ back to top</sub></a></div>

## 🔍 See the guards work

The demo runs the real pipeline on twelve fictional articles, offline, with no API key. A scripted model stands in for the LLM and makes the mistakes real models make. Everything after it is production code, and the demo checks the written edition to confirm each mistake was caught.

```bash
uvx factpack demo             # about 2 seconds; writes a full brief to ~/.factpack/data/demo/
uvx factpack demo --lang zh   # the same, in Simplified Chinese
uvx factpack demo --open      # the same, then read it in the app
```

<p align="center">
  <img src="docs/assets/demo.svg" width="760" alt="A terminal running factpack demo: 12 fictional articles become 9 stories; an invented number, a wrong headline, a misquote and a prompt injection are caught; a value match ($1.2bn = $1.2 billion) is kept; 6 of 6 guards held.">
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/guards-dark.png">
  <img alt="Before and after the guards: an unsupported 48% profit claim is cut; a headline claiming a 50 bp rate cut is replaced with the supported 'holds its rate at 3.25%'; a fabricated quote is removed; an @everyone mention and a link planted by a press release are stripped; '$1.2bn' is kept because it equals the source's $1.2 billion." src="docs/assets/guards-light.png" width="100%">
</picture>

> [!NOTE]
> **What the guards cover today.** Code, not a model, checks every sentence a model writes against its sources before anything is published. Numbers must match by value, kind and currency, so `$1.2bn` matches `1.2 billion` and `12 亿`, but `48%` is not `48`, `2 percentage points` is not `2%`, and `$1.2bn` is not `¥1.2bn`; Chinese numerals and English number words are read too. A number the sentence ties to a metric, a direction or a company must not be tied to a different one in the source, and a casualty count needs the source to give that number for the same thing. Latin-script names, well-known Chinese names, quotes (word for word) and named speakers must appear in the sources. In fact sentences, a stated cause ("due to") and a speaker ("X said") must be in the sources too. Model output is plain text: no mentions, links, markup or code. Every fact sentence that survives carries **its receipt**: the source sentence that supports it, shown under the card (71% of fact sentences get one; 79 of 80 judged receipts support their sentence). On 8 production days the rules caught 92.4% of errors planted into published sentences across the 10 kinds measured since 0.3, and 65.4% across 15 kinds including negations and "done vs planned", which rules cannot see. An optional semantic check (`verify.mode: llm`) sends those sentences to a model that must quote the source word for word; with it, an estimated 86% across all 15 kinds. Still missed: a number the source uses elsewhere without saying what it is, and some company swaps when the source doesn't say whose number it is ([how this was measured](eval/README.en.md#guards)).

## 🧪 Check any text

The guards also work on text FactPack didn't write: a summary, a newsletter draft, an agent's answer. Give it the text and the sources it claims to summarize.

```bash
uv run factpack check draft.md -s https://example.com/article -s notes/source.txt
```

```text
✓ Arden Motors grew revenue 34% to $6.1bn last quarter.
✗ Net profit jumped 48%.
    48%: not in the sources
✗ Operating profit also rose 34%.
    34%: the sources give it for revenue, not profit
✓ Margin hit 7.5%, and deliveries should reach 210,000.
✗ The CFO said "we are seeing record demand for vans" and "prices will double next year".
    quote not found in the sources: prices will double next year

3 of 5 sentences flagged · 0 with mentions/links/markup
```

<details>
<summary><b>JSON for agents and CI · Python</b></summary>

`--json` prints a machine-readable report. The exit code is `0` when every sentence passes, `3` when any is flagged, and `1` for bad input, so CI and agents can branch on it.

```bash
uv run factpack check draft.md -s https://example.com/article --json
```

```python
from factpack.check import check_text

report = check_text(draft, [source_text])
report["flagged"]      # sentences with an unsupported number, name or quote
report["clean_text"]   # the supported sentences, sanitized
```

Source URLs are fetched the way the pipeline fetches articles: one honest User-Agent, robots.txt respected, public hosts only. Claims without numbers, names or quotes are not judged.

</details>

## 🤖 Use it from your AI agent

FactPack ships an [Agent Skill](skills/factpack/SKILL.md): it teaches your agent to save a draft, run `factpack check` against the sources, fix or drop each flagged sentence, and repeat until the check passes. It can also run the demo and build the brief.

| Agent | Install |
|---|---|
| Claude Code | `/plugin install factpack --marketplace Horace-Maxwell/factpack` |
| Codex, Cursor, Gemini CLI, Copilot and other Agent Skills hosts | `npx skills add Horace-Maxwell/factpack -g` |
| Anything that runs shell commands | `uvx --from git+https://github.com/Horace-Maxwell/factpack factpack check …` |

Then ask in plain words: *"Check this summary against these three links before I post it."*

<div align="right"><a href="#readme-top"><sub>⬆ back to top</sub></a></div>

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

Measured on 47 production days (Simplified Chinese output), 8 blind-labelled golden days and a sentence audit of 64 sampled cards, on the production engine before this release. The guards were rebuilt in 0.3.0 and measured on their own (planted errors and cuts on 8 production days, see above); the sentence audit hasn't been re-run on them yet. Full report, with confidence intervals and error types: [eval/BASELINE.en.md](eval/BASELINE.en.md).

<details>
<summary><b>Caveats</b></summary>

- Golden days were labelled blind by Claude subagents from public references (Techmeme, Wikipedia Current Events, smol AINews, market close summaries), without seeing the brief. The sentence judgments were also made by Claude subagents. Neither has been reviewed by a person yet: treat them as "silver" labels.
- Judges saw the articles refetched later, not the exact text the writer saw.
- The samples are small and the intervals are wide.

</details>

## 🚀 Quickstart

```bash
uv tool install factpack     # or: pipx install factpack
factpack init                # a few questions, then today's edition opens in the app
```

It asks which sections you want, a line about you, how long the edition may be, which model writes it, and whether to send it to a chat as well. Enter accepts the suggestion. Then:

```bash
factpack open                # read your editions, any time
factpack schedule install    # write one every morning
factpack init                # change any answer
```

**The model.** Three of these are free to use ([details](docs/configuration.md#models)):

| | Cost | Your news stays |
|---|---|---|
| **Gemini** | free tier, no card; not in every country | with Google, which may use it to improve its products |
| **Ollama** | free, about 8 GB on disk, slower | on your computer |
| **OpenRouter** | free models, enough for about 2 editions a day | with the model's host |
| **DeepSeek**, **OpenAI**, **Anthropic** | a few cents an edition | with the service |

Runs on macOS and Linux (or Docker anywhere) with Python 3.12+. Behind a proxy, set `HTTPS_PROXY`.

| Each day's folder, in `~/.factpack/data/out/` | What it is |
|---|---|
| `digest.json` | the canonical structured edition |
| `<date>-早报.md` / `<date>-brief.md` | the full Markdown edition (Chinese / English) |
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

## 🌐 Output languages

| `output.language` | Status | What's covered |
|---|---|---|
| `en` English | supported | measured beside Chinese on one real day ([results](eval/README.en.md#general-editions)) |
| `zh` Simplified Chinese | in production | daily editions, the published baseline |

`factpack init` asks which one. Sources can be in any language: numbers are matched by value across languages, so an English sentence can be grounded in a Chinese press release. More languages are on the roadmap.

## 🧭 How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-overview-dark.png">
  <img alt="FactPack architecture: on your machine or in CI, a daily run called every 5 minutes drives the edition pipeline. The pipeline fetches 600+ sources, prompts an OpenAI-compatible LLM API and gets JSON back, and passes every draft to the guards (numbers, names, quotes), which decide what is published to chat, Markdown and RSS. Each day's frozen input and delivery ledger are saved locally for replay. Your agent can run factpack check, which uses the same guard code." src="docs/assets/arch-overview-light.png" width="100%">
</picture>

Within an edition, the model and the code take turns:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-edition-dark.png">
  <img alt="One edition in two lanes. Code collects the day's sources and freezes them; the model triages the clusters and picks the lineup; code enforces quotas and dedup; the model writes the cards from the full articles; code's guards cut any number, name or quote the sources lack, then publish. Each day's input is frozen, so a change can be replayed on it." src="docs/assets/arch-edition-light.png" width="100%">
</picture>

Models choose and write; code decides what may be published. Quotas, diversity and dedup are enforced after the editor model answers, and the guards run on everything a model writes. Details: [docs/architecture.md](docs/architecture.md).

## 📬 Run it every day

- **Deliver** to Discord (webhook), Telegram, Feishu, WeCom or DingTalk, or Discord and WhatsApp through OpenClaw: `factpack daily --send`. It is idempotent and never sends twice.
- **Archive** each day into a git repo, with an RSS feed, entity and source indexes, and weekly and monthly reports. An Obsidian vault is optional.
- **Self-maintenance:** `factpack evolve` disables dead feeds and queues newly discovered publishers for your review.
- **No server needed:** fork the repo, add your key and choose your sections, and GitHub Actions builds and sends the brief every morning ([docs/github-actions.md](docs/github-actions.md)).
- **Deploy** with `factpack schedule install` (launchd or systemd), Docker Compose or GitHub Actions. A run missed to a reboot, sleep or a network outage is caught up automatically, and `factpack doctor` checks the machine ([docs/deployment.md](docs/deployment.md)).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-daily-run-dark.png">
  <img alt="Lifecycle of factpack run: Wait (before prepare_at) → Build → Hold (until send_at) → Send (never twice) → Delivered. A failed build or send backs off 0 to 60 minutes depending on the cause, then retries the same step. Past give_up_at the day ends as Gave up, with a chat alert and a failed heartbeat. A reboot or an outage is only a missed call: the next one picks up from the files on disk." src="docs/assets/arch-daily-run-light.png" width="100%">
</picture>

Your settings, keys and editions live in `~/.factpack`, outside this repo. Point `FACTPACK_INSTANCE` at another folder to keep them somewhere else, such as a private git repo.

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

- [ ] **More output languages.** Verify facts once, then write natively per locale (all EU languages, Japanese, Korean, …).
- [ ] **Must-cover checklist.** Earnings, macro and regulatory calendars feed the editor, aimed at the biggest misses in our own eval.
- [ ] **Semantic clustering and story tracking.** Multilingual embeddings and a persistent story graph; a follow-up must say what's new.
- [ ] **Evidence for every fact sentence.** 71% carry their source sentence today; the rest should too, checked by a second model family.
- [ ] **"What do people think?"** For any story or question: the distinct views in public comments and how many people hold each, built only on official platform APIs.

## ❓ FAQ

<details>
<summary><b>Which languages can it write in?</b></summary>

English and Simplified Chinese: `factpack init` asks which. Each has its own prompts, and the guards are tested in both. More languages are on the roadmap.

</details>

<details>
<summary><b>Which models work, and what does daily use cost?</b></summary>

Gemini, Ollama, OpenRouter, DeepSeek, OpenAI and Anthropic are built in, and any service with an OpenAI-style API works. The first three can be free. A long edition uses about 220k input and 60k output tokens, a few cents with the paid services' small models; a short one uses less. FactPack's own daily edition runs on DeepSeek. The others have been tested against stand-ins of the services, not yet for weeks on end: [what was tested](docs/configuration.md#models).

</details>

<details>
<summary><b>What mistakes can still slip past the guards?</b></summary>

Numbers, names and quotes are checked deterministically, and so is what a number describes when the sentence or the source says it. A claim with none of these in it isn't checked, and neither is a reversed cause. A wrong company also gets through when the source doesn't say whose number it is: the guards caught 13% of planted company swaps of that kind. In the baseline (before 0.3.0), 4.9% of fact sentences were unsupported or contradicted by their own sources; the eval report lists the error types.

</details>

<details>
<summary><b>How were the 47-day baseline metrics labeled?</b></summary>

Golden days were labelled blind by Claude subagents from Techmeme, Wikipedia Current Events, smol AINews and market close summaries, without seeing the brief. Sentence judgments were also made by Claude subagents. None of it has been reviewed by a person yet, so treat them as silver labels. The samples are small; the report gives confidence intervals.

</details>

<details>
<summary><b>Do I need a self-hosted RSSHub to run it?</b></summary>

No. 710 of the 808 sources work without it. The rest, most of them Chinese sites, stay off until you set `rsshub.base_url`; `docker compose` starts one for you.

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

Issues and PRs are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md), and [AGENTS.md](AGENTS.md) if you work with a coding agent. Changes to selection, prompts, clustering or grounding come with an eval run, so we can see whether they help, and `factpack demo` must still report 6/6.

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

FactPack builds on [RSSHub](https://github.com/DIYgod/RSSHub), [trafilatura](https://github.com/adbar/trafilatura), [feedparser](https://github.com/kurtmckee/feedparser) and [httpx](https://github.com/encode/httpx), and on the publishers who still offer RSS. The architecture diagrams are drawn with [diagram-design](https://github.com/cathrynlavery/diagram-design).

## 📄 License

Code: [Apache-2.0](LICENSE). Golden-day labels: [CC BY 4.0](eval/golden/LICENSE.md).

<div align="right"><a href="#readme-top"><sub>⬆ back to top</sub></a></div>
