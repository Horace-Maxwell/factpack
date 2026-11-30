"""Evaluation kit: score delivered or replayed digests so every pipeline change is measurable.

- metrics:  deterministic per-day quality/cost metrics computed from digest.json files alone
- recall:   must-include recall against blind golden-day labels (eval/golden/*.json)
- claims:   sentence-level claim audit of cards against their source articles (judged offline)
- pairwise: blinded A/B comparison of two digest versions for the same days (judged offline)

"Judged offline" means the kit writes self-contained task files and later scores the judgments written next to
them; who judges (a person, a model run in an agent session, an API model) is outside this package.
"""
