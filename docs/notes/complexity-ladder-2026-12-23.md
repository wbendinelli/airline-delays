# A ladder of model complexity for the flight predictor

**[Extension]** A pilot on the flight-level predictor, not on the article. It reads nothing of
the article's estimates. This page is a protocol. It is committed before the code that runs it
and before any fit. Results are added under the heading "Results", and nothing above that
heading changes once the first fit on the modelling table has started.

Date of the protocol: 2026-12-23.

## What is asked

The predictor goes from a simple rule, the route's late share of the month before, straight to
boosted trees. Between the two, two things change at once: the model reads 46 or 49 columns
instead of one, and it stops being linear. This pilot puts the missing steps between them and
reads how much of the distance each one covers.

**There is no gate.** Nothing passes or fails, and no learner is chosen. The pilot describes a
ladder. The result is reported whichever way it falls, also if the linear model ties with the
boosted trees or passes them in a cell, or if one tree does worse than the linear model.

## What every step shares

- **Table.** The modelling table of the stored run at commit `22abdfd`, 10,177,300 rows,
  `table_sha256`
  `270bb0bb2bff30f81f6011b61b57588b7d2a5d8bb5b7a89336480cf84177f0fb`. The code hashes the files
  on the disk before any fit and stops if the digest is another.
- **Cells.** The eight test years of the stored run, 2006 to 2013, by the two horizons: the day
  before (D-1, 46 features) and inbound delay known (H-1, 49). Sixteen cells. For test year y,
  training is 2002 to y-2.
- **Target.** `late15_arr`, an arrival more than 15 minutes late.
- **Scores.** AUC, PR-AUC and Brier score on every flight of the test year, by the predictor's
  own evaluation code (`src/airline_delays/prediction/evaluate.py`).
- **No tuning.** One setting for each step, written below, the same in the sixteen cells.

## The steps

**Step 0, the simple rule.** The late share of the route in the month before, and the late share
of the training years where the route has none. Read from the stored run
(`route_prevalence_l1` in `reports/prediction/rolling.json`), not computed again. It uses no
inbound leg, so its scores are the same at both horizons.

**Step 1, a linear model.** Logistic regression on the columns the predictor reads at that
horizon.

| Item | Setting |
|---|---|
| numbers | every feature the predictor does not declare categorical, the 0/1 columns, the month, the weekday and the hours included. Each enters as one number, minus the training mean, over the training standard deviation |
| missing number | the training mean, and a 0/1 flag for each column that has a missing value in the training years. The trees read a missing value without help, so the linear model is told of it |
| categories | the eight the predictor declares, one column for each level seen in the training years, none dropped. A level not seen in training, or a missing one, is zero in all of them |
| penalty | L2 with `C` of 1.0, the library's default, on every coefficient but the intercept |
| fit | scikit-learn's `LogisticRegression`, solver `lbfgs`, tolerance 0.00001, at most 2000 iterations |
| data used | the training years only. The validation year is not read by the fit and tunes nothing |

The design is a sparse matrix in double precision, built in place with the same number of
stored values in every row. That fits the memory of a laptop with 16 GB on the largest fold. A
fit that ends at the limit of iterations is reported as not converged and keeps its scores.

**Step 2, one tree.** One tree of the predictor's own kind, fitted by the predictor's own code
with the predictor's own settings and seed 0: depth 7, 128 bins, minimum child weight 20, L2
penalty 1.0, native categories, 80% of the rows and 80% of the columns. Two settings are set
for a single tree.

- *One tree at most.* Early stopping has nothing to choose, so the validation year plays no
  part.
- *Learning rate 1 instead of 0.08.* The rate is the weight of each tree in a sum. It changes
  neither the shape of a first tree nor the order in which it ranks flights, so it does not
  change AUC or PR-AUC. It does change the probabilities. The tree starts from the late share
  of the training years. At rate 1 each leaf takes one full Newton step in log-odds towards its
  own late share, held back a little by the penalty. One step does not land on that share: it
  can stop short of it or pass it, and boosting would correct it in later rounds. So the
  probabilities of step 2 are near the late shares of its leaves and not equal to them, which
  can cost it in Brier. At 0.08 every flight would stay close to the starting share, and the Brier score
  would measure the rate and not the tree.

A tree of depth 7 has at most 128 leaves, so at most 128 different probabilities and many ties.

Two variants are reported beside it and do not enter the ladder:

- *the first round of the predictor*: the same tree at rate 0.08, to show the effect above;
- *all rows and columns*: the same tree at rate 1 with no sampling. The columns are drawn once
  for a single tree, by the same seed in every fold, so a strong column can be missing from all
  of them. Over many trees that evens out. In one tree it does not.

**Step 3, boosted trees.** The stored XGBoost run, at most 1200 trees and stopped on the
validation year. Read from `reports/prediction/rolling.json`, not fitted again.

A neural network is not in this pilot. Its training and its tuning are to be discussed first.

## What is reported

1. AUC, PR-AUC and Brier score of each step, for each test year and horizon.
2. The gain of each step over the one below, in AUC and in Brier, with the sign turned so that
   a positive gain is better.
3. The share of the distance from the rule to XGBoost that the linear model covers. In one cell:

```math
\text{share}_{AUC} = \frac{AUC_{linear} - AUC_{rule}}{AUC_{XGBoost} - AUC_{rule}},
\qquad
\text{share}_{Brier} = \frac{Brier_{rule} - Brier_{linear}}{Brier_{rule} - Brier_{XGBoost}}
```

   Over several cells it is the sum of the numerators over the sum of the denominators, so that
   a cell with a short distance does not weigh more than its distance. It is given for each
   horizon and for the sixteen cells, with the smallest and the largest cell beside it. A share
   below 0 or above 1 is printed as it is.
4. The seconds of each fit, the iterations and the convergence of each linear fit, and the
   number of columns of each design.
5. Whether the linear fit repeats. The four cells of the first and the last test year are fitted
   twice, each time in a new process. The report gives whether the three scores are equal in
   every digit, and the largest difference between the two sets of predicted probabilities.

The outputs are `complexity_ladder.json`, which keeps each fit as it ends, and
`complexity_ladder.md`, written from it, both under `reports/prediction/`. The code is the module
`complexity_ladder` under `src/airline_delays/prediction/`. Fits run one at a time, each in its
own process, with nothing else heavy on the machine. An interrupted run resumes from the fits
the JSON keeps and repeats none of them. Departures from this page are listed under "Results"
with their reasons.

## How to read a step

- **From 0 to 1** two things change: the information, from one column to all of them, and the
  weights, from none to fitted ones. The form stays additive in the log-odds.
- **From 1 to 3** the information is the same. What changes is the form: thresholds, curves and
  interactions, and how each step meets extreme and missing values.
- **From 2 to 3** what changes is the number of trees, with the learning rate that goes with it.
- One tree is not a richer linear model. Step 2 can fall below step 1.

## What was known when this was written

- The stored run and its baselines on this table, which are steps 0 and 3
  (`reports/prediction/results.md`).
- A comparison of XGBoost with other learners on two of the eight folds is paused. The scores of
  LightGBM and of part of CatBoost are known to the coordinator of this work. They were not
  given to the writer of this page, and none is a step here.
- No linear model and no single tree had been fitted on any modelling table of this repository.
- The type, the share of missing values and the range of each feature in the year 2011 were
  looked at, to size the matrix. The inbound delay runs from -20,113 to 44,681 minutes in that
  year, so it holds values that are errors of the source.
- The writer expected the linear model to cover more than half of the distance in AUC at both
  horizons, and one tree to fall below the linear model on the day before.

## Limits known in advance

- **The linear model is plain on purpose.** The hour, the month and the weekday enter as one
  number each, as they do in the trees, which can cut them anywhere. A line cannot say that
  delays peak in the evening and fall at night. A linear model with hours as categories, curves
  or interactions would cover more, so the share is that of this plain model and not the most a
  linear model can reach.
- **The extreme values of the inbound delay are kept.** They stretch its standard deviation and
  flatten its coefficient at H-1. A tree cuts below them and loses nothing. The 0/1 column for a
  late inbound leg does not suffer from them.
- Steps 1 and 2 do not use the validation year. XGBoost uses it to choose its number of trees.
- The penalty is fixed and not matched to anything in the trees.
- One target of five, and one seed for the trees.
- Neighbouring test years share most of their training years, so the sixteen cells are not
  sixteen independent readings.

## Corrected before any fit

The first version of this page said that at rate 1 each leaf moves to its own late share. That
was wrong: it takes one Newton step towards it. The sentence was corrected with the code, before
any fit on the modelling table. No setting changed.

## Results

None yet. No fit of this protocol had been made when this page was committed.
