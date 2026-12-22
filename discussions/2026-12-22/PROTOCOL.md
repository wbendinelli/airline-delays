# Pilot protocol: a seminar of agents on the game

Frozen before any agent ran. The commit that carries this file and the kit is
the registration: everything below was fixed first, and the results were
written after, in a later commit.

- Date: 2026-12-22.
- Repository: `wbendinelli/airline-delays` at commit `70a7fa2` (two commits after `v2.0.0`).
- Game: the one of chapter 9 of the study, `src/airline_delays/theory/unified.py`.
  The equilibrium concept is inherited from it (Nash in flights at the airport,
  Nash in effort on the route, both symmetric) and is not open to the agents.

## 1. The question

Two questions, in this order.

1. **Calibration.** Given only the primitives of the game, do agents reach the
   results the game already states? And does an arrangement of several agents
   reach more of them than one agent does?
2. **Extension.** Asked for further results, do agents state things that hold
   in the game and that the repository does not already check?

The pilot answers both with a checker that is not a language model. Agents
generate. Algebra decides.

## 2. Where the design comes from

| Element of the pilot | Source | Status of the source |
|---|---|---|
| Several agents generate, one reflects, a tournament of ideas | Gottweis et al. (2026), *Nature*, doi `10.1038/s41586-026-10644-y` | Journal article; general-purpose system, validated in biomedicine |
| A team of agents with a critic and a human who decides | Swanson et al. (2025), *Nature*, doi `10.1038/s41586-025-09442-9` | Journal article |
| A language model proposes and a deterministic engine decides | Trinh et al. (2024), *Nature*, doi `10.1038/s41586-023-06747-5`; Romera-Paredes et al. (2024), *Nature*, doi `10.1038/s41586-023-06924-6` | Journal articles |
| Hypotheses from a machine, tested by the researcher | Ludwig and Mullainathan (2024), *Quarterly Journal of Economics*, doi `10.1093/qje/qjad055` | Journal article |
| Compare a debate with one agent and with the same budget on one model | Smit et al. (2024) and Du et al. (2024), ICML, PMLR 235; Zhang et al. (2025), arXiv `2502.08788` | Conference papers and a preprint: design input, not authority |
| Adversarial pair with external verification in economic theory | Koren (2026), arXiv `2606.22337`; Zhu, Wang and Zhang (2026), arXiv `2607.21268` | Preprints: design input, not authority |

None of these sources is about transport or aviation. The domain literature is
in `refs/corpus.md`: 76 references in journals whose best quartile in SJR 2024
is Q1, built by `refs/build_corpus.py`.

The pilot keeps three of the six roles of Gottweis et al. (generation,
reflection, ranking by a referee). It leaves out evolution, proximity and
meta-review: one round, no iteration.

## 3. Stage 0: calibration against known answers

**Material.** `stage0/brief.md`: the primitives of the game and 22 items. The
expected answer of every item is the return value of a function of
`airline_delays.theory.unified`; none is typed (`stage0/score.py`, function
`truth`). The scorer accepts an answer if it is algebraically equal to the
expected one. Its own two controls: it accepts the 22 expected answers and
rejects 22 planted wrong ones (`score.py --selftest`).

**Runs.** Six, each a fresh agent with no memory of this session.

| Name | Model | Input | Role |
|---|---|---|---|
| `opus_1`, `opus_2`, `opus_3` | Claude Opus 5.6 | `brief.md` | Proposer |
| `sonnet` | Claude Sonnet 5.6 | `brief.md` | Proposer |
| `haiku` | Claude Haiku 5.5 | `brief.md` | Proposer |
| `referee` | Claude Opus 5.6 | `referee_input.md`: the brief and the sheets of `opus_1`, `sonnet`, `haiku`, labelled A, B, C in an order drawn with seed 20261222 | Referee, blind to which model wrote which sheet |

The proposers do not see each other. The referee has no expected answers. The
referee runs on the same model as the single agent, so that a gain of the
seminar cannot come from a stronger model.

**Arms.**

| Arm | What it is | Runs it costs |
|---|---|---|
| A | The sheet of `opus_1` | 1 |
| B | Per item, the answer most of `opus_1`, `opus_2`, `opus_3` agree on | 3 |
| C | The referee's sheet | 4 |
| D | Per item, the answer most of `opus_1`, `sonnet`, `haiku` agree on | 3 |

**Readings, fixed now.**

- Gate: arm C reaches at least 20 of 22. Below that, stage 1 is reported but
  its statements are not proposed for the study.
- C against A: does the seminar reach more than one agent?
- C against B: does it reach more than the same model asked three times? This
  is the comparison the literature on debate asks for.
- C against D: does a referee add to a vote?
- Ceiling: if arm A reaches 22, stage 0 cannot separate the arms, and the
  report says so in those words.

**Rules of a run.** An agent may make one tool call: reading its own input
file. Any other call (another file, code, a search, the web) is recorded in
`stage0/audit.json` from the harness transcript and the sheet is marked as
having broken the rule. A sheet that is not a JSON object scores zero. No run
is repeated, except one that ends without output through a failure of the
harness; a repetition is declared.

## 4. Stage 1: further results

Each sheet may state up to three further results, each with the claim, its
assumptions and a neighbouring false statement. If a sheet gives more, the
first three count.

**Arms.**

| Arm | Statements | Runs |
|---|---|---|
| S1 | Those of `opus_1` | 1 |
| S3 | Those of `opus_1`, `opus_2`, `opus_3`, duplicates merged | 3 |
| M3 | Those of `opus_1`, `sonnet`, `haiku`, duplicates merged | 3 |
| R | Those of M3 the referee derived again and stands by | 4 |

**The verifier.** The orchestrator (Claude Fable 5.2) writes one sympy check
per statement in `stage1/checks.py`, starting from the profit and welfare
functions of the brief, never from a typed first-order condition. It answers no
item and proposes no statement. Each statement gets one label:

- **verified**: sympy derives the claim from the primitives and the assumptions
  the statement itself declares, and the same test rejects the statement's own
  neighbouring false statement. A check that cannot fail is not a check.
- **refuted**: sympy derives the opposite, or a numeric point inside the
  declared assumptions contradicts the claim.
- **not decided**: the statement is too loose to be written as a test, or needs
  a primitive the brief does not have. It does not count as verified.

A verified statement is **new to the repository** if it is not one of the 22
items and not the statement of one of the 74 existing checks (28 in
`theory/unified.py`, 46 in `theory/extensions.py`). The orchestrator names, for
each statement, the nearest existing check. A statement is then read against
`refs/corpus.md` and labelled *in the corpus* (with the reference) or *not
found in the corpus at the level of title and abstract*. That label is not a
claim of novelty in the literature: nobody read the 76 papers in full for it.

**Measures per arm.** Statements proposed, verified, refuted, not decided, new
to the repository; share verified; runs spent.

## 5. Criterion

Carried from the proposal, made precise. The pilot supports going on only if
all three hold.

1. Arm R has at least three verified statements that are new to the repository.
2. Arm R has more of them than arm S1.
3. The owner of the repository judges at least one of them worth a page.

Reported beside it, and not part of the criterion: R against S3, the same
comparison as C against B in stage 0.

## 6. What the pilot cannot show

- Every agent is a Claude model. Agreement among them is not independent
  evidence.
- One game, and 22 items written by the same hand that built it.
- A symbolic check shows that a statement follows from the assumptions. It says
  nothing about whether the assumptions fit an airport, about which equilibrium
  is played, or about welfare.
- "New to the repository" is not "new to the literature".
- Generation cannot be reproduced bit by bit. Verification can: the sheets are
  archived and the scorer and the checks are deterministic.
- The agents ran inside the Claude Code harness, with its system prompt. A
  replication through a bare API call differs in that.
- One run per configuration. No variance is estimated.

## 7. Replication

    # the corpus
    python3 -I refs/build_corpus.py <repository>/docs/study/bibliography.md
    # the scorer's own controls, then the scores of the archived sheets
    uv run --project <repository> python stage0/score.py --selftest
    uv run --project <repository> python stage0/score.py
    # the checks of stage 1
    uv run --project <repository> python stage1/checks.py

To generate new sheets: give `stage0/brief.md`, unchanged, to a model with no
tools; save its answer as `stage0/answers/<name>.json`; build the referee's
input with `stage0/make_referee_input.py`.

## 8. Budget and custody

Six agent runs, against a ceiling of nine set in the proposal. Nothing is
pushed. Nothing goes to the main branch. The pilot stays in this folder until
the owner has read the result.
