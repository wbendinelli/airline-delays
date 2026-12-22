# Pilot protocol, stage 0b: a harder calibration

Frozen before any agent of this stage ran. The commit that carries this file
and the folder `stage0b/` is the registration: everything below was fixed
first, and the results were written after, in a later commit. `PROTOCOL.md`,
the protocol of stages 0 and 1, is not changed by this file.

- Date: 2026-12-22.
- Repository: `wbendinelli/airline-delays` at commit `70a7fa2`, checked against
  the remote on the day.
- Games: the three extensions of `src/airline_delays/theory/extensions.py`
  (a fringe, entry in two stages, three instruments). Their equilibrium
  concepts are inherited and are not open to the agents.

## 1. Why a second calibration

Stage 0 asked 22 items on the game of chapter 9. Every sheet and every arm
reached 22 of 22 (`RESULTS.md`). By the ceiling rule of `PROTOCOL.md` that
stage could not separate one agent from a seminar, and the referee had no
error to catch. Stage 0b asks the same question on harder ground:

> Where one agent can be wrong, does an arrangement of several agents reach
> more of the known results than one agent does?

It is a calibration and nothing else. No further result is asked for, and no
statement of this stage is proposed for the study.

## 2. Material

`stage0b/brief.md`: the primitives of the three games and 28 items. The
answers are thresholds and closed forms: the saving at which a merger pays,
the strength of an entrant at which its arrival or its threat changes sign,
the toll with leaders and followers, the loss under a single toll.

- **Expected answers.** Each is computed from the functions of
  `airline_delays.theory.extensions` (`stage0b/score.py`, function `truth`).
  None is typed. Where the module also states a closed form, the two are
  compared and must agree. `truth` also requires the check behind every item
  to hold and its control to be rejected.
- **Coverage.** The 28 items ask for the statements of 25 of the module's 46
  checks. The other 21 are left out for a reason fixed here:
  - given away by the brief or immediate from another item: `X1-refill`,
    `X1-flights`, `X1-no-fringe`, `X1-elastic-fringe`, `X1-number`,
    `X3-two-thirds-why`, `X3-together`, `X3-slots-used`, `X3-rule`;
  - need the primitives of chapter 3 or chapter 9: `X1-stackelberg`,
    `X1-lambda`, `X3-curved-cost`, `X3-two-tolls`, `X3-quiet`, `X3-route`;
  - an identity, a sign or an order, where a guess is right one time in two:
    `X1-stronger`, `X2-strategic`, `X2-equal-rival`, `X2-threat-terms`,
    `X2-order`, `X2-shared`.
- **The scorer.** An answer is right if it is algebraically equal to the
  expected one. One item asks for a decimal number and is right within 0.005
  of the root. The scorer's own three controls (`score.py --selftest`): it
  accepts the 28 expected answers, accepts them rewritten in another form, and
  rejects 28 planted wrong ones.
- **The brief against the module.** `stage0b/primitives.py` types every profit
  and welfare function from the text of the brief, derives the 28 answers
  with sympy and compares them with the module's. An item on which they differ
  would be an item whose wording does not say what the module checks.

## 3. Runs

Six, each a fresh agent with no memory of this session, with the same
instruction as in stage 0 and in the same harness.

| Name | Model | Input | Role |
|---|---|---|---|
| `opus_1`, `opus_2`, `opus_3` | Claude Opus 5.6 | `stage0b/brief.md` | Proposer |
| `sonnet` | Claude Sonnet 5.6 | `stage0b/brief.md` | Proposer |
| `haiku` | Claude Haiku 5.5 | `stage0b/brief.md` | Proposer |
| `referee` | Claude Opus 5.6 | `stage0b/referee_input.md`: the brief and the sheets of `opus_1`, `sonnet`, `haiku`, labelled A, B, C in an order drawn with seed 2026122202 | Referee, blind to which model wrote which sheet |

The proposers do not see each other. The referee has no expected answers and
runs on the same model as the single agent.

**Rules of a run**, as in stage 0. An agent may make one tool call: reading
its own input file. Any other call is recorded in `stage0b/audit.json` from
the harness transcript and the sheet is marked as having broken the rule. A
sheet that is not a JSON object scores zero. No run is repeated, except one
that ends without output through a failure of the harness; a repetition is
declared.

## 4. Arms

| Arm | What it is | Runs it costs |
|---|---|---|
| A | The sheet of `opus_1` | 1 |
| B | Per item, the answer most of `opus_1`, `opus_2`, `opus_3` agree on | 3 |
| C | The referee's sheet | 4 |
| D | Per item, the answer most of `opus_1`, `sonnet`, `haiku` agree on | 3 |

In a vote, two answers agree if they are algebraically equal. A tie goes to
the first sheet named.

## 5. Readings, fixed now

1. **Ceiling.** If arm A reaches 28, this stage cannot separate the arms
   either, and the report says so in those words.
2. **The seminar against one agent, and against the same budget on one
   model.** The seminar is supported if arm C is at least two items above arm
   A and not below arm B. Otherwise it is not supported. One run per
   configuration gives no variance, so a gap of one item is reported as no
   evidence. The threshold of two is a convention fixed here, not a test.
3. **What the referee adds to a vote.** C against D, and four counts on the
   three sheets the referee saw:
   - disputed items (the three answers are not all equal), and how many of
     them the referee got right;
   - repairs: items the vote D got wrong and the referee got right;
   - damage: items the vote D got right and the referee got wrong;
   - wrong consensus: items on which the three sheets agree and are wrong, and
     how many of them the referee caught.
4. **Item audit.** An item that all five proposers miss is suspect of a fault
   in its wording. Its text is quoted in the report and every score is given
   with and without such items. No item is set aside for any other reason.
5. **Format.** An answer the scorer cannot read (a name outside the brief's
   list, prose in place of an expression) counts as wrong and is reported as
   a fault of format, apart from the wrong derivations.

**What follows.** If the seminar is supported, three models and a referee is
the arrangement to carry to a question with new primitives. If it is not, one
agent checked by algebra is the arrangement to carry, and a page on method, if
the owner wants one, describes that.

## 6. What changes from stage 0, declared

- No further results are asked for: this stage has no stage 1.
- One item is scored with a tolerance, stated above.
- The collector reads a sub-agent's last message from the channel the harness
  returns it through. In stage 0 that was a fix made after the freeze; here it
  is in the kit from the start.
- The scorer computes the readings of section 5, so that they are code before
  any sheet exists.

## 7. What this stage cannot show

- Every agent is a Claude model. Agreement among them is not independent
  evidence.
- Three games and 28 items, written by the same hand that built the module.
- The items are the ones that can be asked from a short brief. The 21 checks
  left out are not a random draw.
- One run per configuration. No variance is estimated.
- Generation cannot be reproduced bit by bit. Scoring can: the sheets are
  archived and the scorer is deterministic.
- The agents ran inside the Claude Code harness, with its system prompt.
- Being right on known results says nothing about the value of a new one.

## 8. Replication

    # the scorer's own controls, and the brief against the module
    uv run --project <repository> python stage0b/score.py --selftest
    cd stage0b && uv run --project <repository> python primitives.py
    # the scores of the archived sheets and the readings of section 5
    uv run --project <repository> python stage0b/score.py

To generate new sheets: give `stage0b/brief.md`, unchanged, to a model with no
tools; save its answer as `stage0b/answers/<name>.json`; build the referee's
input with `stage0b/make_referee_input.py`.

## 9. Budget and custody

Six agent runs. With the six of stages 0 and 1 the pilot reaches twelve,
above the ceiling of nine set in the proposal: the owner authorised this
stage on 2026-12-22, after reading the result of stage 0. Nothing is pushed.
Nothing goes to the main branch. The pilot stays in this folder until the
owner has read the result.
