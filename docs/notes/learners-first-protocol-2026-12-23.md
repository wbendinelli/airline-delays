# Other learners under the same rolling origin: does one beat the predictor's XGBoost?

**[Extension]** A pilot on the flight-level predictor, not on the article. It
reads nothing of the article's estimates. This page is the protocol, written
and committed before any code of the comparison exists. The results are added
below it afterwards, and nothing above the heading "Results" changes once the
first number is read.

Date of the protocol: 2026-12-23.

## What is asked

The predictor of this repository fits one learner, XGBoost, with one hand-set
configuration in every fold (`src/airline_delays/prediction/train.py`). The
question is narrow: under the same rolling origin, the same features and the
same absence of tuning, does LightGBM, CatBoost or TabM predict late arrivals
better than that XGBoost, by more than XGBoost differs from itself when only
its random seed changes?

## Design

**Data.** The prediction dataset, rebuilt from the 168 raw files of
`data/raw/manifest.json`, each checked against the size and hash the manifest
records. The stored run counts 10,200,560 rows (`reports/summary.json`,
`prediction.rows`).

**Target.** `late15_arr`, an arrival more than 15 minutes late. It is the
target of the stored rolling run (`reports/prediction/rolling.json`).

**Horizons.** Both of the stored run: D-1, with 46 features, and H-1, with 49.

**Folds.** Two of the eight, the first and the last, as the stored run defines
them:

| Fold | Training years | Validation year | Test year |
|---|---|---|---|
| `rolling_2006` | 2002 to 2004 | 2005 | 2006 |
| `rolling_2013` | 2002 to 2011 | 2012 | 2013 |

Two folds and two horizons make four cells.

**Learners.** XGBoost is the reference. LightGBM, CatBoost and TabM are the
candidates.

**Seeds.** 0 to 4 for every learner. The seed sets every random stream the
learner has: row and column sampling for the three tree learners, and
initialisation and batch order for TabM. Seed 0 is the `random_state` of the
stored run.

**Settings. No learner is tuned.** The reference has one configuration and no
search, so the candidates get none either.

- XGBoost: the configuration of the stored run, read from the code, unchanged.
- LightGBM and CatBoost: the reference's value wherever the library has the
  same control. Learning rate 0.08. At most 1200 trees. Training stops after
  40 rounds without improvement of the log loss on the validation year. Depth
  7 (LightGBM: depth 7 and 127 leaves). Row sampling 0.8 and column sampling
  0.8 per tree. L2 penalty 1.0. Minimum child weight 20 where the library has
  it. 128 bins. Categorical features are given to each library's own handling
  of categories, as the reference does. Every other control stays at the
  library's default.
- TabM: architecture and optimiser as the library's documentation gives them
  for a default model, read when the code is written and recorded in the
  report with the version. Four values are set here because the documentation's
  examples are for small tables: batch size 4096, at most 30 epochs, a stop
  after 3 epochs without improvement of the log loss on the validation year,
  and the time cap below. Numeric features are standardised on the training
  years only.

**Scores.** AUC, PR-AUC and Brier score on the test year, computed by the
predictor's own evaluation code. The seconds of each fit and the number of
trees or epochs kept are recorded.

**Order and budget.** Fits run one at a time, with no other job on the
machine. The order is: gate 0; the remaining seeds of XGBoost; LightGBM;
CatBoost; TabM. TabM runs seed 0 in the four cells first, then seeds 1 to 4.
One TabM fit may train for at most 75 minutes; a fit that reaches the cap stops
and is scored at its best epoch so far, and is marked as capped. TabM as a
whole may use at most 4 hours; a fit not started by then is not run. Results
are written after each fit, so a stop loses nothing.

**Environment.** The candidates are installed in an environment made for this
pilot. The lock of the repository does not change. The versions of every
library are recorded in the report.

### What was known when this was written

The stored run's scores for these four cells, with seed 0:

| Fold | Horizon | AUC | Brier |
|---|---|---|---|
| `rolling_2006` | D-1 | 0.727586 | 0.190574 |
| `rolling_2006` | H-1 | 0.820917 | 0.148331 |
| `rolling_2013` | D-1 | 0.714927 | 0.123564 |
| `rolling_2013` | H-1 | 0.756774 | 0.113164 |

No candidate had been fitted on this table. The writer of this protocol
expected no candidate to pass gate 1.

## Gates (fixed before any code)

**Gate 0, the stored run is reproduced.** XGBoost with seed 0, fitted through
the comparison's code on the rebuilt dataset, gives the stored AUC within
0.002 and the stored Brier score within 0.001 in each of the four cells. If it
does not, nothing else runs and no comparison is read: the difference is
reported as it is.

**Gate 1, a candidate beats the reference by more than the reference's own
spread.** In one cell, write the spread of XGBoost as the largest minus the
smallest of its five seeds, separately for AUC and for the Brier score. A
candidate passes in that cell when both hold:

- its mean AUC over its seeds exceeds XGBoost's mean AUC by more than
  XGBoost's spread in AUC;
- its mean Brier score is below XGBoost's mean Brier score by more than
  XGBoost's spread in the Brier score.

A candidate passes gate 1 when it passes in all four cells. For TabM the mean
is over the seeds it completed, and it cannot pass unless seed 0 completed in
all four cells.

**Decision rule.**

- No candidate passes: the result is recorded as it is, XGBoost stays, and the
  work on other learners stops with one paragraph.
- A candidate passes: it is fitted on all eight folds under the same settings,
  as a second pilot with its own protocol, before any change of learner is
  proposed. A change of learner is a decision and would need its own record.

## What would count against

- A candidate that passes in AUC and not in the Brier score, or in some cells
  only, does not pass.
- A candidate that wins by less than the reference's spread has not been told
  apart from a change of seed.

## Limits known in advance

- No tuning. A tuned candidate could do better, and so could a tuned XGBoost.
  The comparison is of matched settings, which is how the predictor is built.
- Two folds of eight and one target of five.
- The seeds measure the learner's own randomness. They do not measure how much
  the scores would move with another test year.
- TabM runs under a time cap on one laptop. A capped fit says what the learner
  reaches in that time on this machine, not what it could reach.
- Matching a control across libraries is approximate: the same number does not
  mean the same thing in each.

## What is reported

For each cell and learner: mean, smallest and largest AUC, PR-AUC and Brier
score over the seeds, the seconds per fit, the trees or epochs kept, and the
reading of gate 1. Gate 0 is reported cell by cell. Every departure from this
protocol is listed under its own heading, with its reason.

## Readings fixed after the code was written and before any fit on the real table

The code met points the text above leaves open. Each was settled here, before
gate 0 was run, and none was chosen with a score in view. The text above is
unchanged.

1. **The 4 hours of TabM.** The text says that a fit not started by then is
   not run. A fit that starts before the 4 hours runs to its own cap of 75
   minutes, so the total can pass 4 hours by at most one fit.
2. **What the 4 hours count.** Reading the table, training and scoring. A fit
   killed midway is not counted.
3. **Capped fits.** A capped fit that was scored counts as a completed seed.
   An epoch cut by the cap is dropped. A fit with no finished epoch has no
   score.
4. **TabM, the default model.** `TabM.make` with the arch `tabm`, as the
   library's README (version 0.0.3) gives it under "Default model": k of 32,
   three blocks of 512, dropout 0.1, no embeddings of numeric features,
   categories one-hot. AdamW with learning rate 0.002 and weight decay 0.0003.
   The same README says that embeddings usually do better; they would be a
   tuned model and are not used.
5. **TabM, gradient clipping.** None. The library's example names a value and
   applies it before the backward pass, where it has no effect.
6. **TabM, missing values.** A missing number takes the mean of the training
   years, with no indicator column. A missing category is its own level.
7. **TabM, standardising.** Every feature that is not categorical, the 0/1
   flags included.
8. **CatBoost.** It has no column sampling per tree, so `rsm` 0.8, sampled per
   level, is the nearest control. It has no minimum child weight on the
   Hessian, which stays at the default. 128 bins are 127 borders.
9. **One-hot threshold.** The reference's `max_cat_to_onehot` is not copied to
   the candidates, since categories are left to each library.
10. **Threads.** 8 for every tree learner, the default of the code that
    produced the stored run. The stored run does not record its own count.
11. **Seconds per fit.** They include each library's own preparation of the
    data, and neither reading the table nor scoring.
12. **Incomplete cells.** LightGBM and CatBoost get no reading of gate 1 in a
    cell until its five seeds are in.
13. **One process per fit.** Each fit runs in its own process, because two of
    the libraries' threading runtimes block each other inside one process.
    The parent process scores the predictions.

One thing is known and not settled by a reading: the stored scores of seed 0
were produced before the row order of the table was fixed, so the same seed
may draw other rows now. Whether the differences stay inside the tolerances of
gate 0 is what gate 0 measures.

## Results

Read on 2026-12-23 from `reports/prediction/learner_benchmark.md`, which the
module writes from the file that keeps each fit
(`reports/prediction/learner_benchmark.jsonl`).

**Gate 0 does not pass.** Three of the four cells are inside both tolerances.
`rolling_2006` at D-1 is outside the tolerance in AUC.

| Fold | Horizon | AUC here | AUC stored | Difference | Brier here | Brier stored | Difference | Reading |
|---|---|---|---|---|---|---|---|---|
| `rolling_2006` | D-1 | 0.730562 | 0.727586 | 0.002976 | 0.189600 | 0.190574 | -0.000974 | does not pass |
| `rolling_2006` | H-1 | 0.820415 | 0.820917 | -0.000502 | 0.149034 | 0.148331 | 0.000702 | passes |
| `rolling_2013` | D-1 | 0.714662 | 0.714927 | -0.000265 | 0.123524 | 0.123564 | -0.000040 | passes |
| `rolling_2013` | H-1 | 0.756330 | 0.756774 | -0.000445 | 0.113188 | 0.113164 | 0.000024 | passes |

By the rule of gate 0, nothing else ran: no further seed of XGBoost, no
LightGBM, no CatBoost, no TabM. Gate 1 is not read. This note says nothing
about whether another learner predicts better than the predictor's XGBoost.

### What the difference shows, and what it does not

- **The rows are the same.** In each cell the counts of training, validation
  and test rows equal the stored ones, and so do the base rates
  (`reports/prediction/rolling.json` against the fits kept in
  `reports/prediction/learner_benchmark.json`).
- **The fits are not the same.** The stored run records best iterations of 59,
  64, 356 and 417 in the four cells, in the order of the table. The fits here
  record 44, 80, 295 and 387, read from the same attribute of the library.
- **The stored run is older than the code fitted here.** The stored file gives
  its own date and commit: 2026-09-05, `14d12b6`. The history of the file shows
  no change after that day. Commits of 2026-12-22 then changed the code that
  builds the table, among them `a36eb41`, which fixed the row order, and
  `4d3b894`, which added the leakage and integrity checks.
- **The cause is not isolated.** The row order, which this protocol named in
  advance, is one candidate. The other changes of 2026-12-22 to the table are
  another. No fit here tells them apart, and by the rule of gate 0 none was
  made to try.

### Departures from the protocol

1. **The page writer changed after gate 0 was read.** As first written, the
   report listed each candidate under gate 1 as "does not pass", with its
   missing seeds, although no candidate had been fitted. The protocol says that
   no comparison is read, so the section now says "Not read" when gate 0 does
   not pass. A test holds it. No fit, gate, tolerance or score changed.
2. **The state of the machine.** The protocol asks for no other job on the
   machine. No other job of the session that ran the fits was running, and two
   background browsers left by its earlier work were stopped first. The
   one-minute load average still read 3.41 less than a minute before the first
   fit. That bears on the seconds per fit. Whether it bears on the scores was
   not measured.

### What a comparison would need

A comparison can be read only against a reference that the present code
reproduces. That takes two things, and neither is decided here: the stored run
regenerated on the rebuilt table, which changes numbers the repository
publishes and is a decision of its own; and a second protocol, with its own
date, whose gate 0 is set before that run is compared with anything.

## Addendum of 2026-12-23: why gate 0 did not pass

Written after the results above, which stay as they were read. "The cause is not
isolated" was true when it was written. The cause has since been identified.

**The modelling table was not the same from one build to the next.** Two records of one
flight number can share a scheduled minute, and the build returned either one first. The
table that gate 0 read here and a second build from the same staged files and the same code
differ in 584 of 10,200,560 rows. That table is `before_1` in
`reports/prediction/build_comparison.json`, with the same time of build. The stored run of
2026-09-05 was fitted on a build that no longer exists and whose digest was not recorded,
and that build also came before the row order was fixed. Gate 0 therefore compared fits on
two different tables.

**On one table the fit repeats to every digit.** The test
`TestARefitRepeatsTheStoredScores` of `tests/test_analysis_staleness.py` fits one fold again
and requires exact equality with `reports/prediction/rolling.json`. The learner, its seed
and its threads do not explain the difference.

How much of the difference came from the tied records and how much from the row order cannot
be measured, because the older table is gone. The correction is ADR-0033 in `DECISIONS.md`.
ADR-0034 then changed the table once more, and the stored run was fitted again each time
(`reports/prediction/run_comparison.md`).

The second protocol, `docs/notes/learners-second-protocol-2026-12-23.md`, starts from the
stored run on the table that repeats. The code of the comparison changes with it; the code
that wrote the outputs of this note is the one at commit `fc89094`.
