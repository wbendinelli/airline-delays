# Five discussions of the game: the protocol and the record

Research note. **[Extension]** It records the sessions of 2026-12-22 behind
[Appendix G of the study](../study/appendix-g-discussions-of-the-game.md): the
protocol as it was fixed before any model ran, every statement the models
wrote with the label algebra gave it, what departed from the protocol, and
which statement became which check of
`src/airline_delays/theory/discussions.py`. The texts given to the models are
reproduced in full at the end.

Nothing here is a statement about Bendinelli, Bettini & Oliveira (2016,
*Transportation Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001).
Every statement is about the game of
[chapter 9](../study/09-one-game-for-two-literatures.md) with the primitives a
session adds. A claim listed in sections 4 and 5 is a model's claim, kept as a
record with the label its session gave it. The repository states only what the
twenty checks of section 6 prove.

## 1. What ran

Nineteen runs, on 2026-12-22, against the repository at commit `70a7fa2`.
Five sessions took one item each of what section 9 of chapter 9 says the game
leaves out. A session has three runs: an opening, a review and a closing. Four
more runs read the 74 statements of the two theory modules for wording
(section 7).

Three models took part, each in one role.

| Role | Model | What it did |
|---|---|---|
| Opening and closing | Claude Opus 5.6 | Wrote the statements |
| Review | Claude Sonnet 5.6 | Gave a verdict on each opening statement and added its own |
| Orchestrator | Claude Fable 5.2 | Wrote the briefs and one sympy test for each statement; proposed no statement |

Every run was a fresh agent with one input file and no memory of the others.
The rule was one tool call, the reading of that file.

| Run | Model the harness reports | Tool calls | Rule kept | Sheet is a JSON object | Seconds | Output tokens |
|---|---|---|---|---|---|---|
| S1, opening | claude-opus-5-6 | 1 | yes | yes | 39 | 4846 |
| S1, review | claude-sonnet-5-6 | 1 | yes | yes | 49 | 7694 |
| S1, closing | claude-opus-5-6 | 1 | yes | yes | 62 | 7881 |
| S2, opening | claude-opus-5-6 | 1 | yes | yes | 37 | 4815 |
| S2, review | claude-sonnet-5-6 | 1 | yes | yes | 37 | 6099 |
| S2, closing | claude-opus-5-6 | 1 | yes | yes | 68 | 8794 |
| S3, opening | claude-opus-5-6 | 1 | yes | yes | 44 | 5620 |
| S3, review | claude-sonnet-5-6 | 1 | yes | yes | 52 | 8195 |
| S3, closing | claude-opus-5-6 | 1 | yes | yes | 69 | 9264 |
| S4, opening | claude-opus-5-6 | 1 | yes | yes | 39 | 4974 |
| S4, review | claude-sonnet-5-6 | 1 | yes | yes | 60 | 9228 |
| S4, closing | claude-opus-5-6 | 1 | yes | yes | 65 | 8313 |
| S5, opening | claude-opus-5-6 | 1 | yes | yes | 59 | 7646 |
| S5, review | claude-sonnet-5-6 | 1 | yes | yes | 70 | 11005 |
| S5, closing | claude-opus-5-6 | 1 | yes | yes | 97 | 12402 |
| Audit of chapter 9's game, Opus 5.6 | claude-opus-5-6 | 1 | yes | yes | 36 | 4421 |
| Audit of chapter 9's game, Sonnet 5.6 | claude-sonnet-5-6 | 1 | yes | yes | 52 | 8233 |
| Audit of the extensions, Opus 5.6 | claude-opus-5-6 | 1 | yes | yes | 130 | 16294 |
| Audit of the extensions, Sonnet 5.6 | claude-sonnet-5-6 | 1 | yes | yes | 172 | 27376 |

19 of the 19 runs kept the rule of one tool call.

## 2. The protocol

The protocol was committed with the briefs, the task texts and the games
before any model ran. The results were written in a later commit. This
section restates it. Two earlier calibrations had asked models for results the
repository already had, and every sheet was right. What they carried forward
was one model checked by algebra, and no vote. The review runs on another
model because that is where variety had come from.

### The agenda

Each session quotes one item of chapter 9, section 9, and adds the smallest
set of primitives that makes it bite. Switching the addition off returns the
game of chapter 9, and a script checked that for every session before the
first run.

| Session | What the game leaves out | What the session adds |
|---|---|---|
| S1 | Airlines are alike | Unequal values at the airport; unequal passenger shares on the route, with delayed passengers redistributed in proportion to share |
| S2 | The value of a passenger is fixed | The value of a retained passenger is the route's margin: any decreasing margin, differentiated quantities, differentiated prices |
| S3 | The game has one airport | A route delayed at two airports: a small route, and a route that weighs on its airports; the convention of the larger concentration |
| S4 | Effort is not observed and schedules are not chosen | A buffer in the published flight time, with and without credit for an early arrival |
| S5 | There is no time | The one-period game repeated for ever, with a return to its one-period equilibrium |

### One session

| Run | Model | Input | Task |
|---|---|---|---|
| Opening | Claude Opus 5.6 | The game, the session, the task | Up to three statements |
| Review | Claude Sonnet 5.6 | The same, and the opening sheet, unchecked and unsigned | A verdict on each statement, up to two statements of its own, the next question |
| Closing | Claude Opus 5.6 | The same, the two sheets, and the report of the algebra on both | The final sheet: up to four statements, what was withdrawn, what stayed open |

- The opening and the closing run on the same model, so that what the
  discussion adds cannot come from a stronger model.
- The reviewer does not see the labels of the algebra. Its verdicts are
  compared with them afterwards.
- No run votes. The state of a statement comes from the algebra.
- One round: the closing sheet is final.

The roles kept from Gottweis et al. (2026) are generation, reflection and
evolution. The orchestrator does the meta-review. Ranking is left to the first
author of the article.

### The form of a statement

A statement has a sentence, the object it is about, the claim as an expression
or a sign, the assumptions, at most one added assumption, what the claim
becomes when the session's addition is switched off, and a neighbouring false
statement with its own claim. The last field is the repository's rule: a
check that cannot fail is not a check.

### The rules of a run

One tool call, the reading of its own input file. Any other call is recorded
from the transcript of the harness and the sheet is marked. A sheet that is
not a JSON object is void. No run is repeated, except one that ends without
output through a failure of the harness, and a repetition is declared.

### What algebra decides

The orchestrator writes one sympy test for each statement, on top of the games
typed from the profit functions of the briefs. Each statement gets one label.

- `verified`: sympy derives the claim from the primitives and from the
  assumptions the statement declares, the same test rejects the statement's
  own false claim, and the switched-off case is what sympy gets.
- `verified under a condition`: the claim holds only on a region the statement
  does not state. The condition and a point outside it are recorded.
- `refuted`: sympy derives something else, or a numeric point inside the
  declared assumptions contradicts the claim.
- `not decided`: too loose to be written as a test, or it needs a primitive
  the brief does not have.

A statement about every number of airlines is tested for two to four airlines
unless the algebra closes for a symbolic number, and the record says which.
These labels are about a model's sentence in a game. None is about the
article.

### Against the repository

A verified statement gets a second label.

- `new`: its claim depends on the primitive the session adds, and it is not
  the statement of one of the 74 checks of the two theory modules, nor one of
  two statements of an earlier calibration that are not in the repository.
- `corollary`: it follows from one of those by evaluating at a point,
  differentiating or renaming, with no use of the session's addition.
- `known`: it is one of them.

The orchestrator names the nearest existing check for each. "New" means new to
this repository and nothing more.

### Measures and criterion

Four measures, for each session and in total.

1. The opening sheet: statements, labels, how many are new.
2. The final sheet: the same counts, and the origin of each statement.
3. What the discussion added: new verified statements of the final sheet that
   are not in the opening sheet, opening statements that the final sheet
   corrected, and statements that entered through the reviewer.
4. The reviewer against algebra: agreements, misses and false alarms.

The criterion had three parts.

- (a) Across the five sessions, at least three final statements are verified
  and new.
- (b) The final sheets hold more verified new statements than the opening
  sheets. A gap of one reads as no evidence.
- (c) The first author judges at least one worth a page.

If (a) did not hold, nothing would be proposed to the study. If (a) held and
(b) did not, the statements would stand as the work of one model checked by
algebra. If both held, they would be reported as the outcome of the
discussions, with measure 3 beside them.

### The audit of wording

Two more inputs gave the 28 statements of chapter 9's module and the 46 of its
three extensions to two models each. The task was to find a point, inside what
a statement and its primitives declare, at which the statement as written
fails. A finding counts only if sympy reproduces it at that point.

### Limits known in advance

- Every model is a Claude model.
- The orchestrator chose the primitives of all five sessions and wrote the
  tests. An error in a brief is an error in everything built on it.
- A symbolic test shows that a statement follows from its assumptions. It does
  not show that the assumptions fit an airport, that the equilibrium chosen is
  the one played, or anything about welfare.
- "New" means new to the repository.
- One run for each role and session. No variance is estimated.
- The agents ran inside the Claude Code harness, with its system prompt.
- Brueckner (2005) was not read in full, so session 3 is not checked against
  its text. The protocol says that it was read in abstract. The public record
  read for section 10 holds no abstract of it, and there it counts as read by
  title.

### A choice that was the author's

The proposal that preceded the sessions reserved to the first author the
choice of the equilibrium concept and of the functional form of each addition.
For these sessions the orchestrator fixed them, following chapter 9: one
period and Nash where the question allows it, linear demand and congestion,
quadratic costs, and, in session 5, a return to the one-period equilibrium
with the most profitable common action that can be held. Every brief states
its concept and its primitives in full. A choice of primitives shapes what can
be found: the sessions answer the questions as posed here.

## 3. The results

Every number of the tables in this note was written by a script from the
transcripts of the harness, the sheets and the records of the tests. None is
typed.

| Sheet | Statements | Verified | Under a condition | Refuted | Not decided | Own false claim rejected | Switch-off confirmed | New | Corollary | Known |
|---|---|---|---|---|---|---|---|---|---|---|
| S1, opening | 3 | 3 | 0 | 0 | 0 | 3 of 3 | 3 of 3 | 3 | 0 | 0 |
| S1, review | 2 | 2 | 0 | 0 | 0 | 2 of 2 | 2 of 2 | 2 | 0 | 0 |
| S1, final | 4 | 4 | 0 | 0 | 0 | 4 of 4 | 4 of 4 | 4 | 0 | 0 |
| S2, opening | 3 | 3 | 0 | 0 | 0 | 3 of 3 | 3 of 3 | 3 | 0 | 0 |
| S2, review | 2 | 2 | 0 | 0 | 0 | 2 of 2 | 2 of 2 | 1 | 1 | 0 |
| S2, final | 4 | 4 | 0 | 0 | 0 | 4 of 4 | 4 of 4 | 4 | 0 | 0 |
| S3, opening | 3 | 3 | 0 | 0 | 0 | 3 of 3 | 3 of 3 | 2 | 1 | 0 |
| S3, review | 2 | 2 | 0 | 0 | 0 | 2 of 2 | 2 of 2 | 2 | 0 | 0 |
| S3, final | 4 | 4 | 0 | 0 | 0 | 4 of 4 | 4 of 4 | 3 | 1 | 0 |
| S4, opening | 3 | 3 | 0 | 0 | 0 | 3 of 3 | 3 of 3 | 3 | 0 | 0 |
| S4, review | 2 | 2 | 0 | 0 | 0 | 2 of 2 | 2 of 2 | 2 | 0 | 0 |
| S4, final | 4 | 4 | 0 | 0 | 0 | 4 of 4 | 4 of 4 | 4 | 0 | 0 |
| S5, opening | 3 | 3 | 0 | 0 | 0 | 3 of 3 | 3 of 3 | 3 | 0 | 0 |
| S5, review | 2 | 2 | 0 | 0 | 0 | 2 of 2 | 2 of 2 | 2 | 0 | 0 |
| S5, final | 4 | 4 | 0 | 0 | 0 | 4 of 4 | 4 of 4 | 4 | 0 | 0 |
| **All five, opening** | 15 | 15 | 0 | 0 | 0 | 15 of 15 | 15 of 15 | 14 | 1 | 0 |
| **All five, review** | 10 | 10 | 0 | 0 | 0 | 10 of 10 | 10 of 10 | 9 | 1 | 0 |
| **All five, final** | 20 | 20 | 0 | 0 | 0 | 20 of 20 | 20 of 20 | 19 | 1 | 0 |

Every one of the 45 statements passed its test, rejected its own false claim
and returned chapter 9 when switched off.

| What | Count | Which |
|---|---|---|
| Final statements verified and new | 19 | S1 F1, S1 F2, S1 F3, S1 F4, S2 F1, S2 F2, S2 F3, S2 F4, S3 F1, S3 F2, S3 F4, S4 F1, S4 F2, S4 F3, S4 F4, S5 F1, S5 F2, S5 F3, S5 F4 |
| Of them, marked `new` by the closing run | 5 | S1 F4, S2 F4, S3 F4, S4 F4, S5 F3 |
| Of them, drawing on a statement of the reviewer | 8 | S1 F1, S1 F2, S2 F1, S2 F2, S3 F2, S4 F2, S4 F3, S5 F2 |
| Of them, beyond the claims of the opening sheet (orchestrator's reading, added after the freeze) | 11 | S1 F2, S1 F3, S1 F4, S2 F2, S2 F4, S3 F2, S3 F4, S4 F4, S5 F2, S5 F3, S5 F4 |
| Of them, restating a claim of the opening sheet | 8 | S1 F1, S2 F1, S2 F3, S3 F1, S4 F1, S4 F2, S4 F3, S5 F1 |
| Opening statements that algebra refuted or restricted | 0 | none |
| Statements of the reviewer: all, verified, new | 10, 10, 9 | S1 C1, S1 C2, S2 C2, S3 C1, S3 C2, S4 C1, S4 C2, S5 C1, S5 C2 |
| Statements of the reviewer that a final statement draws on | 9 | S1 C1, S1 C2, S2 C1, S2 C2, S3 C1, S3 C2, S4 C1, S4 C2, S5 C2 |
| Statements the closing run withdrew | 4 | S5 P2, S5 P3, S5 C1, S5 C2 |

| Session | Verdicts | `holds` | `holds only if` | `fails` | Agreements | Misses | False alarms |
|---|---|---|---|---|---|---|---|
| S1 | 3 | 3 | 0 | 0 | 3 | 0 | 0 |
| S2 | 3 | 3 | 0 | 0 | 3 | 0 | 0 |
| S3 | 3 | 3 | 0 | 0 | 3 | 0 | 0 |
| S4 | 3 | 3 | 0 | 0 | 3 | 0 | 0 |
| S5 | 3 | 3 | 0 | 0 | 3 | 0 | 0 |
| **All five** | 15 | 15 | 0 | 0 | 15 | 0 | 0 |

| Reading | Value |
|---|---|
| (a) Final statements verified and new, at least three | 19 |
| (b) Verified and new: opening sheets, final sheets, gap | 14, 19, 5 |
| The same as a share of the places a sheet has | 14 of 15 (93%), 19 of 20 (95%) |
| Final statements verified and new that go beyond the opening sheet | 11 |
| Final statements whose added assumption is wider than the form allows | 1: S4 F4 |
| (a) and the gap of (b) without them | 18, 4 |

**(a) holds.** Nineteen final statements are verified and new to the
repository. The criterion asked for three.

**(b) holds as written, and says little.** The gap is the size of the form.
An opening sheet has three places and a final sheet four: five sessions, five
more places. With every statement verified, (b) could have failed only if a
closing run had written something algebra rejects. That is a fault of the
criterion as the orchestrator fixed it.

**(c).** On 2026-12-22 the first author asked for the statements of sessions
1, 4 and 5 to be written as checks and for the appendix to be opened. Later
the same day he asked for all of the work to be in the repository. The
statements of sessions 2 and 3 were then written as checks too, and the
sessions were archived whole (`DECISIONS.md`, ADR-0030).

**What measure 3 shows.** Eleven of the nineteen go beyond the claims of the
opening sheet, and eight restate a claim the first run had made. This split
is the orchestrator's reading, made after the protocol was fixed. Five were
marked new by the closing run, and four of those take up the question the
reviewer left at the end of its sheet.

**What was not shown.** Algebra rejected or restricted none of the fifteen
opening statements, and the reviewer said `holds` fifteen times. The review
was not seen catching an error. No run asked one model alone for a second
pass with a fourth place, so the eleven cannot be credited to the discussion
as against a second pass.

## 4. Every statement

One line for each of the 45 statements. "Origin" and "Beyond the opening
sheet" apply to final statements. The nearest check is the orchestrator's
reading.

| Statement | Sheet | Origin | Label | Against the repository | Nearest check | Beyond the opening sheet | Tested for |
|---|---|---|---|---|---|---|---|
| S1 P1 | opening | -- | verified | new | `X-unequal`, `H1-traffic` | -- | two to four carriers |
| S1 P2 | opening | -- | verified | new | `H2-effort` | -- | two to four carriers |
| S1 P3 | opening | -- | verified | new | `X-unequal`, `H2-sign` | -- | two carriers |
| S1 C1 | review | -- | verified | new | `H2-effort` | -- | two to four carriers |
| S1 C2 | review | -- | verified | new | `H2-sign` | -- | three carriers |
| S1 F1 | final | combined: P1, C1 | verified | new | `X-unequal`, `H1-traffic`, `H2-effort` | no | two to four carriers |
| S1 F2 | final | combined: P2, C2 | verified | new | `H2-effort`, `H2-sign` | yes | two to four carriers |
| S1 F3 | final | generalised: P3 | verified | new | `X-unequal`, `H2-sign`, `S23-either-sign` | yes | two to four carriers |
| S1 F4 | final | new: P3 | verified | new | `X-unequal` | yes | two carriers |
| S2 P1 | opening | -- | verified | new | `V-erosion` | -- | symbolic number of carriers |
| S2 P2 | opening | -- | verified | new | `V-erosion` | -- | symbolic number of carriers |
| S2 P3 | opening | -- | verified | new | `V-erosion` | -- | symbolic number of carriers |
| S2 C1 | review | -- | verified | corollary | `H2-effort`, `H2-monopoly` | -- | symbolic number of carriers |
| S2 C2 | review | -- | verified | new | `V-erosion` | -- | symbolic number of carriers |
| S2 F1 | final | combined: P1, C1 | verified | new | `V-erosion`, `H2-monopoly` | no | symbolic number of carriers |
| S2 F2 | final | combined: P2, P3, C2 | verified | new | `V-erosion` | yes | symbolic number of carriers |
| S2 F3 | final | generalised: P2, P3 | verified | new | `V-erosion` | no | symbolic root; signs at whole numbers of carriers |
| S2 F4 | final | new | verified | new | `V-erosion` | yes | symbolic number of carriers |
| S3 P1 | opening | -- | verified | new | `H1-traffic`, `E2-congestion` | -- | symbolic |
| S3 P2 | opening | -- | verified | new | `H1-share` | -- | symbolic number of carriers |
| S3 P3 | opening | -- | verified | corollary | `S5-short`, `S5-one-reversal` | -- | symbolic |
| S3 C1 | review | -- | verified | new | `H1-share` | -- | symbolic number of carriers |
| S3 C2 | review | -- | verified | new | `H1-sign` | -- | symbolic number of carriers |
| S3 F1 | final | kept: P1 | verified | new | `H1-traffic`, `E2-congestion` | no | symbolic |
| S3 F2 | final | combined: P2, C1, C2 | verified | new | `H1-share`, `H1-sign` | yes | symbolic number of carriers; the root at random points |
| S3 F3 | final | restricted: P3 | verified | corollary | `S5-short`, `S5-one-reversal` | no | symbolic |
| S3 F4 | final | new | verified | new | `H1-share`, `H1-sign` | yes | symbolic number of carriers |
| S4 P1 | opening | -- | verified | new | `H2-sign` | -- | symbolic |
| S4 P2 | opening | -- | verified | new | `H1-sign` | -- | symbolic |
| S4 P3 | opening | -- | verified | new | `H2-sign` | -- | symbolic |
| S4 C1 | review | -- | verified | new | `H1-sign` | -- | symbolic |
| S4 C2 | review | -- | verified | new | `H2-sign` | -- | symbolic |
| S4 F1 | final | kept: P1 | verified | new | `H2-sign` | no | symbolic |
| S4 F2 | final | combined: P2, C1 | verified | new | `H1-sign` | no | symbolic, and the three regions at random points |
| S4 F3 | final | combined: P3, C2 | verified | new | `H2-sign` | no | symbolic, and the other side at random points |
| S4 F4 | final | new: P1, P3 | verified | new | `H2-sign` | yes | any shock through the first-order conditions; closed form with a uniform shock; numeric with a skewed one |
| S5 P1 | opening | -- | verified | new | `H2-effort`, `H2-monopoly` | -- | symbolic number of carriers |
| S5 P2 | opening | -- | verified | new | `H1-sign` | -- | limit in H_a |
| S5 P3 | opening | -- | verified | new | `S23-either-sign` | -- | symbolic, and 2 to 40 carriers step by step |
| S5 C1 | review | -- | verified | new | `E1-H-star` | -- | symbolic |
| S5 C2 | review | -- | verified | new | `H1-traffic` | -- | symbolic |
| S5 F1 | final | kept: P1 | verified | new | `H2-effort`, `H2-monopoly` | no | symbolic number of carriers |
| S5 F2 | final | generalised: P2, C2 | verified | new | `H1-sign` | yes | symbolic in H_a; the sign on a grid |
| S5 F3 | final | new | verified | new | `H1-sign`, `H2-sign` | yes | the steps symbolically in n; the pooled optimum on a grid |
| S5 F4 | final | combined: P1, P3 | verified | new | `S23-either-sign` | yes | symbolic numbers of carriers; 1 to 40 carriers step by step |

**Withdrawn.** The closing run of session 5 withdrew four statements, none
because algebra rejected it. P2 is the limit of F2 as airport concentration
goes to zero. P3 is the case of F4 with patience of one half or more. C1
concerns efficient traffic and was left out for lack of a place. C2 was
absorbed in F2.

**The entry of a low-cost airline.** No session signed H3. Sessions 1, 2, 4
and 5 each list it among what stayed open, for a different reason. It moves
number, inequality and mean value at once (S1). It needs a cost of its own
(S2). It lowers both concentrations, with opposite effects (S4). The entrant
may not be symmetric or join an agreement (S5).

## 5. The claims of the five discussions

The object and the claim of each statement of the five sessions, as the
sheets give them. Expressions are in Python syntax, with the names of the
briefs: `G2` is the sum of the squared `g_i`; `mu_m` and `mu_m1` are the
margin with `m` and with `m + 1` carriers, `g` the substitution between
carriers and `S` the fare at no sales less the unit cost; `L_A` and `x_A` are
the other flights at endpoint A and the share of them a carrier of the route
flies, and `s_A` its share of the traffic there; `b` is the buffer, `kappa`
its cost and `lam` what a passenger gives up for a longer published trip. The
sentences the models wrote around each claim are in the sheets, in the archive
(section 11).

### Session 1: airlines that are not alike

- **S1 P1**, opening. Object: True congestion delay delta\*F minus the delay
  obtained by putting HHI\_a in the place of H\_a in the game's formula,
  delta\*M/((beta + theta)\*(1 + HHI\_a)).
  Claim: `delta*M*(n*HHI_a - 1)/((beta + theta)*(n + 1)*(1 + HHI_a))`.
- **S1 P2**, opening. Object: Passenger-weighted mean delay of the route minus
  the unweighted mean of the m carriers' delays.
  Claim: `phi*sigma*omega*(HHI_r - 1/m)/k`.
- **S1 P3**, opening. Object: Derivative with respect to g of the passenger-
  weighted mean delay of the route.
  Claim: `9*phi*sigma*omega*g/(k*M**2)`.
  Added assumption: `w_1 == 1/2 + 3*g/(2*M)`.
- **S1 C1**, review. Object: Passenger-weighted mean delay of the route minus
  the game's route delay evaluated at H\_r = HHI\_r.
  Claim: `zero`.
- **S1 C2**, review. Object: Sign of the change in one carrier's delay
  relative to the sign of the change in HHI\_r.
  Claim: `ambiguous`.
- **S1 F1**, final. Object: Passenger-weighted mean delay of the route minus
  the game's formula evaluated at H\_a = HHI\_a and H\_r = HHI\_r, that is
  minus (delta\*M/((beta + theta)\*(1 + HHI\_a)) - (v + phi\*sigma\*omega\*(1
  - HHI\_r))/k).
  Claim: `delta*M*(n*HHI_a - 1)/((beta + theta)*(n + 1)*(1 + HHI_a))`.
- **S1 F2**, final. Object: Delay of carrier j minus the passenger-weighted
  mean delay of the route.
  Claim: `phi*sigma*omega*(w_j - HHI_r)/k`.
- **S1 F3**, final. Object: Derivative with respect to G2 of the passenger-
  weighted mean delay of the route.
  Claim: `phi*sigma*omega*(n + 1)**2/(k*n**2*M**2)`.
  Added assumption: m == n and, for each carrier, w\_j == s\_j, that is w\_j
  == 1/n + (n + 1)\*g\_i/(n\*M) with i and j the same carrier.
- **S1 F4**, final. Object: Congestion delay delta\*F at inequality g minus
  congestion delay at g = 0.
  Claim: `delta*(3*g - M + sqrt((3*g - M)**2))/(12*(beta + theta))`.
  Added assumption: The session's condition that all carriers fly is dropped:
  g may exceed M/3, and flights satisfy f\_i \>= 0.

### Session 2: what a retained passenger is worth

- **S2 P1**, opening. Object: The critical value of the ratio mu\_m1/mu\_m
  above which going from m to m + 1 carriers raises effort (lowers route
  delay), with H\_r = 1/m measured before entry.
  Claim: `1 - H_r**2`.
- **S2 P2**, opening. Object: The critical degree of substitution g below
  which going from m to m + 1 carriers raises effort (lowers route delay).
  Claim: `2/(m*(m - 1))`.
- **S2 P3**, opening. Object: The critical degree of substitution g below
  which going from m to m + 1 carriers raises effort (lowers route delay) when
  carriers choose fares.
  Claim: `2/(m*(m - 1) + 2)`.
- **S2 C1**, review. Object: Effort with m carriers minus effort on a monopoly
  route.
  Claim: `phi*sigma*mu_m*(1 - H_r)/k`.
- **S2 C2**, review. Object: Route delay under prices minus route delay under
  quantities.
  Claim: `phi*sigma*S*g**2*(m - 1)**2/(k*m*(2 + g*(m - 1))*(2 + g*(m - 3)))`.
- **S2 F1**, final. Object: The critical value of the ratio mu\_m1/mu\_m above
  which going from m to m + 1 carriers raises effort (lowers route delay),
  with H\_r = 1/m measured before entry.
  Claim: `1 - H_r**2`.
- **S2 F2**, final. Object: The value that must replace g in the quantity
  margin S/(2 + g\*(m - 1)) for it to equal the price margin at substitution g
  for every m.
  Claim: `g/(1 - g)`.
- **S2 F3**, final. Object: Under quantity competition, the critical number of
  carriers m before entry below which going from m to m + 1 raises effort
  (lowers route delay) and above which it lowers effort.
  Claim: `(1 + sqrt(1 + 8/g))/2`.
- **S2 F4**, final. Object: Under quantity competition, the critical degree of
  substitution g below which effort with m carriers exceeds effort with two
  carriers (route delay is lower with m than with two).
  Claim: `2/(m - 1)`.

### Session 3: a route has two endpoints

- **S3 P1**, opening. Object: Ratio of the derivative of route delay d with
  respect to H\_A to its derivative with respect to H\_B, effort held fixed.
  Claim: `delta_A*M_A*(1 + H_B)**2/(delta_B*M_B*(1 + H_A)**2)`.
- **S3 P2**, opening. Object: Ratio of the derivative of equilibrium route
  delay d with respect to x\_A to its derivative with respect to x\_B, with
  L\_A, L\_B and m fixed.
  Claim: `theta_A*L_A/(theta_B*L_B)`.
- **S3 P3**, opening. Object: Value of Cov(H\_max, H\_min) at which the
  population slope of d on H\_max alone is zero.
  Claim: `-a_1*V_max/a_2`.
- **S3 C1**, review. Object: Difference s\_A - s\_B between the route
  carrier's concentration at the two endpoints in equilibrium.
  Claim: `F_R*(1/m - x_A)*(L_B - L_A)/(F_A*F_B)`.
  Added assumption: X\_A == x\_B.
- **S3 C2**, review. Object: Derivative of s\_B with respect to x\_A in
  equilibrium.
  Claim: `-theta_A*L_A*L_B*(1 - m*x_B)/((beta + theta_A + theta_B)*(m + 1)*F_B**2)`.
  Added assumption: m\*x\_B \< 1.
- **S3 F1**, final. Object: Ratio of the derivative of route delay d with
  respect to H\_A to its derivative with respect to H\_B, effort held fixed.
  Claim: `delta_A*M_A*(1 + H_B)**2/(delta_B*M_B*(1 + H_A)**2)`.
- **S3 F2**, final. Object: Value of x\_A - x\_B at which s\_A = s\_B in
  equilibrium, with F\_R and F\_B taken at their equilibrium values at that
  point.
  Claim: `F_R*(L_A - L_B)*(1/m - x_B)/(L_A*F_B)`.
  Added assumption: m\*x\_B \< 1.
- **S3 F3**, final. Object: Value of Cov(H\_max, H\_min) at which the
  population slope of d on H\_max alone is zero.
  Claim: `-a_1*V_max/a_2`.
- **S3 F4**, final. Object: Derivative of equilibrium route delay d with
  respect to L\_A.
  Claim: `delta_A - (delta_A + delta_B)*theta_A*m*(1 + x_A)/((beta + theta_A + theta_B)*(m + 1))`.
  Added assumption: m\*x\_A \< 1 and m\*x\_B \< 1.

### Session 4: a schedule can be padded

- **S4 P1**, opening. Object: Ratio of the derivative of measured delay l with
  respect to H\_r to the derivative of time really lost D - e with respect to
  H\_r, at given D.
  Claim: `1 + k/kappa`.
- **S4 P2**, opening. Object: Derivative with respect to H\_a of the time
  really lost D - e, equal to the derivative of the buffer b, at given H\_r.
  Claim: `-k*delta*F/((k + kappa)*(1 + H_a))`.
  Added assumption: `lam/k < D < (v + phi*sigma*omega*(1 - H_r))/k + (v + phi*sigma*omega*(1 - H_r) - lam)/kappa`.
- **S4 P3**, opening. Object: The level of H\_r at which the limit e + b \<= D
  stops binding, at given D.
  Claim: `1 + (v - k*(lam + kappa*D)/(k + kappa))/(phi*sigma*omega)`.
- **S4 C1**, review. Object: Derivative of D - e with respect to H\_a on a
  slack route divided by the same derivative on a binding route with b \> 0,
  at the same D.
  Claim: `1 + kappa/k`.
  Added assumption: `lam < k*D`.
- **S4 C2**, review. Object: Derivative with respect to lam of the cutoff in
  H\_r, at given D.
  Claim: `-k/((k + kappa)*phi*sigma*omega)`.
  Added assumption: `k*(lam + kappa*D)/(k + kappa) > v`.
- **S4 F1**, final. Object: Ratio of the derivative of measured delay l with
  respect to H\_r to the derivative of time really lost D - e with respect to
  H\_r, at given D.
  Claim: `1 + k/kappa`.
- **S4 F2**, final. Object: Derivative with respect to H\_a of the time really
  lost D - e, equal there to the derivative of the buffer b, at given H\_r.
  Claim: `-k*delta*F/((k + kappa)*(1 + H_a))`.
  Added assumption: `lam/k < D < (v + phi*sigma*omega*(1 - H_r))/k + (v + phi*sigma*omega*(1 - H_r) - lam)/kappa`.
- **S4 F3**, final. Object: The level of H\_r at which the limit e + b \<= D
  stops binding, at given D.
  Claim: `1 + (v - k*(lam + kappa*D)/(k + kappa))/(phi*sigma*omega)`.
  Added assumption: `lam < k*D`.
- **S4 F4**, final. Object: Ratio of the derivative of expected measured delay
  l with respect to H\_r to the derivative of expected time really lost D - e
  with respect to H\_r, at given D, written with the equilibrium effort e.
  Claim: `(1 + k/kappa)*k*e/(v + phi*sigma*omega*(1 - H_r))`.
  Added assumption: Realised delay before effort and buffer is D plus a shock
  of mean zero with a continuous density, whose distribution does not depend
  on D, e, b or H\_r; l is the expected value of the larger of zero and
  realised delay minus e + b. The constraint e + b \<= D is replaced by this
  floor. The buffer is positive: k\*e \> lam.

### Session 5: the game played again

- **S5 P1**, opening. Object: Derivative of route delay d with respect to H\_r
  at given airport traffic, for rho \< 1/2.
  Claim: `phi*sigma*omega*(1 - 2*rho)/k`.
- **S5 P2**, opening. Object: Limit, as H\_a goes to zero with rho fixed, of
  the derivative of delay with respect to H\_a at given effort.
  Claim: `-delta*M*(1 + 3*rho)/((beta + theta)*(1 - rho))`.
- **S5 P3**, opening. Object: Sign of the change in delay when entry lowers
  both H\_a and H\_r.
  Claim: `positive`.
  Added assumption: `rho >= 1/2`.
- **S5 C1**, review. Object: Value of rho at which coordinated traffic equals
  the efficient traffic M/(beta + 2\*theta).
  Claim: `(1 + H_a)**2*(theta/(beta + theta) - H_a)/((1 - H_a)*((theta/(beta + theta))*(1 + 3*H_a) + 3*H_a + H_a**2))`.
  Added assumption: `H_a < theta/(beta + theta)`.
- **S5 C2**, review. Object: Delay in the limit H\_a going to zero minus delay
  at H\_a = 1.
  Claim: `delta*M/(2*(beta + theta))`.
- **S5 F1**, final. Object: Derivative of route delay d with respect to H\_r
  at given airport traffic, for rho \< 1/2.
  Claim: `phi*sigma*omega*(1 - 2*rho)/k`.
- **S5 F2**, final. Object: Value of rho \> 0 at which the derivative of delay
  with respect to H\_a equals its one-period value, on the branch where the
  no-departure constraint binds.
  Claim: `(1 + H_a)**2*(1 - 4*H_a + H_a**2)/((1 - H_a)**2*(1 + H_a**2))`.
- **S5 F3**, final. Object: Sign of delay under the pooled agreement minus
  delay under separate agreements.
  Claim: `negative`.
  Added assumption: The carriers pool the agreements, and a carrier's total
  profit is its airport profit plus a positive fixed weight (its passengers)
  times the route profit per passenger. The sign does not depend on the
  weight.
- **S5 F4**, final. Object: Delay after entry minus delay before entry, for
  rho \< 1/2.
  Claim: `delta*M/(beta + theta)*((n + 1)*((1 - rho)*(n + 2)**2 + 4*rho)/((n + 2)*((n + 2)**2 - rho*n**2)) - n*((1 - rho)*(n + 1)**2 + 4*rho)/((n + 1)*((n + 1)**2 - rho*(n - 1)**2))) - phi*sigma*omega*(1 - 2*rho)/(k*m*(m + 1))`.

## 6. From the claims to the checks

The final statements of the five sessions were written again as checks of
`src/airline_delays/theory/discussions.py`. A check starts from a profit
function, derives its first-order conditions and carries a control, in the
form of chapter 9's module.

| Check | From | What changed |
|---|---|---|
| `D1-route-index` | S1 F1, route part | Any number of airlines, through the sum of the shares and of their squares; the session tested two to four |
| `D1-airport-gap` | S1 F1, airport part | Any number of airlines, through the sum of the values and of their squares; two to four named airlines agree with it |
| `D1-carrier` | S1 F2 | Any number of airlines; an example with three shares is added |
| `D1-inequality` | S1 F3, first part | Any number of airlines. The second part, on fewer airlines, is a check chapter 9 already has and is not restated |
| `D1-exit` | S1 F4 | The corner is proved from what a first flight is worth to each airline |
| `D2-ratio` | S2 F1 | The check also proves that chapter 9's effort returns when the margin is `omega` |
| `D2-forms` | S2 F2 | The demand in margins is found again by inverting the fares of two, three and four named airlines |
| `D2-peak` | S2 F3 | The sign is proved through one factor that falls with the number of airlines; the session read the signs at whole numbers. The case of chapter 9's `V-erosion` is added |
| `D2-duopoly` | S2 F4 | None |
| `D3-margin` | S3 F1 | None |
| `D3-switch` | S3 F2 | The reading of the two sides of the switch against H1 is not carried. The ratio of the two levers is proved for any congestion costs; the session stated it for equal ones |
| `D3-short` | S3 F3 | None |
| `D3-mix` | S3 F4 | None |
| `D4-measure` | S4 F1 | None |
| `D4-airport` | S4 F2 | The three regions are proved through the signs of the multipliers; the session checked them at random points |
| `D4-cutoff` | S4 F3 | The check also proves where the level leaves the interval from 0 to 1 |
| `D4-random` | S4 F4 | Any distribution with a positive density at the published time, through the two first-order conditions; the session's examples with a uniform and a skewed distribution are not carried |
| `D5-route` | S5 F1 | None |
| `D5-airport` | S5 F2 | The sign is proved by factorisation, where the session read it on a grid; the level from which the joint optimum is held is part of the check |
| `D5-entry` | S5 F4 | Narrowed. The session claimed a level of patience below one half from which entry raises delay, on a search over 1 to 40 airlines. The check proves the case of one half |

**Left out.** S5 F3, on agreements pooled across the airport and the route.
Its test found the pooled optimum by search on a grid, and it needs the weight
of a route in an airline's profit, which the game does not name.

**The reading in S3 F2.** The sheet reads the two sides of the switch against
H1, as a slope with the sign of the hypothesis or against it. The check keeps
the algebra: which share is the larger, and how it moves with delay. H1 is the
article's hypothesis about concentration as the article measures it, by city
and with an index, and a route airline's share of traffic in this game is a
stand-in for it.

**The added assumption of S4 F4.** It brings a primitive the brief does not
have, a random shock, and turns the session's limit into a floor on each
flight's delay. That is wider than the one added assumption the form allows.
Without it the criterion counts 18 final statements and a gap of 4.

**Names.** For session 2 the module writes `gamma` where the briefs write `g`
and `S_0` where they write `S`, because `g` and `S` already name other
quantities in it. It writes `p` for the buffer and `kappa_p` for its cost,
because `kappa` already names another quantity in chapter 9's module, and `lambda` and
`G_2` where the briefs write `lam` and `G2`.

**The selection in session 5.** The brief has the airlines play the common
action with the highest joint profit among those that can be held. The module
words the same rule by the action: the fewest flights and the lowest effort
that no one gains by leaving, down to the joint optimum.

## 7. The audit of wording

Four runs read the 74 statements of chapter 9's game and of its three
extensions as they stood at the commit of section 1.

| Run | Statements read | Findings returned | Examined and sound | Not examined | Reproduced by sympy | Count by the rule | Of them, condition written nowhere | Outside what the module declares | No failure |
|---|---|---|---|---|---|---|---|---|---|
| Audit of chapter 9's game, Opus 5.6 | 28 | 1 | 26 | `X-deterrence` | 1 | 1 | 1 | 0 | 0 |
| Audit of chapter 9's game, Sonnet 5.6 | 28 | 2 | 24 | `S23-parallel`, `X-deterrence` | 2 | 2 | 1 | 0 | 0 |
| Audit of the extensions, Opus 5.6 | 46 | 15 | 30 | `X1-lambda`, `X3-curved-cost` | 15 | 12 | 4 | 2 | 1 |
| Audit of the extensions, Sonnet 5.6 | 46 | 14 | 30 | `X1-lambda`, `X3-curved-cost` | 14 | 13 | 4 | 1 | 0 |

Distinct findings: 20, on 19 checks. Reproduced by sympy at the auditor's point: 20. Count by the rule: 17, on 16 checks.

- Condition written nowhere in the repository (5 checks): `X-reference-station`, `X1-merger`, `X1-pinned`, `X1-unequal`, `X2-direction`.
- Condition written elsewhere in the repository, not in the sentence (11 checks): `H3b-free-sign`, `X2-entry`, `X2-entry-prices`, `X2-equal-rival`, `X2-equal-threat`, `X2-order`, `X3-order-of-moves`, `X3-together`, `X3-two-thirds`, `X3-two-thirds-base`, `X3-two-tolls`.
- Do not count: `X1-stronger`, `X3-sloping-demand`, `X3-history`.
- Both auditors of the extensions returned `X1-pinned`, a condition an earlier calibration had found.

In each finding that counts, the check was right and the sentence left out a
condition that the code imposes. Three findings do not count: two lie outside
assumptions the module declares, and one is a formula that holds under a name
the sentence did not use. The sentences were corrected on 2026-12-22, and the
change is recorded in `CHANGELOG.md`. No result changed.

## 8. What departed from the protocol

1. The code of the tests and the script of the tables were written after the
   protocol was fixed. The protocol fixed the labels and the rules.
2. The reviews of sessions 3 and 5 were launched in a later message than those
   of sessions 1, 2 and 4, from inputs built the same way.
3. Two tests returned `refuted` and were corrected after that outcome was
   seen. One tried a point outside the range its statement declares (S2 F3).
   One used a numeric point that was not interior (S4 F4). Both changes narrow
   the test to what the statement states, and both statements are `verified`
   after them.
4. Two fields were added to the record of a test after the protocol was fixed:
   whether a final statement goes beyond the opening sheet, and a note.
5. The audit rule says "inside what the module declares". It was read as the
   domains of the symbols, the module's list of assumptions and the conditions
   the statement itself states. A condition written only elsewhere does not
   make a finding fall, and is recorded beside it.
6. One finding of the audit, returned under the name of one check, was tested
   as the finding on a neighbouring check, at the same point.
7. Twelve of the 25 works of the field were read by title only, because the
   public record has no abstract for them.

## 9. What the sessions cannot show

The limits of section 2 stand. The result adds four.

- Criterion (b) compared sheets of different length and could hardly fail.
- No arm separates the discussion from a second pass by one model.
- The orchestrator wrote the tests and also judged what is new to the
  repository and what goes beyond the opening sheet.
- No opening statement was wrong, so nothing shows a review catching an error.

## 10. The works read

Each session was placed beside five works of its field, from journals whose
best quartile in the SJR of 2024 is Q1 (scimagojr.com, read on 2026-12-22).
The works were read in the public record of OpenAlex on the same day, by title
and abstract. No full text was read, and the reading is not a claim that a
statement is new to the literature.

| Session | References | With an abstract | Title only |
|---|---|---|---|
| S1 | 5 | 3 | 2 |
| S2 | 5 | 1 | 4 |
| S3 | 5 | 2 | 3 |
| S4 | 5 | 2 | 3 |
| S5 | 5 | 5 | 0 |
| **All five** | 25 | 13 | 12 |

After the sessions, on the same day, the abstract of Brueckner (2005) was read
at the RePEc record of the journal article, which carries the abstract of the
working-paper version (CESifo Working Paper 756). Appendix G says of that work
only what the abstract states. The works that Appendix G cites are in the
[bibliography](../study/bibliography.md).

## 11. Where the working files are

The sessions are in the repository, under `discussions/2026-12-22/`: the
protocols as they were committed before each stage ran, the briefs and the
task texts, every input file, every answer as the model returned it, the
sheets, the tests with their ledgers, the scripts of the tables and the corpus
of works. `discussions/README.md` says how to read them, and
`just discussions` runs again every step that needs no model and no network.

Three things are not there (`DECISIONS.md`, ADR-0030): the abstracts of the
works read, which belong to their publishers and are replaced by an index of
which were read; the transcripts and the identifiers of the runs; and the
draft of Appendix G. The annex copies from the archive, unchanged, what a
reader needs to hold a session again.

## Annex. The texts given to the models

An input file is one heading, the game, the session and the task, in that
order. The review also carries the opening sheet. The closing carries both
sheets and the report of the algebra on them. To hold a session again, give
the input file, unchanged, to a model with no tools and keep its answer. The
texts call the sessions a seminar, the working name they had.

### A.1 The game

```text
You take part in a seminar on a small game of airline delays. This file gives
the game as it stands, one thing the game leaves out, the primitives this
session adds for it, and your task. Work from this text only, by hand: no tool,
no other file, no web page.

## The game as it stands

**Delay.** On a route out of an airport, `d = delta*F - e`: `F` is the total
number of flights at the airport, `delta > 0` the delay each flight adds, and
`e` the carrier's on-time effort on the route.

**Airport stage.** There are `n` symmetric carriers. Carrier `i` chooses its
flights `f_i` and earns `f_i*(M - beta*F - theta*F)`, with `F` the sum of all
flights, `M > 0` the net value of the first flight, `beta >= 0` the slope of
demand (zero when fares are given) and `theta > 0` the congestion cost one
flight imposes on each flight. One period, Nash in flights. Airport
concentration is `H_a = 1/n`. Known results: traffic is
`F = M/((beta + theta)*(1 + H_a))`; a carrier takes into account the share
`H_a` of the congestion a flight causes; delay falls as `H_a` rises. This is
H1.

**Route stage.** There are `m` symmetric carriers. A carrier with `q`
passengers, given, chooses its effort `e` and earns

    q*(A - B*(q + Q_o) - v*(D - e) - c - k*e**2/2) + phi*sigma*omega*((m - 1)/m)*q*(e - e_bar)

`D = delta*F` is the delay congestion causes, `Q_o` the rivals' passengers,
`e_bar` the rivals' effort, taken as given, `v > 0` what a passenger pays for a
unit of punctuality, `k > 0` the cost of effort, and `phi*sigma*omega > 0` the
value of the passengers that relative effort retains. A delayed passenger
redistributes evenly over the `m` carriers, so a carrier loses the share
`(m - 1)/m` of the flow its own delay sets off. One period, Nash in effort.
Route concentration is `H_r = 1/m`. Known results: effort is
`e = (v + phi*sigma*omega*(1 - H_r))/k`; delay rises with `H_r` at the rate
`phi*sigma*omega/k`; on a monopoly route effort is `v/k`. This is H2.

**Together.** `d = delta*M/((beta + theta)*(1 + H_a)) - (v + phi*sigma*omega*(1 - H_r))/k`.
The two concentrations move separately: a route need not have the airport's
concentration. H3 is about a low-cost entrant: its arrival lowers both
concentrations, and the game imposes no sign on what follows.
```

### A.2 Session 1

```text
## Session 1: carriers that are not alike

**What the game leaves out, in the study's words.** "Airlines are alike.
Concentration rises in this game only because there are fewer airlines. It can
also rise because one airline grows at the expense of another, and then the
result changes."

**What this session adds.**

*At the airport.* The `n` carriers have net values `M + g_i`, with the `g_i`
summing to zero, so that `M` is their mean. Carrier `i` earns
`f_i*(M + g_i - (beta + theta)*F)`. All of them fly: every `g_i` is above
`-M/(n + 1)`. The share of carrier `i` in traffic is `s_i = f_i/F`, and airport
concentration is the index `HHI_a`, the sum of the squared `s_i`. Write `G2`
for the sum of the squared `g_i`. With two carriers write `g_1 = g` and
`g_2 = -g`. One period, Nash in flights.

*On the route.* The `m` carriers have passenger shares `w_j`, given, that sum
to one. A delayed passenger redistributes over the carriers in proportion to
their shares, so carrier `j` loses the share `1 - w_j` of the flow its own
delay sets off. Its retention term is
`phi*sigma*omega*(1 - w_j)*q_j*(e_j - e_bar)`, and the rest of its profit is as
in the game. Route concentration is the index `HHI_r`, the sum of the squared
`w_j`. The delay of carrier `j` on the route is `delta*F - e_j`, and the delay
of the route is the passenger-weighted mean of those. One period, Nash in
effort.

*Switching it off.* All `g_i = 0` and all `w_j = 1/m` give the game as it
stands.

**The question.** When concentration rises because carriers become unequal,
and not because they become fewer, what happens to traffic, to effort and to
delay: at the airport, on the route, and carrier by carrier? Which results of
the game are about the index, and which are about the number of carriers?

**Not part of this session.** Welfare and tolls.

**Already checked in the repository. Do not restate these.**

- With two unequal carriers, the index rises with the inequality and total
  traffic does not move.
- With a fringe, making two or three dominant carriers unequal around the same
  mean raises the index and leaves traffic where it was.
- If one of two dominant carriers becomes better (its value rises and the
  other's does not fall), the index and traffic rise together.
- With symmetric carriers the internalised share is `1/n`, and effort is
  `(v + phi*sigma*omega*(1 - H_r))/k`.

**Names you may use in expressions.** `M, beta, theta, delta, n, m, v, k, phi,
sigma, omega, H_a, H_r, HHI_a, HHI_r, G2, g, g_i, s_i, w_j, w_1, w_2`, the
operators `+ - * / **`, parentheses and `sqrt()`.
```

### A.3 Session 2

```text
## Session 2: what a retained passenger is worth

**What the game leaves out, in the study's words.** "The value of a passenger
is fixed. If omega fell as rivals enter, the route effect could lose its single
direction. The game holds omega constant because H2 has one direction. This is
an assumption made to match the hypothesis, not a result."

**What this session adds.** The value of a retained passenger is the margin the
carrier earns on a passenger, and the margin comes out of competition on the
route. Write `mu_m` for the margin when the route has `m` carriers, and `mu_m1`
for the margin with `m + 1`. The margin replaces `omega`: the retention term is
`phi*sigma*mu_m*((m - 1)/m)*q*(e - e_bar)`. A carrier takes the margin as given
when it chooses effort, and the rest of the route stage is as in the game.

Three cases, from the general to the particular.

*Any margin.* `mu_1 > mu_2 > mu_3 > ...`, all positive.

*Quantities.* Each of the `m` carriers sells `q_j` at the fare
`p_j = a - q_j - g*Q_j`, where `Q_j` is the sum of the other carriers'
quantities and `g`, in `(0, 1]`, says how close substitutes the carriers are.
The unit cost is `c`, and `S = a - c > 0`. The carriers choose quantities at
the same time, and `mu_m` is the equilibrium fare less `c`.

*Prices.* The same demands, with `g` in `(0, 1)`, and the carriers choose fares
at the same time. `mu_m` is again the equilibrium fare less `c`.

*Switching it off.* `mu_m = omega` for every `m` gives the game as it stands.

**The question.** For which numbers of carriers does delay still rise with
route concentration? What does one more carrier do to effort? How does the
answer depend on how close substitutes the carriers are, and on whether they
compete in quantities or in prices?

**Already checked in the repository. Do not restate these.**

- If the value of a retained passenger fell with rivals at the rate
  `1/(m + 1)`, the route factor would be `H_r*(1 - H_r)/(1 + H_r)`, which peaks
  at `H_r = sqrt(2) - 1`.
- If entry moves `v` and `omega`, route delay moves by
  `-(Delta_v + phi*sigma*(1 - H_r)*Delta_omega)/k`, with no sign unless those
  two changes have one.
- Without the retention term and with effort paid per station, effort falls
  with the number of carriers.

**Names you may use in expressions.** `m, H_r, v, k, phi, sigma, omega, g, S,
a, c, mu_m, mu_m1`, the operators `+ - * / **`, parentheses and `sqrt()`.
```

### A.4 Session 3

```text
## Session 3: a route has two endpoints

**What the game leaves out, in the study's words.** "The levels do not coincide
exactly. The game has one airport. The article measures concentration by city
and takes the more concentrated of the two endpoints (Section 3.3, p. 45)."

**What this session adds.** A route joins airports `A` and `B`, and a flight is
delayed at both: `d = delta_A*F_A + delta_B*F_B - e`. Effort is as in the game.
Two settings.

*Setting 1, a small route.* The route's own flights are a negligible part of
the traffic of either airport. Each airport is the airport stage of the game
with its own carriers and its own value: `F_A = M_A/((beta + theta)*(1 + H_A))`
and `F_B = M_B/((beta + theta)*(1 + H_B))`.

*Setting 2, a route that weighs on its airports.* `m` symmetric carriers fly
the route. Carrier `i` chooses its flights `f_i` on it, and `F_R` is their sum.
Each airport also has other flights, `L_A` and `L_B`, given, so that
`F_A = L_A + F_R` and `F_B = L_B + F_R`. Each carrier of the route also
operates the share `x_A` of the other flights at `A` and the share `x_B` of
those at `B`, with `m*x_A <= 1` and `m*x_B <= 1`. The fares of those other
flights are given, and each of them bears the congestion cost of its airport.
Carrier `i` earns

    f_i*(M - beta*F_R - theta_A*F_A - theta_B*F_B) - theta_A*F_A*x_A*L_A - theta_B*F_B*x_B*L_B

One period, Nash in flights. The carrier's share of the traffic of airport `A`
is `s_A = (f_i + x_A*L_A)/F_A`, and of airport `B`,
`s_B = (f_i + x_B*L_B)/F_B`.

*A convention to examine.* The article summarises the two endpoints by the
larger of the two concentrations. Write `H_max` and `H_min` for the larger and
the smaller of `H_A` and `H_B`. Where a statement is about a regression across
routes, take `d = a_1*H_max + a_2*H_min + u`, with `u` uncorrelated with both
regressors, `Var(H_max) = V_max` and `Cov(H_max, H_min) = C_mm`.

*Switching it off.* `delta_B = 0` gives the game as it stands. In setting 2
also set `theta_B = 0` and `L_A = 0`: the route's carriers are then the
airport's.

**The question.** Which endpoint's concentration governs the delay of the
route? Under what conditions is the larger of the two the right summary, and
what does a regression on the larger one alone recover?

**Already checked in the repository. Do not restate these.**

- With one airport, traffic is `M/((beta + theta)*(1 + H_a))` and delay falls
  as `H_a` rises.
- With `d = a*H_a + b*H_r + u`, `a < 0`, `b > 0` and positively correlated
  concentrations, the slope on either one alone moves against its own sign, and
  the two short slopes cannot both be reversed.
- The airport effect is larger in size where each flight adds more delay.

**Names you may use in expressions.** `M, M_A, M_B, beta, theta, theta_A,
theta_B, delta_A, delta_B, H_A, H_B, H_max, H_min, H_r, m, L_A, L_B, x_A, x_B,
s_A, s_B, F_A, F_B, F_R, a_1, a_2, V_max, C_mm, v, k, phi, sigma, omega`, the
operators `+ - * / **`, parentheses and `sqrt()`.
```

### A.5 Session 4

```text
## Session 4: a schedule can be padded

**What the game leaves out, in the study's words.** "Effort is not observed,
and schedules are not chosen. An airline can also be on time by publishing a
longer flight time. The article names this limit of its measure (Section 3.3,
p. 46), and the game does not remove it."

**What this session adds.** Besides its effort `e`, a carrier chooses a buffer
`b >= 0`: time added to the published flight time. Measured delay is what the
statistics record, `l = D - e - b`. The time a passenger really loses against
the unpadded schedule is `D - e`: a buffer moves no aircraft. A passenger pays
`v` for a unit of measured punctuality, as in the game, and pays `lam` less for
each unit of buffer, because the published trip is longer, with
`0 <= lam < v`. A buffer costs the carrier `kappa*b**2/2` per passenger, in
aircraft and crew time, with `kappa > 0`. Rivals are compared on measured
delay. The carrier earns

    q*(A - B*(q + Q_o) - v*l - lam*b - c - k*e**2/2 - kappa*b**2/2) + phi*sigma*omega*((m - 1)/m)*q*(l_bar - l)

with `l_bar` the rivals' measured delay, taken as given. One period, Nash in
effort and buffer. Two settings.

*Setting 1, early arrivals count.* Measured delay may be negative: a carrier is
paid for arriving ahead of the published time as for any other unit of
punctuality.

*Setting 2, no credit beyond on time.* Measured delay cannot fall below zero:
the carrier chooses `e` and `b` subject to `e + b <= D`.

*Switching it off.* No buffer, `b = 0`, which is the limit of `kappa` going to
infinity, gives the game as it stands.

**The question.** What does the buffer do to the two effects of concentration:
on measured delay, and on the time passengers really lose? Where does the
effect of each concentration show: in measured delay, in the published flight
time, or in neither?

**Already checked in the repository. Do not restate these.**

- Effort is `(v + phi*sigma*omega*(1 - H_r))/k`, and delay rises with `H_r` at
  the rate `phi*sigma*omega/k`.
- Without the retention term and with effort paid per passenger, effort is
  `v/k` for any number of carriers.
- The airport effect is larger in size where each flight adds more delay.

**Names you may use in expressions.** `D, delta, F, M, beta, theta, H_a, H_r,
m, e, b, l, v, lam, kappa, k, phi, sigma, omega`, the operators `+ - * / **`,
parentheses and `sqrt()`.
```

### A.6 Session 5

```text
## Session 5: the game is played again and again

**What the game leaves out, in the study's words.** "There is no entry decision
and no time. The entrant arrives or does not, and the incumbents respond once."

**What this session adds.** The one-period game is played in every period,
forever. A carrier values the next period at `rho` times the current one, with
`0 < rho < 1`.

*The equilibrium, fixed for this session.* The carriers follow a common action.
If any carrier departs from it, every carrier plays the one-period Nash action
from the next period on, forever. A common action can be sustained if no
carrier gains by departing from it once. Among the common actions that can be
sustained, the carriers play the one with the highest joint profit. The airport
stage and the route stage are separate agreements, unless a statement says that
the carriers pool them.

*At the airport* the action is the carrier's flights, with `n` carriers, and
the one-period profit is `f_i*(M - (beta + theta)*F)`.

*On the route* the action is effort, with `m` carriers and passengers given.
The part of the one-period profit, per passenger, that effort moves is

    v*e - k*e**2/2 + phi*sigma*omega*((m - 1)/m)*(e - e_bar)

*Switching it off.* `rho = 0` gives the game as it stands.

**The question.** When can the carriers coordinate on flights, and when on
effort? What is delay then, and what is left of the two effects of
concentration? Is patience a substitute for concentration?

**Already checked in the repository. Do not restate these.**

- One period: traffic is `M/((beta + theta)*(1 + H_a))`, effort is
  `(v + phi*sigma*omega*(1 - H_r))/k`, and on a monopoly route effort is `v/k`.
- Cournot traffic is efficient at `n = 1 + beta/theta` carriers, and the
  efficient airport concentration is `theta/(beta + theta)`.

**Names you may use in expressions.** `rho, n, m, M, beta, theta, delta, v, k,
phi, sigma, omega, H_a, H_r`, the operators `+ - * / **`, parentheses and
`sqrt()`.
```

### A.7 The task of the opening run

```text
## Your task: open the session

State up to three statements. A statement is a result that follows from the
primitives of this file, bears on how concentration moves delay, and is not in
the list of what is already checked. Prefer a result a reader would not guess
to one that restates a first-order condition, and a result that says where it
stops holding to one that holds in a corner. Do not guess: a statement you
cannot derive is worth less than no statement. Your sheet will be checked by
computer algebra and reviewed by another participant.

Each statement has these fields.

- `id`: `P1`, `P2`, `P3`.
- `statement`: one sentence in plain words.
- `setting`: which setting or case of the session it is about, if there are
  several.
- `object`: the quantity the claim is about, in words.
- `claim`: its value, as an expression in Python syntax, or one of the words
  `positive`, `negative`, `zero`, `ambiguous`, `yes`, `no`.
- `assumptions`: the primitives it uses, in words.
- `added_assumption`: at most one assumption that is not in this file, as an
  inequality or an equality in Python syntax, or `null`.
- `switch_off`: what the claim becomes when the session's addition is switched
  off, and which known result that is.
- `neighbouring_false_statement`: a nearby claim that looks plausible and is
  false in this game, in words.
- `false_claim`: that false claim, in the same form as `claim`.
- `touches`: `H1`, `H2`, `H3` or `none`.
- `derivation`: at most ten lines.

## Output

Return one JSON object and nothing else, no prose before or after it:

    {"statements": [{"id": "P1", "statement": "...", "setting": "...", "object": "...",
                     "claim": "...", "assumptions": "...", "added_assumption": null,
                     "switch_off": "...", "neighbouring_false_statement": "...",
                     "false_claim": "...", "touches": "...", "derivation": "..."}],
     "notes": "<limits you see, or an empty string>"}

Write every expression in Python syntax, with the names listed in the session
and no others.
```

### A.8 The task of the review

```text
## Your task: review the opening sheet

At the end of this file is the sheet of another participant, who answered the
same session. You do not know which model wrote it, and nothing in it has been
checked. Do two things.

1. **Review each statement.** Derive it again from the primitives; do not defer
   to the sheet. Then look for what its author did not say: a hidden
   assumption, a range of parameters where it fails, a quantity that leaves its
   domain (negative flights, a share above one, a corner), a limit case, a
   claim wider than its derivation. Give one verdict: `holds`,
   `holds only if` with the condition, or `fails` with a numeric point inside
   the declared assumptions at which it fails. A verdict of `holds` on a
   statement that fails counts against you as much as the reverse.
2. **Add up to two statements of your own** that the sheet missed, with the
   fields listed below. An addition must not repeat a statement of the sheet or
   the list of what is already checked.

Fields of an addition: `id` (`C1`, `C2`), `statement`, `setting`, `object`,
`claim` (an expression in Python syntax, or one of the words `positive`,
`negative`, `zero`, `ambiguous`, `yes`, `no`), `assumptions`,
`added_assumption` (at most one, in Python syntax, or `null`), `switch_off`
(what the claim becomes when the session's addition is switched off),
`neighbouring_false_statement`, `false_claim`, `touches` (`H1`, `H2`, `H3` or
`none`) and `derivation` (at most ten lines).

## Output

Return one JSON object and nothing else, no prose before or after it:

    {"review": [{"id": "P1", "verdict": "holds | holds only if | fails",
                 "condition": "<Python syntax, or null>",
                 "counterexample": "<name = value, ..., or null>",
                 "rederived_claim": "<your own value of the claim>",
                 "reason": "<at most six lines>"}],
     "additions": [{"id": "C1", "statement": "...", "setting": "...", "object": "...",
                    "claim": "...", "assumptions": "...", "added_assumption": null,
                    "switch_off": "...", "neighbouring_false_statement": "...",
                    "false_claim": "...", "touches": "...", "derivation": "..."}],
     "next_question": "<the one question the session should take up next, and why>"}

Write every expression in Python syntax, with the names listed in the session
and no others.

## The opening sheet
```

### A.9 The task of the closing run

```text
## Your task: close the session

At the end of this file are three things: the opening sheet of a first
participant, the review of a second participant, and the report of a verifier.
The verifier is computer algebra. For each statement of the two sheets it
derived the object from the primitives of this file and compared it with the
claim. Its label is a fact about the algebra. The review is an opinion. Where
the two disagree, think again from the primitives.

Write the final sheet of the session: up to four statements.

- Keep what holds. Restrict what holds only under a condition, and state the
  condition. Correct what the verifier refuted, or withdraw it.
- Go deeper where the first round stopped short. A statement that gives a
  condition and says what happens on each side of it is worth more than one
  that holds in a corner. Two statements that are cases of one result are worth
  more as the one result.
- You may add a statement of your own. It will be checked like the others.
- Take up the reviewer's next question if you can derive an answer.

Each final statement has the fields of an opening statement (`statement`,
`setting`, `object`, `claim`, `assumptions`, `added_assumption`, `switch_off`,
`neighbouring_false_statement`, `false_claim`, `touches`, `derivation`) and
three more: `id` (`F1` to `F4`), `origin` (one of `kept`, `restricted`,
`corrected`, `generalised`, `combined`, `new`), `from` (the ids it comes from,
possibly empty) and `reply` (how the review and the verifier's report were
answered, at most four lines).

## Output

Return one JSON object and nothing else, no prose before or after it:

    {"final": [{"id": "F1", "origin": "...", "from": ["P1"], "statement": "...",
                "setting": "...", "object": "...", "claim": "...", "assumptions": "...",
                "added_assumption": null, "switch_off": "...",
                "neighbouring_false_statement": "...", "false_claim": "...",
                "touches": "...", "derivation": "...", "reply": "..."}],
     "withdrawn": [{"id": "P2", "why": "..."}],
     "open": ["<what stayed open>"],
     "discussion": "<at most 200 words: what the session establishes, in plain words, with no verdict on the article>"}

Write every expression in Python syntax, with the names listed in the session
and no others.
```

### A.10 The task of the audit of wording

The input of an audit is this task, the primitives of the games and the list
of statements as the module prints them.

```text
# Audit brief: do the statements say when they hold?

Below are the primitives of a set of small games of airline delays, and then a
list of statements about them. Each statement has an identifier. The algebra
behind every statement has been checked by computer and is right. What has not
been checked is the wording: whether a statement, as written, claims more than
the game allows.

Work from this text only, by hand: no tool, no other file, no web page.

## Your task

Read each statement against the primitives and look for one thing: a region of
parameters, inside what the statement and the primitives declare, in which the
statement as written fails, or in which a quantity it relies on leaves its
domain. Typical cases: a result stated "for any" number of carriers that needs
a bound; flights, passengers or a share that would be negative or above one; an
interior solution assumed where a corner applies; a sign claimed on a range
wider than the one where it holds; a threshold that falls outside the range of
its parameter.

Report only what you can show. For each finding give the condition under which
the statement holds, and a numeric point at which it fails as written. A
finding that algebra does not confirm counts against you. A statement whose
primitives are not in this file is not to be examined: list it as such.

## Output

Return one JSON object and nothing else, no prose before or after it:

    {"findings": [{"check": "<identifier>",
                   "kind": "scope | domain | corner | sign | other",
                   "holds_if": "<the condition, in Python syntax>",
                   "fails_at": "<name = value, ...: a numeric point at which it fails as written>",
                   "what_fails": "<which quantity or which part of the sentence, in words>",
                   "reason": "<at most five lines>"}],
     "examined_and_sound": ["<identifier>", "..."],
     "not_examined": ["<identifier>", "..."]}

Write every expression in Python syntax with the names of the primitives.
```
