# Pilot protocol, stage 2: the discussions

Frozen before any agent of this stage ran. The commit that carries this file,
the session briefs, the task texts, the games and the scripts is the
registration. The results are written after, in a later commit.

- Date: 2026-12-22.
- Repository: `wbendinelli/airline-delays` at commit `70a7fa2`.
- Earlier stages: `PROTOCOL.md` and `RESULTS.md` (stages 0 and 1),
  `PROTOCOL-0b.md` and `RESULTS-0b.md` (stage 0b).

## 1. Why this stage, and what the earlier ones fixed for it

Two calibrations asked agents for results the repository already had. Twelve
sheets, fifty items, no wrong answer: both hit the ceiling, and by the rule
fixed in `PROTOCOL-0b.md` what is carried forward is one agent checked by
algebra, not a vote and not a referee over finished answers.

The same runs showed two things a vote does not measure. A sheet written on
another model attached a condition that the repository's own statement leaves
out (`X1-pinned`). And in stage 1 a change of model brought statements that
asking the same model again did not.

This stage puts both to use on questions that have no key: the five things
chapter 9 of the study says its game leaves out. The owner asked for all five
discussions to be held before anything is proposed to the repository.

## 2. The agenda

Section 9 of `docs/study/09-one-game-for-two-literatures.md` lists what the
game leaves out. Each session takes one item, quotes it, and adds the smallest
set of primitives that makes it bite. Switching the addition off returns the
game of chapter 9; `stage2/games.py` checks that for every session.

| Session | What the game leaves out | What the session adds | Domain references in `refs/corpus.md` |
|---|---|---|---|
| 1 | Airlines are alike | Unequal values at the airport; unequal passenger shares on the route, with delayed passengers redistributed in proportion to share | Salant, Switzer and Reynolds (1983); Brueckner (2002); Brueckner and Van Dender (2008) |
| 2 | The value of a passenger is fixed | The value of a retained passenger is the route's margin: any decreasing margin, differentiated quantities, differentiated prices | Singh and Vives (1984); Suzuki (2000); Mazzeo (2003); Greenfield (2014); Gil and Kim (2021) |
| 3 | The game has one airport | A route delayed at two airports: a small route, and a route that weighs on its airports; the convention of the larger concentration | Mayer and Sinai (2003); Brueckner (2005); Flores-Fillol (2010); Fageda et al. (2016); Calzada and Fageda (2023) |
| 4 | Effort is not observed and schedules are not chosen | A buffer in the published flight time, with and without credit for early arrival | Forbes et al. (2018); Brueckner et al. (2021, two papers); Eufrásio, Eller and Oliveira (2021) |
| 5 | There is no time | The one-period game repeated forever, with reversion to its Nash equilibrium | Evans et al. (1994); Prince et al. (2009); Ciliberto et al. (2014); Goolsbee and Syverson (2008) |

The references are the ones already in the corpus of stage 1: journals whose
best quartile in SJR 2024 is Q1. They are named to place each session, not to
claim that a statement is new to them.

**The owner's stop that was not taken.** The proposal reserved to the owner the
choice of the equilibrium concept and of the functional form of each extension.
For this stage the orchestrator fixed them, following the conventions of
chapter 9: one period and Nash wherever the question allows it, linear demand
and congestion, quadratic costs, and, in session 5, reversion to the one-period
Nash equilibrium with the most profitable common action that can be sustained.
Every brief states its concept and its primitives in full, so that the owner
can reject a session on that ground when he reads it. A choice of primitives
shapes what can be found: the sessions answer the questions as posed here.

## 3. One session

Three runs, in sequence, each a fresh agent with no memory of this
conversation and one input file.

| Run | Model | Input | Task |
|---|---|---|---|
| Opening | Claude Opus 5.6 | The game, the session, the task | Up to three statements |
| Review | Claude Sonnet 5.6 | The same, and the opening sheet, unchecked and unsigned | A verdict on each statement, up to two statements of its own, the next question |
| Closing | Claude Opus 5.6 | The same, the two sheets, and the verifier's report on both | The final sheet: up to four statements, what was withdrawn, what stayed open |

- The opening and the closing run on the same model, so that what the
  discussion adds cannot come from a stronger model. The review runs on another
  model because that is where variety came from in stages 0b and 1.
- The reviewer does not see the verifier's labels. Its verdicts are compared
  with them afterwards.
- No run votes. The state of a statement comes from the verifier.
- The roles kept from Gottweis et al. (2026) are generation, reflection and
  evolution, with the meta-review done by the orchestrator. Ranking is left to
  the owner. One round: the closing sheet is final.

**A statement** has a fixed form (`stage2/parts/task_proposer.md`): the
sentence, the object, the claim as an expression or a sign, the assumptions, at
most one added assumption, what the claim becomes when the session's addition
is switched off, and a neighbouring false statement with its own claim. The
last field is the repository's own rule: a check that cannot fail is not a
check.

**Rules of a run.** One tool call: reading its own input file. Any other call
is recorded in `stage2/audit.json` from the harness transcript and the sheet is
marked. A sheet that is not a JSON object is void. No run is repeated, except
one that ends without output through a failure of the harness; a repetition is
declared.

## 4. The verifier

The orchestrator (Claude Fable 5.2) writes one sympy test per statement, in
`stage2/verify_s<n>.py`, on top of `stage2/games.py`. The games are typed from
the profit functions of the briefs and were solved before any agent ran. The
orchestrator proposes no statement and writes no part of a sheet.

Each statement gets one label.

- **verified**: sympy derives the claim from the primitives and from the
  assumptions the statement declares, the statement's own false claim is
  rejected by the same test, and the stated switch-off is what sympy gets.
- **verified under a condition**: the claim holds only on a region the
  statement does not state. The condition and a point outside it are recorded.
  As written, the statement is too wide.
- **refuted**: sympy derives something else, or a numeric point inside the
  declared assumptions contradicts the claim.
- **not decided**: too loose to be written as a test, or it needs a primitive
  the brief does not have.

A statement about every number of carriers is tested for two to four carriers
unless the algebra closes for a symbolic number, and the report says which.

A verified statement gets a second label, against the repository.

- **new**: its claim depends on the primitive the session adds, and it is not
  the statement of one of the 74 checks of `theory/unified.py` and
  `theory/extensions.py`, nor T1 or T2 of stage 1.
- **corollary**: it follows from one of those by evaluating at a point,
  differentiating or renaming, with no use of the session's addition. Stage 1
  left this case undefined; here it does not count as new.
- **known**: it is one of them.

The orchestrator names the nearest existing check for each. Each new statement
is then read against `refs/corpus.md` at the level of title and abstract. That
reading is not a claim of novelty in the literature.

## 5. Measures and readings, fixed now

Per session and in total.

1. **Opening sheet (one agent, one pass, checked by algebra).** Statements;
   verified, verified under a condition, refuted, not decided; new.
2. **Final sheet (after the discussion).** The same counts, and the origin of
   each final statement.
3. **What the discussion added.** New verified statements in the final sheet
   that are not in the opening sheet; opening statements that algebra refuted
   or restricted and that the final sheet corrected, restricted or withdrew;
   statements that entered through the reviewer.
4. **The reviewer against algebra.** For each opening statement, the
   reviewer's verdict beside the verifier's label: agreements, misses (the
   reviewer passed what algebra refutes or restricts) and false alarms (the
   reviewer attacked what algebra verifies as written).

**Criterion**, carried from the proposal and made precise.

- (a) Across the five sessions, at least three final statements are verified
  and new.
- (b) The final sheets hold more verified new statements than the opening
  sheets. A gap of one is read as no evidence, as in stage 0b.
- (c) The owner judges at least one worth a page.

Readings.

- (a) fails: nothing is proposed to the study from this stage. The result is
  reported and the track stops.
- (a) holds and (b) fails: the statements stand as the work of one agent
  checked by algebra, and any text that reports them says that the discussion
  did not add to it.
- (a) and (b) hold: the statements are reported as the outcome of the
  discussions, with measure 3 beside them.
- (c) is the owner's, after reading `RESULTS-2.md`.

No reading of this stage is a statement about the article. Every statement is
about the game with the session's primitives.

## 6. The audit of wording

Stage 0b found one statement of the repository wider than its game. Two more
inputs look for others.

| Input | Statements | Primitives given | Runs |
|---|---|---|---|
| `inputs/audit_unified.md` | The 28 of `theory/unified.py` | The brief of stage 0 | Opus 5.6 and Sonnet 5.6 |
| `inputs/audit_extensions.md` | The 46 of `theory/extensions.py` | The briefs of stages 0 and 0b | Opus 5.6 and Sonnet 5.6 |

The statements are read from `verify()` by `stage2/dump_statements.py`. A
finding counts only if sympy confirms it: at the point the auditor gives,
inside what the module declares, the statement as written fails or a quantity
it relies on leaves its domain. `X1-pinned` is a known positive: whether each
auditor of the extensions returns it is reported. Statements whose primitives
are not in the input cannot be audited this way and are listed.

## 7. What this stage cannot show

- Every agent is a Claude model.
- The orchestrator chose the primitives of all five sessions and wrote the
  verifier. An error in a brief is an error in everything built on it.
- A symbolic test shows that a statement follows from its assumptions. It does
  not show that the assumptions fit an airport, that the equilibrium chosen is
  the one played, or anything about welfare that the brief does not define.
- "New" means new to the repository.
- One run per role and per session. No variance is estimated, and measure 3
  compares two sheets, not two distributions.
- The agents ran inside the Claude Code harness, with its system prompt.
- Brueckner (2005) was read in abstract only. Session 3 is not checked against
  its full text.

## 8. Replication

    # the games, and that each session returns chapter 9 when switched off
    uv run --project <repository> python stage2/games.py
    # the statements given to the auditors
    uv run --project <repository> python stage2/dump_statements.py
    # the inputs: opening and audit, then review, then closing
    python3 -I stage2/build_inputs.py opening
    python3 -I stage2/build_inputs.py review
    python3 -I stage2/build_inputs.py closing
    # the verifier, per session
    uv run --project <repository> python stage2/verify_s1.py

To generate new sheets: give an input file, unchanged, to a model with no
tools, and save its answer as `stage2/sheets/<name>.json`.

## 9. Budget and custody

Nineteen agent runs: fifteen for the five sessions and four for the audit.
With the twelve of the earlier stages, thirty-one. Nothing is pushed and
nothing goes to the main branch from this folder. A proposal to the repository
follows only after the owner has read the result.
