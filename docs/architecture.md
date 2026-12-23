# Architecture

How the code is organised, what each stage reads and writes, which part may
import which, and which decisions are in force. The package,
`src/airline_delays/`, holds one subpackage per pipeline stage (ADR-0021) on top
of two shared ones. `tests/test_layers.py` checks the import rule below, and
`scripts/check_docs_paths.py` checks every path on this page.

## The pipeline

Rectangles are stages and cylinders are files. Solid arrows are data. The
`justfile` is the only description of the order in which the stages run; each
recipe calls one `airline-delays` command.

```mermaid
flowchart TD
  ANAC(["ANAC, monthly VRA files"]) --> ING["ingest<br/>just fetch"]
  ING --> RAW[("raw<br/>data/raw/")]
  RAW --> STG["staging<br/>just stage"]
  STG --> STAGED[("staged flight legs<br/>data/staged/")]
  REF[("reference tables<br/>data/external/")] --> CHK["reference check<br/>just reference"]
  REF --> STG
  REF --> FCT
  REF --> PAN
  REF --> PRE
  STAGED --> FCT["fact<br/>just fact"]
  FCT --> FACT[("fact table and city projections<br/>data/analysis/")]
  FCT --> CTX[("route-month context, node-day-hour<br/>data/derived/")]
  FACT --> PAN["panel<br/>just panel"]
  CTX --> PAN
  PAN --> RECON[("reconstruction panel<br/>data/analysis/")]
  AUTH(["the authors' final base"]) --> CUR["curation<br/>just article-panel"]
  CUR --> ART[("the article's estimation panel<br/>data/analysis/")]
  ART --> EST["estimation<br/>just estimate"]
  PUB[("published tables<br/>published.json")] --> EST
  PUB --> THE["theory<br/>just theory"]
  EST --> THE
  STAGED --> PRE["prediction<br/>just predict"]
  FACT --> PRE
  PRE --> ML[("flight-level table<br/>data/derived/ml/")]
  ML --> PRE
  EST --> REP[("reports/replication, prediction, theory")]
  PRE --> REP
  THE --> REP
  RECON --> EVT["event study<br/>just event-study"]
  FACT --> EVT
  EVT --> EXT[("reports/extensions")]
  EXT --> SUM
  REP --> EXH["exhibits<br/>just exhibits"]
  FACT --> EXH
  ART --> EXH
  EXH --> EXR[("reports/exhibits")]
  EXR --> SUM
  REP --> SUM["reporting<br/>just summary"]
  FACT --> SUM
  RECON --> SUM
  ART --> SUM
  SUM --> NUM[("reports/summary.json")]
```

The article's estimation panel does not come out of the pipeline. It is
curated once from the authors' base and enters from the side (ADR-0020). The two
panels share their definitions: the universe, the node map, the carrier sets and
the delay rules.

## The module map

The subpackages form a stack, listed here from the bottom to the top. A
subpackage may import the ones above it in this table and never the ones below
it. Any of them may import `src/airline_delays/paths.py`, which resolves the
repository's folders and stops with a message when the package runs outside a
checkout.

| Subpackage | What it owns | May import |
|---|---|---|
| `definitions` | The scientific rules, free of pipeline code: universe, nodes, carriers, delays, cause codes, congestion, concentration, hubs | nothing |
| `schema` | The column registry, the writer that holds every table to it, and what is generated from it: the dictionary, the data package, the Zenodo metadata | `definitions`, and `fact` by exception |
| `ingest` | The download from ANAC, the two raw layouts, the fetch manifest | the two above |
| `staging` | Raw files to typed flight legs, one year at a time; the DuckDB connection and the provenance helpers, the manifest check among them | everything above |
| `reference` | The checks on the tables of `data/external/`: provenance and primary key of every table, and the ADR sets that `groups.csv` and `cause_codes.csv` encode | everything above |
| `fact` | The fact table at airline group x route x month and every projection of it | everything above |
| `panel` | The reconstruction panel at route x month | everything above |
| `estimation` | The article's panel, its specifications, the published values and the comparison with them; the same columns under other inference choices, with instruments that are only nearly excluded, with confidence sets for weak instruments and across every combination of the choices; a pilot with the controls entered through a learned function, which stopped at its first stage; the event study of low-cost entry on the reconstruction panel | everything above |
| `prediction` | The flight-level table, the leakage checks, the temporal folds, the models and their report | everything above |
| `theory` | The congestion model, its equilibria and figures, the bridge to the published signs; the game of chapter 9 with its checks; three extensions of that game, derived and checked the same way; five discussions of what that game leaves out, first written by language models and kept as checks; a simulation of carriers that learn at the airport stage, which is no check and was closed at its second pilot | everything above |
| `reporting` | The numbers manifest that the entry pages quote, the evidence exhibits drawn from the tables and reports, the command and figure of the event study, and the command and figures of the specification curve and of the weak-instrument sets | everything above |

`src/airline_delays/cli.py` sits on top and may import all of them. Nothing
imports it except the `python -m airline_delays` entry point.

`discussions/` is not a layer. It is a dated archive of sessions with language
models (ADR-0030), outside the package. Some of its scripts import `theory` to
compare a model's sheet with what a module proves, and nothing in the package
imports the archive.

One import points up, against the order of the table. `schema` imports `fact`,
inside a function, to take the fact table's column names from the code that
writes them. The registry and the table therefore cannot list different columns.
No cycle arises when the modules load, because `fact` and `staging` import the
writer of `schema` inside the functions that write. The exception is
named in `tests/test_layers.py`, and the test also fails when the exception
stops being needed.

## The data contracts

Every table under `data/analysis/` is declared column by column in
`src/airline_delays/schema/columns.py` and unique on its key (ADR-0016). That
module is where callers import the registry from; the entries themselves are
written in the private modules beside it, one per table family. The
layers under `data/raw/`, `data/staged/` and `data/derived/` are regenerated and
never committed, apart from the fetch manifest.

Names, order and types are exact. A stage writes a table of the registry through
`src/airline_delays/schema/writer.py` and in no other way. The writer puts the
columns in the registered order and the rows in the order of the primary key,
compares names and physical types with the registry, and refuses to write on a
difference, naming the column. The staged and flight-level tables have no
primary key, so the writer checks their columns and leaves the row order to the
stage. `tests/test_table_contract.py` holds every committed table to the same
registry. The city projections and the reconstruction panel store most counts as
32-bit floats, and the registry says so column by column.

A manifest written by the staging, fact or panel stage gives the sha256 of each
file the run read and wrote, and says whether the tree had uncommitted changes;
the fact and panel manifests give the row count of each file as well. The
committed manifests of the fact table and of the reconstruction panel predate
this and carry no hashes; `datapackage.json` has the hash of every committed
table. The manifest of the modelling table gives the sha256 of each year's file
and one digest of the whole table (ADR-0033).

| Stage | Reads | Writes |
|---|---|---|
| ingest | ANAC's server, `data/raw/manifest.json` | `data/raw/`; the manifest only for a file with no entry, or with `--update-manifest` |
| staging | `data/raw/`, `data/external/groups.csv` | `data/staged/`, one Parquet file per year, with a manifest |
| reference | `data/external/*.csv` | nothing: it validates, and fails on a row without a source or a repeated primary key |
| fact | `data/staged/`, `data/external/groups.csv` | `data/analysis/fact_group_route_month.parquet`, `data/analysis/city_month.parquet`, `data/analysis/airline_city_month.parquet`, `data/analysis/manifest.json`; the context tables of `data/derived/` |
| panel | the fact table, the context tables, `data/external/distances_km.csv` | `data/analysis/panel_route_month.parquet`, `data/analysis/panel_route_month.csv.gz`, `data/analysis/panel_manifest.json` |
| curation | the authors' base, on the owner's machine | `data/analysis/article_panel_route_month.parquet`, `data/analysis/article_panel_route_month.csv.gz`, `data/analysis/article_panel_manifest.json` |
| estimation | the article's estimation panel, `src/airline_delays/estimation/published.json` | `reports/replication/` |
| event study | the reconstruction panel, the fact table | `reports/extensions/` |
| prediction | `data/staged/`, the fact table, `data/external/` | `data/derived/ml/`, then `reports/prediction/` |
| theory | `src/airline_delays/estimation/published.json`, `reports/replication/results.json` | `reports/theory/` |
| schema | the registry and the tables of `data/analysis/` | `docs/dictionary.md`, `datapackage.json`, `.zenodo.json` |
| exhibits | the fact table, the article's estimation panel, `data/external/events.csv`, `reports/replication/`, `reports/prediction/` | `reports/exhibits/` |
| reporting | the manifests, the tables and the reports above | `reports/summary.json` |

Three rules hold across the table. A grain other than the fact table's is a
projection of it, never a second build (ADR-0004). The raw and staged layers are
scanned with DuckDB, one year at a time. A generated file is rebuilt by its
command and never edited.

## The decisions, with their status

`DECISIONS.md` holds the records; this index says which ones still stand. "In
force" means that no later record changes the decision.

| ADR | Subject | Status |
|---|---|---|
| 0000 | VRA licence and redistribution | in force |
| 0001 | Nodes: Viracopos inside São Paulo | in force |
| 0002 | Universe | in force |
| 0003 | Airline groups, mergers and classes | amended by 0011 |
| 0004 | Grain and storage format | in force |
| 0005 | Delay-cause code taxonomy | in force |
| 0006 | Name, owner and language | amended by 0021 and 0023; language clause superseded by 0024 |
| 0007 | Congestion | in force |
| 0008 | Outlier rule and sign of delays | amended by 0015 |
| 0009 | Evaluation design for delay prediction | in force; the name of the second horizon amended by 0026 |
| 0010 | Governance of divergences | in force |
| 0011 | Airline classes include `other` | in force; amends 0003 |
| 0012 | Missing actual times in the legacy files | in force for the panel; prediction half superseded by 0017 |
| 0013 | `fsc_*` columns use the article's carrier set | in force |
| 0014 | Analysis tables are tracked in git | in force |
| 0015 | Symmetric outlier rule and suspect actual times | in force; amends 0008 |
| 0016 | Key uniqueness is a tested invariant | in force |
| 0017 | Empty actual times mean "no alteration reported" | in force; supersedes the prediction half of 0012 |
| 0018 | Non-operating code-share legs | reserved, not written |
| 0019 | Theory layer | clause (2) amended by 0022, 0023 and 0024; context amended by 0028 |
| 0020 | The article's estimation panel is published | in force; strikes the evidence sentences of 0001, 0002, 0005, 0012, 0013 and 0017 |
| 0021 | One stage-ordered package, one narrative | clause (3) superseded by 0024 |
| 0022 | The study replaces the tutorial and the theory chapters | clause (4) superseded by 0023; language changed by 0024; layout of clause (1) amended by 0027 |
| 0023 | Markdown is the only format | in force; supersedes 0022 (4), amends 0006 and 0019 (2) |
| 0024 | English is the language of the repository | in force; supersedes the language clause of 0006 and 0021 (3) |
| 0025 | Retired material stays in the history | in force |
| 0026 | The second prediction horizon is named for what it knows | in force; amends the naming in 0009 |
| 0027 | A synthesis chapter, an inference appendix and an extensions area | in force; amends 0022 (1); item (2) amended by 0028; item (3) amended by 0029 |
| 0028 | The front page is led by the unification, Appendix E widens, the edition is tagged 2.0.0 | in force; amends 0027 (2) and the context of 0019, applies 0024 to the registry |
| 0029 | A statement first written by a language model enters as an extension with a check; the study gains Appendix G | in force; amends 0027 (3); items (1), (4) and (7) amended by 0030 |
| 0030 | The five discussions stand in Appendix G; their sessions are archived under `discussions/` | in force; amends 0029 (1), (4) and (7) |
| 0031 | The pilot on flexible controls stops at its first-stage gate and enters Appendix E as it stopped | in force |
| 0032 | The work on carriers that learn stops at the second pilot's gate; its record enters Appendix G as it stopped | in force |
| 0033 | Records that tie in a day's chain, and the digest of the modelling table | in force |
| 0034 | A record repeated in every field is kept once | in force |
