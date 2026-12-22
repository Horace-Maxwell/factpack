# Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/arch-overview-dark.png">
  <img alt="FactPack architecture: a daily run called every 5 minutes drives the edition pipeline, which fetches 600+ sources, prompts an OpenAI-compatible LLM API and passes every draft to the guards before anything is published. Each day is saved locally for replay, and factpack check gives agents the same guards." src="assets/arch-overview-light.png" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/arch-edition-dark.png">
  <img alt="One edition in two lanes: code collects and freezes the day's input, the model triages and picks the lineup, code enforces quotas and dedup, the model writes the cards, and code's guards cut what the sources don't support before publishing." src="assets/arch-edition-light.png" width="100%">
</picture>

The diagrams are drawn with [diagram-design](https://github.com/cathrynlavery/diagram-design); their source is [`assets/src/diagrams.py`](assets/src/diagrams.py). The daily run's lifecycle is in [deployment.md](deployment.md).

```
fetch (defaults/sources*.yaml) ─► fresh_items ─► pool.json.gz ─► cluster ─► triage_pool ─► LLM triage ─► merge_events
   └ cache/<day>/        (freshness,      (frozen input)  (CJK-aware   (heuristic    (section,     (slug, URL,
                          cross-day URL)                   Jaccard)     pre-rank)     importance)   title sim)
                                                                                                      │
 polish ◄─ wrap ◄─ memory ◄─ grounded() ◄─ write_cards ◄─ enrich (full text) ◄─ enforce ◄─ LLM editor ◄┘
     │    (cover,  (already  (numbers,     (LLM, batched)  (trafilatura, page  (quotas,   (lineup,
     ▼     take)    told?)    names, quotes)                dates, text cache)  diversity) headline)
 digest.json
     ├─► render: Discord brief · WhatsApp · full Markdown ─► deliver (OpenClaw) ─► seen.sqlite
     └─► archive: git repo (md/json/jsonl, RSS, indexes, weekly/monthly) · Obsidian · evolve (self-maintenance)
```

## Modules

The main ones in detail. [COMPASS.md](../COMPASS.md) has one line for every module, generated from the code.

| Module | Responsibility |
|---|---|
| `fetch.py` | Source adapters (RSS/Atom, HN Algolia, Hugging Face papers/models/spaces, GitHub search, sitemaps, HTML lists, WordPress JSON, alphaXiv…), per-day raw cache, filters |
| `process.py` | Seen store (first-seen dates for undated items, delivered URLs), freshness window, near-duplicate clustering, heuristic pre-score |
| `pool.py` | The frozen daily input; rebuild a past day from the raw cache |
| `sections.py`, `providers.py`, `init.py` | What a reader chooses: the sections on offer and the feeds each brings, the model services and how each is asked, and the questions of `factpack init` |
| `editorial.py` | Choosing: LLM triage, the editor-in-chief, and the quotas and diversity rules code enforces on its lineup |
| `events.py` | Which reports are one story: merging, and the check that refuses to merge different subjects |
| `articles.py` | Article pages: the publisher's address behind a Google News link, the text, and the day the page says it was published; articles older than `window.page_max_age_days` are taken off their story |
| `cards.py` | Writing: cards and cover, each sentence through the guards |
| `grounding.py`, `verify.py` | The guards: numbers, names, quotes, causes and speakers checked against the sources, with a receipt per fact sentence; the optional semantic re-check |
| `memory.py` | Story memory: finds the similar cards of the last two weeks, asks the editor model whether one told the same event, then decides by rules: drop, label with what is new, or keep |
| `polish.py` | Last pass over the built edition: hollow cards, same-day duplicates, follow-up labels against the last 7 days, empty or meaningless fields, the one-minute version, calendar dates, spacing |
| `interests.py` | What the reader follows, hides and says about themselves: from settings or the app, matched on headlines, applied before the editor chooses |
| `reader/` | The app (`factpack open`): turns saved digests into small files, finds the earlier days of each story, and serves them on this machine only ([guide](app.md)) |
| `pipeline.py` | Pool → digest; shared by `daily` and `replay` so replays measure the shipping code |
| `edition.py`, `run.py` | One day's edition built, written and delivered once; the five-minute step that decides what is due |
| `llm.py`, `prompts.py` | OpenAI-compatible JSON calls, retries, same-provider fallback, usage stats; the prompt files (one set for the original Chinese edition, one general set per language that is filled from the sections), length caps and tolerant reading of replies |
| `render.py`, `deliver.py`, `reports.py` | Markdown and chat rendering; delivery to Discord webhooks, Telegram, or Discord/WhatsApp via OpenClaw, with a per-message ledger (retries never double-send); weekly and monthly reports |
| `archive.py`, `site.py`, `summaries.py` | Git archive with sanitization and secret scan, browsable indexes, LLM-written weekly and monthly summaries |
| `evolve.py` | Source health (auto-disable/re-enable), publisher feed discovery, people discovery, taxonomy signals |
| `entities.py` | The table of known names with their aliases in every language, shared by merging, memory and the archive indexes |
| `i18n.py` | Output language: labels, dates and section names for the written brief (`en`, `zh`) |
| `check.py` | `factpack check`: the grounding guards on any text against given sources, as a CLI (`--json`) and a function |
| `demo/` | `factpack demo`: fictional fixture plus a scripted model, run through the real pipeline, guards verified |
| `net.py` | Safe fetching of third-party pages: http(s) only, public hosts only (re-checked on redirects), size caps, robots.txt, one honest User-Agent |
| `evals/` | Metrics, recall against golden days, claim audit, blinded A/B, guards (planted errors) |

## Design rules

1. **The model proposes, code disposes.** Quotas, dedup, diversity, follow-up labels, number grounding and output sanitizing are deterministic checks after every LLM step.
   Fetched text is treated as untrusted data: it is serialized as JSON in prompts, and model output is stripped of links, markup and mentions.
2. **Everything is replayable.** The daily pool and article texts are saved, and `factpack replay` reruns the shipping pipeline on them.
3. **Never double-send, never rewrite history.** `factpack daily` is idempotent: it takes a lock, reuses an existing edition, and only sends to targets that haven't received it.
4. **Self-maintenance is reviewable.** `evolve` writes only to the instance's `state/` (or `<data home>/data/state` without an instance) and logs every change in `CHANGELOG-evolve.md`. New publishers wait in `sources.pending.yaml` until you approve them.
5. **Measure before merging.** See [eval/README.md](../eval/README.md).
