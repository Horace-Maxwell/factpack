---
name: factpack
version: "0.10.0"
description: "Fact-check any AI-written text's numbers, names and quotes against its sources, or set up and build the user's own self-checking daily news brief on the topics they choose. Use when the user asks to verify a summary, newsletter, report or answer against the articles it cites, wants a daily news brief, or asks for the FactPack demo or brief."
argument-hint: 'factpack check my summary against these links | factpack demo | factpack daily brief'
allowed-tools: Bash, Read, Write
homepage: https://github.com/Horace-Maxwell/factpack
repository: https://github.com/Horace-Maxwell/factpack
author: Horace-Maxwell
license: Apache-2.0
user-invocable: true
---

# FactPack

FactPack's guards are deterministic code. Every number in a text must appear in the cited sources with the same
value, kind and currency (`12 亿`, `1.2 billion` and `$1.2bn` match; `48%` and `48` do not), and where the sentence
ties a number to a metric, a direction or a company, the source must not tie it to a different one. Names in Latin
script and well-known Chinese names must appear in the sources, quoted passages must be found word for word, and
mentions, links and markup are flagged. They do not judge claims without numbers, names or quotes, or a reversed
cause; say so when you report results.

## Run the CLI

Use the first that works:

1. `factpack ...` if it is on PATH.
2. `uv run --project <repo> factpack ...`, where `<repo>` is the directory two levels above this skill's directory
   (it contains `pyproject.toml`).
3. `uvx factpack ...` (from PyPI)

Python 3.12+ and [uv](https://docs.astral.sh/uv/) are needed. `check` and `demo` need no API key.

## Fact-check a text against its sources

When the user asks you to verify a summary, a draft, a report or your own answer:

1. Save the text to a file (for example `draft.md`). Use only sources the user gave you or the text itself cites;
   never invent one.
2. Run `factpack check draft.md -s <url-or-file> -s <url-or-file> --json`.
   Exit code 0: every sentence passed. Exit code 3: at least one sentence was flagged. Exit code 1: bad input
   (for example a source URL that could not be read).
3. For each flagged sentence (`"ok": false`): fix it from the source, or remove the sentence. `reasons` says what
   is wrong (for example `48%: not in the sources` or `34%: the sources give it for revenue, not profit`);
   `unsupported_numbers`, `unsupported_names` and `untraced_quotes` list the items; `markup` lists mentions or links
   that would be stripped before publishing.
4. Run the check again until it exits 0, then tell the user what you changed and that claims without numbers, names
   or quotes were not checked.

Source URLs are fetched politely: robots.txt is respected and only public hosts are allowed. Pass
`--ignore-robots` only if the user explicitly asks.

As a library: `from factpack.check import check_text; report = check_text(text, [source_text, ...])`.

## Show how the guards work

`factpack demo` runs the real pipeline offline on 12 fictional articles with a scripted model that invents a number,
writes a wrong headline, misquotes a CEO and obeys a prompt injection. It prints which guard caught each one and
writes a full brief to `data/demo/`. Add `--lang zh` for the Chinese edition, and `--open` to read it in the app (this
keeps running until stopped).

## Set up and build the user's own brief

Ask the user what they want in it (sections, a country, topics of their own), a line about themselves if they like, how long,
and which model service; `docs/configuration.md` in the repository lists the choices. Then write it down without questions:

```bash
factpack init --yes --language en --sections "world, uk, science, climbing: ukclimbing.com" \
  --about "a nurse in Leeds" --length short --provider gemini
```

- `gemini` and `openrouter` have free tiers, `ollama` is free and runs on the user's computer, `deepseek`, `openai` and
  `anthropic` cost a few cents an edition. Tell the user before choosing a service that sees their text.
- Never ask for the key in the chat, and never type it yourself: the user runs `factpack key <service>` in a terminal, which
  asks without showing it, tries it and stores it privately.
- Running `factpack init` again changes only what you pass and keeps the rest.

- `factpack status` shows what is configured.
- `factpack run --now` writes today's edition, and sends it if a chat is set up (then ask first). `factpack daily` builds it into
  `data/out/<date>/` and never sends.
- `factpack open` shows the editions in the app at `http://localhost:8017`, for this machine only. It runs until stopped,
  so start it in the background. `--lan` also lets the user's phone in: ask first.
- `factpack daily --send` delivers to the configured Discord, Telegram, Feishu, WeCom, DingTalk or WhatsApp targets.
  It posts messages for the user, so ask before running it.
- `factpack send-test` sends one short test message to every configured target (also a message for the user: ask first).
- Without `factpack init` it is the original edition: AI in depth, world, markets and tech, in Simplified Chinese.
- To run it every day on the user's machine: `factpack schedule install` (launchd on macOS, systemd on Linux) calls
  `factpack run` every 5 minutes, which builds and sends when due and catches up after reboots, sleep and network
  outages. It changes the user's scheduled jobs, so ask first. `factpack doctor` explains what could still stop it.
- To run it every day without a server, point the user to `docs/github-actions.md`: a fork plus repo secrets.

## Measure a change

`factpack replay --date <day> --out eval/runs/<name>` re-runs a past day's frozen input through the current
pipeline; `factpack eval metrics|recall|pairwise-prepare` score it. See `eval/README.en.md` in the repository.
