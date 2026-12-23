# The low-cost carrier's arrival as an event

This page goes beyond the article. Bendinelli, Bettini & Oliveira (2016,
*Transportation Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001)
contains no event study, and nothing here is a result of the article: what
follows is an **[Extension]**. The result is inconclusive. On the threat, the design fails its own
test: the incumbents' delays were already moving differently on the routes about
to be threatened (p = 0.006), so the estimate is not read as an effect. On the
entry, the pre-trend test finds nothing and neither does the estimate: +1.4
percentage points of flights more than 15 minutes late, with a 95% interval of
[-0.6, +3.4], on a mean of 22.3%.

![Event-time coefficients of the threat and of the entry](../../reports/extensions/figures/entry_event_study.svg)

*Figure 1. Change in the share of the incumbents' flights that arrive more than
15 minutes late, by month since the event. Grey points are the leads. Bars are
95% intervals clustered by route.*

## 1. The question

The article's third hypothesis has two parts. H3a is about potential
competition: a low-cost carrier present at an endpoint city of a route. H3b is
about the route itself. The article imposes no sign on either, because the
evidence conflicts, and calls the effect of low-cost pressure on delays an
empirical matter for further work (article, Section 2.4). The question here is
one of timing. When a low-cost carrier arrives, do the incumbents' delays change
on the threat or on the entry?

The article's estimation panel starts in January 2002, a year after Gol's first
flight, and cannot show the arrival. Its endpoint dummy has a mean of 1.00
(article, Table 2), and only 26 of its route-months have the dependent variable
and no low-cost carrier at either city. The reconstruction panel starts in
January 2000. It has 2,380 such route-months with the log odds of delay
defined, and 2,504 with the share defined, because the log odds do not exist at
zero (`variation` in `reports/extensions/entry_event_study.json`).

## 2. What is measured

| Element | Column | Meaning |
|---|---|---|
| Outcome | `fsc_prdelarr` | Share of the realised flights of TAM, Varig, Transbrasil and Vasp that arrive more than 15 minutes late |
| Threat | `olccfu`, `dlccfu` | Gol or Azul has scheduled flights at the origin or destination city |
| Entry | `lcc` | Gol or Azul has scheduled flights on the route |

The incumbents can be isolated. The outcome's numerator and denominator count
their flights only, so the entrant's punctuality never enters it. The panel's
columns in minutes do not have this property. They follow the article and divide
the incumbents' minutes by the flights of every carrier on the route, so the
entrant's flights lower them the month it arrives. The sensitivity in minutes is
therefore rebuilt from `data/analysis/fact_group_route_month.parquet`, over the
incumbents' own flights.

Two limits remain. The incumbents are a group, and its composition moves:
Transbrasil stops flying in December 2001 and Vasp in 2005. And an empty actual
time is read as an on-time flight, the article's convention (ADR-0012).

## 3. The design

The design was written before any estimate was computed, and was not changed
after. It is the docstring of `src/airline_delays/estimation/event_study.py`.

- **Events.** The first month with a low-cost carrier at either endpoint city,
  and the first month with one on the route. For the threat, a route leaves the
  sample when a low-cost carrier starts to fly it.
- **Period.** January 2000 to March 2007. In April 2007 Varig is relabelled as
  Gol (ADR-0003), which would change the incumbents and the entrants at once.
- **Controls.** Routes not yet treated, the never-treated included. A month
  counts only while at least 10 such routes remain. For the threat this ends the
  sample in November 2002, because every city is reached in the end.
- **Dropped routes.** A route needs six untreated months. This drops 42 routes
  of 195 for the threat, 25 of them treated from their first month, and 20 of
  200 for the entry, 5 of them treated from their first month.
- **Window.** The headline is the mean effect over event months 0 to 11.
- **Clustering.** By route. The same estimate is also given by city pair and
  with a dyadic variance (Aronow, Samii and Assenova 2015), which lets any two
  routes that share a city be correlated. Arrivals happen to cities, so the
  dyadic interval is the more prudent one.

A two-way fixed-effects regression is not enough. Goodman-Bacon (2021) shows
that it is a weighted average of every two-group, two-period comparison in the
data, and that it has a causal reading only if effects do not change over
time. De Chaisemartin and D'Haultfoeuille (2020) show that some of its weights
can be negative. Sun and Abraham (2021) take up the version with leads and
lags, the event study, when effects differ across cohorts. The estimator here
is the imputation of Borusyak, Jaravel and Spiess (2024). It fits route and
month effects on untreated route-months only, imputes what each treated
route-month would have been, and averages the differences. Callaway and
Sant'Anna (2021) offer another estimator for many periods. The imputation is
used here because the panel has gaps and most cohorts are a few routes, and it
uses every untreated month. On a synthetic panel with known,
growing effects, `tests/test_event_study.py` checks that the imputation recovers
them exactly without noise and that two-way fixed effects misses them.

## 4. The threat

The sample has 153 routes, of which 122 are treated in the headline window. In
the whole panel, 106 routes are already threatened in January 2001. They are not
lost to the design, because the panel starts a year earlier. But they are one
event. Gol reached 7 of the 27 cities in that month, and 86 of the 122 treated
routes belong to that single cohort.

The six months before the event differ from the earlier ones: p = 0.006 by route
and 0.019 by city pair. The leads rise and then fall, between -2.6 and +2.9
points. That is about as large as any month of the year after the event. The
headline of +1.0 point, with an interval of [-1.6, +3.6] by route and [-2.8,
+4.8] dyadic, is therefore not an estimate of the effect of the threat. Without
the January 2001 cohort the test no longer rejects (p = 0.131), but 36 treated
routes are left and the dyadic interval runs from -8.8 to +4.4.

## 5. The entry

The sample has 180 routes, 144 of them treated, in 29 different months. The
leads are flat (p = 0.811). The headline is +1.4 points, [-0.6, +3.4] by route
and [-1.0, +3.8] dyadic. The design would detect a change of about 2.8 points
with 80% power by route, and 3.4 with the dyadic variance. Large changes are
excluded; a change of one or two points is not.

Three things cut across the headline, and none changes the reading.

- Months 9 to 11 stand out, at about +4 points each, with intervals above zero.
  Month 12 is back at +0.1. A response that lasts one quarter, nine months after
  the event, was not predicted by the design.
- On route-months already under threat, the estimate is +2.8 points, [+0.2,
  +5.3] by route. The dyadic interval, [-0.1, +5.7], includes zero. It is one of
  eleven sensitivities, and the only one whose route interval excludes zero.
- Weighted by flights, the estimate is +0.2 points, [-0.9, +1.2], and the
  pre-trend test rejects (p = 0.034). The positive point estimate leans on
  thin routes.

The crisis months from October 2006 make no difference: +1.3 points without
them. Letting the period run to 2013 adds only five months, to August 2007,
because fewer than 10 untreated routes remain after that. All the sensitivities
are in `reports/extensions/entry_event_study.md`.

## 6. What a non-rejection is worth

A pre-trend test that does not reject is not proof of parallel trends. Roth
(2022) shows that such tests can have little power, and that conditioning on
passing them can distort what follows. The leads of the entry have intervals of
more than two points on each side, so a drift of a point or two could go unseen.
Entry is also a choice. A low-cost carrier may pick routes whose delays are
about to change, and this design has no instrument for that. No weather, traffic
or seasonality by region is controlled for.

## 7. What this adds to the article's H3, and what it does not

**It does not test the article's coefficients.** The article reports -0.4234 on
the endpoint dummy, in log odds (article, Table 3, column (2)). That number is
conditional on concentration, congestion and causes of delay, is estimated by
2SGMM, and covers a period that opens after the first arrivals. The numbers here
are unconditional and cover the first year after an arrival. The interval on the same scale, [-0.06,
+0.24], does not contain the article's value, but it comes from a design whose
pre-trend test fails. It is not evidence against the article.

**On H3a it adds a limit.** The arrival of Gol cannot settle the spillover in
these data. The cities it reached first were reached together, and their routes
were not on a common path with the others.

**On H3b it adds a bound.** The article finds no significant response of the
incumbents' odds of delay on the route itself in its main specification. The
event study agrees that no response is detectable, and says how large a response
it would have missed. It does not support a fall in delays of more than about
one point in the first year. It cannot exclude a small rise. Prince and
Simon (2015) find worse punctuality of the incumbents after entry by Southwest,
and even under its threat of entry.

**On threat against entry it gives no answer.** Goolsbee and Syverson (2008)
study the threat for fares, and define it by presence at both endpoints of a
route. Here one of the two halves fails its test, and the comparison cannot be
made.

## Where to check

- `airline-delays event-study` (`just event-study`) writes the three files below
  in under half a minute, with no network.
- `reports/extensions/entry_event_study.json`: `variation`, and under `threat`
  and `entry` the blocks `sample`, `headline`, `headline_by_cluster`,
  `pre_trend`, `by_event_month` and `sensitivity`.
- `reports/extensions/entry_event_study.md` and
  `reports/extensions/figures/entry_event_study.svg`, generated from it.
- `tests/test_event_study.py`: the synthetic panels, the freshness of the report
  and the numbers of this page.
