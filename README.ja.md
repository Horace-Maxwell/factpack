<a name="readme-top"></a>

[English](README.md) · [简体中文](README.zh-CN.md) · **日本語** · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md)

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
  <img alt="FactPack：あなた専用の毎日のニュースブリーフィングエージェント" src="docs/assets/banner-light.png" width="100%">
</picture>

### セルフホスト型。トピックを自分で選び、専用アプリでもチャットでも読めます。無料のモデルで始められます。

[![CI](https://img.shields.io/github/actions/workflow/status/Horace-Maxwell/factpack/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI)](https://github.com/Horace-Maxwell/factpack/actions/workflows/ci.yml)
[![ライセンス](https://img.shields.io/badge/license-Apache--2.0-2a78d6?style=for-the-badge&logo=apache&logoColor=white)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![エージェントスキル](https://img.shields.io/badge/agent%20skill-Claude%20Code%20%C2%B7%20Codex-cc785c?style=for-the-badge&logo=anthropic&logoColor=white)](#-ai-エージェントから使う)

[![デモ](https://img.shields.io/badge/demo-offline%20%C2%B7%20no%20key-0b0b0b?style=flat-square)](#-ガードの動きを見る)
[![Gemini](https://img.shields.io/badge/Gemini-free%20tier-4285f4?style=flat-square&logo=googlegemini&logoColor=white)](docs/configuration.md#models)
[![Ollama](https://img.shields.io/badge/Ollama-on%20your%20computer-0b0b0b?style=flat-square&logo=ollama&logoColor=white)](docs/configuration.md#models)
[![Discord](https://img.shields.io/badge/Discord-5865f2?style=flat-square&logo=discord&logoColor=white)](docs/configuration.md#delivery)
[![Telegram](https://img.shields.io/badge/Telegram-26a5e4?style=flat-square&logo=telegram&logoColor=white)](docs/configuration.md#delivery)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-25d366?style=flat-square&logo=whatsapp&logoColor=white)](docs/configuration.md#delivery)
[![RSS](https://img.shields.io/badge/RSS%20feed-f99b39?style=flat-square&logo=rss&logoColor=white)](#-毎日運用する)

**[🚀 クイックスタート](#-クイックスタート)** · **[🌐 ライブデモ](https://horace-maxwell.github.io/factpack/)** · **[🔍 デモを試す](#-ガードの動きを見る)** · [🧪 任意のテキストを検証](#-任意のテキストを検証する) · [🤖 エージェントスキル](#-ai-エージェントから使う) · [📊 精度](#-精度はどのくらいか) · [🧭 仕組み](#-仕組み)

</div>

**AI エージェントから使う**（Claude Code）：

```
/plugin install factpack --marketplace Horace-Maxwell/factpack
```

**Codex、Cursor、Gemini CLI などの [Agent Skills](https://agentskills.io) 対応ホスト：** `npx skills add Horace-Maxwell/factpack -g` · **ローカルで動かす：** `uv tool install factpack && factpack init`

---

FactPack はセルフホスト型のブリーフィングエージェントです。ブリーフで何を扱うかは、あなたが選びます。世界、自分の国、科学、スポーツ、AI、自分で決めたトピックなどです。何百ものソースを読み、重要なものを選んで、1 日 1 本の短い号を英語か中国語で書きます。すべての記事にソースへのリンクが付き、数値・名前・引用がソースにない文は削除されます。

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

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/app-dark.png">
  <img alt="広い画面でのアプリ：左にセクション、中央にその日の号。1 つの文が強調され、その横にソースの元の行とソース名が表示されている。" src="docs/assets/app-light.png" width="100%">
</picture>

<p align="center"><sub>アプリの画面（内容はデモ用の架空ニュース）。ソースと照合できた文の後ろにチェックが付き、クリックすると元の行が見られます。</sub></p>

<table>
  <tr>
    <td width="50%" align="center"><img src="docs/assets/app-phone.png" alt="スマートフォンの画面 2 つ：その日の号と、ソースの行を開いて過去 2 日分の記事を並べたトピック。"><br><sub><b>スマートフォンで</b>：その日の号と、トピックのこれまでの経緯</sub></td>
    <td width="50%" align="center"><img src="docs/assets/shot-chat.png" alt="チャットチャンネルに届いた朝のブリーフ：冒頭の一行、1 分版、続いて AI セクション。各トピックにソースへのリンク付き。"><br><sub><b>チャットに</b>、毎朝</sub></td>
  </tr>
</table>

<details>
<summary><b>簡体字中国語版</b></summary>
<br>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/app-zh-dark.png">
  <img alt="同じアプリと号の簡体字中国語版。" src="docs/assets/app-zh-light.png" width="100%">
</picture>
</details>

## 💡 できること

- **自分好みにする。** `factpack init` は、何を読みたいか、あなたについての一言、号の長さを尋ねて、今日の号を書きます。セクション、国、トピックは[自由に選べます](docs/configuration.md#sections)（英語）。
- **専用アプリで読む。** `factpack open` で、手元にあるすべての号をブラウザで読めます。自分のマシンで動き、アカウントは不要で、何もアップロードしません（[ガイド](docs/app.md)、英語）。
- **チャットで受け取る。** 同じ号の短い版が、毎朝 Discord、Telegram、WhatsApp に届きます。すべての記事にソースへのリンクが付きます。
- **AI の要約を投稿前にチェックする。** `factpack check draft.md -s <article-url>` は、数値・名前・引用がソースで裏付けられない文を 1 文ずつ指摘します。
- **エージェントにファクトチェックの手順を組み込む。** FactPack スキルは、Claude Code や Codex などのエージェントに、回答する前にチェックを実行し、指摘された箇所を直すよう教えます。
- **プロンプトやモデルの変更を計測する。** 凍結した任意の日を変更後のパイプラインでリプレイし、再現率、文単位の監査、ブラインド A/B で採点します。

## ⚡ なぜ FactPack か

ニュースを追いかけるには、仕事の前に何十ものタブやフィードを開くことになりがちです。FactPack はその読み込みを夜のうちに済ませ、ソースへのリンク付きの短いブリーフを朝までにチャットへ届けます。

| | 一般的な AI ダイジェスト | FactPack |
|---|---|---|
| **トピック** | 他人が決めたもの | 10 の一般セクション、37 の国、または自分で指定するトピック |
| **ソース** | 少数のフィード | 808 をカタログ化。停止したフィードは自動で無効化し、新しい発行元を自動で提案 |
| **選定** | プロンプト 1 つ | LLM トリアージ → LLM 編集長 → クォータ・多様性・重複排除をコードで強制 |
| **捏造された数値** | 見えない | 数値が引用元の記事にない文は削除し、削除した件数を号に明記 |
| **プロンプトインジェクション** | ページに書かれた指示のまま | 記事本文はデータとして渡し、モデル出力からメンション・リンク・マークアップを除去 |
| **重複** | 多い | 日をまたいだ重複排除と、続報であることを示す明示的なラベル |
| **品質** | 「信じてください」 | 見逃しも載せた[公開評価](eval/BASELINE.en.md)と、毎日の凍結入力 |

## ✨ 機能

<table>
  <tr>
    <td width="33%" valign="top"><h3>📖 専用アプリ</h3>1 分版だけでも、全文でも読めます。過去の号の検索、保存、読み上げ、ライト／ダーク表示に対応。スマートフォンでも読めます。</td>
    <td width="33%" valign="top"><h3>🔎 文の裏にある一行</h3>文の後ろのチェックをクリックすると、元になったソースの行を確認し、そのページを開けます。削除された文があれば、どの文がなぜ削除されたかも見られます。</td>
    <td width="33%" valign="top"><h3>🧵 日をまたぐ経緯</h3>続報にはその旨が表示され、開くと以前読んだ記事をたどれます。名前や話題をフォローしたり、非表示にしたりできます。</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>📬 毎朝チャットに届くブリーフ</h3>毎朝 1 本の短いブリーフを Discord、Telegram、WhatsApp に。Markdown、RSS フィード、git アーカイブにも残せます。二重送信はしません。</td>
    <td width="33%" valign="top"><h3>📡 何百ものソース</h3>通信社から学術誌まで、808 のソースをカタログ化。どれを読むかは選んだセクションで決まり、1 日およそ 50〜400 です。止まったフィードは外し、新しいフィードを提案します。</td>
    <td width="33%" valign="top"><h3>🌐 英語と中国語</h3>それぞれ専用のプロンプトで書きます。ソースの言語は問いません。</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>✂️ 厳格な枠と重複排除</h3>選定と執筆はモデルが担い、公開前に決定論的なコードがクォータ、重複排除、多様性を強制します。</td>
    <td width="33%" valign="top"><h3>🤖 エージェントスキル</h3>Claude Code、Codex をはじめ 50 以上の Agent Skills ホストで使えるスキルファイル 1 つで、チェック、デモ、ブリーフ作成に対応します。</td>
    <td width="33%" valign="top"><h3>▶️ 2 秒で終わるオフラインデモ</h3>API キーは不要です。<code>uvx factpack demo</code> で、架空の記事 12 本を使って 6 つのガードすべてを検証します。</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>🛡️ 決定論的な事実ガード</h3>数値は値・単位・通貨で照合し、名前と引用はソースと突き合わせ、プロンプトインジェクション対策としてマークアップを除去します。</td>
    <td width="33%" valign="top"><h3>🧪 任意のテキストを検証</h3>同じガードを CLI と Python 関数として提供します。エージェントや CI 向けに JSON 出力と終了コードを備えています。</td>
    <td width="33%" valign="top"><h3>⏪ 再生できる凍結入力の評価</h3>毎日の入力を凍結するので、変更をリプレイして再現率、文単位の監査、ブラインド A/B で採点できます。</td>
  </tr>
</table>

<div align="right"><a href="#readme-top"><sub>⬆ トップに戻る</sub></a></div>

## 🔍 ガードの動きを見る

デモは、架空の記事 12 本を使って本物のパイプラインをオフラインで実行します。API キーは不要です。LLM の代わりにスクリプト化されたモデルが動き、実際のモデルが犯すのと同じ誤りを犯します。そこから先はすべて本番と同じコードで、デモは書き上がった号を検査し、それぞれの誤りが捕捉されたことを確認します。

```bash
uvx factpack demo             # 約 2 秒。~/.factpack/data/demo/ に完全なブリーフを書き出す
uvx factpack demo --lang zh   # 同じ内容を簡体字中国語で
uvx factpack demo --open      # 同じデモを実行し、そのままアプリで読む
```

<p align="center">
  <img src="docs/assets/demo.svg" width="760" alt="factpack demo を実行しているターミナル：架空の記事 12 本が 9 本のトピックになる。捏造された数値、誤った見出し、誤引用、プロンプトインジェクションが捕捉され、値が一致するもの（$1.2bn = $1.2 billion）は残される。ガード 6 つのうち 6 つすべてが機能。">
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/guards-dark.png">
  <img alt="ガード適用の前後：根拠のない「利益 48%」という主張は削除。50 bp の利下げをうたう見出しは、裏付けのある 'holds its rate at 3.25%' に差し替え。捏造された引用は削除。プレスリリースに仕込まれた @everyone メンションとリンクは除去。'$1.2bn' はソースの $1.2 billion と等しいため残す。" src="docs/assets/guards-light.png" width="100%">
</picture>

> [!NOTE]
> **現在ガードが対象とする範囲。** 公開前に、モデルが書いたすべての文を（モデルではなく）コードがソースと照合します。数値は値・種類・通貨がすべて一致しなければなりません。`$1.2bn` は `1.2 billion` や `12 亿` と一致しますが、`48%` は `48` ではなく、`2 ポイント` は `2%` ではなく、`$1.2bn` は `¥1.2bn` ではありません。中国語の漢数字（十二亿、三成）や英語の数詞も読み取ります。文が数値を指標・増減の向き・企業に結びつけている場合、ソースがそれを別のものに結びつけていてはいけません。死傷者数は、ソースがその数を同じ対象について述べている必要があります。ラテン文字の名前、よく知られた中国語の名前（英伟达 = Nvidia）、引用（一字一句）、発言者はソースに出てこなければなりません。モデル出力はプレーンテキストで、メンション、リンク、マークアップ、コードは含みません。事実文では、述べられた原因（「due to」）と発言者（「X は述べた」）もソースに出てこなければなりません。残った事実文にはそれぞれ**根拠**が付きます。カードの下に、その文を裏付けるソースの一文を表示します（事実文の 71% に付き、抽出した 80 件のうち 79 件が実際に裏付けていました）。本番運用 8 日分で意図的に誤りを埋め込んだところ、0.3 から計測している 10 種類ではルールが 92.4% を検出し、否定や「実施済みと予定」の入れ替えを含む 15 種類全体では 65.4% でした。オプションの意味チェック（`verify.mode: llm`）は、これらの文をモデルに渡し、ソースを一字一句引用させます。有効にすると 15 種類全体で推定約 86% です。まだ検出できないのは、ソースが別の箇所で意味を示さずに使っている数値と、ソースが誰の数値かを示していない場合の企業のすり替えの一部です（[計測方法](eval/README.en.md#guards)）。

## 🧪 任意のテキストを検証する

ガードは、FactPack が書いていないテキストにも使えます。要約、ニュースレターの下書き、エージェントの回答などです。テキストと、それが要約しているとされるソースを渡してください。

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
<summary><b>エージェントと CI 向けの JSON · Python</b></summary>

`--json` を付けると、機械可読なレポートを出力します。終了コードは、すべての文が通れば `0`、1 文でも指摘されれば `3`、入力が不正なら `1` です。CI やエージェントはこれを見て処理を分岐できます。

```bash
uv run factpack check draft.md -s https://example.com/article --json
```

```python
from factpack.check import check_text

report = check_text(draft, [source_text])
report["flagged"]      # 根拠のない数値・名前・引用を含む文
report["clean_text"]   # 裏付けのある文だけを集めてサニタイズしたもの
```

ソースの URL は、パイプラインが記事を取得するのと同じ方法で取得します。User-Agent は偽装せず 1 つに固定し、robots.txt を守り、公開ホストにのみアクセスします。数値・名前・引用のいずれも含まない主張は判定しません。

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

計測の対象は、本番運用 47 日分（簡体字中国語出力）、ブラインドでラベル付けした正解セット 8 日分、抽出した 64 枚のカードに対する文単位の監査で、いずれもこのリリースより前の本番エンジンによるものです。ガードは 0.3.0 で作り直し、別途計測しました（本番運用 8 日分での誤り埋め込みテストと削除率。上記参照）。文単位の監査は新しいガードではまだやり直していません。信頼区間と誤りの種類を含む完全なレポート：[eval/BASELINE.en.md](eval/BASELINE.en.md)

<details>
<summary><b>注意点</b></summary>

- 正解セットは、公開されている参照情報（Techmeme、Wikipedia Current Events、smol AINews、市場の終値サマリー）をもとに、Claude のサブエージェントがブリーフを見ずにブラインドでラベル付けしました。文単位の判定も Claude のサブエージェントが行っています。どちらもまだ人によるレビューを受けていないため、「シルバー」ラベルとして扱ってください。
- 判定者が見たのは後から再取得した記事で、書き手が見たテキストそのものではありません。
- サンプルは小さく、信頼区間は広くなっています。

</details>

## 🚀 クイックスタート

```bash
uv tool install factpack     # または: pipx install factpack
factpack init                # いくつかの質問に答えると、今日の号がアプリで開く
```

読みたいセクション、あなたについての一言、号の長さ、どのモデルに書かせるか、チャットにも送るかを尋ねます。Enter を押すと提案のとおりになります。そのあとは：

```bash
factpack open                # いつでも号を読む
factpack schedule install    # 毎朝 1 号を書く
factpack init                # 答えを変更する
```

**モデル。** このうち 3 つは無料で使えます（[詳細](docs/configuration.md#models)、英語）：

| | 費用 | あなたのニュースの扱い |
|---|---|---|
| **Gemini** | 無料枠あり、カード不要。使えない国もある | Google に送られ、製品の改善に使われることがある |
| **Ollama** | 無料。ディスク約 8 GB が必要で、速度は遅め | 自分のコンピューターに残る |
| **OpenRouter** | 無料モデルあり、1 日 2 号ほどは書ける | モデルのホスト事業者に送られる |
| **DeepSeek**、**OpenAI**、**Anthropic** | 1 号あたり数セント | そのサービスに送られる |

macOS と Linux（Docker ならどこでも）で、Python 3.12+ があれば動きます。プロキシ環境では `HTTPS_PROXY` を設定してください。

| 日ごとのフォルダー（`~/.factpack/data/out/` 内） | 内容 |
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
| `en` 英語 | 対応 | 実際の 1 日分で中国語と並べて計測（[結果](eval/README.en.md#general-editions)、英語） |
| `zh` 簡体字中国語 | 本番運用中 | 日刊号、公開ベースライン |

どちらにするかは `factpack init` が尋ねます。ソースの言語は問いません。数値は言語をまたいで値で照合されるので、英語の文を中国語のプレスリリースで裏付けることもできます。対応言語の追加はロードマップに入っています。

## 🧭 仕組み

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-overview-dark.png">
  <img alt="FactPack のアーキテクチャ：自分のマシンまたは CI 上で、5 分ごとに呼ばれる日次実行が編集パイプラインを動かす。パイプラインは 600+ のソースを取得し、OpenAI 互換の LLM API にプロンプトを送って JSON を受け取り、すべての下書きをガード（数値・人名・引用）に渡す。チャット、Markdown、RSS に何を公開するかはガードが決める。毎日の凍結した入力と配信台帳はローカルに保存され、リプレイできる。エージェントは factpack check を実行でき、同じガードのコードが使われる。" src="docs/assets/arch-overview-light.png" width="100%">
</picture>

1 回の号の中では、モデルとコードが交互に動きます：

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-edition-dark.png">
  <img alt="1 回の号を 2 本のレーンで示した図。コードがその日のソースを集めて凍結し、モデルがクラスタをトリアージしてラインナップを選び、コードがクォータと重複排除を適用し、モデルが記事全文からカードを書き、コードのガードがソースにない数値・人名・引用を削ってから公開する。毎日の入力は凍結されるので、変更をその上でリプレイできる。" src="docs/assets/arch-edition-light.png" width="100%">
</picture>

モデルが選んで書き、何を公開してよいかはコードが決めます。クォータ、多様性、重複排除は編集長モデルが回答したあとに適用され、ガードはモデルが書いたものすべてに対して実行されます。詳細：[docs/architecture.md](docs/architecture.md)

## 📬 毎日運用する

- **配信**：Discord（webhook）、Telegram、Feishu（飛書）、WeCom、DingTalk、または OpenClaw 経由で Discord と WhatsApp に送ります。コマンドは `factpack daily --send` です。冪等なので、二重に送信することはありません。
- **アーカイブ**：毎日の号を git リポジトリに保存し、RSS フィード、エンティティとソースの索引、週次・月次レポートも作成します。Obsidian の Vault は任意です。
- **自己メンテナンス**：`factpack evolve` は停止したフィードを無効化し、新たに見つかった発行元をレビュー待ちのキューに入れます。
- **サーバー不要**：リポジトリを fork してキーを登録し、セクションを選べば、GitHub Actions が毎朝ブリーフを作って送ります（[docs/github-actions.md](docs/github-actions.md)）。
- **デプロイ**：`factpack schedule install`（launchd または systemd）、Docker Compose、GitHub Actions に対応。再起動・スリープ・ネットワーク断で逃した実行は自動で取り戻し、`factpack doctor` がマシンの設定を確認します（[docs/deployment.md](docs/deployment.md)）。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-daily-run-dark.png">
  <img alt="factpack run のライフサイクル：待機（prepare_at 前）→ 生成 → 保留（send_at まで）→ 送信（二重送信なし）→ 配信済み。生成や送信が失敗すると、原因に応じて 0〜60 分待ってから同じステップを再試行する。give_up_at を過ぎるとその日は断念し、チャットに一度だけ知らせてハートビートに失敗を送る。再起動やネットワーク障害は呼び出しを取りこぼすだけで、次の呼び出しがディスク上のファイルから続きを行う。" src="docs/assets/arch-daily-run-light.png" width="100%">
</picture>

設定、キー、号は、このリポジトリの外の `~/.factpack` に置かれます。非公開の git リポジトリなど別の場所に置きたい場合は、`FACTPACK_INSTANCE` にそのフォルダーを指定してください。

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

- [ ] **出力言語の追加。** 事実の検証は 1 回だけ行い、ロケールごとにネイティブな文章で書く（EU の全言語、日本語、韓国語など）。
- [ ] **必須イベントのチェックリスト。** 決算、マクロ経済、規制関連のカレンダーを編集長に渡し、自分たちの評価で特に大きかった見逃しを減らす。
- [ ] **意味的クラスタリングとトピック追跡。** 多言語の埋め込みと永続的なトピックグラフ。続報では、何が新しいのかを必ず示す。
- [ ] **すべての事実文に根拠を。** 現在は事実文の 71% に元の文が付いている。残りにも付け、別のモデルファミリーで検証する。
- [ ] **「みんなはどう考えている？」** 任意のトピックや質問について、公開コメントに現れる異なる意見と、それぞれを支持する人数を示す。公式のプラットフォーム API だけを使って構築する。

## ❓ よくある質問

<details>
<summary><b>どの言語で書けますか？</b></summary>

英語と簡体字中国語です。どちらにするかは `factpack init` が尋ねます。それぞれに専用のプロンプトがあり、ガードは両方でテストしています。対応言語の追加はロードマップに入っています。

</details>

<details>
<summary><b>どのモデルが使えますか？毎日使うとコストはどのくらいですか？</b></summary>

Gemini、Ollama、OpenRouter、DeepSeek、OpenAI、Anthropic が組み込み済みで、OpenAI 形式の API を持つサービスならどれでも使えます。最初の 3 つは無料で使うこともできます。長い号では入力約 220k トークン、出力約 60k トークンを使い、有料サービスの小さいモデルなら数セントです。短い号ならもっと少なく済みます。FactPack 自体の毎日の号は DeepSeek で動いています。ほかのサービスは代わりの模擬サービスでテストしただけで、何週間も続けて使った実績はまだありません：[テストした内容](docs/configuration.md#models)（英語）。

</details>

<details>
<summary><b>ガードをすり抜ける誤りはありますか？</b></summary>

数値・名前・引用は決定論的に検証しており、文やソースが数値の意味を示している場合はその点も照合します。これらを含まない主張は検証せず、因果関係の逆転も見抜けません。ソースが誰の数値かを示していない場合は、企業のすり替えもすり抜けることがあります。意図的に埋め込んだこの種のすり替えのうち、ガードが検出できたのは 13% でした。0.3.0 より前のベースラインでは、事実文の 4.9% が引用元のソースで裏付けられないか、ソースと矛盾していました。誤りの種類は評価レポートにまとめています。

</details>

<details>
<summary><b>47 日間のベースライン指標は、どうやってラベル付けしましたか？</b></summary>

正解セットは、Techmeme、Wikipedia Current Events、smol AINews、市場の終値サマリーをもとに、Claude のサブエージェントがブリーフを見ずにブラインドでラベル付けしました。文単位の判定も Claude のサブエージェントが行っています。どれもまだ人によるレビューを受けていないので、シルバーラベルとして扱ってください。サンプルは小さく、レポートには信頼区間を載せています。

</details>

<details>
<summary><b>セルフホストの RSSHub は必要ですか？</b></summary>

いいえ。808 のソースのうち 710 は RSSHub なしで使えます。残りは大半が中国語のサイトで、`rsshub.base_url` を設定するまで無効のままです。`docker compose` を使えば RSSHub も一緒に起動します。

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

FactPack は [RSSHub](https://github.com/DIYgod/RSSHub)、[trafilatura](https://github.com/adbar/trafilatura)、[feedparser](https://github.com/kurtmckee/feedparser)、[httpx](https://github.com/encode/httpx)、そして今も RSS を提供している発行元に支えられています。アーキテクチャ図は [diagram-design](https://github.com/cathrynlavery/diagram-design) で描いています。

## 📄 ライセンス

コード：[Apache-2.0](LICENSE)。正解セットのラベル：[CC BY 4.0](eval/golden/LICENSE.md)。

<div align="right"><a href="#readme-top"><sub>⬆ トップに戻る</sub></a></div>
