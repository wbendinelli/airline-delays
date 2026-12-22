# Overview: the question, the thesis and the map of the study

This page opens the study. By the end of it, the reader knows what the
economic question is, what Bendinelli, Bettini & Oliveira (2016,
*Transportation Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001)
answered, how the four parts and the five appendices fit together, which
conventions hold in every chapter, and where to enter depending on what they
are looking for. "The article", from here on, is that one.

## The question

Between 2000 and 2013 the Brazilian domestic air travel market grew fast and
concentrated in a few airports. The scheduled flights of the replication
universe (line types N, R and E, DI 0, all airports) went from 659,301 in
2000 to 984,956 in 2013, a rise of 49.4% (`reports/summary.json`, keys
`reconstruction.flights_scheduled_first_year`,
`flights_scheduled_last_year` and `flights_growth_pct`). In the same period
two low-cost carriers redrew the competitive map: Gol, from 2001, and Azul,
from 2008. The crisis of 2006-2007, with two fatal accidents and the air
traffic crisis ("apagão aéreo"), turned airport congestion into a public
policy problem (`data/external/events.csv`).

The question is the article's: **does an airline with market power
internalise the congestion it causes?** When the dominant airline of an
airport suffers most of the delay that its own flights impose on one another,
it has a reason to schedule fewer flights at the peak, and concentration
reduces delay. When rivalry disciplines on-time performance better than
dominance does, concentration increases delay. The two hypotheses lead to
opposite recommendations on slot allocation, airport pricing and merger
analysis. The second question is what **the entry of a low-cost carrier**
changes in that equilibrium: the entrant alters the structure of the game at
the airport and the on-time performance of the incumbents, including on
routes it does not fly.

## The article's thesis, in three sentences

First: **once concentration is instrumented, more concentration at the more
concentrated endpoint city of the route comes with less delay for the
full-service carriers**: the dominant airline internalises the congestion it
imposes on itself. Second: **more concentration on the route itself comes
with more delay**: on the route, the channel is the quality of competition,
not internalisation. Third, and more guardedly: **a low-cost carrier in one of
the endpoint cities lowers the odds that the incumbents are late**, though not
the length of their delays, the "non-price spillover" of the title, while its
presence on the route itself is not significant for the odds of delay.

| Regressor | 2SGMM (article, Table 3, column 2) | OLS (article, Table 6, column 2) |
|---|---|---|
| `rthhi`, HHI of the route | +0.8192** (0.410) | -0.3126*** (0.068) |
| `maxcthhi`, HHI of the more concentrated endpoint city | -1.5144*** (0.527) | +0.1057 (0.196) |
| `lcc`, low cost on the route | -0.0412 (0.072) | -0.1636*** (0.033) |
| `maxalccfu`, low cost in an endpoint city | -0.4234** (0.179) | -0.1793 (0.137) |
| N | 19,419 | 19,590 |

Standard errors in parentheses; the stars are the article's significance
levels. The dependent variable is `ODDS`, the log-odds that
an arrival of the full-service carriers (TAM, the Varig group, Transbrasil,
Vasp) is more than fifteen minutes late in the route-month. The sign reversal
of the two HHIs between OLS and 2SGMM is the article's identifying argument;
chapter 7 shows that it reproduces.

## The four parts and the appendices

**Part I: the economics.** Chapter 1,
[`01-the-economics-of-congestion.md`](01-the-economics-of-congestion.md),
treats congestion as an externality: the efficient level, price against
quantity under uncertainty, airport expansion, network externalities, the
internalisation literature and the low-cost business model, with Figures 1 to
5.

**Part II: the game theory.** Chapter 2,
[`02-game-theory-fundamentals.md`](02-game-theory-fundamentals.md),
gives the fundamentals the model needs (players, strategies, order of moves,
best response, Nash equilibrium, Cournot and Stackelberg) with a discrete
two-airline game printed in `reports/theory/model.json` (block `primer`).
Chapter 3,
[`03-the-congestion-game.md`](03-the-congestion-game.md),
derives step by step the congestion game with a Stackelberg leader and a
follower, equations (1)-(12): the follower's reaction function and its bounds,
the relation $`f_1 = f_2/(1-\lambda) \ge 2 f_2`$ between the flights of the
two, the leader's optimal toll as a fraction $`(1+\lambda)/2`$ of the marginal
congestion damage (0.75 under linear cost, between the Cournot toll, 0.5, and
the atomistic toll, 1), inelastic demand and the low-cost entrant, with
Figures 6 to 10. The model's 29 identities hold under `sympy`
(`reports/summary.json`, `theory.n_identities`, `theory.n_holding`,
`theory.leader_toll_share_linear`, `theory.cournot_toll_share`,
`theory.atomistic_toll_share`).

**Part III: the article.** Chapter 4,
[`04-from-the-model-to-the-hypotheses.md`](04-from-the-model-to-the-hypotheses.md),
states the article's three hypotheses as the article states them, the two
literatures they come from and the regressor that carries each, places the
game of chapter 3 next to them, and explains why concentration has to be
instrumented (Figure 11). Chapter 5, [`05-the-data.md`](05-the-data.md), goes from ANAC's flight
record to the route x month panel: the 13,652,322 flight legs
(`reconstruction.staged.rows`), the fact table and the two panels. Chapter 6,
[`06-specification-and-identification.md`](06-specification-and-identification.md),
writes the specification: 2SGMM, the seven instruments, the HAC standard
errors and the Kleibergen-Paap statistic, implemented from scratch in this
repository. Chapter 7,
[`07-results-and-replication.md`](07-results-and-replication.md), reads the
published results and the replication of Tables 2-7 on the article's
estimation panel. Chapter 8, [`08-reception.md`](08-reception.md), says what
the field took up from the article, what later work found for and against
each finding, and what remains open.

**Part IV: the synthesis.** Chapter 9,
[`09-one-game-for-two-literatures.md`](09-one-game-for-two-literatures.md),
writes the article's argument as one game with two choices, flights at the
airport and punctuality on the route. It was written after the estimates; it
is exposition, not a test, and nothing in it is estimated.

**Appendices.** [`appendix-a-delay-prediction.md`](appendix-a-delay-prediction.md)
goes beyond the article, with the flight-level delay predictor;
[`appendix-b-how-to-reproduce.md`](appendix-b-how-to-reproduce.md) gives the
commands that reproduce each number;
[`appendix-c-rights-and-licences.md`](appendix-c-rights-and-licences.md) says
who holds what and under which licence;
[`appendix-d-extensions.md`](appendix-d-extensions.md) lists the extensions
the code already supports;
[`appendix-e-other-inference-choices.md`](appendix-e-other-inference-choices.md)
goes beyond the article, with its estimates under other inference choices;
[`bibliography.md`](bibliography.md) is the single
list of the literature cited.

| Part | What it delivers | Headline numbers and their key in `reports/summary.json` |
|---|---|---|
| I | the economics of congestion, with the figures redrawn | n/a |
| II | the model derived and verified | 29 identities, 11 figures (`theory.n_identities`, `theory.n_figures`) |
| III | the article and its replication | 306 coefficients compared, 302 with the published sign, 259 within half a published standard error, 84.6% (`estimation.totals.coefficients`, `sign_agreement`, `within_half_se`, `within_half_se_pct`) |
| Appendix A | the flight-level predictor | AUC of 0.715-0.741 on the day before and of 0.757-0.824 at the gate, the second an upper bound (`prediction.rolling.horizons.D-1`, `.H-1`) |

## Conventions

- **Three labels.** **[BVD]** marks a result of Brueckner and Van Dender
  (2008) restated; **[monograph]** marks a statement of the author's
  undergraduate monograph (USP, 2013), cited as an outside document and the
  only admitted origin of the theory before the article; **[here]** marks what
  this repository's derivation adds.
- **Two transcription marks.** "(article, Table N)" accompanies a number
  copied from the published tables, parsed in
  `src/airline_delays/estimation/published.json`; "(monograph, outside
  document)" accompanies what exists only in the monograph.
- **No loose number.** Every number in the study is a value of
  `reports/summary.json`, of `reports/theory/model.json`, of
  `reports/replication/` or of `src/airline_delays/estimation/published.json`,
  or is marked as an outside document; the sentence or the table that carries
  it names the key. Years, DOIs, and equation, table and ADR numbers are not
  measurements.
- **The two panels.** "The article's estimation panel" is the panel on which
  the authors estimated Tables 2-7, published in
  `data/analysis/article_panel_route_month.parquet` (ADR-0020); "the
  reconstruction panel" is the open panel built here from the ANAC files,
  `data/analysis/panel_route_month.parquet`. What links them is the same
  definitions (universe, node map, carrier sets, delay rules), recorded in
  `DECISIONS.md`.
- **One notation.** Parts II and III use the same notation, that of
  `src/airline_delays/theory/model.py`: two airlines, 1 (leader) and 2
  (follower), flights $`f_1`$ and $`f_2`$, total traffic $`F = f_1 + f_2`$,
  congestion cost per flight $`c(F)`$ with $`c' > 0`$, the follower's reaction
  $`\lambda = -\partial f_2/\partial f_1`$. Equations (1)-(12) keep the
  numbering of Brueckner and Van Dender (2008) and of the monograph.
- **Paths and commands.** A path in backticks exists in this repository, and a
  `just` or `airline-delays` command that is cited exists in the `justfile`
  and in the CLI; `scripts/check_docs_paths.py` checks both, and
  `scripts/check_markdown_math.py` checks that the mathematics renders on
  GitHub. Each chapter closes with "Where to check".
- **Language.** Column names, commands and paths are in English, identical to
  those in the code.

## How to read

| Reader | Route |
|---|---|
| economist in a hurry | chapters 3, 4 and 7: the model, what it predicts for the regressors, what the article found and what reproduces |
| student | chapters 1 to 3, in order, and then 4: from the externality to the game and from the game to the hypotheses |
| replicator | chapters 5 to 7 and Appendix B: the data, the specification, the replication and the commands that redo it |
| anyone who wants to extend | Appendix D, then Appendix A: what the code already supports and what has already gone beyond the article |

## Where to check

- `reports/summary.json`: `reconstruction.flights_scheduled_first_year`,
  `flights_scheduled_last_year`, `flights_growth_pct`,
  `reconstruction.staged.rows`; `published.table3.col2` and
  `published.table6.col2`; `theory.*`; `estimation.totals.*`;
  `prediction.rolling.horizons.*`.
- `src/airline_delays/estimation/published.json`: the published cells of
  Tables 2-7, marked "(article, Table N)".
- `reports/theory/model.json`: `leader_follower`, `tolls`, `primer`.
- `data/external/events.csv`: the events of the period, with source and degree
  of confidence on each row.
