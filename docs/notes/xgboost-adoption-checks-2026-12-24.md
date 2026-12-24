# Two checks before the searched settings are adopted

**[Extension]** A pilot on the flight-level predictor, not on the article. This page is a protocol.
It is committed before the code that runs it and before any fit. Results are added under the
heading "Results". Nothing above that heading changes once the first fit on the modelling table
has started.

Date of the protocol: 2026-12-24.

## What is asked

The search in `docs/notes/xgboost-tuning-2026-12-24.md` chose settings for the predictor's boosted
trees that met its criterion on the test years. Its reviewer asked for two checks before they are
adopted:

1. **Is one change enough?** Does the stored setting with one-hot splits, and nothing else changed,
   come level with the settings the search chose? This is decided on the search years.
2. **Does the gain reach the predictor as it is really run?** The search used a stopping rule of its
   own. Do the settings still gain when they are fitted by the predictor's code, under the
   predictor's rule?

## What every fit shares

- **Table.** The modelling table of the search, `table_sha256`
  `270bb0bb2bff30f81f6011b61b57588b7d2a5d8bb5b7a89336480cf84177f0fb`. The code hashes the files on
  the disk before any fit and stops if the digest is another.
- **Target.** `late15_arr`, an arrival more than 15 minutes late.
- **Horizons.** The day before (D-1, 46 features) and inbound delay known (H-1, 49). Each is read on
  its own.
- **Scores.** AUC, PR-AUC, Brier score and log loss on every flight of the scored year.
- **Machine.** One fit at a time, 8 threads, as in the stored run.

## The three settings

| Name | What it is | Limit of trees |
|---|---|---|
| stored | the predictor's `DEFAULT_PARAMS` (`src/airline_delays/prediction/train.py`) | 1200 |
| single change | the stored setting with `max_cat_to_onehot` 1000 instead of 4, and nothing else changed | 1200 |
| chosen | what the search froze for each horizon in `reports/prediction/xgboost_tuning_choice.json`: `trial-18` for D-1 and `trial-11` for H-1 | 3000 |

With `max_cat_to_onehot` at 1000 every split on a category separates one level from all the others.

## Check 1: the single change alone, on the search years

**The fits.** The single change with seeds 0 to 4 on the two steps of the search, for both horizons,
with the search's own fit function and stopping rule. That is 20 fits. None reads a test year,
2006 to 2013.

| Step | Train | Stop on | Score |
|---|---|---|---|
| 1 | 2002 | 2003 | 2004 |
| 2 | 2002 and 2003 | 2004 | 2005 |

**What they are set beside.** The second pass of the search holds the stored and the chosen setting
under the same seeds and steps (`reports/prediction/xgboost_tuning_trials.jsonl`). Those fits are
read and not made again.

**The reading.** The mean log loss over the five seeds and the two steps, which is the search's own
score. AUC, Brier and PR-AUC stand beside it and decide nothing.

**The rule, for each horizon.**

- The lead of the chosen settings is the mean log loss of the single change minus that of the chosen
  settings.
- The spread of a setting is the largest minus the smallest, over the five seeds, of its mean log
  loss over the two steps.
- The single change is **level** if the lead is not wider than the larger of the spreads of these
  two settings. A single change that is ahead has a lead below zero and is level.
- The **candidate** for adoption is the single change if it is level, and the chosen settings if it
  is not.

**The freeze.** The candidates are written to `xgboost_adoption_candidates.json`, under
`reports/prediction/`, and committed before any fit of check 2. The code refuses to start check 2 if that file is not committed, or if it is not what the fits give.

## Check 2: the predictor's own path, on the test years

**The fits.** The three settings through `train.train()`, seed 0, on the rolling origin of the stored
run: for each test year y from 2006 to 2013, train on 2002 to y-2, stop on y-1, test on y. Both
horizons. That is 48 fits.

**The stopping rule is the predictor's own, unchanged:** 40 rounds without gain in the score that the
library logs on the stop year. That score differs from the model's own predictions on flights with
a category level that training never had. The rule stays because the question is whether the gain
reaches the predictor as it is really run, and one thing is changed at a time.

**The order.** First the 16 fits of the stored setting, then gate 0. Then the other two settings on
2006 for both horizons, then the estimate of the time. Then the rest.

**Gate 0.** The stored setting fitted again must give the scores of
`reports/prediction/rolling.json` in all 16 cells: the same number of trees, and AUC, PR-AUC and
Brier equal in every digit the file holds. If one cell differs, the run stops there and is reported
before any other fit of check 2 is made.

### What is judged

For each horizon, the candidate frozen by check 1 against the stored setting, both on this path.

- A gain in AUC counts where it is wider than the spread of that cell. A loss in Brier counts where
  it is wider than the spread of that cell.
- The spread of a cell is that of the stored setting's five seeds as the search stored it, for each
  score, in `reports/prediction/xgboost_tuning.json`.
- **Criterion:** a gain in AUC in five or more of the eight years, and a loss in Brier in none.
- **Met:** the candidate is proposed to the owner for adoption at that horizon, as a separate
  recorded decision. **Not met:** the stored settings stay at that horizon.

The setting that is not the candidate is described beside it, with the same counts. It does not
choose.

### What is described, with no rule on it

For every setting in every cell:

- PR-AUC and log loss.
- The trees kept, and whether the fit ended within 40 rounds of its limit. A fit did if the rounds it
  grew are no more than 40 below the limit.
- The seconds of the fit.
- The Brier score against that of always answering the test year's share of late flights, s. That
  answer has a Brier score of s(1 - s). The reading is one minus the ratio of the two.
- The mean predicted risk minus the share s.
- The top of the ranking: the 5%, 10% and 20% of the test year's flights with the highest predicted
  risk. For each, the share of them that were late, the share of all late flights that they hold, and
  the first divided by s.

**How the top is cut.** The flights are those of the test year with a known target, in the order in
which the modelling table stores them. They are sorted by the model's predicted probability, from high
to low, with a stable sort: flights with the same probability keep the order of the table. The top p%
of n flights is the first ones of that order, as many as n times p over 100, rounded up to a whole
flight. The file of fits also keeps, for each cut, how many flights share the probability of the last
flight taken, and how many of those are inside. That shows how much the order of the table could
matter.

### The time

- Check 2 may take six hours on the clock at most.
- After the first test year of each horizon the whole is estimated. The seconds of a setting in 2006,
  scoring included, are multiplied by a growth: the seconds of all eight years over those of 2006, in
  the final fits of the search. The stored and the chosen setting each have their own growth there.
  The single change was not in those fits and takes the larger of the two.
- If the estimate is above six hours, the run stops and is reported. The limit is not raised here.

## What was known when this was written

- Every score of the search, its final fits on the test years included, and its reviewer's
  discussion.
- In the first pass of the search all 25 trials with one-hot splits ranked above all 24 trials drawn
  with the predictor's value, at both horizons.
- Two fits of the single change on test years. The diagnostics of the ladder made them by the
  predictor's own path with seed 0, for D-1 only, in 2008 and 2011
  (`reports/prediction/complexity_ladder_diagnostics.md`, reading G). Their test AUC was 0.7296 and
  0.7208, against 0.7276 and 0.7170 for the stored setting.

## Limits known in advance

- Check 2 has one seed on the predictor's path.
- The spreads come from fits under the search's stopping rule, and not under the predictor's.
- The test years have been read before for the stored and the chosen settings. Check 2 confirms on
  another path and is not a first reading.
- The single change has been fitted on a test year in two of the sixteen cells, D-1 2008 and D-1 2011,
  as stated above. In the other fourteen it never was.
- The choice between the two candidates rests on the search years only.
- Neighbouring test years share most of their training years, so the eight years are not eight
  independent readings.
- Nothing here concerns the article.

## Results

Not yet run.

## Discussion

A separate reviewer writes it.
