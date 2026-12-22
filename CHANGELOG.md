# Changelog

## 0.10.0 — 2026-12-21

An edition for anyone. Until now FactPack wrote one reader's edition: AI in depth, world, markets and tech, in Chinese. Now
you choose. `factpack init` asks a few questions and writes your first edition; no file to edit, no key needed if a model
runs on your computer.

- **`factpack init`.** Language, sections, a line about you, length, model, chat and time. Enter accepts the suggestion, and
  running it again changes only what you answer differently. `--yes` with flags does the same without questions, for scripts
  and agents. Settings, key and editions live in `~/.factpack`.
- **Ten general sections**: world, business, technology, science, health, climate, sport, culture, games, AI news; a section
  for each of **37 countries**; and **your own topics**, by name, by site, or both. FactPack finds the feeds of a site you
  name, and searches the news for a topic without one ([guide](docs/configuration.md#sections)).
- **195 more sources**, 808 in all. Every new one answered with current news on the day of this release.
- **English with its own prompts**, instead of Chinese ones with a line asking for English. On one real day,
  judges (another model) who didn't know which was which preferred its stories to those of the old prompts in 15 of 22 pairs,
  and found half as many faults (12 against 24; 25 in the Chinese edition of the same day). Sentences that go further than their sources
  are not rarer: 6 of 93, against 4 of 80 ([how it was measured](eval/README.en.md#general-editions)).
- **Free to start.** Gemini's free tier, OpenRouter's free models and Ollama on your own computer are built in beside DeepSeek,
  OpenAI and Anthropic ([guide](docs/configuration.md#models)). FactPack waits when a free tier says to slow down, leaves out
  request fields a service refuses, and keeps to what a small local model can take. They were tested against stand-ins that
  answer as each service's documentation says, not yet against the real ones.
- **`factpack key`** asks for a key without showing it, tries it, and stores it in a file only you can read.
- **The app is enough.** An edition no longer needs a chat to count as delivered.

**The guards read English properly now.** Trying the new edition showed what eight days of Chinese ones could not:

- A name at the start of an English sentence was not checked, and that is where English puts who did it. Of 84 wrong names
  planted in a real English edition, 55 were caught before and all 84 are now. On the eight Chinese test days the guards cut
  the same sentences as before.
- Correct sentences are no longer cut for spelling out an abbreviation (the source says "FDA", the story "Food and Drug
  Administration"), for "CFTC-regulated", or for counting other cases beside a death. In that edition of 128 sentences the
  old rules cut six correct ones, the new ones none.
- A length of time is no longer taken for a count of outages or victims ("a 65-year record is interrupted").
- "Gov.", "Rep." and "U.S." no longer end a sentence, which had cut source lines short in every language.
- Two different English stories were taken for one because both said "the", "said" and "after"; those words no longer count.
- English cover lines and figures were cut off at the length meant for Chinese.

If you already run FactPack, nothing changes until you run `factpack init`: the original edition is the default, its prompts
are the same byte for byte, and rebuilt from saved days it differs only in source lines that are now complete. An instance
directory works as before. For GitHub Actions there are two new variables, `FACTPACK_SECTIONS` and `FACTPACK_LLM_PROVIDER`
([guide](docs/github-actions.md)).

## 0.9.0 — 2026-12-21

FactPack has an app. `factpack open` shows every edition you have in your browser, with the source behind each checked
sentence. It runs on your machine, needs no account, uploads nothing and loads nothing from other sites
([guide](docs/app.md)). `factpack demo --open` fills it with invented news, and so does the
[live demo](https://horace-maxwell.github.io/factpack/).

- **The line behind a sentence.** A tick follows each sentence matched to a source. Click it to read that line and open its
  page. A story that lost a sentence to the guards can show which one, and why.
- **Three lengths**, each with its minutes: the one-minute version, the main stories, everything.
- **A story's days in order.** A story that goes on says so and lists the other days it was told on. In a sample
  of 57 links made by comparing texts on real editions, 54 were the same story; links found through a third day are looser.
- **Follow and hide.** Names and topics chosen in the app, or under `reader:` in settings, shape the next edition: followed
  stories are lifted and preferred, hidden ones left out. `reader.about`, a line about you, tells the models who they choose
  for. With nothing set, the prompts are the same byte for byte as in 0.8. What these settings do to a real edition has not
  been measured yet.
- **Also:** search over every edition, saved stories, a calendar, listening with the device's own voice, keyboard keys, light
  and dark, four text sizes, English and Chinese.
- **On your phone:** `factpack open --lan` lets in devices on your network that have the key it prints. `--host` allows a private
  HTTPS name (such as Tailscale's), which also makes it installable and readable offline.
- **As plain files:** `factpack open --out FOLDER`, for a static host.
- **Source lines are shown as the source wrote them.** They used to lose full-width punctuation and special characters.
- **The demo has four days** instead of one, so its stories have a past, and it keeps to its own folder.
- The live demo is now the app itself; the README shows it in all eight languages.

## 0.8.0 — 2026-12-21

The same edition, sooner, from less leftover code. On a saved day, run through a scripted model, 0.7.0 and 0.8.0 write
the same digest; the only difference is one source that never worked and is gone.

- **Fetching takes about half the time.** Each host has its own line of feeds, still two at a time, and the longest
  lines start first, so nothing waits at the end for one busy host. Article HTML is no longer cleaned twice, and feeds
  are read off the main loop.
- **Articles are read independently**, robots.txt is asked for once per host, and it shares a connection with the page.
  A page that trickles in for more than 40 seconds is given up.
- **Twelve model calls at a time instead of six** (`llm.workers`), for scoring, writing cards and the story memory.
- **The five-minute check is five times cheaper.** `factpack run` loads the pipeline only when there is work to do.
- **One module per stage.** `editorial.py` was five things; it is now `editorial` (choosing), `events` (what is one
  story), `articles` (pages and their dates, with the former `pagedate`), `cards` (writing) and `prompts`. Building and
  sending an edition moved from `cli` to `edition`, and the table of known names from `site` to `entities`.
- **The source catalogue is four files instead of seven and a quarter smaller**: 613 sources, 407 on by default. Gone are
  20 entries another entry overrode, 14 of kinds nothing could fetch (one was on, and failed every day), fields no code
  read, and notes from the October checks.
- Removed: settings nothing read (`llm.critic_model`, `window.undated`, `paths.style`, `paths.v1_digest_dir`), unused
  functions and fields, and the clean-up of a scheduler job that only 0.1.0 installed.

**If you import FactPack's modules**, check the names above; `factpack.check` and every command are unchanged.

Measured on one laptop on 2026-12-21. Fetching the default catalogue, twice each: 89 and 65 seconds before, 35 and 40
now, with about 11,450 items either time and half the processor time (24 → 12 s). Reading the articles of two editions,
back to back: 21 and 19 seconds before, 17 and 9 now; single runs since took 11 to 31, as one slow site can hold this up. A five-minute check with nothing to do: 0.56 →
0.11 s of processor time. The effect of more model calls at a time has not been timed; no model was called for this.

## 0.7.0 — 2026-12-21

From reading a week of editions as a reader (12-15 to 12-21, 407 cards) and checking 45 of its big single-source
stories against their pages. Two kinds of card should not have been there: old news dated today, and stories the reader
had already been told in other words.

- **Old news stays out.** A news search re-lists old articles with today's date. The article's own page now has the last
  word: when it says it was published, and last revised, more than `window.page_max_age_days` (7) days ago, the article
  is taken off its story, and a story left with no article is dropped before its card is written. For news-search
  results a printed date with a clock time counts too. Community items (forums, trending lists) are exempt: they point at
  older pages on purpose. Recorded in `meta.old_news`.
- **Story memory.** For every card, the rules look up the most similar cards of the last
  `selection.story_memory_days` (14) days, and the editor model says whether one of them told the same event and what is
  new. Then code decides. A card is dropped only when nothing is new, its headline names nobody the old card didn't, and
  it isn't one of the day's big stories; a story that goes on is labelled "延续：… 新进展：…", and what is new has to be in
  the card word for word. An unclear answer, a failed call or too many repeats at once never costs a card. It runs before
  the cover is written, so yesterday's story can't lead it. Recorded in `meta.story_memory`. It adds one editor-model call
  per ten cards.
- **Freed places stay empty.** An edition with fewer new things is shorter.
- The copyright notice reads "Copyright 2026 Horace Dong".

Measured on past editions. Old news: of the 156 cards in 68 editions that rested on a news search alone, 121 pages could
still be read; the rule removes 16, all old (9 to 251 days), and keeps the other 105. Repeats: a separate reading
of 12-15 to 12-21 (by a model given the whole week) called 54 cards repeats and 40 real updates. Before, 11 of the repeats
were labelled; now 40 are labelled or dropped (20 each), with no update and no other card lost. On seven more editions (12-08 to 12-14, 374 cards) it drops 28,
read one by one: 27 repeats and one arguable. The new-name rule came from reading those, so they are not a blind test of
it. The answers came from a stand-in model, not the one production uses.

## 0.6.3 — 2026-12-17

From reading every merge the check refused in the first five 0.6.x editions (77, 12-13 to 12-17), one by one: 62 were
right, 15 were the same event. Most of the 15 came from two gaps, both fixed.

- **A story's subject can be named differently in two copies of it.** Triage may call a regulator's fine on a company
  "the regulator" in one copy and "the company" in the other. When a subject the entity table doesn't know appears in the
  other story's headlines, and the headlines share a number or two more words of the story, the merge goes through. A
  name alone is not enough, and a broad subject ("AI", "chips", "research") never counts.
- **Two countries named together count as both.** 中美, 俄乌, 美伊 and the like are aliases of each country they name.
- **The editor merges only copies of one event.** Its prompt said to merge "other angles" of a story line into one item,
  which made the merged stories cite each other's sources. Now it picks the most important angle and leaves the rest out.
- **More is logged in each edition**, so the next check can be read instead of guessed: `meta.engine` (the version that
  wrote it), `meta.editor_merged` (every merge the editor made) and `meta.polish.calendar_dropped_items` (what left the
  calendar, and why it might be empty).

Measured on the 77 refusals, with each headline's lead name as its subject: same-event pairs merged went from 11 to 13 of
15, different-event pairs refused stayed at 57 of 62. Across 21,093 pairs of cards that went out on the same day
(12-04 to 12-17), the change allows no merge that was refused before.

## 0.6.2 — 2026-12-15

- **The guards read "over 7%" and "nearly 8%".** When the source says 7.57%, both are true, and both used to be cut, on
  cards and on the cover. A number with a rounding word (逾, 超, 近, 约, 多, 余, over, more than, nearly, about…) now
  passes when a source number lies on the side the word says, within one step of its last written digit. "Over 6%",
  "over 8%", "nearly 7%" and a bare "7%" still fail, and "no more than 7%" is not read as "more than 7%".
- A rounded number fits more source numbers than an exact one, so more is asked of it: the source sentence must share a
  name or another number with the claim, a count is backed only by a count (never by a date, a year or a percentage),
  and direction, metric, currency and company are checked on the cover lines too.

Measured on 20 past editions (718 cards). Numbers in sentences the guards accept were rounded fairly, then wrongly
("over" the next step, "nearly" the one below): fair roundings accepted went from 115 to 530 of 620, wrong ones from 197
to 239 of 1,467. The new wrong ones are mostly articles that give two close numbers for different things.
`factpack eval guards` is unchanged on its 4,365 published sentences; one planted error fewer of 6,737 is caught (an
added cause). In practice this is rare: it saves the one true cover line of 124 that 0.6.1 would have cut, and none of the
106 sentences with a rounding word that past editions dropped and whose sources can still be read.

## 0.6.1 — 2026-12-15

Two fixes from reading the first three 0.6.0 editions (12-13 to 12-15).

- **The cover lines are checked.** The day's one-line theme and the AI section's line were cleaned but not checked; now
  their numbers and names must be on the cards, like the take and the one-minute lines. A line that fails gives way to
  the editor's own, if that passes, or is left out. When the wrap-up call fails, the editor's theme, one-minute lines
  and calendar used to go out unchecked; they are checked too. On 62 past editions, 1 of 124 lines would have failed:
  "over 7%" for a fall of 7.57%, which is true, but the guards don't read "over" yet.
- **The same event merges again when its subject has two names.** 0.6.0's merge check refused 68 merges in three days.
  Read one by one, 56 were right and 12 were the same event: a country and its county, a central bank and its nickname,
  one company in two languages. Now the triage entity always counts; when the entity table doesn't know a subject, the
  headlines decide, by what they share beyond the words of their kind (funding, valuation, revenue…); and a story may
  match any report already in the event. On the 68 headline pairs this lets 11 of the 12 merge and none of the 56. Of 96,438 other pairs of
  cards from the same day, 9 would pass if triage also gave them one event name.
- **Two funding rounds are not one story.** Headlines that were alike only in their form ("raises… at a valuation of…")
  could still merge, in Chinese and in English. They can't now; none of the 184 true matches checked (headline pairs
  from the same card) is lost.
- Oracle, SoftBank and the Reserve Bank of Australia join the entity table, so the archive gets pages for them once they
  have enough stories.

The share of single-source stories rose from 49% (12-01 to 12-12) to 56% under 0.6.0. Correct refusals explain it: about
12 of those 155 cards would otherwise have shown a source that was about another story.

## 0.6.0 — 2026-12-11

Sources a card cites, and the details 0.5.0 still missed on a real edition (12-11, read in full).

- **A card no longer cites another story.** The event merge (triage slugs, fuzzy slugs and the editor's own merges)
  now refuses to join stories about plainly different subjects, judged by the entity table in all its languages.
  In a week of real editions such merges had attached five articles about one company's CEO to another company's
  leadership card, and one startup's funding round to another's, each one inflating "N 家来源印证". Simulated on
  that week's cards, the check refuses 11 of 294 extra sources, 9 of them clearly wrong. Each refusal is recorded in
  `meta.merge_rejected`.
- **Official is official, however it arrived.** A Hacker News or Lobsters item that links into an organization's own
  site (from the 211 official sources: their host, or their account path on GitHub and similar) is named after that
  organization and labelled "官方发布", not "社区信源，待核实". Unnamed sources show their host. Sources now carry
  their headline in the digest.
- **Same event, other words.** Two cards whose bodies tell the same event (Chinese character-pair Jaccard ≥ 0.2) are
  duplicates, and the card that stays takes the other's place in the one-minute version and as headline; across
  days, such a card is labelled "延续" when the headlines also overlap. A shared model name now needs more in common
  before it counts (two different benchmarks of one open model are not one story).
- **Calendar** reads "本周六", "下周三", "明天", "明年 1 月", "2027 年 4 月 1 日" against the edition's date and shows ranges
  ("12-13 至 12-16"): 12-11 kept 5 dated items instead of 1.
- **One-minute lines** that open by repeating their headline keep only the part that says why it matters.
- **Writer chatter** also covers "材料未披露", "标题强调…" and digest columns' unrelated items ("同一栏目还提到…");
  quotes and speakers get the same spacing as the rest; a proper name that starts with "Token" keeps its capital.
- **English text** is compared by words, not character pairs, in every similarity check of the polish pass.
- **Prompts**: no "从……转向／变成／走向……" in any cover line; one card, one event (a roundup column yields only
  the item its headline is about); the editor picks a roundup only when its main event has no other candidate.

Replayed on 12-04..12-11: repeats without "延续" 0.88/day → 0, same-day duplicates 0.12/day → 0, full one-minute
version 75% → 100% of days. The merge check and source naming act upstream, so they show from the next real run.

## 0.5.0 — 2026-12-11

The details a reader notices. A week of real editions (12-04 to 12-10) was read section by section, as a reader
would; what kept coming up is now fixed in code by a last pass over the built edition (`src/factpack/polish.py`), and
the rest is asked of the writer and editor in the prompts. Replayed on that week, the polish pass changes:

| | Before | After |
|---|---|---|
| Stories repeated from the last days without "延续" (per day) | 0.86 | 0 |
| Same-day duplicate pairs (per day) | 0.14 | 0 |
| Days with a full five-line one-minute version | 71% | 100% |

- **Repeats.** A selected story that matches one delivered in the last 7 days (same headline, or the same versioned
  model or product) is labelled "延续：MM-DD 已报道「…」", whether or not the editor said so; a near-identical
  headline within 3 days with no new number is not sent again. The editor now also labels repeats it misses.
- **Same day.** Two cards about the same versioned model or product, or with near-identical headlines: the less
  important one goes.
- **Hollow cards** (the guards cut most of the body, or it starts mid-thought) are dropped; writer chatter ("材料未提供
  正文") is removed; a Chinese edition's card that fell back to an English headline uses its Chinese lede instead.
- **Fields that mean nothing are removed**: "破坏性变更" outside the tech radar or without an upgrade step,
  "不同说法" that only repeat the body, "接下来" that repeats the body, quotes the body already carries or with no
  speaker, duplicate outlet names. A speaker whose role was cut off keeps the quote under the name alone.
- **The one-minute version** skips follow-ups, includes a world or markets story when the edition has one, and is
  filled to five lines from the most important cards; the headline is never a follow-up.
- **Calendar** keeps dated items from today on, in date order ("本周五" and "月底" are dropped; months, next year's
  dates and English dates are kept); **今日数字**
  does not repeat a number from the last 3 days; a cover line cut off with "…" is not shown.
- **Spacing and names** (Chinese edition): one space between Chinese and Latin text; "谷歌" → "Google" and
  "Token" → "token", as the writer's rules already asked.
- If the polish pass itself fails, the edition goes out unpolished and the error is recorded in `meta.polish`.
- **Prompts**: the editor skips repeats without a new number or decision and events older than 3 days, keeps the tech
  radar to platform changes, deprecations, CVEs and supply-chain events, keeps non-AI stories out of the AI section,
  and allows at most 2 cards per company a day. The writer names the subject in the first sentence (and says in six
  characters what an unknown company is), gives finance cards a level and a change, writes "不同说法" only for real
  disagreements, and upgrades as "action + target + version". The cover picks the one-minute version from the whole
  edition, must include central-bank decisions and major data, bans "从……转向……" in the take, and dates every
  calendar item.
- `factpack eval metrics` no longer counts spaces in the writing-length rule.

## 0.4.0 — 2026-12-11

Receipts, two new guards and an optional semantic check. Measured on the same 8 production days as 0.3 (method and
limits: [eval/README.en.md](eval/README.en.md#guards)).

- **Every fact sentence shows its source.** Each sentence left on a card (headline, body, context, what's next,
  perspectives, the quote) is stored with the source sentence that supports it (`evidence` in the digest) and shown
  under the card in the Markdown edition and on the site. A sentence with a number is only matched to a source
  sentence with the same number. 71% of fact sentences get one; on 80 judged pairs, 79 support the sentence fully or
  in part. `factpack check` returns it too (`evidence` per sentence).
- **Causes and attributions are checked in fact fields.** "因为 / 导致 / due to" needs a source sentence that shares a
  number or a name with the sentence and also states a cause; "X 称 / X said" needs a source sentence where X says
  something, or X's own publication. Not applied to the editor's lines (why it matters, the lede). On published cards
  these cut 5 of 2,009 sentences.
- **Optional semantic check** (`verify.mode: llm`, off by default). Sentences the rules cannot judge (negations, done
  vs planned, causes, who said it, sentences with nothing to anchor them) go to a model with the card's whole source.
  It must quote the source word for word, and code checks the quote; a sentence is cut only on "contradicted" or
  "unsupported", and a failed call changes nothing. With a model judge on 291 sentences, it caught 77–100% of the
  planted errors the rules miss (negation, done ↔ planned, a swapped speaker, an added cause) and cut 4.3% of the real
  sentences it was sent, some of them real mistakes. These rates come from that judge, not yet from DeepSeek.
- **Five new kinds of planted error** in `factpack eval guards`: an added cause, cause and effect swapped, a statement
  put in another party's mouth, a negation, done ↔ planned. The rules catch 92.4% of the 10 earlier kinds (0.3: 92.2%)
  and 23.9% of the new ones, 65.4% of all 2,914; with the semantic check, an estimated 86%.
- New: `factpack eval guards-semantic-prepare` / `guards-semantic-score` build the semantic check's tasks in its
  production prompt and score a judge's answers.

## 0.3.1 — 2026-12-06

Fixes from the first production edition built with 0.3.0 (2026-12-05), where 10 sentences were cut instead of the
usual 3. Two were false alarms, fixed here; the other eight named things or gave numbers that the article text
FactPack could read does not contain. The 8-day guards evaluation is unchanged (92.2% of planted errors caught, 4.1% of sentences cut).

- **List markers and exponents.** A circled list number before a name ("①Kestrel称…") no longer hides the name, and
  `10²⁶` is read as 10^26 instead of 1026. A name may follow a number with no space ("10²⁶FLOPs", "5GW").
- **"one million", "a billion", "one hundred"** are read as numbers, so "100 万 token" matches "one million tokens".
- **The cut note gives the right reason.** It said "number not in any source" for every cut sentence; now it says so
  only when every cut was a number, and "not supported by the sources" otherwise. Each card in the digest JSON has a
  new `dropped_why` list, one reason per dropped sentence ("number: 48%", "name: Acme").

## 0.3.0 — 2026-12-03

The guards were rebuilt (`src/factpack/grounding.py`) so that "checked against its sources" covers more of what a
sentence says, and measured on 8 production days: they caught 92.2% of 1,933 errors planted into published sentences,
against 29.6% for 0.2.2, and would cut 4.1% of published sentences (0.2.2: 3.1%). Method and limits:
[eval/README.en.md](eval/README.en.md#guards).

- **Numbers agree on kind and currency, not only value.** `48%` no longer matches a bare `48`, `2 percentage points`
  no longer matches `2%`, and `$1.2bn` no longer matches `¥1.2bn` (a currency on one side only still matches).
  Basis points convert to points, 成 to percent, 翻倍 to +100%, and the first number of a range takes the second's
  unit ("10-20%"). Chinese numerals (十二亿, 三成, 两倍) and English number words ("three", "tripled") are read.
- **A number must be about the same thing.** When the sentence ties a number to a metric (revenue, profit, users,
  deaths…), a direction (rose, fell) or a known company, the place in the source where that number appears must not
  tie it to a different one. Casualty and incident counts need positive support: the source sentence must give that
  number for the same thing. Single-digit counts are checked where a wrong count is serious (casualties, arrests,
  ships, aircraft, incidents); elsewhere they usually summarize items the source names one by one.
- **Names are checked.** Latin-script names (companies, products, people) and well-known names written in Chinese
  (英伟达 = Nvidia) must appear in the source. Attributions ("据 BBC 报道", "according to Reuters") are skipped; an
  acronym may match its spelled-out name; a run of names ("Ada Morrow") passes if its last part is found; names in an
  English sentence written from a Chinese source are treated as translations and not checked.
- **Quotes are matched word for word**, not by their first five words: one slip is allowed per twelve words, and
  pieces joined by "…" or split around "she said" may be apart. The named speaker must appear in the source, or the
  quote is dropped.
- The cover lines (one-minute version, the take, what's next) may only use numbers and names the grounded cards state.
- `factpack check` reports why a sentence failed (`reasons`) and the names it could not find (`unsupported_names`).
  `unsupported_numbers` now shows the number as written, with its unit ("48%").
- **New: `factpack eval guards`** measures the guards on real editions: cuts on published cards (each listed with its
  reason) and planted errors caught, by error type. Fetched article text stays in the output directory.

## 0.2.2 — 2026-12-01

- **Google News links resolve again when Google rate-limits.** Decoding a Google News link first reads the
  `news.google.com/rss/articles/…` page (the form the feeds link to), then `news.google.com/articles/…`. Google often
  answers the second with HTTP 429, which left those sources as Google News redirects in the brief.

## 0.2.1 — 2026-12-01

- **Per-source fetch options.** A source can set its own `user_agent`, and `fetcher: curl` to be fetched with the curl
  binary. The two CISA feeds use it again: they reject Python's TLS handshake, so 0.2.0 got HTTP 403 for them.
- **A local RSSHub is no longer held to `fetch.per_host` (2).** That limit is for other people's servers; RSSHub
  routes are capped by the local concurrency (6) instead.
- **Links in chat messages drop tracking parameters** (`utm_*`, `fbclid`, ...); scheme, host and path stay as
  published.
- **Google News decoding uses `fetch.user_agent`** like the rest of the fetches.
- **`deploy/macos`:** after delivery, a failed step (evolve, archive, reports) is retried on the next two calls, without
  repeating the steps that worked. Evolve's state is committed when the instance is a subdirectory of a git repo, not
  only its root. New opt-in `FACTPACK_UPDATE=release` moves the checkout to the newest release tag once a day, after
  delivery, and goes back if the new version fails to start.

## 0.2.0 — 2026-12-01

- **The daily run recovers by itself.** New `factpack run`, meant to be called every 5 minutes: each call checks whether
  today's brief is delivered and takes the next step (build, hold until `delivery.send_at`, send). A reboot, a long
  sleep or a network outage needs no special case: the first call once the machine and the network are back finishes
  the day. Before, a run missed after the last fixed time slot (for example a network that came back at noon) was not
  retried.
  - Backoff by kind of failure (network, sources, model account, configuration, delivery); one alert when the brief
    is overdue and one when the day is given up (`schedule.give_up_at`), never one per retry.
  - A brief sent more than 30 minutes late says so at the top, with the reason.
  - A run stuck past `schedule.max_run_min` is stopped by the next call.
  - Optional outside check (`monitoring.heartbeat_url`, Healthchecks.io-compatible) for a machine that is off.
  - `factpack schedule install|show|uninstall`: a launchd agent on macOS, a systemd user timer (`Persistent=true`) on
    Linux. `factpack doctor`: checks the scheduler, sleep, restart after power loss, automatic login vs FileVault,
    disk, network, key and channels, and prints fixes. `factpack status` now includes the next step and when.
  - FactPack reads `<instance>/.env` (or `$FACTPACK_HOME/.env`), so scheduled jobs need no secrets in their definition.
  - The reference macOS deployment (`deploy/macos/`) is one 5-minute job; the separate watchdog is gone.
  - The GitHub Actions workflow runs `factpack run --now` and adds three catch-up runs.
- Run without a server: `.github/workflows/daily-brief.yml` builds and sends the brief every morning in a fork or a
  private copy. State (what was sent, the last 14 days, feed health) lives in the Actions cache, so a re-run never sends
  twice; the schedule keeps itself switched on. Setup guide: `docs/github-actions.md` (and `.zh-CN.md`).
- Delivery to Feishu/Lark, WeCom (企业微信) and DingTalk group bots, with optional signing; messages are split to each
  bot's size limit.
- `FACTPACK_DELIVERY` switches channels on from the environment; `FACTPACK_LANGUAGE`, `FACTPACK_TIMEZONE` and
  `FACTPACK_RSSHUB_URL` override settings. An explicit `enabled: false` in settings still wins.
- `factpack send-test` sends one short test message to every enabled channel.
- Chat footers and the alert/attachment lines follow the output language.
- The Pages and PyPI release workflows no longer run in forks.

## 0.1.0 — 2026-12-01

First public release. The engine has produced a daily brief in production since 2026-10-15.

- Editorial pipeline: triage → editor-in-chief → code-enforced quotas → cards → grounding checks → cover.
- `factpack demo`: the real pipeline on fictional news, offline and without an API key; checks that every planted
  mistake (invented number, wrong headline, misquote, prompt injection) is caught. Also runs in CI as the end-to-end test.
- Frozen daily pools and `factpack replay` for reproducible comparisons.
- `factpack check`: the guards as a standalone tool for any AI-written text, with `--json` output and exit codes
  (0 pass, 3 flagged, 1 bad input); also `factpack.check.check_text` from Python.
- Agent skill (`skills/factpack/SKILL.md`) with Claude Code and Codex plugin manifests.
- Live demo site (GitHub Pages), rebuilt from `factpack demo` on every push, in English and Chinese.
- English output (preview): `output.language: en` switches labels, section names, length caps and the model
  instruction; English sentences are checked one at a time. `factpack demo` defaults to English (`--lang zh` for Chinese).
- Evaluation harness: deterministic metrics, recall against blind golden days, claim audit, blinded A/B.
- Instance overlay: public defaults in the repo, private settings and evolve state elsewhere; LLM keys from the environment.
- Safety: one honest User-Agent, robots.txt for article pages, per-host limits, SSRF-safe fetching, exact-host token
  handling, untrusted-data prompts and sanitized model output, quarantined source discovery, broader archive scrubbing.
- Robustness: account failures stop the run (no edition of empty cards), LLM replies are shape-checked with split retries,
  number grounding compares values with scale words at token boundaries, `daily` is locked and idempotent.
- Delivery: Discord webhooks and Telegram built in; OpenClaw (Discord/WhatsApp) optional.
- Packaging: defaults and prompts ship in the wheel; `factpack status`, `--version`.
