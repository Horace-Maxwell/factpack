<a name="readme-top"></a>

[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · **한국어** · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md)

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
  <img alt="FactPack: 나만의 데일리 뉴스 브리핑 에이전트" src="docs/assets/banner-light.png" width="100%">
</picture>

### Discord, Telegram, WhatsApp으로 보내 주는 셀프 호스팅 브리핑 에이전트. 하루 1달러 미만.

[![CI](https://img.shields.io/github/actions/workflow/status/Horace-Maxwell/factpack/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI)](https://github.com/Horace-Maxwell/factpack/actions/workflows/ci.yml)
[![라이선스](https://img.shields.io/badge/license-Apache--2.0-2a78d6?style=for-the-badge&logo=apache&logoColor=white)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![uv](https://img.shields.io/badge/built%20with-uv-de5fe9?style=for-the-badge&logo=uv&logoColor=white)](https://github.com/astral-sh/uv)
[![데모](https://img.shields.io/badge/demo-offline%20%C2%B7%20no%20key-0b0b0b?style=for-the-badge)](#-가드-동작-직접-보기)
[![에이전트 스킬](https://img.shields.io/badge/agent%20skill-Claude%20Code%20%C2%B7%20Codex-cc785c?style=for-the-badge&logo=anthropic&logoColor=white)](#-ai-에이전트에서-쓰기)
[![소스](https://img.shields.io/badge/sources-627-eb6834?style=for-the-badge&logo=rss&logoColor=white)](src/factpack/defaults)

[![근거 없는 사실 문장](https://img.shields.io/badge/unsupported%20facts-4.9%25-e34948?style=flat-square)](eval/BASELINE.en.md)
[![필수 보도 재현율](https://img.shields.io/badge/must--cover%20recall-64.7%25-eda100?style=flat-square)](eval/BASELINE.en.md)
[![가드](https://img.shields.io/badge/guards-numbers%20%C2%B7%20quotes%20%C2%B7%20injection-2a78d6?style=flat-square)](#-가드-동작-직접-보기)
[![재실행](https://img.shields.io/badge/evals-frozen--input%20replay-6250d6?style=flat-square)](#-변경할-때마다-측정하기)
[![출력 언어](https://img.shields.io/badge/output-%E4%B8%AD%E6%96%87%20%C2%B7%20English%20%28preview%29-1baf7a?style=flat-square)](#-출력-언어)

[![DeepSeek](https://img.shields.io/badge/DeepSeek-default-4d6bfe?style=flat-square&logo=deepseek&logoColor=white)](docs/configuration.md#secrets)
[![OpenRouter](https://img.shields.io/badge/OpenRouter-built--in-94a3b8?style=flat-square&logo=openrouter&logoColor=white)](docs/configuration.md#using-another-llm-provider)
[![OpenAI 호환](https://img.shields.io/badge/any-OpenAI--compatible%20API-555?style=flat-square)](docs/configuration.md#using-another-llm-provider)
[![Discord](https://img.shields.io/badge/Discord-5865f2?style=flat-square&logo=discord&logoColor=white)](docs/configuration.md#delivery)
[![Telegram](https://img.shields.io/badge/Telegram-26a5e4?style=flat-square&logo=telegram&logoColor=white)](docs/configuration.md#delivery)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-25d366?style=flat-square&logo=whatsapp&logoColor=white)](docs/configuration.md#delivery)
[![Markdown](https://img.shields.io/badge/Markdown-000?style=flat-square&logo=markdown&logoColor=white)](#-빠른-시작)
[![RSS](https://img.shields.io/badge/RSS%20feed-f99b39?style=flat-square&logo=rss&logoColor=white)](#-매일-실행하기)
[![Obsidian](https://img.shields.io/badge/Obsidian-7c3aed?style=flat-square&logo=obsidian&logoColor=white)](#-매일-실행하기)

**[🚀 빠른 시작](#-빠른-시작)** · **[🔍 데모 해 보기](#-가드-동작-직접-보기)** · [🧪 텍스트 검사](#-어떤-텍스트든-검사하기) · [🤖 에이전트 스킬](#-ai-에이전트에서-쓰기) · [📊 정확도](#-얼마나-정확한가) · [🧭 작동 방식](#-작동-방식)

</div>

**AI 에이전트에서** (Claude Code):

```
/plugin install factpack --marketplace Horace-Maxwell/factpack
```

**Codex, Cursor, Gemini CLI 등 [Agent Skills](https://agentskills.io) 호스트:** `npx skills add Horace-Maxwell/factpack -g` · **로컬 머신에서:** `git clone https://github.com/Horace-Maxwell/factpack && cd factpack && uv run factpack demo`

---

FactPack은 셀프 호스팅형 Python 파이프라인입니다. 기본으로 약 408개 소스(카탈로그에는 627개)를 읽고, 하루 US$1 미만의 비용으로 짧은 일일 브리핑 하나를 씁니다. 기사를 고르고 쓰는 일은 모델이 맡고, 코드는 할당량과 중복 제거를 강제하며, 모든 숫자와 인용문을 출처 기사와 대조하고, 모델 출력에서 링크와 마크업을 걷어냅니다. 매일의 입력을 고정해 두기 때문에 어떤 변경이든 같은 뉴스로 다시 돌려 점수를 매길 수 있고, 오류율도 공개합니다. 같은 가드는 독립 도구로도 쓸 수 있습니다. `factpack check`는 AI가 쓴 텍스트를 그 출처와 대조해 검증합니다.

<details>
<summary><kbd>목차</kbd></summary>

- [📸 스크린샷](#-스크린샷)
- [💡 할 수 있는 일](#-할-수-있는-일)
- [⚡ 왜 FactPack인가](#-왜-factpack인가)
- [✨ 주요 기능](#-주요-기능)
- [🔍 가드 동작 직접 보기](#-가드-동작-직접-보기)
- [🧪 어떤 텍스트든 검사하기](#-어떤-텍스트든-검사하기)
- [🤖 AI 에이전트에서 쓰기](#-ai-에이전트에서-쓰기)
- [📊 얼마나 정확한가?](#-얼마나-정확한가)
- [🚀 빠른 시작](#-빠른-시작)
- [🌐 출력 언어](#-출력-언어)
- [🧭 작동 방식](#-작동-방식)
- [📬 매일 실행하기](#-매일-실행하기)
- [🔬 변경할 때마다 측정하기](#-변경할-때마다-측정하기)
- [📍 로드맵](#-로드맵)
- [❓ 자주 묻는 질문](#-자주-묻는-질문)
- [🤝 기여하기](#-기여하기)

</details>

## 📸 스크린샷

<table>
  <tr>
    <td width="50%" align="center"><img src="docs/assets/shot-chat.png" alt="채팅 채널로 전송된 아침 브리핑: 커버 문구, 기사 네 건으로 된 1분 요약, 이어서 AI 섹션. 기사마다 출처 링크가 붙어 있다."><br><sub>매일 아침 <b>채팅으로</b></sub></td>
    <td width="50%" align="center"><img src="docs/assets/shot-edition.png" alt="Markdown 전체판: 1분 요약 뒤에 카드가 이어진다. 카드마다 원문 그대로의 인용, 본문, 왜 중요한가, 다음 전망, 내용을 뒷받침하는 출처가 들어 있다."><br><sub><b>전체판</b>, 카드마다 출처 표시</sub></td>
  </tr>
</table>

<p align="center"><sub>채팅 브리핑과 Markdown 전체판. 데모가 가상의 뉴스로 생성한 화면입니다.</sub></p>

<details>
<summary><b>스크린샷 더 보기</b> (문장 삭제 표시, 중국어판)</summary>
<br>
<p align="center"><img src="docs/assets/shot-edition-finance.png" width="70%" alt="시장 섹션: 가드가 'Bank of Valdoria holds its rate at 3.25%'로 교체한 헤드라인, 그리고 숫자가 어느 출처에도 없어 문장 하나를 잘라냈다고 푸터에 적힌 Arden Motors 카드."></p>
<p align="center"><sub>가드가 문장을 잘라내면 카드 푸터에 그 사실이 표시됩니다. 여기서는 어느 출처에도 없는 이익 수치가 잘렸습니다.</sub></p>
<table>
  <tr>
    <td width="50%" align="center"><img src="docs/assets/shot-chat-zh.png" alt="같은 브리핑을 중국어 간체로 채팅 채널에 전송한 모습."></td>
    <td width="50%" align="center"><img src="docs/assets/shot-edition-zh.png" alt="중국어 간체로 된 Markdown 전체판."></td>
  </tr>
</table>
<p align="center"><sub>같은 데모를 <code>--lang zh</code>로 실행한 결과입니다. 프로덕션 인스턴스는 중국어 간체로 운영됩니다.</sub></p>
</details>

## 💡 할 수 있는 일

- **검증할 수 있는 아침 브리핑 받기.** `factpack daily --send`는 짧은 브리핑 하나를 Discord, Telegram, WhatsApp으로 보냅니다. 모든 기사에 출처 링크가 달리고, 모든 숫자는 그 출처에 실제로 있습니다.
- **AI 요약을 올리기 전에 검사하기.** `factpack check draft.md -s <article-url>`은 숫자나 인용이 출처에 없는 문장을 하나하나 표시합니다.
- **에이전트에 팩트체크 단계 추가하기.** FactPack 스킬은 Claude Code, Codex 같은 에이전트가 답하기 전에 검사를 돌리고 지적된 부분을 고치도록 가르칩니다.
- **프롬프트나 모델 변경 효과 측정하기.** 고정해 둔 아무 날이나 변경한 파이프라인으로 다시 돌려 재현율, 문장 감사, 블라인드 A/B로 점수를 매깁니다.

## ⚡ 왜 FactPack인가

대부분의 AI 뉴스 브리핑은 매끄러운 문장 뒤에 실수를 감춥니다. FactPack은 무엇을 내보낼지를 결정론적 코드에 맡기고, 47일간의 오류율을 공개하며, 매일의 입력을 고정해 두어 모든 변경을 측정할 수 있게 합니다.

| | 일반적인 AI 다이제스트 | FactPack |
|---|---|---|
| **소스** | 피드 몇 개 | 카탈로그 627개. 죽은 피드는 끄고 새 매체는 자동으로 제안 |
| **선정** | 프롬프트 하나 | LLM 1차 선별 → LLM 편집장 → 할당량·다양성·중복 제거를 코드로 강제 |
| **지어낸 숫자** | 드러나지 않음 | 숫자가 출처 기사에 없으면 그 문장을 삭제하고, 몇 문장을 잘랐는지 해당 판에 표시 |
| **프롬프트 인젝션** | 페이지에 적힌 대로 따름 | 기사 본문은 데이터로만 전달하고, 모델 출력에서 멘션·링크·마크업을 제거 |
| **반복 보도** | 잦음 | 날짜를 넘나드는 중복 제거와 명시적인 후속 보도 표시 |
| **품질** | "믿어 주세요" | 놓친 사례까지 담은 [공개 평가](eval/BASELINE.en.md)와 매일의 고정 입력 |

## ✨ 주요 기능

<table>
  <tr>
    <td width="33%" valign="top"><h3>🛡️ 결정론적 팩트 가드</h3>숫자는 값으로 비교하고, 인용은 출처까지 추적하며, 프롬프트 인젝션에 대비해 마크업을 제거합니다.</td>
    <td width="33%" valign="top"><h3>✂️ 코드가 강제하는 편집</h3>고르고 쓰는 일은 모델이 하고, 발행 전에 할당량·중복 제거·다양성은 결정론적 코드가 강제합니다.</td>
    <td width="33%" valign="top"><h3>🧪 어떤 텍스트든 검사</h3>같은 가드를 CLI와 Python 함수로 제공합니다. 에이전트와 CI를 위해 JSON 출력과 종료 코드를 지원합니다.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>🤖 에이전트 스킬</h3>Claude Code, Codex 및 50개 이상의 Agent Skills 호스트에서 쓰는 스킬 파일 하나로 검사, 데모, 브리핑을 실행합니다.</td>
    <td width="33%" valign="top"><h3>⏪ 고정 입력 재실행</h3>매일의 입력을 고정해 두므로 변경 사항을 다시 돌려 재현율, 문장 감사, 블라인드 A/B로 점수를 매길 수 있습니다.</td>
    <td width="33%" valign="top"><h3>📡 627개 소스 카탈로그</h3>기본 활성 약 408개, 셀프 호스팅 RSSHub를 쓰면 약 485개. 카탈로그는 스스로 관리됩니다.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>📬 멀티 채널 전송</h3>Discord, Telegram, WhatsApp, Markdown, RSS 피드, git 아카이브. 멱등성이 있어 두 번 보내는 일이 없습니다.</td>
    <td width="33%" valign="top"><h3>🌐 두 가지 출력 언어</h3>중국어 간체는 프로덕션, 영어는 프리뷰입니다. 소스는 어떤 언어든 됩니다.</td>
    <td width="33%" valign="top"><h3>▶️ 2초 오프라인 데모</h3>API 키가 필요 없습니다. <code>uv run factpack demo</code>가 가상 기사 12건으로 가드 6개를 모두 검증합니다.</td>
  </tr>
</table>

<div align="right"><a href="#readme-top"><sub>⬆ 맨 위로</sub></a></div>

## 🔍 가드 동작 직접 보기

데모는 실제 파이프라인을 가상 기사 12건으로, 오프라인에서, API 키 없이 실행합니다. LLM 자리에는 스크립트로 짠 모델이 들어가 실제 모델이 저지르는 실수를 그대로 저지릅니다. 그 뒤의 모든 단계는 프로덕션 코드이며, 데모는 완성된 판을 확인해 각 실수가 걸러졌는지 검증합니다.

```bash
git clone https://github.com/Horace-Maxwell/factpack && cd factpack
uv run factpack demo             # 약 2초. data/demo/에 전체 브리핑을 생성
uv run factpack demo --lang zh   # 같은 내용을 중국어 간체로
```

<p align="center">
  <img src="docs/assets/demo.svg" width="760" alt="factpack demo를 실행하는 터미널: 가상 기사 12건이 9건으로 추려지고, 지어낸 숫자·틀린 헤드라인·잘못된 인용·프롬프트 인젝션이 걸러진다. 값이 같은 표기($1.2bn = $1.2 billion)는 유지된다. 가드 6개 중 6개 통과.">
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/guards-dark.png">
  <img alt="가드 적용 전후: 근거 없는 48% 이익 주장은 삭제된다. 50 bp 금리 인하를 주장하는 헤드라인은 근거가 있는 'holds its rate at 3.25%'로 교체된다. 날조된 인용은 제거된다. 보도자료에 심어진 @everyone 멘션과 링크는 걷어낸다. '$1.2bn'은 출처의 $1.2 billion과 값이 같으므로 유지된다." src="docs/assets/guards-light.png" width="100%">
</picture>

> [!NOTE]
> **현재 가드가 다루는 범위.** 작성되는 모든 필드(헤드라인, 리드, 본문, TL;DR, 마지막 코멘트)의 숫자는 인용된 자료에 있어야 합니다. 값으로 비교하므로 `$1.2bn`은 `1.2 billion`, `12 亿`과 일치합니다. 인용문은 출처까지 추적할 수 있어야 합니다. 모델 출력은 일반 텍스트이며 멘션, 링크, 마크업, 코드를 허용하지 않습니다. 그 밖의 주장은 아직 문장 단위로 검사하지 않습니다. 인과 관계가 뒤집혔거나 엉뚱한 회사에 갖다 붙인 진술은 여전히 통과합니다. 공개된 오류율이 0이 아니라 4.9%인 이유입니다.

## 🧪 어떤 텍스트든 검사하기

가드는 FactPack이 쓰지 않은 텍스트에도 쓸 수 있습니다. 요약문, 뉴스레터 초안, 에이전트의 답변 같은 것들입니다. 텍스트와 함께, 그 텍스트가 요약했다고 하는 출처를 넘기면 됩니다.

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
<summary><b>에이전트와 CI용 JSON · Python</b></summary>

`--json`은 기계가 읽을 수 있는 보고서를 출력합니다. 종료 코드는 모든 문장이 통과하면 `0`, 하나라도 지적되면 `3`, 입력이 잘못되면 `1`이므로 CI와 에이전트가 이 값으로 분기할 수 있습니다.

```bash
uv run factpack check draft.md -s https://example.com/article --json
```

```python
from factpack.check import check_text

report = check_text(draft, [source_text])
report["flagged"]      # 근거 없는 숫자나 인용이 들어 있는 문장
report["clean_text"]   # 근거가 확인된 문장만 정제해 모은 텍스트
```

출처 URL은 파이프라인이 기사를 가져오는 방식 그대로 가져옵니다. 정직한 User-Agent 하나를 쓰고, robots.txt를 지키며, 공개 호스트에만 접근합니다. 숫자나 인용이 없는 주장은 판단하지 않습니다.

</details>

## 🤖 AI 에이전트에서 쓰기

FactPack에는 [Agent Skill](skills/factpack/SKILL.md)이 들어 있습니다. 이 스킬은 에이전트가 초안을 저장하고, 출처를 대상으로 `factpack check`를 실행하고, 지적된 문장을 고치거나 빼고, 검사를 통과할 때까지 반복하도록 가르칩니다. 데모를 실행하거나 브리핑을 만들 수도 있습니다.

| 에이전트 | 설치 |
|---|---|
| Claude Code | `/plugin install factpack --marketplace Horace-Maxwell/factpack` |
| Codex, Cursor, Gemini CLI, Copilot 등 Agent Skills 호스트 | `npx skills add Horace-Maxwell/factpack -g` |
| 셸 명령을 실행할 수 있는 모든 도구 | `uvx --from git+https://github.com/Horace-Maxwell/factpack factpack check …` |

그다음 평소 말로 요청하면 됩니다. *"올리기 전에 이 요약을 이 링크 세 개와 대조해 줘."*

<div align="right"><a href="#readme-top"><sub>⬆ 맨 위로</sub></a></div>

## 📊 얼마나 정확한가?

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/scoreboard-dark.png">
  <img alt="공개 베이스라인: 필수 보도 재현율 64.7%(목표 85%), 근거 없는 사실 문장 4.9%(목표 2%), 단일 출처 기사 53%(목표 35%), 표시 없는 반복 보도 하루 0.6건(목표 0), 정시 발행 47회 중 44회(목표 47회 중 47회)." src="docs/assets/scoreboard-light.png" width="100%">
</picture>

| 지표 | 베이스라인 | 목표 |
|---|---|---|
| 반드시 다뤄야 할 사건을 당일 보도한 비율 | 64.7% (사건 51건) | ≥ 85% |
| 자기 출처로 뒷받침되지 않는 사실 문장 | 4.9% (문장 185개) | ≤ 2% |
| 출처가 하나뿐인 기사 | 53% | ≤ 35% |
| 표시 없이 다른 날 반복된 기사 | 하루 0.6건 | 0 |
| 정시 발행 | 44 / 47 | 47 / 47 |

이번 릴리스 이전의 프로덕션 엔진으로 측정한 값입니다. 프로덕션 운영 47일(중국어 간체 출력), 블라인드로 라벨링한 골든 데이 8일, 표본 카드 64장에 대한 문장 감사를 기준으로 했습니다. 여기 포함된 더 엄격한 숫자 검사는 아직 다시 측정하지 않았습니다. 신뢰 구간과 오류 유형을 담은 전체 보고서: [eval/BASELINE.en.md](eval/BASELINE.en.md).

<details>
<summary><b>주의 사항</b></summary>

- 골든 데이는 Claude 서브에이전트가 브리핑을 보지 않은 채 공개 자료(Techmeme, Wikipedia Current Events, smol AINews, 장 마감 요약)를 바탕으로 블라인드 라벨링했습니다. 문장 판정도 Claude 서브에이전트가 했습니다. 둘 다 아직 사람이 검토하지 않았으니 "실버" 라벨로 봐 주세요.
- 판정자는 작성 모델이 본 바로 그 텍스트가 아니라, 나중에 다시 가져온 기사를 봤습니다.
- 표본이 작고 신뢰 구간이 넓습니다.

</details>

## 🚀 빠른 시작

```bash
git clone https://github.com/Horace-Maxwell/factpack && cd factpack
uv sync
export FACTPACK_DEEPSEEK_API_KEY=sk-...   # 또는 OpenAI 호환 제공자 아무거나. docs/configuration.md 참고
uv run factpack status                    # 설정 현황: 키, 소스, RSSHub, 전송 대상
uv run factpack daily                     # 오늘 브리핑을 data/out/<date>/에 생성 (전송은 하지 않음)
```

macOS와 Linux(또는 어디서든 Docker)에서 Python 3.12+로 실행됩니다. 한 번 실행하는 데 몇 분이 걸리고 입력 약 220k, 출력 약 60k 토큰을 쓰며, DeepSeek 요금 기준으로 하루 US$1에 한참 못 미칩니다. 프록시 뒤에서 쓴다면 `HTTPS_PROXY`를 설정하세요.

| `data/out/<date>/`의 출력 | 내용 |
|---|---|
| `digest.json` | 기준이 되는 구조화된 판 |
| `<date>-早报.md` / `<date>-brief.md` | Markdown 전체판 (중국어 / 영어) |
| `discord.txt` | 채팅용 짧은 버전 |
| `pool.json.gz` | 재실행용 고정 입력 |

<details>
<summary><b>Docker Compose로 실행 (RSSHub 포함)</b></summary>

```bash
cp .env.example .env               # API 키, 전송용 자격 증명
cp -r instance.example instance    # rsshub.base_url: http://rsshub:1200 과 paths.data_dir: /data 설정
docker compose run --rm factpack daily            # 생성만
docker compose run --rm factpack daily --send     # 생성 + 전송
```

약 100개 소스는 셀프 호스팅 [RSSHub](https://github.com/DIYgod/RSSHub)가 필요하며, `rsshub.base_url`을 설정하기 전까지는 꺼져 있습니다. [docs/deployment.md](docs/deployment.md)를 참고하세요.

</details>

## 🌐 출력 언어

| `output.language` | 상태 | 지원 범위 |
|---|---|---|
| `zh` 중국어 간체 | 프로덕션, 기본값 | 47일간의 일일 발행분, 공개 베이스라인 |
| `en` 영어 | 프리뷰 | 렌더러, 가드, 데모. 프로덕션 운영일 기준 측정은 아직 없음 |

인스턴스 설정에서 지정합니다(`output: {language: en}`). 소스는 어떤 언어여도 됩니다. 숫자는 언어와 상관없이 값으로 대조하므로, 영어 문장의 근거를 중국어 보도자료에서 찾을 수 있습니다. 더 많은 언어 지원은 로드맵 1번 항목입니다.

## 🧭 작동 방식

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/pipeline-dark.png">
  <img alt="파이프라인: 수집(627개 소스, 최신성 확인과 날짜 간 중복 제거, 고정된 일일 풀) → 선정(클러스터링, LLM 1차 선별, LLM 편집장, 코드로 강제하는 할당량) → 작성(기사 전문, LLM 카드 작성, 숫자·인용·마크업 가드, 커버 문구와 코멘트) → 발행(digest.json, 채팅 전송, Markdown, git 아카이브, RSS). 평가 루프는 고정해 둔 아무 날이나 변경한 파이프라인으로 다시 돌려 점수를 매긴다." src="docs/assets/pipeline-light.png" width="100%">
</picture>

고르고 쓰는 일은 모델이 하고, 무엇을 발행해도 되는지는 코드가 정합니다. 할당량, 다양성, 중복 제거는 편집장 모델이 답한 뒤에 강제되며, 모델이 쓰는 모든 내용에 가드가 적용됩니다. 자세한 내용: [docs/architecture.md](docs/architecture.md).

## 📬 매일 실행하기

- **전송:** `factpack daily --send`로 Discord(webhook), Telegram에 보내거나, OpenClaw를 거쳐 Discord와 WhatsApp에 보냅니다. 멱등성이 있어 두 번 보내는 일이 없습니다.
- **아카이브:** 매일의 결과를 git 저장소에 보관하고 RSS 피드, 엔티티·출처 인덱스, 주간·월간 리포트를 함께 만듭니다. Obsidian vault는 선택 사항입니다.
- **자체 유지 관리:** `factpack evolve`는 죽은 피드를 끄고, 새로 발견한 매체를 검토 대기열에 올립니다.
- **배포:** Docker Compose를 쓰거나, 프로덕션 인스턴스가 쓰는 보안 강화 macOS/launchd 구성을 쓸 수 있습니다([docs/deployment.md](docs/deployment.md)).

설정, 전송 대상, evolve 상태는 이 저장소 바깥의 비공개 인스턴스 디렉터리에 둡니다.

```bash
cp -r instance.example ~/my-factpack && export FACTPACK_INSTANCE=~/my-factpack
```

## 🔬 변경할 때마다 측정하기

```bash
uv run factpack replay --date <a-day-you-ran> --out eval/runs/my-idea --label "my idea"   # 같은 뉴스, 새 파이프라인
uv run factpack eval metrics eval/runs/my-idea                                       # 품질과 비용
uv run factpack eval recall eval/runs/my-idea --golden eval/golden                   # 필수 보도 재현율
uv run factpack eval pairwise-prepare --a eval/runs/main --b eval/runs/my-idea --out eval/runs/ab   # 블라인드 A/B
```

`factpack daily`는 실행한 날마다 고정 풀을 저장하므로, 직접 돌린 날을 재실행할 수 있습니다. 공개된 골든 데이는 메인테이너의 비공개 인스턴스에서 나온 것이라 해당 풀은 공개되지 않습니다. 재현율을 측정하려면 직접 돌린 날에 같은 방식으로 라벨을 붙이세요([eval/README.en.md](eval/README.en.md)).

<div align="right"><a href="#readme-top"><sub>⬆ 맨 위로</sub></a></div>

## 📍 로드맵

- [ ] **출력 언어 확대.** 사실은 한 번만 검증하고, 로캘마다 번역이 아니라 그 언어로 직접 씁니다(EU 전 언어, 일본어, 한국어, …). 영어도 프로덕션 운영일 기준으로 측정합니다.
- [ ] **필수 보도 체크리스트.** 실적·거시경제·규제 일정을 편집장에게 공급해, 자체 평가에서 가장 크게 놓친 부분을 겨냥합니다.
- [ ] **의미 기반 클러스터링과 기사 추적.** 다국어 임베딩과 영속적인 스토리 그래프를 도입합니다. 후속 기사는 무엇이 새로운지 밝혀야 합니다.
- [ ] **문장 단위 근거.** 모든 문장에 출처 원문의 해당 구간을 그대로 붙이고, 다른 계열의 모델이 이를 검사합니다.
- [ ] **"사람들은 어떻게 생각할까?"** 어떤 기사나 질문이든, 공개 댓글에 나타난 서로 다른 견해와 각 견해를 가진 사람 수를 보여 줍니다. 공식 플랫폼 API만 사용합니다.
- [ ] **GitHub Actions 예약 배포와 검색 가능한 웹 아카이브.**

## ❓ 자주 묻는 질문

<details>
<summary><b>FactPack은 영어나 다른 언어로도 출력할 수 있나요?</b></summary>

영어는 프리뷰로 지원합니다. `output.language: en`을 설정하세요. 렌더러, 가드, 데모가 영어를 지원하지만 아직 프로덕션 운영일 기준으로 측정하지는 않았습니다. 프로덕션 기본값은 중국어 간체입니다. 더 많은 언어 지원은 로드맵 1번 항목입니다.

</details>

<details>
<summary><b>어떤 모델을 쓸 수 있고, 매일 쓰면 비용은 얼마인가요?</b></summary>

기본은 DeepSeek입니다. 1차 선별과 카드 작성에는 flash 모델을, 편집장에는 pro 모델을 씁니다. JSON 모드를 지원하는 OpenAI 호환 모델이면 무엇이든 되며, OpenRouter와 OpenAI 엔드포인트가 내장되어 있습니다. 한 번 실행에 입력 약 220k, 출력 약 60k 토큰을 쓰며, DeepSeek 요금 기준으로 하루 US$1에 한참 못 미칩니다.

</details>

<details>
<summary><b>아직 가드를 빠져나갈 수 있는 실수는 무엇인가요?</b></summary>

숫자와 인용은 결정론적으로 검사합니다. 그 밖의 주장은 아직 검사하지 않으므로, 인과 관계가 뒤집혔거나 엉뚱한 회사에 갖다 붙인 진술은 통과할 수 있습니다. 베이스라인에서 사실 문장의 4.9%가 자기 출처로 뒷받침되지 않거나 출처와 모순됐습니다. 오류 유형은 평가 보고서에 정리되어 있습니다.

</details>

<details>
<summary><b>47일 베이스라인 지표는 어떻게 라벨링했나요?</b></summary>

골든 데이는 Claude 서브에이전트가 브리핑을 보지 않은 채 Techmeme, Wikipedia Current Events, smol AINews, 장 마감 요약을 바탕으로 블라인드 라벨링했습니다. 문장 판정도 Claude 서브에이전트가 했습니다. 어느 것도 아직 사람이 검토하지 않았으므로 실버 라벨로 봐 주세요. 표본이 작으며, 보고서에 신뢰 구간이 나와 있습니다.

</details>

<details>
<summary><b>실행하려면 셀프 호스팅 RSSHub가 꼭 필요한가요?</b></summary>

아닙니다. 약 408개 소스는 별도 설정 없이 바로 동작합니다. 나머지 약 100개는 RSSHub가 필요하며 `rsshub.base_url`을 설정하기 전까지 꺼져 있습니다. `docker compose`를 쓰면 RSSHub도 함께 띄워 줍니다.

</details>

<details>
<summary><b>데모 모델은 왜 스크립트로 되어 있나요?</b></summary>

키 없이 어디서든 2초 만에 돌아가고, 매번 같은 결과를 내며, 이미 알려진 실수를 저질러 그것이 걸러지는 과정을 직접 볼 수 있게 하려는 것입니다. 데모에 나오는 매체, 회사, 인물, 장소는 모두 가상입니다.

</details>

<details>
<summary><b>매체에 예의를 지키나요? 투자 조언인가요?</b></summary>

정직한 User-Agent 하나를 쓰고, 기사 페이지에는 robots.txt를 지키며, 호스트별 동시 접속 수를 제한하고, `Retry-After`를 준수합니다. Google News 링크 디코딩과 SEC 소스는 직접 켜야 동작합니다(opt-in). 그리고 투자 조언이 아닙니다. 보도 내용을 요약하고 출처를 링크할 뿐입니다.

</details>

## 🤝 기여하기

이슈와 PR을 환영합니다. [CONTRIBUTING.md](CONTRIBUTING.md)를 참고하고, 코딩 에이전트와 함께 작업한다면 [AGENTS.md](AGENTS.md)도 봐 주세요. 선정, 프롬프트, 클러스터링, 근거 확인(grounding)을 바꾸는 변경에는 실제로 도움이 되는지 볼 수 있도록 평가 실행 결과를 함께 붙여 주세요. 또한 `factpack demo`가 여전히 6/6을 보고해야 합니다.

<a href="https://github.com/Horace-Maxwell/factpack/graphs/contributors"><img src="https://contrib.rocks/image?repo=Horace-Maxwell/factpack" alt="기여자"></a>

## ⭐ 스타 히스토리

다국어 지원과 앞으로 나올 오류율 보고서 소식을 받아 보려면 저장소에 스타를 눌러 주세요.

<a href="https://star-history.com/#Horace-Maxwell/factpack&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=Horace-Maxwell/factpack&type=Date&theme=dark">
    <img alt="스타 히스토리 차트" src="https://api.star-history.com/svg?repos=Horace-Maxwell/factpack&type=Date" width="600">
  </picture>
</a>

## 🙏 감사의 말

FactPack은 [RSSHub](https://github.com/DIYgod/RSSHub), [trafilatura](https://github.com/adbar/trafilatura), [feedparser](https://github.com/kurtmckee/feedparser), [httpx](https://github.com/encode/httpx), 그리고 지금도 RSS를 제공하는 매체들 덕분에 만들어졌습니다.

## 📄 라이선스

코드: [Apache-2.0](LICENSE). 골든 데이 라벨: [CC BY 4.0](eval/golden/LICENSE.md).

<div align="right"><a href="#readme-top"><sub>⬆ 맨 위로</sub></a></div>
