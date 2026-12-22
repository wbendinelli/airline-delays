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

## Results

Rivals answer a carrier that leaves with more flights, in every cell with rho
above zero, and more than in the control. That leaving costs more than it earned
is not shown in every cell. Gate 1 passes and gate 2 does not. By the rule fixed
above, the pilot delivers one paragraph and the work on carriers that learn
stops.

![Flights of the deviator and of its rivals, less the undisturbed path, in periods 0 to 10](../../reports/theory/figures/learning_punishment.svg)

*Simulated at round numbers, not calibrated and not estimated. The tables below
are written by `airline-delays punishment` in `reports/theory/punishment.md`,
which also has every cell.*

**The answer of the rivals.** The mean of $`s`$ and its interval over the seeds,
then the difference to the control. Each seed is averaged over the nine cells of
learning rate and exploration in which it gives a number.

<!-- table: answers -->

| carriers | rho | s | s low | s high | less control | less control low | less control high |
|---|---|---|---|---|---|---|---|
| 2 | 0 | -0.116422 | -0.206361 | -0.0264819 | -- | -- | -- |
| 2 | 0.5 | 0.460934 | 0.369233 | 0.552635 | 0.55516 | 0.414369 | 0.695951 |
| 2 | 0.75 | 0.570892 | 0.489029 | 0.652755 | 0.652632 | 0.539711 | 0.765553 |
| 2 | 0.95 | 0.566401 | 0.515678 | 0.617124 | 0.676055 | 0.568774 | 0.783335 |
| 3 | 0 | 0.0333937 | -0.00520657 | 0.0719941 | -- | -- | -- |
| 3 | 0.5 | 0.44238 | 0.375893 | 0.508867 | 0.395885 | 0.319165 | 0.472605 |
| 3 | 0.75 | 0.632107 | 0.566578 | 0.697636 | 0.600058 | 0.522315 | 0.677801 |
| 3 | 0.95 | 0.528993 | 0.478889 | 0.579098 | 0.505158 | 0.436336 | 0.573981 |

<!-- end -->

Pooled over its cells, the control shows no added flights. With two carriers its
rivals fly less in the period after the deviation, so there the difference to the control is larger than
the answer itself.

**The net gain of leaving.** The mean of $`r(\delta)`$ and its difference to the
control. The control has one row for each discount factor it is set beside.

<!-- table: gains -->

| carriers | rho | delta | r | r low | r high | less control | less control low | less control high |
|---|---|---|---|---|---|---|---|---|
| 2 | 0 | 0.5 | 7.29462 | -0.255731 | 14.845 | -- | -- | -- |
| 2 | 0 | 0.75 | 10.4097 | -3.48262 | 24.302 | -- | -- | -- |
| 2 | 0 | 0.95 | 17.7742 | -7.04632 | 42.5946 | -- | -- | -- |
| 2 | 0.5 | 0.5 | -4.66291 | -11.183 | 1.85721 | -8.7893 | -18.4304 | 0.851852 |
| 2 | 0.75 | 0.75 | -19.87 | -32.6661 | -7.07391 | -24.7585 | -44.6009 | -4.91622 |
| 2 | 0.95 | 0.95 | -22.3745 | -30.1673 | -14.5816 | -41.0819 | -69.1316 | -13.0322 |
| 3 | 0 | 0.5 | 0.417777 | -0.178331 | 1.01388 | -- | -- | -- |
| 3 | 0 | 0.75 | 0.211918 | -0.921063 | 1.3449 | -- | -- | -- |
| 3 | 0 | 0.95 | 1.48846 | -1.22634 | 4.20326 | -- | -- | -- |
| 3 | 0.5 | 0.5 | -2.15529 | -3.44874 | -0.861841 | -2.30012 | -3.73065 | -0.869598 |
| 3 | 0.75 | 0.75 | -11.4261 | -14.6249 | -8.22737 | -11.7859 | -15.1627 | -8.40899 |
| 3 | 0.95 | 0.95 | -19.1627 | -22.5581 | -15.7672 | -21.0989 | -25.8201 | -16.3776 |

<!-- end -->

Every mean with rho above zero is below zero. With two carriers at rho = 0.5 the
interval holds zero, for the gain and for its difference to the control. These
rows pool the nine cells. The gates read each cell alone, and most cells with two
carriers have wide intervals.

**The deviations behind the numbers.** Runs at the cap are counted and set
aside. Every carrier of the other runs is tried.

<!-- table: deviations -->

| carriers | rho | runs | runs at the cap | runs with a number | carriers tried | no reason to leave | fewer flights | read |
|---|---|---|---|---|---|---|---|---|
| 2 | 0 | 900 | 0 | 802 | 1800 | 151 | 108 | 1541 |
| 2 | 0.5 | 900 | 0 | 856 | 1800 | 80 | 78 | 1642 |
| 2 | 0.75 | 900 | 0 | 886 | 1800 | 48 | 33 | 1719 |
| 2 | 0.95 | 900 | 26 | 872 | 1748 | 17 | 6 | 1725 |
| 3 | 0 | 900 | 0 | 887 | 2700 | 97 | 27 | 2576 |
| 3 | 0.5 | 900 | 0 | 890 | 2700 | 104 | 44 | 2552 |
| 3 | 0.75 | 900 | 0 | 893 | 2700 | 113 | 36 | 2551 |
| 3 | 0.95 | 900 | 81 | 819 | 2457 | 17 | 7 | 2433 |

<!-- end -->

Most carriers have a one-period reason to leave, so there is something to keep.
The runs at the cap are all at rho = 0.95.

**What follows a deviation.** Shares of the read deviations. In the first share
every rival plays in period 1 the action of the first values. In the second at
least one does.

<!-- table: what_follows -->

| carriers | rho | read | share first value answers | share with one such rival | share that come back | median period of return |
|---|---|---|---|---|---|---|
| 2 | 0 | 1541 | 0.0292018 | 0.0292018 | 0.983777 | 3 |
| 2 | 0.5 | 1642 | 0.089525 | 0.089525 | 0.918392 | 3 |
| 2 | 0.75 | 1719 | 0.118092 | 0.118092 | 0.931937 | 4 |
| 2 | 0.95 | 1725 | 0.147246 | 0.147246 | 0.793623 | 4 |
| 3 | 0 | 2576 | 0.0011646 | 0.0640528 | 0.99573 | 11 |
| 3 | 0.5 | 2552 | 0.0133229 | 0.217476 | 0.951019 | 11 |
| 3 | 0.75 | 2551 | 0.0125441 | 0.252058 | 0.872991 | 10 |
| 3 | 0.95 | 2433 | 0.0197287 | 0.252363 | 0.698726 | 10 |

<!-- end -->

The answer is the action of the first values in a minority of the read
deviations. With two carriers that share rises with rho. With three carriers it is
rare for both rivals at once, and at least one rival plays that action in about a
quarter of the deviations at rho = 0.75 and 0.95.

Play does not always come back. The share that comes back is lowest at rho = 0.95,
for both numbers of carriers. The other deviations were not back on the
undisturbed cycle within the 200 periods.

**Added after the fact, and no gate reads it.** The measure $`r`$ divides by what
period 0 earned. When that gain is small, $`r`$ is large in either direction, and
a mean follows the largest values. The table gives the median of $`r`$ over the
runs of the nine cells, and the share of runs with $`r`$ below zero.

<!-- table: after_the_fact -->

| carriers | rho | runs | median r | share below zero | control runs | control median r | control share below zero |
|---|---|---|---|---|---|---|---|
| 2 | 0.5 | 856 | 0.31991 | 0.400701 | 802 | 1.05495 | 0.234414 |
| 2 | 0.75 | 886 | -0.810331 | 0.632054 | 802 | 1.11152 | 0.32419 |
| 2 | 0.95 | 872 | -5.75544 | 0.886468 | 802 | 1.06152 | 0.381546 |
| 3 | 0.5 | 890 | 0.353465 | 0.380899 | 887 | 0.938998 | 0.219842 |
| 3 | 0.75 | 893 | -1.6533 | 0.793953 | 887 | 0.871415 | 0.32018 |
| 3 | 0.95 | 819 | -9.81192 | 0.973138 | 887 | 0.822472 | 0.414882 |

<!-- end -->

At rho = 0.75 and 0.95 the median is below zero and leaving loses in most runs. At
rho = 0.5 the median is between 0 and 1, and leaving still pays in most runs. In
the control the median stays near 1. None of this changes gate 2, which was
written on means and reads as it reads.

## Gate 0

The gate passes. Each hand-written policy gives its closed form.

<!-- table: gate_0 -->

| carriers | largest gap in s | largest gap in r | answer once | never answer | nothing to leave | passes |
|---|---|---|---|---|---|---|
| 2 | 0 | 5.55112e-17 | yes | yes | yes | yes |
| 3 | 0 | 1.11022e-16 | yes | yes | yes | yes |

<!-- end -->

## Gate R

The gate passes. The runs made again are the runs of the first pilot.

<!-- table: gate_r -->

| passes | tolerance | cells | cells that match | largest gap in the index | largest gap in the share at the cap | largest gap before rounding |
|---|---|---|---|---|---|---|
| yes | 1e-09 | 72 | 72 | 0 | 0 | 4.75e-07 |

<!-- end -->

The JSON of the first pilot keeps six significant digits. The new means were
written the same way before the comparison. The last column is the largest gap
without that step.

## Gate 1

The gate passes. Both lines hold in all 54 cells. The table has the two lines of
both gates.

<!-- table: gates -->

| gate | line | reads | cells that pass | zero inside the interval | the other sign | too few seeds | lowest cell mean | highest cell mean |
|---|---|---|---|---|---|---|---|---|
| 1 | 1 | s | 54 | 0 | 0 | 0 | 0.262002 | 0.791396 |
| 1 | 2 | s less control | 54 | 0 | 0 | 0 | 0.197297 | 1.02131 |
| 2 | 1 | r | 28 | 24 | 2 | 0 | -57.6467 | 9.97382 |
| 2 | 2 | r less control | 19 | 35 | 0 | 0 | -90.5031 | 24.8609 |

<!-- end -->

Cells that pass each line, out of the nine of each row:

<!-- table: passing -->

| carriers | rho | s | s less control | r | r less control | cells |
|---|---|---|---|---|---|---|
| 2 | 0.5 | 9 | 9 | 0 | 0 | 9 |
| 2 | 0.75 | 9 | 9 | 2 | 0 | 9 |
| 2 | 0.95 | 9 | 9 | 5 | 1 | 9 |
| 3 | 0.5 | 9 | 9 | 3 | 2 | 9 |
| 3 | 0.75 | 9 | 9 | 9 | 8 | 9 |
| 3 | 0.95 | 9 | 9 | 9 | 8 | 9 |

<!-- end -->

## Gate 2

The gate does not pass. The first line holds in 28 of the 54 cells and the second
in 19. Every cell that passes the second line also passes the first.

- *First line.* In 24 cells the interval holds zero. In 2 cells the mean is above
  zero and so is its interval: two carriers, rho = 0.5, a = 0.05, with 4 and with
  9 visits. Leaving pays there, though less than if nothing followed it.
- *Second line.* In all 35 cells that do not pass, the interval holds zero. Of
  them, 26 have two carriers and 9 have three.
- *Seeds.* No cell has fewer than 20 seeds, on either line.

With the runs at the cap put back, the same lines read as follows. This is a
reading and not a gate.

<!-- table: put_back -->

| gate | line | reads | cells that pass | zero inside the interval | the other sign | too few seeds | lowest cell mean | highest cell mean |
|---|---|---|---|---|---|---|---|---|
| 1 | 1 | s | 54 | 0 | 0 | 0 | 0.262002 | 0.791396 |
| 1 | 2 | s less control | 53 | 1 | 0 | 0 | 0.192872 | 1.02131 |
| 2 | 1 | r | 28 | 24 | 2 | 0 | -57.6467 | 9.97382 |
| 2 | 2 | r less control | 19 | 35 | 0 | 0 | -90.5031 | 24.8609 |

<!-- end -->

Gate 2 reads the same. The second line of gate 1 no longer holds in one cell:
three carriers, rho = 0.95, a = 0.05 and 4 visits. That is the cell with the most
runs at the cap.

## Departures from the protocol

- **Running time.** No departure. The run finished inside the 60 minutes it was
  meant to take.

<!-- table: run -->

| minutes | processor minutes | processes |
|---|---|---|
| 34.7269 | 244.156 | 10 |

<!-- end -->

- **Runs to debug.** One, before the grid: two carriers, a = 0.15, 4 visits,
  rho = 0.5 and rho = 0, seeds 1,000,000 and 1,000,001. Its output showed that
  the four runs had stopped before the cap, and the shapes of the arrays. No
  $`s`$ and no $`r`$ was printed. The report was tried on random policies that
  no learner produced. The tests also run learners for 20,000 periods, on seeds
  7, 8 and 9 among others, and compare outcomes and policies, never $`s`$ or
  $`r`$.
- **One run of the grid.** The full grid ran once. No line of a gate was seen on
  seeds 0 to 99 before it.
- **One reading added after the results**: the median of $`r`$ and the share of
  runs below zero.
- **The title of the figure** was written after the results.

**Points the protocol left open.** Each was settled in the code before the grid
ran.

- *Gate R at 1e-9.* The first pilot's JSON is rounded to six significant digits,
  so the new mean is rounded the same way before it is compared.
- *An answer that is the action of the first values, with two rivals.* It counts
  when every rival plays that action. The share with at least one is beside it.
- *Back on the undisturbed cycle.* The period of return is the first one, from
  period 1 on, whose joint action belongs to the cycle the undisturbed path
  reaches. A path that is on the cycle at another phase counts as back.
- *Fewer than 20 seeds.* The rule is applied to each line with its own seeds:
  those that give a number for the first, and the pairs for the second.
- *Runs at the cap in a pair.* A pair is set aside when either run stopped at
  the cap.
- *The tables by carriers and rho.* A seed is averaged over the cells in which
  it gives a number, and the interval is over the seeds.
- *The counts of deviations* leave out the runs at the cap.

## What this cannot show

- That the learners coordinate. The rivals answer, and the test does not show in
  every cell that the answer makes leaving a loss.
- That leaving pays. An interval that holds zero says that these seeds do not
  settle the sign.
- Why the rivals answer. In some deviations the answer is the action every learner
  started with, and the test cannot say of the others what taught them.
- What a longer, a smaller or a repeated deviation would meet, or a deviation from
  another state of the same cycle.
- What other learners would do. The control differs in patience alone.
- Anything about airlines or about the article. The numbers are round.

## Draft paragraph

*A proposal. It is not part of the study, and no page of the study carries it.*

> **[Extension]** Carriers that learn by repeated play were simulated at the
> airport stage, at round numbers. When one of them leaves the outcome for one
> period, its rivals add flights in the next. They do so in all 54 combinations of
> learning rate, exploration, patience and number of carriers that were tried, and
> more than carriers with no patience do. Whether the answer makes leaving a loss
> depends on the combination: the loss is shown in 28 of the 54, and it is larger
> than in the control in 19. The simulation shows an answer to a carrier that
> leaves. It does not show that the answer is what keeps traffic below the
> one-period Cournot outcome.

## Where to check

- `reports/theory/punishment.json`: `gate_0`, `gate_r`, `gate_1`, `gate_2`,
  `decision` and `put_back` for the gates; `by_patience`, `counts_by_patience`
  and `paths` for the tables and the figure; `cells` for each cell, with the
  numbers of each seed under `by_seed`.
- `reports/theory/punishment.md`: every cell, line by line.
- `src/airline_delays/theory/punishment.py` for the test, and
  `tests/test_theory_punishment.py`, which counts the cells of both gates again
  from the numbers of each seed.
- `airline-delays punishment` runs the grid. With `--render` it writes the page,
  the figure and the tables of this note from the JSON.
