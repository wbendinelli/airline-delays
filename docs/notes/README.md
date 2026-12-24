# docs/notes/

Research notes: the working notes behind the decisions and the claims made
elsewhere in the repository. The evidence for `DECISIONS.md` lives here; the
decision text itself stays in that file. This index is the summary of the
directory.

| Note | What it covers |
|---|---|
| `staging.md` | The two raw VRA layouts (12 columns to 2009, 20 from 2010), field by field, and every cleaning decision, with a per-year row count. Behind ADR-0001, ADR-0002 and ADR-0008. |
| `features.md` | The fact table and the reconstruction panel: what each column family is, how the article's definitions (universe, node map, carrier sets, delay rules) are applied, and the `empty_actual_means_on_time` convention of ADR-0012. |
| `replication.md` | How Tables 2-7 are assembled from the article's estimation panel (the sample filters, the HAC and Kleibergen-Paap choices) and how the re-estimated tables compare with the published ones. |
| `references.md` | How every table under `data/external/` was built, what is confidence grade A (a primary source read directly) and what is grade B (a convergent but unverified secondary source), and the open items of each. |
| `prediction.md` | The flight-level prediction layer: the unit and the five targets, the two horizons, day ahead and inbound delay known (keys `D-1` and `H-1`), the leakage rule, the leakage checks that test it and the integrity checks beside them, the rolling-origin result and the scope of the pre-2010 target. Behind ADR-0009, ADR-0015 and ADR-0017. |
| `review-panel-adr0012.md` | The review panel of ADR-0010 on the empty actual times of the 2000-2009 files: the question, the method, the three opinions in full and the decision that became ADR-0017. |
| `review-panel-2026-12-22.md` | The review panel of ADR-0010 on five decisions before the showcase is built (the size of the study, the name of the second prediction horizon, the theory figures, the page on inference, where the new theory lives): the questions, the three opinions in full and the decisions that became ADR-0026 and ADR-0027. |
| `discussions-2026-12-22.md` | The five sessions behind Appendix G of the study, archived under `discussions/2026-12-22/`, in which language models wrote statements about the game of chapter 9 and computer algebra decided each one: the protocol as fixed before the first run, every statement with its label, what departed from the protocol, which statement became which check of `src/airline_delays/theory/discussions.py`, and the texts given to the models. Behind ADR-0029. |
| `flexible-controls-2026-12-22.md` | A pilot on a choice the article did not make: its two concentration coefficients with the control variables entered through a learned function. The protocol and its two gates as fixed before any estimate, the check with the procedure switched off, the simulated panels, the first stage that did not pass the second gate, and why no coefficient was estimated. Behind Appendix E, section 13, and ADR-0031. |
| `learning-carriers-2026-12-22.md` | A pilot in which carriers that learn by repeated play choose flights at the airport stage of chapter 9: the protocol and its two gates as fixed before the grid ran, the results, the control with no patience, and what the runs cannot show. Behind Appendix G, section 7, with the note below (ADR-0032). |
| `learning-punishment-2026-12-22.md` | A second pilot on the same carriers: one of them leaves the outcome for one period, and the note reads whether its rivals answer and whether leaving pays. The protocol and its gates as fixed before any code, the results, and what they cannot show. Its rule closed the work on carriers that learn (ADR-0032). |
| `repeated-records.md` | The records of the VRA files that are equal in every field: where they are over the 14 years, which reading of them the counts of the article's estimation panel agree with month by month, what counting each once would move in the reconstruction panel, what is built from the staged flights, and how many enter each fold of the predictor. The state before the rule of ADR-0034, and the evidence for it. |
| `complexity-ladder-2026-12-23.md` | **[Extension]** A pilot on the flight-level predictor: a simple rule, a linear model, one tree and the stored XGBoost on the same flights. The protocol as fixed before any fit, the results, nine diagnostics of why the linear model scores close to the boosted trees, the discussion of them, and a proposal for the tuning of XGBoost, written before any of it was run. Behind Appendix A, section 9. |
| `learners-first-protocol-2026-12-23.md` | **[Extension]** The first protocol of a comparison of XGBoost with LightGBM, CatBoost and TabM. It stopped at its gate 0, because the stored run and the pilot had read two builds of the modelling table, and no other learner was fitted. The addendum gives the cause, which ADR-0033 corrects. |
| `learners-second-protocol-2026-12-23.md` | **[Extension]** The second protocol of the same comparison, on the table that repeats: the gates, the settings matched across libraries, the separate environment and the results. Closed by the owner's decision with part of the grid fitted: XGBoost stays, and TabM was not fitted. Read in Appendix D, section 8. |
| `xgboost-tuning-2026-12-24.md` | **[Extension]** A search over the settings of the predictor's XGBoost: the protocol as fixed before any code, the settings chosen on 2002 to 2005 and frozen, the counts and the ranges on the eight test years against the stored settings, the cells where the refit differs from the stored run, the time, the four departures, and a reviewer's discussion: what carries the gain, its limits, two checks to make before the settings are adopted, and what must not be claimed. The predictor's settings do not change. Behind Appendix A, section 10. |
| `xgboost-adoption-checks-2026-12-24.md` | **[Extension]** The two checks that the reviewer of the search asked for before its settings are adopted: the stored setting with one-hot splits alone, on 2002 to 2005, and the stored, single-change and searched settings through the predictor's own code on the eight test years. The protocol as fixed before any code, the frozen candidates and the results. The discussion waits for a separate reviewer. The predictor's settings do not change. |
| `esic-vra-licence.md` | The text of the e-SIC request behind the VRA licence reading of ADR-0000; the protocol number and the reply go here when they exist. |
| `monograph-2013.md` | The data side of the author's 2013 undergraduate monograph (USP): its sources, its 38 listed airports against the 27 nodes (`data/external/monograph_airports.csv`), its six airline groups as a dated source for `groups.csv`, what its surviving do-file does, and why its own regression is not re-estimated here. Behind ADR-0019. |

The commit hashes cited in the notes of the pilots on the predictor are those of the
branch of their pull request, which is merged by squash: GitHub keeps them
reachable under the pull request.

The study, `docs/study/`, cites these notes chapter by chapter
(`docs/study/05-the-data.md` through `docs/study/07-results-and-replication.md`
lean on them most); this index exists so that a reader who lands here first
knows what each file covers before opening it.
