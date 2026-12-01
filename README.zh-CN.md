<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
  <img alt="FactPack：公开自己错误率的 AI 新闻简报" src="docs/assets/banner-light.png" width="100%">
</picture>

<br>

[![CI](https://github.com/Horace-Maxwell/factpack/actions/workflows/ci.yml/badge.svg)](https://github.com/Horace-Maxwell/factpack/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue.svg)](pyproject.toml)
[![演示：离线、免 key](https://img.shields.io/badge/demo-offline%2C%20no%20API%20key-2a78d6.svg)](#亲眼看核验怎么拦错)
[![无依据事实句: 4.9%](https://img.shields.io/badge/unsupported%20facts-4.9%25-orange.svg)](eval/BASELINE.md)
[![必收召回: 65%](https://img.shields.io/badge/must--cover%20recall-65%25-yellow.svg)](eval/BASELINE.md)

**[跑一下演示](#亲眼看核验怎么拦错)** · [准确度](#准确度如何) · [工作原理](#工作原理) · [快速开始](#快速开始) · [评测基线](eval/BASELINE.md) · [English](README.md)

</div>

**模型负责起草，能不能发由代码决定。**

FactPack 是一条可以自己部署的 Python 流水线：默认读约 408 个信源（目录里有 627 个），每天写一份简短的简报，成本不到 1 美元。模型负责挑选和写作；配额、去重由代码执行，每个数字和每句引语都要对照所引文章核验，模型输出里的链接和标记一律去掉。每天的输入都冻结保存，任何改动都能在同一批新闻上回放、打分，错误率也一起公开。

<p align="center">
  <img src="docs/assets/demo.svg" width="760" alt="终端运行 factpack demo：12 篇虚构文章聚成 9 条新闻；编造的数字、错误的标题、篡改的引语和提示注入都被拦下；跨语言的数字换算被保留；6 道核验全部通过。">
</p>

> **输出语言：** 目前简报用**简体中文**写，信源约八成是英文。任意输出语言是路线图第一项。代码、文档和演示是英文的。

## 为什么做

AI 新闻摘要做起来容易，信起来难：没法核对，昨天的事今天再报一遍，时不时还编出一个数字。FactPack 的默认做法正好反过来。

| | 常见的 AI 新闻摘要 | FactPack |
|---|---|---|
| **信源** | 寥寥几个订阅源 | 目录里 627 个：开箱即用约 408 个，自建 RSSHub 后约 485 个；失效的源自动停用，新媒体自动提名 |
| **选稿** | 一个 prompt | 模型初筛 → 模型总编 → 配额、多样性、去重由代码强制执行 |
| **编造数字** | 看不出来 | 句中数字在所引文章里找不到，这句就删掉，简报里注明删了几句 |
| **提示注入** | 网页说什么就听什么 | 原文只作为数据传给模型；模型写出的所有内容都会去掉 @提及、链接和标记 |
| **重复** | 常见 | 跨天去重，后续报道单独标注 |
| **质量** | "相信我们" | [公开评测](eval/BASELINE.md)，漏报照登；每天的输入都冻结保存，任何改动都能回放 |

## 亲眼看核验怎么拦错

演示用十二篇虚构文章跑真实的流水线，离线，不用 API key。模型换成了一个"剧本模型"，它会犯真实模型常犯的错；它后面的每一步都是生产代码，演示最后还会检查写出来的简报，确认每个错误都被拦下了。

```bash
git clone https://github.com/Horace-Maxwell/factpack && cd factpack
uv run factpack demo        # 约 2 秒，完整简报写到 data/demo/
```

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/guards-dark.png">
  <img alt="核验前后对比：无依据的'净利润增长 48%'被删；声称降息 50 个基点的标题换成有依据的'维持利率 3.25% 不变'；编造的引语被删；新闻稿里埋的 @everyone 和链接被清掉；'12 亿美元'与原文的 $1.2 billion 相等，保留。" src="docs/assets/guards-light.png" width="100%">
</picture>

**核验目前管什么。** 所有字段里的数字，包括标题、导语、正文、TL;DR 和收尾点评，都必须出现在所引材料里，按数值比较，所以 `12 亿` 能对上 `1.2 billion`。引语必须能在原文里找到。模型的输出一律是纯文本：没有 @提及、链接、标记或代码。其他说法还没有逐句核对：因果说反了、把话安到了别的公司头上，这类错误目前拦不住。所以公开的错误率是 4.9%，不是 0。

## 准确度如何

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

基线来自 47 天生产数据、8 个盲标黄金日和 64 张抽样卡片的逐句核查，测的是本次发布之前的生产引擎；这里更严格的数字核验还没有重新测。完整报告（含置信区间和错误类型）见 [eval/BASELINE.md](eval/BASELINE.md)。

<details>
<summary>注意事项</summary>

- 黄金日由 Claude 子代理盲标：只看公开资料（Techmeme、Wikipedia Current Events、smol AINews、市场收盘综述），看不到被测简报。逐句判定也由 Claude 子代理完成。两者都还没有经过人工复核，应视为"银标"。
- 核查用的是事后重新抓取的原文，不是写稿时看到的那份。
- 样本小，置信区间宽。

</details>

## 快速开始

```bash
git clone https://github.com/Horace-Maxwell/factpack && cd factpack
uv sync
export FACTPACK_DEEPSEEK_API_KEY=sk-...   # 任意 OpenAI 兼容的服务都行，见 docs/configuration.md
uv run factpack status                    # 查看配置情况：key、信源、RSSHub、投递目标
uv run factpack daily                     # 生成当天简报到 data/out/<日期>/，不会发送
```

支持 macOS 和 Linux（其他系统用 Docker），需要 Python 3.12+。跑一次几分钟，约 22 万输入 token、6 万输出 token，按 DeepSeek 的价格每天不到 1 美元（几块钱人民币）。需要代理时设置 `HTTPS_PROXY`；在国内，多数英文信源都要走代理。

| `data/out/<日期>/` 里的文件 | 是什么 |
|---|---|
| `digest.json` | 结构化的标准简报 |
| `<日期>-早报.md` | 完整 Markdown 版 |
| `discord.txt` | 聊天软件用的短版 |
| `pool.json.gz` | 冻结的当日输入，用于回放 |

约 100 个信源需要自建 [RSSHub](https://github.com/DIYgod/RSSHub)，设置 `rsshub.base_url` 之前保持关闭；`docker compose` 会顺带启动一个（[docs/deployment.md](docs/deployment.md)）。

## 工作原理

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/pipeline-dark.png">
  <img alt="流水线：收集（627 个信源、新鲜度和跨天去重、冻结当日输入）→ 选稿（聚类、模型初筛、模型总编、代码强制配额）→ 成稿（抓全文、模型写卡片、数字/引语/标记核验、封面和点评）→ 发布（digest.json、聊天投递、Markdown、git 存档、RSS）。评测回路可以把任意一天的冻结输入用改过的流水线重跑并打分。" src="docs/assets/pipeline-light.png" width="100%">
</picture>

模型负责挑选和写作，能不能发由代码决定：总编模型给出版面之后，配额、多样性和去重再由代码执行一遍；模型写出的每个字都要过核验。细节见 [docs/architecture.md](docs/architecture.md)。

## 每天自动运行

- **投递**到 Discord（webhook）、Telegram，或经 OpenClaw 发到 Discord/WhatsApp：`factpack daily --send`。可以重复执行，不会重复发送。
- **存档**到一个 git 仓库，附 RSS、实体和信源索引、周报和月报；Obsidian 库可选。
- **自我维护**：`factpack evolve` 停用失效的源，把新发现的媒体排进待审队列。
- **部署**用 Docker Compose，或者用生产实例在跑的 macOS/launchd 方案（[docs/deployment.md](docs/deployment.md)）。

你的设置、投递目标和 evolve 状态放在私有的实例目录里，不在这个仓库：

```bash
cp -r instance.example ~/my-factpack && export FACTPACK_INSTANCE=~/my-factpack
```

## 每次改动都要量化

```bash
uv run factpack replay --date <你跑过的某天> --out eval/runs/my-idea --label "my idea"   # 同一批新闻、新流水线
uv run factpack eval metrics eval/runs/my-idea                                     # 质量和成本
uv run factpack eval recall eval/runs/my-idea --golden eval/golden                 # 必收召回
uv run factpack eval pairwise-prepare --a eval/runs/main --b eval/runs/my-idea --out eval/runs/ab   # 盲评 A/B
```

`factpack daily` 每跑一天就存一份冻结的输入，所以你可以回放自己的任何一天。仓库里公开的黄金日来自维护者的私有实例，对应的输入没有公开；想测召回，可以用同样的方法标注自己的日子（[eval/README.md](eval/README.md)）。

## 常见问题

**用哪些模型？** 默认 DeepSeek：flash 模型负责初筛和写卡片，pro 模型当总编。任何支持 JSON 模式的 OpenAI 兼容模型都能换上，内置 OpenRouter 和 OpenAI 的接口地址。

**能用通义千问、Kimi、GLM 这类国内模型吗？** 能，只要接口兼容 OpenAI 并支持 JSON 模式。在实例设置里写 `llm.provider: qwen`（名字随意）和各个模型名，再设置 `FACTPACK_QWEN_API_KEY` 与 `FACTPACK_QWEN_BASE_URL`，见 [docs/configuration.md](docs/configuration.md)。

**会不会编造？** 会。基线里 4.9% 的事实句无依据或与自身来源矛盾。数字和引语有确定性核验，其他说法还没有。错误类型都写在评测报告里。

**演示为什么用剧本模型？** 这样不用 key、两秒跑完、每次结果一样，而且犯的是已知的错，你能亲眼看到每个错误怎么被拦下。里面的媒体、公司、人物和地名全是虚构的。

**对媒体友好吗？** 只用一个如实写明项目的 User-Agent，抓正文时遵守 robots.txt，限制每个站点的并发，遵守 `Retry-After`。Google News 链接解码和 SEC 信源默认关闭。

**算投资建议吗？** 不算。它只是摘要报道并链接原文。

## 路线图

- [ ] **任意输出语言。** 事实只核一次，再按每种语言用母语成稿（英语、欧盟各语言、日语、韩语……）。
- [ ] **必收清单。** 财报、宏观和监管日历喂给总编，针对评测里漏得最多的几类。
- [ ] **语义聚类与故事线追踪。** 多语言向量加持久的故事图谱；后续报道必须说明新在哪里。
- [ ] **句级证据。** 每句话附原文片段，由另一家模型交叉核验。
- [ ] **"大家怎么看"。** 针对任一新闻或问题，统计公开评论里有哪些观点、各有多少人持有，只走官方平台 API。
- [ ] **GitHub Actions 定时部署，以及可搜索的网页存档。**

## 参与贡献

欢迎 issue 和 PR，见 [CONTRIBUTING.md](CONTRIBUTING.md)。改动选稿、prompt、聚类或核验时请附一次评测结果，并保证 `factpack demo` 仍然是 6/6。

## 致谢

FactPack 建立在 [RSSHub](https://github.com/DIYgod/RSSHub)、[trafilatura](https://github.com/adbar/trafilatura)、[feedparser](https://github.com/kurtmckee/feedparser)、[httpx](https://github.com/encode/httpx) 之上，也感谢仍在提供 RSS 的媒体。

## 许可证

代码：[Apache-2.0](LICENSE)。黄金日标注：[CC BY 4.0](eval/golden/LICENSE.md)。
