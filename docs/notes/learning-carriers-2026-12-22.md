# Carriers that learn: a pilot on the airport stage

Research note. **[Extension]** The reader gets the protocol of a simulation:
its question, its design, the gates it must pass, and then what came out. The
protocol was committed before the grid ran; the sections from "Results" on were
written after it. Everything is simulated at round numbers, not
calibrated. Nothing is estimated from data.

Nothing here is a statement about Bendinelli, Bettini & Oliveira (2016,
*Transportation Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001).
The article contains none of it. From here on, "the article".

## What is asked

The game of [chapter 9](../study/09-one-game-for-two-literatures.md) has an
airport stage. A carrier takes into account the delay it imposes on its own
flights, so traffic and congestion delay fall as airport concentration rises.

The pilot plays that stage many times. Carriers learn from what they earned.
They do not merge and do not communicate. The question is whether they end
with fewer flights than the one-period Cournot outcome. If they do, tacit
coordination works as a substitute for concentration: traffic and congestion
delay fall with the index unchanged.

[Appendix G](../study/appendix-g-discussions-of-the-game.md), section 7, derives
what repeated play *can* hold (check `D5-airport`). It selects an outcome by
hand. The pilot asks what one kind of learner reaches.

## Design

**The stage game.** The airport stage of `src/airline_delays/theory/unified.py`
at the round numbers of chapter 9's illustration, with n symmetric carriers, n
in {2, 3}. Two closed forms are the reference: one-period Cournot traffic, and
the joint optimum, which is the traffic of one carrier that owns all flights.

**The learners.** Independent Q-learning, one learner per carrier.

| Item | Choice |
|---|---|
| Actions | 15 equally spaced levels of flights, from 10% below the joint-optimum flights per carrier to 10% above the Cournot flights per carrier |
| State | Last period's actions of all carriers |
| Timing | All carriers choose, then all update |
| Exploration | Epsilon-greedy, epsilon = exp(-b t), uniform over the 15 levels |
| First values | What each action earns for ever when the rivals pick at random |
| First state | Drawn at random from the seed |
| Stop | No greedy action of any carrier changed in any visited state for 100,000 periods, looked at every 1,000 periods |
| Cap | 18/b + 200,000 periods |
| Outcome | Mean total flights over the last 100,000 periods |

**The index.** The outcome is reported as

```math
\Delta = \frac{F^{C} - F^{L}}{F^{C} - F^{J}}
```

with Cournot traffic $`F^{C}`$, learned traffic $`F^{L}`$ and joint-optimum
traffic $`F^{J}`$. It is 0 at Cournot and 1 at the joint optimum.

**The grid.**

| Parameter | Levels |
|---|---|
| Learning rate a | 0.05, 0.15, 0.25 |
| Exploratory visits per cell, which set b | 4, 9, 20 |
| Discount factor rho | 0, 0.5, 0.75, 0.95 |
| Carriers n | 2, 3 |
| Seeds in each cell | 100: the integers 0 to 99 |

A carrier explores 1/b times in expectation over a run. It has $`15^{n+1}`$
state-action cells. "Exploratory visits per cell" is the ratio of the two, a
mean over cells, so $`b = 1/(\text{visits} \times 15^{n+1})`$. A stricter count
takes only the periods in which every carrier explored in the last period and
the carrier explores in this one. It is the first count divided by n + 1. The
levels follow the first count, because the strict one at 20 visits does not
fit the running time with three carriers.

**Common random numbers.** For a given n, a seed gives the same random draws in
every cell. Cells are therefore comparable, and they are not independent of
each other. Seeds within a cell are independent.

**The interval.** Mean over the seeds, with a 95% Student interval.

**The control.** At rho = 0 a learner has nothing to gain by holding back. The
same index is reported there.

**The reading.** For each n and rho, learned traffic is set beside Cournot, the
joint optimum and the fewest flights that can be held at that patience by
`D5-airport`.

**The running time.** The full grid is meant to finish in under 20 minutes on a
laptop with 10 cores.

### Runs before this protocol

Small runs were made to debug the code and to time it, and their output was
seen. They used a = 0.15 only, seeds from 1,000,000 on and at most 600 seeds.
Those that ran to the end were five: two carriers at rho = 0.95 with 20 seeds
(three times) and 100 seeds, and three carriers at rho = 0.5 with 20 seeds. In
all five the mean of the index was between 0.4 and 0.7. The others were cut short
to measure speed. The levels of b and the cap were set after these runs, for
their running time. The gates below were fixed before them and did not change.

## Gates (fixed before any run)

**Gate 0.** Best-response dynamics, started from 20 random points, reach the
closed-form Cournot flights for n = 2 and n = 3, to within 1e-8. Carriers move
one at a time. If the gate does not hold there is a bug, and nothing else runs
until it is found.

**Gate 1.** For every cell with rho above zero, the mean of the index over the
seeds has the same sign across the whole grid of (a, b), and its 95% interval
excludes zero. If the sign flips anywhere, the finding is "it depends on the
algorithm", and the pilot delivers one paragraph, not a page.

## What would count against

- A cell with rho above zero whose index is negative, or whose interval holds
  zero. That is gate 1.
- An index at rho = 0 as large as at rho above zero. Fewer flights would then
  come from the way these learners explore and update, and not from patience.
- An index that does not rise with rho. The theory of `D5-airport` ties what
  can be held to patience.
- Many runs that reach the cap. Their outcome is a point on a path, not an end.
- Learned traffic that is low because one carrier shrank. The index of
  concentration would then have moved. The mean index over the last 100,000
  periods is reported for this reason.

## Limits known in advance

- Fewer flights than Cournot is an outcome. It does not show that the learners
  punish a carrier that leaves. The pilot does not test deviations.
- The levels are a grid. The one-period equilibrium of the game on the grid is
  not exactly Cournot, so an index near zero is read against that equilibrium.
- One family of learners, one memory length, one grid of actions.
- A learner needs far more periods than any airline schedule has seasons. The
  period has no calendar meaning.
- Carriers are symmetric, demand and congestion are linear, and there is no
  entry.

## Results

The learners fly less than Cournot in every cell of the grid. They also do so
at rho = 0, where holding back earns them nothing. So the runs do not show that
the restraint is tacit coordination.

![The coordination index against patience, for two and three carriers](../../reports/theory/figures/learning_carriers.svg)

*Simulated at round numbers, not calibrated and not estimated. The tables below
are written by `airline-delays learning` in `reports/theory/learning.md`, which
also has every cell.*

**The index.** The mean is over the nine cells of (a, b) and the interval is over
the seeds. The lowest and the highest cell give the spread over the grid. The
rows at rho = 0 are the control.

| carriers | rho | mean | low | high | lowest cell | highest cell | cells above zero | cells below zero | cells |
|---|---|---|---|---|---|---|---|---|---|
| 2 | 0 | 0.317944 | 0.310787 | 0.325102 | 0.239828 | 0.487926 | 9 | 0 | 9 |
| 2 | 0.5 | 0.437474 | 0.42953 | 0.445418 | 0.26959 | 0.54722 | 9 | 0 | 9 |
| 2 | 0.75 | 0.478834 | 0.470771 | 0.486897 | 0.354026 | 0.547267 | 9 | 0 | 9 |
| 2 | 0.95 | 0.545174 | 0.535482 | 0.554865 | 0.434123 | 0.652879 | 9 | 0 | 9 |
| 3 | 0 | 0.374914 | 0.371827 | 0.378001 | 0.3389 | 0.426796 | 9 | 0 | 9 |
| 3 | 0.5 | 0.444117 | 0.440519 | 0.447715 | 0.359565 | 0.50309 | 9 | 0 | 9 |
| 3 | 0.75 | 0.472168 | 0.467516 | 0.476819 | 0.399454 | 0.497977 | 9 | 0 | 9 |
| 3 | 0.95 | 0.543918 | 0.537647 | 0.550189 | 0.264398 | 0.65989 | 9 | 0 | 9 |

The mean rises with rho for both numbers of carriers. It starts well above zero.

**Traffic beside the closed forms.** The held traffic is what `D5-airport` says
can be held at that patience.

| carriers | rho | cournot traffic | learned traffic | held traffic D5 | joint optimum traffic | index of the learned | index of the held | cournot delay | learned delay | airport concentration | one over n |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 0 | 4 | 3.68206 | 4 | 3 | 0.317944 | 0 | 2 | 1.84103 | 0.500528 | 0.5 |
| 2 | 0.5 | 4 | 3.56253 | 3.05882 | 3 | 0.437474 | 0.941176 | 2 | 1.78126 | 0.501409 | 0.5 |
| 2 | 0.75 | 4 | 3.52117 | 3 | 3 | 0.478834 | 1 | 2 | 1.76058 | 0.501839 | 0.5 |
| 2 | 0.95 | 4 | 3.45483 | 3 | 3 | 0.545174 | 1 | 2 | 1.72741 | 0.501647 | 0.5 |
| 3 | 0 | 4.5 | 3.93763 | 4.5 | 3 | 0.374914 | 0 | 2.25 | 1.96881 | 0.335557 | 0.333333 |
| 3 | 0.5 | 4.5 | 3.83382 | 3.21429 | 3 | 0.444117 | 0.857143 | 2.25 | 1.91691 | 0.336866 | 0.333333 |
| 3 | 0.75 | 4.5 | 3.79175 | 3 | 3 | 0.472168 | 1 | 2.25 | 1.89587 | 0.33746 | 0.333333 |
| 3 | 0.95 | 4.5 | 3.68412 | 3 | 3 | 0.543918 | 1 | 2.25 | 1.84206 | 0.335855 | 0.333333 |

At rho = 0 the learners fly less than the theory says can be held. At the three
other levels of patience they fly more than that. From rho = 0.75 on the joint
optimum can be held, and learned traffic stays about halfway between it and
Cournot. The mean index of concentration stays close to 1/n, so the fall in
traffic does not come from one carrier that shrank.

**The control is not at an equilibrium.** The one-period game on the grid of
flights has one equilibrium for each n, and its index is close to zero.

| carriers | equilibria | lowest index | highest index | step of one carrier in the index |
|---|---|---|---|---|
| 2 | 1 | -0.0357143 | -0.0357143 | 0.0607143 |
| 3 | 1 | 0.0214286 | 0.0214286 | 0.0357143 |

The learners at rho = 0 stop far from it. Some carrier there could earn more by
changing its flights, and its learner does not find out. The pilot did not test
why.

**Against the control.** This reading was not in the protocol. It was added after
the results were seen, and no gate reads it. It takes from each cell the cell
with the same learning rate and exploration at rho = 0.

| carriers | rho | mean gap | lowest gap | highest gap | cells above the control | cells below the control | cells |
|---|---|---|---|---|---|---|---|
| 2 | 0.5 | 0.119529 | 0.022158 | 0.210507 | 8 | 0 | 9 |
| 2 | 0.75 | 0.16089 | 0.050796 | 0.24473 | 9 | 0 | 9 |
| 2 | 0.95 | 0.227229 | -0.053803 | 0.405447 | 8 | 1 | 9 |
| 3 | 0.5 | 0.0692031 | 0.01153 | 0.110904 | 8 | 0 | 9 |
| 3 | 0.75 | 0.0972536 | 0.051419 | 0.145447 | 9 | 0 | 9 |
| 3 | 0.95 | 0.169004 | -0.162398 | 0.319081 | 8 | 1 | 9 |

The gap is positive on average, and it does not keep one sign. At rho = 0.95 one
cell for each n is below its control. It is the same cell, with the lowest
learning rate and the least exploration. Some of its runs reached the cap, and
with three carriers most of them did.

**By exploration.** Also added after the fact.

| carriers | visits | rho = 0 | rho = 0.5 | rho = 0.75 | rho = 0.95 |
|---|---|---|---|---|---|
| 2 | 4 | 0.392118 | 0.501332 | 0.533713 | 0.488937 |
| 2 | 9 | 0.305351 | 0.448405 | 0.484341 | 0.544847 |
| 2 | 20 | 0.256364 | 0.362684 | 0.418449 | 0.601738 |
| 3 | 4 | 0.407293 | 0.482106 | 0.489178 | 0.454385 |
| 3 | 9 | 0.374867 | 0.448121 | 0.481286 | 0.561213 |
| 3 | 20 | 0.342581 | 0.402125 | 0.446038 | 0.616155 |

With more exploration the index at rho = 0 falls and the index at rho = 0.95
rises. At rho = 0.5 and 0.75 it falls, as in the control. The part of the
restraint that goes with patience is clearest for the most patient learners that
explored most. The grid does not say where either series would settle with more
exploration still.

**Convergence.**

| runs | share at the cap | largest share of a cell | cells with a run at the cap |
|---|---|---|---|
| 7200 | 0.0148611 | 0.68 | 6 |

Every run at the cap has rho = 0.95, and all but a few have the lowest learning
rate.

## Gate 0

The gate passes. Best-response dynamics reach the Cournot flights from every
starting point.

| carriers | starts | cournot flights per carrier | largest gap | most rounds | passes |
|---|---|---|---|---|---|
| 2 | 20 | 2 | 3.25251e-12 | 21 | passes |
| 3 | 20 | 1.5 | 6.35225e-12 | 28 | passes |

## Gate 1

The gate passes as it was written. In every cell with rho above zero the mean of
the index is positive and its interval excludes zero (`gate_1` in
`reports/theory/learning.json`).

The gate does not settle the question. The control passes the same test: at
rho = 0 the interval is above zero in all nine cells, for both n. This is the
second item of "What would count against". A positive index is not evidence of
coordination for these learners. The sign of the gap to the control would be a
better gate, and in this grid that sign is not the same everywhere.

## Departures from the protocol

- **Running time.** The grid took longer than the 20 minutes it was meant to
  take. Another job used the same processors for part of the run. Neither the
  cap nor the window was shortened, because the overrun was known only when the
  grid had almost finished.

| minutes | processor minutes | processes |
|---|---|---|
| 42.9338 | 246.145 | 10 |

- **A look at the control before the grid.** The code of the report was tried on
  5 seeds from 1,000,000 on, with 0.1 and 0.2 exploratory visits per cell and a
  window of 2,000 periods. Its output, the control included, was seen. The index
  at rho = 0 was already far from zero. Other debugging runs after the protocol,
  with the same kind of seeds, had two carriers at rho = 0.5 and a = 0.15.
  Nothing in the design changed after them.
- **Two readings added after the results**: the gap to the control and the table
  by exploration.
- **A change in the code before the grid.** The learner was made faster. It was
  checked against a plain version in loops, which is now a test.

## What this cannot show

- That the learners coordinate. The pilot did not test whether a carrier that
  leaves is punished, and the control says that restraint appears without a
  reason to coordinate.
- Why the learners at rho = 0 stop short of the one-period equilibrium.
- That tacit coordination works as a substitute for concentration. Traffic and
  congestion delay are lower with the index of concentration almost unchanged,
  but the cause is not identified.
- What other learners, a longer memory, another grid of flights or more
  exploration would do.
- Anything about airlines or about the article. The numbers are round.

## In the study

*Added when the note entered the main line.*

A second pilot followed, with one test: a carrier that leaves for one period
(`docs/notes/learning-punishment-2026-12-22.md`). Its rule closed the work on
carriers that learn, and section 7 of
[Appendix G](../study/appendix-g-discussions-of-the-game.md) carries one
paragraph on both pilots (ADR-0032).

One line of the protocol above was changed on that day, and no other: the link
to Appendix G. When the protocol was written the appendix had three discussions
and the repeated game was its section 5. It now has five, under another file
name, and the repeated game is its section 7.
