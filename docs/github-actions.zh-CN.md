# 用 GitHub Actions 运行 FactPack（不用服务器）

[English](github-actions.md)

在你自己的仓库副本里，GitHub 每天早上替你跑一遍，把简报发到你的聊天软件。需要：一个 GitHub 账号、一个 DeepSeek API key、一个聊天渠道。设置大约 10 分钟。

费用：只有模型的调用费，从免费（有免费额度的服务）到每天几美分。公开仓库的 Actions 免费；私有仓库每月有 2000 分钟免费额度，每天跑一次只要几分钟。

## 1. 建一个自己的副本

- **Fork**（[点这里](https://github.com/Horace-Maxwell/factpack/fork)）：一键完成，以后点 **Sync fork** 就能同步更新。公开仓库的 fork 也是公开的：你的 key 别人看不到，但运行日志和每次生成的简报别人能看到、能下载。简报里只有公开新闻。
- **私有副本**：新建一个私有仓库，把 `https://github.com/Horace-Maxwell/factpack` 导入进去（GitHub 右上角 **+** → **Import repository**）。别人什么都看不到，但更新要手动做。

## 2. 填 key（Secrets）

在你的副本里：**Settings → Secrets and variables → Actions → Secrets → New repository secret**。

| Secret | 什么时候需要 | 从哪里拿 |
|---|---|---|
| `FACTPACK_DEEPSEEK_API_KEY`，或 `FACTPACK_GEMINI_API_KEY`、`FACTPACK_OPENROUTER_API_KEY`、`FACTPACK_OPENAI_API_KEY`、`FACTPACK_ANTHROPIC_API_KEY` | 必填其中一个 | [DeepSeek](https://platform.deepseek.com/api_keys)、[Gemini](https://aistudio.google.com/apikey)（有免费额度）、[OpenRouter](https://openrouter.ai/settings/keys)（有免费模型）、[OpenAI](https://platform.openai.com/api-keys)、[Anthropic](https://platform.claude.com/settings/keys) |
| `FACTPACK_FEISHU_WEBHOOK_URL`（+ `FACTPACK_FEISHU_SECRET`） | 飞书 | 群设置 → 群机器人 → 添加机器人 → 自定义机器人。只有开了"签名校验"才需要填 secret |
| `FACTPACK_WECOM_WEBHOOK_URL` | 企业微信 | 群聊 → 添加群机器人 → 复制 webhook 地址 |
| `FACTPACK_DINGTALK_WEBHOOK_URL`、`FACTPACK_DINGTALK_SECRET` | 钉钉 | 群设置 → 机器人 → 添加机器人 → 自定义；安全设置选"加签"，把密钥填进 secret |
| `FACTPACK_TELEGRAM_BOT_TOKEN`、`FACTPACK_TELEGRAM_CHAT_ID` | Telegram | 找 [@BotFather](https://t.me/BotFather) 建一个机器人；给它发一条消息，再打开 `https://api.telegram.org/bot<token>/getUpdates` 找到 chat id |
| `FACTPACK_DISCORD_WEBHOOK_URL` | Discord | 频道设置 → 整合 → Webhook → 新建 → 复制地址 |

只填你要用的渠道。

## 3. 选渠道和语言（Variables）

同一页的 **Variables** 标签 → **New repository variable**：

| Variable | 例子 | 作用 |
|---|---|---|
| `FACTPACK_DELIVERY` | `feishu` 或 `feishu,wecom` | 发到哪些渠道（可选 `feishu`、`wecom`、`dingtalk`、`telegram`、`discord_webhook`） |
| `FACTPACK_LLM_PROVIDER` | `deepseek` | 密钥对应的模型服务：`deepseek`（默认）、`gemini`、`openrouter`、`openai` 或 `anthropic` |
| `FACTPACK_SECTIONS` | `world,country-cn,science,sport` | 早报里有哪些版块（[完整列表](configuration.md#sections)）。默认：AI 深度版、全球、金融、技术 |
| `FACTPACK_LANGUAGE` | `zh` | 简报语言：`zh`（默认）或 `en` |
| `FACTPACK_TIMEZONE` | `Asia/Shanghai` | 决定"今天"是哪天。默认是美东时间，国内请填 `Asia/Shanghai` |

## 4. 打开并测试

1. 打开副本的 **Actions** 标签。如果是 fork，GitHub 会先让你确认：点 **I understand my workflows, go ahead and enable them**。
2. 点 **Daily brief** → **Run workflow** → mode 选 **test** → **Run workflow**。一分钟内，每个渠道应该收到一条测试消息。没收到的话，点开这次运行，看"Send a test message"那一步的输出。
3. 再跑一次，mode 选 **send**，马上收到今天的完整简报。

之后它每天自动运行。每次运行生成的简报还会保留 7 天，可以在运行页面的 **Artifacts** 里下载。

## 5. 改发送时间

编辑副本里的 `.github/workflows/daily-brief.yml`。时间是 UTC：

```yaml
    - cron: "23 22 * * *"   # 北京时间 06:23（同时把 FACTPACK_TIMEZONE 设成 Asia/Shanghai）
    - cron: "23 11 * * *"   # 纽约时间 06:23（夏令时 07:23），这是默认值
```

GitHub 的定时任务经常晚 5 到 30 分钟，整点更堵，所以分钟别选 0。

## 它是怎么工作的

- 每次运行之间，用 Actions 缓存保存一个小的状态目录：
  - 哪些已经发过，所以重跑也不会重复发送；
  - 最近 14 天的简报，所以已经报过的新闻会标成"延续报道"，不会当新闻再发一次；
  - 信源健康情况。

  什么都不会提交到你的仓库里。
- GitHub 会暂停 60 天没有动静的公开仓库里的定时任务。每次运行的最后一步会重新打开定时，所以不会被暂停。
- 它不会在原仓库里运行；在你填好所选服务的密钥之前也什么都不做，所以还没设置好的 fork 不会每天报错。

## 可选

- **更多信源**：大约 100 个信源需要自建 [RSSHub](https://github.com/DIYgod/RSSHub)。如果你有一个 GitHub 能访问到的 RSSHub，把地址填进变量 `FACTPACK_RSSHUB_URL`。
- **国内网络**：Actions 跑在 GitHub 的海外机器上，不需要代理。
- **其他设置**（版块、配额、存档）：见 [configuration.md](configuration.md)。Actions 上用上面几个变量就够了；要改更多，就在自己的电脑或服务器上运行（[deployment.md](deployment.md)）。

## 某天早上没收到

GitHub 的定时任务可能晚开始，偶尔会丢；运行本身也可能失败。所以工作流在第一次之后还有三次补跑（UTC `53 12`、`23 15`、`23 19`）。当天已经送达的话，补跑什么都不做；没送达就生成并发送，简报开头会写明晚了多久。改了第一次的时间，记得把这三行一起改。

想在"整天都没发出来"时收到提醒，可以加一个外部检查：在 [Healthchecks.io](https://healthchecks.io) 建一个检查（周期 1 天，宽限时间设成发送时间之后几个小时），把它的 ping 地址存成 Secret `FACTPACK_HEARTBEAT_URL`。没有简报发出时，它会发邮件或消息提醒你。
