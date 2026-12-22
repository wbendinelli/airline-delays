# Carriers that learn: a pilot on the airport stage

Research note. **[Extension]** The reader gets the protocol of a simulation:
its question, its design and the gates it must pass. The protocol was
committed before the grid ran. Everything is simulated at round numbers, not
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

[Appendix G](../study/appendix-g-three-discussions.md), section 5, derives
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
