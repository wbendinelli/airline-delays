# Appendix A. Beyond the article: the flight-level delay predictor

This appendix leaves the route × month panel and goes down to the flight. By
the end of it, the reader knows what this repository's delay predictor
predicts, with what information at each of two horizons, how information
leakage was prevented and tested, how performance was evaluated year by year
from 2006 to 2013, and how much it costs to redo it. Nothing here is in
Bendinelli, Bettini & Oliveira (2016, *Transportation Research Part A* 85,
39-52, doi 10.1016/j.tra.2016.01.001): the article estimates an aggregate
panel; the predictor uses the same flight legs, the same universe (ADR-0002)
and the same definitions, and answers another question: will this flight be
delayed? Every number comes from `reports/summary.json` (block `prediction`)
or from `reports/prediction/*.json`, written by `airline-delays predict`; the
research note is `docs/notes/prediction.md` and the generated page is
`reports/prediction/results.md`. Sections 9 to 11 read other pages, which they
name, written by pilots.

## 1. The unit and the targets

The unit is the **scheduled flight** of the replication universe (line types
N, R and E, DI 0), realised or cancelled: 10,177,300 rows from 2000 to 2013
(`prediction.rows`, `prediction.years`). Starting from the scheduled flight,
and not from the realised one, is what gives the cancellation target its
denominator, and what makes the count of scheduled movements per
airport-day-hour the one the airport had on the day before. Five targets
(`prediction.targets`), all declared in the `ml` layer of
`src/airline_delays/schema/columns.py`:

| Target | Definition | Where it exists |
|---|---|---|
| `late15_arr` | arrival more than 15 minutes late | realised flight, time not suspect, and actual time present or "no alteration reported" (ADR-0017) |
| `late30_arr` | arrival more than 30 minutes late | same |
| `arr_delay_min` | signed arrival delay, in minutes | same |
| `late15_dep` | departure more than 15 minutes late | same |
| `cancelled` | cancelled flight | every row |

Three rules decide whether a flight has a delay target. The first is reading B
of ADR-0017: in the 2000 to 2009 files the actual time is a field of the
"Boletim de Alteração de Voo" (Flight Alteration Bulletin), which IAC 1504
orders to be issued only when there is an alteration; an empty field on a
realised flight is the absence of a reported alteration, the delay is 0 and the
row receives the flag `on_time_no_bav`. The reading holds for carriers of class
FSC, LCC or regional in `data/external/groups.csv`; for the others (foreign
carriers and the non-operating side of a code-share) the empty field remains
unknown and the flight has no target. The second is ADR-0015: an actual time
one calendar day or more away from the scheduled one is a typing error in the
month, and the flight leaves every delay target (`actual_time_suspect`). The
third: a cancelled flight has no delay; cancellation is a target of its own.

| Window 2000-2009 | Value | Key in `reports/summary.json` |
|---|---|---|
| realised flights in the scope of reading B | 5,093,663 | `prediction.legacy_window.realised_in_scope` |
| realised flights out of scope | 313,110 | `prediction.legacy_window.realised_out_of_scope` |
| rate of empty actual arrival, in scope | 72.8% | `prediction.legacy_window.null_arrival_rate_in_scope` |
| rate of empty actual arrival, out of scope | 83.0% | `prediction.legacy_window.null_arrival_rate_out_of_scope` |
| flights with an arrival target | 5,143,945 | `prediction.legacy_window.targets_available` |

The asymmetry between the two empty-field rates is the evidence on which
ADR-0017 rests. Reading B is a **floor on on-time performance**: an unreported
delay counts as on time, and the rate before 2010 is a lower bound. From 2010
onwards the new VRA layout stamps an actual time on practically every realised
flight, and the question disappears.

## 2. The two horizons

The classic error of the delay prediction literature is to mix day-before
information with gate information and report a single number. Here they are two
declared problems (ADR-0009), and the second contains the first.

**Day ahead (key `D-1`).** 46 features (`prediction.features_d1`), all known on
the day before the flight, listed by name in `reports/prediction/dataset.json`
(`features_d1`):

| Family | Features |
|---|---|
| calendar | `month`, `dow`, `is_weekend`, `is_holiday`, `is_observance`, `is_holiday_window`, `is_high_season` |
| flight schedule | `sched_dep_hour`, `sched_arr_hour`, `sched_block_min`, `leg_index`, `prev_leg`, `prev_turnaround_min` |
| geography | `origin_icao`, `dest_icao`, `origin_node`, `dest_node`, `route_kind`, `distance_km`, `origin_metro`, `dest_metro`, `origin_slot_coordinated`, `dest_slot_coordinated` |
| scheduled congestion | `origin_movements_hour`, `dest_movements_hour`, `origin_movements_day`, `dest_movements_day`, `origin_p90_hour`, `dest_p90_hour` |
| airline | `airline`, `group`, `class`, `airline_route_share_l1`, `airline_origin_share_l1`, `months_on_route`, `is_new_on_route` |
| closed-window history | `route_late15_l1`, `route_obs_l1`, `route_late15_l12`, `group_late15_l1`, `flight_no_late15_l3`, `flight_no_obs_l3`, `origin_late15_l1`, `dest_late15_l1`, `origin_weather_l1`, `dest_weather_l1` |

**Inbound delay known (key `H-1`).** The same 46 plus three
(`prediction.features_h1_only`), all about the **previous leg** of the same flight number on the same day:
`prev_arr_delay_min`, `prev_late15` and `prev_cancelled`. Nothing about the
flight itself. The link between legs is a scheduled one (same day, same
airline, same number, scheduled arrival at the origin airport before the
scheduled departure) and it is made by airport (ICAO), not by node: an aircraft
that lands at Congonhas does not take off from Guarulhos. A linked inbound leg
exists for 19.8% to 35.1% of the flights of each test year
(`prediction.rolling.linked_share_min`, `linked_share_max`); the VRA does not
publish the aircraft registration, and the chain of the day is that of the
flight number.

## 3. The leakage rule, and what the checks test

The rule was written before the first feature (ADR-0009): no feature may
contain information later than the moment of the horizon. In
`src/airline_delays/prediction/leakage.py` it is executable. The checks are of
two kinds, and only the first tests the rule. A **leakage check** reads the
values of a feature and asks whether they use only information available when the
forecast is made. An **integrity check** reads names, keys, targets or the
calendar: it says that the table is what it claims to be, and a leak could still
sit inside a column that passes.

The stored run of `just predict` holds eleven: 5 leakage checks
(`prediction.leakage_checks`) and 6 integrity checks
(`prediction.integrity_checks`), run on the first and the last year of the real
dataset, with the years, the number of rows and the result in
`reports/prediction/leakage.json`.

| Leakage check | What it imposes |
|---|---|
| `lag_windows_closed` | the route's lagged late rate matches the rate at t-1 and not the one at t, in the cells where the two differ |
| `movements_from_schedule` | the count of movements per airport-day-hour is rebuilt from the scheduled times only |
| `first_year_has_no_p90` | the busy-hour flag uses the p90 of the previous calendar year; the first year does not have it |
| `lagged_features_use_earlier_months` | each of the 14 features read from earlier months, `flight_no_late15_l3` included, can be rebuilt for month t with month t and everything later removed |
| `inbound_delay_ignores_the_clock` | the second horizon carries the inbound leg's own arrival delay, whether or not that leg had landed one hour before departure |

| Integrity check | What it imposes |
|---|---|
| `features_exclude_post_departure` | no post-departure feature name enters any horizon |
| `targets_are_not_features` | the five targets and the six diagnostics stay out of both horizons |
| `horizons_are_nested` | the second horizon is the first plus the three previous-leg features, and nothing else |
| `previous_leg_precedes_departure` | every linked inbound leg arrives, as scheduled, before the scheduled departure of the flight |
| `targets_null_without_actual` | the target follows exactly the three rules of section 1 |
| `calendar_matches_the_table` | the holiday flags match `data/external/holidays.csv` |

The last two leakage checks ask what the first three left open: the strongest
feature, `flight_no_late15_l3`, and the clock of the second horizon. They were
written after the run of 2026-09-05, and the run of 2026-12-23 is the first to
hold them on the real dataset (`prediction.checks_not_in_the_stored_run` counts
the checks a stored run lacks, now none).

`inbound_delay_ignores_the_clock` does not say that the feature is available one hour ahead. It says
that this page describes it correctly (limit 2 below). All eleven checks run on
the sample at every `pytest`. There, companion tests plant the leak and require
the check to fail, and one rewrites every outcome from a given month on, rebuilds
the table, and requires the day-ahead features of that month and the earlier ones
not to move (`tests/test_prediction_leakage.py`).

Two of the older checks deserve an explanation. `movements_from_schedule` exists
because the staged layer computes `dep_hour` on the scheduled time, falling back
on the actual one when the scheduled one is missing; reusing it would put a
post-departure hour into a day-before feature without anything breaking.
`lag_windows_closed` is the executable form of a leakage that this repository
measured in itself, in the panel, when a rate of the same month entered as a
regressor.

One case stays outside every check. The monthly windows close by scheduled date,
so for a flight on the first day of a month they include the evening before,
which a forecast issued on the previous day had not seen in full.

## 4. The evaluation design: rolling origin

For each test year $`y`$ from 2006 to 2013, the model trains up to $`y-2`$,
chooses the number of trees on $`y-1`$ by early stopping and tests on
$`y`$: eight folds (`prediction.rolling.folds`, `test_years`). The learner is
XGBoost (`prediction.rolling.learner`) with `hist` trees and native
categoricals. The settings are the same in all folds, with one set for each
horizon (`reports/prediction/rolling.json`, `meta.params`). A search chose them on
2002 to 2005, two checks followed, and ADR-0035 adopted them: sections 10 and 11
have the readings and the limits. The target is `late15_arr`.

| Horizon | Information | AUC over the eight folds | Median AUC | Median PR-AUC | Median Brier |
|---|---|---|---|---|---|
| Day ahead (`D-1`) | schedule, calendar, lagged route and airport aggregates | 0.720-0.751 | 0.731 | 0.469 | 0.161 |
| Inbound delay known (`H-1`), a bound: limit 2 below | the day-ahead features plus the realised arrival of the previous leg | 0.764-0.830 | 0.796 | 0.609 | 0.140 |
| baseline: route prevalence at t-1 | the rate of the route in the previous month | 0.608-0.673 | n/a | n/a | n/a |
| baseline: group prevalence at t-1 | the rate of the group in the previous month | 0.549-0.641 | n/a | n/a | n/a |

Keys: `prediction.rolling.horizons.D-1` and `.H-1` (`auc_min`, `auc_max`,
`auc_median`, `pr_auc_median`, `brier_median`) and
`prediction.rolling.baselines.route_prevalence_l1` and `.group_prevalence_l1`
(`auc_min`, `auc_max`).

The run is of 2026-12-24. The stored scores were replaced three times, and
`reports/prediction/run_comparison.md` sets every score before and after each
time side by side. The first settled the order of tied records (ADR-0033):
over the 16 cells of the rolling origin the largest change was 0.0019 in AUC and
0.0010 in Brier. The second used a table where a record repeated in
every field is kept once (ADR-0034): the largest change was 0.0057 in AUC and
0.0023 in Brier. The third is this run, with the settings of ADR-0035 on the same
table: the largest change is 0.0114 in AUC and 0.0052 in Brier. Before it the AUC
went from 0.717 to 0.740 on the day ahead and from 0.758 to 0.824 with the inbound
delay known (`prediction.adoption.horizons`, `before`). The second horizon stays
above the first by at least 0.039 of AUC in every year.

These scores have limits of their own. They come from one seed, on test years that had
been read before the settings were adopted. In 2006, with the inbound delay known, the
new settings are behind the earlier ones in every score. Section 11 has the rest.

Three readings. The second horizon beats the first in every year, and the gain
is the value of the inbound delay once it is known, which is rarely one hour
before departure (limit 2 below). The baselines are not straw men: the prevalence of the route
in the previous month already ranks the flights well above chance, and the
model is read as a gain over it, not over 0.5. The eight folds are comparable
with one another because training and test measure the same quantity over the
whole series, under reading B; what remains of variation between years is
operations. The Brier score follows the base rate of the year, and the AUC,
invariant to prevalence, is the column to compare directly.

![Exhibit 3: The two horizons by test year, with the base rate](../../reports/exhibits/figures/prediction_horizons.svg)

*AUC and PR-AUC of the two horizons in each test year; the dashed lines are the
score of a random ranking, 0.5 for the AUC and the share of late flights for the
PR-AUC (`reports/exhibits/prediction_horizons.json`, `years`). The result with
the inbound delay known is a bound on what this feature adds in this model,
because it uses the inbound leg's delay even where that leg had not landed: only
2.8% to 5.5% of the inbound legs with a recorded arrival had landed one hour
before the scheduled departure in the eight test years, and 3.0% to 5.5% in
2010-2013 (`inbound_landed_one_hour_before_recorded_years`; limit 2 below).*

Knowing the inbound delay adds between 0.039 and 0.086 of AUC to the day-ahead forecast
(`gain_auc_min`, `gain_auc_max`), and the gain is smallest in 2013 and largest
in 2006. The PR-AUC falls with the share of late flights, so it is read against
the dashed line of its own year and not across years.

## 5. Where a linked inbound leg exists

The inbound delay only says something where the previous leg exists. The two
horizons are re-evaluated on exactly those rows, so that the difference is the horizon and
not the population.

| Horizon | AUC on the linked subset, eight folds | Key |
|---|---|---|
| Day ahead | 0.710-0.767 | `prediction.rolling.horizons.D-1.linked_subset_auc_min`, `linked_subset_auc_max` |
| Inbound delay known | 0.873-0.937 | `prediction.rolling.horizons.H-1.linked_subset_auc_min`, `linked_subset_auc_max` |

Measured on the same population, the inbound delay is worth a good deal more
than the table of section 4 suggests: there it is diluted by the flights with
no identifiable link, to which it adds nothing. Permutation importance tells the
same story from the other side: in the 2013 fold, `flight_no_late15_l3` (the
history of the flight number itself over the three previous months) is the
strongest single feature at both horizons, followed by `sched_block_min`
(`reports/prediction/importance.json`) and by `distance_km`. At the second horizon
`prev_arr_delay_min` is fourth: the inbound delay ranks no higher because `prev_late15` is the same signal in binary
form, and shuffling one while leaving the other intact underestimates both.

## 6. Calibration, year by year

A ranking can be good while the probabilities are wrong. The table sets the mean
predicted probability beside the share of flights that did arrive late, in each
of the eight folds. The gap is observed minus predicted, in percentage points.

| Test year | Late in the training years | Observed | Predicted, day ahead | Gap | Predicted, inbound delay known | Gap |
|---|---|---|---|---|---|---|
| 2006 | 0.199 | 0.302 | 0.234 | +6.8 | 0.250 | +5.1 |
| 2007 | 0.213 | 0.411 | 0.353 | +5.8 | 0.370 | +4.0 |
| 2008 | 0.231 | 0.286 | 0.314 | -2.8 | 0.303 | -1.7 |
| 2009 | 0.262 | 0.205 | 0.212 | -0.6 | 0.202 | +0.3 |
| 2010 | 0.266 | 0.238 | 0.209 | +2.9 | 0.208 | +2.9 |
| 2011 | 0.256 | 0.245 | 0.250 | -0.4 | 0.244 | +0.1 |
| 2012 | 0.253 | 0.215 | 0.231 | -1.6 | 0.223 | -0.8 |
| 2013 | 0.252 | 0.163 | 0.172 | -1.0 | 0.168 | -0.5 |

Calibration depends on the year, and 2013 is among the good ones. In 2006 the
day-ahead model expected 23.4% of the flights to be late and 30.2% were; in 2007,
the peak of the air traffic crisis, 35.3% against 41.1%. In 2006 the miss runs
through the bins that hold most of the flights: where the model said 0.246, 0.333
were late, and where it said 0.346, 0.454 were. In 2008 it erred the other way,
31.4% against 28.6%. From 2009 on the yearly gap stays within 2.9 points, and in
2011 it closes to 0.4. Knowing the inbound delay narrows the gap in seven of the
eight years and does not in 2010. The settings of ADR-0035 do not repair the level:
on the day ahead the gap is wider than with the earlier ones in 2010, 2011 and 2012
(`docs/notes/xgboost-adoption-checks-2026-12-24.md`). The late rate of the training years
does not account for the sign: it was below the test year's in 2008, when the
model expected too many late flights, and above it in 2010, when it expected too
few. The highest day-ahead bins hold few flights and can be off: in 2013,
557 flights were given a mean probability of 0.829 and a share of 0.763 were late. A
user of these probabilities, and not only of the ranking, would have to
recalibrate them on recent months; this repository does not.

![Exhibit 4: Predicted probability against the observed share of late flights, by test year](../../reports/exhibits/figures/prediction_calibration.svg)

*Each dot is a tenth of the probability scale, and its area follows the share of
the year's flights in it. On the dashed line predicted and observed are equal;
above it the model expected too few late flights
(`reports/exhibits/prediction_calibration.json`, `years`; every bin in
`reports/prediction/results.md`).*

## 7. The fixed split, for comparison

Training 2002-2010, validation 2011, test 2012-2013: the design the literature
uses, reported because it is comparable, not because it answers better. A
single number does not show how performance moves along the series, and that is
why the rolling origin is the main result.

| Target | AUC, day ahead | AUC, inbound delay known |
|---|---|---|
| `late15_arr` | 0.725 | 0.768 |
| `late30_arr` | 0.705 | 0.765 |
| `late15_dep` | 0.680 | 0.744 |
| `cancelled` | 0.724 | 0.790 |

Keys: `prediction.fixed.<target>.D-1` and `.H-1`. The first row has the settings of
ADR-0035. The other three keep the earlier ones, because the search and its checks read
`late15_arr` only, and their scores are those of the run before. The target `cancelled` is the
only one defined over the whole schedule, without the exclusions of ADR-0015
and ADR-0017; its second column calls for caution, because by the time the
inbound delay is known the cancellation has often already been decided.

## 8. Cost

One DuckDB scan per calendar year of `data/staged/` builds the whole dataset,
with the year read from the `year` column of the flight and not from the source
directory (ADR-0016); the monthly rates that need earlier years come from the
versioned fact table, `data/analysis/fact_group_route_month.parquet`. No year
is read twice.

| Stage | Measured time | Key |
|---|---|---|
| building the dataset, 14 years (`just predict-dataset`) | 27.72 s | `prediction.dataset_build_seconds` |
| full evaluation: rolling origin, importances and fixed split (`just predict`) | 6,746.2 s | `prediction.runtime_seconds` |

The times are those of one run on one machine, on 2026-12-24. They are a
measurement, not a promise: the runs before it recorded 1,658.1 s and 1,309.5 s on
2026-12-23, and 2,344.2 s on 2026-09-05. Two things made this one longer. The
settings of ADR-0035 keep more trees. The machine was also slower in the second half
of the run: the last fit of the rolling origin took 825.0 s here
(`rolling.json`) and 491.2 s in check 2 of section 11, with the same trees.

Two builds of the table give the same files, and `manifest.json` carries their
digest, `table_sha256`. Until 2026-12-23 they did not: where two records of one
flight number shared a scheduled minute, the build read either one first, and
two builds differed in 584 of 10,200,560 rows, the size of the table then
(`reports/prediction/build_comparison.json`). Tied legs now share their
position in the day, and a stated order chooses the inbound record (ADR-0033;
`docs/notes/prediction.md`, section 2).

The flight-level table, `data/derived/ml/`, is regenerated and not versioned
(ADR-0004); its 65 columns (`registry.columns_by_layer.ml`) are declared in
`src/airline_delays/schema/columns.py` and rendered in `docs/dictionary.md`.

## 9. A ladder of model complexity

**[Extension]** The predictor goes from a rule with one column straight to
boosted trees. A pilot put two steps between them, on the same flights, the same
eight test years and the same two horizons, and read how much of the distance
each step covers. It has no gate and chooses no model. Its boosted trees are the run
stored at the time, with the settings before ADR-0035
(`reports/prediction/rolling_before_adr_0035.json`), and so are those of the
diagnostics below.

The linear step is a logistic regression on the predictor's own columns. **It is
not the estimator of the article.** The article's two-step GMM, on route-months,
explains how delays move with concentration. It predicts no flight, so it has no
place in the table below, and nothing in this section speaks for or against it.

| Step | AUC, day ahead | Brier, day ahead | AUC, inbound delay known | Brier, inbound delay known |
|---|---|---|---|---|
| 0, simple rule: the route's late share of the month before | 0.6079 to 0.6728 | 0.1335 to 0.2273 | 0.6079 to 0.6728 | 0.1335 to 0.2273 |
| 1, linear model | 0.7003 to 0.7455 | 0.1243 to 0.2008 | 0.7378 to 0.8188 | 0.1166 to 0.1692 |
| 2, one tree | 0.6898 to 0.7266 | 0.1273 to 0.2092 | 0.7285 to 0.8142 | 0.1183 to 0.1740 |
| 3, boosted trees, the run before the search | 0.7170 to 0.7400 | 0.1233 to 0.2064 | 0.7578 to 0.8238 | 0.1128 to 0.1679 |

*The smallest and the largest of the eight test years
(`reports/prediction/complexity_ladder.md`, "The ladder over the test years").*

**The linear model covers most of the distance.** Over the sixteen cells it
covers 0.927 of the way from the rule to the boosted trees in AUC, and 0.922 in
Brier (same page, "The share the linear model covers"). Set against the run stored
now, which has the settings of section 11, the share in AUC is 0.890
(`prediction.adoption.linear_share_of_auc_gain`). The rest of this section reads the
earlier run. On the day ahead it has the
higher AUC in 2007 and 2008, and with the inbound delay known in 2008. From 2009
on the boosted trees are ahead in AUC in every year, at both horizons. One tree is
not a step up from the linear model: on the day ahead its AUC is higher in three
of the eight years.

### Why the two score close

Nine diagnostics followed, on a few test years picked with the scores in view.
The one that says most fits both models once and scores them on three sets of
flights: some from days or months held out of the training years, and some from
the later test year.

| Day ahead, AUC on | Linear, 2008 | Trees, 2008 | Linear, 2011 | Trees, 2011 |
|---|---|---|---|---|
| days held out of the training years (reading D) | 0.7535 | 0.8048 | 0.7629 | 0.8104 |
| months held out of the training years (reading I) | 0.7285 | 0.7319 | 0.7493 | 0.7675 |
| the later test year, from the fits of reading I | 0.7357 | 0.7185 | 0.6997 | 0.7042 |

*`reports/prediction/complexity_ladder_diagnostics.md`, sections D and I. Each
column is one test year of the rolling origin.*

The trees learn much more than the line, and most of it is worth something only
in months they have seen. On held-out days, whose months are in the training
rows, they are far ahead. On whole months held out most of the lead is gone, and
the next year has other months again. The columns already hold the recent past of
the route, the airline, the airport and the flight number as late shares, and
adding those up takes a model most of the way.

Three other explanations were read. Both models, fitted again on one frame,
return the scores of that run, so the rows and the columns are the same (section A).
Four rules for the number of trees give nearly the same test AUC, so the stopping
rule is not the handicap (section B). Changing one setting of XGBoost at a time
moves the test AUC a little (section G), which is a probe and not a search. The
search came after, and section 10 reads it.

These readings do not say that a linear model is as good as XGBoost. The table is of
the day ahead only, few months were held out, and that noise was not measured. The
discussion, with each explanation and its standing, is in
`docs/notes/complexity-ladder-2026-12-23.md`.

## 10. A search over the settings of XGBoost

**[Extension]** The settings of the predictor were first set by hand. A pilot searched
nine of them, under a protocol committed before its code
(`docs/notes/xgboost-tuning-2026-12-24.md`). In this section "stored" means the
settings and the run of that time. Section 11 says what replaced them.

**The search.** It tried 50 settings at each horizon, the stored one and 49 drawn at
random. Each was fitted on 2002, and then on 2002 and 2003, and scored two years
later, on 2004 and 2005. The best five and the stored one were fitted again under
five seeds, and the lowest mean log loss was kept, one setting for each horizon. No
test year entered the choice. It was committed before any fit on one.

**The comparison.** The stored and the chosen settings were then fitted on the
eight test years, with the same code, the same stopping rule and five seeds each.

| Boosted trees | Fits behind each year | AUC, day ahead | AUC, inbound delay known |
|---|---|---|---|
| the stored run of the time | one seed | 0.7170 to 0.7400 | 0.7578 to 0.8238 |
| the stored settings, fitted again here | mean of five seeds | 0.7162 to 0.7400 | 0.7582 to 0.8248 |
| the chosen settings | mean of five seeds | 0.7199 to 0.7499 | 0.7636 to 0.8296 |

*The smallest and the largest of the eight test years. First row:
`reports/prediction/rolling_before_adr_0035.json`. The others: `reports/prediction/xgboost_tuning.md`,
"AUC, cell by cell".*

The last two rows are the ones to compare. The first differs from the second in
two things: it has one seed, and its number of trees follows the library's own
stopping score, where the pilot reads the log loss of the model's own predictions.
With seed 0 the pilot returns the stored scores in 11 of the 16 cells. In the other
five it keeps fewer trees, and the largest difference in AUC is 0.0015 (same page,
"Gate 0").

**The counts.** A year counts as a gain or a loss when the two means differ by more
than the spread of the stored setting's five seeds.

| Horizon | Score | Gain | Within the spread | Loss |
|---|---|---|---|---|
| day ahead | AUC | 7 | 1 | 0 |
| day ahead | Brier | 7 | 1 | 0 |
| day ahead | PR-AUC | 7 | 1 | 0 |
| inbound delay known | AUC | 6 | 2 | 0 |
| inbound delay known | Brier | 7 | 1 | 0 |
| inbound delay known | PR-AUC | 7 | 0 | 1 |

*Test years out of eight (`prediction.tuning.horizons` in `reports/summary.json`).*

The criterion fixed in advance asks for a gain in AUC in more than half of the
years and a loss in Brier in none. It is met at both horizons. PR-AUC is not part of
it. In one of the sixteen cells, 2006 with the inbound delay known, the chosen
setting has the worse mean in all three scores: within the spread in AUC and in
Brier, and a loss in PR-AUC.

**The cost.** The chosen settings keep more trees and take longer to fit.

| Horizon | Settings | Trees kept | Minutes of fitting, 40 fits |
|---|---|---|---|
| day ahead | stored | 45 to 288 | 26.1 |
| day ahead | chosen | 152 to 1334 | 71.5 |
| inbound delay known | stored | 50 to 397 | 34.1 |
| inbound delay known | chosen | 238 to 1549 | 120.3 |

*`prediction.tuning.horizons`, `trees_min`, `trees_max` and `minutes_fitting`. The
search itself took 78.6 minutes on the clock and the final fits 263.6.*

The note lists four departures from the protocol ("Departures"). Two came before any
final fit: the ceiling on their duration went from five hours to six, and the module
changed in that ceiling and in two type annotations. Two came after the readings: a
table that splits the search by the handling of categories was added to the report,
and the PR-AUC readings, stored from the start, were printed late. No stored number
changed.

Two limits bear on the counts. The eight test years share most of their training
years, so they are not eight independent readings. The spread of five seeds
measures the noise of the fit, not that of the year.

### The reviewer's reading

A separate reviewer read the stored files and wrote the discussion in the note. What
follows is a short account of it. It is the reviewer's judgement and not a reading of
the files, except where a page is named.

**How sure.** The gain is small, and it is not seed noise: the mean over the test years is +0.0065 in
AUC on the day ahead and +0.0042 with the inbound delay known
(`reports/prediction/xgboost_tuning.md`, "The counts"). The reviewer is confident of
the direction on the day ahead, and a little less with the inbound delay known.

**What carries it.** The stored settings let a split put any group of airlines or
airports on one side. Both chosen settings separate one level from all the others, a
one-hot split. In the first pass of the search the 25 trials with one-hot splits rank
ahead of the 24 random trials without them, at both horizons and with no overlap. The
reviewer takes this as the main carrier, confidently for the search years and only fairly
confidently for the test years. There only the whole bundle of settings was compared,
so the final fits cannot say what any one part is worth. Which of the other settings
matter, and how much, is open.

**The ladder of section 9.** Its readings stand, because they describe the stored
settings. Part of the near tie with the linear model came from those settings, more
than the ladder's probes suggested. The linear model is still ahead of the chosen
settings in two cells, both on the day ahead: AUC in 2008 (0.7372 against 0.7320) and
Brier in 2007 (0.2008 against 0.2023). In Brier in 2010 the two are level.

**Gate 0.** The eleven equal cells show that the data and the model are the same. The
other five are consistent with the one intended change, the score the stopping rule
reads. The stored run must therefore not be subtracted from the chosen scores: that
mixes the settings, the stopping rule, and one seed against a mean of five. The
chosen settings had not yet been fitted under the predictor's own stopping rule. The
second check of section 11 did that.

**The size.** Information is worth more than settings. In 2013 the stored settings
go from 0.7182 to 0.7582 in AUC when the inbound delay is known, and no setting here
comes near that. Nobody would notice the gain on a single flight. The level of the
probabilities is still off when the share of late flights jumps, as in 2007.

**The cost.** Training takes roughly two to five times as long, depending on the cell,
which the reviewer finds acceptable for a model refitted once a year. The size of the
model on disk and its time to score were not measured.

**Limits the review found.**

- Some chosen values sit at the edge of the search space: the share of columns at both
  horizons, and the learning rate with the inbound delay known. Better values may lie
  outside.
- One target was searched. Nothing here speaks for the predictor's other targets.
- The gain is not split by airline, airport or month, nor by whether the inbound leg is
  linked.
- The eight test years are now used. A later choice between settings made on these
  scores would no longer be a clean test.

**The recommendation.** The reviewer would propose the chosen settings to the owner, at
both horizons, as a separate recorded decision, with the loss in PR-AUC in 2006 stated
beside the second. The reviewer asked for two checks first, and section 11 has their outcome:

1. One-hot splits alone: the stored settings with that single change, five seeds, on
   the two steps of the search. If it comes level with the chosen settings, the single
   change is the one to propose. This is decided on the search years. A run on the test
   years may then describe the result and must not choose.
2. The predictor's own path: decide which score the stopping rule reads, raise the
   limit of 1200 trees, fit the chosen settings through
   `src/airline_delays/prediction/train.py`, and compare them with the scores here.

**What must not be claimed from this pilot:**

- that these are the best settings for this predictor: they are the best of 50 trials;
- that the gain comes from depth, leaf weight, learning rate or any other single
  setting: one-hot splits have strong support on the search years only;
- that boosted trees beat linear models in general: one side was searched and the
  other was not;
- that the probabilities are now right in level;
- that the gain holds for other targets, or for years after 2013;
- anything about the article: it asks another question, and no score here can be set
  beside its estimates.

## 11. Two checks, and the adoption

**[Extension]** The two checks were made under a protocol with its rule fixed before
any fit (`docs/notes/xgboost-adoption-checks-2026-12-24.md`). Their readings are in
`reports/prediction/xgboost_adoption.md`.

**Check 1: is one change enough?** The earlier settings with one-hot splits alone were
fitted on the search years, with five seeds. The rule calls this level with the chosen
settings if they lead by no more than the spread of the seeds. They lead by more, at both
horizons, so the chosen settings are the candidate.

| Horizon | Lead of the chosen settings in log loss | Larger spread of the seeds | Level |
|---|---|---|---|
| day ahead | 0.00244 | 0.00143 | no |
| inbound delay known | 0.00194 | 0.00093 | no |

**Check 2: does the gain hold in the predictor's own code?** The candidate was fitted
there on the eight test years, with the predictor's stopping rule and one seed. A gain or
a loss is again wider than the spread of the earlier settings' five seeds in the search.

| Horizon | Score | Gain | Within the spread | Loss | Mean difference |
|---|---|---|---|---|---|
| day ahead | AUC | 7 | 1 | 0 | +0.0062 |
| day ahead | Brier | 7 | 1 | 0 | +0.0022 |
| inbound delay known | AUC | 7 | 1 | 0 | +0.0044 |
| inbound delay known | Brier | 7 | 1 | 0 | +0.0013 |

*Test years out of eight; a positive difference is better in both scores.*

The criterion is the one of the search, and it is met at both horizons.

**The decision.** ADR-0035 in `DECISIONS.md` gives the predictor the chosen settings for
`late15_arr`, one set for each horizon. The stopping rule and the seed stay. The other
targets of section 7 keep the earlier settings, because no check read them. The run was
fitted again, and sections 4 to 8 read the new one. In all 16 cells of the rolling origin
it gives the trees and the scores of check 2, in every digit
(`tests/test_prediction_settings.py`).

| Setting | Before | Day ahead | Inbound delay known |
|---|---|---|---|
| `max_depth` | 7 | 8 | 9 |
| `min_child_weight` | 20.0 | 1241.0 | 56.45 |
| `learning_rate` | 0.08 | 0.04035 | 0.03024 |
| `subsample` | 0.8 | 0.7584 | 0.9155 |
| `colsample_bytree` | 0.8 | 0.3029 | 0.3377 |
| `reg_lambda` | 1.0 | 3.236 | 1.765 |
| `gamma` | library default | 5.414 | 5.549 |
| `max_cat_to_onehot` | 4 | 1000 | 1000 |
| `n_estimators`, the limit of trees | 1200 | 3000 | 3000 |

**What supports it, and what does not.**

- The settings were chosen on 2002 to 2005 only. The evidence for the gain is the search,
  with its five seeds.
- Check 2 shows that the gain holds under the predictor's own code with one seed. Its fits
  of the chosen settings are the same as the search's fits with seed 0. It is not an
  independent confirmation.
- The new scores come from test years that were read before the decision. Those years can
  describe the predictor and can no longer choose between settings.
- In 2006, with the inbound delay known, the new settings are behind in all four scores:
  AUC, PR-AUC, Brier and log loss.
- The gain is small beside what the inbound delay adds.
- The level of the probabilities is not repaired. Section 6 shows how far it is off in
  each year.
- On the day ahead in 2008 the linear model of section 9 still has the higher AUC, 0.7372
  against 0.7322.

What section 10 says must not be claimed holds here too. Each horizon now has its own
settings, so the distance between the two is one between two models and not the effect of
three columns alone.

## Scope and next steps

The predictor covers 2000-2013 and what the VRA allows one to know on the day
before and once the inbound delay is known. Four limits of scope, each with its next step:

1. **Reading B is a floor and the instrument changes in 2010.** Before 2010 the
   target comes from an exception bulletin; afterwards, from a universal stamp.
   The flag `on_time_no_bav` by year and the sensitivity under the superseded
   reading (`reports/prediction/rolling_reading_A.json`) leave the switch
   visible.
2. **The second horizon is named for what it knows, not for a clock**
   (ADR-0026). The previous leg may land after the cut-off of one hour before
   departure; `prev_arr_known_h1` measures, by year, the fraction in which the
   arrival was already known in time. It is small in every year: 2.0% to 5.5%
   of the links with a readable arrival over 2000-2013
   (`prediction.inbound_landed_one_hour_before`), 3.0% to 5.5% over 2010-2013,
   the years in which the arrival is recorded for every flight
   (`reports/exhibits/prediction_horizons.json`,
   `inbound_landed_one_hour_before_recorded_years`), and 2.8% to 5.5% in the
   eight test years
   (`prediction.rolling.inbound_landed_one_hour_before_share_min` and `_max`;
   by year in `reports/prediction/results.md`). The row is therefore a bound
   on what the inbound delay adds in this model. It is not the score of a
   forecast issued one hour ahead with whatever else is known by then.
3. **No meteorology, declared capacity or aircraft type.** The weather signal
   is the share of weather codes in the previous month; the busy hour is the
   p90 proxy of ADR-0007; seats and equipment exist only in the layout from
   2010 onwards. The METAR from REDEMET is the extension with the highest
   expected return ([`appendix-d-extensions.md`](appendix-d-extensions.md)).
4. **Carriers of class `other` have no target before 2010**, by recorded
   decision (IAC 1504, art. 6.6); whether the non-operating carrier's
   code-share legs should leave the universes altogether is an audit of its
   own, a candidate for ADR-0018.

## Where to check

- `reports/summary.json`: block `prediction`, with `rows`, `years`,
  `features_d1`, `features_h1_only`, `targets`, `leakage_checks`,
  `integrity_checks`, `checks_not_in_the_stored_run`, `rolling`, `fixed`, `legacy_window`, `runtime_seconds`, `dataset_build_seconds`.
- `reports/prediction/rolling.json`, `fixed.json`, `leakage.json`,
  `dataset.json`, `calibration.json`, `importance.json` and `results.md`:
  written by `airline-delays predict`; `rolling_reading_A.json` and
  `dataset_reading_A.json`, the sensitivity under the superseded reading.
- `reports/prediction/rolling_before_adr_0035.json` and
  `dataset_before_adr_0035.json`: the run before the searched settings were adopted,
  a copy, which the pilots of sections 9 to 11 read.
- `reports/prediction/run_comparison.md`: the scores before and after
  each time the stored run was replaced.
- `reports/prediction/complexity_ladder.md` and
  `reports/prediction/complexity_ladder_diagnostics.md`: every value of section 9,
  each with its JSON beside it, written by `just complexity-ladder` and
  `just ladder-diagnostics`.
- `reports/prediction/xgboost_tuning.md`: every value of section 10, with its JSON,
  the frozen choice (`xgboost_tuning_choice.json`) and the fits
  (`xgboost_tuning_trials.jsonl`) beside it, written by `just xgboost-tuning`; the
  block `prediction.tuning` of `reports/summary.json` has the ranges and the counts.
- `reports/prediction/xgboost_adoption.md`: the readings of section 11, with its JSON,
  the frozen candidates (`xgboost_adoption_candidates.json`) and the fits
  (`xgboost_adoption_fits.jsonl`) beside it, written by `just xgboost-adoption`; the
  block `prediction.adoption` of `reports/summary.json` has the counts, and the ranges
  before and after.
- `reports/exhibits/prediction_horizons.json`: the values of Exhibit 3, copied
  from `rolling.json` and `dataset.json` by `airline-delays exhibits`.
- `reports/exhibits/prediction_calibration.json`: the values of Exhibit 4 and of
  the table of section 6, computed from `calibration.json` by the same command.
- `docs/notes/prediction.md`: the research note, with the year-by-year tables;
  `docs/notes/review-panel-adr0012.md`, the review panel that decided reading B.
- `src/airline_delays/prediction/`: the prediction layer; `just predict-dataset`
  and `just predict` run it.
