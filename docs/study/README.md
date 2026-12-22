# docs/study/

The final study of `airline-delays`: the microeconomics of airport congestion,
the game-theoretic model of a Stackelberg leader derived and checked in
`src/airline_delays/theory/`, and Bendinelli, Bettini & Oliveira (2016,
*Transportation Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001),
with its data, its specification, its results and the replication of Tables
2-7 made in this repository, in one work of nine chapters and seven
appendices. Every number about the model is printed by `just theory`
(`airline-delays theory`) into `reports/theory/model.json` and
`reports/theory/figures.json`; every number about the article comes from
`src/airline_delays/estimation/published.json` or from the replication's own
outputs under `reports/replication/`; every headline number is a value of
`reports/summary.json`; everything else is marked as an outside document.

The study is read in the order below. Each chapter opens by saying what the
reader will come away knowing and closes with "Where to check", the files its
numbers and figures came from; the overview says where to enter depending on what
one is looking for. The key of a number, the path of a file or the decision
behind a sentence stands in that closing section, in a table keyed by section;
chapter 5 keeps each decision beside the data choice it explains.

| File | Part | Chapter |
|---|---|---|
| [`00-overview.md`](00-overview.md) | opening | Overview: two literatures, one equation |
| [`01-the-economics-of-congestion.md`](01-the-economics-of-congestion.md) | I | The economics of airport congestion |
| [`02-game-theory-fundamentals.md`](02-game-theory-fundamentals.md) | II | Game theory: the fundamentals the model needs |
| [`03-the-congestion-game.md`](03-the-congestion-game.md) | II | The congestion game: a Stackelberg leader, derived step by step |
| [`04-from-the-model-to-the-hypotheses.md`](04-from-the-model-to-the-hypotheses.md) | III | From the model to the hypotheses: what the 2016 article set out to test |
| [`05-the-data.md`](05-the-data.md) | III | The data: from the flight record to the route x month panel |
| [`06-specification-and-identification.md`](06-specification-and-identification.md) | III | Specification and identification: 2SGMM, instruments, HAC and Kleibergen-Paap |
| [`07-results-and-replication.md`](07-results-and-replication.md) | III | The results and the replication of Tables 2-7 |
| [`08-reception.md`](08-reception.md) | III | Reception: what the field took up and what remains open |
| [`09-one-game-for-two-literatures.md`](09-one-game-for-two-literatures.md) | IV | One game for two literatures: the article's argument written as a game, after the fact |
| [`appendix-a-delay-prediction.md`](appendix-a-delay-prediction.md) | appendix | Appendix A. Beyond the article: the flight-level delay predictor |
| [`appendix-b-how-to-reproduce.md`](appendix-b-how-to-reproduce.md) | appendix | Appendix B. How to reproduce every number in this study |
| [`appendix-c-rights-and-licences.md`](appendix-c-rights-and-licences.md) | appendix | Appendix C. Rights, licences and what is published where |
| [`appendix-d-extensions.md`](appendix-d-extensions.md) | appendix | Appendix D. Extensions the repository already supports |
| [`appendix-e-other-inference-choices.md`](appendix-e-other-inference-choices.md) | appendix | Appendix E. Beyond the article: the estimates under other inference choices |
| [`appendix-f-supporting-figures.md`](appendix-f-supporting-figures.md) | appendix | Appendix F. Supporting figures |
| [`appendix-g-discussions-of-the-game.md`](appendix-g-discussions-of-the-game.md) | appendix | Appendix G. Beyond the article: five discussions of what the game leaves out |
| [`bibliography.md`](bibliography.md) | appendix | Bibliography |

Three labels run through Parts II and III. **[BVD]** marks a result of
Brueckner and Van Dender (2008) restated; **[monograph]** marks a statement of
the author's undergraduate monograph (USP, 2013), cited as an outside document,
the only admitted origin of the theory before the article; **[here]** marks
what this repository's derivation adds. Part IV, the synthesis, has its own three:
**[Article]**, **[Formalisation]** and **[Extension]**; its numbers come from
`reports/theory/unified.json`. Equations (1)-(12) keep the numbering
of Brueckner and Van Dender (2008) and of the monograph. The research note on
the data side of the monograph is `docs/notes/monograph-2013.md`.

Appendix G is an **[Extension]** from its first line. Language models wrote its
statements first, and each is kept because a check proves it. Its numbers come
from `reports/theory/discussions.json`, and the record of its sessions is
`docs/notes/discussions-2026-12-22.md`.
Its section 7 also reports a simulation of carriers that learn. That part has
no check behind it, and its numbers come from `reports/theory/learning.json`
and `reports/theory/punishment.json`.

Two marks say where a transcribed number comes from: "(article, Table N)" for
the published tables, "(monograph, outside document)" for what exists only in
the monograph. "The article's estimation panel" is the one the authors
estimated on, `data/analysis/article_panel_route_month.parquet`; "the
reconstruction panel" is the open one built here from the ANAC files,
`data/analysis/panel_route_month.parquet`. A path in backticks exists in the
repository and a cited command runs: `scripts/check_docs_paths.py` checks both.
