# License for the golden-day labels

The golden-day label files in this directory (`YYYY-MM-DD.json`) are licensed under the
[Creative Commons Attribution 4.0 International License (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
You may share and adapt them for any purpose, including commercially, as long as you give appropriate credit
("FactPack golden-day labels"), link to the license, and indicate if you made changes.

The code in this repository is licensed separately under Apache-2.0 (see [LICENSE](../../LICENSE)).

## What the files contain

For each labelled day, a list of events that a good brief should have covered:

- short event summaries written by the labelers, in English and Chinese (`summary_en`, `summary_zh`);
- metadata: section, sub-section hint, tier (`must` / `should`), approximate event time, time window;
- links to public reference pages used for labelling (`references`, `evidence`);
- keyword match groups (`match`) used for automatic recall matching.

They contain no news article text. Linked pages remain under their publishers' own terms.

The labels were produced by Claude subagents and have not yet been reviewed by a person (`reviewed: false`), so treat them as silver labels.
