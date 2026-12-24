# airline-delays: task runner. `just` lists the recipes by pipeline stage.
# `just pipeline` runs stages 3-9 from data/staged/ (no network, nothing
# refitted, about two minutes); `just pipeline-full` adds the download, the
# parse and the prediction step of almost two hours. Every recipe is a thin wrapper over
# `uv run airline-delays <stage>`; see `uv run airline-delays --help`.

default:
    @just --list

# Stages 3-9 from data/staged/: reference, fact, panel, estimate, robustness, event-study, theory, exhibits, summary, check.
pipeline: reference fact panel estimate robustness event-study theory exhibits summary check-analysis

# Everything, from ANAC's servers to the numbers manifest (17 minutes of download and almost
# two hours of prediction, plus the stages between, Appendix B of the study, section 6).
pipeline-full: fetch stage reference fact panel estimate robustness event-study predict theory exhibits summary

[group('1-ingest')]
[doc('Download the monthly ANAC VRA CSVs into data/raw/ and check each against manifest.json (about 17 min, 2.2 GB)')]
fetch:
    uv run airline-delays fetch

[group('2-staging')]
[doc('Parse and clean the raw CSVs into data/staged/year=YYYY/part-0.parquet, one year at a time')]
stage:
    uv run airline-delays stage

[group('3-reference')]
[doc('Validate data/external: provenance on every row, primary keys, and the ADR sets the tables encode')]
reference:
    uv run airline-delays reference

[group('4-fact')]
[doc('The group x route x month fact table and its city projections (about 11 s on the full series)')]
fact:
    uv run airline-delays fact

[group('5-panel')]
[doc('The route-month reconstruction panel, then the dictionary and the datapackage')]
panel:
    uv run airline-delays panel
    uv run airline-delays dictionary
    uv run airline-delays datapackage

[group('5-panel')]
[doc('ADR-0014: rebuild the committed tables in memory and diff them; skips what data/derived/ lacks')]
check-analysis:
    uv run pytest -q -m analysis

[group('6-estimation')]
[doc("Curate the authors' final base into data/analysis/article_panel_route_month.* (ADR-0020; owner's machine)")]
article-panel source:
    uv run airline-delays article-panel --source "{{source}}"

[group('6-estimation')]
[doc('Tables 2-7 re-estimated on the article panel and compared with the published values -> reports/replication/')]
estimate *args:
    uv run airline-delays estimate {{args}}

[group('6-estimation')]
[doc('Extension: the columns under other inference choices, nearly excluded instruments, weak-instrument sets, the specification curve (under a minute) -> reports/replication/')]
robustness *args:
    uv run airline-delays robustness {{args}}

[group('6-estimation')]
[doc('[Extension] Table 3 with the controls entered flexibly: two gates, then the estimates -> reports/replication/')]
flexible-controls *args:
    uv run airline-delays flexible-controls {{args}}

[doc("[Extension] The low-cost carrier's arrival as a staggered event -> reports/extensions/ (about 9 s)")]
event-study *args:
    uv run airline-delays event-study {{args}}

[group('7-prediction')]
[doc('The flight-level modelling table -> data/derived/ml/ (one DuckDB scan per year, about 27 s)')]
predict-dataset:
    uv run airline-delays predict-dataset

[group('7-prediction')]
[doc('Rolling-origin XGBoost, both horizons, about 1 h 50 min in its last run -> reports/prediction/')]
predict *args:
    uv run airline-delays predict --rebuild {{args}}

[group('7-prediction')]
[doc('The null actual-arrival rate by carrier and year (ADR-0017); reads data/staged/ and groups.csv -> reports/prediction/null_actual_by_carrier.csv')]
null-actual-by-carrier:
    uv run python scripts/null_actual_by_carrier.py

[group('7-prediction')]
[doc('[Extension] A ladder of model complexity for the predictor, a pilot: a linear model and one tree between the simple rule and XGBoost, about 1 h 50 min; fits only what the JSON lacks -> reports/prediction/')]
complexity-ladder *args:
    uv run python -m airline_delays.prediction.complexity_ladder {{args}}

[group('7-prediction')]
[doc('[Extension] A search over the settings of XGBoost, chosen on 2002 to 2005 and read on 2006 to 2013: search, then a commit of the choice, then final; makes only the fits the file of fits lacks -> reports/prediction/')]
xgboost-tuning *args:
    uv run python -m airline_delays.prediction.xgboost_tuning {{args}}

[group('7-prediction')]
[doc('[Extension] Two checks before the searched settings are adopted: single, freeze, then a commit of the candidates, then path, about 75 minutes in all; makes only the fits the file of fits lacks -> reports/prediction/')]
xgboost-adoption *args:
    uv run python -m airline_delays.prediction.xgboost_adoption {{args}}

[group('7-prediction')]
[doc('[Extension] Why the linear model of the ladder scores close to XGBoost, nine diagnostics, about two hours; fits only what the JSON lacks -> reports/prediction/')]
ladder-diagnostics:
    uv run python -m airline_delays.prediction.complexity_ladder_diagnostics

# The fits of the comparison are closed and have no recipe. They need LightGBM and CatBoost,
# which uv.lock does not have; the docstring of learner_benchmark.py gives the commands for a
# separate environment.
[group('7-prediction')]
[doc('[Extension] The closed comparison of boosting libraries: its page from the stored fits, a few seconds, no fit; the fits need a separate environment -> reports/prediction/')]
learners-report:
    uv run python -m airline_delays.prediction.learner_benchmark report

[group('8-theory')]
[doc('The congestion model, the game of chapter 9, its three extensions and five discussions, derived and checked, with their figures -> reports/theory/')]
theory:
    uv run airline-delays theory

[group('8-theory')]
[doc('Run again every step of the archived sessions with language models that needs no model and no network, and list what moved (about 90 s)')]
discussions:
    uv run python discussions/2026-12-22/reproduce.py

[group('8-theory')]
[doc('[Extension] Carriers that learn at the airport stage, a pilot, about 45 minutes; `--render` writes the page from the JSON -> reports/theory/')]
learning *args:
    uv run airline-delays learning {{args}}

[group('8-theory')]
[doc('[Extension] Whether those carriers answer one that leaves, a pilot, about 35 minutes; `--render` writes the page from the JSON -> reports/theory/')]
punishment *args:
    uv run airline-delays punishment {{args}}

[group('9-reporting')]
[doc('The five evidence exhibits, figures and numbers -> reports/exhibits/ (a few seconds)')]
exhibits:
    uv run airline-delays exhibits

[group('9-reporting')]
[doc('reports/summary.json: every headline number the READMEs quote')]
summary:
    uv run airline-delays summary

[group('9-reporting')]
[doc('Check the publication metadata (datapackage, dictionary, CITATION) and print the release checklist')]
publish: summary
    uv run airline-delays datapackage --check
    uv run airline-delays dictionary --check
    uv run airline-delays summary --check
    uv run airline-delays zenodo-json --check
    uvx cffconvert --validate
    @echo "publish: metadata consistent. Next: tag the release (see ROADMAP.md), Zenodo archives it and mints the DOI."

[group('dev')]
[doc('The smallest end-to-end reproduction on the committed fixture, offline, about two seconds')]
demo:
    uv run python scripts/demo.py

[group('9-reporting')]
[doc('Full frictionless validation of datapackage.json, every row of every resource (about 8 min)')]
validate:
    uv run frictionless validate datapackage.json --type package

[group('dev')]
test:
    uv run pytest -q

[group('dev')]
lint:
    uv run ruff check .
    uv run ruff format --check .

[group('dev')]
[doc('pre-commit over the whole tree, plus every path and command quoted in the docs')]
check:
    uv run pre-commit run --all-files
    uv run python scripts/check_docs_paths.py
    uv run python scripts/check_markdown_math.py
