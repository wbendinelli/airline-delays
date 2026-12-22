# The results and the replication of Tables 2-7

This chapter reads what Bendinelli, Bettini & Oliveira (2016, *Transportation
Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001) found and what this
repository finds when it re-estimates Tables 2-7 on the article's estimation
panel. By the end of it, the reader can read the four market-structure
coefficients as economics: internalisation at the airport, competition on the
route, the non-price spillover of a low-cost carrier and the sign reversal of
OLS that justifies instrumenting; knows what "to replicate" means here and what
the yardstick is; knows the scorecard of the five regression tables and of
Table 2, cell by cell where it matters; knows where the published and the
re-estimated samples differ and what changes without the seasonal dummies; and
knows why the estimation in the author's undergraduate monograph (USP, 2013)
does not compare with the article's coefficient by coefficient. From here on,
"the article". Every published number is a transcription marked "(article,
Table N)"; every re-estimated number is written by `airline-delays estimate`;
"Where to check" gives the key of each, and nothing is typed by hand.

## 1. What the article found

The baseline model is column (2) of Table 3: 2SGMM, regressand ODDS, with the
two low-cost dummies; column (2) of Table 6 is the same specification by OLS.
The table puts the four market-structure regressors side by side, with the
standard errors in parentheses and the article's stars: \*\*\* 1%, \*\* 5%, \*
10%.

| Regressor | What it measures | 2SGMM (article, Table 3, col. 2) | OLS (article, Table 6, col. 2) |
|---|---|---|---|
| `rthhi` | passenger HHI of the route | +0.8192 (0.410) \*\* | -0.3126 (0.068) \*\*\* |
| `maxcthhi` | passenger HHI of the more concentrated endpoint city | -1.5144 (0.527) \*\*\* | +0.1057 (0.196) |
| `lcc` | Gol or Azul selling tickets on the route | -0.0412 (0.072) | -0.1636 (0.033) \*\*\* |
| `maxalccfu` | Gol or Azul present in one of the endpoint cities | -0.4234 (0.179) \*\* | -0.1793 (0.137) |
| N | | 19,419 | 19,590 |

Four readings, in the order of chapter 4
([04-from-the-model-to-the-hypotheses.md](04-from-the-model-to-the-hypotheses.md)).

**Internalisation at the airport.** The coefficient of `maxcthhi` is negative at
1% in 2SGMM: where one airline dominates the more concentrated endpoint city of
the route, the odds that an arrival of the full-service carriers is more than
fifteen minutes late are lower, all else constant. The article reads this as
clear evidence for H1 (article, Section 4). The sign is also the one the argument of chapter 3
predicts (whoever suffers most of the congestion it causes to itself schedules
more carefully); the estimate does not measure its Proposition 1.

**Competition on the route.** The coefficient of `rthhi` is positive at 5%: more
concentration on the route itself comes with higher odds of delay. The game of
chapter 3 leaves that sign open; the article does not. Its hypothesis H2, taken
from the competition-quality literature, expects it positive, and the article
reads the estimate as evidence for H2. The separation between `rthhi` and `maxcthhi` is what allows the two
channels to be measured at the same time: market power where the airline sells,
internalisation where it congests.

**The non-price spillover.** The presence of a low-cost carrier on the route,
`lcc`, is not significant for the odds in 2SGMM; its presence in one of the
endpoint cities, `maxalccfu`, lowers the odds of delay of the incumbents at 5%.
The effect operates through the city, on routes the entrant does not even fly:
potential competition. It is the non-price *spillover* of the article's title.
The article states it with a caution that this study keeps. It reports some
evidence of extra internalisation after entry, for the odds of a delay and not
for its length: in the two columns in minutes the coefficient has no star,
-0.4861 (1.683) and -0.823 (1.706) (article, Table 3, columns (4) and (6)).
Beside it stands a fact of Table 2: the variable has a mean of 1.00 and a
standard deviation of 0.04, a dummy that equals 1 in almost every route-month.
On the route itself the response is not significant or significant only at 10%,
and the article does not find enough evidence for the cost-cutting response of
Prince and Simon (2015) (article, Section 4). The article gave its third
hypothesis no expected sign; the sign it found is the one that the monograph's
"Pressuposição 3" (Assumption 3) expected.

**The sign reversal.** In OLS the two concentrations have the opposite sign:
`rthhi` negative at 1%, `maxcthhi` positive with no star. If endogeneity were
innocuous, the two estimators would give the same sign. The direction of the
bias is the one that the simultaneity of the game predicts (in equilibrium,
flights, shares and delay are decided together), and that is what makes Table 6
the article's identifying argument, not a robustness exercise. In the columns in
minutes the two estimators already agree in sign and only the magnitude changes:
in column (4) of Table 3, `rthhi` is +30.0753 (8.853) \*\*\*, `maxcthhi` is
-19.1045 (6.514) \*\*\*, `lcc` comes out positive at 10%, +2.4889 (1.464), and
`maxalccfu` is -0.4861 (1.683), with no star (article, Table 3).

![Exhibit 2: The two concentration coefficients read in percentage points of late flights](../../reports/exhibits/figures/magnitudes.svg)

***[Extension]** This repository's reading of the article's coefficients: the
article reports effects on the log-odds, not these magnitudes. Each coefficient
of column (2) of Table 3 is passed through equation (6.1) of chapter 6 from the
mean share of late arrivals of the full-service carriers, 23.8%, with the other
regressors held fixed. Every quantity is computed on the 20,450 route-months
and 190 routes of that re-estimated column, for both sets of coefficients. The
change is one within-route standard deviation, 0.116 for `rthhi` and 0.061 for
`maxcthhi`, or the interquartile range, 0.158 and 0.092. Intervals are 95%, by
the delta method on the coefficient's standard error.*

With the re-estimated coefficients, one within-route standard deviation more
concentration on the route comes with 1.95 percentage points more late flights
(0.21 to 3.68), and one more at the endpoint city with 1.60 points fewer (0.52
to 2.67); the published coefficients give +1.76 and -1.63. The significance of
each effect is the article's test on the coefficient, 5% for the route and 1%
for the city: the delta-method interval of the published route effect grazes
zero (-0.01 to 3.54) only because it is symmetric on the share, and the
interval of the coefficient sent through the same equation does not (0.03 to
3.58).

## 2. What "to replicate" means here

The re-estimation runs on the same panel on which the authors estimated, the
article's estimation panel, published in this repository (chapter 5,
[05-the-data.md](05-the-data.md)), with the sample filters in the order of the
authors' code and the specification of chapter 6
([06-specification-and-identification.md](06-specification-and-identification.md)),
ported from Stata to Python (`linearmodels`), with the dummies rebuilt by the
code. `airline-delays estimate` (`just estimate`) estimates the six tables in
under a minute and compares each coefficient with the published one.

There is a single yardstick: the difference between the re-estimated and the
published coefficient, measured in published standard errors. It is the column
that decides whether two estimates are materially different: above about two
standard errors they would be; at less than half, they tell the same story. The
result is read with three measures per table: how many coefficients have the
published sign, how many lie within half a published standard error, and the
median and the maximum of the difference. "Follows closely" means exactly this:
the same sign and the same order of magnitude in almost all the cells, and no
cell more than one published standard error away. It does not mean "reproduces
exactly": the re-estimated sample is larger than the published one (section 9),
the HAC kernel and the finite-sample correction follow software conventions
that are translated, not copied, and one specification decision, the seasonal
dummies, had to be taken and measured (section 10).

## 3. Table 2: the descriptive statistics identify the variables

Table 2 is `corr` plus `summ` of 13 variables on the estimation sample: 20,630
route-months of 190 routes. Reproducing it is what proves that the variable
named in the code is the column printed in the article: the minima and maxima
are distinctive enough to identify each one (article, Table 2).

| Variable | published min. | re-estimated min. | published max. | re-estimated max. |
|---|---|---|---|---|
| `dailyflcong` | 0.00 | 0.0000 | 78.84 | 78.8387 |
| `dailyflncong` | 0.00 | 0.0000 | 115.80 | 115.8108 |
| `maxprdel` | 0.05 | 0.0496 | 0.70 | 0.6965 |
| `rthhi` | 0.21 | 0.2054 | 1.00 | 1.0000 |
| `maxcthhi` | 0.23 | 0.2295 | 1.00 | 1.0000 |
| `fsc_oddsarr` (ODDS) | -4.90 | -4.8978 | 4.03 | 4.0254 |
| `fsc_minsarr` (MINS) | -9.80 | -9.8000 | 131.91 | 131.9118 |

The triangle of correlations closes: 91 cells compared, with a median absolute
difference of 0.0023 and a maximum of 0.0123. The means and the standard
deviations differ by less than 0.01 except in three variables, `dailyflcong`,
`dailyflncong` and `fsc_minsarr`; the largest differences are those of
`dailyflncong`, mean 7.87 against 7.7359 and standard deviation 11.29 against
11.0434 (article, Table 2), for the same reason that the N differ (section 9).

## 4. The scorecard

The five regression tables: coefficients compared, how many with the published
sign, how many with the published verdict at 5%, how many within half a
published standard error, the median and the maximum of the difference in
published standard errors, and the median of the ratio between the re-estimated
and the published standard error.

| Table | Estimator | Coefficients | Same sign | Same verdict at 5% | Within ½ s.e. | Median difference | Maximum difference | Median s.e. ratio |
|---|---|---|---|---|---|---|---|---|
| Table 3 | 2SGMM | 60 | 60 | 59 | 53 | 0.240 | 0.691 | 0.946 |
| Table 4 | 2SGMM, robustness | 66 | 65 | 62 | 51 | 0.221 | 0.907 | 0.992 |
| Table 5 | LIML | 60 | 59 | 60 | 53 | 0.229 | 0.675 | 0.942 |
| Table 6 | OLS | 60 | 59 | 56 | 51 | 0.120 | 0.941 | 0.971 |
| Table 7 | 2SGMM, departures | 60 | 59 | 59 | 51 | 0.241 | 0.660 | 0.941 |
| **Total** (`estimation.totals`) | | **306** | **302** | **296** | **259 (84.6%)** | | **0.94** | |

The sign is a generous ruler: a coefficient can keep its sign and lose its
star. Read by the article's own ruler, the stars at 5%, 296 of the 306
coefficients keep the published verdict. Section 7 lists the 10 that do not.

The largest single difference in the whole set is 0.94 published standard
error: `lcc` in column (2) of Table 6, -0.1636 (0.033) published against
-0.1325 re-estimated (article, Table 6). No cell reaches one standard error.
The median ratio of the standard errors is below 1 in every table: the
re-estimated standard errors are systematically smaller than the published
ones, which is consistent with a larger sample.

## 5. Cell by cell, where it matters

The cells that support the reading of section 1, published and re-estimated,
with the difference in published standard errors.

| Table, column | Regressor | Published [s.e.] | Re-estimated [s.e.] | Difference in s.e. |
|---|---|---|---|---|
| 3, (2) ODDS, 2SGMM | `rthhi` | +0.8192 [0.410] | +0.9028 [0.3993] | 0.20 |
| 3, (2) | `maxcthhi` | -1.5144 [0.527] | -1.4839 [0.5212] | 0.06 |
| 3, (2) | `lcc` | -0.0412 [0.072] | -0.0013 [0.0704] | 0.55 |
| 3, (2) | `maxalccfu` | -0.4234 [0.179] | -0.4417 [0.1869] | 0.10 |
| 3, (2) | `prwheather` | +4.7145 [0.093] | +4.7696 [0.0927] | 0.59 |
| 3, (2) | `maxprdel` | +1.5460 [0.228] | +1.5080 [0.2286] | 0.17 |
| 3, (4) MINS, 2SGMM | `rthhi` | +30.0753 [8.853] | +24.7541 [7.3726] | 0.60 |
| 3, (4) | `maxcthhi` | -19.1045 [6.514] | -16.0126 [5.9779] | 0.47 |
| 3, (4) | `lcc` | +2.4889 [1.464] | +1.8309 [1.2356] | 0.45 |
| 6, (2) ODDS, OLS | `rthhi` | -0.3126 [0.068] | -0.2914 [0.0669] | 0.31 |
| 6, (2) | `maxcthhi` | +0.1057 [0.196] | +0.0938 [0.1911] | 0.06 |
| 6, (2) | `lcc` | -0.1636 [0.033] | -0.1325 [0.0327] | 0.94 |
| 6, (2) | `maxalccfu` | -0.1793 [0.137] | -0.2117 [0.1424] | 0.24 |

The four market-structure coefficients of the baseline column come out with the
published sign, three of them within a quarter of a standard error; the
exception is `lcc`, whose published coefficient was already not significant and
whose re-estimated one is even closer to zero. In the columns in minutes the
re-estimated coefficients of the two concentrations are smaller in absolute
value than the published ones, with the same sign; the difference lies between
0.44 and 0.69 published standard error in the eight HHI cells of columns (3) to
(6) of Table 3.

## 6. The sign reversal of the HHIs, comparison by comparison

The article's central argument is a statement about 12 comparisons: two HHIs
times six columns, OLS (Table 6) against 2SGMM (Table 3). The count is 4
reversals in the published tables, 4 in the re-estimation, the 4 published ones
reproduced, and agreement on whether or not there is a reversal in 12 of 12.
The reversals are in columns (1) and (2), regressand ODDS; in the columns in
minutes OLS and 2SGMM already come out with the same sign in the article, and
only the magnitude changes, and the same happens here.

| Column | Regressand | Variable | Published OLS | Published 2SGMM | Reverses? | Re-estimated OLS | Re-estimated 2SGMM | Reverses? |
|---|---|---|---|---|---|---|---|---|
| (1) | ODDS | `rthhi` | -0.2086 | +0.8050 | yes | -0.2080 | +0.8843 | yes |
| (1) | ODDS | `maxcthhi` | +0.1614 | -1.4772 | yes | +0.1540 | -1.4551 | yes |
| (2) | ODDS | `rthhi` | -0.3126 | +0.8192 | yes | -0.2914 | +0.9028 | yes |
| (2) | ODDS | `maxcthhi` | +0.1057 | -1.5144 | yes | +0.0938 | -1.4839 | yes |
| (3) | MINS | `rthhi` | +3.3899 | +30.6290 | no | +3.2388 | +25.0753 | no |
| (3) | MINS | `maxcthhi` | -2.4930 | -19.4278 | no | -1.5739 | -16.5621 | no |
| (4) | MINS | `rthhi` | +2.4833 | +30.0753 | no | +2.3997 | +24.7541 | no |
| (4) | MINS | `maxcthhi` | -2.9092 | -19.1045 | no | -2.0808 | -16.0126 | no |
| (5) | MINS > 15 | `rthhi` | +3.2958 | +31.9607 | no | +3.1446 | +25.8908 | no |
| (5) | MINS > 15 | `maxcthhi` | -2.9449 | -20.9849 | no | -2.0368 | -17.9201 | no |
| (6) | MINS > 15 | `rthhi` | +2.3998 | +31.5567 | no | +2.3180 | +25.7167 | no |
| (6) | MINS > 15 | `maxcthhi` | -3.3809 | -20.6986 | no | -2.5603 | -17.3922 | no |

The article's sharpest statement is also the cheapest to check, and it holds:
instrumenting reverses the sign of the two concentrations exactly where the
article says it does, and nowhere else.

## 7. The four cells with a different sign

Of the 306 coefficients, 4 come out with a sign different from the published
one. All four are coefficients of at most 0.38 of their own published standard
error (`lcc` in column (2) of Table 5), with no star in the article, and the
difference lies between 0.09 and 0.52 standard error.

| Table, column | Regressor | Published [s.e.] | Re-estimated | Difference in s.e. |
|---|---|---|---|---|
| 4, (5) | `dailyflncong` | +0.0007 [0.003] | -0.0003 | 0.33 |
| 5, (2) | `lcc` | -0.0280 [0.073] | +0.0100 | 0.52 |
| 6, (6) | `dailyflcong` | +0.0010 [0.032] | -0.0018 | 0.09 |
| 7, (1) | `cshare` | -0.0053 [0.065] | +0.0092 | 0.22 |

A coefficient worth less than half its standard error has no sign in the
statistical sense; what these four cells record is that the re-estimation puts
it on the other side of zero, a fraction of the standard error away. None of the
four is a market-structure regressor with a star.

### The ten cells with a different verdict at 5%

The article prints two stars for p < 0.05. The re-estimated verdict is the
ratio of the coefficient to its standard error against the normal quantile,
1.96. In 10 of the 306 cells one side reaches 5% and the other does not: 6
reach it here and not in the article, 4 reach it in the article and not here.

| Table, column | Regressor | Published [s.e.] | Stars | Re-estimated [s.e.] | Ratio | At 5% here |
|---|---|---|---|---|---|---|
| 3, (2) | `dailyflcong` | +0.0043 [0.002] | \* | +0.0046 [0.0023] | 2.00 | yes |
| 4, (1) | `dailyflcong` | +0.0043 [0.002] | \* | +0.0046 [0.0023] | 2.00 | yes |
| 4, (3) | `dailyflncong` | +0.0043 [0.002] | \*\* | +0.0040 [0.0021] | 1.88 | no |
| 4, (6) | `rthhi` | +0.6491 [0.350] | \* | +0.7257 [0.3388] | 2.14 | yes |
| 4, (7) | `rthhi` | +0.6535 [0.350] | \* | +0.7317 [0.3391] | 2.16 | yes |
| 6, (4) | `maxcthhi` | -2.9092 [1.378] | \*\* | -2.0808 [1.3368] | 1.56 | no |
| 6, (5) | `dailyflncong` | -0.0257 [0.013] | \* | -0.0279 [0.0133] | 2.11 | yes |
| 6, (5) | `maxcthhi` | -2.9449 [1.391] | \*\* | -2.0368 [1.3483] | 1.51 | no |
| 6, (6) | `maxcthhi` | -3.3809 [1.384] | \*\* | -2.5603 [1.3438] | 1.91 | no |
| 7, (1) | `dailyflcong` | +0.0043 [0.002] | \* | +0.0046 [0.0022] | 2.04 | yes |

Three readings. None of the market-structure coefficients of Table 3, the table
on which the article's hypotheses rest, changes its verdict: the only cell of
that table in the list is a control, `dailyflcong`, which the article marks at
10% and the re-estimation puts at 5%. In the robustness table, `rthhi` moves
from 10% to 5% in columns (6) and (7), in the direction of H2. And three of the
four losses are `maxcthhi` in the columns in minutes of Table 6: negative with
two stars in the article, negative with a ratio between 1.51 and 1.91 here.
Table 6 is the uninstrumented benchmark, and the sign reversal of section 6 is a
statement about its `ODDS` columns, (1) and (2), which are not in the list.

## 8. Identification statistics and standard errors

**Hansen's J.** In the 24 columns that report it (the whole of Tables 3, 5 and
7 and six columns of Table 4), the verdict at 5% is the same in the published
and in the re-estimated tables in every one: columns (3) and (5) of Table 4
reject orthogonality in both cases, with published p-values of 0.0178 and
0.0047 (article, Table 4), and the other 22 do not reject in either. The two
rejections are the columns that remove `maxcthhi` or the delay controls from
the specification, the ones that the article itself presents as incomplete
specifications.

**Kleibergen-Paap.** The identification statistics are in chapter 6, section 8:
in the ODDS columns the re-estimation gets the level right to within a few per
cent; in the columns in minutes the distance is larger, and the reason is the
sample.

**Standard errors.** The median of the ratio between the re-estimated and the
published standard error is 0.946 in Table 3 and is below 1 in every table.

**Other inference choices.** **[Extension]** The article chose Newey-West
errors after testing its residuals, and every number of this chapter uses that
choice. [Appendix E](appendix-e-other-inference-choices.md) goes beyond the
article: it estimates the same columns under six other choices, each with the
strength of its first stage. The two concentration terms have the article's
sign under all seven; their level of significance depends on the choice.

**F statistic.** It is not reproduced. The F of the published tables is the
joint Wald of `ivreg2` over all the regressors, including the dummies, under
its own convention; the `linearmodels` analogue does not measure the same
thing, and the cell is left empty on purpose. The adjusted R², the RMSE and the
J of each column are printed published and re-estimated side by side.

## 9. Note on the sample

The published tables report N between 19,408 and 19,590. The re-estimation on
the published panel, with the filters of chapter 6 in the order in which the
authors' code applies them, gives N between 20,447 and 20,630, 5.3% more. The
two N are recorded side by side for each column, and no filter is reconstructed
to bring them closer: by decision, the scorecard of the re-estimated tables
against the published ones is the result of the replication, and the two sample
sizes are reported as they are.

## 10. Sensitivity: the seasonal dummies

The authors' code creates the 60 region × month seasonal dummies, and the
program that would decide whether they enter the regression was not delivered;
the article speaks of *seasonality controls*. The decision to include them was
taken and measured both ways, in columns (1) and (2) of Table 3.

| Column | Seasonal dummies | N | Parameters | `rthhi` [s.e.] | `maxcthhi` [s.e.] | Adjusted R² | J |
|---|---|---|---|---|---|---|---|
| (1) | yes | 20,450 | 396 | +0.8843 [0.3652] | -1.4551 [0.5185] | 0.6713 | 1.7234 |
| (1) | no | 20,450 | 341 | +0.8661 [0.3588] | -1.4078 [0.5103] | 0.6712 | 2.2337 |
| (2) | yes | 20,450 | 398 | +0.9028 [0.3993] | -1.4839 [0.5212] | 0.6710 | 1.7011 |
| (2) | no | 20,450 | 343 | +0.8876 [0.3905] | -1.4371 [0.5133] | 0.6708 | 2.1977 |

No sign changes, and the differences are in the second decimal place; including
them brings `maxcthhi` closer to the published coefficients and takes `rthhi`
further from them. The delay outlier threshold does not vary here: it acts at
the flight level, before aggregation, and the article's estimation panel
arrives aggregated; that parameter belongs to the reconstruction chain of
chapter 5.

## 11. What 2013 estimated and what 2016 estimated

The author's undergraduate monograph (USP, 2013), an outside document, cited and
not redistributed, estimated the same question in another design: an airline ×
route × month panel, with the share of flights delayed by more than 30 minutes
as the dependent variable, 87,237 observations, weighted fixed effects, a route
HHI over planned flights and a concentration ratio of the two largest at the
airport (monograph, sections 5 to 7, outside document). It found positive and
significant coefficients for the two concentration measures, an ambiguous effect
for the presence of Gol and a negative effect for Azul at its own airport, and
read the concentrations as a "tragédia dos comuns" (tragedy of the commons)
(monograph, section 7, outside document). The article estimated a route × month
panel, with the delay of the full-service carriers above 15 minutes, passenger
HHI, 2SGMM with instruments and HAC standard errors.

The coefficients do not compare: unit of observation, basis of the HHI,
estimator, regressand and delay threshold differ between the two studies. What
compares is the question, and it is the same. That is why the monograph's
regression is not re-estimated here, nor is its concentration sign placed next
to the article's as if it were the same quantity. What the reconstruction panel
offers that is comparable is the construction: `rthhi_flights` is the route HHI
over scheduled flights, the same operation as the monograph's `hhi`, and
`fsc_prdelarr30m` carries the 30-minute cut
([appendix-d-extensions.md](appendix-d-extensions.md), sections 3 and 9).

## Scope and next steps

This chapter reads the published results and their re-estimation on the
article's estimation panel; it does not estimate the reconstruction panel,
which carries neither the passenger HHIs nor the instruments (chapter 5,
section 9). The next step of the replication is the same as that of the
Kleibergen-Paap statistic: a synthetic panel with statistics known in closed
form. The next step of the study is chapter 8
([08-reception.md](08-reception.md)): what the field took from these results
and what remains open.

## Where to check

The key or file behind each sentence, in order. Keys are of
`reports/summary.json` unless another file is named:

| Section | What it supports | Where |
|---|---|---|
| 1 | the four market-structure coefficients | `published.table3.col2`, `published.table6.col2` |
| 1 | the city dummy in the columns in minutes; its mean and standard deviation | `published.table3.col4`, `published.table3.col6`; `published.table2.maxalccfu` |
| 1 | Exhibit 2: the mean share of 23.8%, the sample, the changes | `mean_share_late`, `sample`, `regressors.<name>.effects.<change>.change` of `reports/exhibits/magnitudes.json` |
| 1 | the interval of 0.03 to 3.58 | `ci95_mapped_pp` in the same file |
| 2 | the panel, published by decision | `DECISIONS.md` ADR-0020 |
| 2 | under a minute for the six tables | `estimation.seconds`, which reads `recipes.estimate` of `reports/requirements.json` |
| 2 | the yardstick | `difference_in_se` of `reports/replication/results.json` |
| 3 | 20,630 route-months of 190 routes | `estimation.sample`: `n_after_singleton_cut`, `routes` |
| 3 | the minima, maxima, means and standard deviations | `table2.comparison.univariate` of `reports/replication/results.json` |
| 3 | 91 correlations, 0.0023 and 0.0123 | `estimation.table2`: `n_correlations`, `median_abs_correlation_difference`, `max_abs_correlation_difference` |
| 4 | the scorecard | `estimation.tables`, `estimation.totals` |
| 4 | 296 of 306 verdicts; the largest difference, 0.94, and its cell | `estimation.totals`: `same_verdict_5pct`, `max_difference_in_se`; `reports/replication/tables.md` |
| 5 | the cells, and the eight HHI cells in minutes | `reports/replication/tables.md` |
| 6 | 4 reversals, 12 of 12 | `estimation.hhi`: `n_inverted_published`, `n_inverted_replicated`, `n_inversion_replicates`, `n_pattern_agrees`, `columns_with_inversion` |
| 6 | the twelve comparisons | `hhi_sign_inversions.detail` of `reports/replication/summary.json` |
| 7 | the four cells with a different sign | `estimation.totals.sign_agreement` (302); `reports/replication/tables.md` |
| 7 | the ten cells with a different verdict: 6 and 4 | `estimation.totals`: `verdict_5pct_changes`, `verdict_5pct_gains`, `verdict_5pct_losses`; `reports/replication/tables.md` |
| 8 | Hansen's J in 24 columns | rows "J p-value" of `reports/replication/tables.md` |
| 8 | the ratio of the standard errors | `estimation.tables.<table>.median_se_ratio` |
| 8 | the F left empty; the adjusted R², the RMSE and the J | `src/airline_delays/estimation/estimators.py`; `reports/replication/tables.md` |
| 9 | the two ranges of N and the 5.3% | `estimation`: `n_obs_published_range`, `n_obs_replicated_range`, `n_obs_excess_pct` |
| 9 | the two N side by side; the decision to report them as they are | `reports/replication/tables.md`; `n_obs` of `reports/replication/summary.json`; `DECISIONS.md` ADR-0020 |
| 10 | the grid with and without the seasonal dummies; the outlier threshold | `reports/replication/sensitivity.json`; `DECISIONS.md` ADR-0008 |
| 11 | what the monograph estimated | `docs/notes/monograph-2013.md` |
| Scope | the synthetic panel as next step | `ROADMAP.md` |

- `reports/summary.json`: `published.table3`, `published.table6`;
  `estimation.tables`, `totals`, `hhi`, `table2`, `sample`,
  `n_obs_published_range`, `n_obs_replicated_range`, `n_obs_excess_pct`,
  `seconds`.
- `reports/replication/tables.md`: each table, published against re-estimated,
  with the difference in published standard errors;
  `reports/replication/summary.json`: the scorecard by table and
  `hhi_sign_inversions.detail`; `reports/replication/results.json`: each cell
  and each statistic; `reports/replication/sensitivity.json`: the grid of
  section 10. All written by `just estimate`.
- `reports/exhibits/magnitudes.json`: the percentage points of Exhibit 2, with
  the definition of each change; written by `airline-delays exhibits`.
- `src/airline_delays/estimation/published.json`: Tables 2-7 transcribed from
  the article by `src/airline_delays/estimation/published.py`.
- `docs/notes/replication.md`: the research note on the replication;
  `docs/notes/monograph-2013.md`: the note on the monograph.

Full references in [bibliography.md](bibliography.md).
