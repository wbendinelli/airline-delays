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
