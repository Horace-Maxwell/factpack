<a name="readme-top"></a>

[English](README.md) · **简体中文** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md)

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
  <img alt="FactPack：你的个人每日新闻简报助手" src="docs/assets/banner-light.png" width="100%">
</picture>

### 自托管的每日简报助手，发到 Discord、Telegram 和 WhatsApp，每天不到 1 美元。

[![CI](https://img.shields.io/github/actions/workflow/status/Horace-Maxwell/factpack/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI)](https://github.com/Horace-Maxwell/factpack/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-Apache--2.0-2a78d6?style=for-the-badge&logo=apache&logoColor=white)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![uv](https://img.shields.io/badge/built%20with-uv-de5fe9?style=for-the-badge&logo=uv&logoColor=white)](https://github.com/astral-sh/uv)
[![Demo](https://img.shields.io/badge/demo-offline%20%C2%B7%20no%20key-0b0b0b?style=for-the-badge)](#-亲眼看核验怎么拦错)
[![Agent Skill](https://img.shields.io/badge/agent%20skill-Claude%20Code%20%C2%B7%20Codex-cc785c?style=for-the-badge&logo=anthropic&logoColor=white)](#-在-ai-agent-里使用)
[![Sources](https://img.shields.io/badge/sources-627-eb6834?style=for-the-badge&logo=rss&logoColor=white)](src/factpack/defaults)

[![无依据事实句](https://img.shields.io/badge/unsupported%20facts-4.9%25-e34948?style=flat-square)](eval/BASELINE.md)
[![必收召回](https://img.shields.io/badge/must--cover%20recall-64.7%25-eda100?style=flat-square)](eval/BASELINE.md)
[![核验](https://img.shields.io/badge/guards-numbers%20%C2%B7%20quotes%20%C2%B7%20injection-2a78d6?style=flat-square)](#-亲眼看核验怎么拦错)
[![回放评测](https://img.shields.io/badge/evals-frozen--input%20replay-6250d6?style=flat-square)](#-每次改动都要量化)
[![输出语言](https://img.shields.io/badge/output-%E4%B8%AD%E6%96%87%20%C2%B7%20English%20%28preview%29-1baf7a?style=flat-square)](#-输出语言)

[![DeepSeek](https://img.shields.io/badge/DeepSeek-default-4d6bfe?style=flat-square&logo=deepseek&logoColor=white)](docs/configuration.md#secrets)
[![OpenRouter](https://img.shields.io/badge/OpenRouter-built--in-94a3b8?style=flat-square&logo=openrouter&logoColor=white)](docs/configuration.md#using-another-llm-provider)
[![OpenAI-compatible](https://img.shields.io/badge/any-OpenAI--compatible%20API-555?style=flat-square)](docs/configuration.md#using-another-llm-provider)
[![Discord](https://img.shields.io/badge/Discord-5865f2?style=flat-square&logo=discord&logoColor=white)](docs/configuration.md#delivery)
[![Telegram](https://img.shields.io/badge/Telegram-26a5e4?style=flat-square&logo=telegram&logoColor=white)](docs/configuration.md#delivery)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-25d366?style=flat-square&logo=whatsapp&logoColor=white)](docs/configuration.md#delivery)
[![Markdown](https://img.shields.io/badge/Markdown-000?style=flat-square&logo=markdown&logoColor=white)](#-快速开始)
[![RSS](https://img.shields.io/badge/RSS%20feed-f99b39?style=flat-square&logo=rss&logoColor=white)](#-每天自动运行)
[![Obsidian](https://img.shields.io/badge/Obsidian-7c3aed?style=flat-square&logo=obsidian&logoColor=white)](#-每天自动运行)

**[🚀 快速开始](#-快速开始)** · **[🔍 跑一下演示](#-亲眼看核验怎么拦错)** · [🧪 核验任意文本](#-核验任意文本) · [🤖 Agent Skill](#-在-ai-agent-里使用) · [📊 准确度](#-准确度如何) · [🧭 工作原理](#-工作原理)

</div>

**在 AI Agent 里用**（Claude Code）：

```
/plugin install factpack --marketplace Horace-Maxwell/factpack
```

**Codex、Cursor、Gemini CLI 等支持 [Agent Skills](https://agentskills.io) 的工具：**`npx skills add Horace-Maxwell/factpack -g` · **在本机跑：**`git clone https://github.com/Horace-Maxwell/factpack && cd factpack && uv run factpack demo --lang zh`

---

FactPack 是一条可以自己部署的 Python 流水线：默认读约 408 个信源（目录里有 627 个），每天写一份简短的简报，成本不到 1 美元。模型负责挑选和写作；配额和去重由代码执行，每个数字和每句引语都要对照所引文章核验，模型输出里的链接和标记一律去掉。每天的输入都冻结保存，任何改动都能在同一批新闻上回放、打分，错误率也公开。这套核验还能单独用：`factpack check` 可以拿任何 AI 写的文本去对照它的来源。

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

<table>
  <tr>
    <td width="50%" align="center"><img src="docs/assets/shot-chat-zh.png" alt="发到聊天频道里的早报：标题行、今日一句话、一分钟版四条新闻，然后是 AI 版块，每条都附来源链接。"><br><sub><b>发到你的聊天软件</b>，每天早上一份</sub></td>
    <td width="50%" align="center"><img src="docs/assets/shot-edition-zh.png" alt="完整 Markdown 版：一分钟版，然后是一张张卡片，含原话引语、正文、为什么重要、接下来，以及互相印证的来源。"><br><sub><b>完整版</b>，每张卡片都附来源</sub></td>
  </tr>
</table>

<p align="center"><sub>聊天短版和完整 Markdown 版，都由演示用虚构新闻生成。</sub></p>

<details>
<summary><b>更多截图</b>（删句提示，以及英文版）</summary>
<br>
<p align="center"><img src="docs/assets/shot-edition-finance-zh.png" width="70%" alt="完整版的金融版块：一条被核验换掉的标题（'瓦尔多利亚央行维持利率 3.25% 不变'），以及一张 Arden Motors 卡片，页脚注明有一句因数字在来源中找不到而被删去。"></p>
<p align="center"><sub>核验删掉句子时，卡片页脚会注明：这里删的是一个在所有来源里都找不到的利润数字。</sub></p>
<table>
  <tr>
    <td width="50%" align="center"><img src="docs/assets/shot-chat.png" alt="同一份早报的英文版，发到聊天频道。"></td>
    <td width="50%" align="center"><img src="docs/assets/shot-edition.png" alt="英文版的完整 Markdown 简报。"></td>
  </tr>
</table>
<p align="center"><sub>同一个演示加上 <code>--lang en</code> 的结果：英文输出目前还是预览版。</sub></p>
</details>

## 💡 能用它做什么

- **每天早上收一份能核对的简报。** `factpack daily --send` 把一份简短的简报发到 Discord、Telegram 或 WhatsApp。每条新闻都链接到来源，每个数字都能在来源里找到。
- **发 AI 摘要之前先核一遍。** `factpack check draft.md -s <article-url>` 会标出数字或引语在来源里找不到的句子。
- **给你的 Agent 加一道核验。** FactPack 的 Skill 会教 Claude Code、Codex 等 Agent 在回答前先跑核验，把标出的问题改掉。
- **量化一次 prompt 或模型的改动。** 用改过的流水线回放任意一天的冻结输入，再给召回、逐句核查和盲评 A/B 打分。

## ⚡ 为什么用 FactPack

多数 AI 新闻简报把错误藏在流畅的文字后面。FactPack 让确定性代码决定能发什么，公开 47 天的错误率，并冻结每天的输入，让每次改动都能量化。

| | 常见的 AI 新闻摘要 | FactPack |
|---|---|---|
| **信源** | 寥寥几个订阅源 | 目录里 627 个；失效的源自动停用，新媒体自动提名 |
| **选稿** | 一个 prompt | 模型初筛 → 模型总编 → 配额、多样性、去重由代码强制执行 |
| **编造数字** | 看不出来 | 句中数字在所引文章里找不到，这句就删掉，简报里注明删了几句 |
| **提示注入** | 网页说什么就听什么 | 原文只作为数据传给模型；模型输出会去掉 @提及、链接和标记 |
| **重复** | 常见 | 跨天去重，后续报道单独标注 |
| **质量** | "相信我们" | [公开评测](eval/BASELINE.md)，漏报照登；每天的输入都冻结保存 |

## ✨ 功能

<table>
  <tr>
    <td width="33%" valign="top"><h3>🛡️ 确定性核验</h3>数字按数值比对，引语必须能在来源里找到，再去掉标记防提示注入。</td>
    <td width="33%" valign="top"><h3>✂️ 代码把关编辑</h3>模型负责挑选和写作；配额、去重和多样性由确定性代码在发布前执行。</td>
    <td width="33%" valign="top"><h3>🧪 核验任意文本</h3>同一套核验，做成了命令行工具和 Python 函数，支持 JSON 输出和退出码，方便 Agent 和 CI 调用。</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>🤖 Agent Skill</h3>一个 Skill 文件，Claude Code、Codex 和 50 多个支持 Agent Skills 的工具都能用：核验、演示、出简报。</td>
    <td width="33%" valign="top"><h3>⏪ 冻结输入回放</h3>每天的输入都冻结，改动可以回放，并用召回、逐句核查和盲评 A/B 打分。</td>
    <td width="33%" valign="top"><h3>📡 627 个信源</h3>开箱即用约 408 个，自建 RSSHub 后约 485 个，而且会自我维护。</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>📬 多渠道投递</h3>Discord、Telegram、WhatsApp、Markdown、RSS 和 git 存档；可以重复执行，不会重复发送。</td>
    <td width="33%" valign="top"><h3>🌐 两种输出语言</h3>生产环境用简体中文，英文是预览版；信源可以是任何语言。</td>
    <td width="33%" valign="top"><h3>▶️ 2 秒离线演示</h3>不用 API key：<code>uv run factpack demo</code> 用 12 篇虚构文章验证全部 6 道核验。</td>
  </tr>
</table>

<div align="right"><a href="#readme-top"><sub>⬆ 回到顶部</sub></a></div>

## 🔍 亲眼看核验怎么拦错

演示用十二篇虚构文章跑真实的流水线，离线，不用 API key。模型换成了一个"剧本模型"，它会犯真实模型常犯的错；它后面的每一步都是生产代码，演示最后还会检查写出来的简报，确认每个错误都被拦下了。

```bash
git clone https://github.com/Horace-Maxwell/factpack && cd factpack
uv run factpack demo --lang zh   # 约 2 秒，完整的中文简报写到 data/demo/
uv run factpack demo             # 同上，输出英文
```

<p align="center">
  <img src="docs/assets/demo.svg" width="760" alt="终端运行 factpack demo：12 篇虚构文章聚成 9 条新闻；编造的数字、错误的标题、篡改的引语和提示注入都被拦下；数值相等的写法（$1.2bn = $1.2 billion）被保留；6 道核验全部守住。">
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/guards-zh-dark.png">
  <img alt="核验前后对比：无依据的'净利润增长 48%'被删；声称降息 50 个基点的标题换成有依据的'维持利率 3.25% 不变'；编造的引语被删；新闻稿里埋的 @everyone 和链接被清掉；'12 亿美元'与原文的 $1.2 billion 相等，保留。" src="docs/assets/guards-zh-light.png" width="100%">
</picture>

> [!NOTE]
> **核验目前管什么。** 所有写出来的字段里的数字，包括标题、导语、正文、TL;DR 和收尾点评，都必须出现在所引材料里，按数值比较，所以 `12 亿` 能对上 `1.2 billion` 和 `$1.2bn`。引语必须能在原文里找到。模型的输出一律是纯文本：没有 @提及、链接、标记或代码。其他说法还没有逐句核对：因果说反了、把话安到了别的公司头上，这类错误目前拦不住。所以公开的错误率是 4.9%，不是 0。

## 🧪 核验任意文本

核验也能用在不是 FactPack 写的文本上：一段摘要、一份 newsletter 草稿、Agent 给出的回答。把文本和它声称依据的来源一起交给它就行。

```bash
uv run factpack check draft.md -s https://example.com/article -s notes/source.txt
```

```text
✓ Arden Motors grew revenue 34% to $6.1bn last quarter.
✗ Net profit jumped 48%.
    number not in any source: 48
✓ Margin hit 7.5%, and deliveries should reach 210,000.
✗ The CFO said "we are seeing record demand for vans" and "prices will double next year".
    quote not found in the sources: prices will double next year

2 of 4 sentences flagged · 0 with mentions/links/markup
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
report["flagged"]      # 数字或引语没有依据的句子
report["clean_text"]   # 有依据的句子，已清理过
```

抓取来源 URL 的方式和流水线抓文章一样：只用一个如实写明项目的 User-Agent，遵守 robots.txt，只访问公网主机。不含数字或引语的说法不做判断。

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

基线来自 47 天生产数据（简体中文输出）、8 个盲标黄金日和 64 张抽样卡片的逐句核查，测的是本次发布之前的生产引擎；这里更严格的数字核验还没有重新测。完整报告（含置信区间和错误类型）见 [eval/BASELINE.md](eval/BASELINE.md)。

<details>
<summary><b>注意事项</b></summary>

- 黄金日由 Claude 子代理盲标：只看公开资料（Techmeme、Wikipedia Current Events、smol AINews、市场收盘综述），看不到被测简报。逐句判定也由 Claude 子代理完成。两者都还没有经过人工复核，应视为"银标"。
- 核查用的是事后重新抓取的原文，不是写稿时看到的那份。
- 样本小，置信区间宽。

</details>

## 🚀 快速开始

```bash
git clone https://github.com/Horace-Maxwell/factpack && cd factpack
uv sync
export FACTPACK_DEEPSEEK_API_KEY=sk-...   # 也可以用任意 OpenAI 兼容的服务，见 docs/configuration.md
uv run factpack status                    # 查看配置情况：key、信源、RSSHub、投递目标
uv run factpack daily                     # 生成当天简报到 data/out/<date>/，不会发送
```

支持 macOS 和 Linux（其他系统用 Docker），需要 Python 3.12+。跑一次要几分钟，约 22 万输入 token、6 万输出 token，按 DeepSeek 的价格每天远不到 1 美元（几块钱人民币）。需要代理时设置 `HTTPS_PROXY`；在国内，多数英文信源都要走代理。

| `data/out/<date>/` 里的文件 | 是什么 |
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
| `zh` 简体中文 | 生产，默认 | 47 天的每日简报，公开基线就是在这上面测的 |
| `en` 英文 | 预览 | 渲染、核验和演示已支持；还没有在生产数据上测过 |

在实例设置里配置（`output: {language: en}`）。信源可以是任何语言：数字跨语言按数值匹配，所以一句英文也能以一份中文新闻稿为依据。更多语言是路线图第一项。

## 🧭 工作原理

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/pipeline-dark.png">
  <img alt="流水线：收集（627 个信源、新鲜度和跨天去重、冻结当日输入）→ 选稿（聚类、模型初筛、模型总编、代码强制配额）→ 成稿（抓全文、模型写卡片、数字/引语/标记核验、封面和点评）→ 发布（digest.json、聊天投递、Markdown、git 存档、RSS）。评测回路可以把任意一天的冻结输入用改过的流水线重跑并打分。" src="docs/assets/pipeline-light.png" width="100%">
</picture>

模型负责挑选和写作，能不能发由代码决定：总编模型给出版面之后，配额、多样性和去重再由代码执行一遍；模型写的所有内容都要过核验。细节见 [docs/architecture.md](docs/architecture.md)。

## 📬 每天自动运行

- **投递**到 Discord（webhook）、Telegram，或经 OpenClaw 发到 Discord/WhatsApp：`factpack daily --send`。可以重复执行，不会重复发送。
- **存档**到一个 git 仓库，附 RSS、实体和信源索引、周报和月报；Obsidian 库可选。
- **自我维护**：`factpack evolve` 停用失效的源，把新发现的媒体排进待审队列。
- **部署**用 Docker Compose，或者用生产实例在跑的 macOS/launchd 加固方案（[docs/deployment.md](docs/deployment.md)）。

你的设置、投递目标和 evolve 状态放在私有的实例目录里，不在这个仓库：

```bash
cp -r instance.example ~/my-factpack && export FACTPACK_INSTANCE=~/my-factpack
```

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

- [ ] **更多输出语言。** 事实只核一次，再按每种语言用母语成稿（欧盟各语言、日语、韩语……），并在生产数据上测英文。
- [ ] **必收清单。** 财报、宏观和监管日历喂给总编，针对评测里漏得最多的几类。
- [ ] **语义聚类与故事线追踪。** 多语言向量加持久的故事图谱；后续报道必须说明新在哪里。
- [ ] **句级证据。** 每句话都附一段原文原句，由另一家的模型交叉核验。
- [ ] **"大家怎么看"。** 针对任一新闻或问题，统计公开评论里有哪些观点、各有多少人持有，只走官方平台 API。
- [ ] **GitHub Actions 定时部署，以及可搜索的网页存档。**

## ❓ 常见问题

<details>
<summary><b>能输出英文或其他语言吗？</b></summary>

英文可以，目前是预览版：设置 `output.language: en`。渲染、核验和演示都支持英文，但还没有在生产数据上测过。生产默认用简体中文。更多语言是路线图第一项。

</details>

<details>
<summary><b>支持哪些模型？每天要花多少钱？</b></summary>

默认 DeepSeek：flash 模型负责初筛和写卡片，pro 模型当总编。任何支持 JSON 模式的 OpenAI 兼容模型都能换上，内置 OpenRouter 和 OpenAI 的接口地址。通义千问、Kimi、GLM 这类国内模型也可以：在实例设置里写 `llm.provider: qwen`（名字随意）和各个模型名，再设置 `FACTPACK_QWEN_API_KEY` 与 `FACTPACK_QWEN_BASE_URL`。跑一次约 22 万输入 token、6 万输出 token，按 DeepSeek 的价格每天远不到 1 美元。

</details>

<details>
<summary><b>哪些错误还能漏过核验？</b></summary>

数字和引语有确定性核验，其他说法还没有：因果说反了、把话安到了别的公司头上，目前都可能漏过。基线里 4.9% 的事实句无依据或与自身来源矛盾，错误类型都写在评测报告里。

</details>

<details>
<summary><b>47 天的基线是怎么标注的？</b></summary>

黄金日由 Claude 子代理对照 Techmeme、Wikipedia Current Events、smol AINews 和市场收盘综述盲标，看不到被测简报；逐句判定也由 Claude 子代理完成。都还没有经过人工复核，应视为银标。样本小，报告里给出了置信区间。

</details>

<details>
<summary><b>一定要自建 RSSHub 吗？</b></summary>

不用。约 408 个信源开箱即用。另有约 100 个需要 RSSHub，设置 `rsshub.base_url` 之前保持关闭；`docker compose` 会顺带启动一个。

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

FactPack 建立在 [RSSHub](https://github.com/DIYgod/RSSHub)、[trafilatura](https://github.com/adbar/trafilatura)、[feedparser](https://github.com/kurtmckee/feedparser)、[httpx](https://github.com/encode/httpx) 之上，也感谢仍在提供 RSS 的媒体。

## 📄 许可证

代码：[Apache-2.0](LICENSE)。黄金日标注：[CC BY 4.0](eval/golden/LICENSE.md)。

<div align="right"><a href="#readme-top"><sub>⬆ 回到顶部</sub></a></div>
