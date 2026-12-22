# docs/

The documentation of `airline-delays` that does not fit on the README.
Everything below is reached from `README.md`, and every page is English
(`DECISIONS.md`, ADR-0024); `README.pt-BR.md` is a short Portuguese summary.

| Path | What it holds |
|---|---|
| `architecture.md` | The architecture: the pipeline and its data layers in one diagram, the module map with the import rule that `tests/test_layers.py` checks, what each stage reads and writes, and the status of every decision record. |
| `dictionary.md` | The data dictionary: 636 columns across 7 layers, from the staged flights to the flight-level modelling table, each with its type, unit, aggregation rule and definition. Generated from `src/airline_delays/schema/columns.py` by `airline-delays dictionary`; never edited by hand. |
| `data-availability.md` | The Data Availability Statement, source by source: holder, how to obtain, restrictions, cost and time. `data/README.md` and the README's "Data availability" section are its short versions. |
| `editorial/` | The rules the prose follows: `style-guide.md` (seventeen rules, from tone to the naming of the two panels), `readme-outline.md` (the fixed skeleton of `README.md` and the `reports/summary.json` key of every number), `number-keys.toml` (which keys of that file each section may quote) and `number-allowlist.txt` (the few numbers that are constants, not measurements). |
| `notes/` | The research notes behind the decisions in `DECISIONS.md`: staging, the fact table and panel, the replication, the reference tables, the prediction layer, the review panel of ADR-0017, the licence request to ANAC and the 2013 monograph. Index in `notes/README.md`. |
| `study/` | The study, the final work: an opening, nine chapters in four parts (the economics of airport congestion; game theory, from the fundamentals to the Stackelberg congestion model derived step by step; the article, from the model to the hypotheses, the data, specification and identification, results and replication, and reception; and a synthesis that writes the article's argument as one game), seven appendices (the delay predictor, how to reproduce, rights and licences, extensions, other inference choices, supporting figures, three discussions of what the game leaves out) and the bibliography. Index in `study/README.md`. |
| `extensions/` | Pages that go beyond the article, each one opening by saying so (ADR-0027). The index is `extensions/README.md`. |

Every path and every `just` or `airline-delays` command quoted under `docs/`
is checked by `scripts/check_docs_paths.py`, and every number on the entry
pages by `scripts/check_prose_numbers.py` against `reports/summary.json`.
