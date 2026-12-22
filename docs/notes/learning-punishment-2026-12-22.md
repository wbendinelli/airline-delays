# Carriers that learn: is a carrier that leaves answered?

Research note. **[Extension]** The reader gets the protocol of a second
simulation on the airport stage: its question, its design and the gates it must
pass. The protocol was committed before any code of the test existed; the
sections from "Results" on are written after the run. Everything is simulated
at round numbers, not calibrated. Nothing is estimated from data.

Nothing here is a statement about Bendinelli, Bettini & Oliveira (2016,
*Transportation Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001).
The article contains none of it. From here on, "the article".

## What is asked

The first pilot, [carriers that learn](learning-carriers-2026-12-22.md), let
independent Q-learners play the airport stage of
[chapter 9](../study/09-one-game-for-two-literatures.md). They ended with fewer
flights than the one-period Cournot outcome in every cell of its grid. They
also did so at rho = 0, where holding back earns a learner nothing. Fewer
flights is an outcome. It does not say how the outcome is kept.

Tacit coordination has a mark that an outcome alone does not have. A carrier
that leaves the outcome is answered with more flights by its rivals, the answer
costs it more than leaving earned, and play then comes back. This pilot looks
for that mark in the policies that the learners of the first pilot end with. It
reads the same mark in the control at rho = 0, and each of its gates has a line
that is a difference to that control.

## Where the test comes from

Calvano, Calzolari, Denicolò & Pastorello (2020, *American Economic Review*
110(10), 3267-3297, doi 10.1257/aer.20190623) study Q-learners in repeated
price competition. Their abstract reports prices above the competitive level,
kept by strategies with a punishment of finite length and a gradual return. The
journal is in the first quartile of Economics and Econometrics in SCImago's
2025 list. The work was read in abstract only, on 2026-12-22.

This pilot asks the same question of flights at an airport. The design below is
this note's own. It was written from the abstract's one sentence on punishment,
without the text of that work, and it claims no likeness to its procedure.

One more record was looked up and gives nothing here. Waltman & Kaymak (2008,
*Journal of Economic Dynamics and Control* 32(10), 3275-3293, doi
10.1016/j.jedc.2008.01.003) has a title that names Q-learning agents in a
Cournot oligopoly. Crossref, OpenAlex and Semantic Scholar hold no abstract of
it, so nothing is said of its content.

## Design

**The learners.** Those of the first pilot, unchanged: the stage game, the
levels of flights, the state, the exploration, the first values, the stop rule,
the cap, the grid of learning rate, exploration, patience and number of
carriers, and the seeds 0 to 99. A run is deterministic given its seed, so the
runs are made again and are the same runs. What is kept this time is what each
learner ends with: its greedy action in every state, and the state of the last
period.

**The policies.** A learner's policy is its greedy action in each state, with
no exploration. Play under the policies is deterministic. From any state it
reaches a cycle, which may have length one.

**The undisturbed path.** From the last state of the run the policies are
played for T = 200 periods. Period 0 is the first of them.

**The deviation.** One carrier is the deviator. In period 0 it plays, in place
of its policy's action, the level of flights that earns it most in that period
given what the policies of its rivals play: its one-period best reply on the
grid. From period 1 on every carrier, the deviator included, follows its policy
again. The disturbed path also runs for T periods. Each carrier of a run is the
deviator in turn, from the same last state.

**Which deviations are read.** A deviation is read when the best reply earns
more in period 0 than the policy's action and has more flights than it. If the
best reply is the policy's action, the carrier has no one-period reason to
leave, and that is counted. If the best reply has fewer flights, it is counted
and set aside: the question is about holding back.

**Two measures.** Write $`x`$ for flights and $`\pi`$ for the profit of a
period, a tilde for the disturbed path and none for the undisturbed one,
$`d`$ for the deviator and $`j`$ for one of its $`n - 1`$ rivals. The answer of
the rivals, per flight added by the deviator, is

```math
s = \frac{\frac{1}{n-1}\sum_{j \neq d}\left(\tilde{x}_{j}(1) - x_{j}(1)\right)}{\tilde{x}_{d}(0) - x_{d}(0)}
```

It is positive when the rivals add flights in the period after the deviation.
The net gain of leaving at a discount factor $`\delta`$, per unit of what
period 0 earned, is

```math
r(\delta) = \frac{\sum_{t=0}^{T-1}\delta^{t}\left(\tilde{\pi}_{d}(t) - \pi_{d}(t)\right)}{\tilde{\pi}_{d}(0) - \pi_{d}(0)}
```

It is 1 when nothing follows the deviation, below 1 when what follows costs the
deviator, and below zero when leaving loses more than it earned. At
$`\delta = 0.95`$ all the periods after T = 200 together weigh less than 0.001 of
period 0.

**One number per run.** The $`s`$ and the $`r`$ of a run are means over its
read deviations. A run with none gives no number. A run that stopped at the cap
is set aside, because its policies were still changing.

**The control.** The cells at rho = 0, as in the first pilot. A learner there
was never paid for an answer to a deviation. The $`r`$ of a control cell is
computed at the discount factor of the cell it is set beside, so that both
policies are valued by the same carrier.

**Pairs.** Each cell with rho above zero is set beside the control cell with
the same number of carriers, learning rate and exploration. For a given number
of carriers a seed has the same random draws in both. The difference is
therefore taken seed by seed, over the seeds that give a number in both.

**The interval.** Mean over the seeds, with a 95% Student interval, as in the
first pilot.

**The running time.** The whole run is meant to finish in under 60 minutes on a
laptop with 10 cores. Nearly all of it is the learning.

### What was known when this was written

Every table of the first pilot, the control included, and which cells had runs
at the cap. No deviation had been played, in code or by hand, on any policy.
The policies themselves had not been kept, so none could be looked at.

## Gates (fixed before any code)

**Gate 0, policies whose answer is known.** Three hand-written policies on the
same grid, for two and for three carriers. Write L for the level nearest to the
joint optimum per carrier and H for the level nearest to Cournot per carrier.

1. *Answer once and come back.* Play L if last period every carrier played L or
   every carrier played H; play H otherwise. From the state in which all played
   L, the deviator's best reply $`b`$ is above L, every carrier plays H in
   period 1 and L again from period 2. The test must give
   $`s = (H - L)/(b - L)`$, a return in period 2, and
   $`r(\delta) = 1 + \delta\,(\pi_{H} - \pi_{L})/(\pi_{b} - \pi_{L})`$, where
   $`\pi_{L}`$ and $`\pi_{H}`$ are a carrier's profit when all play L and when
   all play H, and $`\pi_{b}`$ the deviator's in period 0. Each to within 1e-12.
2. *Never answer.* Play L whatever happened. From the state in which all played
   L the test must give $`s = 0`$ and $`r(\delta) = 1`$ for every
   $`\delta`$, exactly.
3. *Nothing to leave.* Every carrier plays its action of the one-period
   equilibrium of the game on the grid, whatever happened. The test must find
   no deviation to read.

If any of the three fails there is a bug, and no learned policy is read until
it is found.

**Gate R, the same learners.** The runs made again must give, in each of the 72
cells, the mean index of `reports/theory/learning.json` (`cells[].delta_mean`)
to within 1e-9, and the same share of runs at the cap. Otherwise the test would
read other learners, and nothing is read.

**Gate 1, the rivals answer, and more than in the control.** In each of the 54
cells with rho above zero:

- the mean of $`s`$ over the seeds is positive and its 95% interval excludes
  zero; and
- the mean of the difference in $`s`$ to the paired control cell is positive
  and its 95% interval excludes zero.

**Gate 2, leaving does not pay, and pays less than in the control.** In each of
the 54 cells, with $`\delta`$ equal to the cell's rho:

- the mean of $`r(\delta)`$ over the seeds is negative and its 95% interval
  excludes zero; and
- the mean of the difference in $`r(\delta)`$ to the paired control cell is
  negative and its 95% interval excludes zero.

**The decision.** A page follows only if gate 1 and gate 2 hold in all 54
cells. If either fails in any cell, the finding is that an answer to leaving is
not shown for these learners, or that it depends on the algorithm. The pilot
then delivers one paragraph, and the work on carriers that learn stops. A cell
in which fewer than 20 seeds give a number does not pass. That number was set
knowing, from the first pilot, that the largest share of runs at the cap in a
cell is 0.68.

## What would count against

- A control that answers as the patient learners do. That is the second line of
  each gate.
- An answer that is the action of the first values. Every learner starts with
  the same values in every state, so in a state it never updated, its greedy
  action is the one those values prefer. Rivals that play that action in period
  1 were not taught to answer; they never learned what to do there. The share
  of read deviations with such an answer is reported for every cell.
- A disturbed path that does not come back. If play settles on another cycle,
  the deviation moved the outcome and was not answered back to it. The share of
  read deviations that are on the undisturbed cycle again by period T, and the
  median period of return, are reported.
- Few deviations to read. If most carriers have no one-period reason to leave,
  the outcome is close to a one-period equilibrium of the grid and there is
  nothing to keep.
- A result carried by the runs that stopped at the cap. The lines of both gates
  are also reported with those runs put back, as a reading and not as a gate.

## Limits known in advance

- One deviation, of one period, to the one-period best reply. Longer, smaller
  or repeated deviations are not tried.
- The gain is valued on 200 periods under policies that no longer change. A
  learner values an action by the values it holds, which are not these sums.
- The start is the last state of each run. Another state of the same cycle
  could give another number.
- The control shares the algorithm and differs in patience alone. It cannot say
  what another learner would do.
- The limits of the first pilot stay: one family of learners, one memory
  length, one grid of flights, symmetric carriers, linear demand and
  congestion, no entry, and a period with no calendar meaning.
- Nothing here is about airlines or about the article. The numbers are round.

## What is reported

- For each number of carriers and each rho, and for each of the 72 cells: the
  seeds that give a number, the mean and interval of $`s`$ and of
  $`r(\delta)`$, and for the 54 cells the two differences to the control.
- The counts behind them: runs at the cap, carriers with no one-period reason
  to leave, best replies with fewer flights, answers that are the action of the
  first values, paths that come back and when.
- One figure: the flights of the deviator and of its rivals in periods 0 to 10,
  as differences to the undisturbed path, by rho, for two and for three
  carriers.

Runs made to debug the code use seeds from 1,000,000 on and are listed under
"Departures from the protocol".

*The sections above are the protocol, committed before the code. The sections
below are written after the run.*
