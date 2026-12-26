# scripts/

Entry points that sit outside the `airline_delays` package because they are
tools around it, not stages of it:

- `demo.py`: the smallest end-to-end reproduction: the committed fixture
  through the fact table and the reconstruction panel, then Table 2 on the
  article's estimation panel, offline, into the git-ignored
  `data/derived/demo/` (`just demo`).
- `make_fixture.py`: cuts the deterministic slices committed under
  `tests/fixtures/` from `data/raw/` and `data/staged/`
  (`uv run airline-delays fixture`).
- `profile_staged.py`: what staging read, dropped and kept, by year of the
  source file; it needs `data/raw/` and `data/staged/` and writes
  `reports/staging_profile.json`.
- `null_actual_by_carrier.py`: the null actual-arrival rate by carrier and
  year behind the scope of ADR-0017, written to
  `reports/prediction/null_actual_by_carrier.csv`; it reads `data/staged/` and
  `data/external/groups.csv` (`just null-actual-by-carrier`).
- `compare_modelling_tables.py`: how many rows differ between builds of
  `data/derived/ml/`, by year, with and without `leg_index`; it wrote
  `reports/prediction/build_comparison.json`, the evidence of ADR-0033, and
  compares a reader's build with another.
- `compare_prediction_runs.py`: every score of the stored run of the predictor
  beside the run it replaced, read from the git history, for each of the three
  times it was replaced, with the settings that changed and every value of
  `reports/summary.json` that moved; writes
  `reports/prediction/run_comparison.json` and `run_comparison.md`.
- `measure_repeated_records.py`: the records of the raw VRA files that are
  equal in every field, by file, month and universe, and what counting each
  once would move in the reconstruction panel, beside the article's estimation
  panel, before the rule of ADR-0034; it needs `data/raw/` and `data/staged/`, changes
  no table and writes `reports/repeated_records.json`
  (`docs/notes/repeated-records.md`).
- `monograph_airports.py`: joins `data/external/monograph_airports.csv`
  (the 38 airports of the author's 2013 undergraduate monograph) to
  `data/external/nodes.csv` and prints the three counts that
  `docs/notes/monograph-2013.md` quotes.
- `count_later_works.py`: the levels that later works on market structure and
  delay carry in their models, with what each finds, counted from the tables of
  `docs/notes/later-works-2026-12-26.md`; writes `reports/later_works.json`,
  which chapter 8 of the study quotes.
- `measure_requirements.py`: wall time and peak memory of `just demo`,
  `just estimate`, `just robustness`, `just event-study`, `just theory` and
  `just test`, the machine described
  generically and the version of every direct dependency, written to
  `reports/requirements.json`, which Appendix B of the study quotes.
- `check_docs_paths.py`: the CI guard: every path and every `just` or
  `airline-delays` command quoted in the READMEs and under `docs/` exists,
  and so does every path or bare `.md` or `.py` name a docstring or a comment
  of `src/` quotes
  (`just check`).

The pipeline itself is the `airline-delays` command line (`uv run
airline-delays --help`), one command per stage, and the `justfile` wraps it;
the documented way to run anything is `just <recipe>`.

The pilots on the delay predictor are neither scripts nor stages. They are
modules of `src/airline_delays/prediction/`, run with `python -m`:
`complexity_ladder.py` (`just complexity-ladder`),
`complexity_ladder_diagnostics.py` (`just ladder-diagnostics`),
`xgboost_tuning.py` (`just xgboost-tuning`) and
`learner_benchmark.py` (`just learners-report`). The last recipe only writes the
page from the stored fits: the comparison is closed, and its fits need libraries
that the repository does not install. Its docstring gives the commands.
