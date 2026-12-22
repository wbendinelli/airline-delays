# Appendix E. Beyond the article: the estimates under other inference choices

**[Extension]** This appendix goes beyond the article, Bendinelli, Bettini &
Oliveira (2016, *Transportation Research Part A* 85, 39-52, doi
10.1016/j.tra.2016.01.001). It takes the article's own columns, its panel and
its instruments, and changes only how the uncertainty of the estimates is
measured, one choice at a time. The last two sections go further: section 8 lets
the instruments be slightly wrong, and section 9 crosses the choices of the
analyst with one another. The reader leaves with the coefficients, their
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
\*\*\*, \*\* and \* mark 1%, 5% and 10%, the article's levels. In the text
and in the tables below, a coefficient is "inside 5%" when the test that it is
zero rejects at 5%, and "outside 10%" when it does not reject at 10%. `3(2)` is
Table 3, column (2), the odds of delay; `3(4)` is column (4), the minutes of
delay.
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

## 8. If the instruments are only nearly excluded

**[Extension]** The article instruments concentration with the concentration of
neighbouring city pairs, in neighbourhood bands, some of it lagged one month
([chapter 6](06-specification-and-identification.md), section 4). It assumes that
the neighbours reach the delay of a route only through the concentration of the
route and of its cities. This section adds what the article did not ask: how the
two intervals change if the neighbours also have a small effect of their own. The
method is that of Conley, Hansen and Rossi (2012).

One possible path is the network. If neighbouring city pairs share airspace,
aircraft or crews with the route, what concentration does to delay there could
spill over here. Hansen's J cannot settle the matter. It compares the
instruments with one another, and a direct effect that all of them carry in
proportion to their first stage leaves it unchanged.

The size of the violation is one number, $`\delta`$. It is the direct effect of
an instrument on the outcome, in standard deviations of the outcome per standard
deviation of the instrument. Both deviations are taken after the dummies and the
other regressors are projected out. The table turns a $`\delta`$ of 0.01 into the
units of the article: log-odds or minutes for a rise of 0.1 in the instrument.

<!-- table:exclusion_units -->

| Column | Instrument | standard deviation left | direct effect of +0.1 at delta 0.01 |
| --- | --- | ---: | ---: |
| 3(2) ODDS | `h3_maxcthhi` | 0.0100 | 0.0572 |
| 3(2) ODDS | `lnh1_maxcthhi` | 0.0228 | 0.0251 |
| 3(2) ODDS | `l1h1_maxcthhi` | 0.0070 | 0.0816 |
| 3(2) ODDS | `l1h2_maxcthhi` | 0.0072 | 0.0799 |
| 3(2) ODDS | `h2_rthhi` | 0.0124 | 0.0463 |
| 3(4) MINS | `h1_maxcthhi` | 0.0070 | 0.7714 |
| 3(4) MINS | `h2_maxcthhi` | 0.0072 | 0.7561 |
| 3(4) MINS | `h3_maxcthhi` | 0.0100 | 0.5409 |

<!-- /table:exclusion_units -->

Two versions are shown. In the normal version the direct effects are independent
draws around zero with standard deviation $`\delta`$, and the interval only gets
wider. In the bounded version each effect can be anything between $`-\delta`$ and
$`+\delta`$, and the interval is the union over all of them. The bounded version
is the stricter one near the threshold, because it lets every instrument err in
the direction that hurts most.

The next table gives the smallest $`\delta`$ at which the 95% interval includes
zero. A 0 means that the ordinary interval of section 1 already includes it. The
third number of each block compares the violation with everything the instruments
predict about delay: the typical size of the direct part at that $`\delta`$, as a
share of the fitted reduced form.

<!-- table:exclusion_thresholds -->

| Column | Inference choice | `rthhi`: normal | bounded | normal, share of reduced form | `maxcthhi`: normal | bounded | normal, share of reduced form |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3(2) ODDS | Newey-West, 4 lags (the article's choice) | 0.0070 | 0.0025 | 43% | 0.0092 | 0.0039 | 57% |
| 3(2) ODDS | Newey-West, 4 lags within the route | 0.0073 | 0.0028 | 45% | 0.0094 | 0.0040 | 58% |
| 3(2) ODDS | Newey-West, 13 lags within the route | 0 | 0 | 0 | 0.0072 | 0.0022 | 44% |
| 3(2) ODDS | Clustered by route | 0 | 0 | 0 | 0 | 0 | 0 |
| 3(2) ODDS | Clustered by undirected city pair | 0 | 0 | 0 | 0 | 0 | 0 |
| 3(2) ODDS | Clustered by route and month | 0 | 0 | 0 | 0 | 0 | 0 |
| 3(2) ODDS | Driscoll-Kraay, 4 lags | 0 | 0 | 0 | 0.0073 | 0.0022 | 45% |
| 3(4) MINS | Newey-West, 4 lags (the article's choice) | 0.0197 | 0.0118 | 74% | 0.0103 | 0.0050 | 38% |
| 3(4) MINS | Newey-West, 4 lags within the route | 0.0199 | 0.0120 | 74% | 0.0104 | 0.0051 | 39% |
| 3(4) MINS | Newey-West, 13 lags within the route | 0.0168 | 0.0079 | 63% | 0.0071 | 0.0022 | 27% |
| 3(4) MINS | Clustered by route | 0 | 0 | 0 | 0 | 0 | 0 |
| 3(4) MINS | Clustered by undirected city pair | 0 | 0 | 0 | 0 | 0 | 0 |
| 3(4) MINS | Clustered by route and month | 0 | 0 | 0 | 0 | 0 | 0 |
| 3(4) MINS | Driscoll-Kraay, 4 lags | 0.0149 | 0.0059 | 56% | 0.0112 | 0.0056 | 42% |

<!-- /table:exclusion_thresholds -->

Under the article's errors the odds column needs a $`\delta`$ of 0.0070 for
`rthhi` and 0.0092 for `maxcthhi` in the normal version, and 0.0025 and 0.0039 in
the bounded one. In minutes the thresholds are 0.0197 and 0.0103, and 0.0118 and
0.0050. Clustered by route, by city pair or by route and month, all four are 0.

In the article's setting, the normal threshold of `maxcthhi` in the odds column is
a direct effect of about 0.053 in the log-odds when the concentration of the third
band of neighbours rises by 0.1. In minutes it is about 0.79 of a minute when that
of the first band rises by 0.1. The instruments themselves predict little of what
is left of delay: the fitted reduced form has a standard deviation of 0.036 of the
outcome's in the odds column and 0.046 in minutes. A direct effect that is small
in absolute terms is therefore a large share of it, between 38% and 74% at the
four normal thresholds. At the four bounded ones it is between 11% and 42%
(`share_of_reduced_form`).

Nothing computed here argues for or against a violation of that size. That would
take a measure of how delay travels between neighbouring pairs. The reader must
judge.

<!-- table:exclusion_intervals -->

| Column | Inference choice | delta | `rthhi`: normal | bounded | `maxcthhi`: normal | bounded |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 3(2) ODDS | Newey-West, 4 lags (the article's choice) | 0 | 0.12 to 1.69 | 0.12 to 1.69 | -2.51 to -0.46 | -2.51 to -0.46 |
| 3(2) ODDS | Newey-West, 4 lags (the article's choice) | 0.0025 | 0.10 to 1.70 | 0.00 to 1.80 | -2.55 to -0.42 | -2.80 to -0.17 |
| 3(2) ODDS | Newey-West, 4 lags (the article's choice) | 0.005 | 0.06 to 1.75 | -0.12 to 1.92 | -2.66 to -0.31 | -3.10 to 0.13 |
| 3(2) ODDS | Newey-West, 4 lags (the article's choice) | 0.01 | -0.11 to 1.92 | -0.36 to 2.16 | -3.03 to 0.07 | -3.69 to 0.73 |
| 3(2) ODDS | Newey-West, 4 lags (the article's choice) | 0.02 | -0.61 to 2.41 | -0.83 to 2.64 | -4.03 to 1.06 | -4.88 to 1.92 |
| 3(2) ODDS | Newey-West, 4 lags (the article's choice) | 0.03 | -1.18 to 2.99 | -1.31 to 3.11 | -5.13 to 2.16 | -6.07 to 3.10 |
| 3(2) ODDS | Newey-West, 4 lags (the article's choice) | 0.05 | -2.42 to 4.22 | -2.26 to 4.07 | -7.40 to 4.43 | -8.45 to 5.48 |
| 3(2) ODDS | Newey-West, 4 lags (the article's choice) | 0.1 | -5.60 to 7.40 | -4.64 to 6.45 | -13.18 to 10.21 | -14.39 to 11.43 |
| 3(2) ODDS | Clustered by route | 0 | -0.28 to 1.91 | -0.28 to 1.91 | -2.99 to 0.09 | -2.99 to 0.09 |
| 3(2) ODDS | Clustered by route | 0.0025 | -0.30 to 1.93 | -0.42 to 2.05 | -3.03 to 0.12 | -3.32 to 0.42 |
| 3(2) ODDS | Clustered by route | 0.005 | -0.34 to 1.97 | -0.56 to 2.18 | -3.12 to 0.22 | -3.65 to 0.74 |
| 3(2) ODDS | Clustered by route | 0.01 | -0.48 to 2.11 | -0.83 to 2.46 | -3.45 to 0.55 | -4.30 to 1.40 |
| 3(2) ODDS | Clustered by route | 0.02 | -0.95 to 2.58 | -1.37 to 3.00 | -4.44 to 1.53 | -5.61 to 2.71 |
| 3(2) ODDS | Clustered by route | 0.03 | -1.53 to 3.16 | -1.92 to 3.54 | -5.58 to 2.68 | -6.92 to 4.02 |
| 3(2) ODDS | Clustered by route | 0.05 | -2.80 to 4.43 | -3.00 to 4.63 | -8.02 to 5.12 | -9.54 to 6.64 |
| 3(2) ODDS | Clustered by route | 0.1 | -6.16 to 7.79 | -5.72 to 7.35 | -14.32 to 11.41 | -16.08 to 13.18 |
| 3(4) MINS | Newey-West, 4 lags (the article's choice) | 0 | 10.30 to 39.20 | 10.30 to 39.20 | -27.73 to -4.30 | -27.73 to -4.30 |
| 3(4) MINS | Newey-West, 4 lags (the article's choice) | 0.0025 | 10.08 to 39.43 | 8.13 to 41.38 | -28.03 to -4.00 | -29.89 to -2.14 |
| 3(4) MINS | Newey-West, 4 lags (the article's choice) | 0.005 | 9.43 to 40.07 | 5.95 to 43.56 | -28.88 to -3.14 | -32.04 to 0.02 |
| 3(4) MINS | Newey-West, 4 lags (the article's choice) | 0.01 | 7.08 to 42.43 | 1.60 to 47.91 | -31.84 to -0.18 | -36.35 to 4.33 |
| 3(4) MINS | Newey-West, 4 lags (the article's choice) | 0.02 | -0.21 to 49.72 | -7.10 to 56.61 | -40.32 to 8.29 | -44.98 to 12.95 |
| 3(4) MINS | Newey-West, 4 lags (the article's choice) | 0.03 | -9.03 to 58.53 | -15.81 to 65.31 | -50.04 to 18.01 | -53.60 to 21.58 |
| 3(4) MINS | Newey-West, 4 lags (the article's choice) | 0.05 | -28.15 to 77.65 | -33.21 to 82.72 | -70.53 to 38.50 | -70.85 to 38.83 |
| 3(4) MINS | Newey-West, 4 lags (the article's choice) | 0.1 | -78.04 to 127.55 | -76.73 to 126.24 | -123.13 to 91.11 | -113.98 to 81.95 |
| 3(4) MINS | Clustered by route | 0 | -3.01 to 52.69 | -3.01 to 52.69 | -36.66 to 4.38 | -36.66 to 4.38 |
| 3(4) MINS | Clustered by route | 0.0025 | -3.13 to 52.81 | -5.20 to 54.89 | -36.83 to 4.55 | -38.79 to 6.51 |
| 3(4) MINS | Clustered by route | 0.005 | -3.48 to 53.16 | -7.39 to 57.08 | -37.33 to 5.05 | -40.92 to 8.63 |
| 3(4) MINS | Clustered by route | 0.01 | -4.83 to 54.52 | -11.78 to 61.46 | -39.23 to 6.94 | -45.18 to 12.89 |
| 3(4) MINS | Clustered by route | 0.02 | -9.73 to 59.42 | -20.54 to 70.22 | -45.61 to 13.32 | -53.69 to 21.41 |
| 3(4) MINS | Clustered by route | 0.03 | -16.63 to 66.32 | -29.30 to 78.99 | -53.91 to 21.63 | -62.21 to 29.92 |
| 3(4) MINS | Clustered by route | 0.05 | -33.46 to 83.15 | -46.83 to 96.52 | -72.84 to 40.55 | -79.24 to 46.95 |
| 3(4) MINS | Clustered by route | 0.1 | -81.32 to 131.01 | -90.66 to 140.34 | -123.82 to 91.54 | -121.81 to 89.52 |

<!-- /table:exclusion_intervals -->

The bounded interval keeps the weight and the standard error of the ordinary
estimate. Re-estimating both at the threshold moves the end of the interval that
should sit at zero by at most 0.010 in the odds column and 1.72 minutes in the
other (`reestimated_end`).

## 9. Every combination of the choices

**[Extension]** The article makes one choice at each step, explains it, and
changes the estimator in Tables 5 and 6. Sections 1 to 5 change the other choices
one at a time. This section crosses them, in the form that Simonsohn, Simmons and
Nelson (2020) call a specification curve. The list was written down before the
grid was run, although sections 1 to 5 had already shown part of it:

- the outcome: the odds or the minutes of delay;
- the estimator: 2SGMM (Table 3), LIML (Table 5) or least squares (Table 6);
- the errors: the seven choices of section 1;
- the sample: the article's, without the crisis months, or without both
  directions of Boa Vista to Manaus;
- the low-cost terms: both or neither;
- the control `maxprdel`: with or without.

That is 504 specifications, 252 for each outcome, and all were estimated. They are
not 504 pieces of evidence. They share one panel, and LIML and least squares have
one coefficient for the seven choices of errors, so the grid holds 216 separate
point estimates. Least squares is in the list because the article estimates it,
to show what happens when concentration is not instrumented.

![Route concentration under 504 specifications](../../reports/replication/figures/specification_curve_rthhi.svg)

*Figure E.1. **[Extension]** The coefficient of route concentration in every
specification, sorted, with its 95% interval; the choices behind each one are
below it. The two outcomes have different units and are sorted apart.*

![City concentration under 504 specifications](../../reports/replication/figures/specification_curve_maxcthhi.svg)

*Figure E.2. **[Extension]** The same for the concentration of the endpoint
cities.*

<!-- table:curve_counts -->

| Specifications | number | `rthhi`: article's sign | article's sign, inside 5% | other sign, inside 5% | `maxcthhi`: article's sign | article's sign, inside 5% | other sign, inside 5% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 504 | 420 | 211 | 63 | 476 | 268 | 0 |
| Odds of delay | 252 | 168 | 43 | 63 | 224 | 144 | 0 |
| Minutes of delay | 252 | 252 | 168 | 0 | 252 | 124 | 0 |
| 2SGMM (Table 3) | 168 | 168 | 65 | 0 | 168 | 118 | 0 |
| LIML (Table 5) | 168 | 168 | 68 | 0 | 168 | 114 | 0 |
| Least squares (Table 6) | 168 | 84 | 78 | 63 | 140 | 36 | 0 |
| Newey-West, 4 lags (the article's choice) | 72 | 60 | 54 | 11 | 68 | 60 | 0 |
| Newey-West, 4 lags within the route | 72 | 60 | 57 | 11 | 68 | 60 | 0 |
| Newey-West, 13 lags within the route | 72 | 60 | 36 | 10 | 68 | 56 | 0 |
| Clustered by route | 72 | 60 | 12 | 8 | 68 | 18 | 0 |
| Clustered by undirected city pair | 72 | 60 | 10 | 4 | 68 | 12 | 0 |
| Clustered by route and month | 72 | 60 | 10 | 8 | 68 | 16 | 0 |
| Driscoll-Kraay, 4 lags | 72 | 60 | 32 | 11 | 68 | 46 | 0 |
| The article's sample | 168 | 140 | 79 | 23 | 140 | 60 | 0 |
| Without the crisis months | 168 | 140 | 58 | 27 | 168 | 100 | 0 |
| Without Boa Vista-Manaus | 168 | 140 | 74 | 13 | 168 | 108 | 0 |
| With the low-cost terms | 252 | 210 | 93 | 37 | 238 | 138 | 0 |
| Without the low-cost terms | 252 | 210 | 118 | 26 | 238 | 130 | 0 |
| With `maxprdel` | 252 | 210 | 111 | 36 | 238 | 134 | 0 |
| Without `maxprdel` | 252 | 210 | 100 | 27 | 238 | 134 | 0 |

<!-- /table:curve_counts -->

**The sign.** The 336 instrumented specifications all give the article's sign to
both coefficients. Least squares does not. It gives `rthhi` the other sign in all
84 specifications for the odds, 63 of them inside 5%, the reversal the article
reports. For `maxcthhi` the reversal is narrower: 28 specifications, all for the
odds in the article's sample, none inside 5%. Without the crisis months or without
Boa Vista to Manaus, least squares gives `maxcthhi` the article's sign.

**The level.** The share of specifications with the article's sign inside 5%
varies more across the seven choices of errors than across the values of any other
choice, for both coefficients. The next table counts the specifications with the
article's sign inside 5%, estimator by estimator, with the range of the
first-stage F beside them.

<!-- table:curve_by_estimator -->

| Inference choice | `rthhi`: 2SGMM, of 24 | LIML, of 24 | least squares, of 24 | `maxcthhi`: 2SGMM, of 24 | LIML, of 24 | least squares, of 24 | Weak KP F, odds | Weak KP F, minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Newey-West, 4 lags (the article's choice) | 20 | 22 | 12 | 24 | 24 | 12 | 31.1 to 36.3 | 10.4 to 14.2 |
| Newey-West, 4 lags within the route | 22 | 23 | 12 | 24 | 24 | 12 | 31.8 to 37.1 | 10.6 to 14.5 |
| Newey-West, 13 lags within the route | 11 | 13 | 12 | 24 | 24 | 8 | 17.9 to 20.6 | 5.5 to 7.5 |
| Clustered by route | 2 | 0 | 10 | 8 | 8 | 2 | 8.7 to 10.2 | 1.8 to 2.6 |
| Clustered by undirected city pair | 0 | 0 | 10 | 6 | 6 | 0 | 4.5 to 5.3 | 0.9 to 1.3 |
| Clustered by route and month | 0 | 0 | 10 | 8 | 8 | 0 | 6.9 to 7.8 | 1.6 to 2.4 |
| Driscoll-Kraay, 4 lags | 10 | 10 | 12 | 24 | 20 | 2 | 11.1 to 13.9 | 6.1 to 10.4 |

<!-- /table:curve_by_estimator -->

- `rthhi`, instrumented, is inside 5% in 42 of 48 specifications under the
  article's errors. It is in 2 of 48 clustered by route and in none clustered by
  city pair or by route and month. For the odds, the article's main outcome, it is
  in none of the 24 under Driscoll-Kraay errors either.
- `maxcthhi`, instrumented, is inside 5% in all 48 under the article's errors, in
  16 clustered by route, 12 by city pair and 16 by route and month. Those 44 are
  all for the odds, and all without the crisis months or without Boa Vista to
  Manaus. In the article's own sample no clustered specification is inside 5%.

**The low-cost terms.** Half of the grid carries them. The article expects no sign
for either, so the table counts both.

<!-- table:curve_low_cost -->

| Specifications | number | `lcc`: negative | negative, inside 5% | positive, inside 5% | `maxalccfu`: negative | negative, inside 5% | positive, inside 5% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 252 | 163 | 76 | 2 | 210 | 60 | 0 |
| Odds of delay | 126 | 93 | 34 | 0 | 126 | 60 | 0 |
| Minutes of delay | 126 | 70 | 42 | 2 | 84 | 0 | 0 |
| 2SGMM (Table 3) | 84 | 44 | 0 | 2 | 70 | 32 | 0 |
| LIML (Table 5) | 84 | 35 | 0 | 0 | 70 | 28 | 0 |
| Least squares (Table 6) | 84 | 84 | 76 | 0 | 70 | 0 | 0 |
| Newey-West, 4 lags (the article's choice) | 36 | 23 | 12 | 1 | 30 | 8 | 0 |
| Newey-West, 4 lags within the route | 36 | 23 | 12 | 1 | 30 | 8 | 0 |
| Newey-West, 13 lags within the route | 36 | 23 | 12 | 0 | 30 | 8 | 0 |
| Clustered by route | 36 | 24 | 10 | 0 | 30 | 8 | 0 |
| Clustered by undirected city pair | 36 | 24 | 8 | 0 | 30 | 10 | 0 |
| Clustered by route and month | 36 | 23 | 10 | 0 | 30 | 8 | 0 |
| Driscoll-Kraay, 4 lags | 36 | 23 | 12 | 0 | 30 | 10 | 0 |
| The article's sample | 84 | 49 | 26 | 0 | 84 | 28 | 0 |
| Without the crisis months | 84 | 84 | 28 | 0 | 84 | 28 | 0 |
| Without Boa Vista-Manaus | 84 | 30 | 22 | 2 | 42 | 4 | 0 |
| With the low-cost terms | 252 | 163 | 76 | 2 | 210 | 60 | 0 |
| With `maxprdel` | 126 | 77 | 38 | 0 | 105 | 30 | 0 |
| Without `maxprdel` | 126 | 86 | 38 | 2 | 105 | 30 | 0 |

<!-- /table:curve_low_cost -->

Instrumented, `lcc` is inside 5% in 2 of 168 specifications, both positive and in
minutes. By least squares it is negative inside 5% in 76 of 84. The endpoint term
`maxalccfu` is inside 5% in 60, all negative, instrumented and for the odds, and 56
of them carry the Boa Vista to Manaus rows. Without those rows 4 of 84 are. This
is section 5 again, in every combination.

The curve describes; it does not test. The paper proposes a permutation test of
the whole curve, and it was not run: with instrumented regressors, routes in both
directions and serial correlation, this repository has no unit it could defend as
exchangeable.

## Scope and next steps

This appendix changes the inference, relaxes the exclusion of the instruments,
crosses the article's three estimators, and drops rows or controls. It does not
change the instruments or the definition of any variable. The
next step for potential competition is the reconstruction panel, which starts in
2000, two years before the article's.

## Where to check

- `reports/replication/robustness.json`: `inference` (every 2SGMM column of
  Tables 3, 4 and 7 under each choice), `level_tally`, `two_directions`,
  `bandwidth_grid`, `potential_competition`, `checks` and `nested_samples`;
  `reports/replication/robustness.md` renders all of it, column (6) of Table 3
  and bandwidths from 0 to 24 included.
- `reports/replication/exclusion.json`: section 8, with both intervals over the
  grid of $`\delta`$ under each of the seven choices.
- `reports/replication/specification_curve.json`: section 9, every specification
  with its coefficients, errors and first-stage F, and the counts (`tally`).
- `just robustness` writes all of these, the two figures and the tables of this
  page, in about two minutes.
- `src/airline_delays/estimation/robustness.py`: the estimators, with the
  finite-sample factors and the analyst's choices in the docstrings.
- `src/airline_delays/estimation/exclusion.py` and
  `src/airline_delays/estimation/specification_curve.py`: the choices of sections
  8 and 9, stated in the docstrings.
- `tests/test_estimation_exclusion_and_curve.py`: the ordinary interval at
  $`\delta = 0`$, coverage on simulated panels with a known direct effect, the
  curve against Tables 3, 5 and 6, and the numbers of sections 8 and 9.
- `tests/test_estimation_robustness.py`: the first row of the tables against
  `reports/replication/results.json`, each covariance on a small synthetic
  panel, the Anderson-Rubin test against an independent regression and against
  its known size, and the numbers of this page against the JSON.
- [`bibliography.md`](bibliography.md): the works cited.
