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

**Study page:** [studies.sapians.com.br/airline-delays](https://studies.sapians.com.br/airline-delays/), the study told for a first reader.

## Overview

Two literatures studied airline delays apart. One looks at the airport. A
carrier that dominates it bears much of the delay its own flights cause, so it
has a reason to hold congestion down. The other looks at the route. Punctuality
is part of quality, and a carrier that faces little competition has less reason
to supply it. Concentration should then lower delay in one place and raise it in
the other.

Bendinelli, Bettini & Oliveira (2016, *Transportation Research Part A* 85,
39-52, doi 10.1016/j.tra.2016.01.001) put both in one equation. They estimated
it on a route by month panel of Brazil's scheduled domestic flights. Both effects
are there at once, with opposite signs.

This repository gathers what stands around that article: its estimation panel,
its tables re-estimated, the flight record rebuilt from public files, the game
its argument describes, and a predictor of delay for single flights. What goes
beyond the article is marked **[Extension]**. The article's argument restated as
a game is marked **[Formalisation]**. The repository is published by the
article's first author.

### The finding: concentration cuts both ways

![A typical rise in concentration on the route comes with 1.9 points more late flights; at the endpoint city, with 1.6 fewer](reports/exhibits/figures/magnitudes.svg)

*[Extension] The figure is this repository's reading of the article's baseline
in percentage points. The article reports coefficients on the log-odds.*

The baseline is the article's Table 3, column (2), estimated by two-step GMM
with instruments. On average 23.8% of the flights are late. From there, a typical
rise in route concentration goes with about 1.9 more late flights in a hundred. A
typical rise at the more concentrated endpoint city goes with about 1.6 fewer.
These are the coefficients re-estimated here, which the figure draws with their
intervals. The published ones give 1.8 and 1.6. A typical rise is one standard
deviation within a route.

| Estimator | `rthhi` (route HHI) | `maxcthhi` (endpoint-city HHI, larger of the two) | `lcc` (route) | `maxalccfu` (endpoint cities) | N |
|---|---|---|---|---|---|
| 2SGMM (article, Table 3, col. 2) | +0.819** (0.410) | -1.514*** (0.527) | -0.041 (0.072) | -0.423** (0.179) | 19,419 |
| OLS (article, Table 6, col. 2) | -0.313*** (0.068) | +0.106 (0.196) | -0.164*** (0.033) | -0.179 (0.137) | 19,590 |

Standard errors are in parentheses, and the stars are the article's significance
levels. The regressand is `ODDS`: the log-odds of the share of arrivals more than
fifteen minutes late, among the full-service carriers (TAM, the Varig group,
Transbrasil, Vasp) in the route-month.

The article reads the city coefficient as clear evidence that dominant carriers
internalise congestion, its first hypothesis. It reads the route coefficient as
evidence for the relation between competition and service quality, its second
(article, Section 4). Least squares gives both concentrations the opposite sign in
this column, which is why the instruments matter.

On the low-cost carrier the article is more guarded, and so is this page. It
reports some evidence that a low-cost carrier at either endpoint city lowers the
full-service carriers' delay odds, and none that it shortens the delays
(article, Table 3, cols. 2, 4 and 6). This is the "non-price spillover" of the
title. On the route itself the carrier's presence is not significant for the odds.
It enters positively, at the ten per cent level, in the minutes columns
(article, Table 3, cols. 4 and 6).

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

**[Formalisation]** The article states its argument in words and has no formal
model. Chapter 9 of the study, `docs/study/09-one-game-for-two-literatures.md`,
writes it as one game with two choices: how many flights to put through the
airport, and how much punctuality to supply on the route. In that game delay falls
with concentration at the airport and rises with concentration on the route, the
two signs of the baseline. The game was written after the estimates were
published. It is exposition, not a test, and nothing in it is estimated. Its 28
statements are checked symbolically, each beside a false neighbour that the same
check rejects.

Chapters 2 and 3 build the ground for it, from the first definitions of game
theory to the leader and follower model of airport congestion, with 29 identities
checked. **[Extension]** Three pages under `docs/extensions/` take the game
further, with 46 more checks. One adds a fringe of small carriers. One lets the
entrant first threaten and then arrive. One compares a single toll, a toll per
carrier and traded slots. None of their predictions is tested on data.

### Beyond the article: the two signs under other choices

**[Extension]** The article tested its residuals, found heteroskedasticity and
autocorrelation, and used Newey-West standard errors (article, Section 3.4). That
is the first row. The other rows group the errors by route or by city pair, which
the article did not do.

| Errors, in the baseline re-estimated here | Route concentration | City concentration | First-stage F |
|---|---|---|---|
| Newey-West, the article's choice | +0.903 [0.399] | -1.484 [0.521] | 32.2 |
| Clustered by route | +0.815 [0.560] | -1.452 [0.787] | 9.2 |
| Clustered by city pair | +0.816 [0.585] | -1.404 [0.930] | 4.8 |

The two signs are the same under all seven choices that were run. What moves is
how far each coefficient stands from zero and how strong the first stage is. Both
weaken when the errors are clustered. A specification curve then crosses the
estimator, the errors, the sample and the controls in 504 combinations. Both
concentrations carry the article's sign in all 336 instrumented ones. Route
concentration is distinguishable from zero at 5% in 133 of them, and city
concentration in 232.

Other sections ask how much rests on the instruments. The Anderson-Rubin set
does not depend on the strength of the first stage. For the odds, the pair of
zeros is outside it under the article's errors and one more choice, and inside it
under the other five. One coefficient at a time, its range includes zero under all
seven. The minutes column rests on one of the instruments. The log-odds drops 891
route-months where no flight or every flight was late. They return when the share
itself is the outcome, and both signs are then the article's in all six rows.

Appendix E of the study, `docs/study/appendix-e-other-inference-choices.md`,
shows every row, favourable or not. No choice there is the correct one by
construction.

## How the work evolved

The work runs on two tracks. **One explains:** the article's two-step GMM, on
route-months, says how delay moves with concentration. It forecasts no flight and
is never given a prediction score. **The other predicts:** a model of single
flights says which will be late. It says nothing about the article's coefficients.

The table goes outwards from the article on the first track, and from the simplest
model to the richest on the second. It is an order of reading, and `CHANGELOG.md`
has the dates.

| Step | The question it asks | What it gave | Where to read it |
|---|---|---|---|
| **To explain, on route-months** | | | |
| The article's estimator, and its tables re-estimated | do the published tables come out of the authors' panel again? | 302 of 306 coefficients with the published sign | `docs/study/07-results-and-replication.md` |
| The record rebuilt in the open | can the panel be built from public files, with a recorded rule for each data problem? | 31,313 route-months from 13,618,329 flight legs | `docs/study/05-the-data.md`, `DECISIONS.md` |
| The two signs under other choices **[Extension]** | what moves when the errors, the sample or the controls change? | the article's two signs in all 336 instrumented combinations | `docs/study/appendix-e-other-inference-choices.md` |
| The controls entered flexibly **[Extension]** | what if a learned function carries the controls? | no coefficient: a protocol fixed in advance stopped it at the first stage | the same appendix, section 13 |
| One game for the two literatures **[Formalisation]** | can one game carry the article's whole argument? | 28 checked statements, none estimated | `docs/study/09-one-game-for-two-literatures.md` |
| Three extensions of the game **[Extension]** | what do a fringe, an entrant and a toll change? | 46 checked statements | `docs/extensions/README.md` |
| Five discussions, first written by language models **[Extension]** | what does the game leave out? | 20 checked statements | `docs/study/appendix-g-discussions-of-the-game.md` |
| Carriers that learn, simulated **[Extension]** | do carriers that learn by playing come to restrain flights? | rivals add flights when a carrier leaves; a protocol fixed in advance closed the work at the second pilot | the same appendix, section 7 |
| **To predict, on single flights [Extension]** | | *AUC, day ahead, over eight test years* | |
| A simple rule | how far does last month's late share of the route go? | 0.608-0.673 | `docs/study/appendix-a-delay-prediction.md`, section 9 |
| A linear model | what do all the columns add, with one weight each? | 0.700-0.745 | the same section |
| One tree | what does one set of cuts do in place of weights? | 0.690-0.727 | the same section |
| Boosted trees, the stored run | what do many trees add? | 0.717-0.740 | the same appendix, section 4 |
| Boosted trees, settings from a search | what do other settings give, chosen on early years only? | 0.720-0.750, each year the mean of five seeds | the same appendix, section 10 |

## What is here

| To | Start at |
|---|---|
| read the argument in one sitting | `docs/study/00-overview.md`, then chapters 4, 7 and 9 of `docs/study/` |
| study the game theory | chapters 2, 3 and 9, then `docs/extensions/README.md` |
| see the published tables beside the re-estimated ones | `reports/replication/tables.md` |
| see the estimates under other choices | `docs/study/appendix-e-other-inference-choices.md` |
| follow a low-cost carrier's arrival month by month | `docs/extensions/low-cost-entry-as-an-event.md`, an extension with an inconclusive result |
| read what a regulator could argue from the two signs | `docs/extensions/implications-for-policy.md`, an extension |
| predict the delay of a flight | `docs/study/appendix-a-delay-prediction.md` |
| use the data | `data/README.md`, `docs/dictionary.md`, `datapackage.json` |
| see how the code is built | `docs/architecture.md` |
| reproduce any number | `docs/study/appendix-b-how-to-reproduce.md` |

Four products sit under those pages:

- **The article's estimation panel**,
  `data/analysis/article_panel_route_month.parquet`: the panel the authors
  estimated Tables 2-7 on, published here (24,589 route-months x 52 columns).
- **The open reconstruction panel**,
  `data/analysis/panel_route_month.parquet`: 31,313 route-months x 228 columns,
  310 routes, 168 months and 27 nodes, built from the 168 monthly files of ANAC's
  records.
- **The theory**, in `reports/theory/`: the congestion model, the game that joins
  the two literatures, its extensions and its discussions, derived and checked by
  `just theory`.
- **The delay predictor**, in `reports/prediction/`: boosted trees (XGBoost) on
  10,177,300 scheduled flights and 46 day-ahead features, tested on later years.

The two panels share the universe, the node map and the carrier sets recorded in
`DECISIONS.md`. The reconstruction follows the article's convention where the
article states one, and declares its own where it does not.

## Quickstart

You need `git`, `just` and `uv`, which brings Python 3.12. `just demo` runs offline
on a committed sample of 19,715 flight legs, in about two seconds once the
environment exists. `just estimate` takes under a minute.

```bash
git clone https://github.com/wbendinelli/airline-delays.git
cd airline-delays && uv sync
just demo       # sample -> fact table -> reconstruction panel -> Table 2, offline
just estimate   # Tables 2-7 re-estimated on the article's estimation panel
just theory     # the model, the game and its extensions, derived and checked
```

## Reproducing

One machine (16 GB RAM, 10 cores) rebuilds everything from ANAC's files, one year
at a time. `just pipeline` runs the stages from `data/staged/` onward and refits
nothing. `just pipeline-full` adds the download, the parse and the prediction. The
commands behind the recipes are in `uv run airline-delays --help`.

| Stage | Recipe | Reads -> writes | Wall time |
|---|---|---|---|
| Ingest | `just fetch` | ANAC's monthly CSVs -> `data/raw/` (168 files, 2.17 GB), each checked against `data/raw/manifest.json` | 17.0 min |
| Staging | `just stage` | `data/raw/` -> `data/staged/year=YYYY/part-0.parquet`, 13,618,329 legs | one year at a time |
| Reference | `just reference` | validates every row of `data/external/*.csv` | seconds |
| Fact | `just fact` | staged legs -> `data/analysis/fact_group_route_month.parquet` and the two city projections | 9 s |
| Panel | `just panel` | fact table -> `data/analysis/panel_route_month.parquet`, `docs/dictionary.md`, `datapackage.json` | 7 s |
| Article panel | `just article-panel` | the authors' base -> `data/analysis/article_panel_route_month.parquet`, once, on the owner's machine | n/a |
| Estimation | `just estimate` | article panel -> `reports/replication/` | under a minute |
| Other choices, an extension | `just robustness` | article panel -> `reports/replication/`, Appendix E | under a minute |
| Entry as an event, an extension | `just event-study` | reconstruction panel -> `reports/extensions/` | see Appendix B |
| Prediction | `just predict-dataset`, `just predict` | staged legs -> `data/derived/ml/` -> `reports/prediction/` | 27 s, then 1,658 s |
| Theory | `just theory` | `src/airline_delays/theory/` -> `reports/theory/` | see Appendix B |
| Reporting | `just exhibits`, `just summary` | the artefacts -> `reports/exhibits/`, `reports/summary.json` | seconds |
| Pilots, extensions run by hand | `just flexible-controls`, `just learning`, `just punishment`, `just complexity-ladder`, `just ladder-diagnostics`, `just xgboost-tuning` | each its own page under `reports/` | long, see Appendix B |

Appendix B of the study, `docs/study/appendix-b-how-to-reproduce.md`, lists the
program behind every table and figure, and the time and memory each offline
recipe took.

## Results at a glance

### Replication

Tables 2-7, re-estimated on the article's estimation panel, track the published
tables closely without matching them cell for cell. Each gap is measured in
published standard errors.

| Table | Coefficients | Same sign | Same side of 5% | Within half a s.e. | Median gap (s.e.) | Largest gap (s.e.) |
|---|---|---|---|---|---|---|
| Table 3, 2SGMM | 60 | 60 | 59 | 53 | 0.24 | 0.69 |
| Table 4, robustness | 66 | 65 | 62 | 51 | 0.22 | 0.91 |
| Table 5, LIML | 60 | 59 | 60 | 53 | 0.23 | 0.67 |
| Table 6, OLS | 60 | 59 | 56 | 51 | 0.12 | 0.94 |
| Table 7, departures | 60 | 59 | 59 | 51 | 0.24 | 0.66 |

Of the 306 coefficients compared, 302 carry the published sign and 296 stay on the
same side of the five per cent level. Within half a published standard error sit
259 of them (84.6 per cent). None of the 10 cells that change side is a
market-structure coefficient of Table 3. The sign reversal between least squares
and 2SGMM in the `ODDS` columns is a pattern over 12 comparisons. The published
tables invert 4 of them, and the re-estimated ones agree in 12 of 12. The
re-estimated samples hold 20,447-20,630 observations against 19,408-19,590
published, 5.3 per cent more. Table 2's 13 descriptive variables and 91
correlations are recovered, with 0.012 as the largest gap in a correlation.

### Theory

`sympy` checks every statement each time `just theory` runs: 29 identities of the
congestion model of chapters 1 to 3, 28 statements of the game of chapter 9 and 46
of its three extensions. The derivation sharpens two results. With the same fare,
tax and seats for both carriers, the leader flies at least twice the follower's
flights under convex congestion cost, and exactly twice under linear cost. When
the efficient traffic is split equally, the toll that corrects the leader is three
quarters (0.75) of the marginal congestion damage at the optimum under linear
cost. A single toll for both carriers is two thirds of it.

**[Extension]** Appendix G adds to the game five things it leaves out: airlines
that are not alike, the value of a retained passenger, a route with two endpoints,
a schedule that can be padded, and the game played again. That makes 20 more
checks. Language models wrote its statements first, and each is kept because
`sympy` proves it. The sessions are archived under `discussions/`, and
`just discussions` runs again every step that needs no model.

### Prediction

**[Extension]** The target is an arrival more than fifteen minutes late. Each model
is trained on the past and tested on a later year, for the eight years 2006-2013.
There are two horizons. The day ahead (key `D-1`) knows the schedule, the calendar
and lagged route and airport aggregates. The second (key `H-1`) adds the actual
delay of the inbound leg.

| Model | AUC, day ahead | AUC, inbound delay known, a bound |
|---|---|---|
| Simple rule: the route's late share of the month before | 0.608-0.673 | 0.608-0.673 |
| Linear model | 0.700-0.745 | 0.738-0.819 |
| One tree | 0.690-0.727 | 0.729-0.814 |
| Boosted trees (XGBoost), the stored run | 0.717-0.740 | 0.758-0.824 |
| The same settings fitted again in the search, mean of five seeds | 0.716-0.740 | 0.758-0.825 |
| Settings chosen by the search, mean of five seeds | 0.720-0.750 | 0.764-0.830 |

The linear model is a logistic regression on the predictor's own columns, not the
article's estimator. It covers 0.927 of the distance in AUC from the rule to the
boosted trees. The columns already hold the recent past as late shares, and adding
those up takes a model most of the way. In the two test years the diagnostics read,
on the day ahead, the trees learn more than that, but most of it is tied to the
months they were trained on, and the test is always a later year. Appendix A,
section 9, `docs/study/appendix-a-delay-prediction.md`, shows the readings and
their limits.

The last two rows come from a search over the settings of XGBoost, and they are
compared with each other. The stored run has one seed and another stopping score,
so its row differs a little. The settings were chosen on 2002 to 2005 and frozen
before any test year was read. In AUC the chosen ones are better by more than the
spread of the seeds in 7 of the eight test years on the day ahead, and in 6 with
the inbound delay known. In Brier they are better by that much in 7 at both
horizons, and worse by that much in none. The criterion fixed in advance is met at
both. It does not read PR-AUC, which has one loss, in 2006 with the inbound delay
known. The predictor still has its stored settings, and the stored run is unchanged.
Section 10 of the same appendix has the readings.

By the pilot's own rule the difference is wider than the noise of the seeds in most
test years, and it is small. The search points at one setting above the others, how
the trees split categories such as the airline and the airport, and that is evidence
from the search years only. Adopting the chosen settings is a separate decision, and
the reviewer of the pilot would make two checks before it, named in
`docs/notes/xgboost-tuning-2026-12-24.md`.

The second horizon is named for what it knows, not for a clock (ADR-0026). In the
test years the inbound leg had landed an hour before departure in only 2.8% to
5.5% of the links with a readable arrival. The column measures what the inbound
delay is worth once known, not a forecast issued one hour ahead. A linked inbound
leg exists for 20-35% of the flights, and on those the stored run reaches
0.87-0.93. That run passed 5 leakage checks, which test what a feature's values may
know, and 6 integrity checks on names, keys, targets and the calendar.

## Data availability

**In git.** Both panels, the fact table, the two city projections, the thirteen
curated external tables and the four manifests: 636 columns across 7 layers. They
are defined in `docs/dictionary.md` and described as a Frictionless Data Package in
`datapackage.json`. The guide is `data/README.md`.

**Regenerated.** `data/raw/`, `data/staged/` and `data/derived/` are rebuilt from
ANAC's files by `just fetch && just stage` and `just predict-dataset`. Only their
`README.md` files and `data/raw/manifest.json` are tracked.

**Zenodo.** No tag is archived yet. The first tag cut after the archive is enabled
carries the DOI. Until then, the badge above is the article's.

| Which panel? | Use |
|---|---|
| Re-estimate Tables 2-7, or start from the authors' final base (the published samples are a subset of it that the recorded filters do not reproduce exactly) | the article's estimation panel: 2002-2013, 24,589 route-months x 52 columns |
| Study delays, concentration or low-cost presence over the full series, or build features for prediction | the reconstruction panel: 2000-2013, 31,313 route-months x 228 columns |

Every source, holder by holder, is in `docs/data-availability.md`. In the terms of
the TIER Protocol, `data/raw/` is the original data, `data/staged/` the importable
data, `data/analysis/` the analysis data, `src/` the command files, and
`docs/dictionary.md` the data appendix.

## Learn more

- [The study page](https://studies.sapians.com.br/airline-delays/): the same study told for a first reader, a main
  page and three chapters, on the game, the other choices and the predictor.
- `docs/study/`: the long form, an overview, nine chapters in four parts and seven
  appendices, indexed by `docs/study/README.md`.
- `docs/extensions/`: the pages that go beyond the article.
- `docs/notes/`: the research notes and the protocols, and `DECISIONS.md`, the
  decisions they led to.
- `reports/`: the generated results of each stage.
- Sibling repository:
  [citation-audit](https://github.com/wbendinelli/citation-audit).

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

MIT for code (`src/`, `scripts/`, `tests/`, `.github/`), in `LICENSE`. CC BY 4.0
for text and curated data (this page, `docs/`, the prose of `reports/`, both
panels, the fact table, the city projections and `data/external/`), in
`LICENSE-CC-BY-4.0.md`. The raw VRA records are ANAC's. They are fetched from
ANAC's servers and not redistributed here, and the derived tables carry the
attribution "ANAC, Voo Regular Ativo (VRA), via dados.gov.br".

## Use and limits

This is a research dataset for 2000-2013. It supports replication, extension and
methodological work on that window, not live prediction. The IAC 1504
justification codes it rests on were retired around 2020.

Some columns exist only in the article's estimation panel, because the VRA alone
cannot give them: the passenger-weighted concentration terms (`rthhi`,
`maxcthhi`), the codeshare dummy (`cshare`), the declared-capacity congestion
counts (`dailyflcong`, `dailyflncong`), the endpoint-city delay maximum
(`maxprdel`) and the seven instruments (`h1_maxcthhi`, `h2_maxcthhi`, `h2_rthhi`,
`h3_maxcthhi`, `l1h1_maxcthhi`, `l1h2_maxcthhi`, `lnh1_maxcthhi`).

The game of chapter 9 and its extensions are exposition and derivation, not
estimates. Every number on this page is printed by `airline-delays summary` into
`reports/summary.json`.

The predictor leaves six things for later. The first is the decision on the chosen
settings, after two checks: the change in how categories are split, fitted alone on
the search years, and the chosen settings fitted through the predictor's own code.
The others are a neural network, with its training and tuning designed first;
boosting libraries beyond the closed comparison; calibrated probabilities; drift
between years; and a second implementation of the pipeline in another language.
