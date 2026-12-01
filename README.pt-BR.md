<a name="readme-top"></a>

[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · **Português (Brasil)**

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
  <img alt="FactPack: o boletim de notícias com IA que publica a própria taxa de erro" src="docs/assets/banner-light.png" width="100%">
</picture>

### Os modelos escrevem o rascunho. Código determinístico decide o que é publicado.

[![CI](https://img.shields.io/github/actions/workflow/status/Horace-Maxwell/factpack/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI)](https://github.com/Horace-Maxwell/factpack/actions/workflows/ci.yml)
[![Licença](https://img.shields.io/badge/license-Apache--2.0-2a78d6?style=for-the-badge&logo=apache&logoColor=white)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![uv](https://img.shields.io/badge/built%20with-uv-de5fe9?style=for-the-badge&logo=uv&logoColor=white)](https://github.com/astral-sh/uv)
[![Demo](https://img.shields.io/badge/demo-offline%20%C2%B7%20no%20key-0b0b0b?style=for-the-badge)](#-veja-as-verificações-em-ação)
[![Skill de agente](https://img.shields.io/badge/agent%20skill-Claude%20Code%20%C2%B7%20Codex-cc785c?style=for-the-badge&logo=anthropic&logoColor=white)](#-use-no-seu-agente-de-ia)
[![Fontes](https://img.shields.io/badge/sources-627-eb6834?style=for-the-badge&logo=rss&logoColor=white)](src/factpack/defaults)

[![Frases factuais sem suporte](https://img.shields.io/badge/unsupported%20facts-4.9%25-e34948?style=flat-square)](eval/BASELINE.en.md)
[![Recall de eventos obrigatórios](https://img.shields.io/badge/must--cover%20recall-64.7%25-eda100?style=flat-square)](eval/BASELINE.en.md)
[![Verificações](https://img.shields.io/badge/guards-numbers%20%C2%B7%20quotes%20%C2%B7%20injection-2a78d6?style=flat-square)](#-veja-as-verificações-em-ação)
[![Replay](https://img.shields.io/badge/evals-frozen--input%20replay-6250d6?style=flat-square)](#-meça-cada-mudança)
[![Saída](https://img.shields.io/badge/output-%E4%B8%AD%E6%96%87%20%C2%B7%20English%20%28preview%29-1baf7a?style=flat-square)](#-idiomas-de-saída)

[![DeepSeek](https://img.shields.io/badge/DeepSeek-default-4d6bfe?style=flat-square&logo=deepseek&logoColor=white)](docs/configuration.md#secrets)
[![OpenRouter](https://img.shields.io/badge/OpenRouter-built--in-94a3b8?style=flat-square&logo=openrouter&logoColor=white)](docs/configuration.md#using-another-llm-provider)
[![Compatível com OpenAI](https://img.shields.io/badge/any-OpenAI--compatible%20API-555?style=flat-square)](docs/configuration.md#using-another-llm-provider)
[![Discord](https://img.shields.io/badge/Discord-5865f2?style=flat-square&logo=discord&logoColor=white)](docs/configuration.md#delivery)
[![Telegram](https://img.shields.io/badge/Telegram-26a5e4?style=flat-square&logo=telegram&logoColor=white)](docs/configuration.md#delivery)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-25d366?style=flat-square&logo=whatsapp&logoColor=white)](docs/configuration.md#delivery)
[![Markdown](https://img.shields.io/badge/Markdown-000?style=flat-square&logo=markdown&logoColor=white)](#-início-rápido)
[![RSS](https://img.shields.io/badge/RSS%20feed-f99b39?style=flat-square&logo=rss&logoColor=white)](#-rode-todos-os-dias)
[![Obsidian](https://img.shields.io/badge/Obsidian-7c3aed?style=flat-square&logo=obsidian&logoColor=white)](#-rode-todos-os-dias)

**[🚀 Início rápido](#-início-rápido)** · **[🔍 Experimente a demo](#-veja-as-verificações-em-ação)** · [🧪 Verifique qualquer texto](#-verifique-qualquer-texto) · [🤖 Skill de agente](#-use-no-seu-agente-de-ia) · [📊 Precisão](#-quão-preciso-é) · [🧭 Como funciona](#-como-funciona)

</div>

**No seu agente de IA** (Claude Code):

```
/plugin install factpack --marketplace Horace-Maxwell/factpack
```

**Codex, Cursor, Gemini CLI e outros hosts de [Agent Skills](https://agentskills.io):** `npx skills add Horace-Maxwell/factpack -g` · **Na sua máquina:** `git clone https://github.com/Horace-Maxwell/factpack && cd factpack && uv run factpack demo`

---

O FactPack é um pipeline em Python auto-hospedado que lê ~408 fontes por padrão (627 catalogadas) e escreve um boletim diário curto por menos de US$1 por dia. Os modelos escolhem e escrevem; o código impõe cotas e deduplicação, confere cada número e cada citação com os artigos usados como fonte e remove links e marcação da saída do modelo. A entrada de cada dia fica congelada, então qualquer mudança pode ser reexecutada sobre as mesmas notícias e avaliada, e a taxa de erro é publicada. As mesmas verificações também funcionam como ferramenta independente: `factpack check` confere qualquer texto escrito por IA com as fontes dele.

<details>
<summary><kbd>Sumário</kbd></summary>

- [📸 Capturas de tela](#-capturas-de-tela)
- [💡 O que dá para fazer com ele](#-o-que-dá-para-fazer-com-ele)
- [⚡ Por que o FactPack](#-por-que-o-factpack)
- [✨ Recursos](#-recursos)
- [🔍 Veja as verificações em ação](#-veja-as-verificações-em-ação)
- [🧪 Verifique qualquer texto](#-verifique-qualquer-texto)
- [🤖 Use no seu agente de IA](#-use-no-seu-agente-de-ia)
- [📊 Quão preciso é?](#-quão-preciso-é)
- [🚀 Início rápido](#-início-rápido)
- [🌐 Idiomas de saída](#-idiomas-de-saída)
- [🧭 Como funciona](#-como-funciona)
- [📬 Rode todos os dias](#-rode-todos-os-dias)
- [🔬 Meça cada mudança](#-meça-cada-mudança)
- [📍 Roadmap](#-roadmap)
- [❓ Perguntas frequentes](#-perguntas-frequentes)
- [🤝 Como contribuir](#-como-contribuir)

</details>

## 📸 Capturas de tela

<table>
  <tr>
    <td width="50%" align="center"><img src="docs/assets/shot-chat.png" alt="O boletim da manhã como chega a um canal de chat: linha de capa, versão de um minuto com quatro notícias e depois a seção de IA, cada notícia com o link da fonte."><br><sub><b>No seu chat</b>, toda manhã</sub></td>
    <td width="50%" align="center"><img src="docs/assets/shot-edition.png" alt="A edição completa em Markdown: versão de um minuto e depois cards com uma citação literal, texto, por que importa, próximos passos e as fontes que confirmam a notícia."><br><sub><b>A edição completa</b>, cada card com suas fontes</sub></td>
  </tr>
</table>

<p align="center"><sub>Boletim para chat e edição completa em Markdown, gerados pela demo a partir de notícias fictícias.</sub></p>

<details>
<summary><b>Mais capturas de tela</b> (o aviso de frase cortada e a edição em chinês)</summary>
<br>
<p align="center"><img src="docs/assets/shot-edition-finance.png" width="70%" alt="Seção de mercados: uma manchete que as verificações substituíram por 'Bank of Valdoria holds its rate at 3.25%' e um card da Arden Motors cujo rodapé informa uma frase cortada porque o número dela não está em nenhuma fonte."></p>
<p align="center"><sub>O rodapé do card avisa quando as verificações cortam uma frase: aqui, um número de lucro que não aparece em nenhuma das fontes.</sub></p>
<table>
  <tr>
    <td width="50%" align="center"><img src="docs/assets/shot-chat-zh.png" alt="O mesmo boletim em chinês simplificado, entregue a um canal de chat."></td>
    <td width="50%" align="center"><img src="docs/assets/shot-edition-zh.png" alt="A edição completa em Markdown, em chinês simplificado."></td>
  </tr>
</table>
<p align="center"><sub>A mesma demo com <code>--lang zh</code>: a instância de produção roda em chinês simplificado.</sub></p>
</details>

## 💡 O que dá para fazer com ele

- **Receber um boletim matinal que você consegue conferir.** `factpack daily --send` publica um boletim curto no Discord, no Telegram ou no WhatsApp. Cada notícia traz links para as fontes, e todo número está nelas.
- **Conferir um resumo feito por IA antes de publicar.** `factpack check draft.md -s <article-url>` marca cada frase cujos números ou citações não estão na fonte.
- **Dar ao seu agente uma etapa de checagem de fatos.** A skill do FactPack ensina o Claude Code, o Codex e outros agentes a rodar a verificação e corrigir o que ela apontar antes de responder.
- **Medir uma mudança de prompt ou de modelo.** Reexecute qualquer dia congelado no pipeline alterado e avalie recall, uma auditoria de frases e um A/B cego.

## ⚡ Por que o FactPack

A maioria dos boletins de notícias com IA esconde os erros atrás de um texto fluente. O FactPack deixa com código determinístico a decisão do que é publicado, publica a taxa de erro medida em 47 dias e congela a entrada de cada dia para você poder medir cada mudança.

| | Digest típico de IA | FactPack |
|---|---|---|
| **Fontes** | um punhado de feeds | 627 catalogadas; feeds mortos são desativados e novos veículos são sugeridos automaticamente |
| **Seleção** | um prompt | triagem por LLM → editor-chefe LLM → cotas, diversidade e deduplicação impostas em código |
| **Números inventados** | invisíveis | a frase é cortada se os números dela não estão nos artigos citados; a edição informa quantas foram cortadas |
| **Injeção de prompt** | vale o que a página disser | o texto do artigo é passado como dado; menções, links e marcação são removidos da saída do modelo |
| **Repetições** | frequentes | deduplicação entre dias e rótulos explícitos de continuação |
| **Qualidade** | "confie em nós" | uma [avaliação publicada](eval/BASELINE.en.md), com as falhas, e uma entrada congelada para cada dia |

## ✨ Recursos

<table>
  <tr>
    <td width="33%" valign="top"><h3>🛡️ Verificações determinísticas de fatos</h3>Confere números pelo valor, rastreia citações até as fontes e remove marcação para barrar injeção de prompt.</td>
    <td width="33%" valign="top"><h3>✂️ Edição imposta por código</h3>Os modelos escolhem e escrevem; código determinístico impõe cotas, deduplicação e diversidade antes de qualquer coisa ser publicada.</td>
    <td width="33%" valign="top"><h3>🧪 Verifique qualquer texto</h3>As mesmas verificações como CLI e como função Python, com saída em JSON e códigos de retorno para agentes e CI.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>🤖 Skill de agente</h3>Um único arquivo de skill para Claude Code, Codex e 50+ hosts de Agent Skills: verificação, demo, boletim.</td>
    <td width="33%" valign="top"><h3>⏪ Replay com entrada congelada</h3>Congela a entrada de cada dia para você reexecutar uma mudança e avaliar recall, uma auditoria de frases e um A/B cego.</td>
    <td width="33%" valign="top"><h3>📡 Catálogo de 627 fontes</h3>~408 fontes ativas por padrão, ~485 com um RSSHub auto-hospedado, e o catálogo se mantém sozinho.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>📬 Entrega multicanal</h3>Discord, Telegram, WhatsApp, Markdown, um feed RSS e um acervo em git. Idempotente: nunca envia duas vezes.</td>
    <td width="33%" valign="top"><h3>🌐 Dois idiomas de saída</h3>Chinês simplificado em produção, inglês em versão prévia; fontes em qualquer idioma.</td>
    <td width="33%" valign="top"><h3>▶️ Demo offline em 2 segundos</h3>Sem chave de API: <code>uv run factpack demo</code> testa as 6 verificações em 12 artigos fictícios.</td>
  </tr>
</table>

<div align="right"><a href="#readme-top"><sub>⬆ voltar ao topo</sub></a></div>

## 🔍 Veja as verificações em ação

A demo roda o pipeline real sobre doze artigos fictícios, offline e sem chave de API. Um modelo roteirizado faz o papel do LLM e comete os mesmos erros que modelos reais cometem. Tudo o que vem depois dele é código de produção, e a demo confere a edição gerada para confirmar que cada erro foi pego.

```bash
git clone https://github.com/Horace-Maxwell/factpack && cd factpack
uv run factpack demo             # cerca de 2 segundos; grava um boletim completo em data/demo/
uv run factpack demo --lang zh   # o mesmo, em chinês simplificado
```

<p align="center">
  <img src="docs/assets/demo.svg" width="760" alt="Um terminal rodando factpack demo: 12 artigos fictícios viram 9 notícias; um número inventado, uma manchete errada, uma citação distorcida e uma injeção de prompt são pegos; uma correspondência de valor ($1.2bn = $1.2 billion) é mantida; 6 de 6 verificações funcionaram.">
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/guards-dark.png">
  <img alt="Antes e depois das verificações: uma afirmação sem suporte sobre lucro de 48% é cortada; uma manchete que anuncia um corte de juros de 50 bp é trocada pela versão com suporte, 'holds its rate at 3.25%'; uma citação inventada é removida; uma menção @everyone e um link plantados por um comunicado de imprensa são removidos; '$1.2bn' é mantido porque equivale aos $1.2 billion da fonte." src="docs/assets/guards-light.png" width="100%">
</picture>

> [!NOTE]
> **O que as verificações cobrem hoje.** Os números de todos os campos escritos (manchete, lide, corpo, TL;DR, comentário final) precisam aparecer no material citado, comparados pelo valor, então `$1.2bn` corresponde a `1.2 billion` e a `12 亿`. As citações precisam ser rastreáveis até a fonte. A saída do modelo é texto puro: sem menções, links, marcação ou código. As demais afirmações ainda não são verificadas frase a frase: uma relação de causa invertida, ou uma declaração atribuída à empresa errada, ainda passa. Por isso a taxa de erro publicada é 4.9%, e não 0.

## 🧪 Verifique qualquer texto

As verificações também funcionam em textos que o FactPack não escreveu: um resumo, o rascunho de uma newsletter, a resposta de um agente. Passe o texto e as fontes que ele diz resumir.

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
<summary><b>JSON para agentes e CI · Python</b></summary>

`--json` imprime um relatório legível por máquina. O código de retorno é `0` quando todas as frases passam, `3` quando alguma é marcada e `1` para entrada inválida, então o CI e os agentes podem tomar decisões com base nele.

```bash
uv run factpack check draft.md -s https://example.com/article --json
```

```python
from factpack.check import check_text

report = check_text(draft, [source_text])
report["flagged"]      # frases com número ou citação sem suporte
report["clean_text"]   # as frases com suporte, já sanitizadas
```

As URLs das fontes são baixadas do mesmo jeito que o pipeline baixa artigos: um User-Agent honesto, robots.txt respeitado e só hosts públicos. Afirmações sem números nem citações não são avaliadas.

</details>

## 🤖 Use no seu agente de IA

O FactPack vem com uma [Agent Skill](skills/factpack/SKILL.md): ela ensina o seu agente a salvar um rascunho, rodar `factpack check` contra as fontes, corrigir ou remover cada frase marcada e repetir até a verificação passar. Ela também sabe rodar a demo e gerar o boletim.

| Agente | Instalação |
|---|---|
| Claude Code | `/plugin install factpack --marketplace Horace-Maxwell/factpack` |
| Codex, Cursor, Gemini CLI, Copilot e outros hosts de Agent Skills | `npx skills add Horace-Maxwell/factpack -g` |
| Qualquer coisa que rode comandos de shell | `uvx --from git+https://github.com/Horace-Maxwell/factpack factpack check …` |

Depois, é só pedir com suas palavras: *"Confira este resumo com estes três links antes de eu publicar."*

<div align="right"><a href="#readme-top"><sub>⬆ voltar ao topo</sub></a></div>

## 📊 Quão preciso é?

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/scoreboard-dark.png">
  <img alt="Baseline publicada: recall de eventos obrigatórios 64.7% (meta 85%), frases factuais sem suporte 4.9% (meta 2%), notícias de fonte única 53% (meta 35%), repetições sem rótulo 0.6 por dia (meta 0), edições no horário 44 de 47 (meta 47 de 47)." src="docs/assets/scoreboard-light.png" width="100%">
</picture>

| Métrica | Baseline | Meta |
|---|---|---|
| Eventos obrigatórios noticiados no mesmo dia | 64.7% (51 eventos) | ≥ 85% |
| Frases factuais sem suporte nas próprias fontes | 4.9% (185 frases) | ≤ 2% |
| Notícias apoiadas em uma única fonte | 53% | ≤ 35% |
| Repetições entre dias sem rótulo | 0.6 / dia | 0 |
| Edições no horário | 44 / 47 | 47 / 47 |

Medido em 47 dias de produção (saída em chinês simplificado), 8 dias de referência (golden days) rotulados às cegas e uma auditoria de frases em 64 cards amostrados, com o motor de produção anterior a esta versão. A checagem de números mais rigorosa desta versão ainda não foi medida de novo. Relatório completo, com intervalos de confiança e tipos de erro: [eval/BASELINE.en.md](eval/BASELINE.en.md).

<details>
<summary><b>Ressalvas</b></summary>

- Os dias de referência foram rotulados às cegas por subagentes do Claude a partir de referências públicas (Techmeme, Wikipedia Current Events, smol AINews, resumos de fechamento de mercado), sem ver o boletim. Os julgamentos das frases também foram feitos por subagentes do Claude. Nenhum dos dois foi revisado por uma pessoa ainda: trate-os como rótulos "silver".
- Os avaliadores viram os artigos baixados de novo mais tarde, não o texto exato que o redator viu.
- As amostras são pequenas e os intervalos são largos.

</details>

## 🚀 Início rápido

```bash
git clone https://github.com/Horace-Maxwell/factpack && cd factpack
uv sync
export FACTPACK_DEEPSEEK_API_KEY=sk-...   # ou qualquer provedor compatível com OpenAI, veja docs/configuration.md
uv run factpack status                    # o que está configurado: chave, fontes, RSSHub, destinos de entrega
uv run factpack daily                     # gera o boletim de hoje em data/out/<date>/ (nada é enviado)
```

Roda em macOS e Linux (ou em Docker, em qualquer lugar) com Python 3.12+. Uma execução leva alguns minutos e usa cerca de 220k tokens de entrada e 60k de saída, bem menos de US$1 por dia nos preços da DeepSeek. Atrás de um proxy, defina `HTTPS_PROXY`.

| Saída em `data/out/<date>/` | O que é |
|---|---|
| `digest.json` | a edição estruturada canônica |
| `<date>-早报.md` / `<date>-brief.md` | a edição completa em Markdown (chinês / inglês) |
| `discord.txt` | a versão curta para chat |
| `pool.json.gz` | a entrada congelada, para replays |

<details>
<summary><b>Com Docker Compose (inclui RSSHub)</b></summary>

```bash
cp .env.example .env               # chave de API, credenciais de entrega
cp -r instance.example instance    # defina rsshub.base_url: http://rsshub:1200 e paths.data_dir: /data
docker compose run --rm factpack daily            # só gera
docker compose run --rm factpack daily --send     # gera e entrega
```

Cerca de 100 fontes precisam de um [RSSHub](https://github.com/DIYgod/RSSHub) auto-hospedado e ficam desativadas até você definir `rsshub.base_url`. Veja [docs/deployment.md](docs/deployment.md).

</details>

## 🌐 Idiomas de saída

| `output.language` | Status | O que está coberto |
|---|---|---|
| `zh` chinês simplificado | produção, padrão | 47 dias de edições diárias, a baseline publicada |
| `en` inglês | versão prévia | renderizador, verificações e demo; ainda não medido em dias de produção |

Defina nas configurações da sua instância (`output: {language: en}`). As fontes podem estar em qualquer idioma: os números são comparados pelo valor entre idiomas, então uma frase em inglês pode se apoiar em um comunicado de imprensa em chinês. Mais idiomas são o item #1 do roadmap.

## 🧭 Como funciona

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/pipeline-dark.png">
  <img alt="Pipeline: coletar (627 fontes, filtro de atualidade e deduplicação entre dias, pool diário congelado) → selecionar (clustering, triagem por LLM, editor-chefe LLM, cotas impostas em código) → escrever (texto completo, redatores de cards LLM, verificações de números, citações e marcação, capa e comentário) → publicar (digest.json, entrega no chat, Markdown, acervo em git, RSS). Um loop de avaliação reexecuta qualquer dia congelado em um pipeline alterado e dá uma nota." src="docs/assets/pipeline-light.png" width="100%">
</picture>

Os modelos escolhem e escrevem; o código decide o que pode ser publicado. Cotas, diversidade e deduplicação são impostas depois que o modelo editor responde, e as verificações rodam sobre tudo o que um modelo escreve. Detalhes: [docs/architecture.md](docs/architecture.md).

## 📬 Rode todos os dias

- **Entrega** no Discord (webhook), no Telegram, ou no Discord e no WhatsApp via OpenClaw: `factpack daily --send`. É idempotente e nunca envia duas vezes.
- **Arquivamento** de cada dia em um repositório git, com feed RSS, índices de entidades e de fontes e relatórios semanais e mensais. Um vault do Obsidian é opcional.
- **Automanutenção:** `factpack evolve` desativa feeds mortos e coloca os veículos recém-descobertos numa fila para você revisar.
- **Deploy** com Docker Compose, ou com a configuração reforçada de macOS/launchd que a instância de produção usa ([docs/deployment.md](docs/deployment.md)).

Suas configurações, destinos de entrega e o estado do evolve ficam em um diretório de instância privado, fora deste repositório:

```bash
cp -r instance.example ~/my-factpack && export FACTPACK_INSTANCE=~/my-factpack
```

## 🔬 Meça cada mudança

```bash
uv run factpack replay --date <a-day-you-ran> --out eval/runs/my-idea --label "my idea"   # mesmas notícias, pipeline novo
uv run factpack eval metrics eval/runs/my-idea                                       # qualidade e custo
uv run factpack eval recall eval/runs/my-idea --golden eval/golden                   # recall de eventos obrigatórios
uv run factpack eval pairwise-prepare --a eval/runs/main --b eval/runs/my-idea --out eval/runs/ab   # A/B cego
```

`factpack daily` salva um pool congelado para cada dia em que roda, então você pode reexecutar os seus próprios dias. Os dias de referência publicados vêm da instância privada do mantenedor, por isso os pools deles não são públicos; rotule os seus dias do mesmo jeito para medir o recall ([eval/README.en.md](eval/README.en.md)).

<div align="right"><a href="#readme-top"><sub>⬆ voltar ao topo</sub></a></div>

## 📍 Roadmap

- [ ] **Mais idiomas de saída.** Verificar os fatos uma vez e depois escrever de forma nativa para cada idioma (todos os idiomas da UE, japonês, coreano, …), e medir o inglês em dias de produção.
- [ ] **Checklist de cobertura obrigatória.** Calendários de balanços, de indicadores macroeconômicos e de decisões regulatórias alimentam o editor, mirando nas maiores falhas da nossa própria avaliação.
- [ ] **Clustering semântico e acompanhamento de notícias.** Embeddings multilíngues e um grafo persistente de notícias; uma continuação precisa dizer o que há de novo.
- [ ] **Evidência por frase.** Cada frase traz um trecho literal da fonte, verificado por uma segunda família de modelos.
- [ ] **"O que as pessoas acham?"** Para qualquer notícia ou pergunta: as diferentes opiniões nos comentários públicos e quantas pessoas defendem cada uma, usando apenas APIs oficiais das plataformas.
- [ ] **Deploy agendado via GitHub Actions e um acervo web pesquisável.**

## ❓ Perguntas frequentes

<details>
<summary><b>O FactPack gera saída em inglês ou em outros idiomas?</b></summary>

Em inglês, sim, como versão prévia: defina `output.language: en`. O renderizador, as verificações e a demo já dão suporte, mas o inglês ainda não foi medido em dias de produção. O chinês simplificado é o padrão em produção. Mais idiomas são o item #1 do roadmap.

</details>

<details>
<summary><b>Quais modelos funcionam e quanto custa o uso diário?</b></summary>

DeepSeek por padrão: modelos flash para a triagem e os cards, um modelo pro para o editor. Funciona qualquer modelo compatível com OpenAI que tenha modo JSON; endpoints da OpenRouter e da OpenAI já vêm integrados. Uma execução usa cerca de 220k tokens de entrada e 60k de saída, bem menos de US$1 por dia nos preços da DeepSeek.

</details>

<details>
<summary><b>Que erros ainda podem passar pelas verificações?</b></summary>

Números e citações são verificados de forma determinística. As demais afirmações ainda não, então uma relação de causa invertida ou uma declaração atribuída à empresa errada pode passar. Na baseline, 4.9% das frases factuais não tinham suporte nas próprias fontes ou eram contraditas por elas; o relatório de avaliação lista os tipos de erro.

</details>

<details>
<summary><b>Como foram rotuladas as métricas da baseline de 47 dias?</b></summary>

Os dias de referência foram rotulados às cegas por subagentes do Claude a partir do Techmeme, do Wikipedia Current Events, do smol AINews e de resumos de fechamento de mercado, sem ver o boletim. Os julgamentos das frases também foram feitos por subagentes do Claude. Nada disso foi revisado por uma pessoa ainda, então trate esses rótulos como silver. As amostras são pequenas; o relatório traz intervalos de confiança.

</details>

<details>
<summary><b>Preciso de um RSSHub auto-hospedado para rodar?</b></summary>

Não. Cerca de 408 fontes funcionam de cara. Umas 100 a mais precisam do RSSHub e ficam desativadas até você definir `rsshub.base_url`; o `docker compose` sobe um para você.

</details>

<details>
<summary><b>Por que o modelo da demo é roteirizado?</b></summary>

Para rodar em qualquer lugar em dois segundos, sem chave, dar sempre o mesmo resultado e cometer erros conhecidos que você vê sendo pegos. Todos os veículos, empresas, pessoas e lugares da demo são fictícios.

</details>

<details>
<summary><b>Ele respeita os veículos? É recomendação de investimento?</b></summary>

Um User-Agent honesto, robots.txt respeitado nas páginas de artigos, limites de concorrência por host e `Retry-After` respeitado; a decodificação de links do Google News e as fontes da SEC são opcionais (opt-in). E não, não é recomendação de investimento: ele resume o que foi noticiado e traz links para as fontes.

</details>

## 🤝 Como contribuir

Issues e PRs são bem-vindos; veja o [CONTRIBUTING.md](CONTRIBUTING.md) e, se você trabalha com um agente de programação, o [AGENTS.md](AGENTS.md). Mudanças em seleção, prompts, clustering ou grounding devem vir acompanhadas de uma rodada de avaliação, para sabermos se elas ajudam, e o `factpack demo` precisa continuar reportando 6/6.

<a href="https://github.com/Horace-Maxwell/factpack/graphs/contributors"><img src="https://contrib.rocks/image?repo=Horace-Maxwell/factpack" alt="Contribuidores"></a>

## ⭐ Histórico de estrelas

Dê uma estrela no repositório para acompanhar o suporte a mais idiomas e os próximos relatórios de taxa de erro.

<a href="https://star-history.com/#Horace-Maxwell/factpack&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=Horace-Maxwell/factpack&type=Date&theme=dark">
    <img alt="Gráfico do histórico de estrelas" src="https://api.star-history.com/svg?repos=Horace-Maxwell/factpack&type=Date" width="600">
  </picture>
</a>

## 🙏 Agradecimentos

O FactPack se apoia no [RSSHub](https://github.com/DIYgod/RSSHub), no [trafilatura](https://github.com/adbar/trafilatura), no [feedparser](https://github.com/kurtmckee/feedparser) e no [httpx](https://github.com/encode/httpx), e nos veículos que ainda oferecem RSS.

## 📄 Licença

Código: [Apache-2.0](LICENSE). Rótulos dos dias de referência: [CC BY 4.0](eval/golden/LICENSE.md).

<div align="right"><a href="#readme-top"><sub>⬆ voltar ao topo</sub></a></div>
