# Appendix A. Beyond the article: the flight-level delay predictor

This appendix leaves the route × month panel and goes down to the flight. By
the end of it, the reader knows what this repository's delay predictor
predicts, with what information at each of two horizons, how information
leakage was prevented and measured, how performance was evaluated year by year
from 2006 to 2013, and how much it costs to redo it. Nothing here is in
Bendinelli, Bettini & Oliveira (2016, *Transportation Research Part A* 85,
39-52, doi 10.1016/j.tra.2016.01.001): the article estimates an aggregate
panel; the predictor uses the same flight legs, the same universe (ADR-0002)
and the same definitions, and answers another question: will this flight be
delayed? Every number comes from `reports/summary.json` (block `prediction`)
or from `reports/prediction/*.json`, written by `airline-delays predict`; the
research note is `docs/notes/prediction.md` and the generated page is
`reports/prediction/results.md`.

## 1. The unit and the targets

The unit is the **scheduled flight** of the replication universe (line types
N, R and E, DI 0), realised or cancelled: 10,200,560 rows from 2000 to 2013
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
| realised flights in the scope of reading B | 5,106,100 | `prediction.legacy_window.realised_in_scope` |
| realised flights out of scope | 313,366 | `prediction.legacy_window.realised_out_of_scope` |
| rate of empty actual arrival, in scope | 72.9% | `prediction.legacy_window.null_arrival_rate_in_scope` |
| rate of empty actual arrival, out of scope | 83.0% | `prediction.legacy_window.null_arrival_rate_out_of_scope` |
| flights with an arrival target | 5,156,450 | `prediction.legacy_window.targets_available` |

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

## 3. The leakage rule and the nine checks

The rule was written before the first feature (ADR-0009): no feature may
contain information later than the moment of the horizon. In
`src/airline_delays/prediction/leakage.py` it is executable: nine checks
(`prediction.leakage_checks`) that run on the versioned sample of
`tests/fixtures/` at every `pytest` and, at every `just predict`, on the first
and the last year of the real dataset, with the years, the number of rows and
the result in `reports/prediction/leakage.json`:

| Check | What it imposes |
|---|---|
| `features_exclude_post_departure` | no post-departure feature name enters any horizon |
| `targets_are_not_features` | the five targets and the six diagnostics stay out of both horizons |
| `horizons_are_nested` | the second horizon is the first plus the three previous-leg features, and nothing else |
| `lag_windows_closed` | every lagged rate matches the rate at t-1 and not the one at t, in the cells where the two differ |
| `movements_from_schedule` | the count of movements per airport-day-hour is rebuilt from the scheduled times only |
| `previous_leg_precedes_departure` | every linked inbound leg arrives, as scheduled, before the scheduled departure of the flight |
| `targets_null_without_actual` | the target follows exactly the three rules of section 1 |
| `first_year_has_no_p90` | the busy-hour flag uses the p90 of the previous calendar year; the first year does not have it |
| `calendar_matches_the_table` | the holiday flags match `data/external/holidays.csv` |

Two deserve an explanation. `movements_from_schedule` exists because the staged
layer computes `dep_hour` on the scheduled time, falling back on the actual one
when the scheduled one is missing; reusing it would put a post-departure hour
into a day-before feature without anything breaking. `lag_windows_closed` is
the executable form of a leakage that this repository measured in itself, in
the panel, when a rate of the same month entered as a regressor; a companion
test plants the leakage on purpose and requires the check to fail
(`tests/test_prediction_leakage.py`).

## 4. The evaluation design: rolling origin

For each test year $`y`$ from 2006 to 2013, the model trains up to $`y-2`$,
chooses the number of trees on $`y-1`$ by early stopping and tests on
$`y`$: eight folds (`prediction.rolling.folds`, `test_years`). The learner is
XGBoost (`prediction.rolling.learner`) with `hist` trees and native
categoricals; the hyperparameters are identical in all folds and at both
horizons (`reports/prediction/rolling.json`, `meta.params`). The result is the
evaluation design, not a tuned model. The target is `late15_arr`.

| Horizon | Information | AUC over the eight folds | Median AUC | Median PR-AUC | Median Brier |
|---|---|---|---|---|---|
| Day ahead (`D-1`) | schedule, calendar, lagged route and airport aggregates | 0.715-0.741 | 0.726 | 0.462 | 0.163 |
| Inbound delay known (`H-1`), a bound: limit 2 below | the day-ahead features plus the realised arrival of the previous leg | 0.757-0.824 | 0.788 | 0.604 | 0.143 |
| baseline: route prevalence at t-1 | the rate of the route in the previous month | 0.608-0.673 | n/a | n/a | n/a |
| baseline: group prevalence at t-1 | the rate of the group in the previous month | 0.549-0.641 | n/a | n/a | n/a |

Keys: `prediction.rolling.horizons.D-1` and `.H-1` (`auc_min`, `auc_max`,
`auc_median`, `pr_auc_median`, `brier_median`) and
`prediction.rolling.baselines.route_prevalence_l1` and `.group_prevalence_l1`
(`auc_min`, `auc_max`).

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
2.8% to 5.6% of the inbound legs with a recorded arrival had landed one hour
before the scheduled departure in the eight test years, and 3.0% to 5.5% in
2010-2013 (`inbound_landed_one_hour_before_recorded_years`; limit 2 below).*

Knowing the inbound delay adds between 0.042 and 0.093 of AUC to the day-ahead forecast
(`gain_auc_min`, `gain_auc_max`), and the gain is smallest in 2013 and largest
in 2006. The PR-AUC falls with the share of late flights, so it is read against
the dashed line of its own year and not across years.

## 5. Where a linked inbound leg exists

The inbound delay only says something where the previous leg exists. The two
horizons are re-evaluated on exactly those rows, so that the difference is the horizon and
not the population.

| Horizon | AUC on the linked subset, eight folds | Key |
|---|---|---|
| Day ahead | 0.705-0.760 | `prediction.rolling.horizons.D-1.linked_subset_auc_min`, `linked_subset_auc_max` |
| Inbound delay known | 0.869-0.934 | `prediction.rolling.horizons.H-1.linked_subset_auc_min`, `linked_subset_auc_max` |

Measured on the same population, the inbound delay is worth a good deal more
than the table of section 4 suggests: there it is diluted by the flights with
no identifiable link, to which it adds nothing. Permutation importance tells the
same story from the other side: in the 2013 fold, `flight_no_late15_l3` (the
history of the flight number itself over the three previous months) is the
strongest single feature at both horizons, followed by `sched_block_min` and
`distance_km` (`reports/prediction/importance.json`); `prev_arr_delay_min`
appears behind them at the second horizon because `prev_late15` is the same signal in binary
form, and shuffling one while leaving the other intact underestimates both. The
calibration of the day-ahead model in the same fold is in
`reports/prediction/calibration.json`: good in the low and intermediate
probability bins, which hold almost all the rows, and overconfident in the high
bins, in the direction expected of a model trained in a period with a higher
base rate.

## 6. The fixed split, for comparison

Training 2002-2010, validation 2011, test 2012-2013: the design the literature
uses, reported because it is comparable, not because it answers better. A
single number does not show how performance moves along the series, and that is
why the rolling origin is the main result.

| Target | AUC, day ahead | AUC, inbound delay known |
|---|---|---|
| `late15_arr` | 0.720 | 0.762 |
| `late30_arr` | 0.704 | 0.765 |
| `late15_dep` | 0.676 | 0.744 |
| `cancelled` | 0.723 | 0.791 |

Keys: `prediction.fixed.<target>.D-1` and `.H-1`. The target `cancelled` is the
only one defined over the whole schedule, without the exclusions of ADR-0015
and ADR-0017; its second column calls for caution, because by the time the
inbound delay is known the cancellation has often already been decided.

## 7. Cost

One DuckDB scan per calendar year of `data/staged/` builds the whole dataset,
with the year read from the `year` column of the flight and not from the source
directory (ADR-0016); the monthly rates that need earlier years come from the
versioned fact table, `data/analysis/fact_group_route_month.parquet`. No year
is read twice.

| Stage | Measured time | Key |
|---|---|---|
| building the dataset, 14 years (`just predict-dataset`) | 24.73 s | `prediction.dataset_build_seconds` |
| full evaluation: rolling origin, importances and fixed split (`just predict`) | 2,344.2 s | `prediction.runtime_seconds` |

The flight-level table, `data/derived/ml/`, is regenerated and not versioned
(ADR-0004); its 65 columns (`registry.columns_by_layer.ml`) are declared in
`src/airline_delays/schema/columns.py` and rendered in `docs/dictionary.md`.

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
   arrival was already known in time. It is small in every year: 2.0% to 5.6%
   of the links with a readable arrival over 2000-2013
   (`prediction.inbound_landed_one_hour_before`), 3.0% to 5.5% over 2010-2013,
   the years in which the arrival is recorded for every flight
   (`reports/exhibits/prediction_horizons.json`,
   `inbound_landed_one_hour_before_recorded_years`), and 2.8% to 5.6% in the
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
  `features_d1`, `features_h1_only`, `targets`, `leakage_checks`, `rolling`,
  `fixed`, `legacy_window`, `runtime_seconds`, `dataset_build_seconds`.
- `reports/prediction/rolling.json`, `fixed.json`, `leakage.json`,
  `dataset.json`, `calibration.json`, `importance.json` and `results.md`:
  written by `airline-delays predict`; `rolling_reading_A.json` and
  `dataset_reading_A.json`, the sensitivity under the superseded reading.
- `reports/exhibits/prediction_horizons.json`: the values of Exhibit 3, copied
  from `rolling.json` and `dataset.json` by `airline-delays exhibits`.
- `docs/notes/prediction.md`: the research note, with the year-by-year tables;
  `docs/notes/review-panel-adr0012.md`, the review panel that decided reading B.
- `src/airline_delays/prediction/`: the prediction layer; `just predict-dataset`
  and `just predict` run it.
