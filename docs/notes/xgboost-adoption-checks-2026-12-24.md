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

Read from `reports/prediction/xgboost_adoption.json`, which the module wrote. The page
`reports/prediction/xgboost_adoption.md` has every table that the protocol names. This section
gives readings and no interpretation.

### Check 1 and the candidates

Means over five seeds and the scored years 2004 and 2005.

| horizon | setting | log loss | spread | AUC | PR-AUC | Brier | trees kept |
|---|---|---|---|---|---|---|---|
| D-1 | stored, `trial-00` | 0.47997 | 0.00104 | 0.7274 | 0.4226 | 0.1563 | 58 to 102 |
| D-1 | single change | 0.47132 | 0.00143 | 0.7388 | 0.4552 | 0.1528 | 60 to 228 |
| D-1 | chosen, `trial-18` | 0.46888 | 0.00022 | 0.7407 | 0.4616 | 0.1518 | 207 to 777 |
| H-1 | stored, `trial-00` | 0.40569 | 0.00133 | 0.8102 | 0.6352 | 0.1274 | 63 to 141 |
| H-1 | single change | 0.39746 | 0.00083 | 0.8183 | 0.6503 | 0.1246 | 125 to 354 |
| H-1 | chosen, `trial-11` | 0.39553 | 0.00093 | 0.8207 | 0.6541 | 0.1239 | 377 to 827 |

| horizon | lead of the chosen | larger spread | single change is level | candidate |
|---|---|---|---|---|
| D-1 | +0.00244 | 0.00143 | no | chosen |
| H-1 | +0.00194 | 0.00093 | no | chosen |

The single change is not level at either horizon. The candidate is the chosen settings at both. The
candidates were committed at `b68ad2d`, before any fit of check 2.

### Gate 0

The stored setting fitted again gives the trees, the AUC, the PR-AUC and the Brier score of
`reports/prediction/rolling.json` in every digit in all 16 cells.

### Check 2: the counts and the criterion

One seed on the predictor's own path, against the stored setting on the same path. A gain or a loss
is wider than the spread of the stored setting's five seeds in the search.

| horizon | setting | role | score | gain | within | loss |
|---|---|---|---|---|---|---|
| D-1 | single change | beside it | AUC | 6 of 8 | 1 of 8 | 1 of 8 |
| D-1 | single change | beside it | Brier | 5 of 8 | 2 of 8 | 1 of 8 |
| D-1 | chosen | candidate | AUC | 7 of 8 | 1 of 8 | 0 of 8 |
| D-1 | chosen | candidate | Brier | 7 of 8 | 1 of 8 | 0 of 8 |
| H-1 | single change | beside it | AUC | 5 of 8 | 2 of 8 | 1 of 8 |
| H-1 | single change | beside it | Brier | 5 of 8 | 2 of 8 | 1 of 8 |
| H-1 | chosen | candidate | AUC | 7 of 8 | 1 of 8 | 0 of 8 |
| H-1 | chosen | candidate | Brier | 7 of 8 | 1 of 8 | 0 of 8 |

| horizon | candidate | criterion |
|---|---|---|
| D-1 | chosen | met |
| H-1 | chosen | met |

The differences to the stored setting over the eight years. Positive is better in every score.
PR-AUC and log loss have no rule.

| horizon | setting | score | above zero | smallest | mean | largest |
|---|---|---|---|---|---|---|
| D-1 | single change | AUC | 7 of 8 | -0.0166 | +0.0017 | +0.0057 |
| D-1 | single change | PR-AUC | 7 of 8 | -0.0167 | +0.0068 | +0.0140 |
| D-1 | single change | Brier | 7 of 8 | -0.0030 | +0.0007 | +0.0027 |
| D-1 | single change | log loss | 7 of 8 | -0.0096 | +0.0018 | +0.0068 |
| D-1 | chosen | AUC | 8 of 8 | +0.0028 | +0.0062 | +0.0114 |
| D-1 | chosen | PR-AUC | 8 of 8 | +0.0070 | +0.0137 | +0.0212 |
| D-1 | chosen | Brier | 8 of 8 | +0.0007 | +0.0022 | +0.0052 |
| D-1 | chosen | log loss | 8 of 8 | +0.0017 | +0.0055 | +0.0115 |
| H-1 | single change | AUC | 7 of 8 | -0.0034 | +0.0024 | +0.0077 |
| H-1 | single change | PR-AUC | 7 of 8 | -0.0058 | +0.0039 | +0.0143 |
| H-1 | single change | Brier | 6 of 8 | -0.0022 | +0.0006 | +0.0024 |
| H-1 | single change | log loss | 6 of 8 | -0.0061 | +0.0019 | +0.0073 |
| H-1 | chosen | AUC | 7 of 8 | -0.0002 | +0.0044 | +0.0090 |
| H-1 | chosen | PR-AUC | 7 of 8 | -0.0034 | +0.0067 | +0.0177 |
| H-1 | chosen | Brier | 7 of 8 | -0.0008 | +0.0013 | +0.0032 |
| H-1 | chosen | log loss | 7 of 8 | -0.0015 | +0.0040 | +0.0084 |

### AUC, cell by cell

| horizon | test year | stored | single change | chosen | single change better by | chosen better by | spread | reading, single change | reading, chosen |
|---|---|---|---|---|---|---|---|---|---|
| D-1 | 2006 | 0.7292 | 0.7126 | 0.7378 | -0.0166 | +0.0086 | 0.0046 | loss | gain |
| D-1 | 2007 | 0.7400 | 0.7439 | 0.7514 | +0.0039 | +0.0114 | 0.0010 | gain | gain |
| D-1 | 2008 | 0.7276 | 0.7296 | 0.7322 | +0.0021 | +0.0046 | 0.0014 | gain | gain |
| D-1 | 2009 | 0.7326 | 0.7383 | 0.7377 | +0.0057 | +0.0051 | 0.0015 | gain | gain |
| D-1 | 2010 | 0.7250 | 0.7302 | 0.7304 | +0.0052 | +0.0053 | 0.0057 | within | within |
| D-1 | 2011 | 0.7170 | 0.7208 | 0.7198 | +0.0037 | +0.0028 | 0.0017 | gain | gain |
| D-1 | 2012 | 0.7180 | 0.7227 | 0.7224 | +0.0048 | +0.0044 | 0.0017 | gain | gain |
| D-1 | 2013 | 0.7175 | 0.7225 | 0.7248 | +0.0049 | +0.0072 | 0.0007 | gain | gain |
| H-1 | 2006 | 0.8238 | 0.8204 | 0.8237 | -0.0034 | -0.0002 | 0.0016 | loss | within |
| H-1 | 2007 | 0.8235 | 0.8276 | 0.8299 | +0.0041 | +0.0065 | 0.0021 | gain | gain |
| H-1 | 2008 | 0.7924 | 0.7946 | 0.7961 | +0.0021 | +0.0037 | 0.0028 | within | gain |
| H-1 | 2009 | 0.7903 | 0.7981 | 0.7993 | +0.0077 | +0.0090 | 0.0026 | gain | gain |
| H-1 | 2010 | 0.7928 | 0.7932 | 0.7964 | +0.0003 | +0.0036 | 0.0019 | within | gain |
| H-1 | 2011 | 0.7781 | 0.7800 | 0.7809 | +0.0019 | +0.0028 | 0.0011 | gain | gain |
| H-1 | 2012 | 0.7673 | 0.7703 | 0.7713 | +0.0031 | +0.0040 | 0.0008 | gain | gain |
| H-1 | 2013 | 0.7578 | 0.7613 | 0.7637 | +0.0035 | +0.0059 | 0.0011 | gain | gain |

### Brier, cell by cell

| horizon | test year | stored | single change | chosen | single change better by | chosen better by | spread | reading, single change | reading, chosen |
|---|---|---|---|---|---|---|---|---|---|
| D-1 | 2006 | 0.1898 | 0.1927 | 0.1846 | -0.0030 | +0.0052 | 0.0021 | loss | gain |
| D-1 | 2007 | 0.2064 | 0.2037 | 0.2015 | +0.0027 | +0.0050 | 0.0020 | gain | gain |
| D-1 | 2008 | 0.1791 | 0.1785 | 0.1766 | +0.0006 | +0.0024 | 0.0013 | within | gain |
| D-1 | 2009 | 0.1408 | 0.1395 | 0.1395 | +0.0013 | +0.0013 | 0.0004 | gain | gain |
| D-1 | 2010 | 0.1599 | 0.1587 | 0.1586 | +0.0012 | +0.0013 | 0.0022 | within | within |
| D-1 | 2011 | 0.1631 | 0.1624 | 0.1624 | +0.0008 | +0.0007 | 0.0004 | gain | gain |
| D-1 | 2012 | 0.1501 | 0.1490 | 0.1493 | +0.0011 | +0.0008 | 0.0003 | gain | gain |
| D-1 | 2013 | 0.1233 | 0.1222 | 0.1220 | +0.0011 | +0.0013 | 0.0001 | gain | gain |
| H-1 | 2006 | 0.1473 | 0.1495 | 0.1481 | -0.0022 | -0.0008 | 0.0015 | loss | within |
| H-1 | 2007 | 0.1679 | 0.1654 | 0.1647 | +0.0024 | +0.0032 | 0.0011 | gain | gain |
| H-1 | 2008 | 0.1536 | 0.1531 | 0.1516 | +0.0005 | +0.0019 | 0.0010 | within | gain |
| H-1 | 2009 | 0.1243 | 0.1221 | 0.1216 | +0.0022 | +0.0027 | 0.0010 | gain | gain |
| H-1 | 2010 | 0.1384 | 0.1385 | 0.1376 | -0.0000 | +0.0008 | 0.0007 | within | gain |
| H-1 | 2011 | 0.1437 | 0.1432 | 0.1430 | +0.0004 | +0.0007 | 0.0004 | gain | gain |
| H-1 | 2012 | 0.1353 | 0.1345 | 0.1342 | +0.0008 | +0.0011 | 0.0003 | gain | gain |
| H-1 | 2013 | 0.1128 | 0.1122 | 0.1118 | +0.0007 | +0.0010 | 0.0003 | gain | gain |

### What is described, with no rule on it

PR-AUC and log loss by cell are on the page.

**The Brier score against the year's share.** One minus the ratio of the Brier score to that of
always answering the test year's share of late flights.

| horizon | test year | stored | single change | chosen |
|---|---|---|---|---|
| D-1 | 2006 | +0.0993 | +0.0851 | +0.1238 |
| D-1 | 2007 | +0.1469 | +0.1583 | +0.1675 |
| D-1 | 2008 | +0.1235 | +0.1263 | +0.1354 |
| D-1 | 2009 | +0.1363 | +0.1442 | +0.1444 |
| D-1 | 2010 | +0.1180 | +0.1248 | +0.1251 |
| D-1 | 2011 | +0.1190 | +0.1232 | +0.1227 |
| D-1 | 2012 | +0.1097 | +0.1160 | +0.1145 |
| D-1 | 2013 | +0.0955 | +0.1037 | +0.1052 |
| H-1 | 2006 | +0.3007 | +0.2905 | +0.2971 |
| H-1 | 2007 | +0.3064 | +0.3165 | +0.3196 |
| H-1 | 2008 | +0.2483 | +0.2507 | +0.2577 |
| H-1 | 2009 | +0.2373 | +0.2511 | +0.2541 |
| H-1 | 2010 | +0.2365 | +0.2362 | +0.2409 |
| H-1 | 2011 | +0.2241 | +0.2264 | +0.2277 |
| H-1 | 2012 | +0.1977 | +0.2022 | +0.2043 |
| H-1 | 2013 | +0.1721 | +0.1769 | +0.1795 |

**The level.** The mean predicted risk minus the test year's share of late flights.

| horizon | test year | stored | single change | chosen |
|---|---|---|---|---|
| D-1 | 2006 | -0.0774 | -0.0784 | -0.0678 |
| D-1 | 2007 | -0.0632 | -0.0544 | -0.0576 |
| D-1 | 2008 | +0.0380 | +0.0403 | +0.0282 |
| D-1 | 2009 | +0.0126 | +0.0024 | +0.0064 |
| D-1 | 2010 | -0.0219 | -0.0236 | -0.0287 |
| D-1 | 2011 | +0.0024 | +0.0064 | +0.0043 |
| D-1 | 2012 | +0.0144 | +0.0137 | +0.0162 |
| D-1 | 2013 | +0.0107 | +0.0064 | +0.0096 |
| H-1 | 2006 | -0.0486 | -0.0582 | -0.0514 |
| H-1 | 2007 | -0.0431 | -0.0375 | -0.0403 |
| H-1 | 2008 | +0.0197 | +0.0239 | +0.0169 |
| H-1 | 2009 | +0.0039 | -0.0015 | -0.0028 |
| H-1 | 2010 | -0.0273 | -0.0342 | -0.0294 |
| H-1 | 2011 | -0.0021 | -0.0007 | -0.0012 |
| H-1 | 2012 | +0.0098 | +0.0087 | +0.0082 |
| H-1 | 2013 | +0.0060 | +0.0042 | +0.0049 |

**The top of the ranking.** The first 10% of the flights. `late` is the share of them that were late,
`held` the share of all late flights that they hold, and `times` the first divided by the year's
share. The page has the same table for the first 5% and 20%.

| horizon | test year | share late | late, stored | late, single change | late, chosen | held, stored | held, single change | held, chosen | times, stored | times, single change | times, chosen |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D-1 | 2006 | 0.3017 | 0.6172 | 0.6007 | 0.6514 | 0.2046 | 0.1991 | 0.2159 | 2.05 | 1.99 | 2.16 |
| D-1 | 2007 | 0.4106 | 0.7446 | 0.7564 | 0.7717 | 0.1814 | 0.1842 | 0.1879 | 1.81 | 1.84 | 1.88 |
| D-1 | 2008 | 0.2862 | 0.6243 | 0.6388 | 0.6378 | 0.2182 | 0.2232 | 0.2229 | 2.18 | 2.23 | 2.23 |
| D-1 | 2009 | 0.2051 | 0.5533 | 0.5594 | 0.5629 | 0.2698 | 0.2728 | 0.2745 | 2.70 | 2.73 | 2.75 |
| D-1 | 2010 | 0.2379 | 0.5610 | 0.5749 | 0.5768 | 0.2358 | 0.2417 | 0.2425 | 2.36 | 2.42 | 2.42 |
| D-1 | 2011 | 0.2454 | 0.5739 | 0.5756 | 0.5768 | 0.2339 | 0.2346 | 0.2351 | 2.34 | 2.35 | 2.35 |
| D-1 | 2012 | 0.2147 | 0.5196 | 0.5277 | 0.5242 | 0.2420 | 0.2458 | 0.2442 | 2.42 | 2.46 | 2.44 |
| D-1 | 2013 | 0.1628 | 0.4264 | 0.4364 | 0.4393 | 0.2619 | 0.2681 | 0.2698 | 2.62 | 2.68 | 2.70 |
| H-1 | 2006 | 0.3017 | 0.9056 | 0.9105 | 0.9078 | 0.3002 | 0.3018 | 0.3009 | 3.00 | 3.02 | 3.01 |
| H-1 | 2007 | 0.4106 | 0.9716 | 0.9720 | 0.9725 | 0.2366 | 0.2367 | 0.2369 | 2.37 | 2.37 | 2.37 |
| H-1 | 2008 | 0.2862 | 0.8239 | 0.8332 | 0.8387 | 0.2879 | 0.2912 | 0.2931 | 2.88 | 2.91 | 2.93 |
| H-1 | 2009 | 0.2051 | 0.6909 | 0.7070 | 0.7125 | 0.3369 | 0.3448 | 0.3475 | 3.37 | 3.45 | 3.47 |
| H-1 | 2010 | 0.2379 | 0.7417 | 0.7463 | 0.7470 | 0.3118 | 0.3137 | 0.3140 | 3.12 | 3.14 | 3.14 |
| H-1 | 2011 | 0.2454 | 0.7327 | 0.7343 | 0.7362 | 0.2986 | 0.2993 | 0.3000 | 2.99 | 2.99 | 3.00 |
| H-1 | 2012 | 0.2147 | 0.6505 | 0.6549 | 0.6567 | 0.3030 | 0.3051 | 0.3059 | 3.03 | 3.05 | 3.06 |
| H-1 | 2013 | 0.1628 | 0.5282 | 0.5331 | 0.5373 | 0.3244 | 0.3275 | 0.3300 | 3.24 | 3.27 | 3.30 |

In 61 of the 144 cuts the last probability taken is shared by flights that were left out. At most 8
flights share it.

**The trees and the seconds.** No fit ended within 40 rounds of its limit of trees.

| horizon | test year | trees, stored | trees, single change | trees, chosen | seconds, stored | seconds, single change | seconds, chosen |
|---|---|---|---|---|---|---|---|
| D-1 | 2006 | 64 | 119 | 266 | 12.0 | 17.3 | 30.2 |
| D-1 | 2007 | 51 | 53 | 198 | 16.7 | 13.2 | 28.8 |
| D-1 | 2008 | 78 | 89 | 617 | 18.7 | 19.1 | 83.1 |
| D-1 | 2009 | 94 | 103 | 316 | 25.3 | 25.3 | 60.0 |
| D-1 | 2010 | 121 | 127 | 561 | 34.1 | 33.7 | 114.2 |
| D-1 | 2011 | 103 | 134 | 329 | 44.3 | 43.7 | 93.3 |
| D-1 | 2012 | 258 | 259 | 470 | 108.6 | 80.9 | 145.4 |
| D-1 | 2013 | 314 | 458 | 716 | 124.7 | 145.7 | 239.3 |
| H-1 | 2006 | 63 | 127 | 238 | 12.5 | 21.5 | 34.6 |
| H-1 | 2007 | 50 | 83 | 239 | 15.1 | 16.8 | 40.9 |
| H-1 | 2008 | 108 | 181 | 454 | 24.9 | 31.7 | 81.3 |
| H-1 | 2009 | 204 | 196 | 685 | 43.3 | 41.4 | 141.1 |
| H-1 | 2010 | 150 | 495 | 1073 | 42.3 | 103.0 | 233.1 |
| H-1 | 2011 | 153 | 179 | 703 | 64.4 | 54.2 | 212.3 |
| H-1 | 2012 | 257 | 573 | 960 | 98.0 | 167.6 | 333.2 |
| H-1 | 2013 | 365 | 711 | 1251 | 144.4 | 239.6 | 491.2 |

### The time

| check | fits | minutes fitting | minutes with scoring | minutes on the clock |
|---|---|---|---|---|
| 1 | 20 | 2.5 | 2.8 | 2.8 |
| 2 | 48 | 70.8 | 72.1 | 72.8 |

After the first test year check 2 was estimated at 1.67 hours. The limit was six.

### Departures

None from the protocol. Two notes on the code:

1. Three functions of `src/airline_delays/prediction/xgboost_tuning.py` took one optional argument each,
   so that this module could use them: `make` and `_batch`, which now take the function that makes a
   fit, and `clock`, which now takes the names of the stages to time. Without the argument they do what
   they did, and the report of the search, written again, is the same.
2. After the fits one blank line was added to the page of readings. The page was written again from
   the stored fits, and `xgboost_adoption.json` is the same.

## Discussion

**[Extension]** Written on 2026-12-24 by the data science reviewer of these checks, from the protocol,
the code and the stored files. No model was fitted for it. What the reviewer concludes comes after the
words "My reading".

Unless another file is named, the numbers are in `reports/prediction/xgboost_adoption.md`. "The search"
is the pilot of `docs/notes/xgboost-tuning-2026-12-24.md`, and its numbers are in
`reports/prediction/xgboost_tuning.md`.

### The short answer

- **The rule was applied as written, and it yields the chosen settings at both horizons.** I
  recomputed the candidates, the counts and gate 0 from the file of fits and found no error.
- **The gain reaches the predictor's own path in full.** With seed 0, the chosen settings give the same
  model scores there as in the search, in all 16 cells and in every digit.
- **For the same reason, check 2 is not new evidence of the gain.** It shows that the gain survives the
  change of path. It does not show the gain a second time.
- **One-hot splits alone bring most of the gain on the search years, and less of it on the test years.**

### Was the protocol followed

**The files.** The commits are in the order promised: protocol, code, candidates, results. Check 2
started at commit `b68ad2d`, which holds the candidates, and its fits were made in the stated order.
Nothing above "Results" has changed since the first commit. All 16 cells of gate 0 are equal.

**My reading.** I found no rule changed after a result. Git shows when a file was committed and not
when it was written, so it proves the order of the commits and no more. Three features of the design
limit what the checks can show: the search years were used twice, the test years were already read,
and check 2 has one seed. Each is taken up below.

### Check 1: is one change enough

**The files.** The single change is not level at either horizon. The chosen settings lead by 0.00244
at D-1, where the larger spread is 0.00143, and by 0.00194 at H-1, where it is 0.00093.

It still covers most of the distance from the stored setting. In log loss it brings 0.00865 of 0.01109
at D-1, about 78%, and 0.00823 of 0.01016 at H-1, about 81%. These are differences between the log
losses under "Results".

**The rule is sound for its purpose.** It favours the simpler option, since a lead inside the noise of
five seeds counts as level. It was fixed before the fits. It has two weaknesses:

- **The comparison leans towards the chosen settings.** They were picked for having the lowest log loss
  on these same years and seeds. The single change was not picked that way. Part of the lead may be
  that advantage, and the files cannot say how much.
- **At D-1 the lead comes from one year.** `xgboost_adoption_fits.jsonl` and
  `xgboost_tuning_trials.jsonl` hold the five seeds of each year:

| horizon | scored year | log loss, single change | log loss, chosen | the two ranges |
|---|---|---|---|---|
| D-1 | 2004 | 0.4372 to 0.4384 | 0.4378 to 0.4382 | overlap |
| D-1 | 2005 | 0.5033 to 0.5059 | 0.4995 to 0.5001 | apart |
| H-1 | 2004 | 0.3648 to 0.3654 | 0.3639 to 0.3651 | overlap |
| H-1 | 2005 | 0.4291 to 0.4308 | 0.4260 to 0.4274 | apart |

**On the test years**, which do not choose, the single change is worth less. Its mean gain in AUC is
+0.0017 against +0.0062 at D-1, and +0.0024 against +0.0044 at H-1. The D-1 mean is pulled down by one
cell, 2006, where the single change is 0.0166 behind the stored setting. At D-1 it is ahead of the
chosen settings in 2009, 2011 and 2012. At H-1 it is behind them in all eight years. Taken as a
candidate it would have failed the criterion at both horizons, because its Brier score is a loss in
2006.

**My reading.** On the search years one-hot splits bring most of the gain. The other settings add
something, steadily at H-1 and unevenly at D-1. They may also protect against a bad year such as 2006,
but that rests on one fit in each cell.

### Check 2: does the gain reach the predictor

**The files.** The candidate gains in AUC in seven of eight years at each horizon and loses in Brier in
none. The criterion is met at both. The mean gains in AUC sit close to those of the search:

| horizon | search, mean of five seeds | here, one seed |
|---|---|---|
| D-1 | +0.0065 | +0.0062 |
| H-1 | +0.0042 | +0.0044 |

**What lies behind the agreement.** I set each fit here beside the fit with seed 0 in the search's file.

- **Chosen settings:** the trees and every score are identical in 16 of 16 cells.
- **Stored setting:** they are identical in 11 of 16. The other five are the cells that the search's own
  gate 0 listed. There the library's score lets the stored setting grow longer, as in D-1 2012, with
  258 trees and not 143.

So, with this seed, the two stopping rules end at the same tree for the chosen settings, and sometimes another one for the
stored setting. The choice of rule can be left as it is. I cannot say from the files why only one
setting is touched, nor whether other seeds would behave the same.

**The status of this evidence.** The stored setting's scores were already in `rolling.json`, and gate 0
requires them to repeat. The chosen settings' scores turned out to be already in the search's file. The
only judged scores new to the repository are those of the single change, in fourteen cells. The question
of check 2, whether the gain survives the predictor's rule, had an open answer and now has a clear one.
The question of whether the gain is real rests where it did, on the search and its five seeds.

**One seed against a spread of five.** The spread is the range of the stored setting's seeds on the
other path. The search compared two means with it. Here two single fits are compared, and these move
more. A "gain" here is therefore a weaker statement than the same word in the search.

- It allows this: the differences are of the size the search found, and no cell contradicts it. All
  fourteen AUC gains are also wider than the spread of the chosen settings in the search.
- It does not allow a claim about any one cell. H-1 2008 is "within" in the search and a "gain" here.
  The chosen model is the same one. Only the averaging over seeds has gone. The step from six gains to
  seven at H-1 is not an improvement.

### The cells that are not gains

- **D-1 2010 is "within" in AUC and in Brier.** The difference in AUC, +0.0053, is like that of other
  years. The spread is the widest of all, 0.0057, because the stored setting is unstable there. In the
  search every seed of the chosen settings was above every seed of the stored one. I read it as a
  probable gain that the rule cannot confirm.
- **H-1 2006 is the one cell where the candidate is behind, in all four scores.** AUC is -0.0002 and
  Brier -0.0008, both "within". PR-AUC is -0.0034. No rule reads PR-AUC here, but the search's spread for
  that cell is 0.0024, and there it was a loss. This is the same model as in the search, so it is the
  same warning and not a second one. It should be stated beside the H-1 result.

### What matters to someone who uses the predictor

**The top of the list gets a little better.** Among the 10% of flights with the highest risk, the share
that were late is higher with the chosen settings in all 16 cells.

| horizon | smallest step | largest step | 2013 |
|---|---|---|---|
| D-1 | 0.5739 to 0.5768, in 2011 | 0.6172 to 0.6514, in 2006 | 0.4264 to 0.4393 |
| H-1 | 0.9716 to 0.9725, in 2007 | 0.6909 to 0.7125, in 2009 | 0.5282 to 0.5373 |

In 2013 that is about 13 more late flights in every 1000 flagged the day before, and about 9 with the
inbound delay known. The exception is again H-1 2006, where the first 5% and the first 20% are slightly
worse. Ties cannot matter, since at most 8 flights share a cut. This is the most useful reading for
practice. It has no spread, so small steps should not be read one by one.

**The scores agree.** PR-AUC and log loss improve in every year at D-1 and in all but 2006 at H-1. The
Brier skill, the improvement over always answering the year's late share, goes in 2013 from 0.0955 to
0.1052 at D-1 and from 0.1721 to 0.1795 at H-1. The step is small beside what the inbound delay brings.

**The level of the probabilities is not repaired.** In 2006 the chosen settings predict on average 0.0678
too little at D-1, and 0.0514 at H-1. At D-1 they are further from the late share than the stored
setting in 2010, 2011 and 2012, and at H-1 in 2006 and 2010. Anyone who needs the risk as a number, and
not as an order, still has to correct it for the year.

**The cost is real and bearable.** The longest fit takes 491.2 seconds and not 144.4. No fit ended near
its limit of trees. The higher limit is part of the setting: H-1 2013 kept 1251 trees, more than the
stored limit of 1200. The size of the model was not measured.

### What an adoption must carry

- **The whole setting.** One set of values for each horizon, with the limit of 3000 trees. The code now
  holds one set for both. The stopping rule stays.
- **The old values under a name of their own.** The code of the ladder, of the search and of these checks
  reads `DEFAULT_PARAMS` and `rolling.json` as "the stored setting". If both are overwritten in place, a
  report written again would call the new setting the stored one.
- **Everything made from the run, produced again together:** the rolling and the fixed split, the
  calibration, the importance of the features, the results page, the exhibits, the summary, and each page
  that quotes them.
- **A decision on the other targets.** The fixed split also fits delays above 30 minutes, departures and
  cancellations with the same settings. None of them was tested. Keep the old values there until they are.

### Limits

- The eight years share most of their training rows, and both horizons score the same flights. "Seven of
  eight" is a count and not a probability.
- The range of seeds measures the noise of the fit. How much the gain would move with other days of the
  same year is still unknown.
- The test years have now been read several times. They can describe the adopted predictor. They can no
  longer choose between settings.

## Recommendation

**The rule fixed in the protocol yields the chosen settings at both horizons:** `trial-18` for D-1 and
`trial-11` for H-1. The criterion is met at both, so the protocol proposes them to the owner. The
decision is his.

**I see no reason in the evidence not to follow the rule.** I am confident for D-1. I am a little less
confident for H-1, because of 2006. The strongest argument against is simplicity: the single change is
one line and brings most of the gain on the search years. It was not level there, and on the test years
it would not have met the criterion.

An adoption should be recorded as a separate decision, with these statements:

1. The settings were chosen on 2002 to 2005. The evidence for the gain is the search, with five seeds.
   Check 2 shows that it holds under the predictor's own code, with one seed.
2. The mean gain in AUC on that path is +0.0062 at D-1 and +0.0044 at H-1.
3. In H-1 2006 the new settings are behind in all four scores.
4. The decision covers `late15_arr` only.
5. The new scores come from test years that were read before the decision.

**What must not be claimed in any case:**

- That these are the best settings, or that check 2 is an independent confirmation.
- That one-hot splits, or any other single setting, explain the whole gain.
- That boosted trees beat linear models in general. In D-1 2008 the linear model of the ladder has an AUC
  of 0.7372 (`reports/prediction/complexity_ladder.md`), and the chosen settings have 0.7322.
- That the probabilities are right in level.
- That the gain holds for other targets, or for years after 2013.
- Anything about the article, which asks another question.

**Added 2026-12-24.** The chosen settings were adopted for `late15_arr`, by ADR-0035 in `DECISIONS.md`.
