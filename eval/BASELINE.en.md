# Evaluation baseline (production, 2026-10-15 to 11-30)

[中文](BASELINE.md) · English

2026-11-30. System under test: the 47 morning briefs actually delivered between 2026-10-15 and 11-30 by the production instance this engine was extracted from.

> Version note: these numbers were measured on the production engine before extraction. Since then the number check compares values with scale words at token boundaries and also covers ledes, TL;DR lines and perspectives; this hasn't been re-measured yet. It still compares a sentence's numbers with the set of numbers in the material, so a mistyped number can pass if the same number appears elsewhere in the sources.

This is the control group for every later upgrade: each change has to produce these tables on the same golden days, and it is merged only if nothing gets worse.

Method: see [README.en.md](README.en.md). Raw data and judgments live in `eval/runs/baseline/` (they contain private brief content and are not committed).

## Summary

| Dimension | Baseline | 95% interval | Phase 2 target |
|---|---|---|---|
| Must-cover events, same-day recall (51 events) | **64.7%** | 51%–76% | ≥ 85% |
| Must-cover recall (including the day before/after) | 72.5% | 59%–83% | ≥ 90% |
| Should-cover events, same-day recall (88 events) | 33.0% | 24%–43% | ≥ 50% |
| Fact sentences unsupported or contradicted (185 sentences) | **4.9%** | 2.6%–9.0% | ≤ 2% |
| Fact sentences not fully supported (including "partial") | 15.7% | 11%–22% | ≤ 8% |
| Cards with at least one unsupported sentence | 16.7% | 9%–30% | ≤ 5% |
| Single-source cards (47 days) | **53.3%** | — | ≤ 35% |
| Cross-day repeats not labelled "follow-up" | 0.6 cards/day | — | 0 |
| Body over the 120-character limit | 45% of cards | — | ≤ 10% |
| Delivered after 09:00 | 3/47 days | — | 0 (once hosting no longer depends on a single local machine) |

**The four things to fix first, by impact:**
1. **Missed important events** (recall). The missed must-cover events cluster in:
   - earnings of AI-related companies: TSMC's record quarter, Alibaba's quarterly results;
   - US regulatory actions: eight states suing OpenAI, the FTC issuing investigative orders to OpenAI and Anthropic;
   - the daily US market close and macro data: the selloff on the day CPI came in above expectations.

   Must-cover recall was only 50% in the Finance section and 60% in AI. Global was at 100%, which shows the problem is not fetching: **selection did not treat these categories as must-cover**.
2. **Factual errors** (claim audit). The 29 problematic fact sentences fall roughly into five groups:
   - numbers or metadata with no source, or copied wrong, about 7 sentences (transposed digits in a millisecond figure, star counts, scores, licenses);
   - background added that is not in the sources, about 7;
   - misattributed sources, about 5 ("according to outlet X", but that outlet is not among the sources);
   - confused subject or status, about 5 ("will launch" written as "has launched");
   - overgeneralization, about 4.

   The current number check is **substring matching**: if "15ms" is written as "51ms", it passes as long as "51" happens to appear somewhere else in the material. Phase 2's sentence-level evidence and cross-checking target exactly this.
3. **Single source.** More than half of the cards cite only one domain. Clustering is not merging different outlets' coverage of the same event, and there is no external corroboration.
4. **Writing constraints are not enforced.** The body length limit exists only in the prompt. 45% of cards exceed it; the median is 116 characters and p90 is 152. A deterministic check-and-trim step is needed after generation.

Reliability and freshness are already good and are not the bottleneck for now:
- source success rate 99.4%;
- median news age 2.9 hours;
- 0 failed LLM calls, 0 editor-in-chief fallbacks;
- same-day duplicates close to 0.

## 1. Deterministic metrics

| Metric | 47 days | 8 golden days |
|---|---|---|
| Cards per day | 56.2 | 51.8 |
| Days delivered after 09:00 | 3 | 1 |
| Single-source card share | 53.3% | 47.6% |
| Mean distinct domains per card | 2.42 | 2.87 |
| Low-confidence (L) share | 12.2% | 11.3% |
| Sentences removed by the number check / 100 cards | 13.7 | 13.5 |
| Share of cards with a sentence removed | 11.2% | 11.4% |
| Cross-day repeats not labelled follow-up / day | 0.60 | 0.12 |
| Cross-day repeats labelled follow-up / day | 0.17 | 0.12 |
| Same-day duplicate pairs / day | 0.02 | 0 |
| Distinct lead sources / day | 37 | 32.9 |
| Source concentration (HHI) | 0.040 | 0.046 |
| Leftover Google News links | 12 | 0 |
| AI sub-sections covered / day (of 22) | 20.9 | 19.4 |
| AI quota fill rate | 88.7% | 79.3% |
| Median news age (h) | 2.9 | 2.7 |
| Writing-rule violations / card | 0.54 | 0.56 |
| Input / output tokens / day | 216,623 / 58,390 | 210,868 / 58,406 |
| Run time / day | 140 s | 157 s |
| Source success rate | 99.4% | 99.4% |

Writing-rule violations in detail (47 days, 2640 cards): body too long 1189, title too long 174, context too long 35, why too long 15, next too long 4, stock phrases 3.

## 2. Must-cover recall (8 golden days)

The golden days were chosen to cover different kinds of news day:
- 10-15: market selloff;
- 10-22: Middle East tensions and oil prices;
- 10-28: three labs releasing on the same day;
- 11-06: GPT-6.2 release; that day's brief was delivered late;
- 11-19: earnings day; the AI section was not filled;
- 11-22: Sunday, little news;
- 11-26: Anthropic IPO;
- 11-29: Strait of Hormuz and a Kospi crash.

Labels were made blind by 8 Claude subagents, one per day. They saw only Techmeme, Wikipedia Current Events, smol AINews, market-close wrap-ups and Chinese tech media, never our briefs.

Matching takes two steps:
- keyword matching first;
- then a judge decides, event by event, whether any card reported the event. This step is the one that counts.

The two steps agree on 91.4% of events.

| Tier | Events | Same-day recall | Including the day before/after |
|---|---|---|---|
| Must | 51 | 64.7% | 72.5% |
| Should | 88 | 33.0% | 42.0% |

| Section | Must recall | Should recall |
|---|---|---|
| AI | 60.0% (30 events) | 26.7% (60 events) |
| Global | 100% (10) | 37.5% (8) |
| Finance | 50.0% (8) | 55.6% (9) |
| Tech radar | 33.3% (3) | 45.5% (11) |

Must-cover recall by day:
- 10-15: 50%
- 10-22: 88%
- 10-28: 71%
- 11-06: 100%
- 11-19: 71%
- 11-22: 25%
- 11-26: 57%
- 11-29: 25%

The two Sundays are lowest. Weekends have few must-cover events to begin with (4 each), so a single miss weighs heavily.

## 3. Sentence-level audit (64 cards)

Sampling:
- 8 cards per golden day: one each from Global, Finance and Tech, the rest AI cards spread across as many sub-sections as possible;
- 367 sentences in total, of which 185 are checkable fact sentences (title, body, context, next);
- lede and why are judgment sentences; only facts embedded in them are checked.

Judges ruled only against the source text the card itself cites, without outside knowledge.
- In the first round judges saw only the first 3 sources. The 20 sentences flagged as problematic on cards that had more sources were rechecked against all sources, and the recheck result stands.
- For 17 cards the source text could not be retrieved (paywall, dead link or navigation page). They are excluded from the rates.

| Scope | Sentences | Supported | Partial | Unsupported | Contradicted | Unsupported + contradicted | Not fully supported |
|---|---|---|---|---|---|---|---|
| All fact sentences | 185 | 156 | 20 | 7 | 2 | 4.9% | 15.7% |
| Title | 47 | 39 | 6 | 1 | 1 | 4.3% | 17.0% |
| Body | 110 | 93 | 11 | 5 | 1 | 5.5% | 15.5% |
| Context | 22 | 18 | 3 | 1 | 0 | 4.5% | 18.2% |
| Next | 6 | 6 | 0 | 0 | 0 | 0% | 0% |
| AI section | 143 | 120 | 16 | 5 | 2 | 4.9% | 16.1% |
| Finance section | 9 | 6 | 2 | 1 | 0 | 11.1% | 33.3% |
| Global section | 15 | 14 | 1 | 0 | 0 | 0% | 6.7% |
| Tech radar | 18 | 16 | 1 | 1 | 0 | 5.6% | 11.1% |

## 4. Limitations (please state these whenever you cite the numbers)

- **Silver labels, model judges, no human review yet.** The golden-day labels and every recall and claim judgment in this report were produced by Claude subagents. No person has reviewed them yet: every label file says `reviewed: false`, so the labels are silver, not gold.
  - Each day had a single labeler.
  - Labelers flagged their own doubts on events near the window boundaries and on events with only one source.
  - The references are mostly in English, so major events in the Chinese-language sphere may be under-labelled. That pushes recall up, because we are never penalized for missing an event nobody labelled.
  - The judges come from a different model family than the DeepSeek writer, but their rulings are still model judgments. The key conclusions (the list of misses, the example errors) were spot-checked one by one against the underlying data; that is not a substitute for human review.
- **Recall only, not precision.** The briefs carried many Chinese model releases and open-source projects that are not in the label set. Recall cannot show that value; it needs blinded A/B comparisons.
- **The claim audit used article text refetched today,** not the material the writer model saw (up to 2500 characters of main text plus the RSS summary). A paywalled article may have had a summary at the time and be an empty shell now.
  So "unsupported" is an **upper bound** on the hallucination rate. Some sentences (numbers from paywalled articles, for example) may have had a source when they were written.
- **Small samples, wide intervals.** 185 sentences and 51 must-cover events; every interval is wide. Phase 2 expands to 15 or more golden days.

## 5. Reproduce

```bash
ARCHIVE=/path/to/your/archive   # archive repo (contains v3/days/)
uv run factpack eval metrics $ARCHIVE/v3/days --out eval/runs/baseline/metrics-all
uv run factpack eval recall $ARCHIVE/v3/days --prepare eval/runs/baseline/recall-adj      # judges write adjudicated.json
uv run factpack eval recall $ARCHIVE/v3/days --adjudicated eval/runs/baseline/recall-adj/adjudicated.json
uv run factpack eval claims-prepare $ARCHIVE/v3/days --days 2026-10-15,2026-10-22,2026-10-28,2026-11-06,2026-11-19,2026-11-22,2026-11-26,2026-11-29 --per-day 8 --seed 7 --out eval/runs/baseline/claims
uv run factpack eval claims-recheck eval/runs/baseline/claims $ARCHIVE/v3/days               # after judges write results/*.json
uv run factpack eval claims-score eval/runs/baseline/claims
```

The archive of delivered briefs is private. The same commands work on your own days: pass `data/out` (or a replay output directory) instead of `$ARCHIVE/v3/days`.

## 6. Making future changes replayable

`factpack daily` now saves each day's frozen input: `data/out/<day>/pool.json.gz`, the item pool after the deterministic filters, and `texts.json.gz`, the extracted article text. With these:

- `factpack replay --date D` runs any pipeline version on exactly the same news and article text as the original run. It never sends, never writes to `data/out` and never touches `seen.sqlite`, and every digest it writes records the pool, git revision and variant label in `meta.replay`.
- `factpack eval pairwise-prepare` turns two replays of the same day into a blinded A/B comparison, judged in both orders.
- Recall, the claim audit and the deterministic metrics run unchanged on replay output, so a change is measured against identical input rather than a different news day.

The 8 golden days above predate frozen pools, so they can only score the briefs that were actually delivered. Golden days with a saved pool can compare any two versions of the pipeline. A day without a pool can be rebuilt with `factpack pool --date D` as long as its raw fetch cache still exists (`fetch.cache_retention_days`, 7 days by default).
