<a name="readme-top"></a>

[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · **Deutsch** · [Português (Brasil)](README.pt-BR.md)

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
  <img alt="FactPack: dein persönlicher Agent für das tägliche Nachrichtenbriefing" src="docs/assets/banner-light.png" width="100%">
</picture>

### Selbst gehosteter Briefing-Agent für Discord, Telegram und WhatsApp, für unter 1 US-Dollar am Tag.

[![CI](https://img.shields.io/github/actions/workflow/status/Horace-Maxwell/factpack/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI)](https://github.com/Horace-Maxwell/factpack/actions/workflows/ci.yml)
[![Lizenz](https://img.shields.io/badge/license-Apache--2.0-2a78d6?style=for-the-badge&logo=apache&logoColor=white)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![uv](https://img.shields.io/badge/built%20with-uv-de5fe9?style=for-the-badge&logo=uv&logoColor=white)](https://github.com/astral-sh/uv)
[![Demo](https://img.shields.io/badge/demo-offline%20%C2%B7%20no%20key-0b0b0b?style=for-the-badge)](#-die-kontrollen-in-aktion)
[![Agent-Skill](https://img.shields.io/badge/agent%20skill-Claude%20Code%20%C2%B7%20Codex-cc785c?style=for-the-badge&logo=anthropic&logoColor=white)](#-in-deinem-ki-agenten-nutzen)
[![Quellen](https://img.shields.io/badge/sources-627-eb6834?style=for-the-badge&logo=rss&logoColor=white)](src/factpack/defaults)

[![Nicht belegte Faktensätze](https://img.shields.io/badge/unsupported%20facts-4.9%25-e34948?style=flat-square)](eval/BASELINE.en.md)
[![Recall bei Pflichtereignissen](https://img.shields.io/badge/must--cover%20recall-64.7%25-eda100?style=flat-square)](eval/BASELINE.en.md)
[![Kontrollen](https://img.shields.io/badge/guards-numbers%20%C2%B7%20quotes%20%C2%B7%20injection-2a78d6?style=flat-square)](#-die-kontrollen-in-aktion)
[![Replay](https://img.shields.io/badge/evals-frozen--input%20replay-6250d6?style=flat-square)](#-jede-änderung-messen)
[![Ausgabe](https://img.shields.io/badge/output-%E4%B8%AD%E6%96%87%20%C2%B7%20English%20%28preview%29-1baf7a?style=flat-square)](#-ausgabesprachen)

[![DeepSeek](https://img.shields.io/badge/DeepSeek-default-4d6bfe?style=flat-square&logo=deepseek&logoColor=white)](docs/configuration.md#secrets)
[![OpenRouter](https://img.shields.io/badge/OpenRouter-built--in-94a3b8?style=flat-square&logo=openrouter&logoColor=white)](docs/configuration.md#using-another-llm-provider)
[![OpenAI-kompatibel](https://img.shields.io/badge/any-OpenAI--compatible%20API-555?style=flat-square)](docs/configuration.md#using-another-llm-provider)
[![Discord](https://img.shields.io/badge/Discord-5865f2?style=flat-square&logo=discord&logoColor=white)](docs/configuration.md#delivery)
[![Telegram](https://img.shields.io/badge/Telegram-26a5e4?style=flat-square&logo=telegram&logoColor=white)](docs/configuration.md#delivery)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-25d366?style=flat-square&logo=whatsapp&logoColor=white)](docs/configuration.md#delivery)
[![Markdown](https://img.shields.io/badge/Markdown-000?style=flat-square&logo=markdown&logoColor=white)](#-schnellstart)
[![RSS](https://img.shields.io/badge/RSS%20feed-f99b39?style=flat-square&logo=rss&logoColor=white)](#-täglich-ausführen)
[![Obsidian](https://img.shields.io/badge/Obsidian-7c3aed?style=flat-square&logo=obsidian&logoColor=white)](#-täglich-ausführen)

**[🚀 Schnellstart](#-schnellstart)** · **[🔍 Demo ausprobieren](#-die-kontrollen-in-aktion)** · [🧪 Texte prüfen](#-beliebige-texte-prüfen) · [🤖 Agent-Skill](#-in-deinem-ki-agenten-nutzen) · [📊 Genauigkeit](#-wie-genau-ist-es) · [🧭 So funktioniert es](#-so-funktioniert-es)

</div>

**In deinem KI-Agenten** (Claude Code):

```
/plugin install factpack --marketplace Horace-Maxwell/factpack
```

**Codex, Cursor, Gemini CLI und andere Hosts für [Agent Skills](https://agentskills.io):** `npx skills add Horace-Maxwell/factpack -g` · **Auf deinem Rechner:** `git clone https://github.com/Horace-Maxwell/factpack && cd factpack && uv run factpack demo`

---

FactPack ist eine selbst gehostete Python-Pipeline, die standardmäßig ~408 Quellen liest (627 im Katalog) und daraus ein kurzes tägliches Briefing schreibt, für unter US$1 am Tag. Modelle wählen aus und schreiben; Code setzt Quoten und Deduplizierung durch, prüft jede Zahl und jedes Zitat gegen die angegebenen Artikel und entfernt Links und Markup aus der Modellausgabe. Die Eingabe jedes Tages wird eingefroren. So lässt sich jede Änderung mit denselben Nachrichten erneut durchspielen und bewerten, und die Fehlerquote wird veröffentlicht. Dieselben Kontrollen gibt es auch als eigenständiges Werkzeug: `factpack check` prüft beliebigen KI-geschriebenen Text gegen seine Quellen.

<details>
<summary><kbd>Inhaltsverzeichnis</kbd></summary>

- [📸 Screenshots](#-screenshots)
- [💡 Was du damit machen kannst](#-was-du-damit-machen-kannst)
- [⚡ Warum FactPack](#-warum-factpack)
- [✨ Funktionen](#-funktionen)
- [🔍 Die Kontrollen in Aktion](#-die-kontrollen-in-aktion)
- [🧪 Beliebige Texte prüfen](#-beliebige-texte-prüfen)
- [🤖 In deinem KI-Agenten nutzen](#-in-deinem-ki-agenten-nutzen)
- [📊 Wie genau ist es?](#-wie-genau-ist-es)
- [🚀 Schnellstart](#-schnellstart)
- [🌐 Ausgabesprachen](#-ausgabesprachen)
- [🧭 So funktioniert es](#-so-funktioniert-es)
- [📬 Täglich ausführen](#-täglich-ausführen)
- [🔬 Jede Änderung messen](#-jede-änderung-messen)
- [📍 Roadmap](#-roadmap)
- [❓ FAQ](#-faq)
- [🤝 Mitwirken](#-mitwirken)

</details>

## 📸 Screenshots

<table>
  <tr>
    <td width="50%" align="center"><img src="docs/assets/shot-chat.png" alt="Das Morgenbriefing, wie es in einem Chat-Kanal ankommt: Aufmacherzeile, Ein-Minuten-Version mit vier Meldungen, dann der KI-Teil, jede Meldung mit ihrem Quellenlink."><br><sub><b>In deinem Chat</b>, jeden Morgen</sub></td>
    <td width="50%" align="center"><img src="docs/assets/shot-edition.png" alt="Die vollständige Markdown-Ausgabe: Ein-Minuten-Version, dann Karten mit wörtlichem Zitat, Text, „Warum es wichtig ist“, „Wie es weitergeht“ und den Quellen, die die Meldung bestätigen."><br><sub><b>Die vollständige Ausgabe</b>, jede Karte mit ihren Quellen</sub></td>
  </tr>
</table>

<p align="center"><sub>Chat-Briefing und vollständige Markdown-Ausgabe, von der Demo aus fiktiven Nachrichten erzeugt.</sub></p>

<details>
<summary><b>Weitere Screenshots</b> (der Hinweis auf gestrichene Sätze und die chinesische Ausgabe)</summary>
<br>
<p align="center"><img src="docs/assets/shot-edition-finance.png" width="70%" alt="Rubrik Märkte: eine Schlagzeile, die die Kontrollen durch „Bank of Valdoria holds its rate at 3.25%“ ersetzt haben, und eine Karte zu Arden Motors, deren Fußzeile einen gestrichenen Satz vermerkt, weil seine Zahl in keiner Quelle steht."></p>
<p align="center"><sub>Die Fußzeile einer Karte zeigt an, wenn die Kontrollen einen Satz gestrichen haben: hier eine Gewinnzahl, die in keiner der Quellen vorkommt.</sub></p>
<table>
  <tr>
    <td width="50%" align="center"><img src="docs/assets/shot-chat-zh.png" alt="Dasselbe Briefing auf vereinfachtem Chinesisch, zugestellt in einen Chat-Kanal."></td>
    <td width="50%" align="center"><img src="docs/assets/shot-edition-zh.png" alt="Die vollständige Markdown-Ausgabe auf vereinfachtem Chinesisch."></td>
  </tr>
</table>
<p align="center"><sub>Dieselbe Demo mit <code>--lang zh</code>: Vereinfachtes Chinesisch ist die Sprache, in der die Produktivinstanz läuft.</sub></p>
</details>

## 💡 Was du damit machen kannst

- **Ein überprüfbares Morgenbriefing bekommen.** `factpack daily --send` schickt ein kurzes Briefing an Discord, Telegram oder WhatsApp. Jede Meldung verlinkt ihre Quellen, und jede Zahl steht darin.
- **Eine KI-Zusammenfassung prüfen, bevor du sie veröffentlichst.** `factpack check draft.md -s <article-url>` markiert jeden Satz, dessen Zahlen oder Zitate nicht in der Quelle stehen.
- **Deinem Agenten einen Faktencheck beibringen.** Der FactPack-Skill bringt Claude Code, Codex und anderen Agenten bei, die Prüfung auszuführen und das Markierte zu korrigieren, bevor sie antworten.
- **Eine Prompt- oder Modelländerung messen.** Lass einen beliebigen eingefrorenen Tag durch die geänderte Pipeline laufen und bewerte Recall, ein Satz-Audit und einen blinden A/B-Vergleich.

## ⚡ Warum FactPack

Die meisten KI-Nachrichtenbriefings verstecken Fehler hinter flüssiger Prosa. Bei FactPack entscheidet deterministischer Code, was erscheint. FactPack veröffentlicht seine Fehlerquote über 47 Tage und friert die tägliche Eingabe ein, damit du jede Änderung messen kannst.

| | Typischer KI-Digest | FactPack |
|---|---|---|
| **Quellen** | eine Handvoll Feeds | 627 im Katalog; tote Feeds werden deaktiviert, neue Verlage automatisch vorgeschlagen |
| **Auswahl** | ein Prompt | LLM-Triage → LLM-Chefredakteur → Quoten, Vielfalt und Deduplizierung per Code erzwungen |
| **Erfundene Zahlen** | unsichtbar | der Satz wird gestrichen, wenn seine Zahlen nicht in den angegebenen Artikeln stehen; die Ausgabe nennt, wie viele |
| **Prompt-Injection** | das Modell macht, was die Seite sagt | Artikeltext wird als Daten übergeben; Erwähnungen, Links und Markup werden aus der Modellausgabe entfernt |
| **Wiederholungen** | häufig | tagesübergreifende Deduplizierung und klar gekennzeichnete Folgemeldungen |
| **Qualität** | „Vertrau uns“ | eine [veröffentlichte Evaluation](eval/BASELINE.en.md), die auch die Schwächen offenlegt, und eine eingefrorene Eingabe für jeden Tag |

## ✨ Funktionen

<table>
  <tr>
    <td width="33%" valign="top"><h3>🛡️ Deterministische Faktenkontrollen</h3>Prüft Zahlen nach ihrem Wert, führt Zitate auf ihre Quellen zurück und entfernt Markup als Schutz gegen Prompt-Injection.</td>
    <td width="33%" valign="top"><h3>✂️ Redaktion per Code</h3>Modelle wählen aus und schreiben; deterministischer Code setzt Quoten, Deduplizierung und Vielfalt durch, bevor etwas veröffentlicht wird.</td>
    <td width="33%" valign="top"><h3>🧪 Beliebige Texte prüfen</h3>Dieselben Kontrollen als CLI und als Python-Funktion, mit JSON-Ausgabe und Exit-Codes für Agenten und CI.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>🤖 Agent-Skill</h3>Eine Skill-Datei für Claude Code, Codex und 50+ Hosts für Agent Skills: Prüfung, Demo, Briefing.</td>
    <td width="33%" valign="top"><h3>⏪ Replay mit eingefrorener Eingabe</h3>Friert die Eingabe jedes Tages ein, damit du eine Änderung erneut durchspielen und Recall, ein Satz-Audit und einen blinden A/B-Vergleich bewerten kannst.</td>
    <td width="33%" valign="top"><h3>📡 Katalog mit 627 Quellen</h3>~408 Quellen sind standardmäßig aktiv, ~485 mit selbst gehostetem RSSHub, und der Katalog pflegt sich selbst.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>📬 Zustellung über mehrere Kanäle</h3>Discord, Telegram, WhatsApp, Markdown, ein RSS-Feed und ein Git-Archiv. Idempotent: verschickt nie doppelt.</td>
    <td width="33%" valign="top"><h3>🌐 Zwei Ausgabesprachen</h3>Vereinfachtes Chinesisch in Produktion, Englisch als Vorschau; Quellen in jeder Sprache.</td>
    <td width="33%" valign="top"><h3>▶️ Offline-Demo in 2 Sekunden</h3>Ohne API-Key: <code>uv run factpack demo</code> testet alle 6 Kontrollen an 12 fiktiven Artikeln.</td>
  </tr>
</table>

<div align="right"><a href="#readme-top"><sub>⬆ nach oben</sub></a></div>

## 🔍 Die Kontrollen in Aktion

Die Demo lässt die echte Pipeline offline und ohne API-Key über zwölf fiktive Artikel laufen. Ein geskriptetes Modell ersetzt das LLM und macht die Fehler, die echte Modelle machen. Alles danach ist Produktionscode, und die Demo prüft die fertige Ausgabe, um zu bestätigen, dass jeder Fehler abgefangen wurde.

```bash
git clone https://github.com/Horace-Maxwell/factpack && cd factpack
uv run factpack demo             # etwa 2 Sekunden; schreibt ein vollständiges Briefing nach data/demo/
uv run factpack demo --lang zh   # dasselbe auf vereinfachtem Chinesisch
```

<p align="center">
  <img src="docs/assets/demo.svg" width="760" alt="Ein Terminal, in dem factpack demo läuft: Aus 12 fiktiven Artikeln werden 9 Meldungen; eine erfundene Zahl, eine falsche Schlagzeile, ein falsches Zitat und eine Prompt-Injection werden abgefangen; ein Treffer nach Wert ($1.2bn = $1.2 billion) bleibt erhalten; 6 von 6 Kontrollen haben gegriffen.">
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/guards-dark.png">
  <img alt="Vor und nach den Kontrollen: Eine unbelegte Behauptung über 48% Gewinnplus wird gestrichen; eine Schlagzeile, die eine Zinssenkung um 50 bp behauptet, wird durch das belegte „holds its rate at 3.25%“ ersetzt; ein erfundenes Zitat wird entfernt; eine @everyone-Erwähnung und ein von einer Pressemitteilung eingeschleuster Link werden entfernt; „$1.2bn“ bleibt erhalten, weil es den $1.2 billion der Quelle entspricht." src="docs/assets/guards-light.png" width="100%">
</picture>

> [!NOTE]
> **Was die Kontrollen heute abdecken.** Zahlen in jedem geschriebenen Feld (Schlagzeile, Vorspann, Text, TL;DR, abschließender Kommentar) müssen im angegebenen Material vorkommen. Verglichen wird nach Wert, `$1.2bn` passt also zu `1.2 billion` und `12 亿`. Zitate müssen sich auf die Quelle zurückführen lassen. Die Modellausgabe ist reiner Text: keine Erwähnungen, Links, Markup oder Code. Andere Aussagen werden noch nicht Satz für Satz geprüft: Eine vertauschte Ursache oder eine Aussage, die dem falschen Unternehmen zugeschrieben wird, kommt weiterhin durch. Deshalb liegt die veröffentlichte Fehlerquote bei 4.9% und nicht bei 0.

## 🧪 Beliebige Texte prüfen

Die Kontrollen funktionieren auch bei Texten, die nicht von FactPack stammen: einer Zusammenfassung, einem Newsletter-Entwurf, der Antwort eines Agenten. Übergib den Text und die Quellen, die er angeblich zusammenfasst.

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
<summary><b>JSON für Agenten und CI · Python</b></summary>

`--json` gibt einen maschinenlesbaren Bericht aus. Der Exit-Code ist `0`, wenn jeder Satz besteht, `3`, wenn mindestens einer markiert wird, und `1` bei ungültiger Eingabe. So können CI und Agenten darauf reagieren.

```bash
uv run factpack check draft.md -s https://example.com/article --json
```

```python
from factpack.check import check_text

report = check_text(draft, [source_text])
report["flagged"]      # Sätze mit unbelegter Zahl oder unbelegtem Zitat
report["clean_text"]   # die belegten Sätze, bereinigt
```

Quell-URLs werden so abgerufen, wie die Pipeline Artikel abruft: ein ehrlicher User-Agent, robots.txt wird beachtet, nur öffentliche Hosts. Aussagen ohne Zahlen oder Zitate werden nicht bewertet.

</details>

## 🤖 In deinem KI-Agenten nutzen

FactPack enthält einen [Agent-Skill](skills/factpack/SKILL.md): Er bringt deinem Agenten bei, einen Entwurf zu speichern, `factpack check` gegen die Quellen auszuführen, jeden markierten Satz zu korrigieren oder zu streichen und das zu wiederholen, bis die Prüfung besteht. Außerdem kann er die Demo ausführen und das Briefing erstellen.

| Agent | Installation |
|---|---|
| Claude Code | `/plugin install factpack --marketplace Horace-Maxwell/factpack` |
| Codex, Cursor, Gemini CLI, Copilot und andere Hosts für Agent Skills | `npx skills add Horace-Maxwell/factpack -g` |
| Alles, was Shell-Befehle ausführen kann | `uvx --from git+https://github.com/Horace-Maxwell/factpack factpack check …` |

Dann frag einfach in normalen Worten: *„Prüf diese Zusammenfassung anhand dieser drei Links, bevor ich sie poste.“*

<div align="right"><a href="#readme-top"><sub>⬆ nach oben</sub></a></div>

## 📊 Wie genau ist es?

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/scoreboard-dark.png">
  <img alt="Veröffentlichte Baseline: Recall bei Pflichtereignissen 64.7% (Ziel 85%), nicht belegte Faktensätze 4.9% (Ziel 2%), Meldungen mit nur einer Quelle 53% (Ziel 35%), ungekennzeichnete Wiederholungen 0.6 pro Tag (Ziel 0), pünktliche Ausgaben 44 von 47 (Ziel 47 von 47)." src="docs/assets/scoreboard-light.png" width="100%">
</picture>

| Kennzahl | Baseline | Ziel |
|---|---|---|
| Pflichtereignisse, über die am selben Tag berichtet wurde | 64.7% (51 Ereignisse) | ≥ 85% |
| Faktensätze, die ihre eigenen Quellen nicht belegen | 4.9% (185 Sätze) | ≤ 2% |
| Meldungen, die auf nur einer Quelle beruhen | 53% | ≤ 35% |
| Ungekennzeichnete Wiederholungen über Tage hinweg | 0.6 / Tag | 0 |
| Pünktliche Ausgaben | 44 / 47 | 47 / 47 |

Gemessen an 47 Produktionstagen (Ausgabe auf vereinfachtem Chinesisch), 8 blind gelabelten Referenztagen (Golden Days) und einem Satz-Audit von 64 Stichprobenkarten, mit der Produktions-Engine vor diesem Release. Die strengere Zahlenprüfung dieser Version wurde noch nicht neu gemessen. Vollständiger Bericht mit Konfidenzintervallen und Fehlertypen: [eval/BASELINE.en.md](eval/BASELINE.en.md).

<details>
<summary><b>Einschränkungen</b></summary>

- Die Referenztage wurden von Claude-Subagenten blind anhand öffentlicher Quellen gelabelt (Techmeme, Wikipedia Current Events, smol AINews, Zusammenfassungen zum Börsenschluss), ohne das Briefing zu sehen. Auch die Bewertungen der Sätze stammen von Claude-Subagenten. Beides hat noch kein Mensch geprüft: Betrachte sie als „Silver“-Labels.
- Die Bewerter sahen die Artikel in einer später erneut abgerufenen Fassung, nicht exakt den Text, der beim Schreiben vorlag.
- Die Stichproben sind klein und die Intervalle breit.

</details>

## 🚀 Schnellstart

```bash
git clone https://github.com/Horace-Maxwell/factpack && cd factpack
uv sync
export FACTPACK_DEEPSEEK_API_KEY=sk-...   # oder ein beliebiger OpenAI-kompatibler Anbieter, siehe docs/configuration.md
uv run factpack status                    # was konfiguriert ist: Key, Quellen, RSSHub, Zustellziele
uv run factpack daily                     # erstellt das heutige Briefing in data/out/<date>/ (es wird nichts verschickt)
```

Läuft unter macOS und Linux (oder überall mit Docker) mit Python 3.12+. Ein Lauf dauert ein paar Minuten und verbraucht etwa 220k Input- und 60k Output-Tokens, zu DeepSeek-Preisen deutlich unter US$1 am Tag. Hinter einem Proxy setzt du `HTTPS_PROXY`.

| Dateien in `data/out/<date>/` | Inhalt |
|---|---|
| `digest.json` | die maßgebliche strukturierte Ausgabe |
| `<date>-早报.md` / `<date>-brief.md` | die vollständige Markdown-Ausgabe (Chinesisch / Englisch) |
| `discord.txt` | die kurze Chat-Version |
| `pool.json.gz` | die eingefrorene Eingabe für Replays |

<details>
<summary><b>Mit Docker Compose (inklusive RSSHub)</b></summary>

```bash
cp .env.example .env               # API-Key, Zugangsdaten für die Zustellung
cp -r instance.example instance    # rsshub.base_url: http://rsshub:1200 und paths.data_dir: /data setzen
docker compose run --rm factpack daily            # nur erstellen
docker compose run --rm factpack daily --send     # erstellen + zustellen
```

Etwa 100 Quellen brauchen einen selbst gehosteten [RSSHub](https://github.com/DIYgod/RSSHub) und bleiben deaktiviert, bis du `rsshub.base_url` setzt. Siehe [docs/deployment.md](docs/deployment.md).

</details>

## 🌐 Ausgabesprachen

| `output.language` | Status | Abgedeckt |
|---|---|---|
| `zh` Vereinfachtes Chinesisch | Produktion, Standard | 47 Tage mit täglichen Ausgaben, die veröffentlichte Baseline |
| `en` Englisch | Vorschau | Renderer, Kontrollen und Demo; noch nicht an Produktionstagen gemessen |

Du stellst das in den Einstellungen deiner Instanz ein (`output: {language: en}`). Quellen können in jeder Sprache sein: Zahlen werden sprachübergreifend nach Wert abgeglichen, sodass ein englischer Satz durch eine chinesische Pressemitteilung belegt sein kann. Weitere Sprachen sind Punkt #1 der Roadmap.

## 🧭 So funktioniert es

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/pipeline-dark.png">
  <img alt="Pipeline: Sammeln (627 Quellen, Aktualität und tagesübergreifende Deduplizierung, eingefrorener Tagespool) → Auswählen (Clustering, LLM-Triage, LLM-Chefredakteur, per Code erzwungene Quoten) → Schreiben (Volltext, LLM-Kartenautoren, Kontrollen für Zahlen, Zitate und Markup, Aufmacher und Kommentar) → Ausliefern (digest.json, Chat-Zustellung, Markdown, Git-Archiv, RSS). Eine Eval-Schleife lässt jeden eingefrorenen Tag erneut durch eine geänderte Pipeline laufen und bewertet das Ergebnis." src="docs/assets/pipeline-light.png" width="100%">
</picture>

Modelle wählen aus und schreiben; Code entscheidet, was veröffentlicht werden darf. Quoten, Vielfalt und Deduplizierung werden durchgesetzt, nachdem das Redaktionsmodell geantwortet hat, und die Kontrollen laufen über alles, was ein Modell schreibt. Details: [docs/architecture.md](docs/architecture.md).

## 📬 Täglich ausführen

- **Zustellen** an Discord (Webhook), Telegram oder über OpenClaw an Discord und WhatsApp: `factpack daily --send`. Das ist idempotent und verschickt nie doppelt.
- **Archivieren:** jeden Tag in ein Git-Repo, mit RSS-Feed, Entitäts- und Quellenindex sowie Wochen- und Monatsberichten. Ein Obsidian-Vault ist optional.
- **Selbstpflege:** `factpack evolve` deaktiviert tote Feeds und legt neu entdeckte Verlage zur Durchsicht für dich bereit.
- **Deployen** mit Docker Compose oder mit dem gehärteten macOS/launchd-Setup, auf dem die Produktivinstanz läuft ([docs/deployment.md](docs/deployment.md)).

Deine Einstellungen, Zustellziele und der evolve-Status liegen in einem privaten Instanzverzeichnis außerhalb dieses Repos:

```bash
cp -r instance.example ~/my-factpack && export FACTPACK_INSTANCE=~/my-factpack
```

## 🔬 Jede Änderung messen

```bash
uv run factpack replay --date <a-day-you-ran> --out eval/runs/my-idea --label "my idea"   # gleiche Nachrichten, neue Pipeline
uv run factpack eval metrics eval/runs/my-idea                                       # Qualität und Kosten
uv run factpack eval recall eval/runs/my-idea --golden eval/golden                   # Recall bei Pflichtereignissen
uv run factpack eval pairwise-prepare --a eval/runs/main --b eval/runs/my-idea --out eval/runs/ab   # verblindeter A/B-Vergleich
```

`factpack daily` speichert für jeden Tag, an dem es läuft, einen eingefrorenen Pool, sodass du deine eigenen Tage erneut durchspielen kannst. Die veröffentlichten Referenztage stammen aus der privaten Instanz des Maintainers, deshalb sind ihre Pools nicht öffentlich. Labele deine eigenen Tage auf dieselbe Weise, um den Recall zu messen ([eval/README.en.md](eval/README.en.md)).

<div align="right"><a href="#readme-top"><sub>⬆ nach oben</sub></a></div>

## 📍 Roadmap

- [ ] **Mehr Ausgabesprachen.** Fakten einmal prüfen, dann in jeder Sprache nativ schreiben (alle EU-Sprachen, Japanisch, Koreanisch, …), und Englisch an Produktionstagen messen.
- [ ] **Checkliste für Pflichtereignisse.** Kalender für Quartalszahlen, Konjunkturdaten und Regulierung fließen in die Redaktion ein, gezielt gegen die größten Lücken aus unserer eigenen Evaluation.
- [ ] **Semantisches Clustering und Story-Tracking.** Mehrsprachige Embeddings und ein persistenter Story-Graph; eine Folgemeldung muss sagen, was neu ist.
- [ ] **Belege auf Satzebene.** Jeder Satz trägt einen wörtlichen Quellenausschnitt, geprüft von einer zweiten Modellfamilie.
- [ ] **„Was denken die Leute?“** Für jede Meldung oder Frage: die verschiedenen Standpunkte in öffentlichen Kommentaren und wie viele Menschen jeweils dahinterstehen, ausschließlich auf Basis offizieller Plattform-APIs.
- [ ] **Zeitgesteuertes Deployment über GitHub Actions und ein durchsuchbares Web-Archiv.**

## ❓ FAQ

<details>
<summary><b>Kann FactPack auf Englisch oder in anderen Sprachen ausgeben?</b></summary>

Für Englisch ja, als Vorschau: Setze `output.language: en`. Renderer, Kontrollen und Demo unterstützen es, aber an Produktionstagen wurde es noch nicht gemessen. Vereinfachtes Chinesisch ist der Standard in Produktion. Weitere Sprachen sind Punkt #1 der Roadmap.

</details>

<details>
<summary><b>Welche Modelle funktionieren, und was kostet die tägliche Nutzung?</b></summary>

Standardmäßig DeepSeek: Flash-Modelle für Triage und Karten, ein Pro-Modell für die Redaktion. Jedes OpenAI-kompatible Modell mit JSON-Modus funktioniert; Endpunkte für OpenRouter und OpenAI sind eingebaut. Ein Lauf verbraucht etwa 220k Input- und 60k Output-Tokens, zu DeepSeek-Preisen deutlich unter US$1 am Tag.

</details>

<details>
<summary><b>Welche Fehler können den Kontrollen noch durchrutschen?</b></summary>

Zahlen und Zitate werden deterministisch geprüft. Andere Aussagen noch nicht, deshalb kann eine vertauschte Ursache oder eine Aussage, die dem falschen Unternehmen zugeschrieben wird, durchkommen. In der Baseline waren 4.9% der Faktensätze durch ihre eigenen Quellen nicht gedeckt oder widersprachen ihnen; der Eval-Bericht listet die Fehlertypen auf.

</details>

<details>
<summary><b>Wie wurden die Kennzahlen der 47-Tage-Baseline gelabelt?</b></summary>

Die Referenztage wurden von Claude-Subagenten blind anhand von Techmeme, Wikipedia Current Events, smol AINews und Zusammenfassungen zum Börsenschluss gelabelt, ohne das Briefing zu sehen. Auch die Satzbewertungen stammen von Claude-Subagenten. Nichts davon hat bisher ein Mensch geprüft, betrachte sie also als Silver-Labels. Die Stichproben sind klein; der Bericht nennt Konfidenzintervalle.

</details>

<details>
<summary><b>Brauche ich einen selbst gehosteten RSSHub, um es zu betreiben?</b></summary>

Nein. Etwa 408 Quellen funktionieren sofort. Rund 100 weitere brauchen RSSHub und bleiben deaktiviert, bis du `rsshub.base_url` setzt; `docker compose` startet einen für dich.

</details>

<details>
<summary><b>Warum ist das Demo-Modell geskriptet?</b></summary>

Damit die Demo überall in zwei Sekunden ohne Key läuft, jedes Mal dasselbe Ergebnis liefert und bekannte Fehler macht, bei deren Abfangen du zusehen kannst. Alle Verlage, Unternehmen, Personen und Orte darin sind frei erfunden.

</details>

<details>
<summary><b>Geht es rücksichtsvoll mit Verlagen um? Ist das Anlageberatung?</b></summary>

Ein ehrlicher User-Agent, robots.txt für Artikelseiten, Parallelitätslimits pro Host, `Retry-After` wird beachtet; das Dekodieren von Google-News-Links und SEC-Quellen sind Opt-in. Und nein, es ist keine Anlageberatung: Es fasst Berichterstattung zusammen und verlinkt die Quellen.

</details>

## 🤝 Mitwirken

Issues und PRs sind willkommen; siehe [CONTRIBUTING.md](CONTRIBUTING.md) und, wenn du mit einem Coding-Agenten arbeitest, [AGENTS.md](AGENTS.md). Zu Änderungen an Auswahl, Prompts, Clustering oder Grounding gehört ein Eval-Lauf, damit wir sehen, ob sie helfen, und `factpack demo` muss weiterhin 6/6 melden.

<a href="https://github.com/Horace-Maxwell/factpack/graphs/contributors"><img src="https://contrib.rocks/image?repo=Horace-Maxwell/factpack" alt="Mitwirkende"></a>

## ⭐ Star-Verlauf

Gib dem Repo einen Stern, um die Unterstützung weiterer Sprachen und künftige Berichte zur Fehlerquote zu verfolgen.

<a href="https://star-history.com/#Horace-Maxwell/factpack&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=Horace-Maxwell/factpack&type=Date&theme=dark">
    <img alt="Diagramm des Star-Verlaufs" src="https://api.star-history.com/svg?repos=Horace-Maxwell/factpack&type=Date" width="600">
  </picture>
</a>

## 🙏 Danksagung

FactPack baut auf [RSSHub](https://github.com/DIYgod/RSSHub), [trafilatura](https://github.com/adbar/trafilatura), [feedparser](https://github.com/kurtmckee/feedparser) und [httpx](https://github.com/encode/httpx) auf, und auf den Verlagen, die noch RSS anbieten.

## 📄 Lizenz

Code: [Apache-2.0](LICENSE). Labels der Referenztage: [CC BY 4.0](eval/golden/LICENSE.md).

<div align="right"><a href="#readme-top"><sub>⬆ nach oben</sub></a></div>
