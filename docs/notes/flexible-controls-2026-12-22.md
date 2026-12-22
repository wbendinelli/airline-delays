# The two concentration terms with the controls entered flexibly

**[Extension]** This note is about a choice that the article, Bendinelli,
Bettini & Oliveira (2016, *Transportation Research Part A* 85, 39-52, doi
10.1016/j.tra.2016.01.001), did not make. The reader gets the protocol of a
pilot, fixed before any of its estimates existed, and then what each step of it
gave.

## What is asked

The article estimates the odds of delay on two endogenous concentration
measures, that of the route (`rthhi`) and that of the more concentrated endpoint
city (`maxcthhi`). It uses instrumental variables, route fixed effects and
seasonality controls, and its other control variables enter the equation
linearly. It reports a positive coefficient for the route and a negative one for
the endpoint city.

The question is narrow. The sample, the two endogenous regressors, the excluded
instruments, the fixed effects and the second step stay as they are. What do the
two coefficients look like when the control variables enter through an unknown
function, learned from the data, and not through a line?

## Design

1. **Columns.** The baseline is Table 3, column (2), the odds of delay with the
   two low-cost dummies. Columns (4) and (6), the minutes of delay and the
   minutes beyond 15, are run beside it. These are the headline columns of
   `src/airline_delays/estimation/robustness.py`, the ones Appendix E treats as
   its reference. The gates are read on column (2).
2. **Fixed effects.** The route, month and region-by-month dummies are projected
   out of every variable first, on the whole estimation sample, by the function
   that Appendix E uses (`partial_block`). Every step after that sees only the
   transformed variables.
3. **Residuals.** The transformed outcome, each endogenous regressor and each
   excluded instrument are predicted, one at a time, from the nine transformed
   controls. Each prediction is made out of fold and subtracted.
4. **Second step.** The two-step GMM of Appendix E (`two_step_gmm`), the
   article's 2SGMM, runs on the residuals, with two regressors and the excluded
   instruments. The parameter count of the finite-sample factor is that of the
   linear column, so standard errors and first-stage statistics are on one scale.
5. **Folds.** Five folds, drawn by route: all months of a route are in one fold.
   The draw is repeated 20 times with the seeds 2016001 to 2016020.
6. **Over the repetitions.** The coefficient is the median over the 20 draws. The
   standard error is the square root of the median, over the draws, of the
   squared standard error plus the squared distance to the median coefficient. The
   interval is the coefficient plus and minus 1.96 of these standard errors. The
   first-stage F is the median over the draws.
7. **Inference.** Newey-West with 4 lags, the article's choice, and clustered by
   route beside it, each with its own efficient weight, as in Appendix E.
8. **Switch-off check.** With least squares as the learner and a single fold that
   is both fitted and predicted, the procedure must return the linear column of
   the repository. Least squares over the same 20 draws of five folds is shown
   too. It separates what the folds change from what the flexible function changes.

## Learners and their settings

| Learner | Settings |
|---|---|
| Gradient-boosted trees | scikit-learn `HistGradientBoostingRegressor`: 100 iterations, learning rate 0.1, at most 15 leaves, at least 50 rows per leaf, no early stopping |
| Random forest | scikit-learn `RandomForestRegressor`: 50 trees, at least 20 rows per leaf, 3 of the 9 controls tried at each split, each tree on half of the rows |

Every setting not named is the library's default. The random state of a fit is
the seed of its draw. The settings were chosen on running time alone, measured on
targets of pure noise. Nothing is tuned on the outcome, on the endogenous
regressors or on the instruments.

## Gates (fixed before any estimate)

**Gate 0, simulated panels.** The sample of column (2) is kept: its routes,
months, controls and instruments. The endogenous regressors and the outcome are
generated 500 times.

- The coefficients are known: those of the linear re-estimate of column (2),
  which the repository already publishes. They have opposite signs.
- Each endogenous regressor is its linear first stage, plus a nonlinear function
  of the transformed controls, plus an error. The outcome is the two
  coefficients times the regressors, plus the linear part of the controls, plus a
  nonlinear function of them, plus an error. The nonlinear functions are bounded
  products and squares of the hyperbolic tangent of standardised controls. Each
  has the standard deviation of the linear part it is added to. One term is
  common to all of them.
- The errors are the residuals of the linear equations, multiplied by one random
  sign per route and per repetition. This keeps the dependence between the
  outcome and the regressors and the dependence over the months of a route.
- The instruments' coefficients carry one common factor. It is set so that, with
  the nonlinear functions switched off, the median linear first-stage F,
  clustered by route, equals the one of the real panel.
- Each repetition uses one of the 20 draws of folds, in turn, and not all 20.

The gate passes when, for **each** learner and **each** coefficient, the median
estimate has the true sign, at least 90% of the repetitions have it, and the 95%
interval clustered by route covers the true value in 90% to 98% of the
repetitions. The interval clustered by route is the one read, because the
generated errors are dependent over all the months of a route. The coverage of
the Newey-West interval is reported beside it and does not enter the gate.

A second set of panels, reported and not part of the gate, puts the nonlinear
functions on the controls in levels, before the fixed effects are taken out. The
procedure is then only an approximation. It is run with the boosted trees.

**Gate 1, first-stage strength.** The Kleibergen-Paap F of the residualised
problem, clustered by route, median over the 20 draws, must not be below the
linear one in column (2), for **each** learner. The linear value is the 9.21 of
`reports/summary.json`, column (2) clustered by route. The outcome does not enter
this gate. If the F of either learner is below, the pilot stops and the
coefficients are not estimated.

## What would count against

- Against the procedure: a coverage outside the band, or a sign that is not
  recovered, on panels where the answer is known.
- Against its use here: a first stage weaker than the linear one. Flexible
  controls would then cost identification.
- Against reading anything into the result: two learners that differ by more
  than the standard error clustered by route.

A coefficient that differs from the article's counts against neither. It is what
this choice gives.

## Limits known in advance

- A learner of the controls does not repair a weak instrument. With a first-stage
  F near 9 by route, a modest change is what to expect.
- The function is learned on controls from which the fixed effects were taken
  out. A nonlinear function of a control in levels is not, after that
  transformation, a function of the transformed control alone.
- The fixed effects are taken out on the whole sample, so the month effects of a
  held-out route were computed with that route in.
- The two directions of a city pair can be in different folds. They are alike in
  the same month (Appendix E, section 1), so the held-out fold is not fully new.
- The exclusion of the instruments is assumed, as in the article.

*The sections above are the protocol, committed before the code. The sections
below were written after the run. Their tables are written by
`airline-delays flexible-controls` from
`reports/replication/flexible_controls.json`.*

## The procedure switched off

With least squares as the learner and one fold, the procedure returns the linear
column of the repository: coefficient, standard error and first-stage F, in the
three columns and under both inference choices.

<!-- table:switch_off -->

| Column | Inference choice | Quantity | Linear column | Procedure switched off |
| --- | --- | --- | ---: | ---: |
| 3(2) | Newey-West, 4 lags | `rthhi`, coefficient | 0.902762 | 0.902762 |
| 3(2) | Newey-West, 4 lags | `rthhi`, standard error | 0.399306 | 0.399306 |
| 3(2) | Newey-West, 4 lags | `maxcthhi`, coefficient | -1.483859 | -1.483859 |
| 3(2) | Newey-West, 4 lags | `maxcthhi`, standard error | 0.521172 | 0.521172 |
| 3(2) | Newey-West, 4 lags | Weak KP F | 32.236442 | 32.236442 |
| 3(2) | Clustered by route | `rthhi`, coefficient | 0.814608 | 0.814608 |
| 3(2) | Clustered by route | `rthhi`, standard error | 0.560199 | 0.560199 |
| 3(2) | Clustered by route | `maxcthhi`, coefficient | -1.451776 | -1.451776 |
| 3(2) | Clustered by route | `maxcthhi`, standard error | 0.786842 | 0.786842 |
| 3(2) | Clustered by route | Weak KP F | 9.211450 | 9.211450 |
| 3(4) | Newey-West, 4 lags | `rthhi`, coefficient | 24.754112 | 24.754112 |
| 3(4) | Newey-West, 4 lags | `rthhi`, standard error | 7.372624 | 7.372624 |
| 3(4) | Newey-West, 4 lags | `maxcthhi`, coefficient | -16.012576 | -16.012576 |
| 3(4) | Newey-West, 4 lags | `maxcthhi`, standard error | 5.977947 | 5.977947 |
| 3(4) | Newey-West, 4 lags | Weak KP F | 12.135708 | 12.135708 |
| 3(4) | Clustered by route | `rthhi`, coefficient | 24.842439 | 24.842439 |
| 3(4) | Clustered by route | `rthhi`, standard error | 14.210719 | 14.210719 |
| 3(4) | Clustered by route | `maxcthhi`, coefficient | -16.143106 | -16.143106 |
| 3(4) | Clustered by route | `maxcthhi`, standard error | 10.469807 | 10.469807 |
| 3(4) | Clustered by route | Weak KP F | 2.171587 | 2.171587 |
| 3(6) | Newey-West, 4 lags | `rthhi`, coefficient | 25.716686 | 25.716686 |
| 3(6) | Newey-West, 4 lags | `rthhi`, standard error | 7.493736 | 7.493736 |
| 3(6) | Newey-West, 4 lags | `maxcthhi`, coefficient | -17.392152 | -17.392152 |
| 3(6) | Newey-West, 4 lags | `maxcthhi`, standard error | 6.045839 | 6.045839 |
| 3(6) | Newey-West, 4 lags | Weak KP F | 12.135708 | 12.135708 |
| 3(6) | Clustered by route | `rthhi`, coefficient | 25.758701 | 25.758701 |
| 3(6) | Clustered by route | `rthhi`, standard error | 14.649002 | 14.649002 |
| 3(6) | Clustered by route | `maxcthhi`, coefficient | -17.546822 | -17.546822 |
| 3(6) | Clustered by route | `maxcthhi`, standard error | 10.752942 | 10.752942 |
| 3(6) | Clustered by route | Weak KP F | 2.171587 | 2.171587 |

<!-- /table:switch_off -->

## Gate 0

**Passed.** On 500 panels whose coefficients are known, each learner recovers both
signs in more than 90% of the repetitions, and the interval clustered by route
covers the true value inside the band of 90% to 98%.

<!-- table:gate_zero -->

| Controls | Term | True value | Median estimate | Spread (sd) | Median standard error | Right sign | Coverage, by route | Coverage, Newey-West | Weak KP F |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Linear controls | `rthhi` | 0.903 | 1.220 | 0.707 | 0.766 | 97.8% | 97.6% | 89.4% | 8.1 |
| Linear controls | `maxcthhi` | -1.484 | -0.636 | 1.035 | 1.094 | 73.2% | 88.0% | 69.6% | 8.1 |
| Boosted trees, five folds | `rthhi` | 0.903 | 0.802 | 0.635 | 0.655 | 91.6% | 96.4% | 84.6% | 7.3 |
| Boosted trees, five folds | `maxcthhi` | -1.484 | -1.311 | 0.898 | 0.889 | 93.8% | 95.4% | 84.0% | 7.3 |
| Random forest, five folds | `rthhi` | 0.903 | 0.844 | 0.639 | 0.671 | 93.6% | 97.4% | 86.6% | 7.3 |
| Random forest, five folds | `maxcthhi` | -1.484 | -1.219 | 0.896 | 0.943 | 91.2% | 94.8% | 83.4% | 7.3 |

<!-- /table:gate_zero -->

Three readings of the table. The narrowest margin is that of the forest on
`maxcthhi`, with the right sign in 91.2% of the repetitions. The median estimates
of both learners are nearer to zero than the true values, by less than a third of
the standard error clustered by route. And on the same panels the linear controls,
which are wrong there by construction, have the higher F: 8.1 against 7.3.

The second set of panels is outside the gate. It puts the nonlinear functions on the
controls in levels, before the fixed effects are taken out.

<!-- table:gate_zero_levels -->

| Controls | Term | True value | Median estimate | Spread (sd) | Median standard error | Right sign | Coverage, by route | Coverage, Newey-West | Weak KP F |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Linear controls | `rthhi` | 0.903 | 2.968 | 0.758 | 0.820 | 100.0% | 16.8% | 0.2% | 11.0 |
| Linear controls | `maxcthhi` | -1.484 | -0.368 | 1.186 | 1.389 | 62.0% | 89.8% | 78.6% | 11.0 |
| Boosted trees, five folds | `rthhi` | 0.903 | 2.602 | 0.751 | 0.831 | 100.0% | 45.0% | 1.4% | 8.6 |
| Boosted trees, five folds | `maxcthhi` | -1.484 | -0.769 | 1.073 | 1.269 | 76.6% | 94.4% | 82.0% | 8.6 |

<!-- /table:gate_zero_levels -->

Here the procedure does not do its work. The interval of the boosted trees covers
the true `rthhi` in 45.0% of the repetitions. The fixed effects are taken out
first, and a function of a control in levels cannot then be learned from the
transformed control. The size of the effect is a choice of the simulation: each
nonlinear function is as large as the linear part beside it.

## Gate 1

**Not passed.** In column (2), clustered by route, the F of the linear controls is
9.21. It is 6.58 with the boosted trees and 7.33 with the forest. Both are below, and
in both the largest value over the 20 draws of folds is below too.

<!-- table:gate_one -->

| Column | Controls | Weak KP F, by route | over the draws | Weak KP F, Newey-West | over the draws |
| --- | --- | ---: | ---: | ---: | ---: |
| 3(2) ODDS | Linear controls | 9.21 | -- | 32.24 | -- |
| 3(2) ODDS | Least squares, five folds | 9.07 | 6.70 to 9.32 | 31.36 | 24.83 to 31.98 |
| 3(2) ODDS | Boosted trees, five folds | 6.58 | 5.29 to 7.18 | 24.04 | 20.36 to 27.34 |
| 3(2) ODDS | Random forest, five folds | 7.33 | 6.49 to 8.29 | 27.56 | 24.96 to 30.69 |
| 3(4) MINS | Linear controls | 2.17 | -- | 12.14 | -- |
| 3(4) MINS | Least squares, five folds | 2.04 | 1.28 to 2.33 | 11.58 | 8.01 to 13.09 |
| 3(4) MINS | Boosted trees, five folds | 1.89 | 1.41 to 2.65 | 9.33 | 7.22 to 13.60 |
| 3(4) MINS | Random forest, five folds | 2.40 | 1.91 to 2.93 | 12.50 | 10.23 to 15.43 |
| 3(6) MINS > 15 | Linear controls | 2.17 | -- | 12.14 | -- |
| 3(6) MINS > 15 | Least squares, five folds | 2.04 | 1.28 to 2.33 | 11.58 | 8.01 to 13.09 |
| 3(6) MINS > 15 | Boosted trees, five folds | 1.89 | 1.41 to 2.65 | 9.33 | 7.22 to 13.60 |
| 3(6) MINS > 15 | Random forest, five folds | 2.40 | 1.91 to 2.93 | 12.50 | 10.23 to 15.43 |

<!-- /table:gate_one -->

Columns (4) and (6) have the same rows, regressors and instruments, so their first
stage is the same. The gate is not read there. Their F is near 2 with linear controls
and with either learner.

Least squares over the same five folds gives 9.07. The folds alone therefore cost
little, and most of the fall comes with the flexible function.

## Results

The pilot stops here, as the protocol says. With the control variables entered
through a learned function, the instruments of column (2) separate the two
concentration measures less well than with the controls entered linearly: the
first-stage F clustered by route goes from 9.21 to 6.58 or 7.33, by learner. The two
coefficients were not estimated with flexible controls, on any column. The article's
estimates stand as they are reported in
[chapter 7](../study/07-results-and-replication.md), and this pilot adds no evidence
for or against them.

<!-- table:estimates -->

No estimate was made: the protocol asks for both gates to pass first.

<!-- /table:estimates -->

## Departures from the protocol

- **A short run came first.** The code was tried once with 20 repetitions of gate 0.
  That run also printed gate 1, with the values above. No setting, seed, threshold or
  function was changed after it.
- **The running time went over.** The budget was 30 minutes. The run took 34, on a
  ten-core laptop that other jobs were using at the same time (a stopwatch figure, not
  in the JSON). The learners were not made lighter, because gate 1 had been seen.

Four points that the plan of the pilot left open were settled in the protocol, before
any run: the share of right signs that gate 0 asks for (90%), the interval it reads
(clustered by route), one draw of folds per simulated panel and not 20, and that both
learners have to pass each gate.

## What this cannot show

- Nothing about the two coefficients under flexible controls. They were not estimated.
- Nothing about whether the linear controls of the article are the right ones. A lower
  F says that less of the instruments' variation is left once the controls are
  flexible, or that the learners add noise. It does not say which of the two.
- The F of gate 1 also falls on simulated panels where the procedure recovers the
  coefficients (gate 0, last column). The gate is a rule for stopping, chosen in
  advance. It is not a test of the procedure.
- The errors of gate 0 are independent across routes. In the panel the two directions
  of a city pair move together (Appendix E, section 1), so the coverage there says
  nothing about that dependence.

## Draft for Appendix E

*A proposal, in the manner of that appendix. It is not part of the study.*

> **The controls entered flexibly: a first stage, and no estimate**
>
> **[Extension]** The article enters its control variables linearly, beside the
> route fixed effects and the seasonality controls. Its column (2), re-estimated here,
> gives 0.903 [0.399] for `rthhi` and -1.484 [0.521] for `maxcthhi`, with the
> article's Newey-West errors. A question that the article did not ask is what
> the coefficients would be if the controls entered through a function learned from
> the data. The outcome, the two regressors and the instruments would each be
> predicted from the controls, out of fold, and the article's 2SGMM would run on what
> is left. A protocol fixed in advance asked first that the first stage be no weaker
> than the linear one. It is weaker. Clustered by route, the Weak KP F of column (2)
> is 9.21 with linear controls, 6.58 with boosted trees and 7.33 with a random
> forest. The coefficients were therefore not estimated. A learner of the controls
> does not add strength to the instruments, and here it leaves them with less. The
> protocol, the simulated panels and the settings are in
> `docs/notes/flexible-controls-2026-12-22.md`.

## Where to check

- `reports/replication/flexible_controls.json`: `switch_off`, `gate_0`,
  `gate_0_levels`, `gate_1`, and `meta` for the seeds and the settings.
- `src/airline_delays/estimation/flexible_controls.py`, the estimator and the
  simulated panels; `tests/test_flexible_controls.py`, the switch-off check.
