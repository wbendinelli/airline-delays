# Appendix B. How to reproduce every number in this study

This appendix is the practical guide. By the end of it, the reader knows how to
set up the environment, run the smallest reproduction in about one second,
re-estimate Tables 2-7 of Bendinelli, Bettini & Oliveira (2016,
*Transportation Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001) in
less than a minute, derive the model, and redo the whole chain from the ANAC
files, and knows which artefact and which command each number of each chapter
comes from. The times quoted are the ones measured and recorded in
`reports/summary.json`, with the key alongside.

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
(19,910 flight legs of 3 routes in the years 2004, 2009 and 2012:
`fixture.legs`, `fixture.routes`, `fixture.years`), from the staged legs to the
fact table, the reconstruction panel and Table 2, with no network, in about one
second once the environment exists (the first run is slower), writing only under `data/derived/demo/`. It is `scripts/demo.py`, and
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
`tables.md`. Measured time: 39.3 s (`estimation.seconds`).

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
unchanged tree changes nothing. About one second; no data are read.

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
| 1 | ingestion | `just fetch` | ANAC's monthly CSV files → `data/raw/` (168 files, 2.17 GB) and `data/raw/manifest.json`, with the sha256 of each file | 17.0 min | `reconstruction.raw.files`, `raw.gigabytes`, `raw.fetch_minutes` |
| 2 | staging | `just stage` | `data/raw/` → `data/staged/year=YYYY/part-0.parquet`, 13,652,322 flight legs | one year at a time | `reconstruction.staged.rows` |
| 3 | reference | `just reference` | validates every row of `data/external/*.csv`: source, URL, confidence grade and the sets of the ADRs | seconds | `external.*` |
| 4 | fact table | `just fact` | staged legs → `data/analysis/fact_group_route_month.parquet` (165,763 × 87) and the two city projections | 10.97 s | `reconstruction.fact.rows`, `fact.columns`, `fact.seconds` |
| 5 | panel | `just panel` | fact table → `data/analysis/panel_route_month.parquet` (31,313 × 228), then `docs/dictionary.md` and `datapackage.json` | 7.63 s | `reconstruction.panel.rows`, `panel.columns`, `panel.seconds` |
| 6 | article panel | `just article-panel` | the authors' final dataset → `data/analysis/article_panel_route_month.parquet` (24,589 × 52), once, on the first author's machine | n/a | `article_panel.rows`, `article_panel.columns` |
| 7 | estimation | `just estimate` | the article's estimation panel → `reports/replication/` | 39.3 s | `estimation.seconds` |
| 8 | prediction | `just predict-dataset`, `just predict` | staged legs → `data/derived/ml/` (10,200,560 rows) → `reports/prediction/` | 24.73 s; 2,344.2 s | `prediction.rows`, `prediction.dataset_build_seconds`, `prediction.runtime_seconds` |
| 9 | theory | `just theory` | `src/airline_delays/theory/` → `reports/theory/` (29 identities, 11 figures) | about one second | `theory.n_identities`, `theory.n_figures` |
| 10 | reports | `just summary` | the artefacts → `reports/summary.json` | seconds | n/a |

`just check-analysis` (ADR-0014) rebuilds in memory the versioned tables of
`data/analysis/` and fails when one of them no longer corresponds to the code.
`data/raw/`, `data/staged/` and `data/derived/` are regenerated and do not
enter git beyond their `README.md` files and `data/raw/manifest.json`.

## 7. Where each number of the study comes from

| Chapter | Artefact | Command |
|---|---|---|
| Overview | `reports/summary.json`; `src/airline_delays/estimation/published.json` | `just summary`; `just estimate` |
| 1. The economics of congestion | `reports/theory/figures.json` and `reports/theory/figures/` (Figures 1 to 5) | `just theory` |
| 2. Game theory: fundamentals | `reports/theory/model.json`, block `primer` | `just theory` |
| 3. The congestion game | `reports/theory/model.json` (`identities`, `reaction_slope`, `leader_follower`, `tolls`, `benchmarks`, `linear_closed_forms`, `inelastic`, `examples`, `comparative_statics`, `extension_lcc`); Figures 6 to 10 | `just theory` |
| 4. From the model to the hypotheses | `reports/theory/model.json`, block `bridge`; `src/airline_delays/estimation/published.json`; Figure 11 | `just theory` |
| 5. The data | `data/analysis/manifest.json`, `panel_manifest.json`, `article_panel_manifest.json`; `reports/summary.json` (`reconstruction`, `article_panel`) | `just fact`, `just panel`, `just summary` |
| 6. Specification and identification | `src/airline_delays/estimation/specification.py` (the constants of the specification); `reports/replication/results.json` (the identification statistics) | `just estimate` |
| 7. Results and replication | `reports/replication/results.json`, `summary.json`, `sensitivity.json`, `tables.md`; `src/airline_delays/estimation/published.json`; `reports/summary.json` (`estimation`, `published`) | `just estimate`, `just summary` |
| 8. The reception | no number measured here; the works cited are in [`bibliography.md`](bibliography.md) | n/a |
| Appendix A | `reports/prediction/*.json`; `reports/summary.json` (`prediction`) | `just predict-dataset`, `just predict`, `just summary` |
| Appendix D | `docs/dictionary.md`; `reports/summary.json` (`reconstruction.article_columns_missing`, `external`, `prediction`) | `just panel`, `just summary` |
| Appendix E | `reports/replication/robustness.json`, rendered in `robustness.md` and in the tables of the appendix | `just robustness` |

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
