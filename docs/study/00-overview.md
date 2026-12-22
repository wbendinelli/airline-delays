# Overview: two literatures, one equation

What makes an airline keep its schedule? Two literatures had answered, each at
its own level. Bendinelli, Bettini & Oliveira (2016, *Transportation Research
Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001) put both answers in one
equation. This page gives the reader the question, the hypotheses, the main
estimates and the way into the study. From here on, "the article".

## Two literatures

**The airport.** An airline that dominates an airport bears much of the delay
its own flights cause, so it has a reason to manage congestion: it
internalises it. This literature treats the routes out of an airport as alike
and leaves route concentration out.

**The route.** Punctuality is part of quality, and an airline that faces little
competition on a route has less reason to supply it. This literature leaves
the airport effect out.

The same word, concentration, should therefore reduce delay in one place and
increase it in the other, and the two readings point to opposite policies on
slots, airport pricing and mergers. The article drops both restrictions and
lets the two mechanisms work in parallel.

## One equation, three hypotheses

The article explains the delays of Brazil's full-service carriers, by route
and month, with concentration on the route (`rthhi`), concentration at the more
concentrated endpoint city (`maxcthhi`) and the presence of a low-cost carrier
on the route (`lcc`) or in an endpoint city (`maxalccfu`). Market structure and
delay are decided together, so the two concentrations are instrumented.

| Hypothesis | In the article's terms | Expected sign |
|---|---|---|
| H1 | airport concentration gives the major airlines a stronger incentive to internalise congestion | less delay |
| H2 | route concentration gives them a weaker incentive to be on time | more delay |
| H3 | low-cost entry changes their incentive to reduce delays | none imposed |

## What the article found

The dependent variable is the log-odds that a full-service flight arrives more
than fifteen minutes late. All three columns are estimated by two-step GMM
(2SGMM). The first is the baseline; the other two leave out one concentration
at a time.

| Column | `rthhi` | `maxcthhi` | `lcc` | `maxalccfu` |
|---|---|---|---|---|
| both concentrations (article, Table 3, column 2) | +0.8192 (0.410) \*\* | -1.5144 (0.527) \*\*\* | -0.0412 (0.072) | -0.4234 (0.179) \*\* |
| without the route (article, Table 4, column 2) | n/a | -1.1549 (0.482) \*\* | -0.1616 (0.037) \*\*\* | -0.4571 (0.179) \*\* |
| without the city (article, Table 4, column 3) | +0.4247 (0.383) | n/a | -0.0519 (0.070) | -0.2296 (0.135) \* |

Standard errors in parentheses; \*\*\* 1%, \*\* 5%, \* 10%.

**H1 and H2.** With both in the equation, each concentration has the sign its
literature expects. Table 4 shows an asymmetry. The city coefficient stays
significant without the route, and the article calls that result notably
insensitive. The route coefficient loses its significance without the city.
The difference between columns is not tested.

**H3.** A low-cost carrier in an endpoint city comes with lower odds that the
incumbents are late, including on routes it does not fly: the non-price
spillover of the title. The article calls this some evidence, for the odds of a
delay and not for its length. On the route itself the effect on the odds is not
significant.

On the article's own panel, published here, this repository re-estimates
Tables 2-7: 302 of 306 regression coefficients keep the published sign, and 259
are within half a published standard error.

## Where to go

| Part | What it holds |
|---|---|
| I. The economics | [Chapter 1](01-the-economics-of-congestion.md): congestion as an externality, tolls, slots and the internalisation debate |
| II. The game theory | [Chapter 2](02-game-theory-fundamentals.md): the tools; [chapter 3](03-the-congestion-game.md): a leader and a follower at a congested airport, derived step by step |
| III. The article | [Chapter 4](04-from-the-model-to-the-hypotheses.md): the hypotheses; [5](05-the-data.md): the data; [6](06-specification-and-identification.md): the specification; [7](07-results-and-replication.md): results and replication; [8](08-reception.md): reception |
| IV. The synthesis | [Chapter 9](09-one-game-for-two-literatures.md): the article's argument written as one game, after the estimates; exposition, not a test |

Beyond the article:

- [Appendix E](appendix-e-other-inference-choices.md): its estimates under other
  inference choices. The two concentrations have the article's sign under all
  seven; their level of significance depends on the choice. Its last section
  is a pilot with the controls entered through a learned function, which a
  protocol fixed in advance stopped at the first stage.
- [The exhibits](../../reports/exhibits/results.md): delay by year, the
  coefficients in percentage points and the delay predictor.
- [The extensions](../extensions/README.md): pages that start where the article
  stops.

The other appendices cover the [delay predictor](appendix-a-delay-prediction.md),
[how to reproduce](appendix-b-how-to-reproduce.md),
[rights and licences](appendix-c-rights-and-licences.md),
[what the code already supports](appendix-d-extensions.md), the
[supporting figures](appendix-f-supporting-figures.md) and, beyond the
article, [five discussions of what the game leaves out](appendix-g-discussions-of-the-game.md).
The [bibliography](bibliography.md) is one list.

An economist in a hurry reads chapters 4, 7 and 9. A student reads
chapters 1 to 4 in order. A replicator reads chapters 5 to 7 and Appendix B.
Whoever wants to extend the work starts from Appendix D.

## Where to check

- `reports/summary.json`: `published.table3.col2` for the first row;
  `estimation.totals` (`coefficients`, `sign_agreement`, `within_half_se`).
- `src/airline_delays/estimation/published.json`: `table4.columns.2` and
  `table4.columns.3` for the other two rows.
- `reports/replication/robustness.md`: the signs under each inference choice.
- The article, Sections 2, 4 and 5, for the hypotheses and their reading.
