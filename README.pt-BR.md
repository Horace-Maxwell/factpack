<a name="readme-top"></a>

[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · **Português (Brasil)**

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
  <img alt="FactPack: seu agente pessoal de notícias diárias" src="docs/assets/banner-light.png" width="100%">
</picture>

### Auto-hospedado. Escolha os temas e leia no próprio aplicativo ou no seu chat. Um modelo gratuito já basta para começar.

[![CI](https://img.shields.io/github/actions/workflow/status/Horace-Maxwell/factpack/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI)](https://github.com/Horace-Maxwell/factpack/actions/workflows/ci.yml)
[![Licença](https://img.shields.io/badge/license-Apache--2.0-2a78d6?style=for-the-badge&logo=apache&logoColor=white)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![Skill de agente](https://img.shields.io/badge/agent%20skill-Claude%20Code%20%C2%B7%20Codex-cc785c?style=for-the-badge&logo=anthropic&logoColor=white)](#-use-no-seu-agente-de-ia)

[![Demo](https://img.shields.io/badge/demo-offline%20%C2%B7%20no%20key-0b0b0b?style=flat-square)](#-veja-as-verificações-em-ação)
[![Gemini](https://img.shields.io/badge/Gemini-free%20tier-4285f4?style=flat-square&logo=googlegemini&logoColor=white)](docs/configuration.md#models)
[![Ollama](https://img.shields.io/badge/Ollama-on%20your%20computer-0b0b0b?style=flat-square&logo=ollama&logoColor=white)](docs/configuration.md#models)
[![Discord](https://img.shields.io/badge/Discord-5865f2?style=flat-square&logo=discord&logoColor=white)](docs/configuration.md#delivery)
[![Telegram](https://img.shields.io/badge/Telegram-26a5e4?style=flat-square&logo=telegram&logoColor=white)](docs/configuration.md#delivery)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-25d366?style=flat-square&logo=whatsapp&logoColor=white)](docs/configuration.md#delivery)
[![RSS](https://img.shields.io/badge/RSS%20feed-f99b39?style=flat-square&logo=rss&logoColor=white)](#-rode-todos-os-dias)

**[🚀 Início rápido](#-início-rápido)** · **[🌐 Demo ao vivo](https://horace-maxwell.github.io/factpack/)** · **[🔍 Experimente a demo](#-veja-as-verificações-em-ação)** · [🧪 Verifique qualquer texto](#-verifique-qualquer-texto) · [🤖 Skill de agente](#-use-no-seu-agente-de-ia) · [📊 Precisão](#-quão-preciso-é) · [🧭 Como funciona](#-como-funciona)

</div>

**No seu agente de IA** (Claude Code):

```
/plugin install factpack --marketplace Horace-Maxwell/factpack
```

**Codex, Cursor, Gemini CLI e outros hosts de [Agent Skills](https://agentskills.io):** `npx skills add Horace-Maxwell/factpack -g` · **Na sua máquina:** `uv tool install factpack && factpack init`

---

FactPack é um agente de boletins auto-hospedado. Você escolhe do que o seu boletim trata: o mundo, o seu país, ciência, esporte, IA, um tema seu. Ele lê centenas de fontes, escolhe o que importa e escreve uma edição curta por dia, em inglês ou chinês. Cada notícia leva às suas fontes, e uma frase cujos números, nomes ou citações não estejam nelas é cortada.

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

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/app-dark.png">
  <img alt="O aplicativo em uma tela larga: a edição do dia com as seções à esquerda; uma frase está destacada e ao lado aparece a linha da fonte, com o nome dela." src="docs/assets/app-light.png" width="100%">
</picture>

<p align="center"><sub>O aplicativo, com as notícias inventadas da demo. Uma marca segue cada frase associada a uma fonte; clique para ver essa linha.</sub></p>

<table>
  <tr>
    <td width="50%" align="center"><img src="docs/assets/app-phone.png" alt="Duas telas de celular: a edição do dia, e uma notícia com a linha da fonte aberta e seus dois dias anteriores abaixo."><br><sub><b>No celular</b>: uma edição, e uma notícia com seus dias anteriores</sub></td>
    <td width="50%" align="center"><img src="docs/assets/shot-chat.png" alt="O briefing da manhã em um canal de chat: frase de capa, versão de um minuto e a seção de IA, cada notícia com o link da fonte."><br><sub><b>No seu chat</b>, toda manhã</sub></td>
  </tr>
</table>

<details>
<summary><b>Em chinês simplificado</b></summary>
<br>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/app-zh-dark.png">
  <img alt="O mesmo aplicativo e a mesma edição em chinês simplificado." src="docs/assets/app-zh-light.png" width="100%">
</picture>
</details>

## 💡 O que dá para fazer com ele

- **Deixar do seu jeito.** `factpack init` pergunta sobre o que você quer ler, uma linha sobre você e o tamanho que a edição pode ter, e então escreve a edição de hoje. Seções, países e temas: [você quem escolhe](docs/configuration.md#sections) (em inglês).
- **Ler em um aplicativo só seu.** `factpack open` mostra no navegador todas as edições que você tem. Ele roda na sua máquina, sem conta e sem enviar nada ([guia](docs/app.md), em inglês).
- **Receber no seu chat.** A mesma edição, em versão curta, no Discord, no Telegram ou no WhatsApp toda manhã. Cada notícia traz links para as fontes.
- **Conferir um resumo feito por IA antes de publicar.** `factpack check draft.md -s <article-url>` marca cada frase cujos números, nomes ou citações a fonte não sustenta.
- **Dar ao seu agente uma etapa de checagem de fatos.** A skill do FactPack ensina o Claude Code, o Codex e outros agentes a rodar a verificação e corrigir o que ela apontar antes de responder.
- **Medir uma mudança de prompt ou de modelo.** Reexecute qualquer dia congelado no pipeline alterado e avalie recall, uma auditoria de frases e um A/B cego.

## ⚡ Por que o FactPack

Acompanhar as notícias costuma significar abrir dezenas de abas e feeds antes mesmo de começar a trabalhar. O FactPack faz essa leitura durante a noite e deixa no seu chat, de manhã, um boletim curto com links para as fontes.

| | Digest típico de IA | FactPack |
|---|---|---|
| **Temas** | os de outra pessoa | 10 seções gerais, 37 países ou um tema que você indicar |
| **Fontes** | um punhado de feeds | 808 catalogadas; feeds mortos são desativados e novos veículos são sugeridos automaticamente |
| **Seleção** | um prompt | triagem por LLM → editor-chefe LLM → cotas, diversidade e deduplicação impostas em código |
| **Números inventados** | invisíveis | a frase é cortada se os números dela não estão nos artigos citados; a edição informa quantas foram cortadas |
| **Injeção de prompt** | vale o que a página disser | o texto do artigo é passado como dado; menções, links e marcação são removidos da saída do modelo |
| **Repetições** | frequentes | deduplicação entre dias e rótulos explícitos de continuação |
| **Qualidade** | "confie em nós" | uma [avaliação publicada](eval/BASELINE.en.md), com as falhas, e uma entrada congelada para cada dia |

## ✨ Recursos

<table>
  <tr>
    <td width="33%" valign="top"><h3>📖 Aplicativo próprio</h3>Leia a versão de um minuto ou a edição inteira. Pesquise em todos os seus dias, salve ou ouça notícias, no claro ou no escuro. No celular também.</td>
    <td width="33%" valign="top"><h3>🔎 A linha por trás da frase</h3>Clique na marca depois de uma frase para ver a linha de onde ela veio e abrir a página. Se uma frase foi cortada, você vê qual e por quê.</td>
    <td width="33%" valign="top"><h3>🧵 Notícias, dia a dia</h3>Uma notícia que continua avisa, e abre no que você já leu sobre ela. Siga um nome ou assunto, ou oculte-o.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>📬 Boletim da manhã no chat</h3>Um boletim curto toda manhã no Discord, Telegram ou WhatsApp, além de Markdown, um feed RSS e um acervo em git. Nunca envia duas vezes.</td>
    <td width="33%" valign="top"><h3>📡 Centenas de fontes</h3>808 catalogadas, de agências de notícias a periódicos científicos. Suas seções decidem quais são lidas, de 50 a 400 por dia. Feeds mortos saem, novos são sugeridos.</td>
    <td width="33%" valign="top"><h3>🌐 Inglês e chinês</h3>Cada um escrito com prompts próprios, a partir de fontes em qualquer idioma.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>✂️ Cotas rígidas e sem duplicatas</h3>Os modelos escolhem e escrevem; código determinístico impõe cotas, deduplicação e diversidade antes de qualquer coisa ser publicada.</td>
    <td width="33%" valign="top"><h3>🤖 Skill de agente</h3>Um único arquivo de skill para Claude Code, Codex e 50+ hosts de Agent Skills: verificação, demo, boletim.</td>
    <td width="33%" valign="top"><h3>▶️ Demo offline em 2 segundos</h3>Sem chave de API: <code>uvx factpack demo</code> testa as 6 verificações em 12 artigos fictícios.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>🛡️ Verificações determinísticas de fatos</h3>Confere números por valor, unidade e moeda, confronta nomes e citações com as fontes e remove marcação para barrar injeção de prompt.</td>
    <td width="33%" valign="top"><h3>🧪 Verifique qualquer texto</h3>As mesmas verificações como CLI e como função Python, com saída em JSON e códigos de retorno para agentes e CI.</td>
    <td width="33%" valign="top"><h3>⏪ Avaliações reproduzíveis</h3>Congela a entrada de cada dia para você reexecutar uma mudança e avaliar recall, uma auditoria de frases e um A/B cego.</td>
  </tr>
</table>

<div align="right"><a href="#readme-top"><sub>⬆ voltar ao topo</sub></a></div>

## 🔍 Veja as verificações em ação

A demo roda o pipeline real sobre doze artigos fictícios, offline e sem chave de API. Um modelo roteirizado faz o papel do LLM e comete os mesmos erros que modelos reais cometem. Tudo o que vem depois dele é código de produção, e a demo confere a edição gerada para confirmar que cada erro foi pego.

```bash
uvx factpack demo             # cerca de 2 segundos; grava um boletim completo em ~/.factpack/data/demo/
uvx factpack demo --lang zh   # o mesmo, em chinês simplificado
uvx factpack demo --open      # o mesmo, e depois ler no aplicativo
```

<p align="center">
  <img src="docs/assets/demo.svg" width="760" alt="Um terminal rodando factpack demo: 12 artigos fictícios viram 9 notícias; um número inventado, uma manchete errada, uma citação distorcida e uma injeção de prompt são pegos; uma correspondência de valor ($1.2bn = $1.2 billion) é mantida; 6 de 6 verificações funcionaram.">
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/guards-dark.png">
  <img alt="Antes e depois das verificações: uma afirmação sem suporte sobre lucro de 48% é cortada; uma manchete que anuncia um corte de juros de 50 bp é trocada pela versão com suporte, 'holds its rate at 3.25%'; uma citação inventada é removida; uma menção @everyone e um link plantados por um comunicado de imprensa são removidos; '$1.2bn' é mantido porque equivale aos $1.2 billion da fonte." src="docs/assets/guards-light.png" width="100%">
</picture>

> [!NOTE]
> **O que as verificações cobrem hoje.** Antes de qualquer publicação, código (não um modelo) confere cada frase escrita por um modelo com as fontes. Os números precisam bater em valor, tipo e moeda: `$1.2bn` corresponde a `1.2 billion` e a `12 亿`, mas `48%` não é `48`, `2 pontos percentuais` não são `2%` e `$1.2bn` não é `¥1.2bn`; numerais chineses e números escritos por extenso em inglês também são lidos. Se a frase liga um número a uma métrica, a uma direção ou a uma empresa, a fonte não pode ligá-lo a outra, e uma contagem de vítimas exige que a fonte dê esse número para a mesma coisa. Nomes em alfabeto latino, nomes chineses conhecidos, citações (palavra por palavra) e quem falou precisam aparecer nas fontes. A saída do modelo é texto puro: sem menções, links, marcação ou código. Nas frases de fatos, uma causa ("due to") e quem falou ("X disse") também precisam estar nas fontes. Cada frase de fato que fica leva **seu comprovante**: a frase da fonte que a sustenta, mostrada abaixo do card (71% das frases de fatos têm um; 79 de 80 comprovantes conferidos sustentam a frase). Em 8 dias de produção, as regras pegaram 92,4% dos erros inseridos de propósito nos 10 tipos medidos desde a 0.3, e 65,4% em 15 tipos que incluem negações e "feito ou planejado". Uma checagem semântica opcional (`verify.mode: llm`) envia essas frases a um modelo que precisa citar a fonte palavra por palavra; com ela, cerca de 86% nos 15 tipos. Ainda passam um número que a fonte usa em outro trecho sem dizer o que é e algumas trocas de empresa quando a fonte não diz de quem é o número ([como foi medido](eval/README.en.md#guards)).

## 🧪 Verifique qualquer texto

As verificações também funcionam em textos que o FactPack não escreveu: um resumo, o rascunho de uma newsletter, a resposta de um agente. Passe o texto e as fontes que ele diz resumir.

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
<summary><b>JSON para agentes e CI · Python</b></summary>

`--json` imprime um relatório legível por máquina. O código de retorno é `0` quando todas as frases passam, `3` quando alguma é marcada e `1` para entrada inválida, então o CI e os agentes podem tomar decisões com base nele.

```bash
uv run factpack check draft.md -s https://example.com/article --json
```

```python
from factpack.check import check_text

report = check_text(draft, [source_text])
report["flagged"]      # frases com número, nome ou citação sem suporte
report["clean_text"]   # as frases com suporte, já sanitizadas
```

As URLs das fontes são baixadas do mesmo jeito que o pipeline baixa artigos: um User-Agent honesto, robots.txt respeitado e só hosts públicos. Afirmações sem números, nomes nem citações não são avaliadas.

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

Medido em 47 dias de produção (saída em chinês simplificado), 8 dias de referência (golden days) rotulados às cegas e uma auditoria de frases em 64 cards amostrados, com o motor de produção anterior a esta versão. As verificações foram refeitas na 0.3.0 e medidas à parte (erros inseridos e frases cortadas em 8 dias de produção, veja acima); a auditoria de frases ainda não foi refeita com elas. Relatório completo, com intervalos de confiança e tipos de erro: [eval/BASELINE.en.md](eval/BASELINE.en.md).

<details>
<summary><b>Ressalvas</b></summary>

- Os dias de referência foram rotulados às cegas por subagentes do Claude a partir de referências públicas (Techmeme, Wikipedia Current Events, smol AINews, resumos de fechamento de mercado), sem ver o boletim. Os julgamentos das frases também foram feitos por subagentes do Claude. Nenhum dos dois foi revisado por uma pessoa ainda: trate-os como rótulos "silver".
- Os avaliadores viram os artigos baixados de novo mais tarde, não o texto exato que o redator viu.
- As amostras são pequenas e os intervalos são largos.

</details>

## 🚀 Início rápido

```bash
uv tool install factpack     # ou: pipx install factpack
factpack init                # algumas perguntas, e a edição de hoje abre no aplicativo
```

Ele pergunta quais seções você quer, uma linha sobre você, o tamanho que a edição pode ter, qual modelo vai escrevê-la e se é para enviá-la também a um chat. Enter aceita a sugestão. Depois:

```bash
factpack open                # ler suas edições, quando quiser
factpack schedule install    # escrever uma toda manhã
factpack init                # mudar qualquer resposta
```

**O modelo.** Três destas opções podem ser usadas de graça ([detalhes](docs/configuration.md#models), em inglês):

| | Custo | Suas notícias ficam |
|---|---|---|
| **Gemini** | plano gratuito, sem cartão; não em todos os países | com o Google, que pode usá-las para melhorar os produtos dele |
| **Ollama** | grátis, cerca de 8 GB em disco, mais lento | no seu computador |
| **OpenRouter** | modelos gratuitos, o bastante para cerca de 2 edições por dia | com quem hospeda o modelo |
| **DeepSeek**, **OpenAI**, **Anthropic** | alguns centavos de dólar por edição | com o serviço |

Roda em macOS e Linux (ou em Docker, em qualquer lugar) com Python 3.12+. Atrás de um proxy, defina `HTTPS_PROXY`.

| A pasta de cada dia, em `~/.factpack/data/out/` | O que é |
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
| `en` inglês | com suporte | medido ao lado do chinês em um dia real ([resultados](eval/README.en.md#general-editions), em inglês) |
| `zh` chinês simplificado | em produção | edições diárias, a baseline publicada |

`factpack init` pergunta qual deles. As fontes podem estar em qualquer idioma: os números são comparados pelo valor entre idiomas, então uma frase em inglês pode se apoiar em um comunicado de imprensa em chinês. Mais idiomas estão no roadmap.

## 🧭 Como funciona

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-overview-dark.png">
  <img alt="Arquitetura do FactPack: na sua máquina ou no CI, uma execução diária chamada a cada 5 minutos aciona o pipeline da edição. O pipeline coleta 600+ fontes, envia prompts a uma API de LLM compatível com OpenAI e recebe JSON, e passa cada rascunho pelas verificações (números, nomes, citações), que decidem o que é publicado no chat, em Markdown e em RSS. A entrada congelada de cada dia e o registro de envios ficam salvos localmente para serem reexecutados. Seu agente pode rodar factpack check, que usa o mesmo código de verificação." src="docs/assets/arch-overview-light.png" width="100%">
</picture>

Dentro de uma edição, o modelo e o código se revezam:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-edition-dark.png">
  <img alt="Uma edição em duas raias. O código coleta as fontes do dia e as congela; o modelo faz a triagem dos agrupamentos e escolhe as matérias; o código aplica cotas e deduplicação; o modelo escreve os cards a partir dos textos completos; as verificações do código cortam qualquer número, nome ou citação que não esteja nas fontes e então publica. A entrada de cada dia fica congelada, então uma mudança pode ser reexecutada sobre ela." src="docs/assets/arch-edition-light.png" width="100%">
</picture>

Os modelos escolhem e escrevem; o código decide o que pode ser publicado. Cotas, diversidade e deduplicação são impostas depois que o modelo editor responde, e as verificações rodam sobre tudo o que um modelo escreve. Detalhes: [docs/architecture.md](docs/architecture.md).

## 📬 Rode todos os dias

- **Entrega** no Discord (webhook), no Telegram, no Feishu, no WeCom ou no DingTalk, ou no Discord e no WhatsApp via OpenClaw: `factpack daily --send`. É idempotente e nunca envia duas vezes.
- **Arquivamento** de cada dia em um repositório git, com feed RSS, índices de entidades e de fontes e relatórios semanais e mensais. Um vault do Obsidian é opcional.
- **Automanutenção:** `factpack evolve` desativa feeds mortos e coloca os veículos recém-descobertos numa fila para você revisar.
- **Sem servidor:** faça um fork, adicione sua chave, escolha suas seções e o GitHub Actions gera e envia o boletim toda manhã ([docs/github-actions.md](docs/github-actions.md)).
- **Deploy** com `factpack schedule install` (launchd ou systemd), Docker Compose ou GitHub Actions. Uma execução perdida por reinício, suspensão ou queda de rede é retomada sozinha, e `factpack doctor` verifica a máquina ([docs/deployment.md](docs/deployment.md)).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-daily-run-dark.png">
  <img alt="Ciclo de vida do factpack run: Aguardar (antes de prepare_at) → Gerar → Segurar (até send_at) → Enviar (nunca duas vezes) → Entregue. Se a geração ou o envio falhar, espera de 0 a 60 minutos conforme a causa e tenta de novo a mesma etapa. Depois de give_up_at, o dia termina em desistência, com um alerta no chat e um heartbeat de falha. Uma reinicialização ou queda de rede é só uma chamada perdida: a próxima continua a partir dos arquivos em disco." src="docs/assets/arch-daily-run-light.png" width="100%">
</picture>

Suas configurações, chaves e edições ficam em `~/.factpack`, fora deste repositório. Aponte `FACTPACK_INSTANCE` para outra pasta se quiser guardá-las em outro lugar, como um repositório git privado.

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

- [ ] **Mais idiomas de saída.** Verificar os fatos uma vez e depois escrever de forma nativa para cada idioma (todos os idiomas da UE, japonês, coreano, …).
- [ ] **Checklist de cobertura obrigatória.** Calendários de balanços, de indicadores macroeconômicos e de decisões regulatórias alimentam o editor, mirando nas maiores falhas da nossa própria avaliação.
- [ ] **Clustering semântico e acompanhamento de notícias.** Embeddings multilíngues e um grafo persistente de notícias; uma continuação precisa dizer o que há de novo.
- [ ] **Evidência para cada frase factual.** Hoje 71% trazem a frase da fonte; as demais também devem trazer, verificadas por uma segunda família de modelos.
- [ ] **"O que as pessoas acham?"** Para qualquer notícia ou pergunta: as diferentes opiniões nos comentários públicos e quantas pessoas defendem cada uma, usando apenas APIs oficiais das plataformas.

## ❓ Perguntas frequentes

<details>
<summary><b>Em quais idiomas ele escreve?</b></summary>

Inglês e chinês simplificado: `factpack init` pergunta qual. Cada um tem seus próprios prompts, e as verificações são testadas nos dois. Mais idiomas estão no roadmap.

</details>

<details>
<summary><b>Quais modelos funcionam e quanto custa o uso diário?</b></summary>

Gemini, Ollama, OpenRouter, DeepSeek, OpenAI e Anthropic já vêm integrados, e qualquer serviço com uma API no estilo da OpenAI funciona. Os três primeiros podem sair de graça. Uma edição longa usa cerca de 220k tokens de entrada e 60k de saída, alguns centavos de dólar com os modelos pequenos dos serviços pagos; uma curta usa menos. A edição diária do próprio FactPack roda na DeepSeek. Os outros foram testados contra simulações dos serviços, ainda não por semanas a fio: [o que foi testado](docs/configuration.md#models) (em inglês).

</details>

<details>
<summary><b>Que erros ainda podem passar pelas verificações?</b></summary>

Números, nomes e citações são verificados de forma determinística, assim como o que um número descreve quando a frase ou a fonte diz. Uma afirmação sem nada disso não é verificada, nem uma relação de causa invertida. Uma empresa errada também passa quando a fonte não diz de quem é o número: as verificações pegaram 13% dessas trocas inseridas de propósito. Na baseline (anterior à 0.3.0), 4.9% das frases factuais não tinham suporte nas próprias fontes ou eram contraditas por elas; o relatório de avaliação lista os tipos de erro.

</details>

<details>
<summary><b>Como foram rotuladas as métricas da baseline de 47 dias?</b></summary>

Os dias de referência foram rotulados às cegas por subagentes do Claude a partir do Techmeme, do Wikipedia Current Events, do smol AINews e de resumos de fechamento de mercado, sem ver o boletim. Os julgamentos das frases também foram feitos por subagentes do Claude. Nada disso foi revisado por uma pessoa ainda, então trate esses rótulos como silver. As amostras são pequenas; o relatório traz intervalos de confiança.

</details>

<details>
<summary><b>Preciso de um RSSHub auto-hospedado para rodar?</b></summary>

Não. 710 das 808 fontes funcionam sem ele. As demais, a maioria sites chineses, ficam desativadas até você definir `rsshub.base_url`; o `docker compose` sobe um para você.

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

O FactPack se apoia no [RSSHub](https://github.com/DIYgod/RSSHub), no [trafilatura](https://github.com/adbar/trafilatura), no [feedparser](https://github.com/kurtmckee/feedparser) e no [httpx](https://github.com/encode/httpx), e nos veículos que ainda oferecem RSS. Os diagramas de arquitetura foram feitos com [diagram-design](https://github.com/cathrynlavery/diagram-design).

## 📄 Licença

Código: [Apache-2.0](LICENSE). Rótulos dos dias de referência: [CC BY 4.0](eval/golden/LICENSE.md).

<div align="right"><a href="#readme-top"><sub>⬆ voltar ao topo</sub></a></div>
