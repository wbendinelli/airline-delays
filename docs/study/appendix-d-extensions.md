# Appendix D. Extensions the repository already supports

This appendix lists the extensions that the design of Bendinelli, Bettini &
Oliveira (2016, *Transportation Research Part A* 85, 39-52, doi
10.1016/j.tra.2016.01.001) suggests and that this repository does not yet
close, and says, for each one, what already exists to build it, what is missing
and what the next concrete step is. "The architecture already supports it" is
not the same as "it is already done", and each section says which of the two is
the case. By the end of it, the reader knows where to start extending the
article without re-extracting ANAC's files.

## 1. Short and long run of the low-cost effect

**What is missing.** A pair of regressors that separates the recent entry of a
low-cost carrier from its consolidated presence does not exist in
`src/airline_delays/schema/columns.py`; the article's two dummies, `lcc` and
`maxalccfu`, measure presence, not the age of the presence.

**What already exists.** `data/external/groups.csv` carries `start` and `end`
dated to the month by airline and group (ADR-0003); the fact table marks the
entry and the exit of a group on the route (`is_entry`, `is_exit`,
`entry_lcc`); the prediction layer already carries, per flight,
`months_on_route` and `is_new_on_route`
(`docs/dictionary.md`). The next step is a function in
`src/airline_delays/fact/build.py` that, given a cut-off (the date of the
group's entry on the route, not a fixed calendar date), partitions
`sh_flights_lcc` into two regressors.

**What was done since.** The arrival itself was studied as a staggered event, in
[low-cost-entry-as-an-event.md](../extensions/low-cost-entry-as-an-event.md),
which goes beyond the article. It follows the incumbents' delays month by month
after the threat and after the entry, and is inconclusive on both. It does not
replace the pair of regressors described here.

## 2. Passenger-weighted HHI

**What already exists.** `passenger_weighted_hhi()`, in
`src/airline_delays/definitions/concentration.py`, has the right signature and
returns null until the source exists; the columns `rthhi`, `maxcthhi` and
`gmchhi` exist in the reconstruction panel, entirely null and documented as
such, and the versions by share of flights sit alongside under their own names,
`rthhi_flights` and `maxcthhi_flights` (`docs/dictionary.md`). The article's
estimation panel carries the authors' values.

**What is missing.** ANAC's statistical data, paid passengers by
airline-route-month (`docs/data-availability.md`, source 3), not collected. The
next step is a collection command for that source and a `join` on `route`,
`ym` and `group`, the three keys that the reconstruction panel already uses.
With it also come the article's seven instruments, today only in the estimation
panel (`reports/summary.json`, `reconstruction.article_columns_missing`).

## 3. The 30-minute threshold

**Already implemented.** `fsc_prdelarr1530` and `fsc_prdelarr30m`, and the
variants `fscc_`, `all_`, `lccfu_` and `lccclass_`, exist in the reconstruction
panel (`docs/dictionary.md`). The lineage is long: 30 minutes is the cut-off of
ANAC Resolution 218, on which ANAC computes its own delay percentages, and it
is the cut-off of the dependent variable of the author's undergraduate
monograph (USP, 2013), measured over another set of airlines and another
denominator (monograph, outside document); the article's fifteen-minute cut-off
is the US convention. `fsc_prdelarr30m` is the one that comes closest to the
2013 measure.

## 4. Meteorology (METAR)

**What is missing.** No METAR column exists here; the repository's weather
signal comes entirely from the justification codes of the VRA itself
(ADR-0005), as in the article.

**What already exists.** REDEMET/DECEA publishes the observations today
(`docs/data-availability.md`, source 9), and `flight_date`, `dep_hour`,
`origin_icao` and `dest_icao` already give the join key, station × hour, that
a METAR calls for. The next step is a collector parallel to
`src/airline_delays/ingest/download.py` and a new family of variables in
`src/airline_delays/prediction/dataset.py`, not in the fact table: the METAR
varies by hour, not by month. It is the extension with the highest expected
return for the predictor of
[`appendix-a-delay-prediction.md`](appendix-a-delay-prediction.md).

## 5. The price question

**What is missing.** Any fare column: ANAC's fare microdata
(`docs/data-availability.md`, source 4) are not collected here, and of them
only the low-cost presence dummies travel, inside the article's estimation
panel. The question, what internalisation does to fares, was carried forward by
Guo, Jiang and Wan (2018), who built on the article
([`08-reception.md`](08-reception.md)); the supporting reading on the link
between delay and price is Forbes (2008), which measures the effect of delays
on fares in the United States.

**What already exists.** The keys `route` and `ym` of the reconstruction panel
make a join with fare microdata aggregated by route-month direct, without
re-extracting the VRA.

## 6. Low-cost delay as a response variable

**Already implemented.** `lccfu_prdelarr` (the article's set of airlines,
Gol and Azul) and `lccclass_prdelarr` (the low-cost class, including Webjet
while independent) exist in the reconstruction panel
(`docs/dictionary.md`). Treating the delay of the low-cost carriers as a
response instead of a regressor is a choice of specification over columns that
already exist, not a data extension.

## 7. Designs at the airport level

**What already exists.** `origin_icao` and `dest_icao` sit beside the
metropolitan nodes in each flight leg of `data/staged/`, not in the route-month
panel, where a metropolitan node (`MRSP`, `MRRJ`, `MRBH`) groups airports by
design (ADR-0001). A design by airport does not need to reprocess the raw VRA:
it groups `data/staged/` by `origin_icao` and `dest_icao` instead of by
`origin_node` and `dest_node`, reusing all the cleaning already done in
staging.

**What is missing.** No table aggregated by airport, instead of by node,
exists today; only the per-flight table carries the right key.

## 8. Delay prediction per flight

**Done.** The design (the scheduled flight as the unit, the two horizons, the
rolling-origin evaluation from 2006 to 2013, the leakage and integrity checks) is fixed
in ADR-0009 and described in
[`appendix-a-delay-prediction.md`](appendix-a-delay-prediction.md). The
headline numbers (`reports/summary.json`, block `prediction.rolling`): AUC of
0.720 to 0.751 on the day ahead and of 0.764 to 0.830 with the inbound delay
known, a bound on what that feature adds, over the eight folds, against 0.608 to 0.673 for the route's prevalence in the previous
month; in the subset with a linked inbound leg, the second horizon reaches 0.873-0.937.

**What is missing.** Meteorology (section 4), declared capacity by airport
(`data/external/capacity.csv` has one row, `external.capacity`, and one row
does not support a national panel) and the audit of the code-share legs of the
non-operating carrier, a candidate for ADR-0018.

**What was done since.** Five pieces of work, each an **[Extension]**, ask
questions about the predictor. The last two led to new settings for it (ADR-0035).

- **[Extension] A ladder of model complexity.** A linear model and one tree were
  fitted between the simple rule and XGBoost. The linear model covers 0.927 of
  the distance in AUC to the boosted trees of that time
  (`reports/prediction/complexity_ladder.md`). It is a
  logistic regression on the predictor's columns, not the article's estimator.
  [Appendix A](appendix-a-delay-prediction.md), section 9, reads it.
- **[Extension] Why the linear model scores close to the boosted trees.** Nine
  diagnostics
  (`reports/prediction/complexity_ladder_diagnostics.md`). Most of what the trees
  learn beyond the line is tied to the months of the training years. The
  discussion is in `docs/notes/complexity-ladder-2026-12-23.md`.
- **[Extension] A comparison of boosting libraries, closed.** The question was
  whether another library, at settings matched to XGBoost's and with no tuning,
  does better by more than XGBoost differs from itself across seeds. The owner
  closed it with 53 of 80 fits made. XGBoost and LightGBM have their five seeds in
  the four cells. LightGBM passes the gate in one of them, and the rule asks for
  all four. CatBoost has no reading of the gate: two of its four cells are
  complete, and its mean AUC is below XGBoost's in both. TabM, a neural network,
  was never fitted. The grid is not complete, so the protocol reads no outcome, and
  XGBoost stays by the owner's decision. It was taken with those readings in view, as
  `docs/notes/learners-second-protocol-2026-12-23.md` records. The scores are in
  `reports/prediction/learner_benchmark_second.md`.
- **[Extension] A search over the settings of XGBoost.** Settings were drawn at
  random, one was chosen for each horizon on 2002 to 2005, and the choice was frozen
  before any test year was read. Against the stored settings, fitted again under the
  same rule and five seeds, the chosen ones gain in AUC in 7 of the eight test years
  on the day ahead and in 6 with the inbound delay known. They lose in Brier in none.
  The criterion fixed in advance is met at both horizons. PR-AUC, which it does not
  read, has one loss, in 2006 with the inbound delay known.
  [Appendix A](appendix-a-delay-prediction.md), section 10, has the
  readings and what must not be claimed, and
  `docs/notes/xgboost-tuning-2026-12-24.md` the protocol and the discussion.
- **[Extension] Two checks, and the adoption.** On the search years, one-hot splits alone
  were not level with the chosen settings. Fitted by the predictor's own code, with one
  seed, the chosen ones gain in AUC in 7 of the eight test years at each horizon and lose
  in Brier in none. ADR-0035 adopts them for arrivals more than 15 minutes late, and the
  stored run was fitted again. The other targets keep the earlier settings and are left
  for later. [Appendix A](appendix-a-delay-prediction.md), section 11, has the readings
  and the limits.

## 9. The question of the 2013 monograph

**What already exists.** The unit of the author's undergraduate monograph (USP,
2013), airline × route × month, with delays above 30 minutes, is the grain of
this repository's fact table: `arr_delayed_gt30` and `dep_delayed_gt30`
(`docs/dictionary.md`). The route HHI over planned flights that it regressed is
`rthhi_flights`; the mean flight time is `sched_block_mean_min`; the presence
of Gol and of Azul on the route is `pres_glo` and `pres_azu`; the entry of a
group on the route is `is_entry`. Its 38 airports
(`external.monograph_airports`) cover the 27 nodes of ADR-0001: 31 of them are
in `data/external/nodes.csv`, and the 7 absent ones are not capitals
(`scripts/monograph_airports.py`). The bridge between the model and the
regressors, variable by variable, is in
[`04-from-the-model-to-the-hypotheses.md`](04-from-the-model-to-the-hypotheses.md);
the model, in
[`03-the-congestion-game.md`](03-the-congestion-game.md).

**What is missing.** The dummy for Azul at its own airport requires the
airport-pair grain (section 7; ADR-0001 folds Viracopos into `MRSP`); the
airport CR2, computable from the fact table; the seats per aircraft
(HOTRAN, not collected); the monthly weather (section 4); and Infraero's
connecting passengers (`docs/data-availability.md`, source 13), with
`src/airline_delays/definitions/hubs.py` as a structural substitute. The
monograph's regression, N = 87,237 (monograph, outside document),
is not re-estimated here (`docs/notes/monograph-2013.md`); redoing it is a
decision of its own, an ADR, not an edit.

## Scope and next steps

Of the nine extensions, three already have a published number today: the
30-minute threshold, low-cost delay as a response and the prediction per
flight. The other six need a source not yet collected or a function not yet
written, and none of them was implemented in this appendix: describing the path
is not walking it. The step with the widest reach is source 3 of
`docs/data-availability.md`: with it the passenger HHIs enter the
reconstruction panel (section 2) and, from them, the article's seven
instruments, and the specification of
[`06-specification-and-identification.md`](06-specification-and-identification.md)
can be run on both panels.

## Where to check

- `docs/dictionary.md`: every column cited above, with type, unit, aggregation
  rule and definition; generated from `src/airline_delays/schema/columns.py`.
- `reports/summary.json`: `reconstruction.article_columns_missing`,
  `external.capacity`, `external.slots`, `external.monograph_airports`,
  `prediction.rolling`.
- `reports/prediction/complexity_ladder.md`,
  `reports/prediction/complexity_ladder_diagnostics.md`,
  `reports/prediction/learner_benchmark_second.md` and
  `reports/prediction/xgboost_tuning.md`: the four pilots of section 8.
- `docs/data-availability.md`: sources 3, 4, 6, 9 and 13, with holder, form of
  access and what depends on each one.
- `ROADMAP.md`, "Open items": the state of each open item.
- `scripts/monograph_airports.py`: prints the monograph's airport counts
  against the node map.
