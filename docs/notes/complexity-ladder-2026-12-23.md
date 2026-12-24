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

Read on 2026-12-23 from `reports/prediction/complexity_ladder.json`. The page
`reports/prediction/complexity_ladder.md` has every cell.

**The plain linear model covers 0.927 of the distance in AUC from the simple rule to the boosted trees**,
over the sixteen cells, and 0.922 of the distance in Brier.

| Horizon | Share, AUC | Cells, AUC | Share, Brier | Cells, Brier |
|---|---|---|---|---|
| D-1 | 0.933 | 0.840 to 1.121 | 1.025 | 0.808 to 1.797 |
| H-1 | 0.924 | 0.862 to 1.010 | 0.882 | 0.814 to 0.977 |
| both | 0.927 | 0.840 to 1.121 | 0.922 | 0.808 to 1.797 |

The ladder, from the smallest to the largest of the eight test years:

| Step | AUC, D-1 | Brier, D-1 | AUC, H-1 | Brier, H-1 |
|---|---|---|---|---|
| 0, simple rule | 0.6079 to 0.6728 | 0.1335 to 0.2273 | 0.6079 to 0.6728 | 0.1335 to 0.2273 |
| 1, linear model | 0.7003 to 0.7455 | 0.1243 to 0.2008 | 0.7378 to 0.8188 | 0.1166 to 0.1692 |
| 2, one tree | 0.6898 to 0.7266 | 0.1273 to 0.2092 | 0.7285 to 0.8142 | 0.1183 to 0.1740 |
| 3, boosted trees | 0.7170 to 0.7400 | 0.1233 to 0.2064 | 0.7578 to 0.8238 | 0.1128 to 0.1679 |

The gain of each step over the one below. Positive is better, and the count is of test years:

| Horizon | Step | AUC, median | AUC, better in | Brier, median | Brier, better in |
|---|---|---|---|---|---|
| D-1 | 1, linear model | 0.0896 | 8 of 8 | 0.0141 | 8 of 8 |
| D-1 | 2, one tree | -0.0117 | 3 of 8 | -0.0038 | 1 of 8 |
| D-1 | 3, boosted trees | 0.0166 | 8 of 8 | 0.0040 | 7 of 8 |
| H-1 | 1, linear model | 0.1441 | 8 of 8 | 0.0318 | 8 of 8 |
| H-1 | 2, one tree | -0.0058 | 2 of 8 | 0.0010 | 5 of 8 |
| H-1 | 3, boosted trees | 0.0171 | 8 of 8 | 0.0050 | 8 of 8 |

### What the readings show

- **The linear model passes the boosted trees in some cells.** On the day before it has the higher
  AUC in the test years 2007 and 2008, and the lower Brier score in 2006, 2007, 2008 and 2010. With
  the inbound delay known it has the higher AUC in 2008 and the lower Brier score in no year.
- **The boosted trees are ahead in every year from 2009 on in AUC**, at both horizons. The share of
  the linear model is smallest in the last three test years.
- **One tree is not a step up from the linear model.** Its AUC is lower in 5 of 8 years on the day
  before and in 6 of 8 with the inbound delay known. Its Brier score is better than the linear
  model's in 1 and in 5 of 8.
- **In 2006, on the day before, the boosted trees have the highest Brier score of the three fitted
  models**: 0.1898, against 0.1856 for the linear model and 0.1835 for one tree.
- **At the predictor's rate the single tree says almost the same for every flight**, as the protocol
  expected. Its AUC is that of step 2, and its Brier score is worse than step 2's in every cell.
  With all rows and columns the single tree is within 0.0079 of step 2 in AUC in every cell, now
  above and now below, so the draw of columns does not explain its place.
- The writer expected the linear model to cover more than half of the distance, and it does. The
  writer expected one tree to fall below the linear model on the day before. In AUC it does in 5 of
  8 years.

### What they do not show

The pilot does not say why the linear model comes so close. Three readings are open, and no fit here
tells them apart: many of the columns are already late shares of past months, so much of the work is
done before any model; the boosted trees use hand-set values that were never tuned; and their number
of trees is chosen on one year and applied to the next, when the late share moves a lot between
years. Nor does it say that a linear model is as good as boosted trees: these are untuned settings
on both sides.

### The fits

All sixteen linear fits converged, in 663 to 874 iterations, with 716 to 952 columns. The four
cells fitted twice gave the same scores in every digit and the same probabilities, with a largest
difference of zero.

| Step | Shortest fit, seconds | Longest fit, seconds | All sixteen, seconds |
|---|---|---|---|
| 1, linear model | 64.8 | 946.6 | 4,208.4 |
| 2, one tree | 4.7 | 11.7 | 112.0 |
| 3, boosted trees | 11.2 | 138.2 | 729.1 |

The boosted trees' seconds are those the stored run kept. They use 8 threads, and the linear fit
uses one.

### Departures from the protocol

1. **The state of the machine.** No other fit was running. Everyday applications of the laptop were
   open, a music player among them. That bears on the seconds and not on the scores, which repeat.
2. **Comments and docstrings of the module were completed after the fits.** The code itself did not
   change after commit `447c5fb`, on which every fit was made.

## Diagnostics after the ladder

Added on 2026-12-23, after the ladder was finished and read, and before any fit below. The
question is why the linear model scores close to the boosted trees. These readings describe. They
change no step of the ladder and choose no setting.

**What was known.** The scores of the ladder and of the stored run on every test year, and the
spread of XGBoost over five seeds in the folds of 2006 and 2013. The folds below were picked with
that in view: 2007 and 2008 because the linear model is ahead there on the day before, and 2011
because the trees are ahead there by about as much as anywhere. 2013 has the most training rows
and a measured seed spread, but one linear fit on it took more than seven minutes in the ladder,
so only the trees are fitted there. The folds are not a sample of the years, and what they show is
not an average over years.

**Rules.** The number of trees kept is always decided on a validation year or on days held out of
the training years. Scores on a test year are printed beside it to describe. Every fit uses the
settings of the ladder except for the one thing the row names. One fit at a time, 8 threads.

**The explanations.** (1) The comparison is not like for like. (2) This XGBoost is weak: its
stopping rule, its settings or its handling of categories. (3) The signal is mostly additive in
these columns. (4) What the trees learn beyond the line does not carry to later years. (5) The two
order the flights alike, or they differ and tie by accident.

| Diagnostic | Where | What it would show |
|---|---|---|
| **A. Same rows, same columns.** The code of both models is read, and the linear model and the trees are fitted again on one frame in one process | 2008 and 2011, both horizons | Both must return the stored scores. If they do not, (1) stands. A leak shared by both would not show here |
| **B. Score by number of trees.** 600 rounds with no early stopping; log loss and AUC on the validation year at every round. Four rules compared: log loss or AUC, stopping after 40 rounds without gain or taking the best of the 600 | the same four cells, and 2007 and 2013 on the day before | (2) predicts that validation AUC keeps rising well after the round log loss picks. If it is flat there, the rule costs no ranking |
| **C. Agreement.** Rank correlation of the two predictions on the same flights, the flights both put in their top tenth, the AUC of each where they part most, with and without a linked inbound leg, and inside each month. The mean of the two in log-odds, with equal weights | the four cells | (5) alike: high correlation, and the mean adds nothing. (5) by accident: lower correlation, and the mean beats both. If the linear lead goes away inside months, it comes from the order of the months and not of the flights in them |
| **D. When time does not move.** Whole days (10%) and then rows (5%) are held out of the training years at random, another 5% of days chooses the number of trees. The linear model, trees of one cut (curves but no interaction, rate 0.3) and the predictor's trees are each fitted once and scored on the held-out days, the held-out rows and the later test year | 2008 and 2011, day before | (3) predicts a small gap also inside the years, and one-cut trees close to the full ones. (4) predicts a wide gap inside the years that shrinks on the later year. Held-out rows share their day with training rows, so they flatter whatever memorises a day |
| **E. Size of the training window.** Both models on the last two training years, and on as many rows drawn from all of them | 2011, day before | If trees need more rows than the line, the gap is smaller in both. If only the recent window changes it, the age of the data matters and not the size |
| **F. Seed spread.** The stored settings under seeds 0 to 4 | 2007 day before, 2008 both horizons | Whether the linear lead is wider than the spread of XGBoost in the same cell |
| **G. One setting at a time.** One-hot splits for every category; depth 4 in place of 7; rate 0.03 in place of 0.08 with room for 3000 trees | 2008 and 2011, day before | (2) predicts a better validation score by more than the seed spread. This is a probe of three settings, not a search, and none is adopted |

**Added on 2026-12-24, after A to G were read and before the fits of H and I.** Two
things that the first readings showed could not be settled by them.

| Diagnostic | Where | What it would show |
|---|---|---|
| **H. The score the rule reads.** The validation log loss that the library logs during the fit did not agree with the one computed from the predictions of the same trees. The two are compared at every one of 300 rounds, and on a binned copy of the validation year made as the library makes it. The flights predicted apart are counted, and how many of them have a category level absent from training | 2008 day before, 2011 inbound delay known | If the gap is in the new levels, the rule stops on a score that is not that of the model. If the trees kept are nearly the same both ways, it is a defect to repair and not the reason of the near tie |
| **I. Whole months held out.** As D, with 20% of the months of the training years held out to score and 10% to choose the number of trees | 2008 and 2011, day before | A day held out shares its month with training rows, and a lagged share has one value for a route or an airline in a month, so trees can know the month by it. If the lead of the trees in D goes away here, it was knowledge of particular months. If it stays, it is a relation that holds inside those years and not after them |

Limits known in advance. The validation year is scored by the same model that stopped on it, so
its score is a little favourable to the rule that chose. One seed for everything but F. The fold of 2011
trains on years in which most arrivals are recorded only in alteration bulletins (ADR-0017) and
tests on a year in which every arrival is, so its test year differs in the record as well as in
the traffic. In D the
models read fewer rows than in the ladder. A probe that shows no gain does not show that a search
would find none.

The code is `src/airline_delays/prediction/complexity_ladder_diagnostics.py`. The readings are
`complexity_ladder_diagnostics.json` and `.md` under `reports/prediction/`.

## Discussion

Written on 2026-12-24 by the data science specialist of this work, from
`reports/prediction/complexity_ladder.json` and
`reports/prediction/complexity_ladder_diagnostics.json`. The tables behind each sentence are in
`reports/prediction/complexity_ladder_diagnostics.md`, under the letter given in brackets.

### The short answer

**The trees do learn much more than the line. Most of it is worth something only in months they
have seen.** In months held out of the same years most of the lead is gone, and in a later year
more of it goes. The ladder scores later years only, so it shows two models that look alike.

| Day before, AUC of the trees minus AUC of the linear model | 2008 | 2011 |
|---|---|---|
| held-out days inside the training years [D] | +0.051 | +0.048 |
| held-out rows, from the fit that also held out months [I] | +0.029 | +0.059 |
| held-out months inside the training years [I] | +0.003 | +0.018 |
| the later test year, the same fits as the two rows above [I] | -0.017 | +0.005 |
| the later test year, the fits of the ladder [A] | -0.010 | +0.017 |

### Three questions, in plain words

**What is this linear model?** A logistic regression. It takes the same 46 or 49 columns that
XGBoost reads, multiplies each by one weight, adds them up and turns the sum into a probability
that one flight arrives more than 15 minutes late. It is judged only by how well it does on flights
of a later year.

It is not the linear model of the article. That one is a two-step GMM regression with instruments,
on one row for each route and month. It asks how much the late share moves when concentration
moves, with the other things held still, and it is built so that this coefficient can be read. It
does not predict flights, and it has no score to set beside these. The two share the word
"linear" and nothing in the ladder speaks for or against the article.

**Is a better XGBoost missing?** A somewhat better one, probably. One that opens a wide gap,
nothing here suggests. The stopping rule is not the handicap. Stopping on AUC in place of log loss,
or reading all 600 rounds before choosing, raises the validation AUC by at most 0.0006 and the test
AUC by at most 0.0003. No number of trees in the grid would have given a test AUC more than 0.0017
above the one kept, and at 600 trees it is lower than at the stop in all six cells [B]. Of three settings changed one at a time, one-hot splits for the categories gave the
better validation score in both folds, and test AUC went from 0.7276 to 0.7296 in 2008 and from
0.7170 to 0.7208 in 2011, with one seed [G]. That is worth a proper search. It does not reach the linear model's
0.7372 in 2008.

**Why are the two so close?** Because the test is always a later year. The columns already hold the
recent history of the route, the airline, the airport and the flight number as late shares, and
adding those up takes a model most of the way. The trees also learn combinations. Most of what
those are worth is tied to the months of the training years, and the next year has other months.
More rows do not change this: in 2011 the gap is 0.0160 on 1.2 million rows drawn from all the
training years and 0.0166 on all 4.0 million [E].

### What each explanation is left with

| Explanation | Reading | Standing |
|---|---|---|
| 1. The comparison is not like for like | Both models were fitted again on one frame, in one process, and gave the stored scores in every digit. Same rows, same columns, same target [A] | Ruled out for rows, columns and target. A leak shared by both models would not show here |
| 2a. The stopping rule cuts XGBoost short | Four rules were compared, and none raises the test AUC by more than 0.0003 [B] | Ruled out in the six cells read |
| 2b. Its settings hold it back | On the validation log loss, one-hot splits gain 0.0063 and 0.0014, the slow rate 0.0022 and 0.0005, and depth 4 gains 0.0003 and loses 0.0001 [G] | Stands, and is small: at most 0.004 of test AUC in the probes |
| 3. The signal is additive | Trees of one cut, which cannot combine columns, stay within 0.010 of the linear model inside the years, and the full trees go 0.04 beyond them on held-out days [D]. On held-out months the full trees go 0.001 beyond them in 2008 and 0.017 in 2011 [I] | False for the months seen. Close to true for unseen months in 2008, and only partly in 2011 |
| 4. What trees learn does not carry to later years | The table above. The trees fitted to stop inside the years fall from 0.8048 to 0.7236 in 2008, and the linear model from 0.7535 to 0.7368 [D] | Stands, and is the strongest. Reading I splits it: 0.048 and 0.029 of the lead on held-out days are gone on held-out months, and 0.021 and 0.014 more on the later year |
| 5. The two rank alike, or tie by accident | Rank correlation of 0.88 to 0.92. On the tenth of flights where they part most, the linear model is better in 2008 (0.628 against 0.570) and the trees in 2011 (0.634 against 0.512) [C] | Mostly alike. Who wins is decided in a minority of flights, and it is not the same model each year |

### What the numbers do not say

- They do not say that a linear model is as good as XGBoost. From 2009 on the trees are ahead in AUC
  in every year and at both horizons, and the lead is wider than every seed spread measured in these
  diagnostics [F]. The comparison of learners measured a wider spread in one cell, the fold of 2006 on
  the day before: 0.007219 (`reports/prediction/learner_benchmark_second.md`). The lead of 2010 on the
  day before, 0.7250 against 0.7218 (`reports/prediction/complexity_ladder.md`), is narrower than that
  one. (Corrected on 2026-12-24. It replaces "by more than any seed spread measured here".)
- They do not say that trees are useless for unseen months. In 2011 the full trees keep 0.017 over
  trees of one cut there, so some combinations do carry [I].
- They do not say how the trees recognise a month. The lagged shares, which have one value for a
  route or an airline in a month, are the likely way. That is an inference, and no fit here removed
  them.
- They do not say that the same split holds with the inbound delay known. Readings D and I were made
  on the day before only. There the trees gain where the inbound leg is linked: 0.881 against 0.860
  in 2011 and 0.910 against 0.897 in 2008 [C].
- The folds were picked knowing the scores. Months held out are few, 12 in 2008 and 20 in 2011,
  so the third row of the table above carries noise that was not measured.

### Traps, and how each was handled

- **Leakage.** The design of the linear model takes its means, spreads and levels from training
  rows only, and its test covers that. The features are those of the predictor, which has its own
  leakage checks. Nothing here repeats them.
- **Seed noise.** In 2007 and 2008 on the day before, the linear lead is real against the seeds:
  0.7455 against at most 0.7404, and 0.7372 against at most 0.7288. In 2008 with the inbound delay
  known it is not: 0.7938 lies inside the five seeds, 0.7924 to 0.7944 [F].
- **Calibration against ranking.** In Brier score the linear model's 2008 lead on the day before is
  inside the seed spread [F]. With both models moved to the observed level the linear model keeps
  its lead there, 0.1746 against 0.1769, so that lead is in the order and not in the level. In the
  other three cells the trees are ahead at the observed level [C].
- **The order of the months.** Inside months, the linear lead in 2008 falls from 0.010 to 0.005 [C].
  Half of it came from ranking whole months better.
- **Drift.** The late share of the validation year of 2008 is 0.411, against 0.231 in training and
  0.286 in the test year [B]. That moves the level of the predictions. It did not move the stopping
  point to a worse place.
- **The library's own score.** XGBoost logs a validation score during the fit, and the stopping rule
  reads it. It is not the score of the model's own predictions. In 2008 on the day before the two
  part on 4,426 flights of 477,325, and those are exactly the flights with an airport, an airline or
  another level that training never had. The log loss is 0.5845 as logged and 0.5817 as predicted.
  In 2011 with the inbound delay known it is 6,447 flights of 788,869, all of them with such a
  level, and 0.4256 against 0.4262. The rule keeps the same number of trees on either score, 78 and
  153, so this does not explain the tie. It should be known before any search reads that score [H].
- **Fairness.** Neither side was tuned. The trees read the validation year to stop, and the linear
  model reads it for nothing. The linear model is told of missing values by flags. No unfair
  advantage of the linear model was found in the ladder.

### Departures from what was announced

1. The fits took 81.3 minutes, and 113.8 with reading and scoring, more than the hour intended. The linear fits on millions of rows
   took most of it.
2. Readings H and I were added after the first ones were read. The text says so where they are stated.
3. In reading D the trees reached the limit of 600 rounds in both folds, and the one-cut trees too.
   Their scores inside the years could still rise, which would widen that gap and not close it.
4. Everyday applications were open on the laptop. That bears on the seconds and not on the scores.

### Proposal for the tuning of XGBoost, not run

**[Proposal]** Nothing below has been run, and no setting above is adopted.

**What to change, and on which evidence.** Keep log loss and 40 rounds: no other rule did better [B].
Add the handling of categories to the search [G]. Search towards models that remember less: shallower
trees, heavier leaves, fewer columns for each tree, a stronger penalty [D, I]. Score each trial on a
later year and never on held-out rows, which would reward the memory of months [I].

| Item | Proposal |
|---|---|
| search space | `max_depth` 3 to 10; `min_child_weight` 20 to 5000, log scale; `learning_rate` 0.02 to 0.15, log scale; `subsample` 0.5 to 1; `colsample_bytree` 0.3 to 1; `reg_lambda` 0.1 to 100, log scale; `gamma` 0 to 10; `max_cat_to_onehot` 4 or 1000; `max_cat_threshold` 16 to 256, read only with 4 |
| trials | 50 for each horizon. The first is the stored setting, the others are drawn at random from the space with a fixed seed. The environment has no search library, and none is needed |
| how a trial stops | at most 3000 trees, 40 rounds without gain in log loss on the year after its training years, computed from the predictions and not read from the library's log [H] |
| where it is chosen | inside 2002 to 2005 only, all before the first test year. Two forward steps: train on 2002, stop on 2003, score 2004; train on 2002 and 2003, stop on 2004, score 2005. The mean log loss of the two scored years ranks the trials. The best five are fitted again with seeds 0 to 4 on the same steps, and the best mean of those is kept |
| then | one setting for each horizon, frozen and committed, and fitted once on the eight test years with seeds 0 to 4, beside the stored setting with the same seeds |
| how the gain is judged | cell by cell, mean over seeds against mean over seeds. A gain counts where it is wider than the spread of the stored setting's five seeds in that cell. The tuned setting is proposed for the predictor if it gains in AUC in more than half of the eight years, and loses by more than the spread in Brier in none |
| cost | The stored fits on the fold of 2006, with more rows than any trial, took 11.2 and 12.1 seconds, and the slow rate took 56.3 seconds where the stored one took 17.8. A trial is two smaller fits, so 100 trials are about 40 minutes at the stored speed and two hours at the slow one. The sixteen stored fits took 729 seconds, so five seeds of two settings are about two hours, and about four if the chosen rate is slow |

The price of this design is that the settings are chosen on early, smaller years and used until 2013.
The alternative, a search again before each test year, multiplies the search by eight. The first is
recommended, because it keeps every test year out of every choice.

**What to expect.** The probes moved test AUC by between -0.0015 and +0.0037. A search over more
settings may do better. A gap several times wider than today's would be a surprise, and should be
checked for leakage before it is believed.
