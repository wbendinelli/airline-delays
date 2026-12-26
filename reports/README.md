# reports/

The generated results of `airline-delays`. Each stage that produces numbers
writes them here twice: as JSON, which the tests and the numbers manifest
read, and as a Markdown page a person reads. `summary.json` is the manifest
the READMEs quote. Nothing in this directory is typed by hand and nothing is
compiled: Markdown is the only format (`DECISIONS.md`, ADR-0023).

| Stage | Page to read | Files behind it | Written by |
|---|---|---|---|
| Theory | `theory/results.md` | `theory/model.json`, `theory/figures.json`, `theory/figures/*.svg` | `just theory` |
| Theory, one game for two literatures | `theory/unified.md` | `theory/unified.json`, `theory/figures/unified_two_concentrations.svg` | `just theory` |
| Theory, three extensions of the game | `theory/extensions.md` | `theory/extensions.json`, `theory/figures/extension_*.svg` | `just theory` |
| Theory, five discussions of what the game leaves out (extension) | `theory/discussions.md` | `theory/discussions.json`, `theory/figures/discussion_*.svg` | `just theory` |
| Theory, carriers that learn at the airport stage (extension, a pilot) | `theory/learning.md` | `theory/learning.json`, `theory/figures/learning_carriers.svg` | `just learning` |
| Theory, whether carriers that learn answer one that leaves (extension, a pilot) | `theory/punishment.md` | `theory/punishment.json`, `theory/figures/learning_punishment.svg` | `just punishment` |
| Replication | `replication/tables.md` | `replication/{results,summary,sensitivity}.json` | `just estimate` |
| Replication, other inference choices (extension) | `replication/robustness.md` | `replication/robustness.json` | `just robustness` |
| Replication, the controls entered flexibly (extension, a pilot that stopped at its first stage) | `replication/flexible_controls.md` | `replication/flexible_controls.json` | `just flexible-controls` |
| Prediction | `prediction/results.md` | `prediction/{rolling,fixed,calibration,importance,dataset,leakage}.json` `rolling_before_adr_0035.json` and `rolling_reading_A.json` | `just predict` |
| Prediction, a ladder of model complexity (extension, a pilot) | `prediction/complexity_ladder.md` | `prediction/complexity_ladder.json` | `just complexity-ladder` |
| Prediction, why the linear model of the ladder scores close to the boosted trees (extension) | `prediction/complexity_ladder_diagnostics.md` | `prediction/complexity_ladder_diagnostics.json` | `just ladder-diagnostics` |
| Prediction, a search over the settings of XGBoost (extension, a pilot) | `prediction/xgboost_tuning.md` | `prediction/xgboost_tuning.json`, `prediction/xgboost_tuning_choice.json`, `prediction/xgboost_tuning_trials.jsonl` | `just xgboost-tuning report`, from the stored fits; the stages `search` and `final` make them |
| Prediction, two checks before the searched settings are adopted (extension, a pilot) | `prediction/xgboost_adoption.md` | `prediction/xgboost_adoption.json`, `prediction/xgboost_adoption_candidates.json`, `prediction/xgboost_adoption_fits.jsonl` | `just xgboost-adoption report`, from the stored fits; the stages `single`, `freeze` and `path` make them |
| Prediction, a comparison of boosting libraries (extension, a pilot closed with part of its fits) | `prediction/learner_benchmark_second.md` | `prediction/learner_benchmark_second.{json,jsonl}` | `just learners-report`, from the stored fits; the fits need a separate environment |
| Evidence exhibits | `exhibits/results.md` | `exhibits/{delay_by_year,magnitudes,prediction_horizons,prediction_calibration,market_structure}.json`, `exhibits/figures/*.svg` | `just exhibits` |
| Extension: low-cost entry as an event | `extensions/entry_event_study.md` | `extensions/entry_event_study.json`, `extensions/figures/entry_event_study.svg` | `just event-study` |

The study that reads these numbers is `docs/study/`. The figures under
`theory/figures/` are drawn by `src/airline_delays/theory/figures.py` with
matplotlib in the SAPIANS figure style
(`src/airline_delays/theory/sapians_style.py`).

## What each directory holds

- `replication/`: `results.json` (every re-estimated cell of Tables 2-7 next
  to its published value), `summary.json` (the scorecard: sign agreement,
  gaps in published standard errors, the HHI sign-inversion count),
  `sensitivity.json` (the main coefficients across the seasonality cells) and
  `tables.md`, the same tables rendered for reading. Written by
  `airline-delays estimate` from the article's estimation panel, without the time
  or the date of the run. Beside them,
  `robustness.json` and `robustness.md`: the 2SGMM columns under inference
  choices the article did not make, `exclusion.json` (the same columns with nearly
  excluded instruments), `identification.json` (the sets the Anderson-Rubin test
  does not reject, the instruments left out one at a time, the route-months the
  log-odds drops), `specification_curve.json`, and the figure of the sets and the
  two of the curve under `replication/figures/`, all written by `airline-delays robustness`.
- `prediction/`: `rolling.json` (the headline: one entry per test year
  2006-2013, both horizons), `fixed.json` (the illustrative split, four
  targets), `calibration.json`, `importance.json`, `dataset.json` (the
  per-year accounting of the modelling table), `leakage.json` (the
  checks run against the real dataset), the sensitivity files
  `rolling_reading_A.json` and `dataset_reading_A.json`, the run before the
  searched settings were adopted (ADR-0035), kept as
  `rolling_before_adr_0035.json` and `dataset_before_adr_0035.json`,
  `null_actual_by_carrier.csv` and `results.md`. Written by
  `airline-delays predict`, except the four files of earlier runs, which are
  copies that no code rewrites, and the CSV, which `just null-actual-by-carrier`
  writes from `data/staged/`. The pilots read the copy of the run before
  ADR-0035, because that is the run they were compared with. Two comparisons sit beside them:
  `build_comparison.json`, two builds of the modelling table (ADR-0033),
  written by `scripts/compare_modelling_tables.py`; and
  `run_comparison.json` with `run_comparison.md`, the stored run before
  and after each time it was refitted, written by `scripts/compare_prediction_runs.py`.
  The pilots on the predictor, each an **[Extension]**, write their own files
  and change none of the above. `complexity_ladder.json` keeps each fit of the
  linear model and of the single trees, and `complexity_ladder_diagnostics.json`
  each reading of the diagnostics; each has its page beside it.
  `xgboost_tuning_trials.jsonl` keeps one line for each fit of the search over
  the settings, `xgboost_tuning_choice.json` the choice as frozen before any test
  year, and `xgboost_tuning.{json,md}` the readings.
  `xgboost_adoption_fits.jsonl` keeps one line for each fit of the two checks
  that followed the search, `xgboost_adoption_candidates.json` the candidates as
  frozen before the second check, and `xgboost_adoption.{json,md}` the readings.
  `learner_benchmark.{jsonl,json,md}` are the record of the first protocol of
  the comparison of libraries, which stopped at its gate 0, and
  `learner_benchmark_second.{jsonl,json,md}` that of the second. In both the
  `.jsonl` keeps one line for each fit, and the other two are written from it.
- `theory/`: `model.json` (every identity of the congestion model with
  whether it holds, the reaction-slope bounds, the tolls, numeric examples,
  comparative statics, the low-cost entrant extension, the primer's discrete
  game and the bridge to the article's published signs), `figures.json` (the
  parameters and labelled points of every figure), `figures/*.svg` (eleven
  figures) and `results.md`; and, for chapter 9 of the study, `unified.json`
  (assumptions, derived expressions, checks with their controls, illustration,
  and the published coefficients read from `replication/results.json`),
  `unified.md` and one more figure; and, for three pages of `docs/extensions/`,
  `extensions.json`, `extensions.md` and three figures. Written by `airline-delays theory` without a
  timestamp, so a second run on an unchanged tree changes nothing.
- `exhibits/`: five figures of the evidence and the numbers they draw:
  `delay_by_year.json` (late arrivals by year and the recorded events),
  `magnitudes.json` (the two concentration coefficients of Table 3, column (2),
  read in percentage points, with the definitions used),
  `prediction_horizons.json` (the two horizons by test year),
  `prediction_calibration.json` (predicted against observed, all eight folds) and
  `market_structure.json` (the four market-structure coefficients of the same
  column as published, re-estimated, clustered by route and by least squares), with
  `figures/*.svg` and `results.md`. Written by `airline-delays exhibits` from
  committed files only, without a timestamp.
- `requirements.json`: time and peak memory of the offline recipes, the
  machine and the software versions. Written by
  `scripts/measure_requirements.py`.
- `repeated_records.json`: the records of the VRA files equal in every field
  and what counting each once would move. Written by
  `scripts/measure_repeated_records.py` and read in
  `docs/notes/repeated-records.md`.
- `later_works.json`: 21 later works on market structure and delay, with the
  levels that each model carries, what it finds, whether it cites the article,
  and the counts. Written by `scripts/count_later_works.py` from the tables of
  `docs/notes/later-works-2026-12-26.md` and read in chapter 8.
- `staging_profile.json`: what staging read, dropped and kept, by year of the
  source file. Written by `scripts/profile_staged.py` and read in chapter 5
  and in `docs/notes/staging.md`.
- `summary.json`: every headline number the two READMEs, `data/README.md`
  and `CONTRIBUTING.md` quote, read from the manifests, the tables and the
  report files above by `airline-delays summary`; `scripts/check_prose_numbers.py`
  accepts no other number on those pages, and `tests/test_summary.py` fails
  when the committed file is stale.
