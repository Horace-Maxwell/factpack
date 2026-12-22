<a name="readme-top"></a>

[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · **한국어** · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md)

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
  <img alt="FactPack: 나만의 데일리 뉴스 브리핑 에이전트" src="docs/assets/banner-light.png" width="100%">
</picture>

### 셀프 호스팅. 주제를 직접 고르고, 전용 앱이나 채팅에서 읽으세요. 무료 모델로도 시작할 수 있습니다.

[![CI](https://img.shields.io/github/actions/workflow/status/Horace-Maxwell/factpack/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI)](https://github.com/Horace-Maxwell/factpack/actions/workflows/ci.yml)
[![라이선스](https://img.shields.io/badge/license-Apache--2.0-2a78d6?style=for-the-badge&logo=apache&logoColor=white)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![에이전트 스킬](https://img.shields.io/badge/agent%20skill-Claude%20Code%20%C2%B7%20Codex-cc785c?style=for-the-badge&logo=anthropic&logoColor=white)](#-ai-에이전트에서-쓰기)

[![데모](https://img.shields.io/badge/demo-offline%20%C2%B7%20no%20key-0b0b0b?style=flat-square)](#-가드-동작-직접-보기)
[![Gemini](https://img.shields.io/badge/Gemini-free%20tier-4285f4?style=flat-square&logo=googlegemini&logoColor=white)](docs/configuration.md#models)
[![Ollama](https://img.shields.io/badge/Ollama-on%20your%20computer-0b0b0b?style=flat-square&logo=ollama&logoColor=white)](docs/configuration.md#models)
[![Discord](https://img.shields.io/badge/Discord-5865f2?style=flat-square&logo=discord&logoColor=white)](docs/configuration.md#delivery)
[![Telegram](https://img.shields.io/badge/Telegram-26a5e4?style=flat-square&logo=telegram&logoColor=white)](docs/configuration.md#delivery)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-25d366?style=flat-square&logo=whatsapp&logoColor=white)](docs/configuration.md#delivery)
[![RSS](https://img.shields.io/badge/RSS%20feed-f99b39?style=flat-square&logo=rss&logoColor=white)](#-매일-실행하기)

**[🚀 빠른 시작](#-빠른-시작)** · **[🌐 라이브 데모](https://horace-maxwell.github.io/factpack/)** · **[🔍 데모 해 보기](#-가드-동작-직접-보기)** · [🧪 텍스트 검사](#-어떤-텍스트든-검사하기) · [🤖 에이전트 스킬](#-ai-에이전트에서-쓰기) · [📊 정확도](#-얼마나-정확한가) · [🧭 작동 방식](#-작동-방식)

</div>

**AI 에이전트에서** (Claude Code):

```
/plugin install factpack --marketplace Horace-Maxwell/factpack
```

**Codex, Cursor, Gemini CLI 등 [Agent Skills](https://agentskills.io) 호스트:** `npx skills add Horace-Maxwell/factpack -g` · **로컬 머신에서:** `uv tool install factpack && factpack init`

---

FactPack은 직접 호스팅하는 브리핑 에이전트입니다. 브리핑에 무엇을 담을지는 직접 고릅니다. 세계, 우리나라, 과학, 스포츠, AI, 나만의 주제 등입니다. 수백 개의 소스를 읽고 중요한 것을 골라, 하루에 짧은 브리핑 한 편을 영어나 중국어로 씁니다. 모든 기사는 출처로 연결되고, 숫자, 이름, 인용이 출처에 없는 문장은 삭제됩니다.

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

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/app-dark.png">
  <img alt="넓은 화면의 앱: 왼쪽에 섹션, 가운데에 그날의 브리핑. 한 문장이 강조되어 있고 옆에 그 문장이 나온 출처의 원문과 출처 이름이 보인다." src="docs/assets/app-light.png" width="100%">
</picture>

<p align="center"><sub>데모용 가상 뉴스를 띄운 앱 화면입니다. 출처와 대조된 문장 뒤에는 체크 표시가 붙고, 누르면 원문 문장이 보입니다.</sub></p>

<table>
  <tr>
    <td width="50%" align="center"><img src="docs/assets/app-phone.png" alt="휴대폰 화면 두 개: 그날의 브리핑, 그리고 출처 문장을 펼치고 이전 이틀의 기사를 아래에 나열한 뉴스 한 건."><br><sub><b>휴대폰에서</b>: 그날의 브리핑과 한 사건의 지난 흐름</sub></td>
    <td width="50%" align="center"><img src="docs/assets/shot-chat.png" alt="채팅 채널에 도착한 아침 브리핑: 첫 줄, 1분 요약, 이어서 AI 섹션. 기사마다 출처 링크가 있다."><br><sub><b>채팅으로</b>, 매일 아침</sub></td>
  </tr>
</table>

<details>
<summary><b>중국어 간체판</b></summary>
<br>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/app-zh-dark.png">
  <img alt="같은 앱과 브리핑의 중국어 간체판." src="docs/assets/app-zh-light.png" width="100%">
</picture>
</details>

## 💡 할 수 있는 일

- **내 것으로 만들기.** `factpack init`은 무엇을 읽고 싶은지, 나에 대한 한 줄, 분량을 물어본 뒤 오늘 브리핑을 씁니다. 섹션, 국가, 주제는 [원하는 대로 고를 수 있습니다](docs/configuration.md#sections)(영어).
- **전용 앱에서 읽기.** `factpack open`은 가지고 있는 모든 브리핑을 브라우저에 띄웁니다. 내 컴퓨터에서 실행되고, 계정이 필요 없으며, 아무것도 업로드하지 않습니다([가이드](docs/app.md), 영어).
- **채팅으로 받기.** 같은 브리핑의 짧은 버전이 매일 아침 Discord, Telegram, WhatsApp으로 옵니다. 모든 기사에 출처 링크가 달립니다.
- **AI 요약을 올리기 전에 검사하기.** `factpack check draft.md -s <article-url>`은 숫자, 이름, 인용이 출처로 뒷받침되지 않는 문장을 하나하나 표시합니다.
- **에이전트에 팩트체크 단계 추가하기.** FactPack 스킬은 Claude Code, Codex 같은 에이전트가 답하기 전에 검사를 돌리고 지적된 부분을 고치도록 가르칩니다.
- **프롬프트나 모델 변경 효과 측정하기.** 고정해 둔 아무 날이나 변경한 파이프라인으로 다시 돌려 재현율, 문장 감사, 블라인드 A/B로 점수를 매깁니다.

## ⚡ 왜 FactPack인가

뉴스를 따라가려면 보통 일을 시작하기 전에 탭과 피드를 수십 개 열어야 합니다. FactPack은 그 읽기를 밤사이 끝내고, 출처 링크가 달린 짧은 브리핑을 아침까지 채팅으로 보내 줍니다.

| | 일반적인 AI 다이제스트 | FactPack |
|---|---|---|
| **주제** | 남이 정한 것 | 일반 섹션 10개, 국가 37곳, 또는 직접 정한 주제 |
| **소스** | 피드 몇 개 | 카탈로그 808개. 죽은 피드는 끄고 새 매체는 자동으로 제안 |
| **선정** | 프롬프트 하나 | LLM 1차 선별 → LLM 편집장 → 할당량·다양성·중복 제거를 코드로 강제 |
| **지어낸 숫자** | 드러나지 않음 | 숫자가 출처 기사에 없으면 그 문장을 삭제하고, 몇 문장을 잘랐는지 해당 판에 표시 |
| **프롬프트 인젝션** | 페이지에 적힌 대로 따름 | 기사 본문은 데이터로만 전달하고, 모델 출력에서 멘션·링크·마크업을 제거 |
| **반복 보도** | 잦음 | 날짜를 넘나드는 중복 제거와 명시적인 후속 보도 표시 |
| **품질** | "믿어 주세요" | 놓친 사례까지 담은 [공개 평가](eval/BASELINE.en.md)와 매일의 고정 입력 |

## ✨ 주요 기능

<table>
  <tr>
    <td width="33%" valign="top"><h3>📖 전용 앱</h3>1분 요약만 읽거나 전체를 읽을 수 있습니다. 지난 브리핑 검색, 저장, 듣기, 라이트·다크 모드를 지원하며 휴대폰에서도 읽을 수 있습니다.</td>
    <td width="33%" valign="top"><h3>🔎 문장 뒤의 원문</h3>문장 뒤의 체크 표시를 누르면 근거가 된 출처의 문장을 보고 해당 페이지를 열 수 있습니다. 삭제된 문장이 있으면 어떤 문장이 왜 삭제됐는지도 볼 수 있습니다.</td>
    <td width="33%" valign="top"><h3>🧵 날짜별로 이어지는 이야기</h3>후속 보도에는 표시가 붙고, 열면 전에 읽은 기사로 이어집니다. 이름이나 주제를 팔로우하거나 숨길 수 있습니다.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>📬 아침마다 채팅으로 오는 브리핑</h3>매일 아침 짧은 브리핑 한 편을 Discord, Telegram, WhatsApp으로. Markdown, RSS 피드, git 아카이브도 남깁니다. 두 번 보내지 않습니다.</td>
    <td width="33%" valign="top"><h3>📡 수백 개의 소스</h3>통신사부터 학술지까지 808개 소스 카탈로그. 어느 것을 읽을지는 고른 섹션에 따라 정해지며, 하루 약 50~400개입니다. 죽은 피드는 빼고 새 피드는 제안합니다.</td>
    <td width="33%" valign="top"><h3>🌐 영어와 중국어</h3>각각 전용 프롬프트로 씁니다. 소스는 어떤 언어든 됩니다.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>✂️ 엄격한 할당량과 중복 제거</h3>고르고 쓰는 일은 모델이 하고, 발행 전에 할당량·중복 제거·다양성은 결정론적 코드가 강제합니다.</td>
    <td width="33%" valign="top"><h3>🤖 에이전트 스킬</h3>Claude Code, Codex 및 50개 이상의 Agent Skills 호스트에서 쓰는 스킬 파일 하나로 검사, 데모, 브리핑을 실행합니다.</td>
    <td width="33%" valign="top"><h3>▶️ 2초 오프라인 데모</h3>API 키가 필요 없습니다. <code>uvx factpack demo</code>가 가상 기사 12건으로 가드 6개를 모두 검증합니다.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>🛡️ 결정론적 팩트 가드</h3>숫자는 값·단위·통화로 비교하고, 이름과 인용은 출처와 대조하며, 프롬프트 인젝션에 대비해 마크업을 제거합니다.</td>
    <td width="33%" valign="top"><h3>🧪 어떤 텍스트든 검사</h3>같은 가드를 CLI와 Python 함수로 제공합니다. 에이전트와 CI를 위해 JSON 출력과 종료 코드를 지원합니다.</td>
    <td width="33%" valign="top"><h3>⏪ 재현 가능한 고정 입력 평가</h3>매일의 입력을 고정해 두므로 변경 사항을 다시 돌려 재현율, 문장 감사, 블라인드 A/B로 점수를 매길 수 있습니다.</td>
  </tr>
</table>

<div align="right"><a href="#readme-top"><sub>⬆ 맨 위로</sub></a></div>

## 🔍 가드 동작 직접 보기

데모는 실제 파이프라인을 가상 기사 12건으로, 오프라인에서, API 키 없이 실행합니다. LLM 자리에는 스크립트로 짠 모델이 들어가 실제 모델이 저지르는 실수를 그대로 저지릅니다. 그 뒤의 모든 단계는 프로덕션 코드이며, 데모는 완성된 판을 확인해 각 실수가 걸러졌는지 검증합니다.

```bash
uvx factpack demo             # 약 2초. ~/.factpack/data/demo/에 전체 브리핑을 생성
uvx factpack demo --lang zh   # 같은 내용을 중국어 간체로
uvx factpack demo --open      # 같은 데모를 실행한 뒤 앱에서 읽기
```

<p align="center">
  <img src="docs/assets/demo.svg" width="760" alt="factpack demo를 실행하는 터미널: 가상 기사 12건이 9건으로 추려지고, 지어낸 숫자·틀린 헤드라인·잘못된 인용·프롬프트 인젝션이 걸러진다. 값이 같은 표기($1.2bn = $1.2 billion)는 유지된다. 가드 6개 중 6개 통과.">
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/guards-dark.png">
  <img alt="가드 적용 전후: 근거 없는 48% 이익 주장은 삭제된다. 50 bp 금리 인하를 주장하는 헤드라인은 근거가 있는 'holds its rate at 3.25%'로 교체된다. 날조된 인용은 제거된다. 보도자료에 심어진 @everyone 멘션과 링크는 걷어낸다. '$1.2bn'은 출처의 $1.2 billion과 값이 같으므로 유지된다." src="docs/assets/guards-light.png" width="100%">
</picture>

> [!NOTE]
> **현재 가드가 다루는 범위.** 게시하기 전에 모델이 쓴 모든 문장을 (모델이 아닌) 코드가 출처와 대조합니다. 숫자는 값, 종류, 통화가 모두 맞아야 합니다. `$1.2bn`은 `1.2 billion`, `12 亿`과 일치하지만, `48%`는 `48`이 아니고, `2%포인트`는 `2%`가 아니며, `$1.2bn`은 `¥1.2bn`이 아닙니다. 중국어 한자 숫자(十二亿, 三成)와 영어 숫자 단어도 읽습니다. 문장이 숫자를 어떤 지표, 증감 방향, 회사에 연결하면 출처가 그 숫자를 다른 것에 연결하고 있어서는 안 되며, 사상자 수는 출처가 같은 대상에 대해 그 숫자를 제시해야 합니다. 로마자 이름, 잘 알려진 중국어 이름(英伟达 = Nvidia), 인용문(글자 그대로)과 발언자는 출처에 나와야 합니다. 모델 출력은 일반 텍스트이며 멘션, 링크, 마크업, 코드를 포함하지 않습니다. 사실 문장에서는 원인("due to")과 발언자("X가 말했다")도 출처에 나와야 합니다. 남은 사실 문장마다 **근거**가 붙습니다. 카드 아래에 그 문장을 뒷받침하는 출처 문장을 보여 줍니다(사실 문장의 71%에 붙고, 표본 80건 중 79건이 실제로 뒷받침). 프로덕션 8일치 데이터에서 일부러 오류를 심어 보니, 0.3부터 측정한 10종류에서는 규칙이 92.4%를 잡았고, 부정과 '이미 함 ↔ 계획' 바꿔치기를 포함한 15종류 전체에서는 65.4%였습니다. 선택 사항인 의미 검사(`verify.mode: llm`)는 이런 문장을 모델에 보내 출처를 글자 그대로 인용하게 하며, 켜면 15종류 전체에서 약 86%로 추정됩니다. 아직 잡지 못하는 것은 출처가 다른 곳에서 의미를 밝히지 않고 쓴 숫자와, 출처가 누구의 숫자인지 밝히지 않을 때의 회사 바꿔치기 일부입니다([측정 방법](eval/README.en.md#guards)).

## 🧪 어떤 텍스트든 검사하기

가드는 FactPack이 쓰지 않은 텍스트에도 쓸 수 있습니다. 요약문, 뉴스레터 초안, 에이전트의 답변 같은 것들입니다. 텍스트와 함께, 그 텍스트가 요약했다고 하는 출처를 넘기면 됩니다.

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
<summary><b>에이전트와 CI용 JSON · Python</b></summary>

`--json`은 기계가 읽을 수 있는 보고서를 출력합니다. 종료 코드는 모든 문장이 통과하면 `0`, 하나라도 지적되면 `3`, 입력이 잘못되면 `1`이므로 CI와 에이전트가 이 값으로 분기할 수 있습니다.

```bash
uv run factpack check draft.md -s https://example.com/article --json
```

```python
from factpack.check import check_text

report = check_text(draft, [source_text])
report["flagged"]      # 근거 없는 숫자, 이름, 인용이 들어 있는 문장
report["clean_text"]   # 근거가 확인된 문장만 정제해 모은 텍스트
```

출처 URL은 파이프라인이 기사를 가져오는 방식 그대로 가져옵니다. 정직한 User-Agent 하나를 쓰고, robots.txt를 지키며, 공개 호스트에만 접근합니다. 숫자, 이름, 인용이 없는 주장은 판단하지 않습니다.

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

이번 릴리스 이전의 프로덕션 엔진으로 측정한 값입니다. 프로덕션 운영 47일(중국어 간체 출력), 블라인드로 라벨링한 골든 데이 8일, 표본 카드 64장에 대한 문장 감사를 기준으로 했습니다. 가드는 0.3.0에서 새로 만들어 따로 측정했습니다(프로덕션 8일치 데이터에서 오류 심기 테스트와 삭제율, 위 참조). 문장 감사는 새 가드로 아직 다시 하지 않았습니다. 신뢰 구간과 오류 유형을 담은 전체 보고서: [eval/BASELINE.en.md](eval/BASELINE.en.md).

<details>
<summary><b>주의 사항</b></summary>

- 골든 데이는 Claude 서브에이전트가 브리핑을 보지 않은 채 공개 자료(Techmeme, Wikipedia Current Events, smol AINews, 장 마감 요약)를 바탕으로 블라인드 라벨링했습니다. 문장 판정도 Claude 서브에이전트가 했습니다. 둘 다 아직 사람이 검토하지 않았으니 "실버" 라벨로 봐 주세요.
- 판정자는 작성 모델이 본 바로 그 텍스트가 아니라, 나중에 다시 가져온 기사를 봤습니다.
- 표본이 작고 신뢰 구간이 넓습니다.

</details>

## 🚀 빠른 시작

```bash
uv tool install factpack     # 또는: pipx install factpack
factpack init                # 질문 몇 개에 답하면 오늘 브리핑이 앱에서 열림
```

원하는 섹션, 나에 대한 한 줄, 브리핑 분량, 어떤 모델이 쓸지, 채팅으로도 보낼지를 물어봅니다. Enter를 누르면 제안한 값이 적용됩니다. 그다음에는:

```bash
factpack open                # 언제든 브리핑 읽기
factpack schedule install    # 매일 아침 한 편씩 쓰기
factpack init                # 답변 바꾸기
```

**모델.** 이 중 세 가지는 무료로 쓸 수 있습니다([자세히](docs/configuration.md#models), 영어):

| | 비용 | 내 뉴스가 있는 곳 |
|---|---|---|
| **Gemini** | 무료 등급, 카드 불필요. 일부 국가에서는 사용 불가 | Google. 제품 개선에 쓰일 수 있음 |
| **Ollama** | 무료, 디스크 약 8 GB 필요, 더 느림 | 내 컴퓨터 |
| **OpenRouter** | 무료 모델, 하루 약 2편 분량 | 모델 호스팅 업체 |
| **DeepSeek**, **OpenAI**, **Anthropic** | 한 편에 몇 센트 | 해당 서비스 |

macOS와 Linux(또는 어디서든 Docker)에서 Python 3.12+로 실행됩니다. 프록시 뒤에서 쓴다면 `HTTPS_PROXY`를 설정하세요.

| 날짜별 폴더 (`~/.factpack/data/out/` 안) | 내용 |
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
| `en` 영어 | 지원 | 실제 하루치를 중국어와 나란히 측정([결과](eval/README.en.md#general-editions), 영어) |
| `zh` 중국어 간체 | 프로덕션 운영 중 | 일일 발행분, 공개 베이스라인 |

어느 언어로 할지는 `factpack init`이 물어봅니다. 소스는 어떤 언어여도 됩니다. 숫자는 언어와 상관없이 값으로 대조하므로, 영어 문장의 근거를 중국어 보도자료에서 찾을 수 있습니다. 더 많은 언어 지원은 로드맵에 있습니다.

## 🧭 작동 방식

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-overview-dark.png">
  <img alt="FactPack 아키텍처: 내 컴퓨터나 CI에서 5분마다 호출되는 일일 실행이 발행 파이프라인을 돌린다. 파이프라인은 600+개 소스를 가져오고, OpenAI 호환 LLM API에 프롬프트를 보내 JSON을 받으며, 모든 초안을 가드(숫자·이름·인용)에 넘긴다. 무엇을 채팅, Markdown, RSS로 발행할지는 가드가 정한다. 날마다 고정한 입력과 전송 기록은 로컬에 저장되어 다시 돌려 볼 수 있다. 에이전트는 factpack check를 실행할 수 있고, 같은 가드 코드를 쓴다." src="docs/assets/arch-overview-light.png" width="100%">
</picture>

한 호 안에서는 모델과 코드가 번갈아 일합니다:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-edition-dark.png">
  <img alt="한 호를 두 개의 레인으로 나타낸 그림. 코드가 그날의 소스를 모아 고정하고, 모델이 클러스터를 1차 선별해 라인업을 고르고, 코드가 할당량과 중복 제거를 적용하고, 모델이 기사 전문으로 카드를 쓰고, 코드의 가드가 소스에 없는 숫자·이름·인용을 잘라낸 뒤 발행한다. 날마다 입력을 고정해 두므로 변경 사항을 그 위에서 다시 돌려 볼 수 있다." src="docs/assets/arch-edition-light.png" width="100%">
</picture>

고르고 쓰는 일은 모델이 하고, 무엇을 발행해도 되는지는 코드가 정합니다. 할당량, 다양성, 중복 제거는 편집장 모델이 답한 뒤에 강제되며, 모델이 쓰는 모든 내용에 가드가 적용됩니다. 자세한 내용: [docs/architecture.md](docs/architecture.md).

## 📬 매일 실행하기

- **전송:** `factpack daily --send`로 Discord(webhook), Telegram, Feishu, WeCom, DingTalk에 보내거나, OpenClaw를 거쳐 Discord와 WhatsApp에 보냅니다. 멱등성이 있어 두 번 보내는 일이 없습니다.
- **아카이브:** 매일의 결과를 git 저장소에 보관하고 RSS 피드, 엔티티·출처 인덱스, 주간·월간 리포트를 함께 만듭니다. Obsidian vault는 선택 사항입니다.
- **자체 유지 관리:** `factpack evolve`는 죽은 피드를 끄고, 새로 발견한 매체를 검토 대기열에 올립니다.
- **서버 불필요:** 저장소를 fork하고 키를 등록한 뒤 섹션을 고르면 GitHub Actions가 매일 아침 브리핑을 만들어 보냅니다([docs/github-actions.md](docs/github-actions.md)).
- **배포:** `factpack schedule install`(launchd 또는 systemd), Docker Compose, GitHub Actions. 재부팅·절전·네트워크 장애로 놓친 실행은 자동으로 다시 하고, `factpack doctor`가 머신 설정을 점검합니다([docs/deployment.md](docs/deployment.md)).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-daily-run-dark.png">
  <img alt="factpack run의 생명주기: 대기(prepare_at 이전) → 생성 → 보류(send_at까지) → 전송(중복 전송 없음) → 전달 완료. 생성이나 전송에 실패하면 원인에 따라 0~60분 기다렸다가 같은 단계를 다시 시도한다. give_up_at이 지나면 그날은 포기하고 채팅에 한 번 알리며 하트비트에 실패를 보낸다. 재부팅이나 네트워크 장애는 호출 몇 번을 놓칠 뿐이며, 다음 호출이 디스크의 파일에서 이어서 진행한다." src="docs/assets/arch-daily-run-light.png" width="100%">
</picture>

설정, 키, 브리핑은 이 저장소 바깥의 `~/.factpack`에 저장됩니다. 비공개 git 저장소 같은 다른 곳에 두려면 `FACTPACK_INSTANCE`에 그 폴더를 지정하세요.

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

- [ ] **출력 언어 확대.** 사실은 한 번만 검증하고, 로캘마다 번역이 아니라 그 언어로 직접 씁니다(EU 전 언어, 일본어, 한국어, …).
- [ ] **필수 보도 체크리스트.** 실적·거시경제·규제 일정을 편집장에게 공급해, 자체 평가에서 가장 크게 놓친 부분을 겨냥합니다.
- [ ] **의미 기반 클러스터링과 기사 추적.** 다국어 임베딩과 영속적인 스토리 그래프를 도입합니다. 후속 기사는 무엇이 새로운지 밝혀야 합니다.
- [ ] **모든 사실 문장에 근거.** 지금은 사실 문장의 71%에 출처 원문 문장이 붙어 있습니다. 나머지에도 붙이고, 다른 계열의 모델이 이를 검사합니다.
- [ ] **"사람들은 어떻게 생각할까?"** 어떤 기사나 질문이든, 공개 댓글에 나타난 서로 다른 견해와 각 견해를 가진 사람 수를 보여 줍니다. 공식 플랫폼 API만 사용합니다.

## ❓ 자주 묻는 질문

<details>
<summary><b>어떤 언어로 쓸 수 있나요?</b></summary>

영어와 중국어 간체입니다. 어느 쪽으로 할지는 `factpack init`이 물어봅니다. 언어마다 전용 프롬프트가 있고, 가드는 두 언어 모두에서 테스트합니다. 더 많은 언어 지원은 로드맵에 있습니다.

</details>

<details>
<summary><b>어떤 모델을 쓸 수 있고, 매일 쓰면 비용은 얼마인가요?</b></summary>

Gemini, Ollama, OpenRouter, DeepSeek, OpenAI, Anthropic이 내장되어 있고, OpenAI 방식의 API를 제공하는 서비스라면 무엇이든 됩니다. 앞의 세 가지는 무료로 쓸 수도 있습니다. 긴 브리핑 한 편은 입력 약 220k, 출력 약 60k 토큰을 쓰며, 유료 서비스의 작은 모델로는 몇 센트입니다. 짧은 브리핑은 더 적게 씁니다. FactPack 자체의 일일 브리핑은 DeepSeek로 돌아갑니다. 나머지는 해당 서비스를 흉내 낸 대역으로 테스트했을 뿐, 아직 몇 주씩 이어서 돌려 보지는 않았습니다. [테스트한 내용](docs/configuration.md#models)(영어).

</details>

<details>
<summary><b>아직 가드를 빠져나갈 수 있는 실수는 무엇인가요?</b></summary>

숫자, 이름, 인용은 결정론적으로 검사하며, 문장이나 출처가 숫자의 의미를 밝힌 경우 그 점도 대조합니다. 이런 요소가 없는 주장은 검사하지 않고, 인과 관계가 뒤집힌 것도 잡지 못합니다. 출처가 누구의 숫자인지 밝히지 않으면 회사를 바꿔치기한 것도 통과할 수 있습니다. 일부러 심은 이런 바꿔치기 중 가드가 잡은 것은 13%였습니다. 0.3.0 이전 베이스라인에서 사실 문장의 4.9%가 자기 출처로 뒷받침되지 않거나 출처와 모순됐습니다. 오류 유형은 평가 보고서에 정리되어 있습니다.

</details>

<details>
<summary><b>47일 베이스라인 지표는 어떻게 라벨링했나요?</b></summary>

골든 데이는 Claude 서브에이전트가 브리핑을 보지 않은 채 Techmeme, Wikipedia Current Events, smol AINews, 장 마감 요약을 바탕으로 블라인드 라벨링했습니다. 문장 판정도 Claude 서브에이전트가 했습니다. 어느 것도 아직 사람이 검토하지 않았으므로 실버 라벨로 봐 주세요. 표본이 작으며, 보고서에 신뢰 구간이 나와 있습니다.

</details>

<details>
<summary><b>실행하려면 셀프 호스팅 RSSHub가 꼭 필요한가요?</b></summary>

아닙니다. 808개 소스 중 710개는 RSSHub 없이 동작합니다. 나머지는 대부분 중국어 사이트이며, `rsshub.base_url`을 설정하기 전까지 꺼져 있습니다. `docker compose`를 쓰면 RSSHub도 함께 띄워 줍니다.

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

FactPack은 [RSSHub](https://github.com/DIYgod/RSSHub), [trafilatura](https://github.com/adbar/trafilatura), [feedparser](https://github.com/kurtmckee/feedparser), [httpx](https://github.com/encode/httpx), 그리고 지금도 RSS를 제공하는 매체들 덕분에 만들어졌습니다. 아키텍처 다이어그램은 [diagram-design](https://github.com/cathrynlavery/diagram-design)으로 그렸습니다.

## 📄 라이선스

코드: [Apache-2.0](LICENSE). 골든 데이 라벨: [CC BY 4.0](eval/golden/LICENSE.md).

<div align="right"><a href="#readme-top"><sub>⬆ 맨 위로</sub></a></div>
