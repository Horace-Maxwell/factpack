# FactPack evaluation (eval)

[中文](README.md) · English

Goal: every change (new clustering, a prompt edit, new sources, a different model) gets numbers you can compare, not "it feels better".

## Five kinds of metric

| Kind | Command | Needs | What it measures |
|---|---|---|---|
| Deterministic metrics | `factpack eval metrics` | only digest.json | single-source share, cross-day repeats, same-day duplicates, sentences removed by checks, writing-rule violations, source concentration, freshness, on-time delivery, tokens and run time |
| Must-cover recall | `factpack eval recall` | blind labels in `eval/golden/*.json` | whether what really mattered that day was reported: must / should tiers, by section |
| Claim audit | `factpack eval claims-prepare` → judge → `claims-score` | network access to fetch sources | whether each sentence on a card is supported by the sources that card cites |
| Blinded A/B | `factpack eval pairwise-prepare` → judge → `pairwise-score` | two versions' briefs for the same day | which version is better overall; each pair is judged in both orders to cancel position bias |
| Guards | `factpack eval guards` | network access to fetch sources | how many sentences the grounding guards would cut from published cards, and how many planted errors they catch |

The "judge" step is done by a reviewer: a person, or subagents in a Claude Code session (no separate API key needed). The tools only generate self-contained task files and compute scores;
reviewers write their answers to `results/`. `eval/runs/` holds fetched article text and private brief content. It is in `.gitignore`; **do not commit it**.

<a name="guards"></a>
## Guards: cuts and planted errors

`factpack eval guards <digests> --out <dir>` measures the grounding guards (`src/factpack/grounding.py`) on real editions, with no model and no judge:

- **Cuts on published cards.** Each card's sentences are checked against the card's lead source, re-fetched today. The report lists every sentence the guards would cut, with the reason, so a reader can tell real problems from correct sentences lost.
- **Planted errors.** Sentences the guards accept get one change each: a number's value, its unit (`%` ↔ points), the currency, a casualty count, the metric or direction a number describes, a company (one the source names elsewhere, or one it never names), the end of a quote, the speaker. The report counts how many changed sentences the guards reject.

Results for 0.3.0 on 8 production days (2026-11-26 to 2026-12-03, 465 cards, 326 with readable source text, 2,042 sentences, Simplified Chinese output):

| Error planted | Sentences | Caught (0.3.0) | Caught (0.2.2) |
|---|---|---|---|
| number value changed | 583 | 96.0% | 94.7% |
| unit changed (`%` ↔ points, bare ↔ `%`) | 230 | 99.6% | 2.2% |
| currency changed | 98 | 84.7% | 0% |
| casualty / incident count changed | 11 | 81.8% | 45.5% |
| metric changed (revenue ↔ profit, users ↔ staff…) | 73 | 52.0% | 1.4% |
| direction flipped (rose ↔ fell) | 47 | 61.7% | 4.3% |
| company swapped for another one the source names | 37 | 13.5% | 5.4% |
| company swapped for one the source never names | 802 | 96.9% | 0.6% |
| end of a quote rewritten | 26 | 100% | 0% |
| speaker's name changed | 26 | 100% | 0% |
| **all** | **1,933** | **92.2%** | **29.6%** |

The 0.2.2 column comes from running the previous checker on the same sentences (the same planted sentences, scored by the old checker in a private script). On the published cards, 0.3.0 would cut 4.1% of sentences and 0.2.2 cuts 3.1%. 29 sentences (1.4%) are cut by 0.3.0 only, and 9 that 0.2.2 cut are now kept (forms it could not read, such as "both", ranges and number words). Reading the 29: about a third are names the model added from its own knowledge (a "why it matters" line that brings in a chip maker the source never mentions; a sentence that credits a published technique to the wrong lab, which is a real error), and about half are names or numbers that are probably in the parts of the material we could not rebuild (feed summaries, other outlets' headlines, text past the first 2,500 characters). One is a casualty count that differs from today's version of a live-updated article (4 in the card, 5 in the article now). Sentences with something the guards can check (a number, a name or a quote) went from 31% to 66%.

Limits: the planted errors are mechanical (one word or number changed), so these rates say how often each rule fires, not how often real model errors are caught; sources are re-fetched today; company swaps where the source does not say whose number it is mostly get through. A blind sentence audit with the new guards is the next measurement.

### 0.4.0: receipts, causes and attributions, the semantic check

Same 8 days; sources re-fetched on 2026-12-10, so 329 cards had readable text (0.3: 326).

**Rules, 15 kinds of planted error** (`factpack eval guards`):

| Error planted | Sentences | Caught |
|---|---|---|
| number value changed | 540 | 95.9% |
| unit changed | 215 | 99.5% |
| currency changed | 92 | 88.0% |
| casualty / incident count changed | 11 | 81.8% |
| metric changed | 57 | 49.1% |
| direction flipped | 45 | 60.0% |
| company swapped for another one the source names | 27 | 18.5% |
| company swapped for one the source never names | 729 | 96.0% |
| a cause the source never gives added (new) | 553 | 47.6% |
| cause and effect swapped (new) | 2 | 0% |
| statement put in another party's mouth (new) | 36 | 30.6% |
| statement negated (new) | 279 | 0% |
| done ↔ planned swapped (new) | 277 | 0% |
| end of a quote rewritten | 29 | 100% |
| speaker's name changed | 22 | 100% |
| **all** | **2,914** | **65.4%** |

The 10 kinds measured since 0.3 are at 92.4% (0.3: 92.2%). On published cards the rules cut 4.7% of sentences; the
cause and attribution guards account for 5 of the 2,009.

**Receipts.** 71% of the fact sentences left on cards get a source sentence. Two independent samples of 80 pairs were
judged (by a model run by hand, told to be strict): the first, before requiring a matching number and a minimum
score, had 65 that support the sentence fully or in part; the second, after, had 79 (30 fully, 49 in part).

**Semantic check** (`verify.mode: llm`). `factpack eval guards-semantic-prepare` routes sentences exactly as
production does and writes the production prompt; a judge answers; `guards-semantic-score` counts. The judge here was
a Claude model run by hand on 291 sentences (140 real, 151 planted the rules missed), each block with the card's whole
source. Cut rate on the real sentences: 4.3% (6), of which at least two are real mistakes (a statement attributed to
the Pentagon that came from a news report; a blog post that was a post on X). Planted errors cut: added cause 100%,
negation 100%, swapped company 100%, swapped speaker 92%, done ↔ planned 83%, metric 57%. An earlier round that sent
only a 900-character window cut 15% of real sentences, mostly because the support was elsewhere in the article.
Combining the two layers on the planted set gives an estimated 86% across all 15 kinds. Not yet measured with
DeepSeek, the production model; turn it on for a week and compare before relying on these rates.

<a name="general-editions"></a>
### 0.10.0: general editions, in English and Chinese

One real day (21 December 2026; 160 feeds, 1,798 fresh items) through the pipeline twice, once per language, with the same
eight sections: world, United States, business, technology, science, health, sport, culture. 22 stories each. The model was a small
one (Claude Haiku). The judges were three separate Claude Sonnet sessions that saw each story beside the material its writer
was given, and didn't know which prompts had written it. For the last column the same English day was written with 0.9's
prompts (Chinese, with a line asking for English) and today's guards.

| | English | Chinese | English, 0.9's prompts |
|---|---|---|---|
| Fact sentences the material doesn't support | 6 of 93 | 6 of 70 | 4 of 80 |
| Faults: unclear, a term unexplained, a fact told twice, stiff, thin, an empty "why it matters" | 12 | 25 | 24 |
| Stories without a fault | 11 of 22 | 9 of 22 | 7 of 22 |

Side by side, without knowing which was which, the judges preferred the new English story in 15 of 22 pairs and the old one in
6, with one tie. Two earlier rounds, while the prompts were being tuned, went 13 to 9 and 13 to 8.

**What this doesn't show is fewer wrong sentences.** Counting all three rounds, 12 of 261 English sentences and 12 of 224 Chinese
ones went further than their material (4.6% and 5.4%), and the old prompts were no worse. Most were small: a claim without the
person who made it, an outlet credited with another's line. The rules can't see those; the goal is 2%.

**Names in English.** `factpack eval guards` planted 84 wrong names in the first English edition. The 0.9 rules caught 55, because they
skipped the first word of a sentence; 0.10 catches all 84. On the same edition the 0.9 rules cut six correct sentences, 0.10
none. On the eight Chinese test days (329 cards, 2,009 sentences) 0.10 cuts the same 94 sentences as 0.9.

Limits: one day, one small model, 22 stories, and judges that are models too. It says that English is no longer behind
Chinese. It doesn't say what a week looks like, or what another model does with the same prompts.

## Frozen input and replay

- After the deterministic filters, `factpack daily` saves the day's input as `data/out/<day>/pool.json.gz` and the extracted article text as `texts.json.gz`.
- `factpack replay --date D --out eval/runs/<variant>` reruns clustering → triage → editor-in-chief → full text → cards → wrap-up on that same input.
  It does not send, does not write to `data/out` and does not touch `seen.sqlite`. The digests it writes carry `meta.replay` (pool source, git revision, variant name).
- Past days have no pool. `factpack pool --date D` can rebuild one from the raw fetch cache (read-only, no network),
  but the cache is kept for only `fetch.cache_retention_days` (7) days.

## A standard change evaluation

```bash
# 0. Baseline = the production version's archived output on the golden days, or a replay of current main
uv run factpack replay --date 2026-11-26 --date 2026-11-29 --out eval/runs/main --label main
# 1. The changed version
uv run factpack replay --date 2026-11-26 --date 2026-11-29 --out eval/runs/variant --label "bge-m3 clustering"
# 2. Deterministic metrics + recall (keyword)
uv run factpack eval metrics eval/runs/variant --history $ARCHIVE/v3/days --out eval/runs/variant/report
uv run factpack eval recall eval/runs/variant --out eval/runs/variant/report
# 3. Recall adjudication, claim audit, blinded A/B: generate tasks → reviewers write results → score
uv run factpack eval recall eval/runs/variant --prepare eval/runs/variant/recall-adj
uv run factpack eval claims-prepare eval/runs/variant --days 2026-11-26,2026-11-29 --out eval/runs/variant/claims
uv run factpack eval pairwise-prepare --a eval/runs/main --b eval/runs/variant --out eval/runs/ab-1
```

Merge rule: B wins ≥ 60% of the A/B comparisons (ties excluded), and must-cover recall, the unsupported-sentence rate, unlabelled cross-day repeats and the single-source share all stay the same or improve.

## Metric definitions (change this section whenever you change a definition)

- **Single-source share**: cards with `n_domains == 1` / all cards.
- **Cross-day repeat**: a card whose `title_zh` has a Chinese character-bigram Jaccard ≥ 0.5 with any card from the previous 3 calendar days; counted separately depending on whether it is labelled "follow-up" (延续).
- **Same-day duplicate pairs**: the number of card pairs on the same day with pairwise Jaccard ≥ 0.5.
- **Writing-rule violations**: length limits come from `prompts/card.md` (title 30, lede 50, body 120, why 60, context 50, next 40 characters;
  a Chinese character counts 1, any other character 0.5, spaces not counted). Also counted: banned stock phrases, page leftovers (URLs, "skip to main content" and the like), and the mistranslations "代币" and "特工" (crypto token and spy, used for "token" and "agent") in the AI section.
- **Late**: `generated_at` is after 09:00 local time, or not on the day itself.
- **Must-cover recall**: the share of blind-labelled events that a card on day D covers. A hit only on D-1 or D+1 is a "boundary hit" and reported separately.
- **Unsupported-sentence rate**: the share of fact sentences (title, body, context, next) judged unsupported or contradicted. Cards whose source text can't be retrieved are excluded.
  Reviewers see article text refetched today, not the material the writer had, so this number is an upper bound on the hallucination rate.

## Golden days

`eval/golden/`: each file is one day of blind labels (format in that directory's README). Labelers see only public material, never our briefs.
`reviewed: false` means no human has reviewed the file yet; it counts as "silver".
