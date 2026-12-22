<a name="readme-top"></a>

[English](README.md) · **简体中文** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md)

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
  <img alt="FactPack：你的个人每日新闻简报助手" src="docs/assets/banner-light.png" width="100%">
</picture>

### 自己部署，看什么由你定，在它自己的阅读器或聊天里读。免费模型就能用起来。

[![CI](https://img.shields.io/github/actions/workflow/status/Horace-Maxwell/factpack/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI)](https://github.com/Horace-Maxwell/factpack/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-Apache--2.0-2a78d6?style=for-the-badge&logo=apache&logoColor=white)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![Agent Skill](https://img.shields.io/badge/agent%20skill-Claude%20Code%20%C2%B7%20Codex-cc785c?style=for-the-badge&logo=anthropic&logoColor=white)](#-在-ai-agent-里使用)

[![Demo](https://img.shields.io/badge/demo-offline%20%C2%B7%20no%20key-0b0b0b?style=flat-square)](#-亲眼看核验怎么拦错)
[![DeepSeek](https://img.shields.io/badge/DeepSeek-4d6bfe?style=flat-square&logo=deepseek&logoColor=white)](docs/configuration.md#models)
[![Gemini](https://img.shields.io/badge/Gemini-%E5%85%8D%E8%B4%B9%E9%A2%9D%E5%BA%A6-4285f4?style=flat-square&logo=googlegemini&logoColor=white)](docs/configuration.md#models)
[![Ollama](https://img.shields.io/badge/Ollama-%E6%9C%AC%E6%9C%BA%E8%BF%90%E8%A1%8C-0b0b0b?style=flat-square&logo=ollama&logoColor=white)](docs/configuration.md#models)
[![Discord](https://img.shields.io/badge/Discord-5865f2?style=flat-square&logo=discord&logoColor=white)](docs/configuration.md#delivery)
[![Telegram](https://img.shields.io/badge/Telegram-26a5e4?style=flat-square&logo=telegram&logoColor=white)](docs/configuration.md#delivery)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-25d366?style=flat-square&logo=whatsapp&logoColor=white)](docs/configuration.md#delivery)
[![RSS](https://img.shields.io/badge/RSS%20feed-f99b39?style=flat-square&logo=rss&logoColor=white)](#-每天自动运行)

**[🚀 快速开始](#-快速开始)** · **[🌐 在线演示](https://horace-maxwell.github.io/factpack/zh/)** · **[🔍 跑一下演示](#-亲眼看核验怎么拦错)** · [🧪 核验任意文本](#-核验任意文本) · [🤖 Agent Skill](#-在-ai-agent-里使用) · [📊 准确度](#-准确度如何) · [🧭 工作原理](#-工作原理)

</div>

**在 AI Agent 里用**（Claude Code）：

```
/plugin install factpack --marketplace Horace-Maxwell/factpack
```

**Codex、Cursor、Gemini CLI 等支持 [Agent Skills](https://agentskills.io) 的工具：**`npx skills add Horace-Maxwell/factpack -g` · **在本机跑：**`uv tool install factpack && factpack init`

---

FactPack 是一个自己部署的简报助手，看什么由你定：国际、你所在的国家、科学、体育、AI，或者你自己的话题。它读几百个信源，挑出重要的事，每天写一份简短的早报，中文或英文。每条新闻都链接到来源；数字、人名或引语在来源里找不到的句子，会被删掉。

<details>
<summary><kbd>目录</kbd></summary>

- [📸 截图](#-截图)
- [💡 能用它做什么](#-能用它做什么)
- [⚡ 为什么用 FactPack](#-为什么用-factpack)
- [✨ 功能](#-功能)
- [🔍 亲眼看核验怎么拦错](#-亲眼看核验怎么拦错)
- [🧪 核验任意文本](#-核验任意文本)
- [🤖 在 AI Agent 里使用](#-在-ai-agent-里使用)
- [📊 准确度如何？](#-准确度如何)
- [🚀 快速开始](#-快速开始)
- [🌐 输出语言](#-输出语言)
- [🧭 工作原理](#-工作原理)
- [📬 每天自动运行](#-每天自动运行)
- [🔬 每次改动都要量化](#-每次改动都要量化)
- [📍 路线图](#-路线图)
- [❓ 常见问题](#-常见问题)
- [🤝 参与贡献](#-参与贡献)

</details>

## 📸 截图

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/app-zh-dark.png">
  <img alt="宽屏上的阅读器：左边是栏目，中间是当天的日报；一句话被标出，旁边是它在来源里的原句和来源名称。" src="docs/assets/app-zh-light.png" width="100%">
</picture>

<p align="center"><sub>阅读器，内容是演示用的虚构新闻。能对上来源的句子后面有一个小勾，点一下就能看到原句。</sub></p>

<table>
  <tr>
    <td width="50%" align="center"><img src="docs/assets/app-zh-phone.png" alt="两个手机画面：当天的日报；一条新闻，展开了来源原句，下面列出之前两天的报道。"><br><sub><b>在手机上</b>：一份日报，和一条新闻的来龙去脉</sub></td>
    <td width="50%" align="center"><img src="docs/assets/shot-chat-zh.png" alt="发到聊天频道里的早报：封面句、一分钟版，然后是 AI 版块，每条都附来源链接。"><br><sub><b>在聊天里</b>，每天早上</sub></td>
  </tr>
</table>

<details>
<summary><b>英文版</b></summary>
<br>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/app-dark.png">
  <img alt="同一个阅读器和同一份日报的英文版。" src="docs/assets/app-light.png" width="100%">
</picture>
</details>

## 💡 能用它做什么

- **做一份自己的早报。** `factpack init` 问你想看什么、你是谁、多长，然后写好今天的一份。版块、国家和话题都[由你选](docs/configuration.md#sections)。
- **在自己的阅读器里读。** `factpack open` 在浏览器里打开你所有的日报。它运行在你自己的电脑上，不用注册，也不上传任何内容（[说明](docs/app.md)）。
- **发到聊天里。** 同一份早报的短版，每天早上发到 Discord、Telegram 或 WhatsApp。每条新闻都链接到来源。
- **发 AI 摘要之前先核一遍。** `factpack check draft.md -s <article-url>` 会标出数字、名字或引语得不到来源支持的句子。
- **给你的 Agent 加一道核验。** FactPack 的 Skill 会教 Claude Code、Codex 等 Agent 在回答前先跑核验，把标出的问题改掉。
- **量化一次 prompt 或模型的改动。** 用改过的流水线回放任意一天的冻结输入，再给召回、逐句核查和盲评 A/B 打分。

## ⚡ 为什么用 FactPack

想跟上新闻，通常意味着上班前先打开几十个标签页和订阅源。FactPack 在夜里替你读完，早上把一份附来源链接的简短简报发到你的聊天里。

| | 常见的 AI 新闻摘要 | FactPack |
|---|---|---|
| **话题** | 别人选好的 | 10 个通用版块、37 个国家，或你自己起名的话题 |
| **信源** | 寥寥几个订阅源 | 目录里 808 个；失效的源自动停用，新媒体自动提名 |
| **选稿** | 一个 prompt | 模型初筛 → 模型总编 → 配额、多样性、去重由代码强制执行 |
| **编造数字** | 看不出来 | 句中数字在所引文章里找不到，这句就删掉，简报里注明删了几句 |
| **提示注入** | 网页说什么就听什么 | 原文只作为数据传给模型；模型输出会去掉 @提及、链接和标记 |
| **重复** | 常见 | 跨天去重，后续报道单独标注 |
| **质量** | "相信我们" | [公开评测](eval/BASELINE.md)，漏报照登；每天的输入都冻结保存 |

## ✨ 功能

<table>
  <tr>
    <td width="33%" valign="top"><h3>📖 自带阅读器</h3>可以只读一分钟版，也可以读全部。能搜索以往每一天、收藏、收听，有浅色和深色，手机上也能读。</td>
    <td width="33%" valign="top"><h3>🔎 每句话背后的原句</h3>点一下句子后面的小勾，就能看到它在来源里的原句，并打开原文。有句子被删时，也能看到删了哪句、为什么。</td>
    <td width="33%" valign="top"><h3>🧵 一件事的来龙去脉</h3>有后续的新闻会注明，点开就能看到之前读过的报道。可以关注或隐藏某个名字或话题。</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>📬 每天早上发到聊天</h3>每天早上一份简短的简报，发到 Discord、Telegram 或 WhatsApp，另有 Markdown、RSS 和 git 存档。不会重复发送。</td>
    <td width="33%" valign="top"><h3>📡 几百个信源</h3>目录里有 808 个，从通讯社到学术期刊。选了哪些版块就读哪些信源，每天约 50 到 400 个。失效的源自动停用，新的源自动提名。</td>
    <td width="33%" valign="top"><h3>🌐 中文和英文</h3>各有各的 prompt，不是互相翻译；信源可以是任何语言。</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>✂️ 严格配额与去重</h3>模型负责挑选和写作；配额、去重和多样性由确定性代码在发布前执行。</td>
    <td width="33%" valign="top"><h3>🤖 Agent Skill</h3>一个 Skill 文件，Claude Code、Codex 和 50 多个支持 Agent Skills 的工具都能用：核验、演示、出简报。</td>
    <td width="33%" valign="top"><h3>▶️ 2 秒离线演示</h3>不用 API key：<code>uvx factpack demo</code> 用 12 篇虚构文章验证全部 6 道核验。</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>🛡️ 确定性核验</h3>数字按数值、单位和币种比对，名字和引语都要能在来源里找到，再去掉标记防提示注入。</td>
    <td width="33%" valign="top"><h3>🧪 核验任意文本</h3>同一套核验，做成了命令行工具和 Python 函数，支持 JSON 输出和退出码，方便 Agent 和 CI 调用。</td>
    <td width="33%" valign="top"><h3>⏪ 可回放的冻结输入评测</h3>每天的输入都冻结，改动可以回放，并用召回、逐句核查和盲评 A/B 打分。</td>
  </tr>
</table>

<div align="right"><a href="#readme-top"><sub>⬆ 回到顶部</sub></a></div>

## 🔍 亲眼看核验怎么拦错

演示用十二篇虚构文章跑真实的流水线，离线，不用 API key。模型换成了一个"剧本模型"，它会犯真实模型常犯的错；它后面的每一步都是生产代码，演示最后还会检查写出来的简报，确认每个错误都被拦下了。

```bash
uvx factpack demo --lang zh   # 约 2 秒，完整的中文简报写到 ~/.factpack/data/demo/
uvx factpack demo --lang zh --open   # 跑完直接在阅读器里看
uvx factpack demo             # 同上，输出英文
```

<p align="center">
  <img src="docs/assets/demo.svg" width="760" alt="终端运行 factpack demo：12 篇虚构文章聚成 9 条新闻；编造的数字、错误的标题、篡改的引语和提示注入都被拦下；数值相等的写法（$1.2bn = $1.2 billion）被保留；6 道核验全部守住。">
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/guards-zh-dark.png">
  <img alt="核验前后对比：无依据的'净利润增长 48%'被删；声称降息 50 个基点的标题换成有依据的'维持利率 3.25% 不变'；编造的引语被删；新闻稿里埋的 @everyone 和链接被清掉；'12 亿美元'与原文的 $1.2 billion 相等，保留。" src="docs/assets/guards-zh-light.png" width="100%">
</picture>

> [!NOTE]
> **核验目前管什么。** 发出去之前，模型写的每一句都由代码（不是模型）对照来源检查一遍。数字要在数值、类型和币种上都对得上：`12 亿` 能对上 `1.2 billion` 和 `$1.2bn`，但 `48%` 不等于 `48`，`2 个百分点` 不等于 `2%`，`$1.2bn` 也不等于 `¥1.2bn`；中文数字（十二亿、三成）和英文数字词也认得。句子里说这个数是哪项指标、涨还是跌、属于哪家公司，来源里就不能把它说成别的；伤亡人数还要求来源里这个数说的正是伤亡。英文名字、常见的中文名字（英伟达 = Nvidia）、引语（逐字）和说话人都必须出现在来源里。事实句里说的原因（"因为""导致"）和说话人（"X 称"）也要在来源里找得到。模型的输出一律是纯文本：没有 @提及、链接、标记或代码。留下来的每一句事实都附**原文依据**：卡片下面列出支撑它的那句原文（71% 的事实句有；抽查 80 条，79 条确实支撑）。在 8 天生产数据上往已发出的句子里故意改错：0.3 起就测的 10 类，规则抓住 92.4%；加上否定、"已做"和"计划"互换这类规则看不出的错，15 类合计抓住 65.4%。可选的语义复核（`verify.mode: llm`）把这些句子交给模型判断，模型必须逐字引用原文；打开后 15 类合计估计能抓住约 86%。仍然拦不住的：来源在别处用到了同一个数字却没说它是什么，以及来源没说清是谁的数字时把公司换掉的一部分情况（[怎么测的](eval/README.md#核验层改错测试)）。

## 🧪 核验任意文本

核验也能用在不是 FactPack 写的文本上：一段摘要、一份 newsletter 草稿、Agent 给出的回答。把文本和它声称依据的来源一起交给它就行。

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
<summary><b>给 Agent 和 CI 用的 JSON · Python</b></summary>

`--json` 输出机器可读的报告。退出码：所有句子都通过时是 `0`，有句子被标出时是 `3`，输入有误时是 `1`，CI 和 Agent 可以据此分别处理。

```bash
uv run factpack check draft.md -s https://example.com/article --json
```

```python
from factpack.check import check_text

report = check_text(draft, [source_text])
report["flagged"]      # 数字、名字或引语没有依据的句子
report["clean_text"]   # 有依据的句子，已清理过
```

抓取来源 URL 的方式和流水线抓文章一样：只用一个如实写明项目的 User-Agent，遵守 robots.txt，只访问公网主机。不含数字、名字或引语的说法不做判断。

</details>

## 🤖 在 AI Agent 里使用

FactPack 自带一个 [Agent Skill](skills/factpack/SKILL.md)：它教你的 Agent 先把草稿存下来，用 `factpack check` 对照来源核验，标出的句子要么改掉要么删掉，然后再跑，直到全部通过。它也能跑演示、生成简报。

| Agent | 安装 |
|---|---|
| Claude Code | `/plugin install factpack --marketplace Horace-Maxwell/factpack` |
| Codex、Cursor、Gemini CLI、Copilot 等支持 Agent Skills 的工具 | `npx skills add Horace-Maxwell/factpack -g` |
| 任何能执行 shell 命令的工具 | `uvx --from git+https://github.com/Horace-Maxwell/factpack factpack check …` |

装好后直接说就行：*"发出去之前，帮我对照这三个链接核一下这段摘要。"*

<div align="right"><a href="#readme-top"><sub>⬆ 回到顶部</sub></a></div>

## 📊 准确度如何？

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/scoreboard-dark.png">
  <img alt="公开基线：必收召回 64.7%（目标 85%），无依据事实句 4.9%（目标 2%），单一信源新闻 53%（目标 35%），未标注的跨天重复每天 0.6 条（目标 0），按时送达 44/47（目标 47/47）。" src="docs/assets/scoreboard-light.png" width="100%">
</picture>

| 指标 | 基线 | 目标 |
|---|---|---|
| 必收事件当天报道 | 64.7%（51 个事件） | ≥ 85% |
| 与自身来源对不上的事实句 | 4.9%（185 句） | ≤ 2% |
| 只有单一信源的新闻 | 53% | ≤ 35% |
| 未标注的跨天重复 | 0.6 / 天 | 0 |
| 按时送达的期数 | 44 / 47 | 47 / 47 |

基线来自 47 天生产数据（简体中文输出）、8 个盲标黄金日和 64 张抽样卡片的逐句核查，测的是 0.3.0 之前的生产引擎。0.3.0 重写了核验，单独测过（在 8 天生产数据上做改错测试和删句统计，见上文），逐句核查还没有用新核验重跑。完整报告（含置信区间和错误类型）见 [eval/BASELINE.md](eval/BASELINE.md)。

<details>
<summary><b>注意事项</b></summary>

- 黄金日由 Claude 子代理盲标：只看公开资料（Techmeme、Wikipedia Current Events、smol AINews、市场收盘综述），看不到被测简报。逐句判定也由 Claude 子代理完成。两者都还没有经过人工复核，应视为"银标"。
- 核查用的是事后重新抓取的原文，不是写稿时看到的那份。
- 样本小，置信区间宽。

</details>

## 🚀 快速开始

```bash
uv tool install factpack     # 或者：pipx install factpack
factpack init                # 回答几个问题，今天的早报写好后会在阅读器里打开
```

它会问你想看哪些版块、你是谁（一句话，可以不填）、早报多长、用哪个模型写、要不要同时发到聊天。直接回车就用建议的答案。之后：

```bash
factpack open                # 随时打开以往的早报
factpack schedule install    # 每天早上写一份
factpack init                # 改任何一个答案
```

**模型。** 前三种可以免费用（[详情](docs/configuration.md#models)）：

| | 费用 | 新闻内容交给谁 |
|---|---|---|
| **Gemini** | 有免费额度，不用绑卡；部分国家和地区不可用 | Google，免费额度下它可能用来改进产品 |
| **Ollama** | 免费，约占 8 GB 硬盘，较慢 | 不离开你的电脑 |
| **OpenRouter** | 有免费模型，每天够写约 2 份 | 该模型的托管方 |
| **DeepSeek**、**OpenAI**、**Anthropic** | 每份几美分 | 该服务 |

支持 macOS 和 Linux（其他系统用 Docker），需要 Python 3.12+。需要代理时设置 `HTTPS_PROXY`；在国内，多数英文信源都要走代理。

| `~/.factpack/data/out/` 里每天一个文件夹 | 是什么 |
|---|---|
| `digest.json` | 结构化的标准简报 |
| `<date>-早报.md` / `<date>-brief.md` | 完整 Markdown 版（中文 / 英文） |
| `discord.txt` | 聊天软件用的短版 |
| `pool.json.gz` | 冻结的当日输入，用于回放 |

<details>
<summary><b>用 Docker Compose（自带 RSSHub）</b></summary>

```bash
cp .env.example .env               # API key、投递凭据
cp -r instance.example instance    # 设置 rsshub.base_url: http://rsshub:1200 和 paths.data_dir: /data
docker compose run --rm factpack daily            # 只生成
docker compose run --rm factpack daily --send     # 生成并投递
```

约 100 个信源需要自建 [RSSHub](https://github.com/DIYgod/RSSHub)，设置 `rsshub.base_url` 之前保持关闭。见 [docs/deployment.md](docs/deployment.md)。

</details>

## 🌐 输出语言

| `output.language` | 状态 | 覆盖范围 |
|---|---|---|
| `zh` 简体中文 | 生产中 | 每天出刊，公开基线就是在这上面测的 |
| `en` 英文 | 已支持 | 和中文在同一天的真实新闻上对比测过（[结果](eval/README.md#general-editions)） |

`factpack init` 会问用哪种。信源可以是任何语言：数字跨语言按数值匹配，所以一句英文也能以一份中文新闻稿为依据。更多语言已列入路线图。

## 🧭 工作原理

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-overview-dark.png">
  <img alt="FactPack 架构：在你的机器或 CI 上，每 5 分钟调用一次的每日运行驱动出刊流水线。流水线抓取 600 多个信源，向兼容 OpenAI 接口的模型 API 发提示词并取回 JSON，每份草稿都交给核验（数字、人名、引语），由核验决定哪些内容发到聊天、Markdown 和 RSS。每天的冻结输入和投递记录保存在本地，可以重跑。你的 agent 可以运行 factpack check，用的是同一套核验代码。" src="docs/assets/arch-overview-light.png" width="100%">
</picture>

在一期早报里，模型和代码轮流干活：

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-edition-dark.png">
  <img alt="一期早报分成两条泳道。代码收集当天的信源并冻结输入；模型对聚类做初筛、选出版面；代码执行配额和去重；模型根据全文写卡片；代码的核验删掉信源里找不到的数字、人名或引语，然后发布。每天的输入都冻结保存，改动可以在上面重跑。" src="docs/assets/arch-edition-light.png" width="100%">
</picture>

模型负责挑选和写作，能不能发由代码决定：总编模型给出版面之后，配额、多样性和去重再由代码执行一遍；模型写的所有内容都要过核验。细节见 [docs/architecture.md](docs/architecture.md)。

## 📬 每天自动运行

- **投递**到 Discord（webhook）、Telegram、飞书、企业微信、钉钉，或经 OpenClaw 发到 Discord/WhatsApp：`factpack daily --send`。可以重复执行，不会重复发送。
- **存档**到一个 git 仓库，附 RSS、实体和信源索引、周报和月报；Obsidian 库可选。
- **自我维护**：`factpack evolve` 停用失效的源，把新发现的媒体排进待审队列。
- **不用服务器**：fork 仓库、填好 key，GitHub Actions 每天早上替你生成并发送简报（[docs/github-actions.zh-CN.md](docs/github-actions.zh-CN.md)）。
- **部署**：`factpack schedule install`（launchd 或 systemd）、Docker Compose 或 GitHub Actions。重启、休眠或断网错过的运行会自动补上，`factpack doctor` 会检查机器设置（[docs/deployment.md](docs/deployment.md)）。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-daily-run-dark.png">
  <img alt="factpack run 的生命周期：等待（prepare_at 之前）→ 生成 → 待发（等到 send_at）→ 发送（不会重复发）→ 已送达。生成或发送失败时，按原因等 0 到 60 分钟，再重试同一步。过了 give_up_at 当天就放弃，在聊天里提醒一次，心跳报失败。重启或断网只是错过了几次调用：下一次调用会从磁盘上的文件接着做。" src="docs/assets/arch-daily-run-light.png" width="100%">
</picture>

你的设置、密钥和早报都在 `~/.factpack` 里，不在这个仓库。想放在别处（比如私有的 git 仓库），把 `FACTPACK_INSTANCE` 指过去。

## 🔬 每次改动都要量化

```bash
uv run factpack replay --date <a-day-you-ran> --out eval/runs/my-idea --label "my idea"   # 同一批新闻，新流水线
uv run factpack eval metrics eval/runs/my-idea                                       # 质量和成本
uv run factpack eval recall eval/runs/my-idea --golden eval/golden                   # 必收召回
uv run factpack eval pairwise-prepare --a eval/runs/main --b eval/runs/my-idea --out eval/runs/ab   # 盲评 A/B
```

`factpack daily` 每跑一天就存一份冻结的输入，所以你可以回放自己跑过的任何一天。仓库里公开的黄金日来自维护者的私有实例，对应的输入没有公开；想测召回，可以用同样的方法标注自己的日子（[eval/README.md](eval/README.md)）。

<div align="right"><a href="#readme-top"><sub>⬆ 回到顶部</sub></a></div>

## 📍 路线图

- [ ] **更多输出语言。** 事实只核一次，再按每种语言用母语成稿（欧盟各语言、日语、韩语……）。
- [ ] **必收清单。** 财报、宏观和监管日历喂给总编，针对评测里漏得最多的几类。
- [ ] **语义聚类与故事线追踪。** 多语言向量加持久的故事图谱；后续报道必须说明新在哪里。
- [ ] **每个事实句都有出处。** 现在 71% 的事实句附有原文原句，目标是全部都有，并由另一家的模型交叉核验。
- [ ] **"大家怎么看"。** 针对任一新闻或问题，统计公开评论里有哪些观点、各有多少人持有，只走官方平台 API。

## ❓ 常见问题

<details>
<summary><b>能用哪些语言写？</b></summary>

简体中文和英文，`factpack init` 会问用哪种。两种语言各有各的 prompt，核验也都测过。更多语言已列入路线图。

</details>

<details>
<summary><b>支持哪些模型？每天要花多少钱？</b></summary>

内置 Gemini、Ollama、OpenRouter、DeepSeek、OpenAI 和 Anthropic，前三种可以免费用；任何兼容 OpenAI 接口的服务也能用。通义千问、Kimi、GLM 这类国内模型也可以：在实例设置里写 `llm.provider: qwen`（名字随意）和各个模型名，再设置 `FACTPACK_QWEN_API_KEY` 与 `FACTPACK_QWEN_BASE_URL`。长的一份约用 22 万输入 token、6 万输出 token，付费服务的小模型只要几美分；短的更少。FactPack 自己的每日早报用的是 DeepSeek，其余服务是对照模拟的接口测的，还没有长期跑过：[测了什么](docs/configuration.md#models)。

</details>

<details>
<summary><b>哪些错误还能漏过核验？</b></summary>

数字、名字和引语有确定性核验；句子或来源说明了一个数字是什么时，这一点也会核对。不含这些内容的说法不检查，因果说反了也查不出来。来源没说清是谁的数字时，换掉公司也可能漏过：这类故意换错的，核验只抓住了 13%。在 0.3.0 之前的基线里，4.9% 的事实句无依据或与自身来源矛盾，错误类型都写在评测报告里。

</details>

<details>
<summary><b>47 天的基线是怎么标注的？</b></summary>

黄金日由 Claude 子代理对照 Techmeme、Wikipedia Current Events、smol AINews 和市场收盘综述盲标，看不到被测简报；逐句判定也由 Claude 子代理完成。都还没有经过人工复核，应视为银标。样本小，报告里给出了置信区间。

</details>

<details>
<summary><b>一定要自建 RSSHub 吗？</b></summary>

不用。808 个信源里有 710 个不需要它。其余的多是中文网站，设置 `rsshub.base_url` 之前保持关闭；`docker compose` 会顺带启动一个。

</details>

<details>
<summary><b>演示为什么用剧本模型？</b></summary>

这样不用 key、两秒跑完、每次结果一样，而且犯的是已知的错，你能亲眼看到每个错误怎么被拦下。里面的媒体、公司、人物和地名全是虚构的。

</details>

<details>
<summary><b>对媒体友好吗？算投资建议吗？</b></summary>

只用一个如实写明项目的 User-Agent，抓正文时遵守 robots.txt，限制每个站点的并发，遵守 `Retry-After`；Google News 链接解码和 SEC 信源默认关闭。也不算投资建议：它只是摘要报道并链接原文。

</details>

## 🤝 参与贡献

欢迎 issue 和 PR，见 [CONTRIBUTING.md](CONTRIBUTING.md)；如果你用编程 Agent 写代码，也请看 [AGENTS.md](AGENTS.md)。改动选稿、prompt、聚类或核验时请附一次评测结果，这样才能看出改动有没有用，并保证 `factpack demo` 仍然是 6/6。

<a href="https://github.com/Horace-Maxwell/factpack/graphs/contributors"><img src="https://contrib.rocks/image?repo=Horace-Maxwell/factpack" alt="贡献者"></a>

## ⭐ Star 趋势

Star 这个仓库，关注多语言支持和之后的错误率报告。

<a href="https://star-history.com/#Horace-Maxwell/factpack&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=Horace-Maxwell/factpack&type=Date&theme=dark">
    <img alt="Star 趋势图" src="https://api.star-history.com/svg?repos=Horace-Maxwell/factpack&type=Date" width="600">
  </picture>
</a>

## 🙏 致谢

FactPack 建立在 [RSSHub](https://github.com/DIYgod/RSSHub)、[trafilatura](https://github.com/adbar/trafilatura)、[feedparser](https://github.com/kurtmckee/feedparser)、[httpx](https://github.com/encode/httpx) 之上，也感谢仍在提供 RSS 的媒体。架构图用 [diagram-design](https://github.com/cathrynlavery/diagram-design) 绘制。

## 📄 许可证

代码：[Apache-2.0](LICENSE)。黄金日标注：[CC BY 4.0](eval/golden/LICENSE.md)。

<div align="right"><a href="#readme-top"><sub>⬆ 回到顶部</sub></a></div>
