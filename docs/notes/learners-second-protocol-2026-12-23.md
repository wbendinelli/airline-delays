# Other learners under the same rolling origin: the second protocol

**[Extension]** A pilot on the flight-level predictor, not on the article. It reads nothing
of the article's estimates. This page is a protocol. It is committed before the code that
runs it and before any fit it asks for. Results are added under the heading "Results", and
nothing above that heading changes once the first fit has started.

Date of the protocol: 2026-12-23.

## Why there is a second protocol

The first one is the note beside this one, of the same date, titled "Other learners under the
same rolling origin: does one beat the predictor's XGBoost?". It stopped at its gate 0. XGBoost
did not reproduce the stored run, so no other learner was fitted. The addendum of that note
gives the cause: the stored run and the pilot had read two different builds of the modelling
table. The table now repeats and carries a digest (ADR-0033), a record repeated in every
field is kept once (ADR-0034), and the stored run was fitted again on that table. The
comparison can now start from a reference that the present code should reproduce exactly.

## What is asked

The question is the one of the first protocol. The predictor fits one learner, XGBoost, with
one hand-set configuration in every fold (`src/airline_delays/prediction/train.py`). Under
the same rolling origin, the same features and the same absence of tuning, does LightGBM,
CatBoost or TabM predict late arrivals better than that XGBoost, by more than XGBoost
differs from itself when only its random seed changes?

## The reference

The stored run of the predictor as main holds it at commit `22abdfd`:
`reports/prediction/rolling.json`, with the description of its table in
`reports/prediction/dataset.json`. The run itself records the commit `1f15d80`, the branch
commit it was made on.

The table is identified by its digest, not by its date or its folder:

- `table_sha256`: `270bb0bb2bff30f81f6011b61b57588b7d2a5d8bb5b7a89336480cf84177f0fb`
- rows: 10,177,300

Inside `data/derived/ml/`, `shasum -a 256 year=*/part-0.parquet | shasum -a 256` prints the
same digest. `uv run airline-delays predict-dataset` builds the table from `data/staged/`.

The digest is written in the code of the comparison. If a later commit changes the stored run
or the table, this protocol does not follow it: the code refuses to run.

## Design

**Target.** `late15_arr`, an arrival more than 15 minutes late.

**Horizons.** The day before (D-1), with 46 features, and inbound delay known (H-1), with 49.

**Folds.** Two of the eight of the stored run, the first and the last:

| Fold | Training years | Validation year | Test year |
|---|---|---|---|
| `rolling_2006` | 2002 to 2004 | 2005 | 2006 |
| `rolling_2013` | 2002 to 2011 | 2012 | 2013 |

Two folds and two horizons make four cells.

**Learners.** XGBoost is the reference. LightGBM, CatBoost and TabM are the candidates.

**Seeds.** 0 to 4 for every learner. The seed sets every random stream the learner has: row
and column sampling for the tree learners, initialisation and batch order for TabM. Seed 0 is
the `random_state` of the stored run.

**Settings. No learner is tuned.** The reference has one configuration and no search, so the
candidates get none either.

| Control | XGBoost | LightGBM | CatBoost |
|---|---|---|---|
| trees, at most | 1200 | 1200 | 1200 |
| rounds without improvement of the validation log loss | 40 | 40 | 40 |
| learning rate | 0.08 | 0.08 | 0.08 |
| depth | 7 | 7, with 127 leaves | 7 |
| row sampling per tree | 0.8 | 0.8 | 0.8 |
| column sampling | 0.8 per tree | 0.8 per tree | 0.8 per level |
| L2 penalty | 1.0 | 1.0 | 1.0 |
| minimum child weight | 20 | 20 | no such control |
| bins | 128 | 128 | 128 (127 borders) |
| categories | native, one-hot up to 4 levels | the library's own handling | the library's own handling |

Every other control stays at the library's default. The XGBoost column is read by the code
from the predictor, not copied.

**TabM.** The default model of the library's README, version 0.0.3: `TabM.make` with the arch
`tabm`, k of 32, three blocks of 512, dropout 0.1, no embeddings of numeric features,
categories one-hot. AdamW with learning rate 0.002 and weight decay 0.0003, and no gradient
clipping. Batch size 4096, at most 30 epochs, and a stop after 3 epochs without improvement
of the validation log loss. Every feature that is not categorical is standardised on the
training years only, the 0/1 flags included. A missing number takes the mean of the training
years, with no indicator column. A missing category is a level of its own.

**Threads.** 8 for every learner.

**Scores.** AUC, PR-AUC and Brier score on the test year, by the predictor's own evaluation
code. The seconds of a fit cover the learner's own preparation of the data and its training,
and neither reading the table nor scoring.

**Order.** Fits run one at a time, each in a process of its own, with no other job on the
machine: gate 0; the remaining seeds of XGBoost; LightGBM; CatBoost; TabM. TabM runs seed 0
in the four cells first, then seed 1 in the four cells, and so on.

**Budget of TabM.** One fit may train for at most 75 minutes. A fit that reaches the cap drops
the epoch under way and is scored at its best finished epoch. It is marked as capped and
counts as a completed seed. A fit with no finished epoch has no score. All of TabM may use 4
hours, counting reading, training and scoring. A fit not started by then is not run, and one
that has started runs to its own cap, so the total can pass 4 hours by at most one fit.

**Environment.** The packages of the repository's lock, and LightGBM 4.7.0, CatBoost 1.2.10,
TabM 0.0.3 and torch 2.16.0 in an environment made for the pilot. The lock of the repository
does not change. XGBoost is 3.4.1 in both.

### What changed from the first protocol

| Item | First protocol | Here | Reason |
|---|---|---|---|
| reference | the stored run of 2026-09-05 | the stored run at `22abdfd` | the older one was fitted on a table that no longer exists |
| table | identified by its rows and date | identified by its digest, checked before any fit | rows and date did not show that two builds differed |
| gate 0 | within 0.002 AUC and 0.001 Brier | exact equality, and the number of trees too | on one table the fit repeats to every digit, so a tolerance would only hide a fault |
| open points | settled in "Readings" after the code | part of the design above | they were fixed before any candidate was fitted |
| interruption | results kept after each fit | the same, with the rules below | a stranger must be able to resume without a choice to make |
| outputs | `learner_benchmark` | `learner_benchmark_second` | the first outputs stay as the record of the first protocol |

The question, the folds, the horizons, the learners, the seeds, the settings, the budget, gate
1 and the decision rule are unchanged.

## What was known when this was written

1. **The reference at seed 0.** Its result on this table is known, because it is the stored
   run. These are the values of `reports/prediction/rolling.json`, digit by digit. The best
   round is counted from zero, so the trees kept are one more.

   | Fold | Horizon | AUC | Brier | Best round |
   |---|---|---|---|---|
   | `rolling_2006` | D-1 | 0.7292478836826837 | 0.1897585153902724 | 63 |
   | `rolling_2006` | H-1 | 0.8238364616929549 | 0.14731717183420867 | 62 |
   | `rolling_2013` | D-1 | 0.7175468216699793 | 0.12329555882575972 | 313 |
   | `rolling_2013` | H-1 | 0.7577630758757992 | 0.11284977593342987 | 364 |

2. **Earlier fits of the reference.** XGBoost at seed 0 had been fitted on earlier tables: the
   four fits of the first protocol, diagnostic fits made while the cause of its gate 0 was
   sought, and the stored runs that ADR-0033 and ADR-0034 replaced
   (`reports/prediction/run_comparison.md`).
3. **The candidates.** No candidate had been fitted on any modelling table of this
   repository. The tests fit them on the small fixture of `tests/fixtures/`, to check that the
   code runs, and assert nothing about their scores.
4. **The spread of the reference over its seeds** on this table was not known.

The first protocol recorded that its writer expected no candidate to pass gate 1. Nothing
since then bears on that.

## Gates

### Gate 0, the stored run is reproduced exactly

**Before any fit**, the code hashes the files of the table on the disk. It does not trust the
manifest beside them. Their digest, the digest in `reports/prediction/dataset.json` and the
digest written above must be one and the same. If they are not, no fit runs and gate 0 is not
read. The way out is to build the right table, not to change the digest.

**Then** XGBoost with seed 0 is fitted in the four cells through the comparison's own code.
Gate 0 passes when, in each of the four cells, three values equal the stored ones:

- the AUC on the test year;
- the Brier score on the test year;
- the best round, which fixes the number of trees.

**Equal means equal.** The two scores are 64-bit floating point numbers. The JSON files write
each with the shortest decimal text that reads back as the same number, up to 17 significant
digits. Equal means the same 64-bit number, which is the same text in both files, with no
rounding and no tolerance. A difference in the last digit does not pass. The best round is an
integer.

**If gate 0 does not pass**, nothing else runs and no comparison is read. The values are
reported as they are. The recorded fits are not repeated in search of a pass, and the gate is
not loosened: a new attempt needs a third protocol.

### Gate 1, a candidate beats the reference by more than the reference's own spread

Gate 1 has the rule of the first protocol. The arithmetic, in one cell:

1. Let $`A_s`$ and $`B_s`$ be the AUC and the Brier score of XGBoost with seed $`s`$, for
   $`s = 0, 1, 2, 3, 4`$. Seed 0 is the fit of gate 0.
2. The means are $`\bar{A} = (A_0 + A_1 + A_2 + A_3 + A_4)/5`$, and $`\bar{B}`$ in the same way.
3. The spreads are $`R_A = \max_s A_s - \min_s A_s`$ and $`R_B = \max_s B_s - \min_s B_s`$.
   They are ranges, not standard deviations.
4. Let $`\bar{a}`$ and $`\bar{b}`$ be the candidate's means over its own seeds.
5. The candidate passes in the cell when both hold:

```math
\bar{a} - \bar{A} > R_A \quad \text{and} \quad \bar{B} - \bar{b} > R_B
```

Both inequalities are strict, so a gain equal to the spread does not pass. The values are used
at full precision, and rounding happens only when a table is printed. The spread of the
candidate is reported and does not enter the rule. PR-AUC is reported and does not enter it.

A made-up example, with no measured number in it: if XGBoost's five AUCs run from 0.700 to
0.704 with mean 0.702, the spread is 0.004, and a candidate needs a mean AUC above 0.706. The
same must hold for the Brier score, where lower is better.

**A candidate passes gate 1 when it passes in all four cells.** LightGBM and CatBoost have no
reading in a cell until their five seeds are in. TabM is read over the seeds it completed, and
cannot pass unless seed 0 completed in all four cells.

### Decision rule

- **No candidate passes.** The result is recorded as it is, XGBoost stays, and the work on
  other learners stops with one paragraph.
- **A candidate passes.** It is fitted on all eight folds under the same settings, as a further
  pilot with its own protocol, before any change of learner is proposed. A change of learner
  is a decision and would need its own record.

## What would count against

- A candidate that passes in AUC and not in the Brier score, or in some cells only, does not
  pass.
- A candidate that wins by less than the reference's spread has not been told apart from a
  change of seed.
- No cell, seed, fold or horizon is added, dropped or repeated after a score is read, and no
  setting is changed. If one has to be, it is listed as a departure, and the affected learner
  has no reading of gate 1.

## Interruptions and errors

- Each fit is written to the results file, and to the disk, before the next one starts.
- The same command resumes a run. A recorded fit is never fitted again. A fit cut midway is
  not in the file and starts again from the beginning with the same seed.
- Time used by a TabM fit that was cut does not count against the 4 hours.
- On every start the code checks the digest of the table again, and refuses to add to a file
  whose first fits used another table or other versions of the libraries.
- A learner that stops with an error has no score in that cell. The error is reported. A repair
  of the code is a departure and is listed with its reason.

## Limits known in advance

- No tuning. A tuned candidate could do better, and so could a tuned XGBoost. The comparison
  is of matched settings, which is how the predictor is built.
- Two folds of eight and one target of five.
- The seeds measure the learner's own randomness. They do not measure how much the scores
  would move with another test year.
- They do not measure how much the scores move when the table is corrected either.
  `reports/prediction/run_comparison.md` shows what two corrections did to the reference at
  one seed. A gain of that size is a small gain, also where it passes gate 1.
- The spread is a range over five values. It is a rule fixed in advance, not a test with an
  error rate.
- TabM runs under a time cap on one laptop. A capped fit says what the learner reaches in that
  time on this machine, not what it could reach. If it trains on the laptop's graphics
  processor, another machine may not repeat its digits.
- Matching a control across libraries is approximate: the same number does not mean the same
  thing in each.
- Exact equality in gate 0 is asked on the machine and the library versions of the stored run.
  Another processor may differ in the last digits without a fault in the code.

## What is reported, and where

For each cell and learner: mean, smallest and largest AUC, PR-AUC and Brier score over the
seeds, the seconds per fit, the trees or epochs kept, and the reading of gate 1 with each gain
beside its spread. Gate 0 is reported cell by cell with every digit. Every departure from this
protocol is listed under its own heading, with its reason. The result is reported whichever
way it falls.

The outputs go to `reports/prediction/`, under names the first protocol did not use:

| File | What it holds |
|---|---|
| `learner_benchmark_second.jsonl` | one line for each fit as it ends, for each start with its conditions, and for each reading of gate 0 |
| `learner_benchmark_second.json` | the report, computed from the file above and nothing else |
| `learner_benchmark_second.md` | the same report as a page |

The three files named `learner_benchmark` are the record of the first protocol and are not
written again. The reading in words goes under "Results" below.

## How to run it

From the root of the repository, on the branch of the pilot, with the table built. `ENV` is the
folder of the environment with the candidates:

```bash
uv venv --python 3.12 ENV
uv export --frozen --no-emit-project --no-hashes > requirements-pilot.txt
uv pip install --python ENV/bin/python -r requirements-pilot.txt \
  lightgbm==4.7.0 catboost==1.2.10 tabm==0.0.3 torch==2.16.0
```

Gate 0, four fits:

```bash
PYTHONPATH=src ENV/bin/python -m airline_delays.prediction.learner_benchmark gate0
```

It ends with `gate 0 passes` and exit code 0, or with `gate 0 does not pass` and exit code 1.
If the table is not the right one it says so, fits nothing and ends with exit code 2.

The other 76 fits, which refuse to start unless gate 0 has passed, and then the report:

```bash
PYTHONPATH=src ENV/bin/python -m airline_delays.prediction.learner_benchmark grid
PYTHONPATH=src ENV/bin/python -m airline_delays.prediction.learner_benchmark report
```

The report is also written when gate 0 does not pass.

## Results

Closed on 2026-12-23 by the owner's decision, with 53 of the 80 fits recorded. The readings
are in `reports/prediction/learner_benchmark_second.md`, written from
`learner_benchmark_second.jsonl` and from nothing else.

- **Gate 0 passes.** The four cells equal the stored run in AUC, in Brier score and in the
  best round, to the last digit.
- **LightGBM does not pass gate 1.** It has its five seeds in the four cells. It passes in
  one, `rolling_2013` with the inbound delay known, and not in the other three.
- **CatBoost has no reading of gate 1.** Two of its four cells are complete, those of
  `rolling_2006`, and its mean AUC is below XGBoost's in both, by 0.004933 and by 0.008257.
- **The reference against itself.** XGBoost's spread over its five seeds runs from 0.001057
  to 0.007219 in AUC over the four cells. The gains of the two tree learners are of that
  size.
- **The protocol reads no outcome,** because the grid is not complete. XGBoost stays by the
  owner's decision, recorded under the departures below, and not by the decision rule.

### Departures from the protocol

1. **The grid was stopped** on 2026-12-23 at 20:06 UTC, during a CatBoost fit of
   `rolling_2013`, D-1. A fit cut midway is not recorded. CatBoost has 3 of its 5 seeds in
   that cell and none in `rolling_2013`, H-1. By the rule of this protocol a learner with a
   dropped cell has no reading of gate 1. Its two complete cells are reported as they are.
2. **TabM was not fitted.** No score of TabM exists on any modelling table of this
   repository.

The reason is one for both, and it is the owner's decision. It was taken after the readings
of LightGBM and of CatBoost's two complete cells had been shown to him, so it is not blind
to them. The three tree learners are one family, and CatBoost could no longer pass. A network
fitted at default settings under a time cap is not the comparison he wants: a network gets a
protocol of its own, with its training and its tuning designed first. No fit will be added
to this protocol.
