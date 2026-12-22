# Appendix E. Beyond the article: the estimates under other inference choices

**[Extension]** This appendix goes beyond the article, Bendinelli, Bettini &
Oliveira (2016, *Transportation Research Part A* 85, 39-52, doi
10.1016/j.tra.2016.01.001). It takes the article's own columns, its panel and
its instruments, and changes only how the uncertainty of the estimates is
measured, one choice at a time. The reader leaves with the coefficients, their
standard errors and the strength of the instruments under each choice.

The article made its own choice and justified it. It tested the residuals for
heteroskedasticity and rejected constant variance, tested them for
autocorrelation and found it at order 13, and therefore used Newey-West
standard errors with a Bartlett kernel and a bandwidth of $`T^{1/3}`$, with
$`T = 144`$ months (article, section 3.4 and note 18). That is the first row of
every table below, and it reproduces `reports/replication/results.json`. How
the errors behave when they are grouped by route is a question the article did
not ask. Its findings stand in its own words in
[chapter 7](07-results-and-replication.md).

<!-- table:headline -->

| Column | Inference choice | `rthhi` | `maxcthhi` | `lcc` | `maxalccfu` | zero rows | Weak KP F |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3(2) ODDS | Newey-West, 4 lags (the article's choice) | 0.903 [0.399] \*\* | -1.484 [0.521] \*\*\* | -0.001 [0.070] | -0.442 [0.187] \*\* | 18 | 32.9 |
| 3(2) ODDS | Newey-West, 4 lags within the route | 0.904 [0.393] \*\* | -1.483 [0.510] \*\*\* | -0.001 [0.069] | -0.442 [0.183] \*\* | 18 | 33.4 |
| 3(2) ODDS | Newey-West, 13 lags within the route | 0.893 [0.472] \* | -1.487 [0.629] \*\* | -0.003 [0.084] | -0.445 [0.208] \*\* | 18 | 18.8 |
| 3(2) ODDS | Clustered by route | 0.815 [0.560] | -1.452 [0.787] \* | -0.018 [0.100] | -0.459 [0.194] \*\* | 18 | 9.4 |
| 3(2) ODDS | Clustered by undirected city pair | 0.816 [0.585] | -1.404 [0.930] | -0.023 [0.111] | -0.455 [0.193] \*\* | 18 | 4.9 |
| 3(2) ODDS | Clustered by route and month | 0.821 [0.626] | -1.460 [0.871] \* | -0.018 [0.108] | -0.455 [0.191] \*\* | 18 | 7.1 |
| 3(2) ODDS | Driscoll-Kraay, 4 lags | 0.967 [0.525] \* | -1.653 [0.735] \*\* | -0.005 [0.082] | -0.419 [0.150] \*\*\* | 18 | 11.6 |
| 3(4) MINS | Newey-West, 4 lags (the article's choice) | 24.754 [7.373] \*\*\* | -16.013 [5.978] \*\*\* | 1.831 [1.236] | -0.710 [1.680] | 26 | 12.4 |
| 3(4) MINS | Newey-West, 4 lags within the route | 24.707 [7.299] \*\*\* | -16.002 [5.904] \*\*\* | 1.821 [1.224] | -0.716 [1.623] | 26 | 12.6 |
| 3(4) MINS | Newey-West, 13 lags within the route | 24.845 [9.129] \*\*\* | -16.163 [7.309] \*\* | 1.845 [1.535] | -0.734 [1.778] | 26 | 6.5 |
| 3(4) MINS | Clustered by route | 24.842 [14.211] \* | -16.143 [10.470] | 1.876 [2.285] | -0.800 [1.875] | 26 | 2.2 |
| 3(4) MINS | Clustered by undirected city pair | 25.264 [19.048] | -16.513 [13.533] | 1.923 [3.044] | -0.855 [2.378] | 26 | 1.1 |
| 3(4) MINS | Clustered by route and month | 24.526 [15.032] | -16.082 [10.822] | 1.835 [2.422] | -0.891 [2.003] | 26 | 1.9 |
| 3(4) MINS | Driscoll-Kraay, 4 lags | 24.649 [9.978] \*\* | -16.971 [6.422] \*\*\* | 1.878 [1.768] | -1.067 [1.403] | 26 | 8.1 |

<!-- /table:headline -->

Cells are coefficient [standard error], re-estimated on the article's panel;
\*\*\*, \*\* and \* mark 1%, 5% and 10%, the article's levels. `3(2)` is Table
3, column (2), the odds of delay; `3(4)` is column (4), the minutes of delay.
`rthhi` is the concentration of the route and `maxcthhi` that of the more
concentrated endpoint city; `lcc` is low-cost presence on the route and
`maxalccfu` presence at an endpoint city. "Zero rows" counts the rows where
`maxalccfu` is 0, the only ones that identify it (section 5). "Weak KP F" is the
Kleibergen and Paap (2006) F of the first stage under the same choice: the smaller it is,
the less the standard errors to its left can be relied on.

## 1. What each choice assumes

| Choice | Which errors may be correlated |
|---|---|
| Newey-West, 4 lags | neighbouring rows of the sorted panel, up to four apart, with declining weight: the article's choice as `linearmodels` computes it (chapter 6, section 6) |
| Newey-West, 4 lags within the route | the same, with the lag counted in months between rows of one route |
| Newey-West, 13 lags within the route | months of one route up to 13 apart, the order at which the article finds autocorrelation |
| Clustered by route | any two months of the same directional route |
| Clustered by undirected city pair | any two months of the pair, in both directions |
| Clustered by route and month | any two months of a route, and any two routes in a month (Cameron, Gelbach and Miller, 2011) |
| Driscoll-Kraay, 4 lags | any two routes in the same month or up to four months apart (Driscoll and Kraay, 1998) |

The route of the panel is directional: Manaus to Boa Vista and Boa Vista to
Manaus are two routes and one city pair. The distinction matters here. Every
instrument has the same value in both directions in the same month, and the
correlation between directions is 0.957 for `rthhi` and 0.988 for `maxcthhi`
(`two_directions`). The two directions are not separate evidence on the first
stage, which is the case for the city pair as the group. Column (2) has 190
routes and 98 city pairs.

No choice here is the correct one by construction. The Newey-West form is due
to Newey and West (1987). It bounds how long the dependence lasts; a cluster
leaves it free within the group and assumes none across groups.

Each choice also sets the efficient weight of the two-step estimator, so the
coefficients move a little from row to row. The generated report repeats the
table with the article's coefficients kept still. One reading changes there:
in column (2) under Driscoll-Kraay errors, `rthhi` is outside 10% and
`maxcthhi` inside 10% but not 5% (`article_coefficients`).

## 2. Tests that do not lean on the first stage

The ratio of a coefficient to its standard error is a guide only when the
instruments are strong. Anderson and Rubin (1949) test the coefficients without
inverting the first stage, so the level of the test does not depend on
instrument strength; the version here is the reduced-form one of Chernozhukov
and Hansen (2008), with the covariance of each choice. The joint test asks
whether both concentration coefficients are zero. The test of one coefficient
leaves the other free, by the projection method of Dufour and Taamouti (2005),
and is conservative: a large p-value there does not show that the coefficient is
zero.

<!-- table:identification -->

| Column | Inference choice | KP rk LM | KP p | Weak KP F | AR p, both HHI | AR p, `rthhi` | AR p, `maxcthhi` | J p |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3(2) ODDS | Newey-West, 4 lags (the article's choice) | 145.5 | <0.001 | 32.9 | 0.026 | 0.195 | 0.065 | 0.637 |
| 3(2) ODDS | Newey-West, 4 lags within the route | 148.7 | <0.001 | 33.4 | 0.021 | 0.181 | 0.056 | 0.630 |
| 3(2) ODDS | Newey-West, 13 lags within the route | 82.1 | <0.001 | 18.8 | 0.099 | 0.377 | 0.198 | 0.742 |
| 3(2) ODDS | Clustered by route | 35.7 | <0.001 | 9.4 | 0.277 | 0.691 | 0.485 | 0.893 |
| 3(2) ODDS | Clustered by undirected city pair | 18.5 | 0.001 | 4.9 | 0.345 | 0.706 | 0.683 | 0.913 |
| 3(2) ODDS | Clustered by route and month | 22.4 | <0.001 | 7.1 | 0.398 | 0.764 | 0.595 | 0.911 |
| 3(2) ODDS | Driscoll-Kraay, 4 lags | 17.6 | 0.001 | 11.6 | 0.090 | 0.426 | 0.233 | 0.781 |
| 3(4) MINS | Newey-West, 4 lags (the article's choice) | 35.5 | <0.001 | 12.4 | <0.001 | <0.001 | 0.029 | 0.245 |
| 3(4) MINS | Newey-West, 4 lags within the route | 36.2 | <0.001 | 12.6 | <0.001 | <0.001 | 0.027 | 0.243 |
| 3(4) MINS | Newey-West, 13 lags within the route | 18.3 | <0.001 | 6.5 | 0.001 | 0.004 | 0.108 | 0.337 |
| 3(4) MINS | Clustered by route | 5.7 | 0.057 | 2.2 | 0.036 | 0.065 | 0.367 | 0.500 |
| 3(4) MINS | Clustered by undirected city pair | 2.9 | 0.234 | 1.1 | 0.105 | 0.183 | 0.587 | 0.600 |
| 3(4) MINS | Clustered by route and month | 5.0 | 0.082 | 1.9 | 0.060 | 0.118 | 0.413 | 0.544 |
| 3(4) MINS | Driscoll-Kraay, 4 lags | 13.1 | 0.001 | 8.1 | 0.002 | 0.077 | 0.103 | 0.483 |

<!-- /table:identification -->

"KP p" tests the null that the instruments do not identify the two
coefficients. "AR p" tests that the coefficients are zero. "J p" tests the
instruments jointly, as in the article. An Anderson-Rubin rejection can also
come from an instrument that does not belong in the exclusion restriction.

## 3. The same count over the article's other columns

The article estimates by 2SGMM in Tables 3, 4 and 7. The table counts, among
the columns that carry each concentration term, how many have the article's
sign and how many are inside each level. The columns share one panel and are not
independent pieces of evidence.

Two of the columns, (3) and (5) of Table 4, drop part of the specification on
purpose, and Hansen's J rejects their instruments at 5% under the article's
errors (p of 0.037 and 0.005). It rejects neither when clustered by route
(0.374 and 0.208). [Chapter 7](07-results-and-replication.md) discusses them.

<!-- table:tally -->

| Inference choice | `rthhi`: article's sign, of 16 | inside 5% | inside 10% | `maxcthhi`: article's sign, of 16 | inside 5% | inside 10% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Newey-West, 4 lags (the article's choice) | 16 | 12 | 13 | 16 | 15 | 16 |
| Newey-West, 4 lags within the route | 16 | 12 | 13 | 16 | 15 | 16 |
| Newey-West, 13 lags within the route | 16 | 9 | 12 | 16 | 14 | 15 |
| Clustered by route | 16 | 2 | 8 | 16 | 0 | 10 |
| Clustered by undirected city pair | 16 | 0 | 0 | 16 | 0 | 0 |
| Clustered by route and month | 16 | 0 | 7 | 16 | 0 | 7 |
| Driscoll-Kraay, 4 lags | 16 | 8 | 12 | 16 | 15 | 15 |

<!-- /table:tally -->

## 4. Without one control, and without the crisis months

Two objections can be put to the specification rather than to the errors. The
control `maxprdel`, the share of delayed flights at the endpoint cities, may
absorb part of the effect of concentration. And the air traffic crisis, from
October 2006 to December 2007 in `data/external/events.csv`, may drive the
result; without it, 2,117 rows leave the sample. Column (2), the odds of delay:

<!-- table:checks_odds -->

| Inference choice | no `maxprdel`: `rthhi` | `maxcthhi` | Weak KP F | AR p, both HHI | no crisis: `rthhi` | `maxcthhi` | Weak KP F | AR p, both HHI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Newey-West, 4 lags (the article's choice) | 0.785 [0.402] \* | -1.466 [0.518] \*\*\* | 31.8 | 0.036 | 0.793 [0.390] \*\* | -2.038 [0.527] \*\*\* | 32.1 | 0.005 |
| Newey-West, 4 lags within the route | 0.787 [0.396] \*\* | -1.465 [0.507] \*\*\* | 32.3 | 0.030 | 0.793 [0.384] \*\* | -2.037 [0.516] \*\*\* | 32.9 | 0.004 |
| Newey-West, 13 lags within the route | 0.768 [0.475] | -1.462 [0.624] \*\* | 18.2 | 0.126 | 0.782 [0.462] \* | -2.034 [0.638] \*\*\* | 19.0 | 0.037 |
| Clustered by route | 0.657 [0.564] | -1.385 [0.769] \* | 9.0 | 0.334 | 0.746 [0.553] | -1.982 [0.833] \*\* | 10.2 | 0.176 |
| Clustered by undirected city pair | 0.645 [0.583] | -1.338 [0.900] | 4.7 | 0.420 | 0.732 [0.584] | -1.971 [0.985] \*\* | 5.3 | 0.289 |
| Clustered by route and month | 0.694 [0.632] | -1.433 [0.852] \* | 6.9 | 0.436 | 0.768 [0.608] | -2.020 [0.909] \*\* | 7.6 | 0.254 |
| Driscoll-Kraay, 4 lags | 0.903 [0.529] \* | -1.711 [0.694] \*\* | 11.4 | 0.074 | 0.828 [0.476] \* | -2.106 [0.681] \*\*\* | 11.4 | 0.041 |

<!-- /table:checks_odds -->

Column (4), the minutes of delay:

<!-- table:checks_minutes -->

| Inference choice | no `maxprdel`: `rthhi` | `maxcthhi` | Weak KP F | AR p, both HHI | no crisis: `rthhi` | `maxcthhi` | Weak KP F | AR p, both HHI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Newey-West, 4 lags (the article's choice) | 25.104 [7.367] \*\*\* | -16.222 [6.008] \*\*\* | 12.4 | <0.001 | 12.638 [6.388] \*\* | -17.134 [5.486] \*\*\* | 11.0 | 0.004 |
| Newey-West, 4 lags within the route | 25.056 [7.292] \*\*\* | -16.215 [5.934] \*\*\* | 12.6 | <0.001 | 12.646 [6.327] \*\* | -17.124 [5.421] \*\*\* | 11.3 | 0.003 |
| Newey-West, 13 lags within the route | 25.206 [9.125] \*\*\* | -16.388 [7.355] \*\* | 6.5 | 0.001 | 12.778 [7.602] \* | -17.394 [6.543] \*\*\* | 5.9 | 0.017 |
| Clustered by route | 25.230 [14.069] \* | -16.422 [10.481] | 2.2 | 0.029 | 12.606 [11.240] | -17.408 [9.174] \* | 1.9 | 0.126 |
| Clustered by undirected city pair | 25.681 [18.840] | -16.821 [13.557] | 1.1 | 0.091 | 13.044 [14.566] | -17.953 [11.261] | 1.0 | 0.219 |
| Clustered by route and month | 24.826 [14.906] \* | -16.386 [10.778] | 1.9 | 0.055 | 12.479 [11.711] | -17.387 [9.368] \* | 1.7 | 0.152 |
| Driscoll-Kraay, 4 lags | 24.697 [10.078] \*\* | -17.394 [6.167] \*\*\* | 8.0 | 0.001 | 13.107 [7.007] \* | -18.831 [4.748] \*\*\* | 6.2 | <0.001 |

<!-- /table:checks_minutes -->

Without the crisis months, the city coefficient of column (2) is inside 5% on
every row of the first table, and the Anderson-Rubin test of the two
coefficients is inside 5% on four of its seven rows. The route coefficient is
0.746 [0.553] when clustered by route, outside 10%. In minutes, the route
coefficient falls from 24.754 to 12.638 under the article's errors, and stays
inside 5% under them: its size leans on the crisis months.

## 5. What identifies potential competition

Table 2 of the article publishes a mean of 1.00 and a standard deviation of
0.04 for `maxalccfu` (article, Table 2): a low-cost carrier is at an endpoint city
in almost every row. The article is guarded in the same measure. It speaks of
some evidence, on the odds of delay and not on its length. The count says where
that evidence sits.

<!-- table:zero_counts -->

| Count | the whole panel | Table 3, columns (4) and (6) | Table 3, column (2) |
| --- | ---: | ---: | ---: |
| rows | 24,589 | 20,630 | 20,450 |
| rows where `maxalccfu` is 0 | 35 | 26 | 18 |
| Boa Vista to Manaus | 5 | 5 | 4 |
| Manaus to Boa Vista | 5 | 5 | 4 |
| Manaus to Porto Velho | 4 | 0 | 0 |
| Manaus to Rio Branco | 5 | 5 | 4 |
| Porto Velho to Manaus | 5 | 0 | 0 |
| Porto Velho to Rio Branco | 5 | 5 | 2 |
| Rio Branco to Manaus | 5 | 5 | 4 |
| Rio Branco to Porto Velho | 1 | 1 | 0 |
| in 2002 | 29 | 20 | 16 |
| in 2003 | 2 | 2 | 0 |
| in 2004 | 4 | 4 | 2 |

<!-- /table:zero_counts -->

With route effects in the equation, only a route where the variable changes says
anything about its coefficient. In column (2) there are five such routes and 18
rows, between February 2002 and May 2004. A clustered standard error that rests
on so few rows on five routes is not to be trusted, whatever its size;
MacKinnon and Webb (2018) study inference when few clusters are treated. The
stars of `maxalccfu` in the first table are to be read with that count beside
them. The next table leaves out, one at a time, each route and each pair that has
zeros, under the article's own errors.

<!-- table:leave_one_out -->

| Column | Left out | zero rows left | `maxalccfu`, Newey-West, 4 lags (the article's choice) | `maxcthhi`, Newey-West, 4 lags (the article's choice) |
| --- | --- | ---: | ---: | ---: |
| 3(2) ODDS | nothing | 18 | -0.442 [0.187] \*\* | -1.484 [0.521] \*\*\* |
| 3(2) ODDS | Boa Vista to Manaus | 14 | -0.277 [0.160] \* | -1.747 [0.543] \*\*\* |
| 3(2) ODDS | Manaus to Boa Vista | 14 | -0.478 [0.233] \*\* | -1.697 [0.543] \*\*\* |
| 3(2) ODDS | Manaus to Rio Branco | 14 | -0.479 [0.224] \*\* | -1.486 [0.522] \*\*\* |
| 3(2) ODDS | Porto Velho to Rio Branco | 16 | -0.489 [0.194] \*\* | -1.485 [0.521] \*\*\* |
| 3(2) ODDS | Rio Branco to Manaus | 14 | -0.543 [0.203] \*\*\* | -1.490 [0.522] \*\*\* |
| 3(2) ODDS | Boa Vista and Manaus, both directions | 10 | -0.141 [0.102] | -2.012 [0.568] \*\*\* |
| 3(2) ODDS | Manaus and Rio Branco, both directions | 10 | -0.627 [0.248] \*\* | -1.494 [0.523] \*\*\* |
| 3(2) ODDS | Porto Velho and Rio Branco, both directions | 16 | -0.489 [0.194] \*\* | -1.486 [0.521] \*\*\* |

<!-- /table:leave_one_out -->

Without Boa Vista to Manaus the coefficient is -0.277 [0.160], inside 10% and
not 5%. Without both directions of that pair it is -0.141 [0.102], outside 10%.
Without any of the other routes or pairs it stays inside 5% under Newey-West
errors. Under the same errors, the city concentration coefficient
is inside 1% on every row.

## 6. The replication gap, measured with a tighter ruler

Chapter 7 measures the gap between a published and a re-estimated coefficient in
published standard errors. When the two samples are almost the same, one
standard error is a generous ruler. If the published sample were a random subset
of $`n`$ of the $`N`$ re-estimated rows, the gap would have a standard deviation
of at most

```math
\frac{\mathrm{sd}(\hat\beta_n - \hat\beta_N)}{\mathrm{se}(\hat\beta_n)} = \sqrt{1 - \frac{n}{N}} \tag{E.1}
```

published standard errors. The equality is exact, to first order, when rows are
uncorrelated; positive correlation within routes makes the ratio smaller. The
derivation is in the docstring of `nested_ruler`
(`src/airline_delays/estimation/robustness.py`).

<!-- table:nested -->

| Table | coefficients | ruler | median gap | median expected | gaps above twice the ruler | share | share expected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all five tables | 306 | 0.225 | 0.205 | 0.151 | 63 | 20.6% | 4.6% |
| Table 3 | 60 | 0.225 | 0.240 | 0.151 | 17 | 28.3% | 4.6% |
| Table 4 | 66 | 0.225 | 0.221 | 0.151 | 15 | 22.7% | 4.6% |
| Table 5 | 60 | 0.225 | 0.229 | 0.151 | 10 | 16.7% | 4.6% |
| Table 6 | 60 | 0.225 | 0.120 | 0.151 | 9 | 15.0% | 4.6% |
| Table 7 | 60 | 0.225 | 0.241 | 0.152 | 12 | 20.0% | 4.6% |

<!-- /table:nested -->

Of the 306 gaps, 63 are larger than twice the ruler, 20.6% against the 4.6% that
a normal gap would give. The difference between the two samples is therefore not
a random draw of rows, or something besides the rows differs. The panel does not
say which. The scoreboard of chapter 7 is unchanged: it counts signs, levels and
gaps, and this ruler answers a narrower question.

## 7. In three lists

**What keeps its level under every choice shown.**

- The signs: `rthhi` is positive and `maxcthhi` negative in all 16 columns that
  carry each, under each of the seven choices.
- In column (2), the null of underidentification is rejected at 1% under each of
  the seven choices.
- In columns (2) and (4), Hansen's J does not reject the instruments at 10%
  under any of the seven.
- In columns (2) and (4), `lcc` is outside 10% under each of the seven; so is
  `maxalccfu` in column (4).
- In column (2), `maxalccfu` is inside 5% under each of the seven, on 18 rows.
  Section 5 says why that is not enough.

**What depends on the choice.** Neither concentration coefficient keeps the 5%
level under all seven choices in columns (2) and (4). Each row is its own answer:

<!-- table:levels -->

| Inference choice | 3(2) ODDS: `rthhi` | 3(2) ODDS: `maxcthhi` | 3(4) MINS: `rthhi` | 3(4) MINS: `maxcthhi` |
| --- | --- | --- | --- | --- |
| Newey-West, 4 lags (the article's choice) | inside 5% | inside 1% | inside 1% | inside 1% |
| Newey-West, 4 lags within the route | inside 5% | inside 1% | inside 1% | inside 1% |
| Newey-West, 13 lags within the route | inside 10% | inside 5% | inside 1% | inside 5% |
| Clustered by route | outside 10% | inside 10% | inside 10% | outside 10% |
| Clustered by undirected city pair | outside 10% | outside 10% | outside 10% | outside 10% |
| Clustered by route and month | outside 10% | inside 10% | outside 10% | outside 10% |
| Driscoll-Kraay, 4 lags | inside 10% | inside 5% | inside 5% | inside 1% |

<!-- /table:levels -->

- The strength of the instruments. In column (4) the F goes from 12.4 under the
  article's errors to 2.2 clustered by route and 1.1 clustered by city pair, and
  underidentification is no longer rejected at 5% in either of the two (p of
  0.057 and 0.234).
- The joint Anderson-Rubin test. In column (2) its p-value is 0.026 under the
  article's errors, 0.090 under Driscoll-Kraay and 0.277 clustered by route. In
  column (4) it is 0.036 clustered by route and 0.105 clustered by city pair.

**What this panel cannot tell.**

- Which choice is right. The standard errors of the concentration terms grow as
  more distant months are allowed to be correlated (`bandwidth_grid`). That does
  not say where the dependence ends, nor across which routes it runs.
- How large the concentration effects in minutes are once the errors are
  clustered. With a first stage that weak, neither the coefficient nor its
  standard error is a reliable guide.
- How much potential competition matters, beyond the few routes and months of
  section 5. The panel has almost no rows without a low-cost carrier at an
  endpoint.
- Why the published and the re-estimated samples differ (section 6).

## Scope and next steps

This appendix changes the inference and drops rows or one control. It does not
change the instruments, the regressors or the definition of any variable. The
next step for potential competition is the reconstruction panel, which starts in
2000, two years before the article's.

## Where to check

- `reports/replication/robustness.json`: `inference` (every 2SGMM column of
  Tables 3, 4 and 7 under each choice), `level_tally`, `two_directions`,
  `bandwidth_grid`, `potential_competition`, `checks` and `nested_samples`;
  `reports/replication/robustness.md` renders all of it, column (6) of Table 3
  and bandwidths from 0 to 24 included. Both are written by `just robustness`, in
  about a minute, which also writes the tables of this page.
- `src/airline_delays/estimation/robustness.py`: the estimators, with the
  finite-sample factors and the analyst's choices in the docstrings.
- `tests/test_estimation_robustness.py`: the first row of the tables against
  `reports/replication/results.json`, each covariance on a small synthetic
  panel, the Anderson-Rubin test against an independent regression and against
  its known size, and the numbers of this page against the JSON.
- [`bibliography.md`](bibliography.md): the works cited.
