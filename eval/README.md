# FactPack 评测（eval）

[English](README.en.md)

目的：让每一次改动（换聚类、改 prompt、加信源、换模型）都有可比较的数字，而不是"感觉更好了"。

## 五类指标

| 类别 | 命令 | 需要 | 衡量什么 |
|---|---|---|---|
| 确定性指标 | `factpack eval metrics` | 只要 digest.json | 单一信源占比、跨天重发、同日重复、核验删句、写作规则违例、信源集中度、新鲜度、准点、token 与耗时 |
| 必选召回 | `factpack eval recall` | `eval/golden/*.json` 盲标 | 当天真正重要的事有没有报：must / should 两层，分版块 |
| 逐句核查 | `factpack eval claims-prepare` → 判定 → `claims-score` | 能联网抓来源 | 卡片里的每句话是否被自己引用的来源支持 |
| A/B 盲评 | `factpack eval pairwise-prepare` → 判定 → `pairwise-score` | 两个版本的同日早报 | 整体哪版更好；两种顺序各评一次，抵消位置偏差 |
| 核验层 | `factpack eval guards` | 能联网抓来源 | 核验会从已发出的卡片里删掉多少句；故意改错后能抓住多少 |

"判定"这一步由评审完成：人，或在 Claude Code 会话里用子代理跑（不需要另配 API key）。工具只负责生成自包含的任务文件和打分，
评审写回 `results/`。`eval/runs/` 里有抓来的原文和私有早报内容，已在 `.gitignore` 里，**不要提交**。

## 核验层改错测试

`factpack eval guards <digests> --out <目录>` 在真实早报上测核验层（`src/factpack/grounding.py`），不用模型，也不用评审：

- **已发卡片的删句**：用当天重新抓取的主来源检查每张卡片的每一句。报告列出每一句会被删的句子和原因，读一遍就能分出哪些是真问题、哪些是误删。
- **故意改错**：核验放行的句子，每句只改一处：数字的数值、单位（`%` ↔ 百分点）、币种、伤亡人数、数字所说的指标或涨跌方向、公司（换成来源别处提到的，或来源完全没提的）、引语的结尾、说话人。报告统计改过的句子有多少被拦下。

0.3.0 在 8 天生产数据上的结果（2026-11-26 至 2026-12-03，465 张卡片，其中 326 张抓到了可读的来源原文，共 2,042 句，简体中文输出）：

| 故意改的错 | 句数 | 抓住（0.3.0） | 抓住（0.2.2） |
|---|---|---|---|
| 改了数值 | 583 | 96.0% | 94.7% |
| 改了单位（`%` ↔ 百分点，裸数 ↔ `%`） | 230 | 99.6% | 2.2% |
| 改了币种 | 98 | 84.7% | 0% |
| 改了伤亡/事故数 | 11 | 81.8% | 45.5% |
| 改了指标（营收 ↔ 利润，用户 ↔ 员工…） | 73 | 52.0% | 1.4% |
| 涨跌说反 | 47 | 61.7% | 4.3% |
| 换成来源别处提到的另一家公司 | 37 | 13.5% | 5.4% |
| 换成来源没提的公司 | 802 | 96.9% | 0.6% |
| 改写引语结尾 | 26 | 100% | 0% |
| 改了说话人的名字 | 26 | 100% | 0% |
| **合计** | **1,933** | **92.2%** | **29.6%** |

0.2.2 一列是用上一版核验跑同样的句子得到的（同一批改错句子，用上一版核验在私下的脚本里打分）。对已发出的卡片，0.3.0 会删掉 4.1% 的句子，0.2.2 删 3.1%。只有 0.3.0 才删的有 29 句（1.4%）；反过来有 9 句 0.2.2 删了、0.3.0 保留，都是旧版不认识的等价写法（如 both、区间、英文数字词）。这 29 句逐条看过：约三分之一是模型凭自己的知识加进去的名字（比如"为什么重要"里扯进一家来源根本没提的芯片公司；还有一句把一项已发表的技术安到了错误的实验室头上，这是真错）；约一半是名字或数字，大概率出现在我们复原不了的那部分材料里（订阅源摘要、其他来源的标题、正文 2,500 字之后的内容）；还有一句是伤亡人数，与滚动更新报道今天的版本不一致（卡片写 4 人，原文现为 5 人）。含有可核对内容（数字、名字或引语）的句子，从 31% 升到 66%。

局限：故意改的错是机械的（只改一个词或数字），所以这些比例说明的是每条规则多常起作用，不等于真实模型错误的抓获率；来源是今天重新抓的；来源没说清是谁的数字时，换公司的错误多半拦不住。下一步是用新核验重跑逐句盲审。

## 冻结输入与回放

- `factpack daily` 在确定性过滤之后把当天的输入存成 `data/out/<day>/pool.json.gz`，正文抽取结果存成 `texts.json.gz`。
- `factpack replay --date D --out eval/runs/<变体名>` 在同一份输入上重跑聚类 → triage → 总编 → 正文 → 卡片 → 收尾。
  它不发送、不写 `data/out`、不碰 `seen.sqlite`，生成的 digest 带 `meta.replay`（pool 来源、git 版本、变体名）。
- 过去的日子没有 pool：`factpack pool --date D` 可以从原始抓取缓存重建（只读、不联网），
  但缓存只保留 `fetch.cache_retention_days`（7）天。

## 一次标准的改动评估

```bash
# 0. 基线 = 线上版本在黄金日的输出（存档），或用当前 main 回放
uv run factpack replay --date 2026-11-26 --date 2026-11-29 --out eval/runs/main --label main
# 1. 改动后的版本
uv run factpack replay --date 2026-11-26 --date 2026-11-29 --out eval/runs/variant --label "bge-m3 clustering"
# 2. 确定性指标 + 召回（keyword）
uv run factpack eval metrics eval/runs/variant --history $ARCHIVE/v3/days --out eval/runs/variant/report
uv run factpack eval recall eval/runs/variant --out eval/runs/variant/report
# 3. 召回判定、逐句核查、A/B 盲评：生成任务 → 评审写 results → 打分
uv run factpack eval recall eval/runs/variant --prepare eval/runs/variant/recall-adj
uv run factpack eval claims-prepare eval/runs/variant --days 2026-11-26,2026-11-29 --out eval/runs/variant/claims
uv run factpack eval pairwise-prepare --a eval/runs/main --b eval/runs/variant --out eval/runs/ab-1
```

合并门槛：A/B 中 B 的胜率 ≥ 60%（不含平局），且必选召回、无依据句比例、未标延续重发、单一信源占比都不变差。

## 指标定义（改定义要同时改这里）

- **单一信源占比**：`n_domains == 1` 的卡片 / 全部卡片。
- **跨天重发**：`title_zh` 的中文双字 Jaccard ≥ 0.5，且与前 3 个自然日内的任意卡片相同；按是否标了"延续"分开计数。
- **同日重复对**：同一天内两两 Jaccard ≥ 0.5 的卡片对数。
- **写作规则违例**：长度上限来自 `prompts/card.md`（标题 30、lede 50、正文 120、why 60、context 50、next 40 字；
  中文字记 1，其他字符记 0.5）。另外统计禁用套话、页面残留（URL、"跳到主要内容"等），以及 AI 版块里的"代币""特工"误译。
- **晚到**：`generated_at` 晚于当地 09:00，或不在当天。
- **必选召回**：盲标事件里 D 当天有卡片覆盖的比例；只在 D-1 或 D+1 命中的算"边界命中"，单独报告。
- **无依据句比例**：事实句（标题、正文、背景、接下来）中被判为无依据或矛盾的比例。拿不到来源正文的卡片不计入。
  评审看到的是今天重新抓取的原文，不是写稿时的材料，所以这个数是幻觉率的上界。

## 黄金日

`eval/golden/`：每个文件是一天的盲标（格式见该目录 README）。标注者只看公开资料，不看我们的早报。
`reviewed: false` 表示还没人工复核，算"银标"。
