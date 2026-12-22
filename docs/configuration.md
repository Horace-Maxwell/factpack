# Configuration

`factpack init` asks a few questions and writes your settings, so most people never need this page. Run it again to change
an answer: it offers the earlier ones and keeps everything else in the file. For a script or an agent, the same answers are
options, and `--yes` asks nothing:

```bash
factpack init --yes --language en --sections "world, uk, science, climbing: ukclimbing.com" \
  --about "a nurse in Leeds" --follow "NHS" --length short --provider gemini --time 07:00
```

FactPack reads two layers on every run. Nothing is cached between runs.

| Layer | Where | What goes there |
|---|---|---|
| Defaults | `src/factpack/defaults/`, shipped in the package | `settings.yaml`, the sections on offer (`sections.yaml`), the source catalog (`sources*.yaml`), the entity table, the seed list of tracked people, and the prompts in `prompts/` |
| Instance | the directory named by `$FACTPACK_INSTANCE`, else `~/.factpack` (or `$FACTPACK_HOME`) once `factpack init` has written settings there | your `settings.yaml` (deep-merged over the defaults), your own `sources*.yaml` and `overrides.yaml`, and `state/` written by `factpack evolve` |

Merge rules:

- **Settings:** dicts are merged key by key; any other value, lists included, replaces the default.
- **Sources:** instance entries win over defaults with the same `id`, so you can redefine or disable a default source.
- **Missing instance:** if `FACTPACK_INSTANCE` points to a directory that doesn't exist, FactPack stops with an error instead of quietly running on defaults.

## Where data goes

The first match wins:

| Setup | `paths.data_dir: data` resolves to |
|---|---|
| With an instance | `<instance>/data` |
| `FACTPACK_HOME` is set | `$FACTPACK_HOME/data` |
| In a source checkout | `./data` |
| Otherwise (installed package) | `~/.factpack/data` |

Without an instance, evolve state goes to `<data>/state`, never into the package. Use `factpack status` to check what is configured.

## Instance layout

```
my-instance/
  settings.yaml          # delivery targets, archive repo, timezone, contact address
  sources.local.yaml     # optional extra sources (an entry with a default id overrides it)
  overrides.yaml         # optional: {disabled: {source-id: reason}}
  state/                 # managed by `factpack evolve` (commit it if the instance is a git repo)
    sources.auto.yaml    # discovered publisher feeds that are live
    sources.pending.yaml # discovered feeds waiting for review (never loaded)
    sources.people.yaml  # generated people-tracking feeds
    people.yaml          # tracked people (seed + discovered)
    overrides.yaml       # sources auto-disabled after repeated failures
    CHANGELOG-evolve.md  # every automatic change, by day
  data/                  # sqlite, feed cache, daily outputs (if paths.data_dir is relative)
```

Start from `instance.example/`.

## Sections

```yaml
# settings.yaml
sections: [world, country-gb, science, {key: sport, quota: 6}]
```

An edition has the sections you list, in that order. A section brings its own feeds; the feeds of sections you don't list
stay off. `quota` is the most stories a day.

| Key | |
|---|---|
| `world` `business` `technology` `science` `health` `climate` `sport` `culture` `games` | general sections, with 10 to 29 feeds each |
| `country-<code>` | one country's own news: `us gb ca au nz ie in sg za de fr es it jp kr cn hk tw my ph ng il pk br mx nl se fi pl pt ua ar id th vn ke gh`. Where there are few feeds, a news search is added |
| `ai-news` | AI as one section among others |
| `ai` `global` `finance` `tech` | the edition FactPack began as, and the default without `factpack init`: AI in depth (22 sub-sections), world, markets and a developer radar |

To make your own, give it a key, a name and a line about what belongs there. Its stories come from feeds you list under it in
your own `sources.yaml`, from a news search, or both:

```yaml
sections:
  - world
  - key: climbing
    name: Climbing
    desc: "Climbing: competitions, first ascents, access and gear. Not gym openings"
    quota: 3
    search: climbing          # headlines from Google News; leave it out when your own feeds are enough
```

```yaml
# sources.yaml, in the same folder
- {id: uk-climbing, name: UKClimbing, url: "https://www.example.com/feed", section: climbing, tier: editorial, lang: en}
```

`factpack init` writes both for you: answer `climbing: ukclimbing.com` and it looks for that site's feed. Every field a
section can have is explained at the top of
[sections.yaml](../src/factpack/defaults/sections.yaml), including `pick` and `write`, your extra rules for the model that
chooses the stories and the one that writes them.

## Models

`factpack init` sets this up. `factpack key <service>` stores or replaces a key: it asks without showing it, tries it, and
keeps it in `.env` beside your settings, readable only by you.

| `llm.provider` | Cost | Models used | Tested |
|---|---|---|---|
| `gemini` | free tier | Gemini 3.5 Flash-Lite, 3.8 Flash for the editor | against a stand-in of the service |
| `ollama` | free, on your computer | the largest text model you have installed, or `gemma4:12b` | against a stand-in of the service |
| `openrouter` | free models, 50 calls a day | whichever free model OpenRouter picks | against a stand-in of the service |
| `deepseek` | paid, a few cents an edition | DeepSeek V4 Flash and Pro | daily, in production |
| `openai` | paid, a few cents an edition | GPT-6 Luna | against a stand-in of the service |
| `anthropic` | paid, a few cents an edition | Claude Haiku 5.5 | the model wrote [test editions](../eval/README.en.md#general-editions); the service against a stand-in |

A stand-in is a small server that answers the way the service's documentation says it does, rate limits and refusals
included. If one of these behaves differently with your real key, please [open an issue](https://github.com/Horace-Maxwell/factpack/issues).

Naming the service is enough: it brings its models, how many calls it takes at a time and what it needs asked differently.
`llm.model` puts one model in every role; `triage_model`, `card_model`, `editor_model` and `fallback_model` set one each.

```yaml
llm:
  provider: openrouter
  model: deepseek/deepseek-chat
  editor_model: anthropic/claude-sonnet-4.5
```

- **Gemini's free tier** is not offered everywhere (not in mainland China or Hong Kong), and Google may use what you send to
  improve its products. FactPack sends news articles, and the line about you if you wrote one.
- **Ollama** answers slowly on most computers, so FactPack reads fewer stories with it (`selection.pool_per_section: 20`) and
  starts 90 minutes before the edition is due. It asks for a 16K context by itself (`llm.context`).
- **Any other service** with an OpenAI-style API works too: pick a name, set `FACTPACK_<NAME>_BASE_URL` and
  `FACTPACK_<NAME>_API_KEY`, and name your model. A service that refuses an optional field such as `temperature` is asked
  again without it.

## Secrets

No secret lives in settings files. All of these come from the environment, or from the `.env` beside your settings:

| Variable | Meaning |
|---|---|
| `FACTPACK_<PROVIDER>_API_KEY` | Key for the provider named in `llm.provider`, e.g. `FACTPACK_DEEPSEEK_API_KEY`. `<PROVIDER>_API_KEY` also works. |
| `FACTPACK_<PROVIDER>_BASE_URL` | Override the OpenAI-compatible endpoint. Built in for the services [above](#models). Non-local endpoints must be `https://`. |
| `FACTPACK_USE_OPENCLAW=1` | Opt-in fallback: read keys from an [OpenClaw](https://github.com/openclaw/openclaw) config (`$OPENCLAW_HOME/openclaw.json`). |
| `FACTPACK_GITHUB_TOKEN` | Optional, for the GitHub search sources (higher rate limits). Sent only to `api.github.com`. Use a read-only token. |
| `FACTPACK_DISCORD_WEBHOOK_URL`, `FACTPACK_TELEGRAM_BOT_TOKEN`, `FACTPACK_TELEGRAM_CHAT_ID` | Delivery credentials (see below). |
| `FACTPACK_FEISHU_WEBHOOK_URL`, `FACTPACK_FEISHU_SECRET`, `FACTPACK_WECOM_WEBHOOK_URL`, `FACTPACK_DINGTALK_WEBHOOK_URL`, `FACTPACK_DINGTALK_SECRET` | Feishu/Lark, WeCom (企业微信) and DingTalk group bots (see below). The secrets are optional signing keys. |

## Delivery

Enable any number of targets. `factpack daily --send` delivers to all of them. A ledger per target makes retries safe: nothing is sent twice. A credential in the environment is not enough on its own: the target must also be `enabled: true` in settings, or listed in `FACTPACK_DELIVERY` (comma-separated, e.g. `telegram,feishu`), which is how the [GitHub Actions workflow](github-actions.md) switches channels on. An explicit `enabled: false` in settings always wins.

To check a new setup without building a brief, run `factpack send-test`: it sends one short message to every enabled target and prints what happened.

Once a day is delivered, its edition is frozen: `factpack daily --rebuild` refuses to replace it unless you add `--force`, and `factpack render` writes `.preview` files instead. Cross-day dedup and story memory count only delivered days (or every built day when no target is configured). `selection.story_memory_days: 0` turns story memory off; `window.page_max_age_days` sets how old an article may be by its own page's date.

```yaml
delivery:
  send_at: "09:00"                  # with --hold, wait until this local time
  app: true                         # reading it in the app is enough: the day counts as delivered with no chat at all
  discord_webhook: {enabled: true}  # URL from FACTPACK_DISCORD_WEBHOOK_URL (or url: here); @-mentions are disabled
  telegram: {enabled: true}         # FACTPACK_TELEGRAM_BOT_TOKEN + chat_id here or FACTPACK_TELEGRAM_CHAT_ID
  discord: {enabled: true, channel: discord, account: default, target: "channel:…"}   # via the OpenClaw CLI
  whatsapp: {enabled: true, target: "…@g.us"}                                        # via OpenClaw, see note
  feishu: {enabled: true}           # FACTPACK_FEISHU_WEBHOOK_URL (+ FACTPACK_FEISHU_SECRET if signing is on)
  wecom: {enabled: true}            # FACTPACK_WECOM_WEBHOOK_URL
  dingtalk: {enabled: true}         # FACTPACK_DINGTALK_WEBHOOK_URL (+ FACTPACK_DINGTALK_SECRET if signing is on)
```

Feishu, WeCom and DingTalk get the chat version as markdown, split to each bot's size limit (WeCom: 4,000 bytes per message), one message a second. Their webhooks cannot carry files, so the full Markdown edition is not attached. Each needs a group bot ("custom bot" / "群机器人"):

- **Feishu/Lark**: group settings → Bots → Add bot → Custom bot. If you turn on signature verification (签名校验), put the secret in `FACTPACK_FEISHU_SECRET`.
- **WeCom (企业微信)**: group → Add group bot → copy the webhook URL.
- **DingTalk**: group settings → Bots → Add robot → Custom. DingTalk requires a security setting: choose signing (加签) and put the secret in `FACTPACK_DINGTALK_SECRET`. A keyword rule only works if every message contains the keyword, which a brief does not guarantee.

Note on WhatsApp: OpenClaw delivers to WhatsApp through a linked WhatsApp Web session. That is not an official API and can be logged out or blocked; use it at your own risk.

## Being a good citizen

| Key | Default | Effect |
|---|---|---|
| `fetch.user_agent` | `FactPack/0.1 (+repo URL)` | One honest User-Agent for every request. A source can set its own `user_agent`, and `fetcher: curl` to be fetched with the curl binary (some hosts reject Python's TLS handshake). |
| `fetch.per_host` | 2 | At most this many concurrent requests per host. `Retry-After` is honoured on HTTP 429. |
| `fetch.respect_robots` | true | Article pages and feed discovery obey robots.txt. Catalog feeds and APIs are machine endpoints. |
| `fetch.sec_user_agent` | none | SEC EDGAR sources are skipped until this contains a contact email. |
| `fetch.resolve_google_news` | false | Opt-in: decode Google News redirect links through Google's internal web endpoint, which is not a public API. |
| `rsshub.base_url` | empty | Sources written as `{rsshub}/…` need a self-hosted [RSSHub](https://github.com/DIYgod/RSSHub) and stay off until this is set. |
| `evolve.review_new_sources` | true | Newly discovered publisher feeds wait in `state/sources.pending.yaml` until you move them to `sources.auto.yaml`. |

Article pages and feed discovery requests also go through `factpack.net`:

- only http(s);
- the host must resolve to a public address, checked again on every redirect;
- the body size is capped.

## Output language

```yaml
output:
  language: en   # en: English · zh: Simplified Chinese (the default without `factpack init`)
```

The language of the written brief: labels, dates, section names (`name_en` in the section list), length caps and the
prompts. Each language has its own prompts, written in that language. On one real day with the same small model, the
English edition read at least as well as the Chinese one ([measurement](../eval/README.en.md#general-editions)). Sources can be in any language; numbers are
matched by value across languages.

## About you

```yaml
# instance settings.yaml
reader:
  about: "I run a small robotics company in Lyon and invest a little on the side."
  follow: [Northwind Labs, robotics]
  hide: [cricket]
```

All three are optional; without them nothing about the edition changes. `about` is given to the models that choose and
write, so what counts as important, and why it matters, is judged for you. `follow` adds 1.5 points (of 10) to the
importance of stories whose headline or subject matches, keeps up to 20 of them in the running past the usual cap, and
tells the editor to prefer them. `hide` leaves out stories whose own headline or subject matches. Choices made in
[the app](app.md) are kept in `<data>/interests.json` and win over `follow` and `hide` here.

## Other settings

| Key | Default | Notes |
|---|---|---|
| `timezone` | `America/New_York` | Sets "today" and the meaning of `delivery.send_at`. |
| `window.news_max_age_hours` | 36 | Older items are not news today. |
| `selection.*` | — | `pool_per_section` (60): how many stories of each section the model sorts. `editor_pool`: how many the editor sees. Minimum importance. |
| `quality_gate.*` | — | Minimum written stories (12, or half of what a shorter edition asks for) and maximum source-failure ratio; gated days are not delivered. |
| `archive.*` | off until `archive.repo` is set | For people who want their editions in a git repo; its own pages are in Chinese. Commits daily Markdown/JSON, an RSS feed, indexes and weekly/monthly reports into a git repo; an Obsidian vault is optional. `commit_trailer`, `add_paths` and `run_verify` (run the repo's own verifier, off by default) are configurable. |

## Checking against the sources

The rules in `src/factpack/grounding.py` always run on every sentence a model writes: numbers (value, unit,
currency, what they describe), names, quotes, and in fact fields (headline, body, context, what's next) causes and
who said what. Each fact sentence that survives is stored with the source sentence that supports it (`evidence` in
the digest) and shown under the card in the Markdown edition and on the site.

An optional second pass sends the sentences the rules cannot judge (negations, "already happened" vs "planned",
causes, who said it, sentences with nothing to anchor them) to a model, with the card's whole source:

```yaml
verify:
  mode: llm            # off (default) | llm
  max_sentences: 300   # per edition
  batch: 20
llm:
  verify_model: deepseek-v4-flash   # any OpenAI-compatible model, including a local one
```

The model must answer supported / contradicted / unsupported / unclear and quote the source word for word; code
checks the quote. A sentence is cut only on contradicted or unsupported. If the call fails, the edition goes out with
the rule-checked cards unchanged. Measured results are in [eval/README.en.md](../eval/README.en.md#guards).

## Schedule and monitoring

`factpack run`, called every few minutes by a scheduler, decides what to do from these (all times in `timezone`).
See [deployment](deployment.md#how-the-daily-run-keeps-going).

| Key | Default | Notes |
|---|---|---|
| `schedule.prepare_at` | `08:30` | Start building the day's edition (at the latest 30 minutes before `send_at`). |
| `delivery.send_at` | `09:00` | Send time; an edition built earlier is held until then. Empty: send as soon as it is built. |
| `schedule.give_up_at` | `23:00` | Stop retrying for the day and say so once; tomorrow starts fresh. |
| `schedule.late_note_after_min` | 30 | An edition sent this much after `send_at` starts with how late it is, and why. |
| `schedule.alert_after_min` | 20 | Tell the chat once if the brief is still not out this long after `send_at`. |
| `schedule.max_run_min` | 180 | A run holding the lock longer than this is treated as stuck and stopped by the next call. |
| `schedule.after_delivery` | `[]` | Tasks to run once after delivery, in order: `evolve`, `archive`, `reports`. |
| `monitoring.heartbeat_url` | empty | A Healthchecks.io-compatible URL: pinged at `/start`, on delivery, and at `/fail` when the day is given up. The outside service tells you when no brief went out, even if the machine is off. |

`factpack doctor` checks the machine (scheduler, sleep, restart after power loss, automatic login, disk, network)
and this configuration, and prints the fix for anything that would stop the daily run.

## Environment variables

| Variable | Meaning |
|---|---|
| `FACTPACK_INSTANCE` | Path of your instance directory |
| `FACTPACK_HOME` | Where `factpack init` puts your settings and data (default `~/.factpack`); wins over a checkout's `./data` |
| `FACTPACK_CONFIG_DIR` | Use another defaults directory |
| `FACTPACK_ARCHIVE_REPO`, `FACTPACK_VAULT` | Override `archive.repo` and `archive.vault` |
| `FACTPACK_DELIVERY` | Comma-separated delivery targets to switch on, e.g. `telegram,feishu` (see Delivery) |
| `FACTPACK_LANGUAGE` | Override `output.language` (`zh` or `en`) |
| `FACTPACK_SECTIONS` | Override `sections`, e.g. `world,country-us,science` |
| `FACTPACK_LLM_PROVIDER` | Override `llm.provider`; its usual models come with it |
| `FACTPACK_TIMEZONE` | Override `timezone`, e.g. `Asia/Shanghai` |
| `FACTPACK_RSSHUB_URL` | Override `rsshub.base_url` |
| `FACTPACK_SEND_AT`, `FACTPACK_PREPARE_AT` | Override `delivery.send_at` and `schedule.prepare_at` (`HH:MM`) |
| `FACTPACK_HEARTBEAT_URL` | Override `monitoring.heartbeat_url` |

Any of these, and the API keys, can also go in `<instance>/.env` (or `$FACTPACK_HOME/.env`) as `KEY=value` lines.
FactPack reads that file at start-up without overriding variables that are already set, so a scheduled job needs no
secrets in its definition. Keep it private: `chmod 600`.
