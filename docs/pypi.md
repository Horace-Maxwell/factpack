<p align="center"><img src="https://raw.githubusercontent.com/Horace-Maxwell/factpack/main/docs/assets/banner-light.png" alt="FactPack: your personal daily news briefing agent" width="100%"></p>

**Self-hosted. Choose the topics, read it in its own app or in your chat. A free model is enough to start.**

FactPack is a self-hosted briefing agent. You choose what your brief is about: the world, your country, science, sport, a topic of your own. It reads hundreds of sources, picks what matters and writes one short edition each morning. Every story links to its sources, and a sentence whose numbers, names or quotes aren't in them is cut.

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
factpack init                   # a few questions, then today's edition opens in the app
factpack open                   # read your editions: private, on this machine
factpack schedule install       # write one every morning
```

The app shows the source line behind each checked sentence and the earlier days of each story ([guide](https://github.com/Horace-Maxwell/factpack/blob/main/docs/app.md)). Sections, sources, model services (Gemini's free tier, Ollama on your own computer, DeepSeek, OpenAI, Anthropic), chats and the schedule are covered in the [configuration guide](https://github.com/Horace-Maxwell/factpack/blob/main/docs/configuration.md).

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
