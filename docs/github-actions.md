# Run FactPack on GitHub Actions (no server)

[简体中文](github-actions.zh-CN.md)

Your own copy of the repo builds the brief every morning on GitHub's machines and sends it to your chat. You need a GitHub account, a key for one [model service](configuration.md#models) and one chat channel. Setup takes about ten minutes.

What it costs: the model, from nothing (free tiers) to a few cents a day. Actions minutes are free for public repos; a private repo gets 2,000 free minutes a month, and a daily run takes a few minutes.

## 1. Make your copy

- **Fork** ([Fork](https://github.com/Horace-Maxwell/factpack/fork)): one click, and you can pull updates later with **Sync fork**. A fork of a public repo is public: your keys stay hidden, but anyone can see the run logs and download the brief from a run. The brief only contains public news.
- **Private copy**: create a new private repository and import `https://github.com/Horace-Maxwell/factpack` into it (GitHub: **+** → **Import repository**). Nothing is visible to others. Updates are manual.

## 2. Add your keys (Secrets)

In your copy: **Settings → Secrets and variables → Actions → Secrets → New repository secret**.

| Secret | Needed for | Where to get it |
|---|---|---|
| `FACTPACK_DEEPSEEK_API_KEY`, or `FACTPACK_GEMINI_API_KEY`, `FACTPACK_OPENROUTER_API_KEY`, `FACTPACK_OPENAI_API_KEY`, `FACTPACK_ANTHROPIC_API_KEY` | one of them, always | [DeepSeek](https://platform.deepseek.com/api_keys), [Gemini](https://aistudio.google.com/apikey) (free tier), [OpenRouter](https://openrouter.ai/settings/keys) (free models), [OpenAI](https://platform.openai.com/api-keys), [Anthropic](https://platform.claude.com/settings/keys) |
| `FACTPACK_TELEGRAM_BOT_TOKEN`, `FACTPACK_TELEGRAM_CHAT_ID` | Telegram | Create a bot with [@BotFather](https://t.me/BotFather); send it a message, then open `https://api.telegram.org/bot<token>/getUpdates` to find your chat id |
| `FACTPACK_DISCORD_WEBHOOK_URL` | Discord | Channel settings → Integrations → Webhooks → New webhook → Copy URL |
| `FACTPACK_FEISHU_WEBHOOK_URL` (+ `FACTPACK_FEISHU_SECRET`) | Feishu / Lark | Group settings → Bots → Add bot → Custom bot. Add the secret only if you turned on signature verification |
| `FACTPACK_WECOM_WEBHOOK_URL` | WeCom (企业微信) | Group → Add group bot → copy the webhook URL |
| `FACTPACK_DINGTALK_WEBHOOK_URL`, `FACTPACK_DINGTALK_SECRET` | DingTalk | Group settings → Bots → Add robot → Custom; choose signing (加签) as the security setting |

Set only the channels you use.

## 3. Choose channels, sections and language (Variables)

Same page, **Variables** tab → **New repository variable**:

| Variable | Example | Meaning |
|---|---|---|
| `FACTPACK_DELIVERY` | `telegram` or `feishu,wecom` | Which channels get the brief (`telegram`, `discord_webhook`, `feishu`, `wecom`, `dingtalk`) |
| `FACTPACK_LLM_PROVIDER` | `gemini` | The model service your key is for: `deepseek` (default), `gemini`, `openrouter`, `openai` or `anthropic` |
| `FACTPACK_SECTIONS` | `world,country-us,science,sport` | What is in it ([the list](configuration.md#sections)). Default: AI in depth, world, markets and tech |
| `FACTPACK_LANGUAGE` | `en` | Language of the brief: `en` or `zh` (default) |
| `FACTPACK_TIMEZONE` | `America/New_York` | Decides what "today" is. Default `America/New_York`; use `Asia/Shanghai` for China |

## 4. Turn it on and test

1. Open the **Actions** tab of your copy. On a fork, GitHub first asks you to confirm: click **I understand my workflows, go ahead and enable them**.
2. Click **Daily brief** → **Run workflow** → mode **test** → **Run workflow**. Each channel should get a one-line test message within a minute. If not, open the run and read the "Send a test message" step.
3. Run it again with mode **send** to get today's full brief now.

From then on it runs by itself every day. Each run also keeps the brief as a download for 7 days (the run's **Artifacts**).

## 5. Change the time

Edit `.github/workflows/daily-brief.yml` in your copy. The schedule is in UTC:

```yaml
    - cron: "23 11 * * *"   # 06:23 New York (07:23 in summer)
    - cron: "23 22 * * *"   # 06:23 Beijing (set FACTPACK_TIMEZONE to Asia/Shanghai)
```

GitHub may start scheduled runs 5 to 30 minutes late, more around the top of the hour, so pick a minute that isn't 0.

## How it works

- The workflow keeps a small state folder between runs in the Actions cache: what was already sent (so a re-run never sends twice), the last 14 days of editions (so a story you already got shows up as a follow-up, not as news) and feed health. Nothing is committed to your repo.
- GitHub pauses scheduled workflows in public repos after 60 days without activity. The last step of each run switches the schedule back on, so this does not happen.
- It never runs in the upstream repo, and it does nothing until the key of the chosen service is set, so an unconfigured fork stays quiet.

## Optional

- **More sources**: about 80 sources need a self-hosted [RSSHub](https://github.com/DIYgod/RSSHub). If you run one that GitHub can reach, put its URL in the variable `FACTPACK_RSSHUB_URL`.
- **Other settings** (a line about you, topics of your own, quotas, archive): see [configuration.md](configuration.md). On Actions, the variables above cover the common ones; for more, run FactPack on your own machine or server ([deployment.md](deployment.md)).

## If a morning is missed

GitHub may start a scheduled run late or drop it, and a run can fail. The workflow has three catch-up runs after the
first one (`53 12`, `23 15` and `23 19` UTC). Each does nothing if the day was already delivered; otherwise it builds
and sends, and the brief says at the top how late it is. If you move the first time, move these with it.

To hear about a day with no brief at all, add an outside check: create one on [Healthchecks.io](https://healthchecks.io)
(period 1 day, grace time a few hours past your send time) and save its ping URL as the secret
`FACTPACK_HEARTBEAT_URL`. It emails or messages you when no brief went out.
