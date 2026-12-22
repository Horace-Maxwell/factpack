<p align="center"><img src="https://raw.githubusercontent.com/Horace-Maxwell/factpack/main/docs/assets/banner-light.png" alt="FactPack: your personal daily news briefing agent" width="100%"></p>

**Self-hosted. Read it in its own app or in your chat, for under $1 a day.**

FactPack is a self-hosted briefing agent that reads ~400 sources overnight across news, AI labs, Hacker News, GitHub, arXiv and markets. It picks what matters and sends one short brief to Discord, Telegram or WhatsApp each morning. Every story links to its sources, numbers are checked against them, and it runs for under US$1 a day.

**[Live demo](https://horace-maxwell.github.io/factpack/)** · **[GitHub](https://github.com/Horace-Maxwell/factpack)** · [Changelog](https://github.com/Horace-Maxwell/factpack/blob/main/CHANGELOG.md)

## Try it

Two seconds, offline, no API key. The demo runs the real pipeline on fictional news and shows each mistake the guards catch.

```bash
uvx factpack demo
uvx factpack demo --open      # then read it in the app, in your browser
uvx factpack demo --lang zh   # 简体中文
```

## Run it

```bash
uv tool install factpack        # or: pipx install factpack
export FACTPACK_DEEPSEEK_API_KEY=sk-...   # or any OpenAI-compatible provider
factpack status                 # what's configured: key, sources, RSSHub, delivery targets
factpack daily                  # build today's brief (nothing is sent)
factpack open                   # read your editions in the app: private, on this machine
factpack daily --send           # build and deliver
```

The app shows the source line behind each checked sentence and the earlier days of each story ([guide](https://github.com/Horace-Maxwell/factpack/blob/main/docs/app.md)). Sources, delivery targets, the output language and the daily schedule are covered in the [configuration guide](https://github.com/Horace-Maxwell/factpack/blob/main/docs/configuration.md).

## Check any text

The same guards work on text FactPack didn't write: a summary, a newsletter draft, an agent's answer.

```bash
factpack check draft.md -s https://example.com/article --json
```

The exit code is `0` when every sentence passes, `3` when any is flagged and `1` for bad input. From Python: `from factpack.check import check_text`.

## In your AI agent

```
/plugin install factpack --marketplace Horace-Maxwell/factpack   # Claude Code
npx skills add Horace-Maxwell/factpack -g                        # Codex, Cursor, Gemini CLI and other Agent Skills hosts
```

Apache-2.0.
