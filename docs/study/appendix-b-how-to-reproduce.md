# Appendix B. How to reproduce every number in this study

This appendix is the practical guide. By the end of it, the reader knows how to
set up the environment, run the smallest reproduction in about two seconds,
re-estimate Tables 2-7 of Bendinelli, Bettini & Oliveira (2016,
*Transportation Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001) in
less than a minute, derive the model, and redo the whole chain from the ANAC
files, and knows which artefact and which command each number of each chapter
comes from. Sections 9 to 12 give what a journal's data editor asks for: the
program behind every table and figure, the computational requirements, the
randomness and the template, item by item. The times quoted are the ones
measured and recorded in `reports/summary.json`, with the key alongside, and in
section 10 those of `reports/requirements.json`.

## 1. The environment

Python 3.12 managed by `uv`; `just` as the recipe runner. The CLI is
`airline-delays <stage>`, and each recipe of the `justfile` wraps one of its
commands.

```bash
git clone https://github.com/wbendinelli/airline-delays.git
cd airline-delays && uv sync
uv run airline-delays --help      # the stages, in the order of the chain
just --list                       # the recipes, grouped by stage
```

Anyone who is going to change the repository also installs the pre-commit
hooks, `uv run pre-commit install`; the contribution policy is
`CONTRIBUTING.md`.

## 2. The smallest reproduction: `just demo`

It runs the chain end to end on the sample versioned in `tests/fixtures/`
(19,715 flight legs of 3 routes in the years 2004, 2009 and 2012:
`fixture.legs`, `fixture.routes`, `fixture.years`), from the staged legs to the
fact table, the reconstruction panel and Table 2, with no network, in about two
seconds once the environment exists (the first run is slower), writing only under `data/derived/demo/`. It is `scripts/demo.py`, and
`tests/test_demo.py` keeps it working.

```bash
just demo
```

## 3. Tables 2-7: `just estimate`

It re-estimates the six tables on the article's estimation panel,
`data/analysis/article_panel_route_month.parquet` (24,589 route-months × 52
columns: `article_panel.rows`, `article_panel.columns`), compares them cell by
cell with the published tables in
`src/airline_delays/estimation/published.json` and writes
`reports/replication/results.json`, `summary.json`, `sensitivity.json` and
`tables.md`. No file of the run carries its time; the measured time is in
section 10 (`estimation.seconds`).

```bash
just estimate                                   # the six tables, the scoreboard and the sensitivity
uv run airline-delays estimate --tables table2,table3
uv run airline-delays estimate --rescore        # rebuilds summary.json and tables.md without re-estimating
uv run airline-delays estimate --panel other_panel.parquet --outdir output/
```

Another route-month panel enters through `--panel` if it brings the
`REQUIRED_COLUMNS` contract of `src/airline_delays/estimation/specification.py`;
one that lacks a column is refused with the name of what is missing. The test
suite includes the replication freshness test, which re-estimates the tables on
the versioned panel and fails when `reports/replication/results.json` has
fallen behind.

## 4. The model: `just theory`

It derives the model with `sympy`, checks the 29 identities
(`theory.n_identities`, `theory.n_holding`), draws the 11 figures
(`theory.n_figures`) and writes `reports/theory/model.json`, `figures.json`,
`figures/*.svg` and `results.md`, with no timestamp: a second run on an
unchanged tree changes nothing. About twenty seconds for the whole recipe
(section 10); no data are read.

```bash
just theory
uv run pytest tests/test_theory.py -q   # pins every identity and fails if the report has fallen behind
```

## 5. The numbers manifest: `just summary`

It reads the manifests of `data/`, the tables of `data/analysis/`, the reports
of `reports/` and `DECISIONS.md`, and writes `reports/summary.json`, the only
place from which the entry pages, and this study, take numbers.
`airline-delays summary --check` fails when the versioned file differs from a
rebuild; `scripts/check_prose_numbers.py` refuses in the entry pages any number
that is not one of its values; `tests/test_summary.py` fails when it falls
behind.

```bash
just summary
uv run airline-delays summary --check
uv run python scripts/check_prose_numbers.py docs/study/appendix-b-how-to-reproduce.md
```

## 6. The full chain

A machine with 16 GB and 10 cores redoes everything from the ANAC files, one
year at a time, never two full scans of `data/raw/` at once, because a single
scan of the fourteen partitions with a wide `GROUP BY` is what makes the
machine swap. `just pipeline` runs, from `data/staged/`, stages 3, 4, 5, 7 and
9, the `just summary` of stage 10 (reference, fact table, panel, estimation,
theory and the numbers manifest) and, last, `just check-analysis`, with no
network and without refitting anything; `just pipeline-full` adds the download,
the parse and the prediction (stages 1, 2 and 8). Stage 6 runs only once, on the
first author's machine.

| # | Stage | Recipe | Reads → writes | Measured time | Key in `reports/summary.json` |
|---|---|---|---|---|---|
| 1 | ingestion | `just fetch` | ANAC's monthly CSV files → `data/raw/` (168 files, 2.17 GB), each checked against its size and sha256 in `data/raw/manifest.json` | 17.0 min | `reconstruction.raw.files`, `raw.gigabytes`, `raw.fetch_minutes` |
| 2 | staging | `just stage` | `data/raw/` → `data/staged/year=YYYY/part-0.parquet`, 13,618,329 flight legs | one year at a time | `reconstruction.staged.rows` |
| 3 | reference | `just reference` | validates every row of `data/external/*.csv`: source, URL, confidence grade and the sets of the ADRs | seconds | `external.*` |
| 4 | fact table | `just fact` | staged legs → `data/analysis/fact_group_route_month.parquet` (165,763 × 87) and the two city projections | 8.95 s | `reconstruction.fact.rows`, `fact.columns`, `fact.seconds` |
| 5 | panel | `just panel` | fact table → `data/analysis/panel_route_month.parquet` (31,313 × 228), then `docs/dictionary.md` and `datapackage.json` | 7.3 s | `reconstruction.panel.rows`, `panel.columns`, `panel.seconds` |
| 6 | article panel | `just article-panel` | the authors' final dataset → `data/analysis/article_panel_route_month.parquet` (24,589 × 52), once, on the first author's machine | n/a | `article_panel.rows`, `article_panel.columns` |
| 7 | estimation | `just estimate` | the article's estimation panel → `reports/replication/` | section 10 | `estimation.seconds` |
| 8 | prediction | `just predict-dataset`, `just predict` | staged legs → `data/derived/ml/` (10,177,300 rows) → `reports/prediction/` | 27.72 s; 6,746.2 s | `prediction.rows`, `prediction.dataset_build_seconds`, `prediction.runtime_seconds` |
| 9 | theory | `just theory` | `src/airline_delays/theory/` → `reports/theory/` (29 identities, 11 figures) | section 10 | `theory.n_identities`, `theory.n_figures` |
| 10 | reports | `just summary` | the artefacts → `reports/summary.json` | seconds | n/a |

`just check-analysis` (ADR-0014) rebuilds in memory the versioned tables of
`data/analysis/` and fails when one of them no longer corresponds to the code.
`data/raw/`, `data/staged/` and `data/derived/` are regenerated and do not
enter git beyond their `README.md` files and `data/raw/manifest.json`.

### The pilots on the predictor, outside the chain

**[Extension]** Four pilots on the predictor (Appendix A, sections 9 to 11) need the
modelling table of stage 8 and are started by hand. Each checks the digest of the
table first, keeps every fit as it ends, and on a second start fits only what is
missing. The committed reports are complete, so under the locked versions none of
these commands fits anything again. The first two add the start to the JSON and
rewrite the page. The other two rewrite their reports from the stored fits. All four fit
the settings before ADR-0035 where they mean the predictor's, and read the run of that
time from `reports/prediction/rolling_before_adr_0035.json`.

```bash
just complexity-ladder       # the linear model and the single trees, about 1 h 50 min from nothing
just ladder-diagnostics      # the nine diagnostics, about two hours from nothing
just xgboost-tuning report   # the search over the settings: its page from the stored fits
just xgboost-adoption report # the two checks before the adoption: their page from the stored fits
```

From nothing the search has two stages with a commit between them.
`just xgboost-tuning search` took 78.6 minutes on the clock and writes the choice.
`just xgboost-tuning final` took 263.6 and does not start until the file of the
choice is committed. The checks have three, `single`, `freeze` and `path`, with a commit
before the last. Their fits took 2.8 and 72.8 minutes on the clock.

A fifth pilot, the comparison of boosting libraries (Appendix D, section 8), is
closed. Its page is rebuilt from the stored fits in the repository's own
environment:

```bash
just learners-report
```

Its fits need LightGBM and CatBoost, which `uv.lock` does not have and `uv sync`
does not install. The docstring of
`src/airline_delays/prediction/learner_benchmark.py` gives the versions and the
commands for a separate environment.

## 7. Where each number of the study comes from

| Chapter | Artefact | Command |
|---|---|---|
| Overview | `reports/summary.json`; `src/airline_delays/estimation/published.json` | `just summary`; `just estimate` |
| 1. The economics of congestion | `reports/theory/figures.json` and `reports/theory/figures/` (Figure 1; Figures 2 to 5 are shown in Appendix F) | `just theory` |
| 2. Game theory: fundamentals | `reports/theory/model.json`, block `primer`; Figure 6 | `just theory` |
| 3. The congestion game | `reports/theory/model.json` (`identities`, `reaction_slope`, `leader_follower`, `tolls`, `benchmarks`, `linear_closed_forms`, `inelastic`, `examples`, `comparative_statics`, `extension_lcc`); Figures 7, 9 and 10 (Figure 8 is shown in Appendix F) | `just theory` |
| 4. From the model to the hypotheses | `reports/theory/model.json`, block `bridge`; `src/airline_delays/estimation/published.json`; Figure 11 | `just theory` |
| 5. The data | `data/analysis/manifest.json`, `panel_manifest.json`, `article_panel_manifest.json`; `reports/summary.json` (`reconstruction`, `article_panel`) | `just fact`, `just panel`, `just summary` |
| 6. Specification and identification | `src/airline_delays/estimation/specification.py` (the constants of the specification); `reports/replication/results.json` (the identification statistics) | `just estimate` |
| 7. Results and replication | `reports/replication/results.json`, `summary.json`, `sensitivity.json`, `tables.md`; `src/airline_delays/estimation/published.json`; `reports/summary.json` (`estimation`, `published`) | `just estimate`, `just summary` |
| 8. The reception | no number measured here; the works cited are in [`bibliography.md`](bibliography.md) | n/a |
| 9. One game for two literatures | `reports/theory/unified.json`, rendered in `unified.md`; `reports/theory/figures/unified_two_concentrations.svg` | `just theory` |
| Appendix A | `reports/prediction/*.json`; `reports/summary.json` (`prediction`). For its section 9, `complexity_ladder.json` and `complexity_ladder_diagnostics.json` in the same directory, each rendered in its `.md`; for its section 10, `xgboost_tuning.json`, rendered in `xgboost_tuning.md`; for its section 11, `xgboost_adoption.json`, rendered in `xgboost_adoption.md` | `just predict-dataset`, `just predict`, `just summary`; for section 9, `just complexity-ladder` and `just ladder-diagnostics`; for section 10, `just xgboost-tuning`; for section 11, `just xgboost-adoption` |
| Appendix D | `docs/dictionary.md`; `reports/summary.json` (`reconstruction.article_columns_missing`, `external`, `prediction`). For the pilots of its section 8, `complexity_ladder.md`, `complexity_ladder_diagnostics.md`, `learner_benchmark_second.md`, `xgboost_tuning.md` and `xgboost_adoption.md` under `reports/prediction/` | `just panel`, `just summary`; for the pilots, section 6 |
| Appendix E | `reports/replication/robustness.json`, rendered in `robustness.md`; `exclusion.json` (section 8), `specification_curve.json` (section 9) and `identification.json` (sections 10 to 12) in the same directory; all four rendered in the tables of the appendix. `flexible_controls.json` (section 13), rendered in `flexible_controls.md` | `just robustness`; for section 13, `just flexible-controls` |
| Appendix F | `reports/theory/figures.json` and `reports/theory/figures/` (Figures 2, 3, 4, 5 and 8) | `just theory` |
| Appendix G | `reports/theory/discussions.json`, rendered in `discussions.md`; `reports/theory/figures/discussion_*.svg`. For the simulation of its section 7, `reports/theory/learning.json` and `punishment.json` | `just theory`; for the simulation, `just learning` and `just punishment` |

The numbers marked "(article, Table N)" are transcriptions of the published
tables; those marked "(monograph, outside document)" exist only in the author's
undergraduate monograph (USP, 2013). Neither is a measurement of this
repository.

## 8. The checks

Before opening a pull request, `just check` runs pre-commit over the whole
tree, the path and command checker and the Markdown checker; `just test` runs
the suite. Continuous integration repeats everything at every pull request, and
a failure is fixed at its cause, never by weakening the check.

```bash
uv run pytest -q                                   # the suite: fixture, versioned tables, replication, theory, leakage, vocabulary, numbers
uv run python scripts/check_docs_paths.py          # every path and command quoted in the READMEs, in docs/ and in the data guides exists
uv run python scripts/check_markdown_math.py       # inline maths as $`...`$, display in a ```math fence, tables and fences well formed
uv run python scripts/check_prose_numbers.py       # every number of the entry pages is a value of reports/summary.json
just check-analysis                                # the versioned tables of data/analysis/ correspond to the code (ADR-0014)
just publish                                       # dictionary, datapackage, summary and .zenodo.json are rebuilds; CITATION.cff valid
```

| CI job | What it guarantees |
|---|---|
| `lint` | `ruff check` and `ruff format --check` over the whole tree, and `mypy` over the package |
| `test` | `pytest` against the versioned sample and the tables of `data/analysis/`; no network, no `data/raw/` |
| `citation` | `CITATION.cff` valid against the schema |
| `docs-paths` | `scripts/check_docs_paths.py` and `scripts/check_markdown_math.py` |
| `metadata` | `docs/dictionary.md`, `datapackage.json`, `.zenodo.json` and `reports/summary.json` are rebuilds of the registry, the tables and the reports; the data package validates |
| `docs-lint` | `README.md` follows the `research` profile of `.sapians-repo.yml` |
| `security` | `gitleaks` scans the whole history |

## 9. Every table and figure: program, output, command

This section answers the question a replicator asks first: which program makes
this table, and where does it land? The command in the last column rebuilds the
output from what is in git, unless the row says otherwise.

### The article

`src/airline_delays/estimation/run.py` runs every table; the program in the
second column holds that table's own specification. Each table is a section of
`reports/replication/tables.md` and a block of
`reports/replication/results.json`, under the key given.

| Table or figure of the article | Program | Output | Command |
|---|---|---|---|
| Table 1, delays, connections and concentration by period | none | not reproduced: its connecting-passenger column comes from Infraero's unpublished report (`docs/data-availability.md`, source 13) | n/a |
| Table 2, descriptive statistics and correlations | `src/airline_delays/estimation/table2.py` | `tables.md`, "Table 2"; `results.json`, `table2` | `just estimate` |
| Table 3, 2SGMM | `src/airline_delays/estimation/table3.py` | `tables.md`, "Table 3"; `results.json`, `table3` | `just estimate` |
| Table 4, robustness, 2SGMM | `src/airline_delays/estimation/table4.py` | `tables.md`, "Table 4"; `results.json`, `table4` | `just estimate` |
| Table 5, LIML | `src/airline_delays/estimation/table5.py` | `tables.md`, "Table 5"; `results.json`, `table5` | `just estimate` |
| Table 6, OLS | `src/airline_delays/estimation/table6.py` | `tables.md`, "Table 6"; `results.json`, `table6` | `just estimate` |
| Table 7, departures, 2SGMM | `src/airline_delays/estimation/table7.py` | `tables.md`, "Table 7"; `results.json`, `table7` | `just estimate` |
| Figure 1, conceptual model | none | not reproduced: a diagram, with no data behind it | n/a |

One statistic of Tables 3-7 is left empty on purpose, the F (chapter 7, section
8). Numbers that the article gives only in its running text are not reproduced
one by one. To estimate a single table without overwriting the committed
report, give another directory:
`uv run airline-delays estimate --tables table3 --outdir output/`.

### The generated reports

| Output | Program | Command | Runs from git alone |
|---|---|---|---|
| `reports/replication/summary.json`, the scorecard and the sign reversals | `src/airline_delays/estimation/compare.py` | `just estimate` | yes |
| `reports/replication/sensitivity.json`, the seasonal dummies | `src/airline_delays/estimation/sensitivity.py` | `just estimate` | yes |
| `reports/replication/robustness.json` and `robustness.md`, the estimates under other inference choices (Appendix E) | `src/airline_delays/estimation/robustness.py`, written by `robustness_report.py` | `just robustness` | yes |
| `reports/replication/exclusion.json`, the intervals when the instruments are only nearly excluded (Appendix E, section 8) | `src/airline_delays/estimation/exclusion.py`, written by `robustness_report.py` | `just robustness` | yes |
| `reports/replication/specification_curve.json` and `figures/specification_curve_rthhi.svg` and `specification_curve_maxcthhi.svg`, every combination of the choices (Appendix E, section 9) | `src/airline_delays/estimation/specification_curve.py`, drawn by `src/airline_delays/reporting/specification_curve_report.py` | `just robustness` | yes |
| `reports/replication/identification.json` and `figures/anderson_rubin_set.svg`, the Anderson-Rubin sets, the instruments left out one at a time and the route-months the log-odds drops (Appendix E, sections 10 to 12) | `src/airline_delays/estimation/identification.py`, drawn by `src/airline_delays/reporting/identification_report.py` | `just robustness` | yes |
| `reports/replication/flexible_controls.json` and `flexible_controls.md`, the first stage with the controls entered flexibly (Appendix E, section 13) | `src/airline_delays/estimation/flexible_controls.py`, written by `flexible_controls_report.py` | `just flexible-controls`, a long run that no other recipe starts | yes |
| `reports/theory/model.json` and `reports/theory/results.md`, the model | `src/airline_delays/theory/model.py`, `equilibrium.py`, `families.py`, `primer.py`, `bridge.py`, gathered by `run.py` | `just theory` | yes |
| `reports/theory/figures.json` and `reports/theory/figures/*.svg`, Figures 1 to 11 of this study | `src/airline_delays/theory/figures.py`, functions `fig1` to `fig11` | `just theory` | yes |
| `reports/theory/unified.json`, `unified.md` and `figures/unified_two_concentrations.svg`, the game of chapter 9 | `src/airline_delays/theory/unified.py`, written by `unified_report.py` | `just theory` | yes |
| `reports/theory/extensions.json`, `extensions.md` and `figures/extension_fringe.svg`, `extension_entry.svg` and `extension_instruments.svg`, the three extensions of the game (`docs/extensions/`) | `src/airline_delays/theory/extensions.py`, written by `extensions_report.py` | `just theory` | yes |
| `reports/theory/discussions.json`, `discussions.md` and `figures/discussion_unequal.svg`, `discussion_margin.svg`, `discussion_endpoints.svg`, `discussion_buffer.svg` and `discussion_repeated.svg`, the five discussions of Appendix G | `src/airline_delays/theory/discussions.py`, written by `discussions_report.py` | `just theory` | yes |
| `reports/theory/learning.json`, `learning.md` and `figures/learning_carriers.svg`, the carriers that learn (Appendix G, section 7) | `src/airline_delays/theory/learning.py`, written by `learning_report.py` | `just learning`, a long run that no other recipe starts | yes |
| `reports/theory/punishment.json`, `punishment.md` and `figures/learning_punishment.svg`, the answer to a carrier that leaves (Appendix G, section 7) | `src/airline_delays/theory/punishment.py`, written by `punishment_report.py` | `just punishment`, a long run that no other recipe starts | yes |
| `reports/exhibits/*.json`, `results.md` and `figures/*.svg`, the five evidence exhibits | `src/airline_delays/reporting/exhibits.py` | `just exhibits` | yes |
| `reports/extensions/entry_event_study.json`, `entry_event_study.md` and its figure, an extension | `src/airline_delays/estimation/event_study.py`, written by `src/airline_delays/reporting/event_study_report.py` | `just event-study` | yes |
| `reports/prediction/dataset.json`, the accounting of the modelling table | `src/airline_delays/prediction/dataset.py`, written by `run.py` | `just predict` | no: `data/staged/` |
| `reports/prediction/leakage.json`, the leakage and integrity checks | `src/airline_delays/prediction/leakage.py` | `just predict` | no: `data/staged/` |
| `reports/prediction/rolling.json`, `fixed.json`, `calibration.json`, `importance.json` | `src/airline_delays/prediction/run.py`, with `train.py`, `split.py` and `evaluate.py` | `just predict` | no: `data/staged/` |
| `reports/prediction/results.md` | `src/airline_delays/prediction/run.py` | `uv run airline-delays predict --render` | yes: re-rendered from the committed JSON; `just predict` also rebuilds that JSON |
| `reports/prediction/null_actual_by_carrier.csv` | `scripts/null_actual_by_carrier.py` | `uv run python scripts/null_actual_by_carrier.py` | no: `data/staged/` |
| `reports/prediction/rolling_reading_A.json`, `dataset_reading_A.json` | an earlier run, kept for comparison (`docs/notes/prediction.md`) | none: the current code does not rewrite them | no |
| `reports/prediction/rolling_before_adr_0035.json`, `dataset_before_adr_0035.json` | the run before the searched settings were adopted (ADR-0035), which the pilots read (Appendix A, section 11) | none: they are copies | no |
| `reports/prediction/build_comparison.json`, how many rows differ between builds of the modelling table | `scripts/compare_modelling_tables.py` | none: two of its three builds came from code that did not repeat itself (ADR-0033) | no |
| `reports/prediction/run_comparison.json`, `run_comparison.md`, the stored scores before and after each refit | `scripts/compare_prediction_runs.py` | `uv run python scripts/compare_prediction_runs.py --render` | yes: the page from the JSON; the JSON reads the earlier runs from the git history |
| `reports/prediction/complexity_ladder.json` and `complexity_ladder.md`, the ladder of model complexity (Appendix A, section 9) | `src/airline_delays/prediction/complexity_ladder.py` | `just complexity-ladder`, a long run that no other recipe starts | no: `data/staged/` |
| `reports/prediction/complexity_ladder_diagnostics.json` and `complexity_ladder_diagnostics.md`, why the linear model scores close to the boosted trees (Appendix A, section 9) | `src/airline_delays/prediction/complexity_ladder_diagnostics.py` | `just ladder-diagnostics`, a long run that no other recipe starts | no: `data/staged/` |
| `reports/prediction/xgboost_tuning_trials.jsonl`, `xgboost_tuning_choice.json`, `xgboost_tuning.json` and `xgboost_tuning.md`, the search over the settings of XGBoost (Appendix A, section 10) | `src/airline_delays/prediction/xgboost_tuning.py` | `just xgboost-tuning search`, a commit, `just xgboost-tuning final`; `just xgboost-tuning report` for the last two files alone | yes: the `.json` and the page, from the `.jsonl` and the choice; the fits need `data/staged/` |
| `reports/prediction/xgboost_adoption_fits.jsonl`, `xgboost_adoption_candidates.json`, `xgboost_adoption.json` and `xgboost_adoption.md`, the two checks before the searched settings were adopted (Appendix A, section 11) | `src/airline_delays/prediction/xgboost_adoption.py` | `just xgboost-adoption single`, `just xgboost-adoption freeze`, a commit, `just xgboost-adoption path`; `just xgboost-adoption report` rewrites the last two | the report, yes: from the `.jsonl`; the fits, no: `data/staged/` |
| `reports/prediction/learner_benchmark_second.jsonl`, `learner_benchmark_second.json` and `learner_benchmark_second.md`, the closed comparison of boosting libraries (Appendix D, section 8) | `src/airline_delays/prediction/learner_benchmark.py` | `just learners-report` | yes: the `.json` and the page, from the `.jsonl`; the fits need `data/staged/` and a separate environment |
| `reports/prediction/learner_benchmark.jsonl`, `learner_benchmark.json` and `learner_benchmark.md`, the first protocol of that comparison | an earlier version of the same module, at commit `fc89094` (`docs/notes/learners-first-protocol-2026-12-23.md`) | none: the current code does not rewrite them | no |
| `reports/staging_profile.json`, what staging dropped and what stays, by year | `scripts/profile_staged.py` | `uv run python scripts/profile_staged.py` | no: `data/raw/` |
| `reports/repeated_records.json`, the records equal in every field, before the rule of ADR-0034 | `scripts/measure_repeated_records.py` | `uv run python scripts/measure_repeated_records.py` | no: `data/raw/` and `data/staged/` |
| `reports/requirements.json`, the measurements of section 10 | `scripts/measure_requirements.py` | `uv run python scripts/measure_requirements.py` | yes |
| `reports/summary.json`, the numbers manifest | `src/airline_delays/reporting/summary.py` | `just summary` | yes |
| `docs/dictionary.md` and `datapackage.json` | `src/airline_delays/schema/dictionary.py`, `datapackage.py` | `uv run airline-delays dictionary`; `uv run airline-delays datapackage` | yes |
| `.zenodo.json` | `src/airline_delays/schema/zenodo.py` | `uv run airline-delays zenodo-json` | yes |

The figures of chapters 1 to 4 and of Appendix F are drawings of the model,
numbered by this study. None of them is a figure of the article.

## 10. Computational requirements

This section says what the offline recipes need. Every value is measured by
`scripts/measure_requirements.py` and stored in `reports/requirements.json`.

**Time and memory.** Three runs of each recipe, one after the other, on
2026-12-24. The time is the wall time of the whole command, start-up
included, once the environment exists. The memory is the largest resident set of
any single process.

| Recipe | What it does | Median time | Range | Peak memory |
|---|---|---|---|---|
| `just demo` | fixture to Table 2 | 1.9 s | 1.9 to 1.9 s | 743 MB |
| `just estimate` | Tables 2-7 and the sensitivity grid | 37.0 s | 36.8 to 37.2 s | 2,557 MB |
| `just robustness` | Appendix E: the columns under other choices | 43.1 s | 43.1 to 43.2 s | 1,650 MB |
| `just event-study` | the low-cost carrier's arrival as an event | 8.6 s | 8.5 to 8.6 s | 1,050 MB |
| `just theory` | the model, the game, its extensions and its discussions, with their figures | 18.8 s | 18.8 to 18.9 s | 183 MB |
| `just test` | the test suite | 241.4 s | 240.9 to 241.5 s | 3,080 MB |

The keys are `recipes.<name>.median_seconds`, `runs` and `max_peak_memory_mb`.
No other job was started on the machine, and `runs` keeps the load average
before each run. The times in sections 3, 4 and 6
come from inside the programs, on earlier runs, and leave out the start-up. The
six recipes together take a little less than six minutes at their median
times. The full chain is longer by its two
slow stages, the download (17.0 min) and the prediction (6,746.2 s), both in
section 6, each measured in one run.

**Outside the table.** `just learning` and `just punishment`, the simulation
of Appendix G, section 7, are long runs on several processes, and no other
recipe starts them. Each report keeps its own duration and its number of
processes under `meta.run`. The pilots on the predictor (section 6) are outside
it too. Their pages, under `reports/prediction/`, give the seconds of their fits.

**Machine.** Apple M5 (arm64), 10 cores, 16 GB of memory, macOS 27.4
(`machine`). Continuous integration runs the suite on Linux. Windows is not
tested.

**Storage.** The tracked files take 55 MB and the Python environment
606 MB (`storage`). The full chain adds ANAC's files, 2.17 GB
(`reconstruction.raw.gigabytes`), and the tables built from them.

**Software.** Python 3.12.13, uv 0.11.26 and just 1.59.0. `uv sync` installs the
versions fixed in `uv.lock`, dependencies of dependencies included. The direct
ones (`software`):

| Use | Packages |
|---|---|
| data | pandas 2.3.3, pyarrow 25.0.1, duckdb 1.5.5, numpy 2.5.2, pyreadstat 1.3.6, requests 2.34.2 |
| estimation | linearmodels 7.0, scipy 1.18.1 |
| prediction, and the learners of Appendix E, section 13 | xgboost 3.4.1, scikit-learn 1.9.0 |
| theory and figures | sympy 1.14.0, matplotlib 3.11.1 |
| command line | typer 0.27.2 |
| development and checks | pytest 9.1.1, pytest-cov 7.1.0, ruff 0.16.6, mypy 2.5.0, pre-commit 4.6.2, frictionless 5.19.0, jsonschema 4.26.0 |

No Stata licence is needed: the authors' Stata specification is ported to
Python (chapter 7, section 2).

## 11. Randomness

The replication draws no random number, and neither do the model, the game and
the checks of the theory layer. Nine places in the code do: two in the
prediction layer, the five pilots on the predictor, the pilot of Appendix E,
section 13, and the carriers that learn of Appendix G, section 7. Each carries
fixed seeds.

| Part | Random draws | Seed | What to expect from a second run |
|---|---|---|---|
| fact table, panels, reference tables | none | n/a | the same values; `just check-analysis` compares them |
| Tables 2-7 | none: closed-form estimators | n/a | the same coefficients; the test suite accepts a relative difference of 1e-6, the room that another linear algebra library needs |
| theory and figures | none | n/a | the same files, byte for byte on the same versions; the identifiers inside the SVGs come from a fixed string, not from a clock |
| gradient-boosted trees | rows and columns sampled for each tree | 0, key `random_state` of `DEFAULT_PARAMS` in `src/airline_delays/prediction/train.py`, which the settings of ADR-0035 leave as it is | the same modelling table, so the same rows to draw from: see below |
| permutation importance | rows sampled, one column shuffled at a time | 0, argument `seed` of `permutation_importance` in `src/airline_delays/prediction/evaluate.py` | the same modelling table, so the same rows to draw from: see below |
| the ladder of model complexity (Appendix A, section 9) | rows and columns sampled for the single tree; the linear model draws nothing | 0, that of the predictor | the same scores on the table with the stored digest; the four linear cells fitted twice gave the same scores (`reports/prediction/complexity_ladder.md`, "The linear fits") |
| the diagnostics of the ladder (Appendix A, section 9) | the days, months and rows held out, the rows of one training sample, and the trees | 0, and 0 to 4 for the spread over seeds, in `src/airline_delays/prediction/complexity_ladder_diagnostics.py` | the refits of the stored cells gave the stored scores (`reports/prediction/complexity_ladder_diagnostics.md`, section A) |
| the search over the settings of XGBoost (Appendix A, section 10) | the 49 settings drawn, and the rows and columns sampled for each tree | 20261224, `DRAW_SEED`, for the settings and 0 to 4 for the fits, in `src/airline_delays/prediction/xgboost_tuning.py` | the same settings, which `tests/test_prediction_xgboost_tuning.py` holds; with seed 0 the stored settings gave the stored scores in 11 of 16 cells, and the other five keep fewer trees under another stopping rule (`reports/prediction/xgboost_tuning.md`, "Gate 0") |
| the two checks before the adoption (Appendix A, section 11) | the rows and columns sampled for each tree | 0 to 4 on the search years and 0 on the test years, in `src/airline_delays/prediction/xgboost_adoption.py` | the earlier settings gave the scores of the run stored at the time in 16 of 16 cells (`reports/prediction/xgboost_adoption.md`, "Gate 0"), and the run stored now repeats the fits of the adopted ones, which `tests/test_prediction_settings.py` holds |
| the comparison of boosting libraries (Appendix D, section 8) | every random stream of each library | 0 to 4, `SEEDS` in `src/airline_delays/prediction/learner_benchmark.py` | XGBoost with seed 0 gave the stored scores to the last digit (`reports/prediction/learner_benchmark_second.md`, "Gate 0") |
| the controls entered flexibly (Appendix E, section 13) | the folds of routes, the trees and the forest, the signs of the simulated panels | 2016001 to 2016020, `SEEDS`, and 20161222, `SIMULATION_SEED`, in `src/airline_delays/estimation/flexible_controls.py` | the same estimate for the same seed, which `tests/test_flexible_controls.py` holds on a small panel; the committed report is one run |
| carriers that learn (Appendix G, section 7) | the exploration of each learner and the ties between its actions | 0 to 99, `SEEDS` in `src/airline_delays/theory/learning.py`, one generator for each seed and number of carriers | the same run for the same seed, which `tests/test_theory_learning.py` holds on short runs; each committed report is one run of the grid |
| test suite | synthetic panels | fixed in each test, for example `SEED` in `tests/test_estimation_kp.py` | the same verdicts |

**Why the committed scores are one draw.** Until 2026-12-22 the modelling
table was written in the order in which DuckDB returned the rows, and that order
is not fixed: three builds on the demonstration sample, on 2026-12-22, gave the
same rows in three different orders. With the same seed, a different order
samples different rows for each tree, so the scores could move from one rebuild
to the next. The table is now written sorted by every column. Three builds on
the same sample give the same files, byte for byte, and
`tests/test_prediction_row_order.py` holds the order. On the full series that
was not enough: two builds of 2026-12-23 differed in 584 of 10,200,560 rows,
because records that tie on a scheduled minute were read in either order. The
rule of ADR-0033 settles those ties, `tests/test_prediction_ties.py` holds it,
and `table_sha256` in `data/derived/ml/manifest.json` lets two builds be
compared. The scores committed in `reports/prediction/` are those of the run of
2026-12-24, fitted on a table with both changes and without the repeated records
(ADR-0034), whose digest is in `reports/prediction/dataset.json`. Three earlier
runs had the same seed and the settings before ADR-0035, the last of them on the same table. The AUC of a
rolling cell moved by up to 0.0019 with the first two changes, by up to 0.0057
with the third, and by up to 0.0114 with the settings of ADR-0035
(`reports/prediction/run_comparison.md`). Read the scores of Appendix A as one
draw. A new fit needs `data/staged/`, which is not in git. Where the table built
from it has the stored digest, `uv run pytest -k refit_repeats` fits the first
fold again at both horizons and requires the stored AUC, PR-AUC, Brier score and
number of trees to the last digit; elsewhere it skips. Tables 2-7 and the theory
do not depend on it.

## 12. The data editors' template, item by item

The Social Science Data Editors keep a template README for replication
packages
(`https://social-science-data-editors.github.io/template_README/template-README.html`,
the release candidate shown on 2026-12-22; the page states no version number).
A data editor who arrives with that list
finds each item here.

| Item of the template | Where it is |
|---|---|
| overview | `README.md`; sections 1 to 6 of this appendix |
| data availability and provenance, source by source | `docs/data-availability.md` |
| statement about rights; licences for data and code | `docs/data-availability.md`, "Licence, by layer"; [Appendix C](appendix-c-rights-and-licences.md); `LICENSE`; `LICENSE-CC-BY-4.0.md` |
| summary of availability | `docs/data-availability.md`, "Summary table": some data are not public (sources 9 and 13), and no table reproduced here needs them |
| data citations | `docs/data-availability.md`, "Data citations" |
| dataset list and codebook | `data/README.md`, `datapackage.json`, `docs/dictionary.md` |
| software requirements | section 10; `uv.lock` |
| controlled randomness | section 11 |
| memory, runtime and storage | section 10; section 6 for the full chain |
| description of programs | section 9; `scripts/README.md` |
| instructions to replicators | sections 1 to 6 |
| list of tables and programs | section 9 |
| references | [`bibliography.md`](bibliography.md) |

Three items cannot be provided. The date on which the authors downloaded
sources 3 and 4 is not recorded. The program that built their final dataset
from those sources is not here: the replication starts at the estimation panel.
And the panel has no DOI until the Zenodo deposit (`ROADMAP.md`).
