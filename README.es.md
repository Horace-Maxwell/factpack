<a name="readme-top"></a>

[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Español** · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md)

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
  <img alt="FactPack: tu agente personal de noticias diarias" src="docs/assets/banner-light.png" width="100%">
</picture>

### Autoalojado. Elige los temas y léelo en su propia aplicación o en tu chat. Para empezar basta con un modelo gratuito.

[![CI](https://img.shields.io/github/actions/workflow/status/Horace-Maxwell/factpack/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI)](https://github.com/Horace-Maxwell/factpack/actions/workflows/ci.yml)
[![Licencia](https://img.shields.io/badge/license-Apache--2.0-2a78d6?style=for-the-badge&logo=apache&logoColor=white)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![Skill para agentes](https://img.shields.io/badge/agent%20skill-Claude%20Code%20%C2%B7%20Codex-cc785c?style=for-the-badge&logo=anthropic&logoColor=white)](#-úsalo-desde-tu-agente-de-ia)

[![Demo](https://img.shields.io/badge/demo-offline%20%C2%B7%20no%20key-0b0b0b?style=flat-square)](#-las-salvaguardas-en-acción)
[![Gemini](https://img.shields.io/badge/Gemini-free%20tier-4285f4?style=flat-square&logo=googlegemini&logoColor=white)](docs/configuration.md#models)
[![Ollama](https://img.shields.io/badge/Ollama-on%20your%20computer-0b0b0b?style=flat-square&logo=ollama&logoColor=white)](docs/configuration.md#models)
[![Discord](https://img.shields.io/badge/Discord-5865f2?style=flat-square&logo=discord&logoColor=white)](docs/configuration.md#delivery)
[![Telegram](https://img.shields.io/badge/Telegram-26a5e4?style=flat-square&logo=telegram&logoColor=white)](docs/configuration.md#delivery)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-25d366?style=flat-square&logo=whatsapp&logoColor=white)](docs/configuration.md#delivery)
[![Feed RSS](https://img.shields.io/badge/RSS%20feed-f99b39?style=flat-square&logo=rss&logoColor=white)](#-ejecútalo-cada-día)

**[🚀 Inicio rápido](#-inicio-rápido)** · **[🌐 Demo en vivo](https://horace-maxwell.github.io/factpack/)** · **[🔍 Prueba la demo](#-las-salvaguardas-en-acción)** · [🧪 Verifica cualquier texto](#-verifica-cualquier-texto) · [🤖 Skill para agentes](#-úsalo-desde-tu-agente-de-ia) · [📊 Precisión](#-qué-precisión-tiene) · [🧭 Cómo funciona](#-cómo-funciona)

</div>

**En tu agente de IA** (Claude Code):

```
/plugin install factpack --marketplace Horace-Maxwell/factpack
```

**Codex, Cursor, Gemini CLI y otros entornos compatibles con [Agent Skills](https://agentskills.io):** `npx skills add Horace-Maxwell/factpack -g` · **En tu máquina:** `uv tool install factpack && factpack init`

---

FactPack es un agente de boletines autoalojado. Tú eliges de qué trata tu boletín: el mundo, tu país, la ciencia, el deporte, la IA o un tema propio. Lee cientos de fuentes, elige lo que importa y redacta una edición breve al día, en inglés o en chino. Cada noticia enlaza a sus fuentes, y si las cifras, los nombres o las citas de una frase no están en ellas, la frase se recorta.

<details>
<summary><kbd>Índice</kbd></summary>

- [📸 Capturas de pantalla](#-capturas-de-pantalla)
- [💡 Qué puedes hacer con FactPack](#-qué-puedes-hacer-con-factpack)
- [⚡ Por qué FactPack](#-por-qué-factpack)
- [✨ Características](#-características)
- [🔍 Las salvaguardas en acción](#-las-salvaguardas-en-acción)
- [🧪 Verifica cualquier texto](#-verifica-cualquier-texto)
- [🤖 Úsalo desde tu agente de IA](#-úsalo-desde-tu-agente-de-ia)
- [📊 ¿Qué precisión tiene?](#-qué-precisión-tiene)
- [🚀 Inicio rápido](#-inicio-rápido)
- [🌐 Idiomas de salida](#-idiomas-de-salida)
- [🧭 Cómo funciona](#-cómo-funciona)
- [📬 Ejecútalo cada día](#-ejecútalo-cada-día)
- [🔬 Mide cada cambio](#-mide-cada-cambio)
- [📍 Hoja de ruta](#-hoja-de-ruta)
- [❓ Preguntas frecuentes](#-preguntas-frecuentes)
- [🤝 Cómo contribuir](#-cómo-contribuir)

</details>

## 📸 Capturas de pantalla

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/app-dark.png">
  <img alt="La aplicación en una pantalla ancha: la edición del día con las secciones a la izquierda; una frase está resaltada y a su lado aparece la línea de la fuente, con su nombre." src="docs/assets/app-light.png" width="100%">
</picture>

<p align="center"><sub>La aplicación, con las noticias inventadas de la demo. Cada frase cotejada con una fuente lleva una marca; haz clic para ver esa línea.</sub></p>

<table>
  <tr>
    <td width="50%" align="center"><img src="docs/assets/app-phone.png" alt="Dos pantallas de móvil: la edición del día, y una noticia con la línea de la fuente abierta y sus dos días anteriores debajo."><br><sub><b>En el móvil</b>: una edición, y una noticia con sus días anteriores</sub></td>
    <td width="50%" align="center"><img src="docs/assets/shot-chat.png" alt="El resumen matinal en un canal de chat: frase de portada, versión de un minuto y la sección de IA, cada noticia con su enlace."><br><sub><b>En tu chat</b>, cada mañana</sub></td>
  </tr>
</table>

<details>
<summary><b>En chino simplificado</b></summary>
<br>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/app-zh-dark.png">
  <img alt="La misma aplicación y edición en chino simplificado." src="docs/assets/app-zh-light.png" width="100%">
</picture>
</details>

## 💡 Qué puedes hacer con FactPack

- **Hazlo tuyo.** `factpack init` te pregunta sobre qué quieres leer, te pide una línea sobre ti y cuánto puede ocupar, y después redacta la edición de hoy. Las secciones, los países y los temas [los eliges tú](docs/configuration.md#sections).
- **Leerlo en tu propia aplicación.** `factpack open` muestra en el navegador todas las ediciones que tienes. Funciona en tu equipo, sin cuenta y sin subir nada ([guía](docs/app.md), en inglés).
- **Recíbelo en tu chat.** La misma edición, en corto, cada mañana en Discord, Telegram o WhatsApp. Cada noticia enlaza a sus fuentes.
- **Verifica un resumen hecho con IA antes de publicarlo.** `factpack check draft.md -s <article-url>` marca cada frase cuyas cifras, nombres o citas no respalda la fuente.
- **Añade a tu agente un paso de verificación.** La skill de FactPack enseña a Claude Code, Codex y otros agentes a ejecutar la comprobación y a corregir lo que señale antes de responder.
- **Mide un cambio de prompt o de modelo.** Vuelve a ejecutar cualquier día congelado con el pipeline modificado y puntúa el recall, una auditoría de frases y una comparación A/B a ciegas.

## ⚡ Por qué FactPack

Mantenerse al día con las noticias suele implicar abrir decenas de pestañas y feeds antes de empezar a trabajar. FactPack hace esa lectura durante la noche y deja en tu chat, por la mañana, un boletín breve con enlaces a las fuentes.

| | Resumen típico con IA | FactPack |
|---|---|---|
| **Temas** | los de otra persona | 10 secciones generales, 37 países o un tema que tú indiques |
| **Fuentes** | un puñado de feeds | 808 catalogadas; los feeds muertos se desactivan y se proponen nuevos medios automáticamente |
| **Selección** | un solo prompt | triaje con LLM → LLM como jefe de redacción → cuotas, diversidad y deduplicación aplicadas en código |
| **Cifras inventadas** | invisibles | si sus cifras no están en los artículos citados, la frase se recorta; la edición indica cuántas |
| **Inyección de prompts** | lo que diga la página | el texto de los artículos se pasa como datos; las menciones, los enlaces y el marcado se eliminan de la salida del modelo |
| **Repeticiones** | frecuentes | deduplicación entre días y etiquetas explícitas de seguimiento |
| **Calidad** | "confía en nosotros" | una [evaluación publicada](eval/BASELINE.en.md) con sus fallos y una entrada congelada para cada día |

## ✨ Características

<table>
  <tr>
    <td width="33%" valign="top"><h3>📖 Su propia aplicación</h3>Lee la versión de un minuto o la edición completa. Busca en todos los días que tengas, guarda noticias o escúchalas, en claro u oscuro. También en el móvil.</td>
    <td width="33%" valign="top"><h3>🔎 La línea detrás de cada frase</h3>Haz clic en la marca que sigue a una frase para ver la línea de la que sale y abrir la página. Si se eliminó una frase, puedes ver cuál y por qué.</td>
    <td width="33%" valign="top"><h3>🧵 Las noticias, día a día</h3>Una noticia que continúa lo indica, y al abrirla ves lo que ya leíste. Sigue un nombre o un tema, u ocúltalo.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>📬 Boletín matinal en tu chat</h3>Un boletín breve cada mañana en Discord, Telegram o WhatsApp, además de Markdown, un feed RSS y un archivo git. Nunca envía dos veces.</td>
    <td width="33%" valign="top"><h3>📡 Cientos de fuentes</h3>808 catalogadas, desde agencias de noticias hasta revistas científicas. Tus secciones deciden cuáles se leen, entre unas 50 y 400 al día. Los feeds caídos se desactivan y se proponen nuevos.</td>
    <td width="33%" valign="top"><h3>🌐 Inglés y chino</h3>Cada idioma se redacta con sus propios prompts, a partir de fuentes en cualquier idioma.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>✂️ Cuotas estrictas, sin duplicados</h3>Los modelos eligen y redactan; el código determinista aplica las cuotas, la deduplicación y la diversidad antes de que se publique nada.</td>
    <td width="33%" valign="top"><h3>🤖 Skill para agentes</h3>Un único archivo de skill para Claude Code, Codex y más de 50 entornos compatibles con Agent Skills: comprobar, ejecutar la demo y generar el boletín.</td>
    <td width="33%" valign="top"><h3>▶️ Demo sin conexión en 2 segundos</h3>Sin clave de API: <code>uvx factpack demo</code> verifica las 6 salvaguardas con 12 artículos ficticios.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h3>🛡️ Salvaguardas factuales deterministas</h3>Comprueba las cifras por valor, unidad y moneda, contrasta nombres y citas con las fuentes y elimina el marcado para frenar la inyección de prompts.</td>
    <td width="33%" valign="top"><h3>🧪 Verifica cualquier texto</h3>Las mismas salvaguardas como CLI y como función de Python, con resultados en JSON y códigos de salida para agentes y CI.</td>
    <td width="33%" valign="top"><h3>⏪ Evaluaciones reproducibles</h3>Congela la entrada de cada día para que puedas volver a ejecutar un cambio y puntuar el recall, una auditoría de frases y una comparación A/B a ciegas.</td>
  </tr>
</table>

<div align="right"><a href="#readme-top"><sub>⬆ volver arriba</sub></a></div>

## 🔍 Las salvaguardas en acción

La demo ejecuta el pipeline real sobre doce artículos ficticios, sin conexión y sin clave de API. Un modelo con respuestas predefinidas ocupa el lugar del LLM y comete los mismos errores que cometen los modelos reales. Todo lo que viene después es código de producción, y la demo revisa la edición generada para confirmar que se ha detectado cada error.

```bash
uvx factpack demo             # unos 2 segundos; escribe un boletín completo en ~/.factpack/data/demo/
uvx factpack demo --lang zh   # lo mismo, en chino simplificado
uvx factpack demo --open      # lo mismo, y después leerlo en la aplicación
```

<p align="center">
  <img src="docs/assets/demo.svg" width="760" alt="Una terminal que ejecuta factpack demo: 12 artículos ficticios se convierten en 9 noticias; se detectan una cifra inventada, un titular erróneo, una cita falseada y una inyección de prompt; se conserva una coincidencia por valor ($1.2bn = $1.2 billion); 6 de 6 salvaguardas funcionaron.">
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/guards-dark.png">
  <img alt="Antes y después de las salvaguardas: se recorta una afirmación sin respaldo sobre un beneficio del 48%; un titular que anuncia una bajada de tipos de 50 pb se sustituye por el respaldado 'holds its rate at 3.25%'; se elimina una cita inventada; se quitan una mención @everyone y un enlace introducidos por un comunicado de prensa; '$1.2bn' se conserva porque equivale a los $1.2 billion de la fuente." src="docs/assets/guards-light.png" width="100%">
</picture>

> [!NOTE]
> **Qué cubren hoy las salvaguardas.** Antes de publicar, código (no un modelo) comprueba cada frase que escribe un modelo contra sus fuentes. Las cifras deben coincidir en valor, tipo y moneda: `$1.2bn` coincide con `1.2 billion` y con `12 亿`, pero `48%` no es `48`, `2 puntos porcentuales` no son `2%` y `$1.2bn` no es `¥1.2bn`; también se leen los numerales chinos y los números escritos con palabras en inglés. Si la frase asocia una cifra a una métrica, una dirección o una empresa, la fuente no puede asociarla a otra distinta, y una cifra de víctimas exige que la fuente dé ese número para lo mismo. Los nombres en alfabeto latino, los nombres chinos conocidos, las citas (palabra por palabra) y la persona citada deben aparecer en las fuentes. La salida del modelo es texto plano: sin menciones, enlaces, marcado ni código. En las frases de hechos, una causa («due to») y quien habla («X dijo») también deben estar en las fuentes. Cada frase de hechos que queda lleva **su comprobante**: la frase de la fuente que la respalda, mostrada bajo la tarjeta (el 71 % de las frases de hechos tiene uno; 79 de 80 comprobantes revisados respaldan su frase). En 8 días de producción, las reglas detectaron el 92.4 % de los errores introducidos a propósito en los 10 tipos medidos desde la 0.3, y el 65.4 % en 15 tipos que incluyen negaciones y «hecho frente a previsto». Una comprobación semántica opcional (`verify.mode: llm`) envía esas frases a un modelo que debe citar la fuente palabra por palabra; con ella, un 86 % estimado en los 15 tipos. Sigue sin detectarse una cifra que la fuente usa en otro lugar sin decir qué es, y algunos cambios de empresa cuando la fuente no dice de quién es la cifra ([cómo se midió](eval/README.en.md#guards)).

## 🧪 Verifica cualquier texto

Las salvaguardas también funcionan con textos que FactPack no ha escrito: un resumen, el borrador de una newsletter, la respuesta de un agente. Pásale el texto y las fuentes que dice resumir.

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
<summary><b>JSON para agentes y CI · Python</b></summary>

`--json` imprime un informe legible por máquina. El código de salida es `0` cuando todas las frases pasan, `3` cuando se marca alguna y `1` si la entrada no es válida, así que CI y los agentes pueden actuar en función de él.

```bash
uv run factpack check draft.md -s https://example.com/article --json
```

```python
from factpack.check import check_text

report = check_text(draft, [source_text])
report["flagged"]      # frases con una cifra, un nombre o una cita sin respaldo
report["clean_text"]   # las frases respaldadas, ya saneadas
```

Las URL de las fuentes se descargan igual que el pipeline descarga los artículos: un User-Agent honesto, respeto a robots.txt y solo hosts públicos. Las afirmaciones sin cifras, nombres ni citas no se evalúan.

</details>

## 🤖 Úsalo desde tu agente de IA

FactPack incluye una [Agent Skill](skills/factpack/SKILL.md): enseña a tu agente a guardar un borrador, ejecutar `factpack check` contra las fuentes, corregir o eliminar cada frase marcada y repetir hasta que la comprobación pase. También puede ejecutar la demo y generar el boletín.

| Agente | Instalación |
|---|---|
| Claude Code | `/plugin install factpack --marketplace Horace-Maxwell/factpack` |
| Codex, Cursor, Gemini CLI, Copilot y otros entornos compatibles con Agent Skills | `npx skills add Horace-Maxwell/factpack -g` |
| Cualquier herramienta que ejecute comandos de shell | `uvx --from git+https://github.com/Horace-Maxwell/factpack factpack check …` |

Después, pídeselo con tus propias palabras: *"Comprueba este resumen con estos tres enlaces antes de publicarlo."*

<div align="right"><a href="#readme-top"><sub>⬆ volver arriba</sub></a></div>

## 📊 ¿Qué precisión tiene?

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/scoreboard-dark.png">
  <img alt="Línea base publicada: recall de eventos imprescindibles 64.7% (objetivo 85%), frases factuales sin respaldo 4.9% (objetivo 2%), noticias con una sola fuente 53% (objetivo 35%), repeticiones sin etiquetar 0.6 al día (objetivo 0), ediciones a tiempo 44 de 47 (objetivo 47 de 47)." src="docs/assets/scoreboard-light.png" width="100%">
</picture>

| Métrica | Línea base | Objetivo |
|---|---|---|
| Eventos imprescindibles cubiertos el mismo día | 64.7% (51 eventos) | ≥ 85% |
| Frases factuales sin respaldo en sus propias fuentes | 4.9% (185 frases) | ≤ 2% |
| Noticias respaldadas por una sola fuente | 53% | ≤ 35% |
| Repeticiones entre días sin etiquetar | 0.6 / día | 0 |
| Ediciones a tiempo | 44 / 47 | 47 / 47 |

Medido en 47 días de producción (salida en chino simplificado), 8 días de referencia etiquetados a ciegas y una auditoría de frases sobre una muestra de 64 tarjetas, con el motor de producción anterior a esta versión. Las salvaguardas se rehicieron en la 0.3.0 y se midieron por separado (errores introducidos y frases eliminadas en 8 días de producción, ver arriba); la auditoría de frases aún no se ha repetido con ellas. Informe completo, con intervalos de confianza y tipos de error: [eval/BASELINE.en.md](eval/BASELINE.en.md).

<details>
<summary><b>Salvedades</b></summary>

- Los días de referencia los etiquetaron a ciegas subagentes de Claude a partir de fuentes públicas (Techmeme, Wikipedia Current Events, smol AINews, resúmenes de cierre de mercado), sin ver el boletín. Los juicios sobre las frases también los hicieron subagentes de Claude. Ninguna persona ha revisado todavía ni lo uno ni lo otro: trátalas como etiquetas "silver".
- Los evaluadores vieron los artículos descargados de nuevo más tarde, no el texto exacto que vio el redactor.
- Las muestras son pequeñas y los intervalos, amplios.

</details>

## 🚀 Inicio rápido

```bash
uv tool install factpack     # o: pipx install factpack
factpack init                # unas preguntas y la edición de hoy se abre en la aplicación
```

Te pregunta qué secciones quieres, te pide una línea sobre ti, cuánto puede ocupar la edición, qué modelo la redacta y si quieres que además se envíe a un chat. Con Enter aceptas la sugerencia. Después:

```bash
factpack open                # leer tus ediciones, cuando quieras
factpack schedule install    # redactar una cada mañana
factpack init                # cambiar cualquier respuesta
```

**El modelo.** Tres de estos se pueden usar gratis ([detalles](docs/configuration.md#models)):

| | Coste | Tus noticias se quedan |
|---|---|---|
| **Gemini** | nivel gratuito, sin tarjeta; no en todos los países | en Google, que puede usarlas para mejorar sus productos |
| **Ollama** | gratis, unos 8 GB en disco, más lento | en tu equipo |
| **OpenRouter** | modelos gratuitos, suficientes para unas 2 ediciones al día | en el proveedor que aloja el modelo |
| **DeepSeek**, **OpenAI**, **Anthropic** | unos céntimos por edición | en el servicio |

Funciona en macOS y Linux (o con Docker en cualquier sistema) con Python 3.12+. Si estás detrás de un proxy, define `HTTPS_PROXY`.

| Carpeta de cada día, en `~/.factpack/data/out/` | Qué es |
|---|---|
| `digest.json` | la edición estructurada canónica |
| `<date>-早报.md` / `<date>-brief.md` | la edición completa en Markdown (chino / inglés) |
| `discord.txt` | la versión corta para chat |
| `pool.json.gz` | la entrada congelada, para reejecuciones |

<details>
<summary><b>Con Docker Compose (incluye RSSHub)</b></summary>

```bash
cp .env.example .env               # clave de API, credenciales de entrega
cp -r instance.example instance    # define rsshub.base_url: http://rsshub:1200 y paths.data_dir: /data
docker compose run --rm factpack daily            # solo generar
docker compose run --rm factpack daily --send     # generar y entregar
```

Unas 100 fuentes necesitan un [RSSHub](https://github.com/DIYgod/RSSHub) autoalojado y permanecen desactivadas hasta que definas `rsshub.base_url`. Consulta [docs/deployment.md](docs/deployment.md).

</details>

## 🌐 Idiomas de salida

| `output.language` | Estado | Qué está cubierto |
|---|---|---|
| `en` inglés | compatible | medido junto al chino en un día real ([resultados](eval/README.en.md#general-editions)) |
| `zh` chino simplificado | en producción | ediciones diarias, la línea base publicada |

`factpack init` te pregunta cuál quieres. Las fuentes pueden estar en cualquier idioma: las cifras se comparan por valor entre idiomas, así que una frase en inglés puede basarse en un comunicado de prensa en chino. Añadir más idiomas está en la hoja de ruta.

## 🧭 Cómo funciona

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-overview-dark.png">
  <img alt="Arquitectura de FactPack: en tu máquina o en CI, una ejecución diaria que se llama cada 5 minutos pone en marcha el pipeline de la edición. El pipeline lee más de 600 fuentes, envía prompts a una API de LLM compatible con OpenAI y recibe JSON, y pasa cada borrador por las salvaguardas (cifras, nombres, citas), que deciden qué se publica en el chat, en Markdown y en RSS. La entrada congelada de cada día y el registro de envíos se guardan en local para poder volver a ejecutarlos. Tu agente puede ejecutar factpack check, que usa el mismo código de salvaguardas." src="docs/assets/arch-overview-light.png" width="100%">
</picture>

Dentro de una edición, el modelo y el código se turnan:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-edition-dark.png">
  <img alt="Una edición en dos carriles. El código recopila las fuentes del día y las congela; el modelo hace el triaje de los grupos y elige qué historias entran; el código aplica cuotas y deduplicación; el modelo redacta las tarjetas a partir de los artículos completos; las salvaguardas del código eliminan cualquier cifra, nombre o cita que no esté en las fuentes y después se publica. La entrada de cada día queda congelada, así que un cambio se puede volver a ejecutar sobre ella." src="docs/assets/arch-edition-light.png" width="100%">
</picture>

Los modelos eligen y redactan; el código decide qué se puede publicar. Las cuotas, la diversidad y la deduplicación se aplican después de que responda el modelo editor, y las salvaguardas se ejecutan sobre todo lo que escribe un modelo. Detalles: [docs/architecture.md](docs/architecture.md).

## 📬 Ejecútalo cada día

- **Envíalo** a Discord (webhook), Telegram, Feishu, WeCom o DingTalk, o a Discord y WhatsApp a través de OpenClaw: `factpack daily --send`. Es idempotente y nunca envía dos veces.
- **Archiva** cada día en un repositorio git, con un feed RSS, índices de entidades y de fuentes, e informes semanales y mensuales. La bóveda de Obsidian es opcional.
- **Automantenimiento:** `factpack evolve` desactiva los feeds muertos y pone en cola los medios recién descubiertos para que los revises.
- **Sin servidor:** haz un fork, añade tu clave, elige tus secciones y GitHub Actions genera y envía el boletín cada mañana ([docs/github-actions.md](docs/github-actions.md)).
- **Despliégalo** con `factpack schedule install` (launchd o systemd), Docker Compose o GitHub Actions. Una ejecución perdida por un reinicio, la suspensión o un corte de red se recupera sola, y `factpack doctor` revisa la máquina ([docs/deployment.md](docs/deployment.md)).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-daily-run-dark.png">
  <img alt="Ciclo de vida de factpack run: Esperar (antes de prepare_at) → Generar → Retener (hasta send_at) → Enviar (nunca dos veces) → Entregado. Si la generación o el envío fallan, espera de 0 a 60 minutos según la causa y reintenta el mismo paso. Pasado give_up_at, el día termina abandonado, con un aviso en el chat y un heartbeat fallido. Un reinicio o un corte de red solo es una llamada perdida: la siguiente continúa desde los archivos en disco." src="docs/assets/arch-daily-run-light.png" width="100%">
</picture>

Tus ajustes, claves y ediciones se guardan en `~/.factpack`, fuera de este repositorio. Apunta `FACTPACK_INSTANCE` a otra carpeta para guardarlos en otro sitio, por ejemplo en un repositorio git privado.

## 🔬 Mide cada cambio

```bash
uv run factpack replay --date <a-day-you-ran> --out eval/runs/my-idea --label "my idea"   # mismas noticias, nuevo pipeline
uv run factpack eval metrics eval/runs/my-idea                                       # calidad y costo
uv run factpack eval recall eval/runs/my-idea --golden eval/golden                   # recall de eventos imprescindibles
uv run factpack eval pairwise-prepare --a eval/runs/main --b eval/runs/my-idea --out eval/runs/ab   # A/B a ciegas
```

`factpack daily` guarda un pool congelado por cada día que se ejecuta, así que puedes volver a ejecutar tus propios días. Los días de referencia publicados proceden de la instancia privada del mantenedor, por lo que sus pools no son públicos; etiqueta tus propios días de la misma forma para medir el recall ([eval/README.en.md](eval/README.en.md)).

<div align="right"><a href="#readme-top"><sub>⬆ volver arriba</sub></a></div>

## 📍 Hoja de ruta

- [ ] **Más idiomas de salida.** Verificar los hechos una sola vez y después redactar de forma nativa para cada idioma (todos los idiomas de la UE, japonés, coreano, …).
- [ ] **Lista de eventos imprescindibles.** Calendarios de resultados empresariales, macroeconómicos y regulatorios que alimenten al editor, para atacar los mayores fallos de nuestra propia evaluación.
- [ ] **Agrupamiento semántico y seguimiento de noticias.** Embeddings multilingües y un grafo persistente de noticias; un seguimiento debe decir qué hay de nuevo.
- [ ] **Evidencia para cada frase factual.** Hoy el 71 % lleva su frase de la fuente; el resto también debería llevarla, comprobada por una segunda familia de modelos.
- [ ] **"¿Qué opina la gente?"** Para cualquier noticia o pregunta: las distintas opiniones de los comentarios públicos y cuántas personas comparten cada una, usando solo las API oficiales de las plataformas.

## ❓ Preguntas frecuentes

<details>
<summary><b>¿En qué idiomas puede escribir?</b></summary>

En inglés y en chino simplificado: `factpack init` te pregunta cuál. Cada uno tiene sus propios prompts, y las salvaguardas están probadas en ambos. Añadir más idiomas está en la hoja de ruta.

</details>

<details>
<summary><b>¿Qué modelos funcionan y cuánto cuesta usarlo a diario?</b></summary>

Gemini, Ollama, OpenRouter, DeepSeek, OpenAI y Anthropic vienen integrados, y funciona cualquier servicio con una API al estilo de OpenAI. Los tres primeros pueden ser gratis. Una edición larga usa unos 220k tokens de entrada y 60k de salida, unos céntimos con los modelos pequeños de los servicios de pago; una corta usa menos. La edición diaria del propio FactPack funciona con DeepSeek. Los demás se han probado con simulaciones de los servicios, todavía no durante semanas seguidas: [qué se ha probado](docs/configuration.md#models).

</details>

<details>
<summary><b>¿Qué errores pueden seguir escapándose a las salvaguardas?</b></summary>

Las cifras, los nombres y las citas se comprueban de forma determinista, y también a qué se refiere una cifra cuando la frase o la fuente lo dicen. Una afirmación sin nada de esto no se comprueba, ni tampoco una causa invertida. Una empresa equivocada también se cuela cuando la fuente no dice de quién es la cifra: las salvaguardas detectaron el 13% de esos cambios introducidos a propósito. En la línea base (anterior a la 0.3.0), el 4.9% de las frases factuales no tenían respaldo en sus propias fuentes o las contradecían; el informe de evaluación enumera los tipos de error.

</details>

<details>
<summary><b>¿Cómo se etiquetaron las métricas de la línea base de 47 días?</b></summary>

Los días de referencia los etiquetaron a ciegas subagentes de Claude a partir de Techmeme, Wikipedia Current Events, smol AINews y resúmenes de cierre de mercado, sin ver el boletín. Los juicios sobre las frases también los hicieron subagentes de Claude. Nada de esto lo ha revisado todavía una persona, así que trátalas como etiquetas silver. Las muestras son pequeñas; el informe incluye intervalos de confianza.

</details>

<details>
<summary><b>¿Necesito un RSSHub autoalojado para ejecutarlo?</b></summary>

No. 710 de las 808 fuentes funcionan sin él. Las demás, en su mayoría de sitios chinos, permanecen desactivadas hasta que definas `rsshub.base_url`; `docker compose` levanta uno por ti.

</details>

<details>
<summary><b>¿Por qué el modelo de la demo usa respuestas predefinidas?</b></summary>

Para que funcione en cualquier sitio en dos segundos y sin clave, dé siempre el mismo resultado y cometa errores conocidos que puedas ver cómo se detectan. Todos los medios, empresas, personas y lugares que aparecen son ficticios.

</details>

<details>
<summary><b>¿Es respetuoso con los medios? ¿Es asesoramiento de inversión?</b></summary>

Un User-Agent honesto, robots.txt para las páginas de artículos, límites de concurrencia por host y respeto a `Retry-After`; la decodificación de enlaces de Google News y las fuentes de la SEC hay que activarlas expresamente. Y no, no es asesoramiento de inversión: resume información periodística y enlaza a las fuentes.

</details>

## 🤝 Cómo contribuir

Los issues y los PR son bienvenidos; consulta [CONTRIBUTING.md](CONTRIBUTING.md), y [AGENTS.md](AGENTS.md) si trabajas con un agente de programación. Los cambios en la selección, los prompts, el agrupamiento o el anclaje a las fuentes deben ir acompañados de una ejecución de evaluación, para que podamos ver si ayudan, y `factpack demo` debe seguir informando 6/6.

<a href="https://github.com/Horace-Maxwell/factpack/graphs/contributors"><img src="https://contrib.rocks/image?repo=Horace-Maxwell/factpack" alt="Colaboradores"></a>

## ⭐ Historial de estrellas

Marca el repositorio con una estrella para seguir la llegada del soporte multilingüe y los próximos informes de tasa de error.

<a href="https://star-history.com/#Horace-Maxwell/factpack&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=Horace-Maxwell/factpack&type=Date&theme=dark">
    <img alt="Gráfico del historial de estrellas" src="https://api.star-history.com/svg?repos=Horace-Maxwell/factpack&type=Date" width="600">
  </picture>
</a>

## 🙏 Agradecimientos

FactPack se apoya en [RSSHub](https://github.com/DIYgod/RSSHub), [trafilatura](https://github.com/adbar/trafilatura), [feedparser](https://github.com/kurtmckee/feedparser) y [httpx](https://github.com/encode/httpx), y en los medios que todavía ofrecen RSS. Los diagramas de arquitectura están hechos con [diagram-design](https://github.com/cathrynlavery/diagram-design).

## 📄 Licencia

Código: [Apache-2.0](LICENSE). Etiquetas de los días de referencia: [CC BY 4.0](eval/golden/LICENSE.md).

<div align="right"><a href="#readme-top"><sub>⬆ volver arriba</sub></a></div>
