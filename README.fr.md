<a name="readme-top"></a>

[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · **Français** · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md)

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
  <img alt="FactPack : votre agent personnel de bulletin d'actualité quotidien" src="docs/assets/banner-light.png" width="100%">
</picture>

### Auto-hébergé. Choisissez les sujets, lisez dans sa propre application ou dans votre messagerie. Un modèle gratuit suffit pour commencer.

[![CI](https://img.shields.io/github/actions/workflow/status/Horace-Maxwell/factpack/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI)](https://github.com/Horace-Maxwell/factpack/actions/workflows/ci.yml)
[![Licence](https://img.shields.io/badge/license-Apache--2.0-2a78d6?style=for-the-badge&logo=apache&logoColor=white)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![Skill pour agents](https://img.shields.io/badge/agent%20skill-Claude%20Code%20%C2%B7%20Codex-cc785c?style=for-the-badge&logo=anthropic&logoColor=white)](#-lutiliser-depuis-votre-agent-ia)

[![Démo](https://img.shields.io/badge/demo-offline%20%C2%B7%20no%20key-0b0b0b?style=flat-square)](#-les-garde-fous-en-action)
[![Gemini](https://img.shields.io/badge/Gemini-free%20tier-4285f4?style=flat-square&logo=googlegemini&logoColor=white)](docs/configuration.md#models)
[![Ollama](https://img.shields.io/badge/Ollama-on%20your%20computer-0b0b0b?style=flat-square&logo=ollama&logoColor=white)](docs/configuration.md#models)
[![Discord](https://img.shields.io/badge/Discord-5865f2?style=flat-square&logo=discord&logoColor=white)](docs/configuration.md#delivery)
[![Telegram](https://img.shields.io/badge/Telegram-26a5e4?style=flat-square&logo=telegram&logoColor=white)](docs/configuration.md#delivery)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-25d366?style=flat-square&logo=whatsapp&logoColor=white)](docs/configuration.md#delivery)
[![Flux RSS](https://img.shields.io/badge/RSS%20feed-f99b39?style=flat-square&logo=rss&logoColor=white)](#-lexécuter-tous-les-jours)

**[🚀 Démarrage rapide](#-démarrage-rapide)** · **[🌐 Démo en ligne](https://horace-maxwell.github.io/factpack/)** · **[🔍 Essayer la démo](#-les-garde-fous-en-action)** · [🧪 Vérifier un texte](#-vérifier-nimporte-quel-texte) · [🤖 Skill pour agents](#-lutiliser-depuis-votre-agent-ia) · [📊 Précision](#-quelle-est-sa-précision-) · [🧭 Fonctionnement](#-fonctionnement)

</div>

**Dans votre agent IA** (Claude Code) :

```
/plugin install factpack --marketplace Horace-Maxwell/factpack
```

**Codex, Cursor, Gemini CLI et autres hôtes [Agent Skills](https://agentskills.io) :** `npx skills add Horace-Maxwell/factpack -g` · **Sur votre machine :** `uv tool install factpack && factpack init`

---

FactPack est un agent de bulletin auto-hébergé. Vous choisissez de quoi parle votre bulletin : le monde, votre pays, les sciences, le sport, l'IA ou un sujet à vous. Il lit des centaines de sources, retient ce qui compte et rédige une courte édition par jour, en anglais ou en chinois. Chaque article renvoie à ses sources, et une phrase dont les nombres, les noms ou les citations n'y figurent pas est supprimée.

<details>
<summary><kbd>Sommaire</kbd></summary>

- [📸 Captures d'écran](#-captures-décran)
- [💡 Ce que vous pouvez en faire](#-ce-que-vous-pouvez-en-faire)
- [⚡ Pourquoi FactPack](#-pourquoi-factpack)
- [✨ Fonctionnalités](#-fonctionnalités)
- [🔍 Les garde-fous en action](#-les-garde-fous-en-action)
- [🧪 Vérifier n'importe quel texte](#-vérifier-nimporte-quel-texte)
- [🤖 L'utiliser depuis votre agent IA](#-lutiliser-depuis-votre-agent-ia)
- [📊 Quelle est sa précision ?](#-quelle-est-sa-précision-)
- [🚀 Démarrage rapide](#-démarrage-rapide)
- [🌐 Langues de sortie](#-langues-de-sortie)
- [🧭 Fonctionnement](#-fonctionnement)
- [📬 L'exécuter tous les jours](#-lexécuter-tous-les-jours)
- [🔬 Mesurer chaque modification](#-mesurer-chaque-modification)
- [📍 Feuille de route](#-feuille-de-route)
- [❓ FAQ](#-faq)
- [🤝 Contribuer](#-contribuer)

</details>

## 📸 Captures d'écran

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/app-dark.png">
  <img alt="L'application sur grand écran : l'édition du jour, les rubriques à gauche ; une phrase est surlignée et la ligne de la source dont elle provient s'affiche à côté, avec le nom de la source." src="docs/assets/app-light.png" width="100%">
</picture>

<p align="center"><sub>L'application, avec les actualités inventées de la démo. Une coche suit chaque phrase rapprochée d'une source ; cliquez pour voir cette ligne.</sub></p>

<table>
  <tr>
    <td width="50%" align="center"><img src="docs/assets/app-phone.png" alt="Deux écrans de téléphone : l'édition du jour, et un sujet avec une ligne de source ouverte et ses deux jours précédents en dessous."><br><sub><b>Sur votre téléphone</b> : une édition, et un sujet avec ses jours précédents</sub></td>
    <td width="50%" align="center"><img src="docs/assets/shot-chat.png" alt="Le brief du matin dans un canal de discussion : phrase d'ouverture, version d'une minute, puis la rubrique IA, chaque sujet avec son lien."><br><sub><b>Dans votre messagerie</b>, chaque matin</sub></td>
  </tr>
</table>

<details>
<summary><b>En chinois simplifié</b></summary>
<br>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/app-zh-dark.png">
  <img alt="La même application et la même édition en chinois simplifié." src="docs/assets/app-zh-light.png" width="100%">
</picture>
</details>

## 💡 Ce que vous pouvez en faire

- **Faites-en le vôtre.** `factpack init` vous demande sur quoi vous voulez lire, une ligne sur vous et la longueur souhaitée, puis rédige l'édition du jour. Les rubriques, les pays et les sujets, [c'est vous qui les choisissez](docs/configuration.md#sections).
- **Le lire dans votre propre application.** `factpack open` affiche dans le navigateur toutes les éditions que vous avez. Elle tourne sur votre machine, sans compte et sans rien envoyer ([guide](docs/app.md), en anglais).
- **Le recevoir dans votre messagerie.** La même édition, en version courte, chaque matin sur Discord, Telegram ou WhatsApp. Chaque sujet renvoie à ses sources.
- **Vérifier un résumé IA avant de le publier.** `factpack check draft.md -s <article-url>` signale chaque phrase dont les nombres, les noms ou les citations ne sont pas étayés par la source.
- **Ajouter une étape de vérification à votre agent.** Le skill FactPack apprend à Claude Code, Codex et d'autres agents à lancer la vérification et à corriger ce qu'elle signale avant de répondre.
- **Mesurer l'effet d'un changement de prompt ou de modèle.** Rejouez n'importe quelle journée figée dans le pipeline modifié et évaluez le rappel, un audit des phrases et un A/B à l'aveugle.

## ⚡ Pourquoi FactPack

Suivre l'actualité, c'est souvent ouvrir des dizaines d'onglets et de flux avant même de commencer à travailler. FactPack fait cette lecture pendant la nuit et dépose au matin dans votre messagerie un bulletin court, avec les liens vers les sources.

| | Résumé IA classique | FactPack |
|---|---|---|
| **Sujets** | ceux de quelqu'un d'autre | 10 rubriques générales, 37 pays, ou un sujet que vous nommez |
| **Sources** | quelques flux | 808 au catalogue ; flux morts désactivés et nouveaux éditeurs proposés automatiquement |
| **Sélection** | un seul prompt | tri par LLM → rédacteur en chef LLM → quotas, diversité et déduplication appliqués par le code |
| **Nombres inventés** | invisibles | la phrase est supprimée si ses nombres ne figurent pas dans les articles cités ; l'édition indique combien |
| **Injection de prompt** | ce que dit la page fait loi | le texte des articles est transmis comme des données ; mentions, liens et balisage sont retirés de la sortie des modèles |
| **Répétitions** | fréquentes | déduplication d'un jour à l'autre et suites explicitement signalées |
| **Qualité** | « faites-nous confiance » | une [évaluation publiée](eval/BASELINE.en.md) avec ses ratés, et une entrée figée pour chaque jour |

## ✨ Fonctionnalités

<table>
  <tr>
    <td width="33%" valign="top"><h3>📖 Sa propre application</h3>Lisez la version d'une minute ou l'édition entière. Cherchez dans tous vos jours, enregistrez ou écoutez un sujet, en clair ou en sombre. Sur téléphone aussi.</td>
    <td width="33%" valign="top"><h3>🔎 La ligne derrière une phrase</h3>Cliquez sur la coche après une phrase pour voir la ligne dont elle provient et ouvrir la page. Si une phrase a été supprimée, vous voyez laquelle et pourquoi.</td>
    <td width="33%" valign="top"><h3>🧵 Les sujets, jour après jour</h3>Un sujet qui se poursuit l'indique, et s'ouvre sur ce que vous aviez déjà lu. Suivez un nom ou un thème, ou masquez-le.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>📬 Le bulletin du matin dans votre chat</h3>Un bulletin court chaque matin sur Discord, Telegram ou WhatsApp, plus Markdown, un flux RSS et une archive git. Jamais d'envoi en double.</td>
    <td width="33%" valign="top"><h3>📡 Des centaines de sources</h3>808 sources cataloguées, des agences de presse aux revues scientifiques. Vos rubriques décident lesquelles sont lues, environ 50 à 400 par jour. Les flux morts sont retirés, de nouveaux sont proposés.</td>
    <td width="33%" valign="top"><h3>🌐 Anglais et chinois</h3>Chaque langue est rédigée avec ses propres prompts, à partir de sources dans n'importe quelle langue.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>✂️ Quotas stricts et dédoublonnage</h3>Les modèles sélectionnent et rédigent ; du code déterministe applique quotas, déduplication et diversité avant toute publication.</td>
    <td width="33%" valign="top"><h3>🤖 Skill pour agents</h3>Un seul fichier de skill pour Claude Code, Codex et plus de 50 hôtes Agent Skills : vérification, démo, bulletin.</td>
    <td width="33%" valign="top"><h3>▶️ Démo hors ligne en 2 secondes</h3>Sans clé API : <code>uvx factpack demo</code> vérifie les 6 garde-fous sur 12 articles fictifs.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>🛡️ Garde-fous factuels déterministes</h3>Vérifie les nombres par leur valeur, leur unité et leur devise, rapproche noms et citations des sources et retire le balisage pour contrer l'injection de prompt.</td>
    <td width="33%" valign="top"><h3>🧪 Vérifier n'importe quel texte</h3>Les mêmes garde-fous en CLI et en fonction Python, avec sortie JSON et codes de retour pour les agents et la CI.</td>
    <td width="33%" valign="top"><h3>⏪ Évaluations rejouables</h3>Fige les entrées de chaque jour pour rejouer une modification et évaluer le rappel, un audit des phrases et un A/B à l'aveugle.</td>
  </tr>
</table>

<div align="right"><a href="#readme-top"><sub>⬆ retour en haut</sub></a></div>

## 🔍 Les garde-fous en action

La démo exécute le vrai pipeline sur douze articles fictifs, hors ligne, sans clé API. Un modèle scripté remplace le LLM et commet les erreurs que font les vrais modèles. Tout ce qui vient ensuite est du code de production, et la démo vérifie l'édition produite pour confirmer que chaque erreur a bien été interceptée.

```bash
uvx factpack demo             # environ 2 secondes ; écrit un bulletin complet dans ~/.factpack/data/demo/
uvx factpack demo --lang zh   # idem, en chinois simplifié
uvx factpack demo --open      # la même chose, puis lecture dans l'application
```

<p align="center">
  <img src="docs/assets/demo.svg" width="760" alt="Un terminal exécutant factpack demo : 12 articles fictifs deviennent 9 sujets ; un nombre inventé, un titre erroné, une citation déformée et une injection de prompt sont interceptés ; une correspondance de valeur ($1.2bn = $1.2 billion) est conservée ; 6 garde-fous sur 6 ont tenu.">
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/guards-dark.png">
  <img alt="Avant et après les garde-fous : une affirmation non étayée de 48% de bénéfice est supprimée ; un titre annonçant une baisse de taux de 50 bp est remplacé par la formulation étayée 'holds its rate at 3.25%' ; une citation inventée est retirée ; une mention @everyone et un lien glissés par un communiqué de presse sont supprimés ; '$1.2bn' est conservé car il équivaut aux $1.2 billion de la source." src="docs/assets/guards-light.png" width="100%">
</picture>

> [!NOTE]
> **Ce que couvrent les garde-fous aujourd'hui.** Avant toute publication, du code (et non un modèle) vérifie chaque phrase écrite par un modèle par rapport à ses sources. Les nombres doivent concorder en valeur, en nature et en devise : `$1.2bn` correspond à `1.2 billion` et à `12 亿`, mais `48%` n'est pas `48`, `2 points de pourcentage` ne sont pas `2%`, et `$1.2bn` n'est pas `¥1.2bn` ; les numéraux chinois et les nombres écrits en toutes lettres en anglais sont aussi lus. Si la phrase rattache un nombre à un indicateur, à un sens de variation ou à une entreprise, la source ne doit pas le rattacher à un autre, et un bilan humain exige que la source donne ce nombre pour la même chose. Les noms en alphabet latin, les noms chinois connus, les citations (mot pour mot) et la personne citée doivent figurer dans les sources. La sortie des modèles est du texte brut : ni mentions, ni liens, ni balisage, ni code. Dans les phrases factuelles, une cause (« due to ») et la personne qui parle (« X a dit ») doivent aussi figurer dans les sources. Chaque phrase factuelle conservée porte **sa preuve** : la phrase de la source qui l'étaye, affichée sous la fiche (71 % des phrases factuelles en ont une ; 79 preuves sur 80 contrôlées étayent leur phrase). Sur 8 jours de production, les règles ont intercepté 92,4 % des erreurs introduites volontairement pour les 10 types mesurés depuis la 0.3, et 65,4 % sur 15 types incluant les négations et « fait ou prévu ». Une vérification sémantique optionnelle (`verify.mode: llm`) envoie ces phrases à un modèle qui doit citer la source mot pour mot ; avec elle, environ 86 % sur les 15 types. Passent encore : un nombre que la source emploie ailleurs sans dire ce qu'il représente, et certains changements d'entreprise quand la source ne dit pas à qui appartient le chiffre ([méthode de mesure](eval/README.en.md#guards)).

## 🧪 Vérifier n'importe quel texte

Les garde-fous fonctionnent aussi sur des textes que FactPack n'a pas écrits : un résumé, un brouillon de newsletter, la réponse d'un agent. Fournissez le texte et les sources qu'il prétend résumer.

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
<summary><b>JSON pour les agents et la CI · Python</b></summary>

`--json` affiche un rapport lisible par une machine. Le code de retour vaut `0` quand toutes les phrases passent, `3` si au moins une est signalée et `1` en cas d'entrée invalide : la CI et les agents peuvent donc s'appuyer dessus.

```bash
uv run factpack check draft.md -s https://example.com/article --json
```

```python
from factpack.check import check_text

report = check_text(draft, [source_text])
report["flagged"]      # phrases contenant un nombre, un nom ou une citation non étayés
report["clean_text"]   # les phrases étayées, nettoyées
```

Les URL sources sont récupérées de la même manière que le pipeline récupère les articles : un seul User-Agent honnête, robots.txt respecté, hôtes publics uniquement. Les affirmations sans nombre, nom ni citation ne sont pas évaluées.

</details>

## 🤖 L'utiliser depuis votre agent IA

FactPack fournit un [Agent Skill](skills/factpack/SKILL.md) : il apprend à votre agent à enregistrer un brouillon, à lancer `factpack check` sur les sources, à corriger ou supprimer chaque phrase signalée, puis à recommencer jusqu'à ce que la vérification passe. Il peut aussi lancer la démo et générer le bulletin.

| Agent | Installation |
|---|---|
| Claude Code | `/plugin install factpack --marketplace Horace-Maxwell/factpack` |
| Codex, Cursor, Gemini CLI, Copilot et autres hôtes Agent Skills | `npx skills add Horace-Maxwell/factpack -g` |
| Tout outil capable d'exécuter des commandes shell | `uvx --from git+https://github.com/Horace-Maxwell/factpack factpack check …` |

Il suffit ensuite de demander, en langage courant : *« Vérifie ce résumé par rapport à ces trois liens avant que je le publie. »*

<div align="right"><a href="#readme-top"><sub>⬆ retour en haut</sub></a></div>

## 📊 Quelle est sa précision ?

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/scoreboard-dark.png">
  <img alt="Mesure de référence publiée : rappel des incontournables 64.7% (objectif 85%), phrases factuelles non étayées 4.9% (objectif 2%), sujets à source unique 53% (objectif 35%), répétitions non signalées 0.6 par jour (objectif 0), éditions à l'heure 44 sur 47 (objectif 47 sur 47)." src="docs/assets/scoreboard-light.png" width="100%">
</picture>

| Indicateur | Référence | Objectif |
|---|---|---|
| Événements incontournables couverts le jour même | 64.7% (51 événements) | ≥ 85% |
| Phrases factuelles non étayées par leurs propres sources | 4.9% (185 phrases) | ≤ 2% |
| Sujets reposant sur une seule source | 53% | ≤ 35% |
| Répétitions d'un jour à l'autre non signalées | 0.6 / jour | 0 |
| Éditions à l'heure | 44 / 47 | 47 / 47 |

Mesuré sur 47 jours de production (sortie en chinois simplifié), 8 journées étalons annotées à l'aveugle et un audit des phrases portant sur 64 fiches échantillonnées, avec le moteur de production antérieur à cette version. Les garde-fous ont été refaits dans la 0.3.0 et mesurés séparément (erreurs introduites et phrases supprimées sur 8 jours de production, voir plus haut) ; l'audit des phrases n'a pas encore été relancé avec eux. Rapport complet, avec intervalles de confiance et types d'erreurs : [eval/BASELINE.en.md](eval/BASELINE.en.md).

<details>
<summary><b>Réserves</b></summary>

- Les journées étalons ont été annotées à l'aveugle par des sous-agents Claude à partir de références publiques (Techmeme, Wikipedia Current Events, smol AINews, résumés de clôture des marchés), sans voir le bulletin. Les jugements sur les phrases ont eux aussi été rendus par des sous-agents Claude. Ni les uns ni les autres n'ont encore été relus par une personne : considérez-les comme des annotations « silver ».
- Les juges ont vu les articles récupérés plus tard, et non le texte exact qu'avait vu le rédacteur.
- Les échantillons sont petits et les intervalles larges.

</details>

## 🚀 Démarrage rapide

```bash
uv tool install factpack     # ou : pipx install factpack
factpack init                # quelques questions, puis l'édition du jour s'ouvre dans l'application
```

Il vous demande quelles rubriques vous voulez, une ligne sur vous, la longueur que peut avoir l'édition, quel modèle la rédige, et s'il faut aussi l'envoyer dans une messagerie. La touche Entrée accepte la suggestion. Ensuite :

```bash
factpack open                # lire vos éditions, à tout moment
factpack schedule install    # en rédiger une chaque matin
factpack init                # modifier une réponse
```

**Le modèle.** Trois d'entre eux peuvent s'utiliser gratuitement ([détails](docs/configuration.md#models)) :

| | Coût | Vos actualités restent |
|---|---|---|
| **Gemini** | offre gratuite, sans carte ; pas dans tous les pays | chez Google, qui peut les utiliser pour améliorer ses produits |
| **Ollama** | gratuit, environ 8 Go sur le disque, plus lent | sur votre ordinateur |
| **OpenRouter** | modèles gratuits, assez pour environ 2 éditions par jour | chez l'hébergeur du modèle |
| **DeepSeek**, **OpenAI**, **Anthropic** | quelques centimes par édition | chez le service |

Fonctionne sous macOS et Linux (ou partout avec Docker) avec Python 3.12+. Derrière un proxy, définissez `HTTPS_PROXY`.

| Dossier de chaque jour, dans `~/.factpack/data/out/` | Contenu |
|---|---|
| `digest.json` | l'édition structurée canonique |
| `<date>-早报.md` / `<date>-brief.md` | l'édition Markdown complète (chinois / anglais) |
| `discord.txt` | la version courte pour la messagerie |
| `pool.json.gz` | l'entrée figée, pour les rejeux |

<details>
<summary><b>Avec Docker Compose (RSSHub inclus)</b></summary>

```bash
cp .env.example .env               # clé API, identifiants de diffusion
cp -r instance.example instance    # définir rsshub.base_url: http://rsshub:1200 et paths.data_dir: /data
docker compose run --rm factpack daily            # génération seule
docker compose run --rm factpack daily --send     # génération + diffusion
```

Environ 100 sources nécessitent un [RSSHub](https://github.com/DIYgod/RSSHub) auto-hébergé et restent désactivées tant que `rsshub.base_url` n'est pas défini. Voir [docs/deployment.md](docs/deployment.md).

</details>

## 🌐 Langues de sortie

| `output.language` | Statut | Couverture |
|---|---|---|
| `en` anglais | pris en charge | mesuré à côté du chinois sur une journée réelle ([résultats](eval/README.en.md#general-editions)) |
| `zh` chinois simplifié | en production | éditions quotidiennes, la mesure de référence publiée |

`factpack init` vous demande laquelle. Les sources peuvent être dans n'importe quelle langue : les nombres sont comparés par valeur d'une langue à l'autre, si bien qu'une phrase en anglais peut s'appuyer sur un communiqué de presse en chinois. L'ajout d'autres langues figure sur la feuille de route.

## 🧭 Fonctionnement

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-overview-dark.png">
  <img alt="Architecture de FactPack : sur votre machine ou en CI, une exécution quotidienne appelée toutes les 5 minutes pilote le pipeline de l'édition. Le pipeline collecte plus de 600 sources, envoie des prompts à une API de LLM compatible OpenAI et reçoit du JSON, puis transmet chaque brouillon aux garde-fous (nombres, noms, citations), qui décident de ce qui est publié en messagerie, en Markdown et en RSS. L'entrée figée de chaque jour et le registre des envois sont conservés en local pour être rejoués. Votre agent peut lancer factpack check, qui utilise le même code de garde-fous." src="docs/assets/arch-overview-light.png" width="100%">
</picture>

Au sein d'une édition, le modèle et le code travaillent à tour de rôle :

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-edition-dark.png">
  <img alt="Une édition sur deux couloirs. Le code collecte les sources du jour et les fige ; le modèle trie les regroupements et choisit les sujets retenus ; le code applique les quotas et la déduplication ; le modèle rédige les fiches à partir des articles complets ; les garde-fous du code suppriment tout nombre, nom ou citation absent des sources, puis l'édition est publiée. L'entrée de chaque jour est figée : on peut donc y rejouer une modification." src="docs/assets/arch-edition-light.png" width="100%">
</picture>

Les modèles sélectionnent et rédigent ; le code décide de ce qui peut être publié. Quotas, diversité et déduplication sont appliqués après la réponse du modèle rédacteur en chef, et les garde-fous s'exécutent sur tout ce qu'écrit un modèle. Détails : [docs/architecture.md](docs/architecture.md).

## 📬 L'exécuter tous les jours

- **Diffuser** sur Discord (webhook), Telegram, Feishu, WeCom ou DingTalk, ou sur Discord et WhatsApp via OpenClaw : `factpack daily --send`. L'envoi est idempotent : jamais de doublon.
- **Archiver** chaque journée dans un dépôt git, avec un flux RSS, des index par entité et par source, et des rapports hebdomadaires et mensuels. Un coffre Obsidian est disponible en option.
- **Auto-maintenance :** `factpack evolve` désactive les flux morts et place en file d'attente les nouveaux éditeurs découverts, en attendant votre validation.
- **Sans serveur :** forkez le dépôt, ajoutez votre clé, choisissez vos rubriques, et GitHub Actions prépare et envoie le bulletin chaque matin ([docs/github-actions.md](docs/github-actions.md)).
- **Déployer** avec `factpack schedule install` (launchd ou systemd), Docker Compose ou GitHub Actions. Une exécution manquée à cause d’un redémarrage, d’une mise en veille ou d’une coupure réseau est rattrapée automatiquement, et `factpack doctor` vérifie la machine ([docs/deployment.md](docs/deployment.md)).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-daily-run-dark.png">
  <img alt="Cycle de vie de factpack run : Attente (avant prepare_at) → Génération → Mise en attente (jusqu'à send_at) → Envoi (jamais deux fois) → Livré. Si la génération ou l'envoi échoue, il patiente de 0 à 60 minutes selon la cause, puis retente la même étape. Passé give_up_at, la journée se termine par un abandon, avec une alerte dans la messagerie et un heartbeat en échec. Un redémarrage ou une coupure réseau n'est qu'un appel manqué : le suivant reprend à partir des fichiers sur le disque." src="docs/assets/arch-daily-run-light.png" width="100%">
</picture>

Vos paramètres, vos clés et vos éditions se trouvent dans `~/.factpack`, en dehors de ce dépôt. Faites pointer `FACTPACK_INSTANCE` vers un autre dossier pour les conserver ailleurs, par exemple dans un dépôt git privé.

## 🔬 Mesurer chaque modification

```bash
uv run factpack replay --date <a-day-you-ran> --out eval/runs/my-idea --label "my idea"   # mêmes actualités, nouveau pipeline
uv run factpack eval metrics eval/runs/my-idea                                       # qualité et coût
uv run factpack eval recall eval/runs/my-idea --golden eval/golden                   # rappel des incontournables
uv run factpack eval pairwise-prepare --a eval/runs/main --b eval/runs/my-idea --out eval/runs/ab   # A/B à l'aveugle
```

`factpack daily` enregistre un pool figé pour chaque jour où il s'exécute : vous pouvez donc rejouer vos propres journées. Les journées étalons publiées proviennent de l'instance privée du mainteneur, si bien que leurs pools ne sont pas publics ; annotez vos propres journées de la même manière pour mesurer le rappel ([eval/README.en.md](eval/README.en.md)).

<div align="right"><a href="#readme-top"><sub>⬆ retour en haut</sub></a></div>

## 📍 Feuille de route

- [ ] **Davantage de langues de sortie.** Vérifier les faits une seule fois, puis rédiger nativement dans chaque langue (toutes les langues de l'UE, japonais, coréen, …).
- [ ] **Liste des incontournables.** Les calendriers de publication des résultats, macroéconomiques et réglementaires alimentent le rédacteur en chef, pour cibler les plus gros ratés relevés par notre propre évaluation.
- [ ] **Regroupement sémantique et suivi des sujets.** Embeddings multilingues et graphe de sujets persistant ; une suite doit dire ce qui est nouveau.
- [ ] **Une preuve pour chaque phrase factuelle.** Aujourd'hui, 71 % d'entre elles affichent leur phrase source ; les autres devraient aussi l'avoir, vérifiée par une seconde famille de modèles.
- [ ] **« Qu'en pensent les gens ? »** Pour tout sujet ou toute question : les points de vue distincts exprimés dans les commentaires publics et le nombre de personnes qui partagent chacun d'eux, en s'appuyant uniquement sur les API officielles des plateformes.

## ❓ FAQ

<details>
<summary><b>Dans quelles langues peut-il écrire ?</b></summary>

En anglais et en chinois simplifié : `factpack init` vous demande laquelle. Chacune a ses propres prompts, et les garde-fous sont testés dans les deux. L'ajout d'autres langues figure sur la feuille de route.

</details>

<details>
<summary><b>Quels modèles fonctionnent, et combien coûte un usage quotidien ?</b></summary>

Gemini, Ollama, OpenRouter, DeepSeek, OpenAI et Anthropic sont intégrés, et tout service doté d'une API de type OpenAI fonctionne. Les trois premiers peuvent être gratuits. Une longue édition consomme environ 220k tokens en entrée et 60k en sortie, soit quelques centimes avec les petits modèles des services payants ; une courte en consomme moins. L'édition quotidienne de FactPack lui-même tourne sur DeepSeek. Les autres ont été testés avec des simulations des services, pas encore pendant des semaines d'affilée : [ce qui a été testé](docs/configuration.md#models).

</details>

<details>
<summary><b>Quelles erreurs peuvent encore échapper aux garde-fous ?</b></summary>

Les nombres, les noms et les citations sont vérifiés de façon déterministe, de même que ce que représente un nombre quand la phrase ou la source le précise. Une affirmation qui ne contient rien de tout cela n'est pas vérifiée, pas plus qu'une causalité inversée. Une mauvaise entreprise passe aussi quand la source ne dit pas à qui appartient le chiffre : les garde-fous n'ont intercepté que 13% de ces substitutions introduites volontairement. Dans la mesure de référence (avant la 0.3.0), 4.9% des phrases factuelles n'étaient pas étayées, ou étaient contredites, par leurs propres sources ; le rapport d'évaluation détaille les types d'erreurs.

</details>

<details>
<summary><b>Comment les indicateurs de référence sur 47 jours ont-ils été annotés ?</b></summary>

Les journées étalons ont été annotées à l'aveugle par des sous-agents Claude à partir de Techmeme, Wikipedia Current Events, smol AINews et de résumés de clôture des marchés, sans voir le bulletin. Les jugements sur les phrases ont eux aussi été rendus par des sous-agents Claude. Rien de tout cela n'a encore été relu par une personne : considérez donc ces annotations comme « silver ». Les échantillons sont petits ; le rapport fournit des intervalles de confiance.

</details>

<details>
<summary><b>Faut-il un RSSHub auto-hébergé pour le faire tourner ?</b></summary>

Non. 710 des 808 sources fonctionnent sans lui. Les autres, pour la plupart des sites chinois, restent désactivées tant que `rsshub.base_url` n'est pas défini ; `docker compose` en démarre un pour vous.

</details>

<details>
<summary><b>Pourquoi le modèle de la démo est-il scripté ?</b></summary>

Pour qu'elle tourne partout en deux secondes sans clé, donne le même résultat à chaque fois et commette des erreurs connues dont vous pouvez observer l'interception. Tous les éditeurs, entreprises, personnes et lieux qui y figurent sont fictifs.

</details>

<details>
<summary><b>Respecte-t-il les éditeurs ? Est-ce un conseil en investissement ?</b></summary>

Un seul User-Agent honnête, robots.txt pour les pages d'articles, limites de connexions simultanées par hôte, `Retry-After` respecté ; le décodage des liens Google News et les sources SEC sont à activer explicitement. Et non, ce n'est pas un conseil en investissement : il résume des articles de presse et renvoie aux sources.

</details>

## 🤝 Contribuer

Les issues et les PR sont les bienvenues ; consultez [CONTRIBUTING.md](CONTRIBUTING.md), ainsi que [AGENTS.md](AGENTS.md) si vous travaillez avec un agent de code. Toute modification de la sélection, des prompts, du regroupement ou de l'ancrage dans les sources doit s'accompagner d'une exécution de l'évaluation, pour qu'on puisse voir si elle améliore les choses, et `factpack demo` doit toujours indiquer 6/6.

<a href="https://github.com/Horace-Maxwell/factpack/graphs/contributors"><img src="https://contrib.rocks/image?repo=Horace-Maxwell/factpack" alt="Contributeurs"></a>

## ⭐ Historique des étoiles

Ajoutez une étoile au dépôt pour suivre l'arrivée de nouvelles langues et les prochains rapports sur le taux d'erreur.

<a href="https://star-history.com/#Horace-Maxwell/factpack&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=Horace-Maxwell/factpack&type=Date&theme=dark">
    <img alt="Graphique de l'historique des étoiles" src="https://api.star-history.com/svg?repos=Horace-Maxwell/factpack&type=Date" width="600">
  </picture>
</a>

## 🙏 Remerciements

FactPack s'appuie sur [RSSHub](https://github.com/DIYgod/RSSHub), [trafilatura](https://github.com/adbar/trafilatura), [feedparser](https://github.com/kurtmckee/feedparser) et [httpx](https://github.com/encode/httpx), ainsi que sur les éditeurs qui proposent encore du RSS. Les schémas d'architecture sont dessinés avec [diagram-design](https://github.com/cathrynlavery/diagram-design).

## 📄 Licence

Code : [Apache-2.0](LICENSE). Annotations des journées étalons : [CC BY 4.0](eval/golden/LICENSE.md).

<div align="right"><a href="#readme-top"><sub>⬆ retour en haut</sub></a></div>
