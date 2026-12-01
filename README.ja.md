<a name="readme-top"></a>

[English](README.md) · [简体中文](README.zh-CN.md) · **日本語** · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md)

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
  <img alt="FactPack：あなた専用の毎日のニュースブリーフィングエージェント" src="docs/assets/banner-light.png" width="100%">
</picture>

### Discord、Telegram、WhatsApp に届けるセルフホスト型のブリーフィングエージェント。1 日 1 ドル未満。

[![CI](https://img.shields.io/github/actions/workflow/status/Horace-Maxwell/factpack/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI)](https://github.com/Horace-Maxwell/factpack/actions/workflows/ci.yml)
[![ライセンス](https://img.shields.io/badge/license-Apache--2.0-2a78d6?style=for-the-badge&logo=apache&logoColor=white)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![uv](https://img.shields.io/badge/built%20with-uv-de5fe9?style=for-the-badge&logo=uv&logoColor=white)](https://github.com/astral-sh/uv)
[![デモ](https://img.shields.io/badge/demo-offline%20%C2%B7%20no%20key-0b0b0b?style=for-the-badge)](#-ガードの動きを見る)
[![エージェントスキル](https://img.shields.io/badge/agent%20skill-Claude%20Code%20%C2%B7%20Codex-cc785c?style=for-the-badge&logo=anthropic&logoColor=white)](#-ai-エージェントから使う)
[![ソース](https://img.shields.io/badge/sources-627-eb6834?style=for-the-badge&logo=rss&logoColor=white)](src/factpack/defaults)

[![根拠のない事実文](https://img.shields.io/badge/unsupported%20facts-4.9%25-e34948?style=flat-square)](eval/BASELINE.en.md)
[![必須イベントの再現率](https://img.shields.io/badge/must--cover%20recall-64.7%25-eda100?style=flat-square)](eval/BASELINE.en.md)
[![ガード](https://img.shields.io/badge/guards-numbers%20%C2%B7%20quotes%20%C2%B7%20injection-2a78d6?style=flat-square)](#-ガードの動きを見る)
[![リプレイ](https://img.shields.io/badge/evals-frozen--input%20replay-6250d6?style=flat-square)](#-変更ごとに計測する)
[![出力](https://img.shields.io/badge/output-%E4%B8%AD%E6%96%87%20%C2%B7%20English%20%28preview%29-1baf7a?style=flat-square)](#-出力言語)

[![DeepSeek](https://img.shields.io/badge/DeepSeek-default-4d6bfe?style=flat-square&logo=deepseek&logoColor=white)](docs/configuration.md#secrets)
[![OpenRouter](https://img.shields.io/badge/OpenRouter-built--in-94a3b8?style=flat-square&logo=openrouter&logoColor=white)](docs/configuration.md#using-another-llm-provider)
[![OpenAI 互換](https://img.shields.io/badge/any-OpenAI--compatible%20API-555?style=flat-square)](docs/configuration.md#using-another-llm-provider)
[![Discord](https://img.shields.io/badge/Discord-5865f2?style=flat-square&logo=discord&logoColor=white)](docs/configuration.md#delivery)
[![Telegram](https://img.shields.io/badge/Telegram-26a5e4?style=flat-square&logo=telegram&logoColor=white)](docs/configuration.md#delivery)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-25d366?style=flat-square&logo=whatsapp&logoColor=white)](docs/configuration.md#delivery)
[![Markdown](https://img.shields.io/badge/Markdown-000?style=flat-square&logo=markdown&logoColor=white)](#-クイックスタート)
[![RSS](https://img.shields.io/badge/RSS%20feed-f99b39?style=flat-square&logo=rss&logoColor=white)](#-毎日運用する)
[![Obsidian](https://img.shields.io/badge/Obsidian-7c3aed?style=flat-square&logo=obsidian&logoColor=white)](#-毎日運用する)

**[🚀 クイックスタート](#-クイックスタート)** · **[🔍 デモを試す](#-ガードの動きを見る)** · [🧪 任意のテキストを検証](#-任意のテキストを検証する) · [🤖 エージェントスキル](#-ai-エージェントから使う) · [📊 精度](#-精度はどのくらいか) · [🧭 仕組み](#-仕組み)

</div>

**AI エージェントから使う**（Claude Code）：

```
/plugin install factpack --marketplace Horace-Maxwell/factpack
```

**Codex、Cursor、Gemini CLI などの [Agent Skills](https://agentskills.io) 対応ホスト：** `npx skills add Horace-Maxwell/factpack -g` · **ローカルで動かす：** `git clone https://github.com/Horace-Maxwell/factpack && cd factpack && uv run factpack demo`

---

FactPack はセルフホスト型の Python パイプラインです。デフォルトで約 408 のソース（カタログ登録数は 627）を読み込み、毎日 1 本の短いブリーフを 1 日 US$1 未満で作成します。モデルが記事を選んで書き、コードはクォータと重複排除を強制し、すべての数値と引用を引用元の記事と照合し、モデル出力からリンクとマークアップを取り除きます。毎日の入力を凍結しているので、どんな変更も同じニュースでリプレイして採点でき、誤り率も公開しています。同じガードは単体のツールとしても使えます。`factpack check` は、AI が書いた任意のテキストをそのソースと照合して検証します。

<details>
<summary><kbd>目次</kbd></summary>

- [📸 スクリーンショット](#-スクリーンショット)
- [💡 できること](#-できること)
- [⚡ なぜ FactPack か](#-なぜ-factpack-か)
- [✨ 機能](#-機能)
- [🔍 ガードの動きを見る](#-ガードの動きを見る)
- [🧪 任意のテキストを検証する](#-任意のテキストを検証する)
- [🤖 AI エージェントから使う](#-ai-エージェントから使う)
- [📊 精度はどのくらいか](#-精度はどのくらいか)
- [🚀 クイックスタート](#-クイックスタート)
- [🌐 出力言語](#-出力言語)
- [🧭 仕組み](#-仕組み)
- [📬 毎日運用する](#-毎日運用する)
- [🔬 変更ごとに計測する](#-変更ごとに計測する)
- [📍 ロードマップ](#-ロードマップ)
- [❓ よくある質問](#-よくある質問)
- [🤝 コントリビュート](#-コントリビュート)

</details>

## 📸 スクリーンショット

<table>
  <tr>
    <td width="50%" align="center"><img src="docs/assets/shot-chat.png" alt="チャットチャンネルに届いた朝のブリーフ：冒頭の一行、4 本のトピックからなる 1 分版、続いて AI セクション。各トピックにソースへのリンクが付いている。"><br><sub>毎朝 <b>チャットに届く</b></sub></td>
    <td width="50%" align="center"><img src="docs/assets/shot-edition.png" alt="Markdown の完全版：1 分版のあとにカードが続き、各カードに逐語引用、本文、なぜ重要か、今後の展開、裏付けとなるソースが載っている。"><br><sub><b>完全版</b>：すべてのカードにソース付き</sub></td>
  </tr>
</table>

<p align="center"><sub>チャット版のブリーフと Markdown の完全版。デモが架空のニュースから生成したものです。</sub></p>

<details>
<summary><b>その他のスクリーンショット</b>（文を削除したことを示す注記と、中国語版）</summary>
<br>
<p align="center"><img src="docs/assets/shot-edition-finance.png" width="70%" alt="マーケットセクション：ガードが 'Bank of Valdoria holds its rate at 3.25%' に差し替えた見出しと、どのソースにもない数値を含む 1 文を削除したことをフッターに記した Arden Motors のカード。"></p>
<p align="center"><sub>ガードが文を削除すると、カードのフッターにその旨が表示されます。この例では、どのソースにも出てこない利益の数値です。</sub></p>
<table>
  <tr>
    <td width="50%" align="center"><img src="docs/assets/shot-chat-zh.png" alt="同じブリーフを簡体字中国語でチャットチャンネルに配信したもの。"></td>
    <td width="50%" align="center"><img src="docs/assets/shot-edition-zh.png" alt="簡体字中国語の Markdown 完全版。"></td>
  </tr>
</table>
<p align="center"><sub>同じデモを <code>--lang zh</code> で実行したもの。本番インスタンスは簡体字中国語で運用しています。</sub></p>
</details>

## 💡 できること

- **検証できる朝のブリーフを受け取る。** `factpack daily --send` で、短いブリーフを 1 本 Discord、Telegram、WhatsApp に投稿します。各トピックにはソースへのリンクがあり、数値はすべてそのソースに載っています。
- **AI の要約を投稿前にチェックする。** `factpack check draft.md -s <article-url>` は、数値や引用がソースにない文を 1 文ずつ指摘します。
- **エージェントにファクトチェックの手順を組み込む。** FactPack スキルは、Claude Code や Codex などのエージェントに、回答する前にチェックを実行し、指摘された箇所を直すよう教えます。
- **プロンプトやモデルの変更を計測する。** 凍結した任意の日を変更後のパイプラインでリプレイし、再現率、文単位の監査、ブラインド A/B で採点します。

## ⚡ なぜ FactPack か

多くの AI ニュースブリーフは、流暢な文章の陰に誤りを隠しています。FactPack は何を配信するかを決定論的なコードに委ね、47 日間の誤り率を公開し、毎日の入力を凍結して、あらゆる変更を計測できるようにしています。

| | 一般的な AI ダイジェスト | FactPack |
|---|---|---|
| **ソース** | 少数のフィード | 627 をカタログ化。停止したフィードは自動で無効化し、新しい発行元を自動で提案 |
| **選定** | プロンプト 1 つ | LLM トリアージ → LLM 編集長 → クォータ・多様性・重複排除をコードで強制 |
| **捏造された数値** | 見えない | 数値が引用元の記事にない文は削除し、削除した件数を号に明記 |
| **プロンプトインジェクション** | ページに書かれた指示のまま | 記事本文はデータとして渡し、モデル出力からメンション・リンク・マークアップを除去 |
| **重複** | 多い | 日をまたいだ重複排除と、続報であることを示す明示的なラベル |
| **品質** | 「信じてください」 | 見逃しも載せた[公開評価](eval/BASELINE.en.md)と、毎日の凍結入力 |

## ✨ 機能

<table>
  <tr>
    <td width="33%" valign="top"><h3>🛡️ 決定論的な事実ガード</h3>数値は値で照合し、引用はソースまでたどり、プロンプトインジェクション対策としてマークアップを除去します。</td>
    <td width="33%" valign="top"><h3>✂️ コードで強制する編集</h3>選定と執筆はモデルが担い、公開前に決定論的なコードがクォータ、重複排除、多様性を強制します。</td>
    <td width="33%" valign="top"><h3>🧪 任意のテキストを検証</h3>同じガードを CLI と Python 関数として提供します。エージェントや CI 向けに JSON 出力と終了コードを備えています。</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>🤖 エージェントスキル</h3>Claude Code、Codex をはじめ 50 以上の Agent Skills ホストで使えるスキルファイル 1 つで、チェック、デモ、ブリーフ作成に対応します。</td>
    <td width="33%" valign="top"><h3>⏪ 凍結入力のリプレイ</h3>毎日の入力を凍結するので、変更をリプレイして再現率、文単位の監査、ブラインド A/B で採点できます。</td>
    <td width="33%" valign="top"><h3>📡 627 ソースのカタログ</h3>デフォルトで約 408 ソースが有効で、セルフホストの RSSHub を使えば約 485 に増えます。カタログは自動でメンテナンスされます。</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>📬 マルチチャンネル配信</h3>Discord、Telegram、WhatsApp、Markdown、RSS フィード、git アーカイブに対応。冪等なので二重に送信することはありません。</td>
    <td width="33%" valign="top"><h3>🌐 2 つの出力言語</h3>簡体字中国語は本番、英語はプレビューです。ソースの言語は問いません。</td>
    <td width="33%" valign="top"><h3>▶️ 2 秒で終わるオフラインデモ</h3>API キーは不要です。<code>uv run factpack demo</code> で、架空の記事 12 本を使って 6 つのガードすべてを検証します。</td>
  </tr>
</table>

<div align="right"><a href="#readme-top"><sub>⬆ トップに戻る</sub></a></div>

## 🔍 ガードの動きを見る

デモは、架空の記事 12 本を使って本物のパイプラインをオフラインで実行します。API キーは不要です。LLM の代わりにスクリプト化されたモデルが動き、実際のモデルが犯すのと同じ誤りを犯します。そこから先はすべて本番と同じコードで、デモは書き上がった号を検査し、それぞれの誤りが捕捉されたことを確認します。

```bash
git clone https://github.com/Horace-Maxwell/factpack && cd factpack
uv run factpack demo             # 約 2 秒。data/demo/ に完全なブリーフを書き出す
uv run factpack demo --lang zh   # 同じ内容を簡体字中国語で
```

<p align="center">
  <img src="docs/assets/demo.svg" width="760" alt="factpack demo を実行しているターミナル：架空の記事 12 本が 9 本のトピックになる。捏造された数値、誤った見出し、誤引用、プロンプトインジェクションが捕捉され、値が一致するもの（$1.2bn = $1.2 billion）は残される。ガード 6 つのうち 6 つすべてが機能。">
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/guards-dark.png">
  <img alt="ガード適用の前後：根拠のない「利益 48%」という主張は削除。50 bp の利下げをうたう見出しは、裏付けのある 'holds its rate at 3.25%' に差し替え。捏造された引用は削除。プレスリリースに仕込まれた @everyone メンションとリンクは除去。'$1.2bn' はソースの $1.2 billion と等しいため残す。" src="docs/assets/guards-light.png" width="100%">
</picture>

> [!NOTE]
> **現在ガードが対象とする範囲。** 書かれたすべてのフィールド（見出し、リード、本文、TL;DR、締めのコメント）の数値は、引用元の資料に存在しなければなりません。比較は値で行うので、`$1.2bn` は `1.2 billion` や `12 亿` と一致します。引用はソースまでたどれなければなりません。モデル出力はプレーンテキストで、メンション、リンク、マークアップ、コードは含みません。それ以外の主張は、まだ 1 文ずつは検証していません。因果関係が逆になった記述や、誤った企業に結びつけた記述は、今もすり抜けます。公開している誤り率が 0 ではなく 4.9% なのはそのためです。

## 🧪 任意のテキストを検証する

ガードは、FactPack が書いていないテキストにも使えます。要約、ニュースレターの下書き、エージェントの回答などです。テキストと、それが要約しているとされるソースを渡してください。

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
<summary><b>エージェントと CI 向けの JSON · Python</b></summary>

`--json` を付けると、機械可読なレポートを出力します。終了コードは、すべての文が通れば `0`、1 文でも指摘されれば `3`、入力が不正なら `1` です。CI やエージェントはこれを見て処理を分岐できます。

```bash
uv run factpack check draft.md -s https://example.com/article --json
```

```python
from factpack.check import check_text

report = check_text(draft, [source_text])
report["flagged"]      # 根拠のない数値や引用を含む文
report["clean_text"]   # 裏付けのある文だけを集めてサニタイズしたもの
```

ソースの URL は、パイプラインが記事を取得するのと同じ方法で取得します。User-Agent は偽装せず 1 つに固定し、robots.txt を守り、公開ホストにのみアクセスします。数値も引用も含まない主張は判定しません。

</details>

## 🤖 AI エージェントから使う

FactPack には [Agent Skill](skills/factpack/SKILL.md) が付属しています。このスキルはエージェントに、下書きを保存し、ソースに対して `factpack check` を実行し、指摘された文を修正または削除し、チェックが通るまで繰り返す手順を教えます。デモの実行やブリーフの作成もできます。

| エージェント | インストール |
|---|---|
| Claude Code | `/plugin install factpack --marketplace Horace-Maxwell/factpack` |
| Codex、Cursor、Gemini CLI、Copilot などの Agent Skills ホスト | `npx skills add Horace-Maxwell/factpack -g` |
| シェルコマンドを実行できるもの全般 | `uvx --from git+https://github.com/Horace-Maxwell/factpack factpack check …` |

あとは普通の言葉で頼むだけです： *「投稿する前に、この要約をこの 3 つのリンクと照合して」*

<div align="right"><a href="#readme-top"><sub>⬆ トップに戻る</sub></a></div>

## 📊 精度はどのくらいか

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/scoreboard-dark.png">
  <img alt="公開ベースライン：必須イベントの再現率 64.7%（目標 85%）、根拠のない事実文 4.9%（目標 2%）、単一ソースのトピック 53%（目標 35%）、ラベルのない重複 1 日 0.6 件（目標 0）、期限内に発行できた号 47 号中 44 号（目標 47 号中 47 号）。" src="docs/assets/scoreboard-light.png" width="100%">
</picture>

| 指標 | ベースライン | 目標 |
|---|---|---|
| 必須イベントを当日中に報じた割合 | 64.7%（51 件） | ≥ 85% |
| 引用元のソースで裏付けられない事実文 | 4.9%（185 文） | ≤ 2% |
| 単一ソースのみに基づくトピック | 53% | ≤ 35% |
| ラベルのない日をまたいだ重複 | 0.6 / 日 | 0 |
| 期限内に発行できた号 | 44 / 47 | 47 / 47 |

計測の対象は、本番運用 47 日分（簡体字中国語出力）、ブラインドでラベル付けした正解セット 8 日分、抽出した 64 枚のカードに対する文単位の監査で、いずれもこのリリースより前の本番エンジンによるものです。このリリースで厳しくした数値チェックは、まだ再計測していません。信頼区間と誤りの種類を含む完全なレポート：[eval/BASELINE.en.md](eval/BASELINE.en.md)

<details>
<summary><b>注意点</b></summary>

- 正解セットは、公開されている参照情報（Techmeme、Wikipedia Current Events、smol AINews、市場の終値サマリー）をもとに、Claude のサブエージェントがブリーフを見ずにブラインドでラベル付けしました。文単位の判定も Claude のサブエージェントが行っています。どちらもまだ人によるレビューを受けていないため、「シルバー」ラベルとして扱ってください。
- 判定者が見たのは後から再取得した記事で、書き手が見たテキストそのものではありません。
- サンプルは小さく、信頼区間は広くなっています。

</details>

## 🚀 クイックスタート

```bash
git clone https://github.com/Horace-Maxwell/factpack && cd factpack
uv sync
export FACTPACK_DEEPSEEK_API_KEY=sk-...   # または任意の OpenAI 互換プロバイダー。docs/configuration.md を参照
uv run factpack status                    # 設定内容を確認：キー、ソース、RSSHub、配信先
uv run factpack daily                     # 今日のブリーフを data/out/<date>/ に生成（送信はしない）
```

macOS と Linux（Docker ならどこでも）で、Python 3.12+ があれば動きます。1 回の実行は数分で、入力約 220k トークン、出力約 60k トークンを使います。DeepSeek の料金なら 1 日 US$1 を大きく下回ります。プロキシ環境では `HTTPS_PROXY` を設定してください。

| `data/out/<date>/` の出力 | 内容 |
|---|---|
| `digest.json` | 正となる構造化データ版 |
| `<date>-早报.md` / `<date>-brief.md` | Markdown の完全版（中国語 / 英語） |
| `discord.txt` | チャット向けの短縮版 |
| `pool.json.gz` | リプレイ用の凍結入力 |

<details>
<summary><b>Docker Compose で動かす（RSSHub 同梱）</b></summary>

```bash
cp .env.example .env               # API キー、配信用の認証情報
cp -r instance.example instance    # rsshub.base_url: http://rsshub:1200 と paths.data_dir: /data を設定
docker compose run --rm factpack daily            # 生成のみ
docker compose run --rm factpack daily --send     # 生成して配信
```

約 100 のソースはセルフホストの [RSSHub](https://github.com/DIYgod/RSSHub) が必要で、`rsshub.base_url` を設定するまでは無効のままです。詳しくは [docs/deployment.md](docs/deployment.md) を参照してください。

</details>

## 🌐 出力言語

| `output.language` | ステータス | 対象範囲 |
|---|---|---|
| `zh` 簡体字中国語 | 本番、デフォルト | 47 日分の日刊号、公開ベースライン |
| `en` 英語 | プレビュー | レンダラー、ガード、デモ。本番運用日ではまだ計測していない |

インスタンスの設定で指定します（`output: {language: en}`）。ソースの言語は問いません。数値は言語をまたいで値で照合されるので、英語の文を中国語のプレスリリースで裏付けることもできます。対応言語の追加はロードマップの項目 #1 です。

## 🧭 仕組み

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/pipeline-dark.png">
  <img alt="パイプライン：収集（627 ソース、鮮度チェックと日をまたいだ重複排除、毎日の凍結プール）→ 選定（クラスタリング、LLM トリアージ、LLM 編集長、コードで強制するクォータ）→ 執筆（全文取得、LLM カードライター、数値・引用・マークアップのガード、冒頭の一行と締めのコメント）→ 配信（digest.json、チャット配信、Markdown、git アーカイブ、RSS）。評価ループでは、凍結した任意の日を変更後のパイプラインでリプレイして採点する。" src="docs/assets/pipeline-light.png" width="100%">
</picture>

モデルが選んで書き、何を公開してよいかはコードが決めます。クォータ、多様性、重複排除は編集長モデルが回答したあとに適用され、ガードはモデルが書いたものすべてに対して実行されます。詳細：[docs/architecture.md](docs/architecture.md)

## 📬 毎日運用する

- **配信**：Discord（webhook）、Telegram、または OpenClaw 経由で Discord と WhatsApp に送ります。コマンドは `factpack daily --send` です。冪等なので、二重に送信することはありません。
- **アーカイブ**：毎日の号を git リポジトリに保存し、RSS フィード、エンティティとソースの索引、週次・月次レポートも作成します。Obsidian の Vault は任意です。
- **自己メンテナンス**：`factpack evolve` は停止したフィードを無効化し、新たに見つかった発行元をレビュー待ちのキューに入れます。
- **デプロイ**：Docker Compose か、本番インスタンスで使っている堅牢化した macOS/launchd 構成でデプロイできます（[docs/deployment.md](docs/deployment.md)）。

設定、配信先、evolve の状態は、このリポジトリの外にある非公開のインスタンスディレクトリに置きます。

```bash
cp -r instance.example ~/my-factpack && export FACTPACK_INSTANCE=~/my-factpack
```

## 🔬 変更ごとに計測する

```bash
uv run factpack replay --date <a-day-you-ran> --out eval/runs/my-idea --label "my idea"   # 同じニュースを新しいパイプラインで
uv run factpack eval metrics eval/runs/my-idea                                       # 品質とコスト
uv run factpack eval recall eval/runs/my-idea --golden eval/golden                   # 必須イベントの再現率
uv run factpack eval pairwise-prepare --a eval/runs/main --b eval/runs/my-idea --out eval/runs/ab   # ブラインド A/B
```

`factpack daily` は実行した日ごとに凍結プールを保存するので、自分で実行した日をリプレイできます。公開している正解セットの日はメンテナーの非公開インスタンスのもので、そのプールは公開していません。再現率を計測するには、自分の日を同じ方法でラベル付けしてください（[eval/README.en.md](eval/README.en.md)）。

<div align="right"><a href="#readme-top"><sub>⬆ トップに戻る</sub></a></div>

## 📍 ロードマップ

- [ ] **出力言語の追加。** 事実の検証は 1 回だけ行い、ロケールごとにネイティブな文章で書く（EU の全言語、日本語、韓国語など）。あわせて英語を本番運用日で計測する。
- [ ] **必須イベントのチェックリスト。** 決算、マクロ経済、規制関連のカレンダーを編集長に渡し、自分たちの評価で特に大きかった見逃しを減らす。
- [ ] **意味的クラスタリングとトピック追跡。** 多言語の埋め込みと永続的なトピックグラフ。続報では、何が新しいのかを必ず示す。
- [ ] **文単位の根拠。** すべての文に逐語的なソース箇所を添え、別のモデルファミリーで検証する。
- [ ] **「みんなはどう考えている？」** 任意のトピックや質問について、公開コメントに現れる異なる意見と、それぞれを支持する人数を示す。公式のプラットフォーム API だけを使って構築する。
- [ ] **GitHub Actions による定期デプロイと、検索可能な Web アーカイブ。**

## ❓ よくある質問

<details>
<summary><b>FactPack は英語やほかの言語で出力できますか？</b></summary>

英語はプレビューとして対応しています。`output.language: en` を設定してください。レンダラー、ガード、デモは英語に対応していますが、本番運用日での計測はまだです。本番のデフォルトは簡体字中国語です。対応言語の追加はロードマップの項目 #1 です。

</details>

<details>
<summary><b>どのモデルが使えますか？毎日使うとコストはどのくらいですか？</b></summary>

デフォルトは DeepSeek で、トリアージとカードには flash モデル、編集長には pro モデルを使います。JSON モードに対応した OpenAI 互換モデルなら何でも動き、OpenRouter と OpenAI のエンドポイントは組み込み済みです。1 回の実行で入力約 220k トークン、出力約 60k トークンを使い、DeepSeek の料金なら 1 日 US$1 を大きく下回ります。

</details>

<details>
<summary><b>ガードをすり抜ける誤りはありますか？</b></summary>

数値と引用は決定論的に検証しています。それ以外の主張はまだ検証していないため、因果関係が逆になった記述や、誤った企業に結びつけた記述はすり抜けることがあります。ベースラインでは、事実文の 4.9% が引用元のソースで裏付けられないか、ソースと矛盾していました。誤りの種類は評価レポートに載っています。

</details>

<details>
<summary><b>47 日間のベースライン指標は、どうやってラベル付けしましたか？</b></summary>

正解セットは、Techmeme、Wikipedia Current Events、smol AINews、市場の終値サマリーをもとに、Claude のサブエージェントがブリーフを見ずにブラインドでラベル付けしました。文単位の判定も Claude のサブエージェントが行っています。どれもまだ人によるレビューを受けていないので、シルバーラベルとして扱ってください。サンプルは小さく、レポートには信頼区間を載せています。

</details>

<details>
<summary><b>セルフホストの RSSHub は必要ですか？</b></summary>

いいえ。約 408 のソースはそのまま使えます。これとは別に約 100 のソースは RSSHub が必要で、`rsshub.base_url` を設定するまで無効のままです。`docker compose` を使えば RSSHub も一緒に起動します。

</details>

<details>
<summary><b>デモのモデルがスクリプト化されているのはなぜですか？</b></summary>

どこでもキーなしで 2 秒で動き、毎回同じ結果になり、既知の誤りが捕捉される様子を確認できるようにするためです。デモに登場する発行元、企業、人物、地名はすべて架空のものです。

</details>

<details>
<summary><b>発行元に迷惑をかけませんか？投資助言にあたりますか？</b></summary>

User-Agent は偽装せず 1 つに固定し、記事ページでは robots.txt に従い、ホストごとに同時接続数を制限し、`Retry-After` も守ります。Google News のリンクのデコードと SEC のソースはオプトインです。また、投資助言ではありません。報道を要約し、ソースへのリンクを示すだけです。

</details>

## 🤝 コントリビュート

Issue や PR を歓迎します。[CONTRIBUTING.md](CONTRIBUTING.md) を、コーディングエージェントを使う場合は [AGENTS.md](AGENTS.md) もあわせて参照してください。選定、プロンプト、クラスタリング、グラウンディングに関わる変更には、効果があるかどうかを確認できるよう評価の実行結果を添えてください。また、`factpack demo` は引き続き 6/6 を報告する必要があります。

<a href="https://github.com/Horace-Maxwell/factpack/graphs/contributors"><img src="https://contrib.rocks/image?repo=Horace-Maxwell/factpack" alt="コントリビューター"></a>

## ⭐ スター履歴

多言語対応や今後の誤り率レポートを追いかけるには、リポジトリにスターを付けてください。

<a href="https://star-history.com/#Horace-Maxwell/factpack&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=Horace-Maxwell/factpack&type=Date&theme=dark">
    <img alt="スター履歴のグラフ" src="https://api.star-history.com/svg?repos=Horace-Maxwell/factpack&type=Date" width="600">
  </picture>
</a>

## 🙏 謝辞

FactPack は [RSSHub](https://github.com/DIYgod/RSSHub)、[trafilatura](https://github.com/adbar/trafilatura)、[feedparser](https://github.com/kurtmckee/feedparser)、[httpx](https://github.com/encode/httpx)、そして今も RSS を提供している発行元に支えられています。

## 📄 ライセンス

コード：[Apache-2.0](LICENSE)。正解セットのラベル：[CC BY 4.0](eval/golden/LICENSE.md)。

<div align="right"><a href="#readme-top"><sub>⬆ トップに戻る</sub></a></div>
