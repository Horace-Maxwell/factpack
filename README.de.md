<a name="readme-top"></a>

[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · **Deutsch** · [Português (Brasil)](README.pt-BR.md)

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
  <img alt="FactPack: dein persönlicher Agent für das tägliche Nachrichtenbriefing" src="docs/assets/banner-light.png" width="100%">
</picture>

### Selbst gehostet. Wähle die Themen und lies in der eigenen App oder im Chat. Ein kostenloses Modell reicht für den Anfang.

[![CI](https://img.shields.io/github/actions/workflow/status/Horace-Maxwell/factpack/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI)](https://github.com/Horace-Maxwell/factpack/actions/workflows/ci.yml)
[![Lizenz](https://img.shields.io/badge/license-Apache--2.0-2a78d6?style=for-the-badge&logo=apache&logoColor=white)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![Agent-Skill](https://img.shields.io/badge/agent%20skill-Claude%20Code%20%C2%B7%20Codex-cc785c?style=for-the-badge&logo=anthropic&logoColor=white)](#-in-deinem-ki-agenten-nutzen)

[![Demo](https://img.shields.io/badge/demo-offline%20%C2%B7%20no%20key-0b0b0b?style=flat-square)](#-die-kontrollen-in-aktion)
[![Gemini](https://img.shields.io/badge/Gemini-free%20tier-4285f4?style=flat-square&logo=googlegemini&logoColor=white)](docs/configuration.md#models)
[![Ollama](https://img.shields.io/badge/Ollama-on%20your%20computer-0b0b0b?style=flat-square&logo=ollama&logoColor=white)](docs/configuration.md#models)
[![Discord](https://img.shields.io/badge/Discord-5865f2?style=flat-square&logo=discord&logoColor=white)](docs/configuration.md#delivery)
[![Telegram](https://img.shields.io/badge/Telegram-26a5e4?style=flat-square&logo=telegram&logoColor=white)](docs/configuration.md#delivery)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-25d366?style=flat-square&logo=whatsapp&logoColor=white)](docs/configuration.md#delivery)
[![RSS](https://img.shields.io/badge/RSS%20feed-f99b39?style=flat-square&logo=rss&logoColor=white)](#-täglich-ausführen)

**[🚀 Schnellstart](#-schnellstart)** · **[🌐 Live-Demo](https://horace-maxwell.github.io/factpack/)** · **[🔍 Demo ausprobieren](#-die-kontrollen-in-aktion)** · [🧪 Texte prüfen](#-beliebige-texte-prüfen) · [🤖 Agent-Skill](#-in-deinem-ki-agenten-nutzen) · [📊 Genauigkeit](#-wie-genau-ist-es) · [🧭 So funktioniert es](#-so-funktioniert-es)

</div>

**In deinem KI-Agenten** (Claude Code):

```
/plugin install factpack --marketplace Horace-Maxwell/factpack
```

**Codex, Cursor, Gemini CLI und andere Hosts für [Agent Skills](https://agentskills.io):** `npx skills add Horace-Maxwell/factpack -g` · **Auf deinem Rechner:** `uv tool install factpack && factpack init`

---

FactPack ist ein selbst gehosteter Briefing-Agent. Du entscheidest, worum es in deinem Briefing geht: die Welt, dein Land, Wissenschaft, Sport, KI oder ein eigenes Thema. Er liest Hunderte Quellen, wählt aus, was zählt, und schreibt eine kurze Ausgabe pro Tag, auf Englisch oder Chinesisch. Jede Meldung verlinkt ihre Quellen, und ein Satz, dessen Zahlen, Namen oder Zitate nicht darin stehen, wird gestrichen.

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

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/app-dark.png">
  <img alt="Die App auf einem breiten Bildschirm: die Tagesausgabe, links die Rubriken; ein Satz ist hervorgehoben, daneben steht die Zeile aus der Quelle mit deren Namen." src="docs/assets/app-light.png" width="100%">
</picture>

<p align="center"><sub>Die App mit den erfundenen Nachrichten der Demo. Ein Häkchen folgt jedem Satz, der einer Quelle zugeordnet ist; ein Klick zeigt die Zeile.</sub></p>

<table>
  <tr>
    <td width="50%" align="center"><img src="docs/assets/app-phone.png" alt="Zwei Handybildschirme: die Tagesausgabe und eine Meldung mit geöffneter Quellenzeile und ihren beiden früheren Tagen darunter."><br><sub><b>Auf dem Handy</b>: eine Ausgabe und eine Meldung mit ihren früheren Tagen</sub></td>
    <td width="50%" align="center"><img src="docs/assets/shot-chat.png" alt="Das Morgenbriefing in einem Chatkanal: Titelzeile, Ein-Minuten-Version, dann die KI-Rubrik, jede Meldung mit Quellenlink."><br><sub><b>Im Chat</b>, jeden Morgen</sub></td>
  </tr>
</table>

<details>
<summary><b>Auf vereinfachtem Chinesisch</b></summary>
<br>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/app-zh-dark.png">
  <img alt="Dieselbe App und Ausgabe auf vereinfachtem Chinesisch." src="docs/assets/app-zh-light.png" width="100%">
</picture>
</details>

## 💡 Was du damit machen kannst

- **Mach es zu deinem.** `factpack init` fragt, worüber du lesen willst, bittet um eine Zeile über dich und will wissen, wie lang es sein darf, und schreibt dann die heutige Ausgabe. Rubriken, Länder und Themen [suchst du selbst aus](docs/configuration.md#sections).
- **In der eigenen App lesen.** `factpack open` zeigt alle Ausgaben, die du hast, im Browser. Die App läuft auf deinem Rechner, braucht kein Konto und lädt nichts hoch ([Anleitung](docs/app.md), auf Englisch).
- **Im Chat bekommen.** Dieselbe Ausgabe in Kurzform, jeden Morgen auf Discord, Telegram oder WhatsApp. Jede Meldung verlinkt ihre Quellen.
- **Eine KI-Zusammenfassung prüfen, bevor du sie veröffentlichst.** `factpack check draft.md -s <article-url>` markiert jeden Satz, dessen Zahlen, Namen oder Zitate die Quelle nicht stützt.
- **Deinem Agenten einen Faktencheck beibringen.** Der FactPack-Skill bringt Claude Code, Codex und anderen Agenten bei, die Prüfung auszuführen und das Markierte zu korrigieren, bevor sie antworten.
- **Eine Prompt- oder Modelländerung messen.** Lass einen beliebigen eingefrorenen Tag durch die geänderte Pipeline laufen und bewerte Recall, ein Satz-Audit und einen blinden A/B-Vergleich.

## ⚡ Warum FactPack

Wer bei den Nachrichten mitkommen will, öffnet meist Dutzende Tabs und Feeds, bevor die Arbeit überhaupt anfängt. FactPack erledigt das Lesen über Nacht und legt dir morgens ein kurzes Briefing mit Quellenlinks in den Chat.

| | Typischer KI-Digest | FactPack |
|---|---|---|
| **Themen** | die eines anderen | 10 allgemeine Rubriken, 37 Länder oder ein Thema, das du nennst |
| **Quellen** | eine Handvoll Feeds | 808 im Katalog; tote Feeds werden deaktiviert, neue Verlage automatisch vorgeschlagen |
| **Auswahl** | ein Prompt | LLM-Triage → LLM-Chefredakteur → Quoten, Vielfalt und Deduplizierung per Code erzwungen |
| **Erfundene Zahlen** | unsichtbar | der Satz wird gestrichen, wenn seine Zahlen nicht in den angegebenen Artikeln stehen; die Ausgabe nennt, wie viele |
| **Prompt-Injection** | das Modell macht, was die Seite sagt | Artikeltext wird als Daten übergeben; Erwähnungen, Links und Markup werden aus der Modellausgabe entfernt |
| **Wiederholungen** | häufig | tagesübergreifende Deduplizierung und klar gekennzeichnete Folgemeldungen |
| **Qualität** | „Vertrau uns“ | eine [veröffentlichte Evaluation](eval/BASELINE.en.md), die auch die Schwächen offenlegt, und eine eingefrorene Eingabe für jeden Tag |

## ✨ Funktionen

<table>
  <tr>
    <td width="33%" valign="top"><h3>📖 Eigene App</h3>Lies die Ein-Minuten-Version oder die ganze Ausgabe. Durchsuche alle deine Tage, speichere Meldungen oder lass sie dir vorlesen, hell oder dunkel. Auch auf dem Handy.</td>
    <td width="33%" valign="top"><h3>🔎 Die Zeile hinter dem Satz</h3>Ein Klick auf das Häkchen nach einem Satz zeigt die Zeile, aus der er stammt, und öffnet die Seite. Wurde ein Satz gestrichen, siehst du, welcher und warum.</td>
    <td width="33%" valign="top"><h3>🧵 Meldungen, Tag für Tag</h3>Eine Meldung, die weitergeht, sagt das und führt zu dem, was du schon gelesen hast. Folge einem Namen oder Thema oder blende es aus.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>📬 Morgenbriefing im Chat</h3>Jeden Morgen ein kurzes Briefing auf Discord, Telegram oder WhatsApp, dazu Markdown, ein RSS-Feed und ein Git-Archiv. Nichts wird doppelt verschickt.</td>
    <td width="33%" valign="top"><h3>📡 Hunderte Quellen</h3>808 im Katalog, von Nachrichtenagenturen bis zu Fachzeitschriften. Deine Rubriken bestimmen, welche gelesen werden, etwa 50 bis 400 am Tag. Tote Feeds fliegen raus, neue werden vorgeschlagen.</td>
    <td width="33%" valign="top"><h3>🌐 Englisch und Chinesisch</h3>Jede Sprache wird mit eigenen Prompts geschrieben, aus Quellen in jeder Sprache.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>✂️ Strenge Quoten, keine Dubletten</h3>Modelle wählen aus und schreiben; deterministischer Code setzt Quoten, Deduplizierung und Vielfalt durch, bevor etwas veröffentlicht wird.</td>
    <td width="33%" valign="top"><h3>🤖 Agent-Skill</h3>Eine Skill-Datei für Claude Code, Codex und 50+ Hosts für Agent Skills: Prüfung, Demo, Briefing.</td>
    <td width="33%" valign="top"><h3>▶️ Offline-Demo in 2 Sekunden</h3>Ohne API-Key: <code>uvx factpack demo</code> testet alle 6 Kontrollen an 12 fiktiven Artikeln.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>🛡️ Deterministische Faktenkontrollen</h3>Prüft Zahlen nach Wert, Einheit und Währung, gleicht Namen und Zitate mit den Quellen ab und entfernt Markup als Schutz gegen Prompt-Injection.</td>
    <td width="33%" valign="top"><h3>🧪 Beliebige Texte prüfen</h3>Dieselben Kontrollen als CLI und als Python-Funktion, mit JSON-Ausgabe und Exit-Codes für Agenten und CI.</td>
    <td width="33%" valign="top"><h3>⏪ Wiederholbare Evaluation</h3>Friert die Eingabe jedes Tages ein, damit du eine Änderung erneut durchspielen und Recall, ein Satz-Audit und einen blinden A/B-Vergleich bewerten kannst.</td>
  </tr>
</table>

<div align="right"><a href="#readme-top"><sub>⬆ nach oben</sub></a></div>

## 🔍 Die Kontrollen in Aktion

Die Demo lässt die echte Pipeline offline und ohne API-Key über zwölf fiktive Artikel laufen. Ein geskriptetes Modell ersetzt das LLM und macht die Fehler, die echte Modelle machen. Alles danach ist Produktionscode, und die Demo prüft die fertige Ausgabe, um zu bestätigen, dass jeder Fehler abgefangen wurde.

```bash
uvx factpack demo             # etwa 2 Sekunden; schreibt ein vollständiges Briefing nach ~/.factpack/data/demo/
uvx factpack demo --lang zh   # dasselbe auf vereinfachtem Chinesisch
uvx factpack demo --open      # dasselbe, danach in der App lesen
```

<p align="center">
  <img src="docs/assets/demo.svg" width="760" alt="Ein Terminal, in dem factpack demo läuft: Aus 12 fiktiven Artikeln werden 9 Meldungen; eine erfundene Zahl, eine falsche Schlagzeile, ein falsches Zitat und eine Prompt-Injection werden abgefangen; ein Treffer nach Wert ($1.2bn = $1.2 billion) bleibt erhalten; 6 von 6 Kontrollen haben gegriffen.">
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/guards-dark.png">
  <img alt="Vor und nach den Kontrollen: Eine unbelegte Behauptung über 48% Gewinnplus wird gestrichen; eine Schlagzeile, die eine Zinssenkung um 50 bp behauptet, wird durch das belegte „holds its rate at 3.25%“ ersetzt; ein erfundenes Zitat wird entfernt; eine @everyone-Erwähnung und ein von einer Pressemitteilung eingeschleuster Link werden entfernt; „$1.2bn“ bleibt erhalten, weil es den $1.2 billion der Quelle entspricht." src="docs/assets/guards-light.png" width="100%">
</picture>

> [!NOTE]
> **Was die Kontrollen heute abdecken.** Code, kein Modell, prüft vor der Veröffentlichung jeden Satz, den ein Modell schreibt, gegen seine Quellen. Zahlen müssen in Wert, Art und Währung übereinstimmen: `$1.2bn` passt zu `1.2 billion` und `12 亿`, aber `48%` ist nicht `48`, `2 Prozentpunkte` sind nicht `2%`, und `$1.2bn` ist nicht `¥1.2bn`; chinesische und englische Zahlwörter werden ebenfalls gelesen. Ordnet der Satz eine Zahl einer Kennzahl, einer Richtung oder einem Unternehmen zu, darf die Quelle sie keiner anderen zuordnen, und bei Opferzahlen muss die Quelle genau diese Zahl für dasselbe nennen. Namen in lateinischer Schrift, bekannte chinesische Namen, Zitate (Wort für Wort) und genannte Sprecher müssen in den Quellen vorkommen. Die Modellausgabe ist reiner Text: keine Erwähnungen, Links, Markup oder Code. In Faktensätzen müssen auch eine genannte Ursache („due to“) und ein Sprecher („X sagte“) in den Quellen stehen. Jeder verbleibende Faktensatz trägt **seinen Beleg**: den Quellsatz, der ihn stützt, angezeigt unter der Karte (71 % der Faktensätze haben einen; 79 von 80 geprüften Belegen stützen ihren Satz). An 8 Produktionstagen fingen die Regeln 92.4 % der absichtlich eingebauten Fehler der 10 seit 0.3 gemessenen Arten ab, über 15 Arten inklusive Verneinungen und „erledigt statt geplant“ 65.4 %. Eine optionale semantische Prüfung (`verify.mode: llm`) gibt diese Sätze an ein Modell, das die Quelle wörtlich zitieren muss; damit geschätzt 86 % über alle 15 Arten. Weiterhin nicht erkannt: eine Zahl, die die Quelle an anderer Stelle ohne Bedeutung nennt, und manche Unternehmensvertauschungen, wenn die Quelle nicht sagt, wessen Zahl es ist ([wie gemessen wurde](eval/README.en.md#guards)).

## 🧪 Beliebige Texte prüfen

Die Kontrollen funktionieren auch bei Texten, die nicht von FactPack stammen: einer Zusammenfassung, einem Newsletter-Entwurf, der Antwort eines Agenten. Übergib den Text und die Quellen, die er angeblich zusammenfasst.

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
<summary><b>JSON für Agenten und CI · Python</b></summary>

`--json` gibt einen maschinenlesbaren Bericht aus. Der Exit-Code ist `0`, wenn jeder Satz besteht, `3`, wenn mindestens einer markiert wird, und `1` bei ungültiger Eingabe. So können CI und Agenten darauf reagieren.

```bash
uv run factpack check draft.md -s https://example.com/article --json
```

```python
from factpack.check import check_text

report = check_text(draft, [source_text])
report["flagged"]      # Sätze mit unbelegter Zahl, unbelegtem Namen oder Zitat
report["clean_text"]   # die belegten Sätze, bereinigt
```

Quell-URLs werden so abgerufen, wie die Pipeline Artikel abruft: ein ehrlicher User-Agent, robots.txt wird beachtet, nur öffentliche Hosts. Aussagen ohne Zahlen, Namen oder Zitate werden nicht bewertet.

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

Gemessen an 47 Produktionstagen (Ausgabe auf vereinfachtem Chinesisch), 8 blind gelabelten Referenztagen (Golden Days) und einem Satz-Audit von 64 Stichprobenkarten, mit der Produktions-Engine vor diesem Release. Die Kontrollen wurden in 0.3.0 neu gebaut und separat gemessen (eingebaute Fehler und Streichungen an 8 Produktionstagen, siehe oben); das Satz-Audit wurde mit ihnen noch nicht wiederholt. Vollständiger Bericht mit Konfidenzintervallen und Fehlertypen: [eval/BASELINE.en.md](eval/BASELINE.en.md).

<details>
<summary><b>Einschränkungen</b></summary>

- Die Referenztage wurden von Claude-Subagenten blind anhand öffentlicher Quellen gelabelt (Techmeme, Wikipedia Current Events, smol AINews, Zusammenfassungen zum Börsenschluss), ohne das Briefing zu sehen. Auch die Bewertungen der Sätze stammen von Claude-Subagenten. Beides hat noch kein Mensch geprüft: Betrachte sie als „Silver“-Labels.
- Die Bewerter sahen die Artikel in einer später erneut abgerufenen Fassung, nicht exakt den Text, der beim Schreiben vorlag.
- Die Stichproben sind klein und die Intervalle breit.

</details>

## 🚀 Schnellstart

```bash
uv tool install factpack     # oder: pipx install factpack
factpack init                # ein paar Fragen, dann öffnet sich die heutige Ausgabe in der App
```

Es fragt, welche Rubriken du willst, bittet um eine Zeile über dich und will wissen, wie lang die Ausgabe sein darf, welches Modell sie schreibt und ob sie auch in einen Chat geschickt werden soll. Mit Enter übernimmst du den Vorschlag. Danach:

```bash
factpack open                # deine Ausgaben lesen, jederzeit
factpack schedule install    # jeden Morgen eine schreiben lassen
factpack init                # jede Antwort ändern
```

**Das Modell.** Drei davon kann man kostenlos nutzen ([Details](docs/configuration.md#models)):

| | Kosten | Deine Nachrichten bleiben |
|---|---|---|
| **Gemini** | kostenlose Stufe, ohne Karte; nicht in jedem Land | bei Google, das sie zur Verbesserung seiner Produkte nutzen darf |
| **Ollama** | kostenlos, etwa 8 GB auf der Festplatte, langsamer | auf deinem Rechner |
| **OpenRouter** | kostenlose Modelle, genug für etwa 2 Ausgaben am Tag | beim Anbieter, der das Modell hostet |
| **DeepSeek**, **OpenAI**, **Anthropic** | ein paar Cent pro Ausgabe | beim jeweiligen Dienst |

Läuft unter macOS und Linux (oder überall mit Docker) mit Python 3.12+. Hinter einem Proxy setzt du `HTTPS_PROXY`.

| Ordner jedes Tages, in `~/.factpack/data/out/` | Inhalt |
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
| `en` Englisch | unterstützt | an einem echten Tag neben Chinesisch gemessen ([Ergebnisse](eval/README.en.md#general-editions)) |
| `zh` Vereinfachtes Chinesisch | in Produktion | tägliche Ausgaben, die veröffentlichte Baseline |

`factpack init` fragt, welche du willst. Quellen können in jeder Sprache sein: Zahlen werden sprachübergreifend nach Wert abgeglichen, sodass ein englischer Satz durch eine chinesische Pressemitteilung belegt sein kann. Weitere Sprachen stehen auf der Roadmap.

## 🧭 So funktioniert es

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-overview-dark.png">
  <img alt="FactPack-Architektur: Auf deinem Rechner oder in CI treibt ein täglicher Lauf, der alle 5 Minuten aufgerufen wird, die Ausgaben-Pipeline an. Die Pipeline holt 600+ Quellen ab, schickt Prompts an eine OpenAI-kompatible LLM-API, bekommt JSON zurück und gibt jeden Entwurf an die Kontrollen (Zahlen, Namen, Zitate), die entscheiden, was im Chat, als Markdown und per RSS veröffentlicht wird. Die eingefrorene Eingabe jedes Tages und das Zustellprotokoll werden lokal gespeichert und lassen sich erneut abspielen. Dein Agent kann factpack check ausführen, das denselben Kontrollcode verwendet." src="docs/assets/arch-overview-light.png" width="100%">
</picture>

Innerhalb einer Ausgabe wechseln sich Modell und Code ab:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-edition-dark.png">
  <img alt="Eine Ausgabe in zwei Bahnen. Code sammelt die Quellen des Tages und friert sie ein; das Modell sichtet die Cluster und wählt die Themen aus; Code setzt Quoten und Deduplizierung durch; das Modell schreibt die Karten aus den Volltexten; die Kontrollen im Code streichen jede Zahl, jeden Namen und jedes Zitat, das nicht in den Quellen steht, dann wird veröffentlicht. Die Eingabe jedes Tages ist eingefroren, sodass sich eine Änderung darauf erneut abspielen lässt." src="docs/assets/arch-edition-light.png" width="100%">
</picture>

Modelle wählen aus und schreiben; Code entscheidet, was veröffentlicht werden darf. Quoten, Vielfalt und Deduplizierung werden durchgesetzt, nachdem das Redaktionsmodell geantwortet hat, und die Kontrollen laufen über alles, was ein Modell schreibt. Details: [docs/architecture.md](docs/architecture.md).

## 📬 Täglich ausführen

- **Zustellen** an Discord (Webhook), Telegram, Feishu, WeCom oder DingTalk oder über OpenClaw an Discord und WhatsApp: `factpack daily --send`. Das ist idempotent und verschickt nie doppelt.
- **Archivieren:** jeden Tag in ein Git-Repo, mit RSS-Feed, Entitäts- und Quellenindex sowie Wochen- und Monatsberichten. Ein Obsidian-Vault ist optional.
- **Selbstpflege:** `factpack evolve` deaktiviert tote Feeds und legt neu entdeckte Verlage zur Durchsicht für dich bereit.
- **Ohne Server:** Repo forken, Schlüssel eintragen und Rubriken wählen, und GitHub Actions erstellt und verschickt das Briefing jeden Morgen ([docs/github-actions.md](docs/github-actions.md)).
- **Deployen** mit `factpack schedule install` (launchd oder systemd), Docker Compose oder GitHub Actions. Ein Lauf, der durch Neustart, Ruhezustand oder Netzausfall verpasst wurde, wird automatisch nachgeholt, und `factpack doctor` prüft die Maschine ([docs/deployment.md](docs/deployment.md)).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-daily-run-dark.png">
  <img alt="Lebenszyklus von factpack run: Warten (vor prepare_at) → Erstellen → Zurückhalten (bis send_at) → Senden (nie doppelt) → Zugestellt. Schlägt das Erstellen oder Senden fehl, wartet der Lauf je nach Ursache 0 bis 60 Minuten und versucht denselben Schritt erneut. Nach give_up_at endet der Tag als aufgegeben, mit einer Warnung im Chat und einem fehlgeschlagenen Heartbeat. Ein Neustart oder Netzausfall ist nur ein verpasster Aufruf: Der nächste macht mit den Dateien auf der Festplatte weiter." src="docs/assets/arch-daily-run-light.png" width="100%">
</picture>

Deine Einstellungen, Schlüssel und Ausgaben liegen in `~/.factpack`, außerhalb dieses Repos. Lass `FACTPACK_INSTANCE` auf einen anderen Ordner zeigen, um sie woanders aufzubewahren, zum Beispiel in einem privaten Git-Repo.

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

- [ ] **Mehr Ausgabesprachen.** Fakten einmal prüfen, dann in jeder Sprache nativ schreiben (alle EU-Sprachen, Japanisch, Koreanisch, …).
- [ ] **Checkliste für Pflichtereignisse.** Kalender für Quartalszahlen, Konjunkturdaten und Regulierung fließen in die Redaktion ein, gezielt gegen die größten Lücken aus unserer eigenen Evaluation.
- [ ] **Semantisches Clustering und Story-Tracking.** Mehrsprachige Embeddings und ein persistenter Story-Graph; eine Folgemeldung muss sagen, was neu ist.
- [ ] **Ein Beleg für jeden Faktensatz.** Heute tragen 71 % ihren Quellsatz; die übrigen sollen ihn auch bekommen, geprüft von einer zweiten Modellfamilie.
- [ ] **„Was denken die Leute?“** Für jede Meldung oder Frage: die verschiedenen Standpunkte in öffentlichen Kommentaren und wie viele Menschen jeweils dahinterstehen, ausschließlich auf Basis offizieller Plattform-APIs.

## ❓ FAQ

<details>
<summary><b>In welchen Sprachen kann es schreiben?</b></summary>

Englisch und vereinfachtes Chinesisch: `factpack init` fragt, welche. Jede hat eigene Prompts, und die Kontrollen sind in beiden getestet. Weitere Sprachen stehen auf der Roadmap.

</details>

<details>
<summary><b>Welche Modelle funktionieren, und was kostet die tägliche Nutzung?</b></summary>

Gemini, Ollama, OpenRouter, DeepSeek, OpenAI und Anthropic sind eingebaut, und jeder Dienst mit einer API im OpenAI-Stil funktioniert. Die ersten drei können kostenlos sein. Eine lange Ausgabe verbraucht etwa 220k Input- und 60k Output-Tokens, mit den kleinen Modellen der kostenpflichtigen Dienste ein paar Cent; eine kurze braucht weniger. Die tägliche Ausgabe von FactPack selbst läuft mit DeepSeek. Die anderen wurden gegen Nachbildungen der Dienste getestet, noch nicht über Wochen hinweg: [was getestet wurde](docs/configuration.md#models).

</details>

<details>
<summary><b>Welche Fehler können den Kontrollen noch durchrutschen?</b></summary>

Zahlen, Namen und Zitate werden deterministisch geprüft, ebenso, wofür eine Zahl steht, wenn Satz oder Quelle es sagen. Aussagen ohne diese Elemente werden nicht geprüft, eine vertauschte Ursache ebenfalls nicht. Auch ein falsches Unternehmen kommt durch, wenn die Quelle nicht sagt, wessen Zahl es ist: Von solchen absichtlich eingebauten Vertauschungen fingen die Kontrollen 13% ab. In der Baseline (vor 0.3.0) waren 4.9% der Faktensätze durch ihre eigenen Quellen nicht gedeckt oder widersprachen ihnen; der Eval-Bericht listet die Fehlertypen auf.

</details>

<details>
<summary><b>Wie wurden die Kennzahlen der 47-Tage-Baseline gelabelt?</b></summary>

Die Referenztage wurden von Claude-Subagenten blind anhand von Techmeme, Wikipedia Current Events, smol AINews und Zusammenfassungen zum Börsenschluss gelabelt, ohne das Briefing zu sehen. Auch die Satzbewertungen stammen von Claude-Subagenten. Nichts davon hat bisher ein Mensch geprüft, betrachte sie also als Silver-Labels. Die Stichproben sind klein; der Bericht nennt Konfidenzintervalle.

</details>

<details>
<summary><b>Brauche ich einen selbst gehosteten RSSHub, um es zu betreiben?</b></summary>

Nein. 710 der 808 Quellen funktionieren ohne ihn. Die übrigen, meist chinesische Seiten, bleiben deaktiviert, bis du `rsshub.base_url` setzt; `docker compose` startet einen für dich.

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

FactPack baut auf [RSSHub](https://github.com/DIYgod/RSSHub), [trafilatura](https://github.com/adbar/trafilatura), [feedparser](https://github.com/kurtmckee/feedparser) und [httpx](https://github.com/encode/httpx) auf, und auf den Verlagen, die noch RSS anbieten. Die Architekturdiagramme sind mit [diagram-design](https://github.com/cathrynlavery/diagram-design) gezeichnet.

## 📄 Lizenz

Code: [Apache-2.0](LICENSE). Labels der Referenztage: [CC BY 4.0](eval/golden/LICENSE.md).

<div align="right"><a href="#readme-top"><sub>⬆ nach oben</sub></a></div>
