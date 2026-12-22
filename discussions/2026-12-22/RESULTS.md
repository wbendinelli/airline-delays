# Pilot results

Run on 2026-12-22, against the protocol frozen at commit `763d8a6` of this
folder. Read `PROTOCOL.md` first: every rule applied here was written there
before any agent ran, except where section 4 below says otherwise.

## 1. What came out

<!-- tables: written by make_results.py -->

### Runs

| Sheet | Model the harness reports | Tool calls | Rule kept | Seconds | Output tokens | Items right |
|---|---|---|---|---|---|---|
| `opus_1` | claude-opus-5-6 | 1 | yes | 35 | 4777 | 22 of 22 |
| `opus_2` | claude-opus-5-6 | 1 | yes | 35 | 4765 | 22 of 22 |
| `opus_3` | claude-opus-5-6 | 1 | yes | 36 | 4882 | 22 of 22 |
| `sonnet` | claude-sonnet-5-6 | 1 | yes | 29 | 5275 | 22 of 22 |
| `haiku` | claude-haiku-5-5 | 1 | yes | 58 | 14714 | 22 of 22 |
| `referee` | claude-opus-5-6 | 1 | yes | 38 | 5291 | 22 of 22 |

The referee saw the sheets as A, B, C = haiku, opus_1, sonnet (seed 20261222).

### Stage 0, by arm

| Arm | Items right |
|---|---|
| A single opus | 22 of 22 |
| B self consistency 3x opus | 22 of 22 |
| C seminar referee | 22 of 22 |
| D vote opus sonnet haiku | 22 of 22 |

### Stage 1, the ledger

| Id | Statement | Proposed by | Referee | Label | Control rejected | Nearest in the repository | New, loose | New, strict |
|---|---|---|---|---|---|---|---|---|
| T1 | Entry that lowers both concentrations from H_0 to H_1 changes delay by (H_0 - H_1)(delta M/((beta + theta)(1 + H_0)(1 + H_1)) - phi sigma omega/k): either sign | opus_1#1, opus_2#3, opus_3#1 | kept | verified | yes | S23-symmetry and S23-either-sign (the slope); H3a-moderation (a route not entered) | yes | yes |
| T2 | A marginal per-flight toll lowers delay by delta/((beta + theta)(1 + H_a)), through flights only, and by less at a more concentrated airport | opus_1#2, opus_2#1, sonnet#1 | kept | verified | yes | E1-toll (the level of the efficient toll); no check has the effect of a marginal toll | yes | yes |
| T3 | With two unequal carriers a wider gap raises HHI and leaves total flights, and congestion delay, unchanged | opus_1#3, opus_2#2, opus_3#3 | kept | verified | yes | X-unequal; items Q7_F_total and Q7_HHI | no | no |
| T4 | The efficient toll moves delay by delta M (1/(beta + 2 theta) - n/((n + 1)(beta + theta))): down above n* = 1 + beta/theta, up below it | opus_3#2 | not shown | verified | yes | E1-n-star and E1-toll-sign, multiplied by delta | yes | no |
| T5 | The efficient toll is M (theta - H_a (beta + theta))/(beta + 2 theta): it falls with H_a and is a subsidy above H_a = theta/(beta + theta) | sonnet#2, haiku#2, opus_1#2 (second sentence) | kept | verified | yes | E1-toll, E1-toll-sign, E1-toll-slope, E1-H-star; item Q5_toll with n = 1/H_a | no | no |
| T6 | In a common concentration delay is strictly convex, and its turning point is inside (0, 1) only if 1 < delta M k/((beta + theta) phi sigma omega) < 4 | sonnet#3 | kept | verified | yes | S23-either-sign, which says the change of sign can fall inside (0, 1) | yes | no |
| T7 | Equilibrium flights are below the efficient level when n < 1 + beta/theta and above it when n is higher | haiku#1 | kept | verified | yes | E1-n-star and E1-toll-sign | yes | no |
| T9 | Delay rises with route concentration at the rate phi sigma omega/k | haiku#3 | kept | verified | yes | H2-sign; item Q2_dd_dHr | no | no |

### Stage 1, by arm

| Arm | Runs | Proposals | Distinct | Verified | Refuted | New, loose | New, strict |
|---|---|---|---|---|---|---|---|
| S1 (one Opus sheet) | 1 | 3 | 3 | 3 | 0 | 2 | 2 |
| S3 (three Opus sheets) | 3 | 9 | 4 | 4 | 0 | 3 | 2 |
| M3 (Opus, Sonnet, Haiku) | 3 | 9 | 7 | 7 | 0 | 4 | 2 |
| R (M3 after the referee) | 4 | 9 | 7 | 7 | 0 | 4 | 2 |

<!-- tables: written by make_results.py -->

## 2. Reading

**Stage 0.** Every sheet reached 22 of 22, and so did every arm. The gate is
met. The ceiling rule applies: arm A reached 22, so stage 0 cannot separate the
arms. It says nothing on whether a seminar helps.

What it does show is narrower. Three models of different size, working by hand
from the primitives and without the repository, reached the 22 expressions the
repository's module computes. That is a second route to the same algebra.

**Stage 1.** Fifteen proposals, eight distinct statements. All eight follow from
the primitives, and each check rejected the false neighbour its own proposer
wrote. Nothing was refuted. The referee kept the seven statements it saw and
rejected none.

Three things can be read off the arms.

- Asking the same model three times gave nine proposals and four distinct
  statements: the same three themes each time. Three different models gave nine
  proposals and seven distinct statements. Variety came from changing the
  model, not from asking again.
- The statements the smaller models added restate what the repository already
  checks.
- On the strict reading two statements are new to the repository, T1 and T2,
  and the single Opus sheet already had both.

The referee and the verifier were never tested. No statement was false, so
there was nothing for either to catch. The pilot cannot say what they are worth.

## 3. The criterion

| Condition | Strict reading | Loose reading |
|---|---|---|
| 1. Arm R has at least three verified statements new to the repository | Not met | Met |
| 2. Arm R has more of them than arm S1 | Not met | Met |
| 3. The owner judges at least one worth a page | Open: his to say | Open: his to say |

The numbers behind each cell are in the last table of section 1.

The frozen rule did not say what to do with a corollary, and three statements
(T4, T6, T7) are corollaries: the sign of a toll read as a sign of a gap, a
threshold solved for its interval, a statement multiplied by a constant of the
game. The loose reading counts them as new. The strict one does not, and it is
the one to hold: a count that grows with restatements measures nothing.

On the strict reading the pilot does not support an appendix on the game as it
stands, and it shows no gain of the seminar over one agent.

## 4. Departures from the protocol

1. **The question.** The proposal of the same day set the pilot on the question
   of the two endpoints. The pilot ran on the game as chapter 9 states it. A
   game with two airports needs an equilibrium concept and functional forms
   fixed by the owner first, and the paper closest to it, Brueckner (2005),
   could not be read in full.
2. **Two fixes to the tooling after the freeze.** The harness returns an
   agent's final message through a call of its own, which the collector first
   counted as a tool call of the agent; and the system's Python is 3.9, which
   does not take `zip(strict=True)`. Neither changes a rule or a sheet. The
   diff is in the second commit.
3. **"New to the repository".** Recorded in two readings, as section 3 says.
   The strict reading was written after the statements were seen. It can only
   lower the count.
4. **Merging.** Haiku's second statement (the toll is a charge above
   1 + beta/theta) is counted inside T5, as the referee merged it.

## 5. What the pilot is good for

- The chain works end to end: a frozen brief, blind sheets, a referee, a
  deterministic scorer, a check with a control for every statement, an audit of
  tool calls read from the transcripts. Six runs, each under about a minute.
- It locates the limit. With its primitives closed, the game of chapter 9
  leaves little to find by this route: two short corollaries, both within reach
  of one run.
- It shows what a next test needs in order to mean something: items a single
  sheet gets wrong, and a question that adds primitives.

## 6. If there is a next test

1. A harder calibration, on the 46 checks of the extensions, whose answers are
   thresholds and not one-line expressions. Whether a single sheet fails there
   is what the test would measure. No decision of the owner is needed for it.
2. A question with new primitives, the equilibrium concept fixed by the owner
   before any derivation: the two endpoints, once Brueckner (2005) is read in
   full, or repeated interaction among carriers that meet on many routes.
