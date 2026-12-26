# Changelog

All notable changes to this repository are documented here. The format
follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). This
project does not follow semantic-version releases (tier C, no package
consumed by another repository; see `.sapians-repo.yml`): `v1.0.0`,
`v1.1.0`, `v2.0.0`, `v2.1.0` and `v2.2.0` are publication tags. None is archived
on Zenodo yet (`ROADMAP.md`).

## [Unreleased]

### Added

- **What later work does with the two levels, counted.** `docs/notes/later-works-2026-12-26.md`
  records 21 independent journal articles from 2017 on, found without regard to whether
  they cite the article, with the levels that each model carries and the page it was read
  on. `scripts/count_later_works.py` counts them into `reports/later_works.json`: of the 19
  whose model could be read, ten carry both levels, and two of the ten keep one idea for
  each level, as the article does. The note also says what each work finds and whether it
  cites the article. Chapter 8, section 3, states the counts and reads why the route goes
  on alone more often than the airport.

### Changed

- **Chapter 8 reports what Roucolle, Seregina and Urdanoz (2020) find at the airport.** It
  gave their result on the route alone. They also find longer excess travel time where the
  airline has a larger share of the airport, and read it as no internalisation. The chapter
  now rests on the text, and not on the abstract, for that work, for Chen and Lin (2021) and
  for Gil and Kim (2021), and counts Chen and Lin among the works that use the joint design.

- **The reception chapter says what later work makes of the joint design, and where.**
  Chapter 8 now records that Calzada and Fageda (2023) describe the article as a single
  model that tests both effects, that Roucolle, Seregina and Urdanoz (2020) follow it in
  controlling at both levels, and that the introduction of Guo, Jiang and Wan (2018)
  credits it with reconciling the two strands. In what was read, none of the works of
  the chapter argues against testing the two levels in one equation; the dispute among
  them is internalisation at the airport. "Where to check" gives the page of each
  sentence, read on 2026-12-26 in open copies that the bibliography names.
- **Chen and Lin (2021) are described as a different result in another market**, in place
  of "the evidence against". What they found is stated as before.
- **Rupp (2009) is set beside the two earlier works that carried both levels**, in chapter
  4, section 1.3, marked [here]: its working paper of November 2007 has an indicator of
  monopoly routes next to airport concentration. The article names Mazzeo (2003) and
  Bubalo and Gaggero (2015); the paragraph adds to that list and says what the article
  adds to all three.
- **The traffic controls are described as the article defines them.** Chapter 8, section
  2, sets the article's definition (flights of the city pair in congested and in
  uncongested hours) beside the description of Guo, Jiang and Wan (traffic at the airport
  level), and chapters 3 and 8 no longer say "controlling for airport traffic" in the
  study's own voice.
- **Chapter 4 no longer repeats a period for the panels of Mayer and Sinai (2003) and of
  Ater (2012).** It keeps what the article says of them: panels of the United States
  market that find internalisation.
- **Bibliography.** Bilotkach and Lakew (2014) carries its later publication (2022, from
  Crossref); Rupp (2009), Guo, Jiang and Wan (2018) and Calzada and Fageda (2023) carry
  the open copy that was read.

## [2.2.0] - 2026-12-24

This edition has one change, on the track that predicts. Two checks, under a
rule fixed before any fit, came before a decision the search had left open, and
ADR-0035 gives the predictor the searched settings for arrivals more than 15
minutes late. The stored run is refitted and the run it replaces is kept. The
gain is small, and its limits are in ADR-0035 and Appendix A, section 11. It
follows `v2.1.0` on the same day so that the version cited and the numbers of
the entry pages are the same. The article's estimator and its tables are as
they were. The release notes on GitHub give the short account.

### Changed

- **The predictor takes the settings chosen by the search, for arrivals more than 15
  minutes late (ADR-0035).** There is one set for each horizon, in the rolling origin and
  in the fixed split. The other three targets of the fixed split keep the earlier settings,
  and their scores do not move. `train.ADOPTED_CHANGES` holds what changed,
  `train.settings_for` gives the settings of a target and a horizon, and a fit must now be
  given its settings in full. `rolling.json` and `fixed.json` record the settings used.
- **The stored run of the predictor is refitted with them**, on the same table. The 16
  cells of the rolling origin repeat the fits of the second check in every digit. Old and
  new values, over the eight test years (`reports/prediction/run_comparison.md`, section 3):

  | | before | after |
  |---|---|---|
  | AUC, day ahead | 0.717-0.740 | 0.720-0.751 |
  | AUC, inbound delay known | 0.758-0.824 | 0.764-0.830 |
  | AUC of the fixed split, day ahead | 0.719 | 0.725 |
  | AUC of the fixed split, inbound delay known | 0.764 | 0.768 |
  | seconds, the whole run | 1,658.1 | 6,746.2 |

  The gain is small, and its evidence is the search. The second check has one seed and is
  no independent confirmation. In 2006, with the inbound delay known, the new settings are
  behind in every score. ADR-0035 and Appendix A, section 11, have the limits.
- **The run replaced is kept** as `reports/prediction/rolling_before_adr_0035.json`, with
  `dataset_before_adr_0035.json`. The ladder, its diagnostics, the comparison of libraries,
  the search and the checks read it as the stored run of their time, and their reports do
  not change. The table of reading A against reading B in `reports/prediction/results.md`
  reads it too, because it has the settings of the run under reading A.
- **`reports/summary.json` has a block `prediction.adoption`**: the counts of the two
  checks, the ranges of AUC before and after, and the share of the distance from the rule
  to the boosted trees that the linear model covers against the new run.

### Added

- **Two checks before the searched settings of XGBoost are adopted**, a pilot marked
  **[Extension]**. On 2002 to 2005, one-hot splits alone are not level with the settings
  the search chose, at either horizon, so the chosen settings are the candidate at both.
  Fitted by the predictor's own code on the eight test years, one seed, the candidate gains
  on the stored setting in AUC in 7 years at each horizon and loses in Brier in none. The
  criterion fixed in advance is met at both horizons. The stored setting fitted again
  repeats the stored run of the time in every cell. `src/airline_delays/prediction/xgboost_adoption.py` is the code,
  `just xgboost-adoption` runs it, `reports/prediction/xgboost_adoption.md` has the
  readings and `docs/notes/xgboost-adoption-checks-2026-12-24.md` the protocol and the
  results.

## [2.1.0] - 2026-12-24

This edition keeps the article's estimator as it is and shows what was tried
after it. On the game it adds five discussions of what the game leaves out and
two pilots on carriers that learn (Appendix G). On the estimates it records a
pilot on flexible controls that stopped at its first gate (Appendix E, section
13). On the data it keeps once a record repeated in every field (ADR-0034), and
the stored run of the predictor is refitted. On the track that predicts it adds
a ladder of model complexity and a search over the settings of the boosted
trees, each with a reviewer's discussion. The main page is rewritten around how
the work evolved. The release notes on GitHub give the short account.

### Added

- **The study page is cited.** `README.md` and `README.pt-BR.md` link the study
  page that SAPIANS publishes at <https://studies.sapians.com.br/airline-delays/>: a main page on
  the article and three chapters, on the game, the other choices and the
  predictor. The page is built outside this repository from the stored results,
  so it adds no file here (ADR-0023 keeps the repository in Markdown).
- **A new main page.** Every section of `README.md` is rewritten, still led by
  the unification of the two literatures (ADR-0028). A new section, "How the work
  evolved", states the two tracks, one that explains and one that predicts, and
  gives each step its question, what it gave and where to read it. "Prediction"
  shows the ladder as a table. `docs/editorial/readme-outline.md` and
  `docs/editorial/number-keys.toml` follow, and `README.pt-BR.md` has the two
  tracks in a paragraph.
- **The ladder in `reports/summary.json`**, under `prediction.ladder`: the AUC
  range of the linear model and of one tree at each horizon, and the share of the
  distance in AUC that the linear model covers, read from
  `reports/prediction/complexity_ladder.json`.
- **Appendix G of the study, five discussions of what the game leaves out**
  (`docs/study/appendix-g-discussions-of-the-game.md`, ADR-0029 and ADR-0030),
  marked **[Extension]**. It takes the five items of chapter 9's list (airlines
  that are not alike, the value of a retained passenger, a route with two
  endpoints, a schedule that can be padded, the game played again), adds each
  to the game and follows the two effects of concentration. Language models
  wrote its statements first, in sessions of 2026-12-22, and each enters only
  as a check: `src/airline_delays/theory/discussions.py` has 20, each with a
  false neighbour that the same test rejects, and names in `SOURCES` the
  statement each comes from. `just theory` writes them to
  `reports/theory/discussions.json`, `discussions.md` and five figures, and
  `reports/summary.json` counts them under `theory.discussions`. Nothing in it
  is estimated, and none of it is a test of the article.
- **The archive of those sessions**, `discussions/2026-12-22/` (ADR-0030): the
  protocols as committed before each stage, every input a model read, every
  answer as it was returned, the sheets, the tests with their ledgers, the
  scripts and the corpus of works. `just discussions` runs again every step
  that needs no model and no network and fails if a file changes, and
  `tests/test_discussions_archive.py` runs the steps that read the archive
  alone on every push. The abstracts of the works read, the transcripts and
  the identifiers of the runs are not published.
- **The record of those sessions**, `docs/notes/discussions-2026-12-22.md`: the
  protocol as fixed before the first run, the 45 statements of the five
  sessions with the label algebra gave each, what departed from the protocol,
  which statement became which check, and the texts given to the models.
- **ADR-0029**: a statement first written by a language model enters only as
  an extension and only with a check and a control; the page names the models
  and says what the first author wrote and what he did not.
- **ADR-0030**: all five discussions stand in Appendix G, and their sessions
  are archived in the repository.
- **Nine works in the bibliography**, the ones Appendix G cites, each from its
  Crossref record.
- **Appendix E, section 13: the controls entered flexibly, a first stage and
  no estimate** (ADR-0031), marked **[Extension]**. A pilot asked what the two
  concentration coefficients would be with the control variables entered
  through a learned function. Its protocol, committed before its code, has two
  gates. The first, on simulated panels with known coefficients, passed. The
  second asked that the first stage of Table 3, column (2), be no weaker than
  with linear controls, and it did not pass, so no coefficient was estimated.
  `src/airline_delays/estimation/flexible_controls.py` is the procedure,
  `reports/replication/flexible_controls.json` the report and
  `docs/notes/flexible-controls-2026-12-22.md` the note.
  `just flexible-controls` runs it again, and with `--render` it rewrites the
  tables of the note and of the appendix from the committed report. Appendix B,
  section 11, now names three places that draw random numbers, each with a
  fixed seed.
- **ADR-0031**: the pilot on flexible controls stops at its first-stage gate
  and enters Appendix E as it stopped.
- **One work in the bibliography**, Chernozhukov et al. (2018), from its
  Crossref record and read in abstract.
- **Appendix G, section 7: carriers that learn, simulated** (ADR-0032), in an
  appendix that is an **[Extension]** from its first line. Two pilots at the airport stage of chapter 9, each under a
  protocol committed before its code. In the first the learners end below the
  one-period Cournot outcome, and so does the control with no patience. In the
  second a carrier leaves for one period: its rivals answer with more flights
  in every combination tried, and the test does not show in every combination
  that leaving ends in a loss. By the second protocol's rule the work stops
  with one paragraph. `src/airline_delays/theory/learning.py` and
  `punishment.py` are the simulation, `reports/theory/learning.json` and
  `punishment.json` the reports, and `docs/notes/learning-carriers-2026-12-22.md`
  and `docs/notes/learning-punishment-2026-12-22.md` the notes.
  `just learning` and `just punishment` run the grids again, and with
  `--render` they rewrite the pages from the committed reports. Appendix B,
  section 11, now names four places that draw random numbers.
- **ADR-0032**: the work on carriers that learn stops at the second pilot's
  gate, and its record enters Appendix G as it stopped.
- **Two works in the bibliography**, Calvano et al. (2020) and Waltman and
  Kaymak (2008), from their Crossref records. The first was read in abstract,
  and of the second only the title is stated.
- **A measurement of the records equal in every field in the VRA files**,
  `docs/notes/repeated-records.md`, with `scripts/measure_repeated_records.py`
  and `reports/repeated_records.json`: where they are, which reading of them
  the article's flight counts agree with, and what counting each once would
  move. It describes the state before ADR-0034 and is the evidence for it.
- **ADR-0034: a record repeated in every field is kept once.** Staging compares
  the raw text of all the fields of the layout, inside a file and across
  files, keeps the copy of the earliest month, and writes to
  `data/staged/manifest.json`, for each source file, the rows read, the
  repeats inside it and the repeats of an earlier file. It is a declared rule:
  the files carry no record number that could tell two flights apart. Three
  tests in `tests/test_staging.py` hold it on a small fixture. What it moved is
  under Fixed.
- **A profile of the staged records by year**, `scripts/profile_staged.py` and
  `reports/staging_profile.json`: what the rule dropped, and what stays
  although it looks odd (dated outside the month of the file, without a date,
  a second record of the same scheduled leg that differs in some field).
  Chapter 5, section 1, has the table by year and `docs/notes/staging.md`,
  section 4.4, the totals. Nothing in it is dropped.
- **A ladder of model complexity for the flight-level predictor**, a pilot
  marked **[Extension]**: a simple rule, a linear model (a logistic regression
  on the predictor's own columns), one tree and the stored XGBoost, on the eight
  test years and both horizons. `src/airline_delays/prediction/complexity_ladder.py`
  fits the two middle steps, `just complexity-ladder` runs it,
  `reports/prediction/complexity_ladder.json` and `.md` hold the readings and
  `docs/notes/complexity-ladder-2026-12-23.md` the protocol, committed before
  the code. Appendix A, section 9, reads it. The stored run does not change.
- **Diagnostics of why the linear model scores close to the boosted trees**,
  marked **[Extension]**: nine readings, with a written discussion in the same
  note. `src/airline_delays/prediction/complexity_ladder_diagnostics.py` makes
  them, `just ladder-diagnostics` runs it and
  `reports/prediction/complexity_ladder_diagnostics.json` and `.md` hold them.
  No setting of the predictor changes.
- **A search over the settings of the predictor's XGBoost**, a pilot marked
  **[Extension]**. It tried 50 settings at each horizon on 2002 to 2005 and froze one for
  each before any fit on a test year. On 2006 to 2013, means of five seeds, the
  chosen settings gain on the stored ones in AUC in 7 of the eight years on the day
  ahead and in 6 with the inbound delay known, and lose in Brier in none. The
  criterion fixed in advance is met at both horizons. PR-AUC, which it does not
  read, has one loss, in 2006 with the inbound delay known. The predictor's settings and
  its stored run do not change.
  `src/airline_delays/prediction/xgboost_tuning.py` is the code, `just xgboost-tuning`
  runs it, `reports/prediction/xgboost_tuning.md` has the readings with the choice
  and every fit beside it. `docs/notes/xgboost-tuning-2026-12-24.md` is the note, with
  the protocol, four departures and a reviewer's discussion, which names two checks to
  make before the settings are adopted. Appendix A, section 10, reads it. `reports/summary.json` has the ranges, the
  counts and the cost under `prediction.tuning`.
- **A comparison of boosting libraries, closed by the owner's decision**, marked
  **[Extension]**. The first protocol stopped at its gate 0. Under the second,
  53 of 80 fits were made: XGBoost and LightGBM in full, CatBoost in part, and
  TabM not at all. XGBoost stays. `src/airline_delays/prediction/learner_benchmark.py`
  is the code, `just learners-report` writes its page from the stored fits,
  `docs/notes/learners-first-protocol-2026-12-23.md` and
  `docs/notes/learners-second-protocol-2026-12-23.md` the notes, and the
  readings are under `reports/prediction/`. The other libraries are not
  dependencies of the repository, and `uv.lock` does not change.

### Fixed

- **`README.md` linked a sibling repository that does not open.** The address
  `github.com/wbendinelli/sapians-research` answers 404 to a reader who is not
  signed in (checked on 2026-12-24). The link is removed from "Learn more" and
  from the outline, which now name `citation-audit` alone.
- **Appendix D, section 8, gave 0.869 as the lowest AUC of the second horizon on
  the flights with a linked inbound leg.** The stored run has 0.870
  (`prediction.rolling.horizons.H-1.linked_subset_auc_min`), as Appendix A says.
- **`ROADMAP.md` gave 5.6% as the largest yearly share of inbound legs landed
  one hour before departure.** The stored run has 5.5%
  (`prediction.inbound_landed_one_hour_before.share_max`), as Appendix A says.
  The lower bound, 2.0%, stays.
- **Everything built from the staged flights is built again without the
  repeated records** (ADR-0034). `data/raw/` holds 13,652,322 records. Staging
  now keeps 13,618,329: 25,651 repeats inside a file and 8,342 of an earlier
  file are dropped. None of the article's tables reads these data, so Tables
  2-7, Appendix E and the theory do not move. What moved, the largest relative
  move first:

  | Value | Before | Now |
  |---|---|---|
  | flights of the route-month that moves most, `MRSP-SBEG` in 2009-12 | 553 | 253 |
  | realised flights of 2010 without a recorded arrival | 146 | 112 |
  | share more than 15 minutes late, 2010 | 24.3% | 23.8% |
  | realised flights of the universe, 2009 | 686,216 | 673,843 |
  | share more than 15 minutes late, 2009 | 19.6% | 19.9% |
  | legs of the versioned fixture | 19,910 | 19,715 |
  | realised flights of the universe, 2010 | 796,922 | 789,378 |
  | AUC, the 2009 fold, day ahead | 0.7270 | 0.7326 |
  | AUC, the 2009 fold, inbound delay known | 0.7846 | 0.7903 |
  | staged records | 13,652,322 | 13,618,329 |
  | flights of the reconstruction panel | 7,163,359 | 7,145,728 |
  | rows of the modelling table | 10,200,560 | 10,177,300 |

  The panel keeps its 31,313 route-months and 228 columns; 1,077 of its
  route-months hold fewer flights. The digest of the modelling table goes from `4ea86dc4` to
  `270bb0bb` (first eight digits; both whole in the comparison below).
- **The stored run of the predictor is refitted on that table.** Every score
  before and after is in `reports/prediction/run_comparison.md`, section 2;
  section 1 keeps the correction of ADR-0033. Over the 16 cells of the rolling
  origin the largest change is 0.0057 in AUC and 0.0023 in Brier. On the entry
  pages the AUC over the eight folds goes from 0.715-0.742 to 0.717-0.740 on
  the day ahead and from 0.755-0.826 to 0.758-0.824 with the inbound delay
  known. The run took 1,658 s, where the one before took 1,310 s.
- **The event study is estimated again.** The two headline estimates and their
  intervals keep their printed digits. In the sensitivities and the monthly
  coefficients some cells move by 0.1 point, and the page that reads them
  follows.
- **`docs/notes/staging.md` said 494 rows were one year away from their file,
  plus 18 more.** The staged data of that time give 481, the 18 included. The
  page has the count after the rule, 453 with the 18 included.
- **Chapter 9 and the derivation page say what `x` in (9.9) is a share of.**
  Both described it as a share of the incumbents' load. The equation applies
  it to all the flights of the congested period, the entrant's included, and
  the text now says so, as do the comment and the docstring of
  `src/airline_delays/theory/unified.py`. No formula and no number changes;
  `reports/theory/unified.md` is regenerated. The archived session briefs of
  2026-12-22, under `discussions/2026-12-22/`, keep the earlier wording beside
  the equation and are not edited.
- **`reports/README.md` lists what `reports/prediction/` holds now.** It gave
  a count of checks for `leakage.json` that the refitted run no longer has, and
  did not name the two comparison files. The count is gone and the files are
  listed.
- **Two builds of the prediction's modelling table are the same table**
  (ADR-0033). Where two records of one flight number shared a scheduled
  minute, DuckDB returned either one first, and two builds from the same
  staged files differed in 584 of 10,200,560 rows
  (`reports/prediction/build_comparison.json`, written by
  `scripts/compare_modelling_tables.py`). `leg_index` now gives tied legs the
  same position, and a stated order chooses the inbound record. The table
  differs from the two earlier builds in 23,871 and 23,879 rows, nearly all
  in `leg_index`. `data/derived/ml/manifest.json` gains the sha256 of each
  year's file and `table_sha256`, which a run copies into
  `reports/prediction/dataset.json`.
- **The stored run of the predictor is refitted on a table with that rule.**
  It was the run of 2026-09-05, commit `14d12b6`, fitted before the fixed row
  order and before two of the leakage checks were written. It was replaced by the
  run of 2026-12-23, commit `a12597a`, with all of them, and that one by the
  run of the entry on repeated records above. The values the entry pages quoted
  moved as follows:

  | Value | Before | After |
  |---|---|---|
  | AUC, day ahead | 0.715-0.741 | 0.715-0.742 |
  | AUC, inbound delay known | 0.757-0.824 | 0.755-0.826 |
  | leakage checks in the stored run | 3 | 5 |
  | build of the table | 25 s | 27 s |
  | the whole run | 2,344 s | 1,310 s |

  The times are one measurement each, on one machine. Every score before and
  after is in `reports/prediction/run_comparison.md`, written by the new
  `scripts/compare_prediction_runs.py`. Exhibits 3 and 4 are redrawn.
  A test in `tests/test_analysis_staleness.py` fits the first fold again and
  requires the stored scores, where the table with the stored digest is built.
- **The size given for the modelling table** is 162 MB, measured on the files
  of that run. The data package said 313 MB and `docs/notes/prediction.md`
  320 MB.
- **`airline-delays fetch` checks a download against `data/raw/manifest.json`**
  instead of rewriting it: a file that differs in size or sha256 is reported,
  its entry stays and the command exits with code 1. `--update-manifest`
  records it on purpose. A file of the manifest that ANAC no longer lists is
  reported the same way, and an empty listing no longer passes.
- **`reconstruction.raw.fetch_minutes` is the time of one download**, the run
  that recorded the most files, and not the span of every date in
  `data/raw/manifest.json`, which one file recorded later would stretch to
  months. The value stays 17.0.
- **The times of the offline recipes are measured with the tests of the pilots
  on the predictor in the suite**, on 2026-12-24. At the median of three runs
  `just test` goes from 163.8 s to 241.4 s, `just estimate` from 36.3 s to
  37.0 s, `just robustness` from 42.5 s to 43.1 s, `just demo` from 1.1 s to
  1.9 s, `just event-study` from 7.8 s to 8.6 s and `just theory` from 18.6 s
  to 18.8 s. Appendix B, section 10, follows, and `estimation.seconds` of
  `reports/summary.json` with it.
- **The times of the offline recipes are measured with the tests of the two
  pilots in the suite**, on 2026-12-23. At the median of three runs
  `just test` goes from 159.7 s to 163.8 s, `just estimate` from 39.8 s to
  36.3 s, `just robustness` from 44.5 s to 42.5 s, `just demo` from 1.2 s to
  1.1 s, `just event-study` from 7.9 s to 7.8 s and `just theory` from 18.7 s
  to 18.6 s. Appendix B, section 10, follows, and `estimation.seconds` of
  `reports/summary.json` with it.
- **The times of the offline recipes are measured once more, after Appendix E,
  section 13**, whose tests the measurement below did not have. At the median
  of three runs `just test` goes from 152.5 s to 159.7 s, `just demo` from
  1.7 s to 1.2 s, `just estimate` from 39.0 s to 39.8 s, `just event-study`
  from 8.2 s to 7.9 s and `just theory` from 19.3 s to 18.7 s, and
  `just robustness` stays at 44.5 s. The Python environment takes 628 MB,
  where it took 616 MB. Appendix B, section 10, follows, with the six recipes
  together at about four and a half minutes where it said about four, and
  `estimation.seconds` of `reports/summary.json` with it.
- **The times of the offline recipes are measured again**, because the ones on
  the pages predated Appendix G. `reports/requirements.json` then had
  `just demo` 1.7 s, `just estimate` 39.0 s, `just robustness` 44.5 s,
  `just event-study` 8.2 s, `just theory` 19.3 s and `just test` 152.5 s at the
  median of three runs. Appendix B, section 10, and the three chapters that
  quote the time of `just theory` follow, and `estimation.seconds` of
  `reports/summary.json` with them.
- **Sixteen statements of the theory modules now say where they hold.** Each
  check proved its result under conditions its code imposes, and the sentence
  that reports it left some of them out. No result changes and every check
  still passes: 28 in `theory/unified.py`, 46 in `theory/extensions.py`.
  - *Conditions that were written nowhere.* `X1-pinned` holds while the fringe
    flies, `z < M/(m + 1)`; `X1-unequal` while every dominant carrier flies;
    `X1-merger` up to a saving of `M (1 - r)`; `X-reference-station` when the
    station's problem is concave, `2 B k > v^2`. `X2-direction` gave the bound
    for quantities only: it now gives the bound of an incumbent alone,
    `k > v^2/2`, and the one for prices. The four checks with a new bound
    prove it.
  - *Conditions that were written in a neighbouring statement, a docstring or
    a page.* Five statements on the single toll hold at given fares
    (`X3-two-thirds`, `X3-two-thirds-base`, `X3-together`,
    `X3-order-of-moves`, `X3-two-tolls`). Five on entry hold with `psi = 0`,
    under the bound of `X2-direction`, or both (`X2-entry`, `X2-entry-prices`,
    `X2-equal-rival`, `X2-order`, `X2-equal-threat`). `H3b-free-sign` is the
    route term of delay, with the airport term in `H3a-moderation`.
  - *Assumptions.* `X1.3` (every dominant carrier and the fringe fly) and
    `X2.4` (effort costly enough for one solution; thresholds are for
    `psi = 0`) are new. `X3.1` now says that fares are given unless a check
    says otherwise.
  - *Two sentences made plainer.* `X1-stronger` names the carrier that becomes
    better, and `X3-history` says the slots are all flown.
  - *Pages.* `docs/extensions/carriers-and-a-fringe.md`,
    `docs/extensions/entry-in-two-stages.md` and chapter 9 of the study carry
    the same conditions. `reports/theory/unified.*` and
    `reports/theory/extensions.*` are regenerated.

### Changed

- **The entry page names the predictor's learner.** `README.md` says, in
  the list of what the repository holds and under *Prediction*, that the
  model is XGBoost, gradient-boosted trees. `README.pt-BR.md` says it in its
  table. The name was in Appendix A and in `reports/summary.json`
  (`prediction.rolling.learner`), and nowhere on the entry page.
- **Dependabot proposes only security updates for the Python packages.**
  `.github/dependabot.yml` sets `open-pull-requests-limit: 0` on the `uv`
  entry, which turns version updates off and leaves security updates on.
  The stored results were produced with the versions in `uv.lock`, and the
  predictor cannot be refitted without the flight-level data, so a version
  bump is a re-run of the pipeline. GitHub Actions keep their weekly
  version updates. `SECURITY.md` says so.

## [2.0.0] - 2026-12-22

The edition that presents the repository from the unification of the two
literatures (ADR-0028). The release notes on GitHub give the short account.

### Changed

- **The main page leads with what the article did** (ADR-0028). `README.md`
  opens on the two literatures, the equation that joins them and the game,
  then the two signs under other choices, with the three sections of
  Appendix E on the instruments told in the appendix's own terms. The four
  products, the stages and the results follow. Every section of `README.md`
  and of `README.pt-BR.md` is in `docs/editorial/number-keys.toml`, so no
  section of an entry page is left to the pooled test, and
  `tests/test_prose_numbers.py` holds both pages to it.
  `docs/editorial/readme-outline.md` follows the new skeleton.
- **Version 2.0.0, a publication tag** (ADR-0028), in `pyproject.toml`,
  `CITATION.cff`, `.zenodo.json`, `datapackage.json`, the BibTeX entry of the
  main page and `uv.lock`. The title, the description and the keywords of
  the metadata lead with the two literatures.
- **`ROADMAP.md`** has a section on what this edition leaves open, and two
  items that had gone stale say what was measured: which tracked files still
  carry a wall time, and which manifests stamp a commit that is not in the
  public history.
- **The times quoted on the pages are those of
  `reports/requirements.json`**, measured again for six recipes with nothing
  else running: `just demo` 1.9 s, `just estimate` 37.2 s, `just robustness`
  44.0 s, `just event-study` 8.8 s, `just theory` 11.6 s and `just test`
  126.1 s at the median of three runs. Appendix B, section 10, is written
  from that file.
- **The headings of ADR-0000 to ADR-0022 take a colon**, as those of
  ADR-0023 onwards already did, and the texts of `DECISIONS.md`, the
  preamble of `LICENSE-CC-BY-4.0.md` and one comment of
  `.github/dependabot.yml` lose their dashes. No decision changes.
- **No dash is used as punctuation, in the pages or in the code.** The style
  guide's rule now reaches the comments, docstrings and messages of `src/`,
  `tests/`, `scripts/`, the `justfile`, the workflows and the configuration
  files, and the guides under `data/`, `docs/`, `reports/` and `sql/`: a
  comma, a colon, a semicolon or parentheses stand where a dash stood, in 89
  files. In the Python files only strings and comments changed, checked
  token by token, and no number moved in a generated report. What is left is
  data or quotation: ANAC's own strings in the fixture and in
  `staging/clean.py`, three captions of the article in
  `estimation/published.json`, the legal text of the licence, and the empty
  cells of tables. The note stored in `reports/prediction/dataset.json` keeps
  its dashes until the predictor runs again.
- **The Weak KP and Weak CD statistics carry the small-sample factor of
  `ivreg2`,** `(N - K1 - L)/N`, the program the published rows come from. The
  factor was read in the program's code on 2026-12-22; the docstring of
  `src/airline_delays/estimation/kp.py` gives the source. Each re-estimated
  value falls by about 2%: in Table 3, column (2), the Weak KP F goes from
  32.88 to 32.24 under the article's errors and from 9.40 to 9.21 clustered by
  route. Over the 24 instrumented columns the median gap to the published
  value goes from 16.1% to 13.8% for Weak KP and from 23.1% to 20.7% for Weak
  CD, closer in every column. That is weak evidence by itself, because every
  gap was already positive and any factor below one narrows it. No
  coefficient, standard error, J, Anderson-Rubin or rk LM value changes.
- **Chapters 4 and 5 keep their decision numbers in "Where to check"**, as
  ADR-0027 (4) asks: no sentence of either chapter names an ADR any more.
  Appendix B, section 9, now says that `reports/prediction/results.md` is
  re-rendered offline from the committed JSON by
  `uv run airline-delays predict --render`.
- **The study is edited as ADR-0027 decided.** The overview is a front door of
  859 words, down from 1,543: two literatures, one equation, the three
  hypotheses, the baseline column beside the two columns of Table 4 that leave
  out one concentration at a time, and the way into the study. Chapters 1 to 7
  no longer carry file names inside their sentences: what each sentence rests
  on is a keyed table under "Where to check" at the end of the chapter.
  Chapter 2 loses the two toll derivations and the toll table that chapter 3
  repeats, and keeps both games. Each figure is shown once. Figure 11 carries
  95% intervals and a title that claims a sign reversal only for route
  concentration, the one the least-squares interval supports. The study no
  longer says in its own voice that a hypothesis is confirmed: it says how the
  article reads its estimates, with the section. The overview joins the pages
  whose numbers `scripts/check_prose_numbers.py` checks.
- **The checks on `data/external/` are a stage of their own, and the column
  registry is split by table family.** `airline_delays.reference` holds what
  `airline-delays reference` runs, with tests; the command prints the same
  output. `src/airline_delays/schema/columns.py` falls from 2,655 lines to
  233 and stays the one import point: the entries live in six private modules
  beside it, one per family of tables. The public names, every built layer and
  the order of every column list are unchanged.
- **The second prediction horizon is called "inbound delay known" on every page a
  person reads (ADR-0026).** The README, the roadmap, Appendix A and Appendix D of
  the study, the prediction note and the generated
  `reports/prediction/results.md` no longer call it "at the gate" or "H-1": the
  inbound leg had landed one hour before departure in 2.0% to 5.6% of the linked
  flights with a readable arrival over 2000-2013, and in 3.0% to 5.5% over
  2010-2013, so a name that states a clock promised what the feature rarely
  delivers. The generated report now opens with a section that names the two
  horizons, gives the stored key of each and prints that share for both periods.
  `D-1` and `H-1` stay as keys in the code and in the stored results; no number
  changed and nothing was refitted (`airline-delays predict --render`).
- **Two more decisions, taken by a review panel** (`DECISIONS.md`,
  `docs/notes/review-panel-2026-12-22.md`). ADR-0026 names the second
  prediction horizon for what it knows, "inbound delay known", and keeps
  `H-1` as its key; it amends the naming in ADR-0009. ADR-0027 gives the
  study a Part IV with one chapter for the game written from the article's
  words, an Appendix E for the estimates under inference choices the article
  did not make, and `docs/extensions/` for pages that go beyond the article;
  it amends the layout of ADR-0022, keeps the study's length and deletes no
  figure. Three opinions, written independently, are reproduced in full in
  the note. This entry records the decisions; the pull requests that carry
  them out follow.
- **Three decisions, recorded before anything is moved** (`DECISIONS.md`).
  ADR-0023: Markdown is the only format; the Typst reports, their design
  package and the tracked PDFs are retired. ADR-0024: English is the language
  of the repository, the study and the notes included; `README.pt-BR.md`
  stays as one short Portuguese summary. ADR-0025: a retired file is deleted
  and the history keeps it; there is no legacy folder. They supersede
  ADR-0022 (4), the language clause of ADR-0006 and ADR-0021 (3). The pull
  requests that carry them out follow, in the order of `ROADMAP.md`. No
  definition in the code and no reported number changes.
- **The study, the notes and the figures are English** (ADR-0024).
  `docs/study/` and `docs/notes/` are translated whole, about 67,000 words,
  and no claim is added or removed: what a translator found to question in
  the Portuguese text is left as it was, to be measured and corrected in
  changes of its own. The files take English names. The chapters:
  `00-overview`, `01-the-economics-of-congestion`,
  `02-game-theory-fundamentals`, `03-the-congestion-game`,
  `04-from-the-model-to-the-hypotheses`, `05-the-data`,
  `06-specification-and-identification`, `07-results-and-replication`,
  `08-reception`, `appendix-a-delay-prediction`,
  `appendix-b-how-to-reproduce`, `appendix-c-rights-and-licences`,
  `appendix-d-extensions` and `bibliography`. The notes that change name:
  `monograph-2013`, `review-panel-adr0012` and `esic-vra-licence`. Literal
  excerpts of the 2013 monograph and of ANAC's texts stay in Portuguese, in
  quotation marks, with an English gloss; the request to ANAC in
  `docs/notes/esic-vra-licence.md` stays in the language it is filed in.
  `d5c0da9` holds the Portuguese edition, and `v1.1.0` is the last release
  that carries it (ADR-0025).
- **The eleven figures are redrawn in English**, with a decimal point and
  English file names (`fig1_efficient_level.svg` to
  `fig11_sign_reversal.svg`). The curve symbols CMgP, CMgS, CMgE and BMg
  become PMC, SMC, MEC and MB in the chapters, on the figures and in the
  keys of `reports/theory/figures.json`. No number moves: the 771 numeric
  values of `model.json` and the 148 of `figures.json` equal the ones before
  the change.
- `DECISIONS.md`: three file paths inside ADR-0017 and ADR-0019 follow the
  renames, so the links stay live. No clause changes.
- **`README.pt-BR.md` is a short Portuguese summary, not a mirror**
  (ADR-0024 (4)): what the repository is, what the article joins, where each
  product lives and how to run it. It is the one Portuguese page, and
  `scripts/check_prose_numbers.py` keeps reading it. `CLAUDE.md`,
  `CONTRIBUTING.md`, `docs/README.md`, the style guide and the README outline
  say one language and one README skeleton.

### Added

- **ADR-0028**, the edition of 2026-12-22: the repository is presented from
  the unification of the two literatures; extra robustness enters as an
  extension and never revises the article's reading; the weak-instrument
  statistics follow `ivreg2`; `v2.0.0` is a publication tag; and the context
  of ADR-0019 is amended where it called the game the article's model.
- **`tests/test_dependency_surface.py`**: no module of the repository
  imports Pillow, and every figure is saved by one function, as SVG.
- **`robustness.specification_curve.<term>.instrumented`** in
  `reports/summary.json`: how many of the instrumented specifications carry
  the article's sign, and how many at five per cent.
- **One writer for every table of the registry.**
  `src/airline_delays/schema/writer.py` puts the columns in the registered
  order and the rows in the order of the primary key, compares names and
  physical types with the registry, and refuses to write on a difference,
  naming the column. Every stage writes through it, the staged layer by a
  DuckDB query whose schema is checked before any row is read.
  `tests/test_table_contract.py` holds the five committed tables to the same
  registry, checks their keys and their CSV copies, rebuilds
  `airline_city_month` from the fact table, and fails if any other module
  writes Parquet.
- **Manifests that can be checked offline.** A manifest written by the staging,
  fact or panel stage lists each file the run read and wrote with its sha256,
  gives the row count of each in the fact and panel stages, and says whether
  the tree had uncommitted changes. `verify_manifest` in
  `src/airline_delays/staging/provenance.py` tells a changed file from an
  absent one. The committed manifests of the fact table and of the
  reconstruction panel predate this: they carry no hashes and stamp a commit
  that is not in the public history, and `data/analysis/README.md` says so.
- **Primary keys of four more reference tables.** `groups`, `events`,
  `capacity` and `slots` declare a key in `datapackage.json`, and
  `airline-delays reference` fails on a blank or a repeated key in any table of
  `data/external/`.
- **`just null-actual-by-carrier`.** The script behind
  `reports/prediction/null_actual_by_carrier.csv` had no recipe. It reads
  `data/staged/`, which the repository does not carry.
- **Appendix E, section 10: the values the Anderson-Rubin test does not
  reject.** A 95% confidence set for the two concentration coefficients, whose
  coverage does not depend on the strength of the instruments, under each of
  the seven error choices, on a grid fixed beforehand from the published
  numbers (`reports/replication/identification.json`, Figure E.3). For the
  odds, column (2) of Table 3, every set is bounded and every projection
  includes zero, under the article's errors too: -0.25 to 2.21 for `rthhi` and
  -3.11 to 0.05 for `maxcthhi`. The pair of zeros is outside the set under two
  choices and inside it under the other five. For the minutes, column (4), the
  article's errors leave zero out of both projections; clustered by route, by
  city pair or by route and month, the set runs to infinity.
- **Appendix E, section 11: one instrument out at a time.** Hansen's J of the
  instruments that stay, the difference-in-J statistic of the one that leaves
  and the two coefficients re-estimated. For the odds no J and no C rejects at
  10%; without `h3_maxcthhi` both coefficients are outside 10%, 0.619 [0.491]
  and -0.867 [0.819]. For the minutes the first-stage F without that
  instrument is 0.0: the column rests on it. The section says what a J that
  does not reject establishes and what it does not. No placebo is run; four
  were considered, and the page gives the reason each cannot be defended on
  this panel.
- **Appendix E, section 12: the route-months the log-odds drops.** The 891
  route-months with a share of late flights of exactly 0 (833) or 1 (58) come
  back with the share itself as the outcome. The signs are the article's in
  all six rows. Under the article's errors the ratio of `rthhi` to its
  standard error goes from 2.26 to 2.64, and that of `maxcthhi` from -2.85 to
  -1.12, outside 10%.
- **An evidence exhibit of the market-structure coefficients.** The four
  coefficients of Table 3, column (2), as published, as re-estimated with the
  article's errors and with errors clustered by route, and by least squares,
  each with its 95% interval (`reports/exhibits/market_structure.json`). The
  interval leaves out zero for three of the four published coefficients and
  for one clustered by route, `maxalccfu`, which rests on 18 route-months; the
  figure says so.
- **Calibration of all eight test years.** `reports/prediction/results.md` and
  Appendix A, section 6, set the mean predicted probability beside the observed
  share of late flights in each fold, for both horizons, and a fourth evidence
  exhibit draws it (`reports/exhibits/prediction_calibration.json`, built from
  the stored `reports/prediction/calibration.json`). In 2006 the day-ahead
  model expected 22.1% of the flights to be late and 30.2% were; from 2009 on
  the yearly gap stays within 2.2 points. Nothing was refitted.
- **Two leakage checks.** `lagged_features_use_earlier_months` rebuilds each of
  the 14 features read from earlier months, the strongest one included, with
  the month itself and everything later removed.
  `inbound_delay_ignores_the_clock` tests that the second horizon carries the
  inbound leg's own delay whether or not that leg had landed an hour before
  departure. Both pass on the versioned sample. The stored run predates them,
  and the pages say so (`prediction.checks_not_in_the_stored_run`). Companion
  tests plant a leak and require each check to fail.
- **`docs/editorial/number-keys.toml`.** It maps a page and a heading to the
  keys of `reports/summary.json` that the section may quote. In a mapped
  section a value of any other key fails `scripts/check_prose_numbers.py`,
  which then names the keys that do hold the number. Twenty sections of four
  entry pages are mapped; the script prints how many remain.
- **Eight more symbolic checks and two diagrams.** The checks cover the split of
  the efficient total between the two airlines and the rotated demand line
  (`supplementary_checks` in `reports/theory/model.json`); they stand beside the
  29 identities and are not counted among them. Chapter 4 draws the two
  literatures, their hypotheses and the one equation, after Figure 1 of the
  article and redrawn from the chapter's own table. Chapter 6 draws the two
  instrument lists: the MINS columns have no instrument built from route
  concentration.
- **Three extensions of the game, derived and not estimated**
  (`docs/extensions/`, written by `just theory`). *Carriers and a fringe*:
  with small airlines that put back part of every flight a dominant airline
  withholds, concentration lowers traffic only in proportion to what is not
  put back, and a merger that saves enough per flight raises it. *Entry in
  two stages*: a weak entrant raises the incumbent's punctuality, a strong
  one lowers it, and in a range between the two the threat raises it and the
  arrival lowers it. *One toll, a toll per carrier, or slots*: a single toll
  of two thirds of the marginal damage restores efficient traffic with one
  leader and one follower, linear congestion cost and given fares, and is
  one half if the two move together; with unequal carriers a single toll
  gets the total right and the split wrong, and traded slots get both. 46
  symbolic checks, each with a false neighbouring statement that the same
  test rejects, in `reports/theory/extensions.md`. None of the predictions is
  tested on data, and each page says what it cannot claim.
- **Appendix E, sections 8 and 9 [Extension]: how far the two concentration
  coefficients depend on the exclusion of the instruments and on the
  analyst's choices** (`just robustness`). Section 8 lets each instrument have
  a small effect of its own on delay, after Conley, Hansen and Rossi (2012),
  and reports the smallest such effect at which the 95% interval includes
  zero, in a normal and in a bounded version, under each of the seven
  inference choices (`reports/replication/exclusion.json`). Section 9 is a
  specification curve after Simonsohn, Simmons and Nelson (2020): 504
  combinations of outcome, estimator, errors, sample and controls, fixed
  before the run, with two figures
  (`reports/replication/specification_curve.json`). Both concentrations have
  the article's sign in all 336 instrumented specifications; how many are
  distinguishable from zero depends on the errors more than on any other
  choice. The permutation test of the curve was not run and the page says
  why.
- **Appendix F of the study, the supporting figures**
  (`docs/study/appendix-f-supporting-figures.md`): Figures 2, 3, 4, 5 and 8,
  each with what to look for and the section it supports. The figures keep
  their numbers and their files; the other six stay in the chapters.
- **[Extension] Implications for policy**
  (`docs/extensions/implications-for-policy.md`). The repository derived no
  policy reading from its results, although `data/external/events.csv`
  already recorded three merger decisions of the competition authority. The
  page reads concentration twice, at the airport and on the route: a
  decision matrix whose every cell is marked as an implication to be
  defended, the mergers of Gol and Varig, Gol and Webjet, and Azul and Trip
  read at both levels, and a list of what the page cannot claim, which opens
  with Appendix E: the two signs hold under every inference choice, their
  significance does not. The votes, slot shares and remedies were read on
  the pages the events file cites, on 2026-12-22.
- **What a data editor asks for** (Appendix B of the study, sections 9 to
  12). The program, output and command behind every table of the article
  and every generated report; time and peak memory of four offline recipes (the script now runs six;
  the two added after the stored measurement enter with the next one),
  the machine, the storage and the version of every direct dependency,
  measured by `scripts/measure_requirements.py` into
  `reports/requirements.json` and held to the page by
  `tests/test_requirements.py`; where random numbers are drawn and with
  which seed; and the template README of the Social Science Data Editors,
  item by item. `docs/data-availability.md` gains one data citation per
  source.
- **[Extension] The low-cost carrier's arrival as a staggered event**
  (`docs/extensions/low-cost-entry-as-an-event.md`, `airline-delays
  event-study`, `just event-study`, `reports/extensions/`). The article
  leaves the effect of low-cost pressure on delays as an empirical matter
  and its panel opens a year after the first arrival. The reconstruction
  panel opens in 2000, so an imputation event study (Borusyak, Jaravel and
  Spiess 2024) asks whether the incumbents' delays change on the threat or
  on the entry. The design was written before any estimate and not changed.
  The answer is inconclusive, and the page says so in its first lines: the
  threat fails its own pre-trend test (p = 0.006), because 86 of its 122
  treated routes are one cohort; the entry shows no detectable change, +1.4
  percentage points with a 95% interval of [-0.6, +3.4] by route and
  [-1.0, +3.8] with a dyadic variance. Eleven sensitivities are all
  reported. `reports/summary.json` gains the block `entry_event_study`. No
  existing number changes.
- **Three evidence exhibits** (`airline-delays exhibits`, `just exhibits`,
  `reports/exhibits/`), each a figure with the finding as its title and a
  JSON file behind every number. Late arrivals by year with the events
  recorded in the period, where the years before 2010 are marked as a floor
  (chapter 5). The two concentration coefficients of Table 3, column (2),
  read in percentage points of late flights for a rise of one within-route
  standard deviation and of the interquartile range, with the published and
  the re-estimated coefficients side by side; this reading is an extension,
  because the article reports coefficients on the log-odds (chapter 7). The
  two prediction horizons by test year against the score of a random ranking
  (Appendix A). `reports/summary.json` gains the block `exhibits`, and both
  pipeline recipes run the command before the summary.
- **Appendix E, "Beyond the article: the estimates under other inference
  choices"** (`docs/study/appendix-e-other-inference-choices.md`,
  `airline-delays robustness`, `just robustness`, ADR-0027). The article
  tested its residuals and chose Newey-West errors; that choice is the first
  row of every table and reproduces `reports/replication/results.json`. The
  appendix estimates the 2SGMM columns of Tables 3, 4 and 7 under six other
  choices (two more bandwidths, clustered by route, by city pair, by route
  and month, and Driscoll-Kraay), each with the strength of its first stage
  and an Anderson-Rubin test that does not lean on it. The two concentration
  terms have the article's sign in all 16 columns under each of the seven
  choices; their level of significance depends on the choice, and each row
  is reported as its own answer. It also counts the rows that identify
  potential competition (18 in column (2) of Table 3, on five routes),
  leaves each of those routes out, repeats the estimates without `maxprdel`
  and without the months of the air traffic crisis, and measures the
  replication gap with the ruler of nested samples. `reports/summary.json`
  gains the block `robustness`.
- **Chapter 9 of the study, "One game for two literatures"**
  (`docs/study/09-one-game-for-two-literatures.md`, ADR-0027). The article has
  no formal model; the chapter writes one for it, after the fact, as
  exposition and not as a test. An airline chooses flights at the airport and
  effort on punctuality on the route, and one equation for delay carries both
  concentrations with opposite signs: H1 and H2 hold together, the symmetry
  the airport literature assumed hides one behind the other, and the sign of
  low-cost entry is open because it is the sign of one difference the article
  leaves to the data. A table compares the game with the article item by
  item. `airline-delays theory` also writes `reports/theory/unified.json`,
  `unified.md` and a figure that sets the two channels beside the article's
  Table 4, where the route coefficient is the one that loses its stars when
  the airport term is left out. 28 symbolic checks, each with a neighbouring
  false statement that it must reject.
- **Two pages beyond the article** under `docs/extensions/`: the concentration
  at which the congestion toll is zero, and the prediction that
  internalisation matters more where congestion is higher. Derived, not
  estimated, and each opens by saying so.
- **An architecture page and three guards that keep it true**
  (`docs/architecture.md`, `tests/test_layers.py`, `tests/test_paths.py`,
  `tests/test_prediction_run.py`). The page draws the pipeline, lists what
  each stage reads and writes, states which subpackage may import which, and
  indexes every decision with its status. A test walks the imports of the
  package and fails when one points against the stack; the single exception,
  `schema` reading the fact table's column names, is named and is itself
  tested. `mypy` runs in the lint job over the whole package. The prediction
  runner is exercised end to end on the committed fixture, where a planted
  leak stops it before any model is fitted.
- **Chapter 8 says what later work found, for and against.** A new section 3
  reads seven works by their abstracts (2026-12-22): Miranda and Oliveira
  (2018) and Calzada and Fageda (2023) find internalisation at the airport
  again, the second for network airlines only; Chen and Lin (2021) do not
  find it in East Asia; Gil and Kim (2021) find incumbents improving quality
  under a threat of entry, of which Goolsbee and Syverson (2008) is the price
  counterpart; Roucolle, Seregina and Urdanoz (2020) find a nonlinear effect
  of route competition; Eufrásio, Eller and Oliveira (2021) study schedule
  padding in Brazil. Six of the seven cite the article, checked in OpenAlex
  and in Crossref. The bibliography gains the seven entries, with DOI. The
  section counts no citations: the chapter leaves the counted reception to
  the sister project, and that is unchanged. "What remains open" is now
  section 4.
- **The replication scoreboard is read at the 5% verdict too.** Equal signs
  are a generous ruler: a coefficient can keep its sign and lose its star.
  `estimation.compare.verdicts` compares the stars the article prints with the
  ratio of each re-estimated coefficient to its standard error. 296 of the 306
  coefficients keep the published verdict at 5%; of the 10 that change, 6
  reach 5% here and not in the article and 4 the other way. None is a
  market-structure coefficient of Table 3. The count is in
  `reports/replication/summary.json` (`verdict_5pct` in each table),
  `reports/replication/tables.md` lists the 10 cells, `reports/summary.json`
  carries the totals (`estimation.totals.same_verdict_5pct` and the three keys
  beside it), and chapter 7, the README and the replication note quote them.
  Rebuilt with `airline-delays estimate --rescore`: nothing is re-estimated.
- `docs/study/bibliography.md`: the 18 works that the article cites and the
  study did not list, so the List carries the article's 26 references.
  Chapter 4 cites each one where the article uses it. Eleven have a DOI
  confirmed at Crossref on 2026-12-22; the seven without one are transcribed
  from the article's reference list, and the page says which search failed.
- `reports/prediction/results.md` prints what only the Typst report printed:
  the calibration of the last rolling fold, both horizons side by side
  (`calibration.json`); every leakage check with its result on the real
  flight table (`leakage.json`); the learner's hyperparameters
  (`rolling.json`, `meta.params`); and the sample the permutation importance
  is computed on, with one sentence on why gain and permutation rank
  differently.
- Four statements that only a Typst report made are now in Markdown:
  the naive baselines fall back to the training years' base rate, and the
  H-1 gain follows the share of linked flights (`docs/notes/prediction.md`);
  the fact table is built from 201,055 route-months and 4,269,847
  node-day-hours (chapter 5 of the study).
- `airline-delays predict --render` rebuilds `results.md` from the JSON
  committed next to it, without the flight table, and
  `tests/test_prediction_report.py` fails when the committed page is stale.

### Security

- **One advisory has no patched release**, GHSA-rr9w-vmjp-9cg9 in Pillow,
  read on 2026-12-22. `SECURITY.md` records it and says why no code here
  reaches it; the test above holds that.
- `uv.lock`: Pillow 13.0.0, filelock 4.7.0, virtualenv 21.19.0, urllib3 2.8.1
  and certifi 2026.11.20, the patched releases for the open Dependabot alerts
  on those packages.
- `.github/dependabot.yml`: the Python entry uses the `uv` ecosystem, so a
  version update rewrites `uv.lock` together with `pyproject.toml`.

### Fixed

- **Four stale times.** `just demo` was given as about a second and takes
  about two; `just theory` as about one second and takes about twelve;
  `just robustness` as about two minutes and `just event-study` as about
  15 s, and they take under a minute and about 9 s. The `justfile`, the
  contributing guide, the fixture's guide, chapters 1 to 3, Appendices B and
  E and the help of the `theory` command now quote the measured values.
- **`LICENSE-CC-BY-4.0.md` asked for an attribution with the previous
  title.** It quotes the current one, and
  `tests/test_metadata_consistency.py` holds it to `CITATION.cff`.
- **`scripts/check_prose_numbers.py` no longer reads the 2 of 2SGMM as a
  number.**
- **The entries of 1.1.0, 1.0.0 and 0.1.0 in this file** used a double
  hyphen as a dash in nine places; they now use a comma, a colon or
  parentheses, and no fact in them changed.
- **The dictionary and the data package give the type each table stores.** 51
  columns of `city_month`, 48 of `airline_city_month` and 40 of
  `panel_route_month` were declared in one type and stored in another, most of
  them counts kept as 32-bit floats. The registry now declares the stored
  type, column by column, and `docs/architecture.md` no longer warns that the
  types are inexact. No committed table changed. The tables were not rebuilt
  from the flight-level layer, which the repository does not carry; the
  builders pass through the new writer on the test fixture.
- **No estimation report carries the time of the run.**
  `reports/replication/results.json` and `tables.md` stored the wall time, so
  a second run on an unchanged tree changed two files. The measured time is in
  `reports/requirements.json`, and `estimation.seconds` of
  `reports/summary.json` reads it there.
- **File names in docstrings are checked.** `scripts/check_docs_paths.py` now
  requires a bare `.md` or `.py` name quoted in a docstring or a comment of
  `src/` to be the name of a file of the repository. Three docstrings named
  files that no longer exist and were corrected.
- **The nine "leakage checks" were three.** The stored run holds 3 leakage
  checks, which read the values of a feature, and 6 integrity checks on names,
  keys, targets and the calendar. `prediction.leakage_checks` in
  `reports/summary.json` is now 3 and `prediction.integrity_checks` is 6.
  Appendix A, the prediction note and the generated report print the two kinds
  under their own names.
- **Appendix A no longer puts the calibration error down to the training base
  rate.** The late rate of the training years was below the test year's in
  2008, when the model expected too many late flights, and above it in 2010,
  when it expected too few.
- **No docstring of the prediction package calls the second horizon "at the
  gate"** (ADR-0026). One hour before departure is the clock of a diagnostic,
  not the definition of the horizon.
- **The congestion game is background, not the article's model.** Chapter 3, the
  docstring of the theory package and the contributing guide said that the
  article rests on the leader and follower model of Brueckner and Van Dender
  (2008). The article has no formal model and does not cite that paper: it
  takes its first hypothesis from the line of Daniel (1995) and Brueckner
  (2002) (article, Section 2.1). The game is now presented as a standard model
  of the airport literature, set out as background to that hypothesis and as
  an extension of it. The notes "What this means for the article" of chapters 2
  and 3 no longer credit the article's hypotheses to the game. ADR-0019 still
  carries the older sentence; the amendment is recorded with the next ADR.
- **Three fractions, three names.** The two thirds at the Stackelberg
  equilibrium were called a toll. They are the share of the marginal damage
  that each airline leaves out there, 4,500 of 6,750 in the linear example, and
  charging that amount would cut traffic to three quarters of the efficient
  total. The single toll for both airlines is two thirds of the damage at the
  efficient total, 3,000 of 4,500. Chapter 3, section 7, has a table of the
  names; chapters 2 and 3 and `reports/theory/results.md` follow it.
- **The symmetric optimum is a selection.** Welfare fixes the efficient total
  and not who flies it. Where the leader flies a share s of it, the tolls are
  1 - s(1 - lambda) and s of the marginal damage: the leader's three quarters
  hold at the equal split and at no other, and the two tolls are equal at two
  thirds. With unequal costs every efficient flight belongs to the cheaper
  airline; chapter 3 had called that optimum "asymmetric".
- **The table over the slope of demand compares one market.** Its rows used to
  change the level of demand together with the slope, so traffic rose from
  67.5 to 95 flights before it fell. The demand line now turns around the
  efficient point, 45 flights at a price of 300: the Stackelberg totals are
  67.5, 56.25, 47.25 and 42.1875 against an efficient 45, the losses are the
  ones the table had, and the sign changes at a slope of 0.02 whatever point
  is held fixed. Figure 9 is redrawn.
- **`airline-delays reference` rejects a confidence grade other than A or B**,
  the two that `data/external/README.md` defines. A blank grade was the only
  one it refused before. Every committed row passes.
- **20 column definitions were misspelt by the code that builds them**:
  "arrivaed early", "departured early", "scheduled to arrivae" and "scheduled
  to departure" are now "arrived early", "departed early", "scheduled to
  arrive" and "scheduled to depart", in `docs/dictionary.md` and in
  `datapackage.json`. The same pass replaces the em dash of 23 definitions by
  a colon. No definition changes its meaning.
- **The prediction's modelling table is written in a fixed row order.**
  DuckDB returned the joined rows of a year in an order that changed from
  one run to the next: three builds on the demonstration sample gave the
  same rows in three different orders. The trees and the permutation
  importance sample rows by position with a fixed seed, so a rebuild drew
  different flights. The table is now sorted by every column before it is
  written, three builds give the same files byte for byte, and
  `tests/test_prediction_row_order.py` holds it. The scores committed in
  `reports/prediction/` predate the change and are not refitted here, which
  needs `data/staged/`; Appendix B, section 11, says so.
- **ANAC's prior authorisation of the purchase of Varig by Gol is dated
  2007-04-03** in `data/external/events.csv`, the day of the board meeting.
  The row carried 2007-04-04, inferred from the address of an article that
  had not been opened; the article, read on 2026-12-22, is dated the 4th
  and reports the decision of the 3rd. No number in any report depends on
  that row.
- **The one row of `data/external/capacity.csv` comes from press coverage,
  not from the BNDES study.** The file's own `source` column said so;
  `docs/data-availability.md`, the README and Appendix C named BNDES as the
  holder. The study is still cited as what the article used.
- `justfile`: the full chain takes about an hour, not 45 minutes, by the
  times recorded in `reports/summary.json`.
- **Chapters 2, 3, 4, 7 and 8 no longer say that an estimate measures
  Proposition 1**, nor that the congestion game gives the low-cost variables
  an expected sign. The article tests the sign of H1 and imposes no sign on
  H3. In the example of chapter 3 the more concentrated duopoly flies more
  (index 0.556 against 0.50, traffic 67.5 against 60), so the index and the
  proposition are not the same statement; the chapters now say so.
- **What the type checker and the new tests found.** Thirty-one type errors,
  fixed with real types and no blanket ignore. The prediction report crashed
  when no legacy flight fell outside the scope; it now prints `n/a`, and the
  committed page is unchanged. Importing the package outside a checkout
  stopped with a path error deep in a stage; it now stops at import with a
  message that says what to do. A figure built without the Inter font warned
  nobody. Five names that nothing read, two copies of the cause-code sets in
  the column registry and docstrings pointing at modules that no longer exist
  are gone. The estimates are identical to the last digit: `estimate` was
  re-run and compared float by float.
- Chapter 8, section 1, said that the separation of route and airport
  concentration is "the piece that later works reuse the most", in a chapter
  that counts no citations; it now names the work that builds on it
  explicitly. The same section said that a low-cost carrier in an endpoint
  city "reduces the delay of the incumbents"; it now carries the article's
  caution, as the README, the overview and chapter 7 do.
- **The result on the low-cost carrier is stated as the article states it.**
  The README, the overview and chapter 7 said that a low-cost carrier in an
  endpoint city reduces the delay of the incumbents. The article is more
  guarded (Section 4): some evidence of extra internalisation after entry, for
  the odds of a delay and not for its length. The coefficient of `maxalccfu`
  has two stars in the odds column of Table 3 and none in the two columns in
  minutes, -0.4861 (1.683) and -0.823 (1.706), and Table 2 gives the variable
  a mean of 1.00 and a standard deviation of 0.04. The three pages now say so,
  and `reports/summary.json` carries the published values they quote
  (`published.table3.col4`, `.col6` and `published.table2.maxalccfu`).
  Chapter 4 already read the result this way.
- **The at-the-gate horizon is an upper bound, and the pages now say so with
  the number.** H-1 adds the inbound leg's realised delay whether or not that
  leg had landed one hour before departure: ADR-0009 defines the horizon by
  its information. It had landed in 2.0% to 5.6% of the links with a readable
  arrival over 2000-2013, and in 2.8% to 5.6% in the eight test years.
  `README.md` gave the 0.757-0.824 row as "at the gate" with no qualifier, and
  `ROADMAP.md` said the share was low "before 2010"; it is 3.0% to 5.5% in
  2010-2013. The share is now a column of the by-year table of
  `reports/prediction/results.md` and two entries of `reports/summary.json`
  (`prediction.inbound_landed_one_hour_before` and
  `prediction.rolling.inbound_landed_one_hour_before_share_min` and `_max`),
  and the README, appendix A, the prediction note and the roadmap quote it.
  Nothing is refitted, and the horizon keeps its name and its definition.
- **Prices against quantities under uncertainty: the page gave the wrong
  rule.** Chapter 1 and the footnote of Figure 2 said that the toll loses less
  because social marginal cost is steeper than marginal benefit, and that the
  steeper the cost, the more the price instrument wins. The losses of the
  figure stand (20 for the toll, 45 for the quota); the reason was wrong. What
  decides is the slope of the marginal external cost (SMC less PMC, 1 here)
  against the slope of the net private marginal benefit (MB less PMC, 1.5):
  the toll wins while the first is the flatter. With an SMC slope of 3, still
  steeper than the benefit, the quota loses 28.125 and the toll 78.125.
  `figures.json` now carries the two slopes and the counter-example
  (`fig2.quantities`), the figure prints the right rule, and the chapter
  quotes them. The remark that a sentence of the monograph states the rule
  with the sign reversed is removed: it rested on the wrong rule, and the
  monograph is not in the repository to settle it.
- Figure 9 was titled "With sloping demand, Stackelberg traffic falls below
  the optimum". It is above the optimum at three of the four points and below
  it only at the steepest demand (35.625 against 38). The title and the
  chapter now say that, and both say that the point at zero slope is the
  basic case with the price fixed at 300, while the others use the linear
  demand with intercept 400: the first step changes the level of demand as
  well as its slope.
- Statements that a committed artefact contradicted, each measured before it
  was changed. Chapter 1: uncertainty in cost makes price and quantity
  equivalent only when it lies in the external cost. Chapter 2: the efficient
  volume is a best response to neither volume of the two-strategy game, not
  "to nothing" (it answers 45 in the continuous game). Chapter 3: the ratio of
  flights equals 1/(1 - lambda) at every Stackelberg point, it does not move
  towards it. Chapter 4: the reading of the controls holds for column (2);
  in Table 6 the off-peak volume is negative with stars in columns (3) to
  (6). Chapter 5: of the 308 missing first lags, 159 are the first month of a
  route and 149 follow a gap; `maxprdel` is missing because its definition
  was not recovered, not because of a source. Chapter 7: the means and
  standard deviations of Table 2 differ by less than 0.01 except in three
  variables, not "in the second decimal"; the four coefficients that change
  sign are at most 0.38 of their standard error; the seasonal dummies bring
  `maxcthhi` closer to the published value and take `rthhi` further from it.
  Appendix B: `just pipeline` ends with `check-analysis`. Appendix C: no
  release is archived at Zenodo yet.
- The same, in the research notes. `prediction.md`: 260,188 realised flights
  without a target from 2000 to 2009, not 260,605, which is the count to
  2013; `origin_movements_hour` ranks 5th and 6th in importance, so scheduled
  congestion does contribute; training starts in 2002; section 4.2 comes
  before 4.3. `replication.md`: OLS reverses the sign of the two
  concentrations in the two ODDS columns, 4 of 12 comparisons, not "without
  exception". `staging.md` and the docstring of `staging/build.py`: of the
  3,723 rows that do not match their file, 2,100 have no date, and the
  calendar boundary explains most of the other 1,623. `features.md`: the list
  of missing columns is that of the estimation contract. `monograph-2013.md`:
  the passenger concentrations are null in the reconstruction panel, not in
  every table. `references.md`: one sentence said two things about when three
  laws were read; a rule was attributed to `CLAUDE.md`, which does not state
  it; and the translation had added an item to a list.
- **The hypotheses are the article's, with the article's signs.** Chapter 4
  gave route concentration an ambiguous expected sign and both low-cost
  variables a negative one, and derived the three hypotheses from the game of
  chapter 3. Section 2 of the article does neither. It takes H1 (airport
  concentration, more internalisation) and H2 (route concentration, less
  incentive to keep the schedule) from two literatures and gives each a
  direction, and it states H3, with H3a through the airport and H3b through
  the route, without a sign restriction. `bridge.py` now records that:
  `rthhi` expects a positive sign, `lcc` and `maxalccfu` expect none, and each
  row of `bridge.rows` names its hypothesis. The generated table of
  `reports/theory/results.md` gains the column. No published coefficient and
  no number of the model changes.
- `docs/study/04-from-the-model-to-the-hypotheses.md`, section 1, is rewritten
  from Section 2 of the article: the airport literature and the route
  literature, what each assumed away (route symmetry; no effect from the
  airport), the framework that drops both assumptions, the three hypotheses
  and the article's conceptual model. Each section says where the game of
  chapter 3 stands: it delivers H1 in closed form, it has no quality choice
  and so does not deliver H2, and the monograph's assumption about the entrant
  is a statement about the entrant, not about the incumbents' response.
  Chapters 0, 3 and 7 say the same.
- The description of `maxprdel` in the bridge said "the busier endpoint". The
  registry defines it as the larger share of delayed flights of the two
  endpoint cities, all carriers, and the bridge now says that.
- `docs/study/bibliography.md` listed Brueckner and Van Dender (2008) as cited
  in chapter 4, which does not cite it.
- `reports/theory/results.md`, the table that leads from the model to the
  article: the column of expected signs printed a hyphen both for a negative
  sign and for no expected sign, so `cshare` and `rthhi` (none) read like
  `maxcthhi` (negative). It prints "none" now. The heading of the figures
  section said five figures and listed eleven.
- `docs/notes/replication.md` said the minima and maxima of Table 2 agree
  with the published ones to the fourth decimal. The article prints two
  decimals, and `reports/replication/results.json` gives 13 of 13 minima and
  11 of 13 maxima equal at two: the maximum of `dailyflncong` is 115.8108
  against 115.80 and that of `princident` 0.2667 against 0.30.
- `airline-delays fact`: `--from` or `--to` alone now selects a window; before,
  either one alone was ignored without a message. A partial window is refused
  when the destination is `data/analysis/`, so a slice can no longer replace
  the tracked full-sample tables; `--out-dir` writes it elsewhere.
- `schema.dtype_matches` compares an alias whole, or as the head of a
  parametrised type. A name prefix no longer passes, so `float64` is not
  accepted where the registry declares `float32`, nor `int64` for `int32`.
  The pandas form of a date (`datetime64`) is now an explicit alias of
  `date32`; it used to pass only because the two names share a prefix.
- `airline_delays.__version__` is read from the installed package metadata
  (it said `0.1.0`), and the download User-Agent carries it. The package
  docstring describes `airline_delays` and its stages, not the retired `vra`
  layout (ADR-0021).
- `prediction/dataset.py`: the flight query calls `bav_scope_sql` and
  `effective_delay_sql` instead of repeating the ADR-0017 rule inline. The
  generated SQL is the same text.
- Docstrings, `ruff.toml` and `.gitignore` named modules, tests and a recipe
  that no longer exist (`ml.leakage_tests`, `replication.published`,
  `tests/test_registry.py`, `tests/test_replication_kp.py`, `src/vra/`,
  `just features`).

- **Theory, equation (12): the uninternalised term was the internalised one.**
  `f1 c'(1 - lambda)/s` is the part of the marginal congestion damage the
  leader counts, not the part she leaves out. Subtracting the efficient
  condition from (12) leaves `s f1 d'(1 - lambda) + (f2 + lambda f1) c'/s`,
  and the second term is the uninternalised damage. `theory/equilibrium.py`
  (`equation_12_terms`), `theory/model.py` and `reports/theory/model.json`
  now carry both: `internalised_term` keeps the old values and
  `uninternalised_term` is the atomistic toll per seat minus it (38, not 19,
  at the Stackelberg point of the linear example). With the corrected term
  the sum of the two wedges has the sign of `F - F*` in every row of
  `comparative_statics.demand_slope`; with the old one it was negative at
  `dd = 0.015`, where traffic is above the optimum. Chapter 3 of the study,
  `reports/study.typ`, Figure 9 and `reports/theory/results.md` follow. No
  identity, equilibrium quantity or welfare number changes.
- Figure 8: the title said the follower reacts less as marginal cost curves;
  its own series shows `lambda*` rising from 0.50 to 0.58. Figure 11: the
  title was cut off at the top of the canvas and an OLS label sat on the
  axis; the canvas is taller, the subtitle shorter and the ticks use the
  decimal comma of the labels.
- Prose that the committed artefacts contradicted. `reports/prediction.typ`:
  the gain of H-1 over D-1 follows the share of flights with a linked inbound
  leg, not a low base rate (`reports/prediction/rolling.json`), and the
  flight-number history is the strongest single feature in both horizons, not
  the second in H-1 (`reports/prediction/importance.json`).
  `docs/study/apendice-a-previsao-de-atrasos.md`: the leakage checks run on
  the first and last year of the real dataset, not on all of it
  (`reports/prediction/leakage.json`). Both READMEs: the *apagão aéreo* began
  after the first of the two accidents, not after both
  (`data/external/events.csv`), and the raw VRA files are refetched, not
  redistributed (`docs/data-availability.md`). `ROADMAP.md` and
  `data/README.md`: `v1.0.0` and `v1.1.0` are released and no Zenodo record
  exists.

### Removed

- **The Portuguese definition of each column** (ADR-0024): the field
  `x-definition-pt` leaves every field of `datapackage.json` (916 lines), the
  second definition leaves the registry, and `docs/dictionary.md` loses its
  Portuguese column. The 636 English definitions are the same set as before.
  A consumer that read `x-definition-pt` finds it in the release tagged
  `v1.1.0`.
- **The Typst reports and the tracked PDFs** (ADR-0023): `reports/study.typ`,
  `reports/replication.typ`, `reports/prediction.typ`, the design package
  under `reports/sapians/`, the three files under `reports/pdf/`,
  `src/airline_delays/reporting/typst.py`, the `airline-delays report`
  command and the `just report` recipe. Markdown is the only redaction now:
  `docs/study/` is the study, and `reports/theory/results.md`,
  `reports/replication/tables.md` and `reports/prediction/results.md` are the
  generated pages. What only a report stated moved to Markdown first.
  `d5c0da9` holds the files as they last stood, and `v1.1.0` is the last
  release that carries them (ADR-0025).
- `theory_object_pt` from the rows of `bridge` in
  `reports/theory/model.json`: a Portuguese label next to the English one,
  and nothing read it.
- `CONTRIBUTING.pt-BR.md`, `docs/README.pt-BR.md` and `data/README.pt-BR.md`,
  the Portuguese mirrors of three entry pages, and with them
  `scripts/check_readme_parity.py` and its test: with one language there is
  no second page to keep in step (ADR-0024 (4)). `d5c0da9` holds them. The
  retired names join `RETIRED_PATHS`.
- `lightgbm` and the `learner="lightgbm"` path of
  `src/airline_delays/prediction/train.py`. Its advisory has no patched
  release, and no committed result was produced with it. XGBoost stays the
  one learner; `--learner` keeps its name and accepts `xgboost`.
- `reports/build/prediction.pdf` and `reports/build/replication.pdf`, compiled
  before ADR-0020 and ADR-0022 and left behind when the reports moved to
  `reports/pdf/`. `tests/test_prose_vocabulary.py` now checks tracked file
  names against the retired paths, not only the text of tracked files.
- `statsmodels` and `tqdm` as direct dependencies: nothing imports them.
  `statsmodels` stays in the lock as a dependency of `linearmodels`.
- Three unused private names in `schema/columns.py`.

## [1.1.0] - 2026-09-05

The study (`DECISIONS.md` ADR-0022): `docs/` reorganised as the final work
that joins the economics of airport congestion, the game-theory model and the
article.

### Added

- `docs/study/`: the study in Portuguese: an opening, eight chapters in three
  parts (the economics of airport congestion; game theory from the fundamentals
  to the Stackelberg congestion model derived step by step; the article: from
  the model to the hypotheses, data, specification and identification, results
  and replication, reception), four appendices (the delay predictor, how to
  reproduce, rights and licences, extensions) and the bibliography.
- `docs/study/02-teoria-dos-jogos-fundamentos.md`, a game-theory primer with
  airline examples, and the `primer` block of `reports/theory/model.json` that
  `airline-delays theory` writes for its discrete game (pinned by
  `tests/test_theory.py`).
- `reports/pdf/`: the compiled reports are tracked (`study.pdf`,
  `replication.pdf`, `prediction.pdf`); `airline-delays report` stamps the
  PDF with the release date of `CITATION.cff`, which the reports also print,
  so a rerun rewrites identical bytes.
- `scripts/check_markdown_math.py`: GitHub-safe math delimiters, a blank line
  before every table and closed fences, in `just check` and the `docs-paths`
  CI job.

### Changed

- `reports/theory.typ` -> `reports/study.typ`, the study report, extended with
  the article's part (hypotheses, data, specification, results, replication).
- Every mention of the 2013 monograph names USP alone; the source strings of
  `data/external/monograph_airports.csv`, `reports/theory/model.json` and
  `datapackage.json` were regenerated accordingly.
- The theory chapters' mathematics rewritten in the forms GitHub renders
  (inline $`...`$, display in ```math fences).
- `tests/test_prose_vocabulary.py` also rejects the biographical vocabulary
  and the retired paths.
- `docs/notes/`: paths to the study and to `reports/pdf/`; the monograph note
  loses its biographical opening; month tokens in the `AAAA-MM` form.

### Removed

- `docs/tutorial/` (fifteen modules) and `docs/theory/`: the proposal, designs,
  dissertation, peer-review and reception modules are out of scope; the data,
  specification, replication, rights and extensions material lives on in the
  study.

## [1.0.0] - 2026-09-05

The first published release: the repository as an open research compendium of the article. The `0.1.0` entry below is the development history before publication; it was never tagged.

The restructure: the article's estimation panel published, one stage-ordered
package, one narrative in two languages (`DECISIONS.md` ADR-0020, ADR-0021).

### Added

- **The article's estimation panel** (ADR-0020): `data/analysis/article_panel_route_month.parquet`
  and `.csv.gz`, 24,589 route-months x 52 columns, curated once from the authors' final base
  (Stata, header timestamp 3 Dec 2015, 1,829 variables) by `airline-delays article-panel` --
  keys and geography, the flight counts, the six regressands, the nine exogenous regressors,
  the concentration terms, the seven instruments and the components of the two low-cost
  dummies. The generated dummies are rebuilt by `src/airline_delays/estimation/loader.py`; no
  column from a non-open source ships. `data/analysis/article_panel_manifest.json` records the
  sha256 of the source and of both files, the header timestamp and the per-column null counts,
  never a path. Registry layer `article_panel` with bilingual definitions; `tests/test_article_panel.py`.
- **Publication metadata at the Data Package v2 standard.** `datapackage.json` describes every
  published table (both panels, the fact table, the two projections, the curated
  `data/external/` tables and the manifests) with sha256, size, row count, licence, sources
  and field constraints, and lists the regenerated layers under `x-regenerated` with the command
  that rebuilds them. `.zenodo.json` is generated (`airline-delays zenodo-json`) from
  `src/airline_delays/schema/metadata.py`, the single source of title, version, keywords,
  creators, licences and related identifiers that `CITATION.cff` and `pyproject.toml` are
  tested against. A CI job `metadata` rebuilds the four generated files and validates the
  package with frictionless; `just validate` runs the full validation.
- **`reports/summary.json`, the numbers manifest** (`airline-delays summary`): every headline
  number the entry pages quote, read from the committed manifests, tables and reports; no
  timestamp; `tests/test_summary.py` fails when it is stale. `dictionary`, `datapackage`,
  `zenodo-json` and `summary` take `--check`; `airline-delays report` compiles the three reports.
- **The bilingual entry layer**: `README.md` (English, the main page) with `README.pt-BR.md`;
  `docs/README.md`, `data/README.md` and `CONTRIBUTING.md` with their `.pt-BR` counterparts,
  written natively and kept in parity by `scripts/check_readme_parity.py`; an English summary
  paragraph on each Portuguese index page.
- **`docs/editorial/`**: the style guide, the shared README outline with the `summary.json`
  key behind each number, and the number allowlist.
- **The prose checks**: `scripts/check_prose_numbers.py` with `tests/test_prose_numbers.py`,
  `tests/test_prose_vocabulary.py`, and `scripts/check_docs_paths.py` extended to the READMEs,
  every page under `docs/` and the data guides.
- **ADR-0020** and **ADR-0021**.

### Changed

- **One stage-ordered package.** `src/vra/`, `replication/`, `ml/` and `theory/` become
  `src/airline_delays/` with the subpackages `ingest`, `staging`, `reference`, `fact`, `panel`,
  `estimation`, `prediction`, `theory` and `reporting`, plus the cross-cutting `definitions/`
  and `schema/`. The console script is `airline-delays`, one command per stage in pipeline
  order; the `justfile` recipes follow the same names, grouped by stage, with `just pipeline`
  and `just pipeline-full`. Tests are renamed with their modules.
- **Single-source estimation.** `airline-delays estimate` runs Tables 2-7 on the article's
  estimation panel (or any panel carrying the contract, `--panel`), writes `reports/replication/`
  flat and records the panel's path, row count and sha256 in `results.json`; `estimation/common.py`
  becomes `specification`, `loader`, `sample` and `estimators`. Every re-estimated value equals
  the previous run to the last digit (1,097 values compared); the Kleibergen-Paap test against
  the published Table 3 and the replication freshness test run in CI; the demo's last step runs
  Table 2 on the article panel.
- **`empty_actual_means_on_time`** replaces `legacy_missing_actual_as_zero` as the name of the
  ADR-0012 convention: parameter, CLI flag, manifest key and panel column; the reconstruction
  panel is regenerated with the one column renamed and every value unchanged.
- **The prose, rewritten as one narrative**: `README.md`, `CLAUDE.md`, `AGENTS.md`,
  `CONTRIBUTING.md`, `SECURITY.md`, `ROADMAP.md`, `DECISIONS.md`, `docs/data-availability.md`.
  In `DECISIONS.md` the evidence of ADR-0001, 0002, 0005, 0012, 0013 and 0017 becomes "Basis"
  and states the article's definitions, restated by its first author; ADR-0019 follows the
  package paths. Registry definitions that quoted agreement rates are reworded; the dictionary
  and the data package are regenerated.
- **This changelog is consolidated**: the history before the restructure is the 0.1.0 entry.

### Removed

- **The verification layer against the authors' final base**, superseded by publishing the
  base itself (ADR-0020): the comparison package under `replication/` and its pytest marker,
  the reconciliation script with its report and by-month table, the agreement-rate table under
  `data/analysis/`, the private-data directory and the environment variable that pointed outside
  the repository, the `public/`/`private/` split of `reports/replication/`, the page of
  divergences and the audit directory under `docs/`, `scripts/verify_reconcile.py`,
  `scripts/check_no_private_paths.py`, the `vra verify` command with its recipes, and the two
  `no-private-data` pre-commit hooks.

## [0.1.0] - 2026-09-05

The repository before the restructure: reconstruction, replication, prediction and theory, built between the scaffold and the pre-publication audit.

### Added

- Repository scaffold: `LICENSE` (MIT) and `LICENSE-CC-BY-4.0.md`, `CITATION.cff` with the article as preferred citation, the governance pages, `pyproject.toml`, `justfile`, `ruff.toml`, pre-commit, CI (`ci.yml`, `docs-lint.yml`, `security.yml`) and Dependabot.
- Ingest and staging: the 168 monthly ANAC VRA CSVs for 2000-2013 downloaded from the SIROS listing (2.17 GB, sha256 per file in `data/raw/manifest.json`, idempotent), a command that measures a raw file's layout instead of assuming it, and both raw layouts (12 columns, comma, latin-1, CRLF to 2009; 20 columns, semicolon, UTF-8, free-text justification from 2010) parsed into 13,652,322 flight legs at `data/staged/year=YYYY/part-0.parquet` (zstd 9); offline fixtures cut byte for byte from the real files; `docs/notes/staging.md`.
- Reference tables under `data/external/`, every row with a source, a URL, a retrieval date and a confidence grade: node map and distances (OurAirports), dated airline groups and events, IAC 1504 code tables, federal holidays and computed observances, capacity and slot rows; `docs/notes/references.md`.
- The fact table `group x route x month` over the replication universe (87 columns, one scan per staged year) with its city-month and airline-city-month projections through `aggregate()`, tested for additivity and shipped as the `v_check_additivity` view in `sql/views.sql`; the route-month reconstruction panel (228 columns over the 27 nodes of ADR-0001) with the article's column names, the declared variants and the new feature families; `docs/notes/features.md`.
- Definitions: dated groups and four classes (ADR-0011), the article's three justification sets beside the ADR-0005 taxonomy, flight-share concentration with a passenger-weighted placeholder, the ADR-0007 p90 congestion proxy, a hub score with volume floors.
- The ADR-0012 convention as a named parameter selecting the denominator of every proportion and mean (`True` for the reconstruction panel, `False` for prediction) and the per-year share of realised flights with no actual time.
- The column registry and the documentation generated from it, `docs/dictionary.md` and `datapackage.json` (Frictionless v2), never hand-edited and checked in both directions against the tables built.
- The replication layer: Tables 2-7 of Bendinelli, Bettini & Oliveira (2016), one module per table; the do-files' sample filters, regressor and instrument lists, rebuilt route, time and seasonality dummies and HAC settings; `reports/replication.typ`; `docs/notes/replication.md`.
- The Kleibergen-Paap rk LM and rk Wald F and the Cragg-Donald Wald, which no Python package provides, with the i.i.d. collapses tested; the published numbers parsed into `published.json`; the ADR-0008 sensitivity grid.
- `data/analysis/*.parquet` and `*.csv.gz` tracked in git (ADR-0014) with the pre-commit large-file threshold raised to 50 MB; `just check-analysis` rebuilds the panel from the committed fact table and fails on drift; manifests stamped with the short git commit.
- Flight-level delay prediction: the modelling table of 10,200,560 scheduled flights with 46 D-1 features, 3 inbound-leg features for H-1 and five targets, one DuckDB scan per year; the rolling origin 2006-2013 and the fixed split of ADR-0009; XGBoost with early stopping on each fold's validation year; AUC, PR-AUC, Brier, calibration, two naive baselines and permutation importance; `reports/prediction/`, `reports/prediction.typ`, `docs/notes/prediction.md`.
- The leakage rule as nine executable checks, run on the fixture in the test suite and on the real dataset in the prediction run, plus a test that plants a leak and asserts the checks catch it.
- `just demo` (`scripts/demo.py`, `tests/test_demo.py`): the committed fixture through the same code path as the full pipeline in about one second, offline, writing only under the git-ignored `data/derived/demo/`.
- The theory layer (ADR-0019): the Stackelberg congestion model of the author's 2013 undergraduate monograph re-derived with sympy (equations (1)-(12), the reaction-slope bounds, the leader's toll at three quarters of the marginal damage under linear cost, the inelastic-demand condition, 29 identities pinned by `tests/test_theory.py`) with numeric examples, comparative statics, a low-cost-entrant extension and the join of each theory object to the article's published signs; eleven figures drawn with matplotlib in the SAPIANS style; `reports/theory.typ` as a SAPIANS report on the design package vendored under `reports/sapians/`; the four Portuguese chapters of `docs/theory/` with `bibliografia.md`; tutorial module M14.
- The data side of the 2013 monograph: `data/external/monograph_airports.csv` (its 38 listed airports, grade A) with `scripts/monograph_airports.py` and its test; `docs/notes/monografia-2013.md`; source 15 of `docs/data-availability.md`.
- Documentation: the README with cited numbers, the Data Availability Statement source by source, the Portuguese tutorial (M0-M13), `docs/notes/`; `scripts/check_docs_paths.py` in CI over the README and the tutorial.
- An earlier verification layer compared the reconstruction with the authors' final base column by column and committed agreement statistics only; retired in the restructure above.

### Changed

- The prediction layer reads an empty actual time on a realised pre-2010 flight as "no alteration reported" (ADR-0017, a panel of three reviewers under ADR-0010, `docs/notes/colegiado-adr0012.md`): delay 0 and the flag `on_time_no_bav`, for carriers of class FSC, LCC or regional only; arrival targets go from 4,965,966 to 8,686,697 of 10,200,560 rows, and `reports/prediction/results.md` prints both readings side by side. The reconstruction panel is unchanged (ADR-0012).
- `fsc_*` panel columns use the article's own FSC carrier set; the class-based family moves to `fscc_*` (ADR-0013). Only names moved; the rename fixed the regressands the estimation read.
- The outlier threshold applies to the absolute value of the delay (ADR-0015): every sum, mean and share of minutes tests `abs(delay) < threshold`; `actual_time_suspect` is written at staging and the modelling table counts the excluded flights per year.
- `docs/data-availability.md` sources 1, 3, 9, 12 and 13 amended with what the monograph documents about the VRA's composition and the RPE series; tutorial modules M0, M1, M2, M5, M11 and M13 point to the theory chapters.

### Fixed

- The 2002 fixture lost its CRLF on every fresh clone, so the suite failed for everyone but the author (audit B-1): the fixtures are `-text` in `.gitattributes`, re-added with their bytes, and a test names the file if a fixture arrives normalised again.
- Absolute paths into the author's private research archive were committed in `data/external/` (audit B-2): the rows now cite "author's research notes (private, not redistributed)" with a public URL where the fact has one, and a content scan over every tracked text file guards the archive's layout.
- The README generalised the article's central result (audit M-1): the OLS-to-2SGMM sign inversion of the HHI terms occurs in 4 of the 12 comparisons, the `ODDS` columns, and all 4 replicate; the agreement on whether the sign flips holds in 12 of 12. Both statements are computed by the estimation code, never hand-derived.
- The ADR-0017 accounting was counted twice, differently, with one column mislabelled (audit M-2, M-3): one canonical `accounting` block in `reports/prediction/dataset.json`, quoted everywhere and computed nowhere else.
- The prediction runtime in the README was printed by nothing (audit M-4): a `runtime` block in `reports/prediction/dataset.json`.
- Two placeholder DOIs would have shipped (audit M-5): `datapackage.json` omits `id` until a DOI exists, the README badge renders no dead link, `CITATION.cff` carries no `doi:` of its own.
- Smaller audit corrections (m-1 to m-12): dead internal paths, a mistyped AUC bound, byte-reproducible `csv.gz` and `null_actual_by_carrier.csv` (deterministic labels instead of `any_value()`), superseded counts in this file, the ruff hook pinned to the locked version, a non-existent path filter dropped from `docs-lint.yml`, the sign-disagreement rows in one order.
- Duplicated route-month keys fixed at the source (ADR-0016): the fact table selects each calendar year across the whole staged tree instead of grouping inside the source-file directory, and asserts uniqueness; the panel is 31,313 rows over exactly the 168 months 2000m1-2013m12, the fact table 165,763 cells; `tests/test_keys_unique.py`.
- `registry.DTYPE_ALIASES` accepts `category` and `dictionary` as physical forms of a declared `string`; `registry.resource` omits `primaryKey` when none is given; `collapse_fact` is kept as the compatibility path for a fact table built before ADR-0016 held.
