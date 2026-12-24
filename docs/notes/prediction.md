# Flight-level delay prediction: design, leakage, results and limits

Research note. It describes what the `src/airline_delays/prediction/` layer
does, why it does it that way, and what the numbers do and do not mean. All the
values were measured by `uv run airline-delays predict` over the full series; the source files are in
`reports/prediction/` and no number here was typed by hand.

The generated page is `reports/prediction/results.md`; this note is the record of
the decisions and the evidence behind it.

## 1. The unit, the targets and what leaves the universe

The unit is the **scheduled flight** of the replication universe (ADR-0002: line
types N, R and E, DI 0), realised or cancelled. It is not the realised flight: if the table
started from the realised ones, the cancellation target would have no denominator, and the
count of scheduled movements per airport-day-hour, which is what an
airport actually has on the day before, would be biased downwards precisely on the
days with cancellations.

Five targets, all declared in `src/airline_delays/schema/columns.py` (layer `ml`):

| target | definition | where it exists |
|---|---|---|
| `late15_arr` | arrival more than 15 min late | realised flight, time not suspect, and actual time present **or** no alteration reported (ADR-0017) |
| `late30_arr` | arrival more than 30 min late | same |
| `arr_delay_min` | signed arrival delay, in minutes | same |
| `late15_dep` | departure more than 15 min late | same |
| `cancelled` | flight cancelled | **every** row |

Three rules decide whether a flight has a delay target, and all three are recorded:

1. **ADR-0017, reading B.** In the files from 2000 to 2009 the actual time is a
   field of the "Boletim de Alteração de Vôo" (Flight Alteration Bulletin), issued under IAC 1504 only "sempre que
   houver alguma alteração" (whenever there is any alteration) (introduction and §3.1; times and code in §4.2 n, o,
   p). An empty field on a realised flight is therefore the **absence of a reported
   alteration**: the delay is 0 and the row receives the flag `on_time_no_bav`. The
   reading holds only for realised flights of years up to 2009 whose carrier has class
   FSC, LCC or regional in `groups.csv`; for `other` and unlabelled carriers
   (foreign ones and the non-operating side of a code-share, whose null rate is 83.0%
   against 72.9% for those in scope (2000-2009, replication universe), and
   90% to 100% in the sceptical reviewer's 2005 cut over all flights) the empty field
   remains unknown and the flight **is left without a target**. The review panel that decided this is in
   `docs/notes/review-panel-adr0012.md`; the null rate by carrier and year is in
   `reports/prediction/null_actual_by_carrier.csv`, written by
   `scripts/null_actual_by_carrier.py` (`just null-actual-by-carrier`, which
   needs `data/staged/`).
2. **ADR-0015.** An actual time one day or more away from the scheduled one
   (|delay| ≥ 1,440 min) is a month-typing error in the files, not operations.
   The flight is still a row of the table (it was scheduled and it occupied the slot)
   but it leaves every delay target. The flag comes from staging itself, in the column
   `actual_time_suspect`.
3. **A cancelled flight has no delay.** Cancellation is a target of its own.

The second rule removes 5,218 flights out of 10,177,300 (0.05%), with peaks in 2003 (1,032) and
2013 (990). The first **includes** 3,709,179 flights that the previous reading left
without a target, and leaves out 260,387 realised flights without a readable arrival:
260,004 of carriers out of scope from 2000 to 2009, and 383 from 2010 to 2013.
What remains is **8,666,538** flights with an arrival target, against 4,965,966 under reading A,
counted before ADR-0034; the sum closes exactly with the 8,932,143 realised flights (8,666,538 +
260,387 + 5,218).

Reading B is an **on-time performance floor**: an unreported delay counts as
on time, so the rate before 2010 is a lower bound. The alternative is not
neutral: reading A conditioned on the outcome and returned rates of 88% to 94% before
2010 against 24.3% in 2010, a step that originates at the layout boundary and not in
operations.

The effect, year by year:

| year | scheduled flights | realised | with target | no alteration | % of realised | out of scope | suspect | rate > 15 min | cancellation | previous leg | previous arrival known |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2000 | 659,223 | 586,934 | 553,453 | 436,964 | 74.4% | 33,239 | 242 | 19.1% | 11.0% | 39.1% | 83.6% |
| 2001 | 691,543 | 610,637 | 581,633 | 433,975 | 71.1% | 28,903 | 101 | 21.9% | 11.7% | 39.4% | 84.1% |
| 2002 | 678,870 | 564,304 | 535,036 | 404,661 | 71.7% | 29,215 | 53 | 21.3% | 16.9% | 39.0% | 79.6% |
| 2003 | 565,583 | 431,569 | 409,983 | 311,800 | 72.2% | 20,554 | 1,032 | 18.0% | 23.7% | 38.3% | 73.7% |
| 2004 | 536,490 | 456,262 | 438,506 | 328,429 | 72.0% | 17,460 | 296 | 19.9% | 15.0% | 38.1% | 81.1% |
| 2005 | 552,045 | 476,184 | 455,087 | 317,214 | 66.6% | 20,724 | 373 | 25.6% | 13.7% | 36.7% | 80.7% |
| 2006 | 588,639 | 493,852 | 465,175 | 311,100 | 63.0% | 28,583 | 94 | 30.2% | 16.1% | 35.6% | 78.1% |
| 2007 | 641,618 | 513,068 | 477,325 | 268,004 | 52.2% | 35,496 | 247 | 41.1% | 20.0% | 34.8% | 73.2% |
| 2008 | 663,777 | 600,120 | 574,534 | 395,495 | 65.9% | 25,416 | 170 | 28.6% | 9.6% | 30.7% | 85.0% |
| 2009 | 743,397 | 673,843 | 653,213 | 501,537 | 74.4% | 20,414 | 216 | 20.5% | 9.4% | 29.6% | 86.9% |
| 2010 | 864,317 | 789,378 | 788,869 | 0 | 0.0% | 112 | 397 | 23.8% | 8.7% | 29.2% | 92.0% |
| 2011 | 982,947 | 898,815 | 898,033 | 0 | 0.0% | 145 | 637 | 24.5% | 8.6% | 28.5% | 92.1% |
| 2012 | 1,023,975 | 942,585 | 942,100 | 0 | 0.0% | 115 | 370 | 21.5% | 7.9% | 25.1% | 91.4% |
| 2013 | 984,876 | 894,592 | 893,591 | 0 | 0.0% | 11 | 990 | 16.3% | 9.2% | 19.9% | 91.1% |

Two columns change the reading of everything that follows. **"no alteration"** is
what reading B admits: 52% to 75% of the realised flights of each year between 2000 and
2009, zero from 2010 onwards, because the new layout stamps an actual time on
practically every flight. **"previous arrival known"** is the fraction of links whose previous leg
has a readable arrival, 73% to 87% before 2010 against 91% to 92% after: even under
reading B the information on the inbound leg is more complete in the new layout.

The rate of "more than 15 minutes" now lies between 16% and 41% across the whole series, without the
2009 → 2010 step that reading A produced (88% against 24%). The 2007 peak
(41.1%) is the 2006-2007 air traffic crisis ("apagão aéreo"), and it appears because the series became comparable,
not in spite of that. The 2010 layout break is still a break of
**instrument** (before it the target comes from an exception bulletin, after it from a
universal stamp), and that is what the sensitivity block of section 4.3 measures.

## 2. The two horizons

The classic error of the delay prediction literature is to mix day-before
information with gate information and report a single number. Here they are two declared
problems (ADR-0009):

**Day ahead (key `D-1`).** 46 features: calendar (month, day of the week, weekend,
holiday under federal law, optional public holiday, holiday window, high season),
scheduled network (scheduled departure and arrival hour, scheduled block, position
of the leg in the day's chain), geography (ICAO and node of origin and destination, type of
route, great-circle distance, metropolitan area, slot-coordinated
airport), scheduled congestion (scheduled movements in the airport-day-hour and in the whole
day, on both sides, and the p90 peak-hour flag), carrier (carrier, group,
class, share of the route and of the airport in the previous month, months on the route), and
closed-window history.

**Inbound delay known (key `H-1`; ADR-0026 gave it this name, for what it knows and not for a clock).** The same 46 plus three, all about the **previous leg** of the same
flight number on the same day: the delay with which it arrived, whether it exceeded 15 minutes,
whether it was cancelled. Nothing from the flight itself. The delay of the previous leg follows the same
reading B as the target (ADR-0017): if it is a realised pre-2010 flight of a carrier in
scope and without an actual time, it arrived with no alteration reported, and that is what the
feature carries. The alternative would be to feed the model with one convention and
hold it to another.

The previous leg exists for 19.9% (2013) to 39.4% (2001) of the flights. The link is
a scheduled one (same day, same carrier, same number, scheduled arrival at the
origin airport of this flight before the scheduled departure) and the matching is done
by ICAO, not by node: an aircraft that lands at Congonhas does not take off from
Guarulhos.

**Records that tie (ADR-0033).** Some days hold two records of one flight number at the same scheduled
minute, equal in every field or with different outcomes. The position of the leg in the day (`leg_index`)
is one plus the number of legs scheduled to leave earlier, so tied legs share it: a tie-break would have
to read the outcome, which the day before does not know. The inbound leg is the one scheduled to arrive
last. Where two records share that minute, the table reads, in this order, the one that flew before the
one that was cancelled, a time not marked as suspect (ADR-0015) before a suspect one, a written arrival
before an empty one, and the later arrival before the earlier.

**What was wrong until 2026-12-23.** The two steps sorted by the scheduled time alone, and DuckDB
returned tied records in either order. Two builds from the same staged files and the same code differed
in 584 of 10,200,560 rows, the size of the table before ADR-0034, in 11 of the 14 years; with `leg_index` left out, 24 of them still differed.
Sorting the rows before writing, the change of 2026-12-22, fixed their order and not their values. The
table with the rule differs from those two builds in 23,871 and 23,879 rows, and in 16 and 32 with
`leg_index` left out: the rest are duplicated records that now share a position. The counts by year are
in `reports/prediction/build_comparison.json`, written by `scripts/compare_modelling_tables.py`.

The scheduled turnaround (`prev_turnaround_min`) and the flag for the existence of the leg
(`prev_leg`) belong to the **day before**: they are already in the published schedule. Only the outcome of the
previous leg belongs to the second horizon.

## 3. The leakage rule, and the checks around it

The rule was written before the first feature (ADR-0009). In
`src/airline_delays/prediction/leakage.py` it is executable: the checks run on the versioned sample in
`tests/fixtures/` at every `pytest` and on the real dataset at every
`just predict`, with the result written to `reports/prediction/leakage.json`.
They are of two kinds. A leakage check reads the values of a feature and asks whether they use only
information available when the forecast is made. An integrity check reads names, keys, targets or the
calendar, and passing it does not rule out a leak.

The stored run holds 5 leakage checks:

| leakage check | result |
|---|---|
| `lag_windows_closed` | ok: over 1,535,377 rows where t-1 and t differ: 1.0000 match t-1, 0.0000 match t (pandas 2.3.3) |
| `movements_from_schedule` | ok: 1.0000 of 1,644,099 rows match a recount from sched_dep/sched_arr (a dataset reusing the staged dep_hour, which falls back to actual_dep, would not) |
| `first_year_has_no_p90` | ok: 2000: 0 rows carry a p90 flag (must be 0); later years: 983,891 of 984,876 |
| `lagged_features_use_earlier_months` | ok: 14 lagged features of 1,644,099 rows in 24 months, rebuilt from earlier months only: at least 1.0000 of the rows match, 1.0000 for flight_no_late15_l3 |
| `inbound_delay_ignores_the_clock` | ok: 393,190 inbound delays compared with the leg's own arrival, 0 differ; 379,890 of them are of legs that had not landed one hour before departure, and 0 readable delays are withheld |

and 6 integrity checks:

| integrity check | result |
|---|---|
| `features_exclude_post_departure` | ok: 49 features checked against 13 forbidden names and 3 prefixes |
| `targets_are_not_features` | ok: 5 targets and 6 diagnostics kept out of both horizons |
| `horizons_are_nested` | ok: H-1 adds ['prev_arr_delay_min', 'prev_late15', 'prev_cancelled'] to D-1's 46 features |
| `previous_leg_precedes_departure` | ok: 453,493 linked legs, 0 with a negative turnaround, 0 with none, 0 turnarounds on unlinked flights |
| `targets_null_without_actual` | ok: 33,250 realised flights out of scope for reading B keep no arrival target (ADR-0017), 436,964 are read as no alteration reported, and 1,232 suspect timestamps are excluded (ADR-0015); 0 rows disagreeing |
| `calendar_matches_the_table` | ok: 92 dated holidays, 27,396 flagged flights, 0 wrong |

The last two leakage checks were written after the run of 2026-09-05; the run of 2026-12-23 is the first
to hold them on the real dataset. `lagged_features_use_earlier_months` rebuilds each of the 14 features read from earlier months,
`flight_no_late15_l3` included, with the flight's own month and everything later removed.
`inbound_delay_ignores_the_clock` compares the feature of the second horizon with the inbound leg's own
arrival delay, landed or not one hour before departure (ADR-0026).

Two of the stored checks deserve an explanation.

**`movements_from_schedule`.** The staged layer has `dep_hour` and `arr_hour`, and it is
tempting to reuse them. They will not do: `src/airline_delays/staging/build.py` computes them over
`coalesce(sched_dep, actual_dep)`, that is, they **fall back to the actual time** when the
scheduled one is missing. A flight without a scheduled departure would enter the dataset with a
post-take-off hour and nothing would break. `src/airline_delays/prediction/dataset.py` recomputes the hours only
from `sched_dep`/`sched_arr` and discards the rows left without an hour; the
check recounts the movements per airport-day-hour from the scheduled time
in `data/staged/` and requires full agreement.

**`lag_windows_closed`.** This is the executable form of the leakage that this repository
has already measured in itself: in the panel run, the `fsc_prdeldep` of the **same month** took
an R² from 0.58 to 0.82. The check compares each `route_late15_l1` with the rate of the
route in *t-1* **and** in *t*, in the cells where the two differ, and requires it to match
the first and not the second. A companion test
(`test_a_planted_leak_is_caught`) plants the leakage on purpose and requires the
check to fail. Without it, the check could be passing because it does not look.

The peak-hour flag (`origin_p90_hour`, `dest_p90_hour`) is also a closed
window: it compares the scheduled movements of the hour with the p90 of the **previous calendar
year** of the airport itself, not of the current year. It is the ADR-0007 proxy with the
window closed, and by construction the first year of any build is left without the
flag, which is what the check `first_year_has_no_p90` verifies.

## 4. Main result: rolling origin

Train from 2002 up to *y-2*, choose the number of trees on *y-1* by early stopping, and
test on *y*, for each test year from 2006 to 2013 (ADR-0009). XGBoost `hist`,
native categoricals, identical hyperparameters in all folds and in both
horizons: the result of this phase is the evaluation design, not a tuned
model. The hyperparameter values are in `reports/prediction/rolling.json`
(`meta.params`) and printed in `reports/prediction/results.md`. The two
naive baselines use the prevalence of the previous month and fall back to the
base rate of the training years where the previous month observed nothing: filling in
with the rate of the test year itself would give the baseline a look at the answer.

| test year | n test | base rate | day ahead AUC | day ahead PR-AUC | day ahead Brier | inbound delay known AUC | inbound delay known PR-AUC | inbound delay known Brier | route t-1 AUC | route t-1 Brier | group t-1 AUC | group t-1 Brier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2006 | 465,175 | 0.302 | 0.729 | 0.522 | 0.190 | 0.824 | 0.726 | 0.147 | 0.673 | 0.195 | 0.641 | 0.200 |
| 2007 | 477,325 | 0.411 | 0.740 | 0.643 | 0.206 | 0.823 | 0.787 | 0.168 | 0.647 | 0.227 | 0.609 | 0.232 |
| 2008 | 574,534 | 0.286 | 0.728 | 0.517 | 0.179 | 0.792 | 0.658 | 0.154 | 0.648 | 0.194 | 0.629 | 0.195 |
| 2009 | 653,213 | 0.205 | 0.733 | 0.459 | 0.141 | 0.790 | 0.578 | 0.124 | 0.640 | 0.156 | 0.639 | 0.155 |
| 2010 | 788,869 | 0.238 | 0.725 | 0.452 | 0.160 | 0.793 | 0.609 | 0.138 | 0.629 | 0.176 | 0.633 | 0.175 |
| 2011 | 898,033 | 0.245 | 0.717 | 0.463 | 0.163 | 0.778 | 0.600 | 0.144 | 0.611 | 0.181 | 0.595 | 0.183 |
| 2012 | 942,100 | 0.215 | 0.718 | 0.423 | 0.150 | 0.767 | 0.546 | 0.135 | 0.608 | 0.165 | 0.549 | 0.168 |
| 2013 | 893,591 | 0.163 | 0.718 | 0.351 | 0.123 | 0.758 | 0.467 | 0.113 | 0.613 | 0.134 | 0.566 | 0.135 |

The run is of 2026-12-23, on a table without the repeated records (ADR-0034). It is the second correction
of the stored scores. `reports/prediction/run_comparison.md`, written by
`scripts/compare_prediction_runs.py`, sets every score before and after each one side by side. The largest
change over the 16 cells of this table was:

| Correction | Largest change in AUC | Largest change in Brier |
|---|---|---|
| ties and the order of the rows (ADR-0033), from the run of 2026-09-05 | 0.0019 in AUC | 0.0010 in Brier |
| repeated records kept once (ADR-0034) | 0.0057 in AUC | 0.0023 in Brier |

The second correction moves 2009 most, at both horizons. The test year itself changes there: it loses
12,194 of its 665,407 flights with a target. The test flights of 2006 and 2008 are the same, and what moves
their scores is the training and validation rows.

Four readings.

**The horizon with the inbound delay known gains in every year**, between 0.04 and 0.09 points of AUC: in
2006 it goes from 0.729 to 0.824, in 2013 from 0.718 to 0.758. It is the same finding as in the
recent literature (FlightSense, 2026: AUC 0.732 with the schedule, 0.875 with
propagation), obtained here without a *tail number*, only with the flight number, and diluted
by the 65% to 80% of flights without an identifiable link, for which the inbound delay adds
nothing. The table in section 4.1 shows the effect without that dilution. The gain follows
the fraction of flights with a link, which falls from 35.1% in 2006 to 19.8% in 2013: it is larger
in the first test years and smaller in the last ones. These are eight folds, and this is an
observed pattern, not a test.

**The naive baselines are not straw men.** The prevalence of the route in the previous
month returns an AUC of 0.61 to 0.67 and already ranks the flights well above chance. The
model has to be read as a gain over it, not over 0.5.

**The eight folds are now comparable with one another.** The day-ahead model lies between 0.717 and 0.740
and the one with the inbound delay known between 0.758 and 0.824 in the eight years, without the collapse that reading A produced
in 2010 and 2011 (0.638 and 0.636). That collapse did not belong to the model: it was the first
test year whose sample was the complete schedule while the training set was still a
sample selected on the outcome. With reading B, training and test measure the same
quantity across the whole series, and what remains of the variation between folds is operations.

**The base rate varies and the Brier varies with it.** 2007 has a base rate of 0.411 (the air traffic crisis) and a
Brier of 0.206; 2013 has a base rate of 0.163 and a Brier of 0.123. Comparing Briers across folds without
looking at the base rate alongside is comparing different things. The AUC, which is invariant
to prevalence, is the column that can be compared directly.

### 4.1. Only where a linked inbound leg exists

The inbound delay only says something where the previous leg exists. The two horizons are
re-evaluated on exactly those rows, so that the difference is the horizon and not
the population.

| year | linked share | n linked | day ahead AUC | inbound delay known AUC | day ahead Brier | inbound delay known Brier |
|---|---|---|---|---|---|---|
| 2006 | 35.1% | 163,136 | 0.731 | 0.925 | 0.198 | 0.086 |
| 2007 | 34.3% | 163,788 | 0.760 | 0.934 | 0.203 | 0.091 |
| 2008 | 30.1% | 173,131 | 0.749 | 0.910 | 0.179 | 0.099 |
| 2009 | 29.4% | 191,789 | 0.728 | 0.893 | 0.145 | 0.087 |
| 2010 | 29.4% | 231,789 | 0.715 | 0.897 | 0.164 | 0.093 |
| 2011 | 28.7% | 258,114 | 0.709 | 0.881 | 0.170 | 0.103 |
| 2012 | 25.0% | 235,399 | 0.710 | 0.871 | 0.160 | 0.100 |
| 2013 | 19.8% | 177,255 | 0.709 | 0.870 | 0.137 | 0.086 |

Here the inbound delay appears for what it is: in 2013 the AUC rises from 0.709 to 0.870 and the Brier
falls from 0.137 to 0.086 over the same 177,255 rows. Across the whole series the AUC
gain in the linked subset lies between 0.16 and 0.19 points, in favour of the second horizon
against the day before, measured on the same population.

### 4.2. Fixed split (illustrative)

Training 2002-2010, validation 2011, test 2012-2013: the design that the literature
uses. Reported because it is comparable, not because it answers better.

| target | n test | base rate | day ahead AUC | day ahead PR-AUC | day ahead Brier | inbound delay known AUC | inbound delay known PR-AUC | inbound delay known Brier |
|---|---|---|---|---|---|---|---|---|
| `late15_arr` | 1,835,691 | 0.189 | 0.719 | 0.393 | 0.137 | 0.764 | 0.512 | 0.125 |
| `late30_arr` | 1,835,691 | 0.090 | 0.705 | 0.207 | 0.078 | 0.765 | 0.374 | 0.069 |
| `late15_dep` | 1,835,691 | 0.164 | 0.680 | 0.300 | 0.129 | 0.744 | 0.458 | 0.115 |
| `cancelled` | 2,008,851 | 0.085 | 0.724 | 0.228 | 0.074 | 0.790 | 0.388 | 0.065 |

The target `cancelled` is the only one defined over the whole schedule, without the exclusions of
ADR-0015 or ADR-0017; the second horizon on it must be read with care, because by then
the cancellation has often already been decided. The fixed split returns, for
`late15_arr`, an AUC of 0.719 on the day before against 0.717 to 0.740 for the eight folds of the
rolling origin: a single number, without the information on how performance moves
along the series, which is the reason why the rolling origin is the main result.

### 4.3. Sensitivity: reading A beside reading B

Reading A, superseded by ADR-0017, treated an empty actual time as
*unknown*. The "A" columns come from the previous run, preserved in
`reports/prediction/rolling_reading_A.json`; nothing was re-estimated under the superseded
convention, because re-estimating gives the impression that the two are live alternatives.

| test year | n A | n B | base rate A | base rate B | day ahead AUC A | day ahead AUC B | inbound delay known AUC A | inbound delay known AUC B | day ahead Brier A | day ahead Brier B |
|---|---|---|---|---|---|---|---|---|---|---|
| 2006 | 154,073 | 465,175 | 0.911 | 0.302 | 0.810 | 0.729 | 0.864 | 0.824 | 0.065 | 0.190 |
| 2007 | 209,328 | 477,325 | 0.936 | 0.411 | 0.788 | 0.740 | 0.840 | 0.823 | 0.050 | 0.206 |
| 2008 | 179,046 | 574,534 | 0.918 | 0.286 | 0.761 | 0.728 | 0.803 | 0.792 | 0.067 | 0.179 |
| 2009 | 152,604 | 653,213 | 0.883 | 0.205 | 0.767 | 0.733 | 0.804 | 0.790 | 0.086 | 0.141 |
| 2010 | 796,389 | 788,869 | 0.243 | 0.238 | 0.638 | 0.725 | 0.736 | 0.793 | 0.250 | 0.160 |
| 2011 | 898,100 | 898,033 | 0.245 | 0.245 | 0.636 | 0.717 | 0.735 | 0.778 | 0.203 | 0.163 |
| 2012 | 942,104 | 942,100 | 0.215 | 0.215 | 0.698 | 0.718 | 0.754 | 0.767 | 0.153 | 0.150 |
| 2013 | 893,657 | 893,591 | 0.163 | 0.163 | 0.711 | 0.718 | 0.749 | 0.758 | 0.124 | 0.123 |

**From 2010 onwards the comparison is like for like** (the two readings
see the same data; the difference in `n` is the calendar-year adjustment of ADR-0016 and,
in 2010 above all, the repeated records, which the run under reading A still counted), and that
is where the finding is: reading B gains 0.087 points of
AUC in 2010 (0.638 → 0.725), 0.081 in 2011, 0.020 in 2012 and 0.006 in 2013, with the
2010 Brier falling from 0.250 to 0.160. The gain comes entirely from the **training set**: under
reading A, a model tested on 2010 had been trained almost entirely on flights
with a recorded occurrence, a sample selected on the outcome, and the effect
shrinks as the new-layout years enter the training set, until it almost disappears
in 2013. This is evidence that reading A distorted the learning, not only the
count.

**Before 2010 the two columns are not comparable** and the table exists to
show why: the test base rate goes from 0.911 to 0.302 in 2006, because the
test population is a different one. An AUC of 0.810 over 154,073 flights that had
an occurrence and one of 0.729 over 465,175 scheduled flights do not measure the same
problem, and the first is not "better".

## 5. What the model uses

Drop in test AUC when the column is shuffled, in the last fold of the rolling
origin (test 2013), mean of 3 repetitions over a sample of 250,000 rows
of the test set. The generated page prints the total gain of each feature alongside. The
two measures answer different questions: gain rewards the feature that the
trees use, permutation rewards the feature on which the metric depends. That is why
the two rankings can diverge.

| # | day ahead feature | AUC drop | inbound delay known feature | AUC drop |
|---|---|---|---|---|
| 1 | `flight_no_late15_l3` | 0.1047 | `flight_no_late15_l3` | 0.0742 |
| 2 | `sched_block_min` | 0.0600 | `sched_block_min` | 0.0672 |
| 3 | `distance_km` | 0.0401 | `prev_arr_delay_min` | 0.0479 |
| 4 | `month` | 0.0158 | `distance_km` | 0.0462 |
| 5 | `origin_movements_hour` | 0.0099 | `prev_turnaround_min` | 0.0143 |
| 6 | `dow` | 0.0076 | `month` | 0.0119 |
| 7 | `route_late15_l1` | 0.0071 | `origin_movements_hour` | 0.0111 |
| 8 | `sched_dep_hour` | 0.0055 | `dow` | 0.0066 |
| 9 | `origin_icao` | 0.0041 | `origin_icao` | 0.0052 |
| 10 | `dest_icao` | 0.0028 | `route_late15_l1` | 0.0046 |

The ranking says four things.

The first: the history of the **flight number itself** over the three previous months is
the strongest single feature in both horizons (a drop of 0.105 in the AUC of the day-ahead model and
0.073 in that of the model with the inbound delay known). A schedule carries structural delay by time of day and by segment, and
the flight number is the finest identifier available without aircraft type.

The second: `sched_block_min` comes second in both horizons; `distance_km` is third on the day ahead
and fourth with the inbound delay known. They are almost the same information (the scheduled block is distance plus the carrier's buffer),
and it is the **buffer** that carries the signal: a segment with a generous block absorbs
departure delay before arrival.

The third is methodological. `prev_arr_delay_min` appears 3rd at the second horizon, with a drop
of 0.048, far below what section 4.1 shows (0.16 to 0.19 points of AUC in the
linked subset). The reason is known: `prev_late15` is the same signal
binarised, and shuffling one feature while leaving its substitute intact underestimates
both: `prev_late15` alone drops 0.0007. **Permutation importance with
correlated features measures what is irreplaceable, not what matters**; for
the value of the horizon, the comparison between the table in section 4 and the one in 4.1 is the
right measure.

The fourth is negative and worth recording: the peak-hour flag, the slot flag and
the metropolitan area contribute almost nothing after conditioning on the airport and
the hour (on the day ahead `origin_p90_hour` drops 0.0002, `origin_slot_coordinated`, `origin_metro`
and `dest_p90_hour` about zero or negative). This is consistent with ADR-0007 (the
p90 proxy is internal to the VRA and does not replace declared capacity) and with the fact that
the origin ICAO already carries what is structural about that airport. Scheduled
congestion does contribute, through `origin_movements_hour`: 5th on the day ahead (0.0099) and
7th with the inbound delay known (0.0111).

### 5.1. Calibration

The table below is the 2013 fold, one of the better ones. The eight folds are in
`reports/prediction/results.md` and are read in Appendix A of the study, section 6: in 2006 the
day-ahead model predicted 0.224 on average and observed 0.302.

| bin | n | share | mean predicted | observed |
|---|---|---|---|---|
| 0.0-0.1 | 272,201 | 30.5% | 0.068 | 0.062 |
| 0.1-0.2 | 347,919 | 38.9% | 0.145 | 0.133 |
| 0.2-0.3 | 158,937 | 17.8% | 0.243 | 0.231 |
| 0.3-0.4 | 65,562 | 7.3% | 0.343 | 0.332 |
| 0.4-0.5 | 28,116 | 3.1% | 0.444 | 0.426 |
| 0.5-0.6 | 12,375 | 1.4% | 0.543 | 0.531 |
| 0.6-0.7 | 5,013 | 0.6% | 0.646 | 0.600 |
| 0.7-0.8 | 2,579 | 0.3% | 0.742 | 0.699 |
| 0.8-0.9 | 704 | 0.1% | 0.843 | 0.656 |
| 0.9-1.0 | 185 | 0.0% | 0.931 | 0.568 |

Test fold 2013, day-ahead horizon. Up to 0.6 of predicted probability (99.1% of the
rows) the calibration is good: the difference between predicted and observed lies at 0.006
to 0.018. Above that the model becomes overconfident, and increasingly so: it predicts 0.742
where it observes 0.699 (2,579 flights), 0.843 where it observes 0.656 (704) and 0.931 where
it observes 0.568 (185). It is not a practical problem at this volume (the three bins together
are 0.4% of the rows), and it is the kind of thing that the AUC alone does not show. The base rate
of the training years does not explain the direction of the error across folds: it was below the test
year's in 2008, when the model predicted too much, and above it in 2010, when it predicted too little. The bins of the second horizon are in
`reports/prediction/calibration.json`.

## 6. Cost

One DuckDB scan per **calendar year** of `data/staged/` builds the whole dataset.
The directory `year=YYYY` is the year of the source file and not that of the flight (ADR-0016,
`year_source_sql()` of `src/airline_delays/fact/build.py`); each year is materialised once in a temporary table and all the aggregates of that year
(movements per airport-day-hour, monthly rates by flight number, the rotation
link) come out of that same materialisation. The monthly rates that need earlier
years come from the already versioned fact table
(`data/analysis/fact_group_route_month.parquet`, ADR-0014) plus a remainder of three
months carried from one iteration to the next. No year is read twice.

| step | time | output |
|---|---|---|
| dataset build (14 years) | 27 s | 10,177,300 rows, 65 columns, 162 MB |
| rolling origin, 8 folds x 2 horizons | 747 s | `reports/prediction/rolling.json` |
| fixed split, 4 targets x 2 horizons | 774.5 s | `reports/prediction/fixed.json` |
| permutation importances (2 horizons), by difference | 105 s | `reports/prediction/importance.json` |
| **total `uv run airline-delays predict`** | **1,658 s** | 28 min on 8 threads, 16 GB |

These are the times of one run, on 2026-12-23, on one machine (Appendix B of the study, section 10;
`reports/prediction/dataset.json`, `runtime`). They are a measurement, not a
promise: the runs before it recorded 1,310 s, earlier on the same day, and 2,344 s on 2026-09-05. The most expensive fold is 2013 (259 s): it trains on
5,695,761 flights with a target, validates on 942,100 and tests on 893,591. Peak memory,
not measured again in this run, was recorded as 1.8 GB before, because `src/airline_delays/prediction/split.py` reads and filters one year at a time.

## 7. Declared limits

1. **Reading B is a floor, and the instrument changes in 2010** (ADR-0017). Before
   2010 the target comes from an exception bulletin: a delay that the carrier did not report
   counts as on time, and the published rate is a lower bound. From 2010 onwards
   almost every realised flight has an actual time. The table in section 1 gives the flag
   `on_time_no_bav` by year precisely so that the change of instrument is
   visible, and section 4.3 gives the metrics under reading A alongside.
2. **The second horizon is named for what it knows, not for a clock (ADR-0026).** The previous leg may
   land after the cut-off of one hour before the scheduled departure. The dataset carries
   `prev_arr_known_h1` (1 when the actual arrival of the previous leg occurred at
   least 60 minutes before) and the manifest reports the fraction by year: 2.0% to 5.5% of the
   links with a readable arrival over the fourteen years (`reports/prediction/dataset.json`,
   `by_year`, `prev_arr_known_h1_share`), and 3.0% to 5.5% over 2010-2013, the years in which
   the arrival is recorded for every flight. The result is therefore a bound on what the inbound
   delay adds in this model, not the score of a forecast issued one hour ahead. The feature
   is **not** set to null, because the definition of the horizon is a recorded decision and not
   an estimate; but the number is in front of whoever uses this horizon as an operational
   forecast. Under reading B the arrival of the previous leg is readable in 73% to
   87% of the links before 2010 and in 91% to 92% after (column "previous arrival
   known" of section 1): for a flight without a BAV, "arrived at the scheduled time" is
   information that the day before already had.
3. **No meteorology.** The METAR of DECEA/REDEMET does not enter this phase. What
   exists is the share of weather codes at the airport in the previous month, which
   is lagged climatology, not a weather forecast. The available series has
   4.2 million METAR observations for 2000-2013; incorporating them is the extension
   with the highest expected return.
4. **No declared capacity.** The peak hour is the p90 proxy of ADR-0007 with the
   window closed on the previous year. `data/external/capacity.csv` has one row
   (Congonhas), and one row does not support a national panel.
5. **No aircraft type and no number of seats.** They exist only in the layout from 2010
   onwards; a feature that is born in the middle of the series breaks the temporal
   validation, which is the asset of this phase.
6. **The rotation link is by flight number, not by aircraft.** Without a *tail
   number*, which the VRA does not publish, the day's chain is that of the flight number, and
   19.9% to 39.4% of the flights have an identifiable link. It is a lower bound on what
   actual propagation explains.
7. **A single set of hyperparameters.** Nothing was tuned by fold or by
   horizon, on purpose: the result is the design, and a model tuned by fold
   would bring the temptation to choose the fold. A later pilot searched the settings on years
   before the first test year (section 9). The stored run keeps its own.
8. **Carriers of class `other` are left without a target before 2010.** They are 260,004 realised
   flights from 2000 to 2009 (foreign carriers, the non-operating side of a code-share,
   operators without a public profile). Reading B does not cover them, by recorded
   decision and not by omission (IAC 1504 art. 6.6); whether those segments should
   leave the universes altogether is an audit of its own, a candidate for ADR-0018.

## 8. How to reproduce

```bash
just predict-dataset   # the flight table, one scan per year of data/staged
just predict           # rebuilds the table and runs the full evaluation
uv run pytest -q       # includes the leakage and integrity checks on the fixture
uv run airline-delays predict --render   # rewrites results.md from the versioned JSON files
```

`data/derived/ml/` is git-ignored (ADR-0004): 162 MB of flight table do not enter
the repository. The 65 columns are declared in `src/airline_delays/schema/columns.py`,
rendered in `docs/dictionary.md` and described as a resource in
`datapackage.json`. Whoever clones the repository rebuilds the table in about 27 seconds and can check
it: `data/derived/ml/manifest.json` carries the sha256 of each year's file (`by_year`, `sha256`) and one
digest of the whole table (`table_sha256`), and a run copies both into `reports/prediction/dataset.json`.
Inside `data/derived/ml/`, `shasum -a 256 year=*/part-0.parquet | shasum -a 256` prints the same digest.
A Parquet file depends on the version that writes it, so the digests compare under the locked versions,
which the manifest also records (`tool_versions`). The digest of the table before ADR-0034 is
`builds.with_rule.table_sha256` of `reports/prediction/build_comparison.json`.

## 9. Pilots around the predictor

**[Extension]** Four pieces of work ask questions about this predictor and leave its stored run as it is.
Each has its protocol in a note of its own, and each reads the table by its digest.

| Pilot | What it asks | Note | Page | Command |
|---|---|---|---|---|
| ladder of model complexity | how much of the distance from the route's rule to XGBoost a linear model and one tree cover | `docs/notes/complexity-ladder-2026-12-23.md` | `reports/prediction/complexity_ladder.md` | `just complexity-ladder` |
| diagnostics of the ladder | why the linear model scores close to the boosted trees | the same note, "Diagnostics after the ladder" and "Discussion" | `reports/prediction/complexity_ladder_diagnostics.md` | `just ladder-diagnostics` |
| comparison of boosting libraries, closed | whether another library does better than this XGBoost at matched settings | `docs/notes/learners-first-protocol-2026-12-23.md`, `docs/notes/learners-second-protocol-2026-12-23.md` | `reports/prediction/learner_benchmark_second.md` | `just learners-report` for the page; for the fits, the docstring of `src/airline_delays/prediction/learner_benchmark.py`, in a separate environment |
| search over the settings of XGBoost | what settings chosen on 2002 to 2005 give on the eight test years, against the stored ones | `docs/notes/xgboost-tuning-2026-12-24.md` | `reports/prediction/xgboost_tuning.md` | `just xgboost-tuning` with the stage: `search`, `final` or `report` |

The linear model of the ladder is a logistic regression on the columns of section 2. It is not the
estimator of the article. Appendix A of the study, section 9, gives the reading of the first two, and
Appendix D, section 8, the outcome of the third. The readings of the fourth are in Appendix A,
section 10. Its criterion is met at both horizons, and the settings of this predictor are unchanged.
Whether the chosen ones replace them is a separate decision. The discussion in the pilot's note names
two checks to make before it.
