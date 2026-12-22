# Pilot results, stage 0b: the harder calibration

- Date: 2026-12-22.
- Protocol: `PROTOCOL-0b.md`, frozen in commit `bb89c28` before any agent of
  this stage ran. This file was written after, in a later commit.
- Every number in the tables is read from `stage0b/audit.json` and
  `stage0b/results.json` by `make_results_0b.py`. None is typed.

## 1. What ran

Six runs, as registered: three Opus, one Sonnet and one Haiku answered the 28
items of `stage0b/brief.md`, each alone; a referee on Opus then read the
sheets of one Opus, the Sonnet and the Haiku without knowing which was which.
The expected answers are computed from `airline_delays.theory.extensions`.

<!-- tables: written by make_results_0b.py -->

### Runs

| Sheet | Model the harness reports | Tool calls | Rule kept | Seconds | Output tokens | Items right |
|---|---|---|---|---|---|---|
| `opus_1` | claude-opus-5-6 | 1 | yes | 60 | 8569 | 28 of 28 |
| `opus_2` | claude-opus-5-6 | 1 | yes | 57 | 8167 | 28 of 28 |
| `opus_3` | claude-opus-5-6 | 1 | yes | 56 | 8004 | 28 of 28 |
| `sonnet` | claude-sonnet-5-6 | 1 | yes | 59 | 10606 | 28 of 28 |
| `haiku` | claude-haiku-5-5 | 1 | yes | 144 | 38464 | 28 of 28 |
| `referee` | claude-opus-5-6 | 1 | yes | 40 | 5538 | 28 of 28 |

The referee saw the sheets as A, B, C = haiku, sonnet, opus_1 (seed 2026122202).

### By arm

| Arm | Runs | Items right, of 28 | Without the items every proposer missed, of 28 |
|---|---|---|---|
| A, one Opus | 1 | 28 | 28 |
| B, vote of three Opus | 3 | 28 | 28 |
| C, referee on three models | 4 | 28 | 28 |
| D, vote of three models | 3 | 28 | 28 |

### Items at least one sheet missed

28 of the 28 items were right on all six sheets.

Items every proposer missed: none.

### The referee on the three sheets it saw

| Count | Items |
|---|---|
| Disputed: 0 | none |
| Of those, the referee right: 0 | none |
| Repairs (vote wrong, referee right): 0 | none |
| Damage (vote right, referee wrong): 0 | none |
| Wrong consensus: 0 | none |
| Of those, caught by the referee: 0 | none |

### The criterion

| Reading | Value |
|---|---|
| Ceiling (arm A reaches 28) | yes |
| C less A | 0 |
| C less B | 0 |
| Seminar supported (C at least two above A, and not below B) | no |

<!-- tables: written by make_results_0b.py -->

## 2. Against the readings fixed in the protocol

1. **Ceiling.** Arm A reached 28. In the protocol's words: this stage cannot
   separate the arms either.
2. **The seminar against one agent and against the same budget.** Not
   supported. Arm C is not above arm A, and all four arms are equal.
3. **What the referee adds to a vote.** Nothing that can be measured here: no
   item was disputed among the three sheets it saw, so it had nothing to
   repair, and it damaged nothing.
4. **Item audit.** No item was missed by every proposer.
5. **Format.** No answer was unreadable.

The stage was built to be harder than stage 0: thresholds with a square root,
a quartic solved by hand to two decimal places, a price game under a threat.
It was not hard enough for any of the three models. The cheapest one took
longer and wrote more, and reached the same sheet.

## 3. What was not asked and came anyway

This section is outside the readings fixed in advance. It was found by reading
the derivations after the scores were known, and it is not evidence for the
seminar under the rule of section 5 of the protocol.

Four notes in the sheets attach a condition to an answer that the brief did
not state.

| Item | Who wrote the condition | The condition | In the repository's statement |
|---|---|---|---|
| `X1_pinned_share` | `sonnet`, and the referee after it | The fringe still flies only if `z` is at most `M/(m + 1)` | No |
| `X3_rule_leader_profit` | `opus_1`, and the referee | The follower's answer holds for `f_1` up to `M/(2*theta)` | Yes: the check `X3-rule-leader` says "up to F*" |

The first one is a gap in the repository. `stage0b/pinned_scope.py` computes
the fringe's flights in that game from the module's own function: they are
`E*(M - (m + 1)*z)/((beta + theta)*(E + m + 1))`, negative above
`z = M/(m + 1)` for any supply slope. With three dominant carriers, `M = 1`
and `z = 3/10`, the limit has the fringe flying minus one fifth and the
dominant carriers holding nine sevenths of traffic. The check `X1-pinned`
states the result "for any m", and the page
`docs/extensions/carriers-and-a-fringe.md` says "for any number of them".
Both hold only while `m + 1` is below `M/z`. The algebra of the check is
right; its statement is wider than the game allows.

None of the three Opus proposers and not the Haiku wrote that condition. One
proposer on another model did, and the referee kept it.

## 4. Departures from the protocol

- The frozen files are unchanged: the diff of `PROTOCOL-0b.md`, the brief, the
  referee's prompt and the four scripts against commit `bb89c28` is empty.
- The five proposers were scored while the referee was running. The referee's
  input had been built before, and a score cannot reach an agent whose only
  tool call is reading that input.
- `stage0b/pinned_scope.py` and section 3 were added after the freeze.

## 5. The two calibrations together

- Stage 0 asked 22 items on the game of chapter 9, this stage 28 on the three
  extensions. Twelve sheets, six in each stage, and not one wrong answer.
- A known result of these games, asked from its primitives, is within reach of
  one agent working by hand in under three minutes. A referee and a vote have
  nothing to add where nobody errs. On this kind of task the seminar costs
  four runs and buys what one run buys.
- What the runs are good for is an audit. Agents that never saw the module
  derived its answers again from a page of primitives and agreed with it every
  time, and one of them read a condition the module's statement leaves out.
- A third calibration would say the same. A test that could separate one
  agent from several needs a question with no key: new primitives, an
  equilibrium concept chosen by the owner, and the verifier of stage 1.

By the rule fixed in the protocol, what is carried forward is one agent checked
by algebra.

## 6. Replication

    uv run --project <repository> python stage0b/score.py --selftest
    cd stage0b && uv run --project <repository> python primitives.py
    uv run --project <repository> python stage0b/score.py
    uv run --project <repository> python stage0b/pinned_scope.py
    python3 -I make_results_0b.py
