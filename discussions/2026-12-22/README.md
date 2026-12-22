# Archive of the sessions of 2026-12-22

**[Extension]** The record behind
[Appendix G of the study](../../docs/study/appendix-g-discussions-of-the-game.md).
The note [`docs/notes/discussions-2026-12-22.md`](../../docs/notes/discussions-2026-12-22.md)
tells it in prose. This folder is the material itself.

Every model ran against the repository at commit `70a7fa2`. The orchestrator
was Claude Fable 5.2: it wrote the briefs and one sympy test per statement, and
it proposed no statement. The texts below use the working names of the day:
"pilot" for the whole exercise, "seminar" for an arrangement of several models,
"stage 2" and S1 to S5 for the five discussions the appendix numbers D1 to D5.

## The four stages

| Stage | Protocol, fixed before the runs | Results | What was asked | Runs |
|---|---|---|---|---|
| 0 | `PROTOCOL.md` | `RESULTS.md` | 22 items whose answer the game of chapter 9 already states | 6 |
| 1 | `PROTOCOL.md`, section 4 | `RESULTS.md` | Up to three further results from each sheet of stage 0, each tested by algebra | the same 6 |
| 0b | `PROTOCOL-0b.md` | `RESULTS-0b.md` | 28 harder items on the three extensions of the game | 6 |
| 2 | `PROTOCOL-2.md` | `RESULTS-2.md` | Five discussions of what the game leaves out, and an audit of the wording of the two theory modules | 19 |

Stages 0 and 0b are calibrations: they ask for results the repository already
had, so that an answer can be marked right or wrong. What they fixed for stage 2
is in `PROTOCOL-2.md`, section 1.

## What each file is

| Path | What it is | Who wrote it |
|---|---|---|
| `PROTOCOL.md`, `PROTOCOL-0b.md`, `PROTOCOL-2.md` | The question, the arms, the labels, the criterion and the readings | The orchestrator, before the runs of that stage |
| `stage0/brief.md`, `stage0b/brief.md` | The one file each calibration run read | The orchestrator, before the runs |
| `stage2/parts/`, `stage2/sessions/` | The game, the task of each role and the brief of each discussion | The orchestrator, before the runs |
| `stage2/inputs/` | The file each run of stage 2 read, assembled from the parts | `stage2/build_inputs.py` |
| `stage0/raw/`, `stage0b/raw/`, `stage2/raw/` | The last message of each run, untouched | A model |
| `stage0/answers/`, `stage0b/answers/`, `stage2/sheets/` | The JSON object inside that message | A model; extracted by `collect.py` |
| `stage0/audit.json`, `stage0b/audit.json`, `stage2/audit.json` | The model the harness reports for each run, its tool calls, its times and its output tokens | `collect.py` |
| `stage0/score.py`, `stage0b/score.py` | The scorer of a calibration: the expected answers are computed from the theory modules, none is typed | The orchestrator |
| `stage0/results.json`, `stage0b/results.json` | Each sheet and each arm, item by item | The scorers |
| `stage1/checks.py`, `stage1/ledger.json` | One sympy test per statement of stage 1, and the label each got | The orchestrator; the script |
| `stage2/games.py` | The five games, written from primitives, each with the switch that returns the game of chapter 9 | The orchestrator, before the runs |
| `stage2/verifier.py`, `stage2/verify_s1.py` to `verify_s5.py` | One sympy test per statement of a discussion | The orchestrator, after the sheets |
| `stage2/ledger_s1.json` to `ledger_s5.json` | The label of every statement, with the false neighbour and whether the test rejected it | The verifier |
| `stage2/reports/` | The verifier's report a closing run read, and the report on the final sheet | The verifier |
| `stage2/audit_check.py`, `audit_findings.json`, `audit_after_fix.py`, `audit_after_fix.json` | Each finding of the audit of wording computed again by sympy, before and after the wording was corrected | The orchestrator; the scripts |
| `refs/` | The references: candidates resolved at Crossref (`refs.json`), the corpus used to say whether a statement was already known (`corpus.md`), and the index of the abstracts read | The scripts in that folder |
| `RESULTS.md`, `RESULTS-0b.md`, `RESULTS-2.md` | The tables, written by `make_results.py`, `make_results_0b.py` and `make_results_2.py`, and the reading of them | The scripts; the orchestrator |
| `reproduce.py` | Runs every step again and lists what moved | Added when the archive entered the repository |

## Run it again

```bash
uv run python discussions/2026-12-22/reproduce.py
```

Or `just discussions`. The script hashes the folder, runs each step as it ran on
the day, hashes again, and exits with 1 if a step stopped or a file moved. It
takes about a minute and a half. With `--frozen` it runs only the steps that
read this folder alone, in under half a minute.

Two kinds of step, and the difference matters. The verifier of the five
discussions, the inputs, the corpus and the tables read this folder and nothing
else: they will give the same files whatever the repository becomes. The two
scorers, the primitives, the ledger of stage 1 and the audit of wording import
`airline_delays.theory`, because their job is to compare a sheet with what a
module proves. They reproduce at the commit that brought this folder in. If a
module changes later and one of them moves, that is a fact about the module.

Four scripts are not run again. `collect.py`, in three copies, reads the harness
transcripts. `refs/verify_refs.py`, `refs/fetch_abstracts.py` and
`refs/fetch_abstracts_stage2.py` query Crossref and OpenAlex.
`refs/index_abstracts.py` reads the abstracts. `stage2/dump_statements.py`
writes the statements of the modules as they are worded today, and
`stage2/parts/statements_unified.md` and `statements_extensions.md` are those
statements as the models read them, before the wording was corrected.

## What is not here

- **The abstracts.** They are the publishers' texts. `refs/abstracts_index.json`
  and `refs/abstracts_stage2_index.json` keep every field of each record but the
  text: the DOI, the title, the year, the venue, whether an abstract was read
  and how many words it had. The fetch scripts write the full files again, and
  `.gitignore` keeps them out.
- **The harness transcripts and the ids of the runs.** `audit.json` keeps what
  was taken from each transcript. `runs.json` keeps the names of the runs.
- **A draft of the appendix.** The appendix itself replaced it.

## What was changed to publish

The folder was kept outside the repository while the sessions ran. Bringing it
in took these changes, and after them every step gives every stored file again.

1. `make_results_2.py` and `refs/build_corpus.py` read the index of the
   abstracts and not the abstracts. `refs/index_abstracts.py` is new.
2. `refs/build_corpus.py` reads `refs/bibliography_rows.json`: the rows it took
   from the study's bibliography as that page stood at commit `e8a13b3`. The
   page has grown since, and the corpus is the corpus of the day.
3. In the three `audit.json`, the id the harness gave each run is removed and
   the path of the file each run read is relative to this folder. The three
   `runs.json` keep the names without the ids.
4. The scripts are formatted and their imports sorted by the repository's
   linter. Three names no line used are gone or renamed (`stage2/verify_s2.py`,
   `stage2/verify_s5.py`, `stage0b/score.py`), one string gained parentheses
   (`make_results_2.py`), and the three `collect.py` say in their first lines
   that they cannot be run again.
5. Commands in the protocols and in the scripts' first lines name the
   repository as `--project <repository>`, because the folder was outside it.
   Inside it, `uv run python discussions/2026-12-22/<script>` is the same call.
6. In `refs/refs.json` the field with the short name of a candidate is `ref`.
   It was `key`, and the repository's secret scan reads a field of that name
   with a string in it as a credential. `refs/verify_refs.py`, which wrote the
   file, and `refs/build_corpus.py`, which reads it, follow.

## The order of the day

The folder was a local record with one commit per step. That record is not
published, so the order below is the first author's statement of it, not
something a reader can check here. Times are local, on 2026-12-22.

| Commit of the local record | Time | Message |
|---|---|---|
| `763d8a6` | 12:22 | protocol and kit frozen before any agent runs |
| `7ef1dba` | 12:29 | results: six runs, scores, ledger, and the two tooling fixes made after the freeze |
| `55c4c4f` | 12:30 | archive the agents' last messages as returned |
| `bb89c28` | 13:45 | stage 0b: protocol and kit frozen before any agent runs |
| `fe275f9` | 13:52 | stage 0b results: six runs, every sheet 28 of 28, and a scope condition two sheets added |
| `a23930e` | 15:34 | stage 2: protocol, session briefs, games and kit frozen before any agent runs |
| `360c0ac` | 16:21 | Stage 2: sheets, verifier, audit of wording and results |
| `2b1f9c4` | 18:42 | Stage 2: the audit after the correction, and a draft of the appendix |
| `b525178` | 18:44 | Stage 2: the count of abstracts is written from the file (13 with, 12 title only) |
| `7e6bfc7` | 18:57 | Stage 2: the correction of wording is merged (pull request 64, commit e8a13b3) |
| `b38fa72` | 18:57 | Stage 2: say only what is known about the approval |
| `da3c14b` | 19:55 | Stage 2: the appendix is merged (pull request 65, commit 225cd4d) |

The departures from each protocol are in section 4 of `RESULTS.md` and of
`RESULTS-0b.md`, and in section 6 of `RESULTS-2.md`.
