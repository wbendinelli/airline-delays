# airline-delays

[![CI](https://github.com/wbendinelli/airline-delays/actions/workflows/ci.yml/badge.svg)](https://github.com/wbendinelli/airline-delays/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](./LICENSE)
[![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-lightgrey.svg)](./LICENSE-CC-BY-4.0.md)
[![Article DOI](https://img.shields.io/badge/article%20DOI-10.1016%2Fj.tra.2016.01.001-blue.svg)](https://doi.org/10.1016/j.tra.2016.01.001)

> **Tier:** `C` · **Class:** `Research`

[English](README.md) · [Português](README.pt-BR.md)

**Two literatures on airline delays, one equation, one game: congestion
internalised at the airport, competition on the route. Brazil's scheduled
domestic flights 2000-2013: open data, code, theory.**

## Overview

Two literatures studied airline delays apart. One looks at the airport: a
carrier that dominates it bears much of the delay its own flights cause, so it
has a reason to hold congestion down. The other looks at the route: punctuality
is part of quality, and a carrier that faces little competition has less reason
to supply it. The first treats the routes out of an airport as alike. The
second leaves the airport out. The same word, concentration, should then lower
delay in one place and raise it in the other.

Bendinelli, Bettini & Oliveira (2016, *Transportation Research Part A* 85,
39-52, doi 10.1016/j.tra.2016.01.001) put both in one equation and estimated
them together, on a route by month panel of Brazil's scheduled domestic
flights. Both effects are there at once, with opposite signs.

This repository gathers what stands around that article: its estimation panel,
its tables re-estimated, the game its argument describes, and what was built
beyond it. Whatever goes beyond the article says so where it stands. The
repository is published by the article's first author.

### The finding: concentration cuts both ways

![A typical rise in concentration on the route comes with 1.9 points more late flights; at the endpoint city, with 1.6 fewer](reports/exhibits/figures/magnitudes.svg)

*[Extension] The figure is this repository's reading of the article's baseline
in percentage points. The article reports coefficients on the log-odds.*

The baseline is the article's Table 3, column (2), estimated by two-step GMM
with instruments. Concentration on the route enters with a positive
coefficient, and concentration at the more concentrated endpoint city with a
negative one. Read at the mean share of late flights, 23.8%, a typical rise in
route concentration goes with about 1.9 more late flights in a hundred, and a
typical rise at the endpoint city with about 1.6 fewer. Those are the
coefficients re-estimated here, which the figure draws with their intervals;
the published ones give 1.8 and 1.6. A typical rise is one standard deviation
within a route.

| Estimator | `rthhi` (route HHI) | `maxcthhi` (endpoint-city HHI, larger of the two) | `lcc` (route) | `maxalccfu` (endpoint cities) | N |
|---|---|---|---|---|---|
| 2SGMM (article, Table 3, col. 2) | +0.819** (0.410) | -1.514*** (0.527) | -0.041 (0.072) | -0.423** (0.179) | 19,419 |
| OLS (article, Table 6, col. 2) | -0.313*** (0.068) | +0.106 (0.196) | -0.164*** (0.033) | -0.179 (0.137) | 19,590 |

Standard errors in parentheses; the stars are the article's significance
levels. The regressand is `ODDS`, the log-odds of the share of the
full-service carriers' (TAM, the Varig group, Transbrasil, Vasp) arrivals more
than fifteen minutes late in the route-month.

The article reads the city coefficient as clear evidence that dominant carriers
internalise congestion, its first hypothesis, and the route coefficient as
evidence for the relation between competition and service quality, its second
(article, Section 4). Least squares gives route concentration the opposite
sign, which is why the instruments matter. That reversal is a statement about
the `ODDS` columns.

On the low-cost carrier the article is more guarded, and so is this page. It
reports some evidence that a low-cost carrier at either endpoint city lowers
the full-service carriers' delay odds, and none that it shortens the delays:
the coefficient carries two stars in the odds column and none in the two
minutes columns (article, Table 3, cols. 2, 4 and 6). This is the "non-price
spillover" of the title. The carrier's presence on the route itself is not
significant for the odds and enters positively at the ten per cent level in
the minutes columns (article, Table 3, cols. 4 and 6).

### Two literatures, one equation

| | The airport literature | The route literature | The article |
|---|---|---|---|
| Mechanism | congestion internalisation | competition and service quality | both, in parallel |
| Concentration in the equation | at the airport | on the route | on the route (`rthhi`) and at the airport (`maxcthhi`) |
| What it assumes | routes out of an airport are alike | no effect comes from the airport | neither |
| Hypothesis | H1: concentration lowers delay | H2: concentration raises delay | H1, H2 and H3, the low-cost carrier |
| Sign in the baseline | | | negative at the airport, positive on the route |

The two readings point to opposite policies on slots, airport pricing and
mergers, so they had to be estimated together. Chapter 4 of the study,
`docs/study/04-from-the-model-to-the-hypotheses.md`, sets the argument out with
the article's own references.

### One game for both

![The route coefficient is the one that needs the airport term beside it](reports/theory/figures/unified_two_concentrations.svg)

The article states its argument in words and has no formal model. Chapter 9 of
the study, `docs/study/09-one-game-for-two-literatures.md`, writes it as one
game with two choices: how many flights to put through the airport, and how
much punctuality to supply on the route. In that game delay falls with
concentration at the airport and rises with concentration on the route, the
two signs of the baseline. The game was written after the estimates were
published. It is exposition, not a test, and nothing in it is estimated. Its
28 statements are checked symbolically, each beside a false neighbouring
statement that the same check rejects.

The foundations are in chapters 2 and 3: game theory from the first
definitions to the leader and follower model of airport congestion, with 29
identities checked. Three extensions under `docs/extensions/` take the game
further: to a fringe of small carriers, to an entrant that first threatens and
then arrives, and to one toll against a toll per carrier or traded slots, with
46 more checks. None of their predictions is tested on data, and each page
says what it cannot claim.

### Beyond the article: the two signs under other choices

**[Extension]** The article tested its residuals, found heteroskedasticity and
autocorrelation, and used Newey-West standard errors (article, Section 3.4).
That is the first row. The other rows ask what the article did not ask: what
happens when the errors are grouped by route or by city pair.

| Errors, in the baseline re-estimated here | Route concentration | City concentration | First-stage F |
|---|---|---|---|
| Newey-West, the article's choice | +0.903 [0.399] | -1.484 [0.521] | 32.2 |
| Clustered by route | +0.815 [0.560] | -1.452 [0.787] | 9.2 |
| Clustered by city pair | +0.816 [0.585] | -1.404 [0.930] | 4.8 |

The two signs are the same under all seven choices that were run, in the odds
and in the minutes of delay. What moves is how far each coefficient stands from
zero, and how strong the first stage is: both weaken when the errors are
clustered. A specification curve then crosses the estimator, the errors, the
sample and the controls in 504 combinations. Both concentrations carry the
article's sign in all 336 instrumented ones. Route concentration is
distinguishable from zero at 5% in 133 of them and city concentration in 232.

Three further sections ask how much rests on the instruments. The
Anderson-Rubin confidence set does not depend on the strength of the first
stage. For the odds, the pair of zeros is outside it under the article's
errors and under one more choice, and inside it under the other five; taken
one coefficient at a time, its range includes zero under all seven. With one
instrument left out at a time, no overidentification test rejects at the ten
per cent level in the odds column, and the identification of the minutes
column rests on one of the instruments. The 891 route-months that the log-odds
drops, where no flight or every flight was late, return when the share itself
is the outcome: both signs are the article's in all six rows.

Appendix E of the study, `docs/study/appendix-e-other-inference-choices.md`,
shows every row, favourable or not, and gives no verdict of its own: no choice
there is the correct one by construction. Its last section asks what the two
coefficients would be with the controls entered through a learned function. A
protocol fixed before any estimate stopped it at the first stage, and no
coefficient was estimated.

## What is here

| To | Start at |
|---|---|
| read the argument in one sitting | `docs/study/00-overview.md`, then chapters 4, 7 and 9 of `docs/study/` |
| study the game theory | chapters 2, 3 and 9, then `docs/extensions/README.md` |
| see the published tables beside the re-estimated ones | `reports/replication/tables.md` |
| see the estimates under other choices | `docs/study/appendix-e-other-inference-choices.md` |
| read what a regulator could argue from the two signs | `docs/extensions/implications-for-policy.md`, an extension |
| use the data | `data/README.md`, `docs/dictionary.md`, `datapackage.json` |
| see how the code is built | `docs/architecture.md` |
| predict the delay of a flight | `docs/study/appendix-a-delay-prediction.md` |
| reproduce any number | `docs/study/appendix-b-how-to-reproduce.md` |

Four products sit under those pages:

- **The article's estimation panel**, the panel the authors estimated Tables
  2-7 on, published here as `data/analysis/article_panel_route_month.parquet`
  (24,589 route-months x 52 columns), with Tables 2-7 re-estimated in
  `reports/replication/`.
- **The open reconstruction panel**,
  `data/analysis/panel_route_month.parquet`: 31,313 route-months x 228
  columns, 310 routes, 168 months, 27 nodes, built from 13,618,329 flight legs
  from 168 monthly files of ANAC's records.
- **The theory**, derived symbolically and checked by `just theory` into
  `reports/theory/`: the congestion model of chapters 1 to 3, the game of
  chapter 9 and its three extensions.
- **The delay predictor**: gradient-boosted trees (XGBoost) on 10,177,300
  scheduled flights and 46 day-ahead features, evaluated out of time in
  `reports/prediction/`.

The two panels share the universe, the node map and the carrier sets recorded
in `DECISIONS.md`. The reconstruction follows the article's convention where
the article states one and declares its own where it does not.

## Quickstart

Python 3.12 through `uv`. The smallest reproduction runs offline on the
committed fixture of 19,715 flight legs in about two seconds once the environment
exists (the first `uv run` builds it, which takes longer); the re-estimation
of Tables 2-7 on the committed article panel takes under a minute.

```bash
git clone https://github.com/wbendinelli/airline-delays.git
cd airline-delays && uv sync
just demo       # fixture -> fact table -> reconstruction panel -> Table 2, offline
just estimate   # Tables 2-7 re-estimated on the article's estimation panel
just theory     # the model, the game and its extensions, derived and checked
```

## Reproducing

One machine (16 GB RAM, 10 cores) rebuilds everything from ANAC's files, one
year at a time. Each recipe wraps one command of `uv run airline-delays --help`;
`just pipeline` runs the stages from `data/staged/` onward, and
`just pipeline-full` adds the download, the parse and the prediction.

| Stage | Recipe | Reads -> writes | Wall time |
|---|---|---|---|
| Ingest | `just fetch` | ANAC's monthly CSVs -> `data/raw/` (168 files, 2.17 GB), each checked against `data/raw/manifest.json` | 17.0 min |
| Staging | `just stage` | `data/raw/` -> `data/staged/year=YYYY/part-0.parquet`, 13,618,329 legs | one year at a time |
| Reference | `just reference` | validates every row of `data/external/*.csv` | seconds |
| Fact | `just fact` | staged legs -> `data/analysis/fact_group_route_month.parquet` and the two city projections | 9 s |
| Panel | `just panel` | fact table -> `data/analysis/panel_route_month.parquet`, `docs/dictionary.md`, `datapackage.json` | 7 s |
| Article panel | `just article-panel` | the authors' base -> `data/analysis/article_panel_route_month.parquet`, once, on the owner's machine | n/a |
| Estimation | `just estimate` | article panel -> `reports/replication/` | under a minute |
| Other choices, an extension | `just robustness` | article panel -> `reports/replication/`, Appendix E | see Appendix B |
| Entry as an event, an extension | `just event-study` | reconstruction panel -> `reports/extensions/` | see Appendix B |
| Prediction | `just predict-dataset`, `just predict` | staged legs -> `data/derived/ml/` -> `reports/prediction/` | 27 s, then 1,658 s |
| Theory | `just theory` | `src/airline_delays/theory/` -> `reports/theory/` | see Appendix B |
| Reporting | `just exhibits`, `just summary` | the artefacts -> `reports/exhibits/`, `reports/summary.json` | seconds |

Appendix B of the study, `docs/study/appendix-b-how-to-reproduce.md`, lists the
program behind every table and figure and the time and memory each offline
recipe took, as measured in `reports/requirements.json`.

## Results at a glance

### Replication

Tables 2-7 re-estimated on the article's estimation panel track the published
tables closely without matching them cell for cell; each gap is measured in
published standard errors:

| Table | Coefficients | Same sign | Same verdict at 5% | Within half a s.e. | Median gap (s.e.) | Largest gap (s.e.) |
|---|---|---|---|---|---|---|
| Table 3, 2SGMM | 60 | 60 | 59 | 53 | 0.24 | 0.69 |
| Table 4, robustness | 66 | 65 | 62 | 51 | 0.22 | 0.91 |
| Table 5, LIML | 60 | 59 | 60 | 53 | 0.23 | 0.67 |
| Table 6, OLS | 60 | 59 | 56 | 51 | 0.12 | 0.94 |
| Table 7, departures | 60 | 59 | 59 | 51 | 0.24 | 0.66 |

Across the five tables, 306 coefficients are compared: 302 carry the published
sign, 296 keep the published verdict at the five per cent level, 259 (84.6 per
cent) sit within half a published standard error, and the largest gap is 0.94
standard errors. None of the 10 cells whose verdict changes is a
market-structure coefficient of Table 3. The sign reversal between least
squares and 2SGMM in the `ODDS` columns is a pattern over 12 comparisons: the
published tables invert 4 of them, all 4 inversions reproduce, and the pattern
agrees in 12 of 12. The re-estimated samples hold
20,447-20,630 observations against 19,408-19,590 published, 5.3 per cent more.
Table 2's 13 descriptive variables and 91 correlations are recovered; the largest absolute difference in a correlation is 0.012.

### Theory

Three layers, each checked by `sympy` every time `just theory` runs. The
congestion model of chapters 1 to 3: 29 identities and 11 figures. The game of
chapter 9: 28 checks. The three extensions of that game: 46 checks. Two results
the derivation sharpens. With the same fare, tax and seats for both carriers,
the leader flies at least twice the follower's flights under convex congestion
cost and exactly twice under linear cost. And when the efficient traffic is
split equally, the toll that corrects the leader is three quarters (0.75) of
the marginal congestion damage at the optimum under linear cost, while a
single toll for leader and follower alike is two thirds of it.

**[Extension]** Appendix G of the study takes the five things the game leaves
out (airlines that are not alike, the value of a retained passenger, a route
with two endpoints, a schedule that can be padded, the game played again) and
adds each to it, with 20 more checks. Language models wrote its statements
first, and each is kept because `sympy` proves it. The sessions are archived
whole under `discussions/`, and `just discussions` runs them again. Its section
on the repeated game also reports a simulation of carriers that learn, which a
protocol fixed in advance closed at its second pilot.

### Prediction

| Horizon | Information | AUC over the eight rolling folds, 2006-2013 |
|---|---|---|
| Day ahead (key `D-1`) | schedule, calendar, lagged route and airport aggregates | 0.717-0.740 |
| Inbound delay known (key `H-1`), a bound | the day-ahead features plus the inbound leg's actual delay | 0.758-0.824 |

The learner is XGBoost: gradient-boosted trees with native categorical
features and early stopping on the validation year of each fold.
The target is `late15_arr`, an arrival more than fifteen minutes late, over
10,177,300 scheduled flights of 2000-2013, with 46 day-ahead features. The
stored run passed 5 leakage checks, which test what a feature's values may
know, and 6 integrity checks on names, keys, targets and the calendar. The
previous month's route prevalence scores 0.608-0.673 on
the same folds. On the 20-35% of flights with a linked inbound leg, the
second model reaches 0.87-0.93. Its horizon is named for what it knows, not
for a clock (ADR-0026): in the test years the inbound leg had landed an hour before
departure in 2.8% to 5.5% of the links with a readable arrival. The row
measures what the inbound delay is worth once it is known. It is not the score
of a forecast issued one hour ahead.

## Data availability

**In git.** Both panels, the fact table, the two city projections, the thirteen
curated external tables and the four manifests: 636 columns across 7 layers,
defined in `docs/dictionary.md` and described as a
Frictionless Data Package in `datapackage.json`; `data/README.md` is the guide.
**Regenerated.** `data/raw/`, `data/staged/` and `data/derived/` are rebuilt
from ANAC's files by `just fetch && just stage` and `just predict-dataset`;
only their `README.md` and `data/raw/manifest.json` are tracked. **Zenodo.**
No tag is archived on Zenodo yet. The first tag cut after the archive is
enabled carries the DOI; until then, the badge above is the article's.

| Which panel? | Use |
|---|---|
| Re-estimate Tables 2-7, or start from the authors' final base (the published estimation samples are a subset of it that the recorded filters do not reproduce exactly; see Replication) | the article's estimation panel, `data/analysis/article_panel_route_month.parquet`: 2002-2013, 24,589 route-months x 52 columns |
| Study delays, concentration or low-cost presence over the full series, or build features for prediction | the reconstruction panel, `data/analysis/panel_route_month.parquet`: 2000-2013, 31,313 route-months x 228 columns |

The statement of every source, holder by holder, is
`docs/data-availability.md`. Licences follow the layer: MIT for code, CC BY 4.0
for text and curated data, and the raw records are "ANAC, Voo Regular Ativo
(VRA), via dados.gov.br". In the terms of the TIER Protocol, `data/raw/` is the
original data, `data/staged/` the importable data, `data/analysis/` the
analysis data, `src/` the command files, and `docs/dictionary.md` the data
appendix.

## Learn more

The study in `docs/study/` is the long form: an overview, nine chapters in four
parts and seven appendices, indexed by `docs/study/README.md`. Pages that go
beyond the article are in `docs/extensions/`. The research notes behind the
decisions are in `docs/notes/`, the decisions themselves in `DECISIONS.md`, and
the generated results of each stage in `reports/`. Sibling repositories:
[citation-audit](https://github.com/wbendinelli/citation-audit) and
[sapians-research](https://github.com/wbendinelli/sapians-research).

## Citation

```bibtex
@article{bendinelli2016airline,
  title   = {Airline delays, congestion internalization and non-price spillover effects of low cost carrier entry},
  author  = {Bendinelli, William E. and Bettini, Humberto F. A. J. and Oliveira, Alessandro V. M.},
  journal = {Transportation Research Part A: Policy and Practice},
  volume  = {85},
  pages   = {39--52},
  year    = {2016},
  doi     = {10.1016/j.tra.2016.01.001}
}

@software{bendinelli2026airlinedelays,
  title   = {airline-delays: two literatures on airline delays in one equation and one game, with
             the data, code and theory around Bendinelli, Bettini and Oliveira (2016)},
  author  = {Bendinelli, William Eduardo},
  year    = {2026},
  url     = {https://github.com/wbendinelli/airline-delays},
  version = {2.0.0}
}
```

`CITATION.cff` carries both entries. The estimation panel as a dataset:
Bendinelli, W. E.; Bettini, H. F. A. J.; Oliveira, A. V. M. (2016 data; 2026
release). *Estimation panel of "Airline delays, congestion internalization and
non-price spillover effects of low cost carrier entry"*, route x month,
2002-2013. Curated and published by W. E. Bendinelli. CC BY 4.0. DOI to follow
the Zenodo deposit.

## License

MIT for code (`src/`, `scripts/`, `tests/`, `.github/`) in `LICENSE`. CC BY 4.0
for text and curated data (this page, `docs/`, the prose of `reports/`, both
panels, the fact table, the city projections and `data/external/`) in
`LICENSE-CC-BY-4.0.md`. The raw VRA records are ANAC's: they are refetched from
ANAC's servers, not redistributed here, and the derived tables carry the
attribution "ANAC, Voo Regular Ativo (VRA), via dados.gov.br".

## Use and limits

A research dataset for 2000-2013: it supports replication, extension and
methodological work on that window, not live prediction, and the IAC 1504
justification codes it rests on were retired around 2020. Built from the VRA
alone, the reconstruction panel does not carry the article's passenger-weighted
concentration terms (`rthhi`, `maxcthhi`), the codeshare dummy (`cshare`), the
declared-capacity congestion counts (`dailyflcong`, `dailyflncong`), the
endpoint-city delay maximum (`maxprdel`) or the seven instruments
(`h1_maxcthhi`, `h2_maxcthhi`, `h2_rthhi`, `h3_maxcthhi`, `l1h1_maxcthhi`,
`l1h2_maxcthhi`, `lnh1_maxcthhi`); those live in the article's estimation
panel. The game of chapter 9 and its extensions are exposition and derivation,
not estimates. Every number on this page is printed by
`airline-delays summary` into `reports/summary.json`.

The predictor leaves five things for later: a neural network, with its training
and tuning designed first; boosting libraries beyond the closed comparison;
calibrated probabilities; drift between years; and a second implementation of
the pipeline in another language.
