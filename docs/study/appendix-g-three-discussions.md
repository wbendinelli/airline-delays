# Appendix G. Beyond the article: three discussions of what the game leaves out

**[Extension]** This appendix goes beyond the article, Bendinelli, Bettini &
Oliveira (2016, *Transportation Research Part A* 85, 39-52, doi
10.1016/j.tra.2016.01.001). The article contains none of what follows.
[Chapter 9](09-one-game-for-two-literatures.md) writes the article's argument
as a game and closes, in its section 9, with a list of what that game leaves
out. This appendix takes three items of the list, adds each one to the game,
and follows what happens to the two effects of concentration: the airport
effect of H1 and the route effect of H2. The reader leaves with a set of
statements, the condition under which each holds, and a method that can be run
again.

The statements were first written by language models, in sessions held on
2026-12-22. Each is kept only because a computer-algebra check proves it, and
each check carries a false neighbour that the same test rejects. Nothing here
is estimated, nothing is a test of the article, and no statement says that an
airport, a route or an airline behaves this way. Where this appendix and the
article differ, the article stands.

## 1. What is taken up, and what is not

| Item of chapter 9, section 9 | Here | Checks |
|---|---|---|
| 1. Airlines are alike | section 3 | names that start with D1 |
| 2. The value of a passenger is fixed | discussed, not carried here (section 6) | none |
| 3. The levels do not coincide exactly | discussed, not carried here (section 6) | none |
| 4. Effort is not observed, and schedules are not chosen | section 4 | names that start with D4 |
| 5. There is no entry decision and no time | section 5, for time; entry stays open | names that start with D5 |

A check keeps the number of its item. The notation is chapter 9's: $`M`$ is
what a flight is worth with no traffic, $`\beta + \theta`$ what one more
flight takes from every flight, $`\delta`$ the delay a flight adds, $`v`$ and
$`k`$ the value and the cost of on-time effort, and $`\phi\sigma\omega`$ what
relative effort is worth on a passenger who would leave. $`H_a`$ and $`H_r`$
are concentration at the airport and on the route.

## 2. The method in brief

**Three runs a discussion.** An opening run proposes up to three statements.
A second model reviews them without seeing the result of the algebra, may add
two of its own, and leaves a question. A closing run sees both sheets and the
report of the algebra, and writes a final sheet of up to four statements. The
opening and the closing ran on Claude Opus 5.6 and the review on Claude Sonnet
5.6. No run votes.

**A fixed form for every statement.** The object, the claim as a formula, the
assumptions, the case in which the addition is switched off and the game of
chapter 9 returns, and a neighbouring statement that is false.

**Algebra decides.** A third model, Claude Fable 5.2, wrote the brief of each
discussion and one sympy test for each statement, and proposed no statement.
A statement is kept if the test derives its claim, recovers chapter 9 in the
switched-off case and rejects the false neighbour.

**From the sheets to this appendix.** The statements were then written again
as checks of `src/airline_delays/theory/discussions.py`, in the form of
chapter 9: each starts from a profit function, derives its first-order
conditions, and carries a control. A statement entered only where the check
proves it in symbols. Where a session's test had relied on a search over
numeric points, the statement was proved in symbols, narrowed to what is
proved, or left out. Section 6 lists what was left out.

**Who chose what.** The first author of the article asked for the discussions
and for this appendix, and set two rules: nothing may contradict the article,
and what goes beyond it is labelled. The agenda is chapter 9's list. The
primitives of each addition, the equilibrium concept and the functional forms
were fixed by the model that wrote the briefs, following chapter 9: one
period and Nash where the question allows it, linear demand and congestion,
quadratic costs. He wrote none of the statements. A choice of primitives
shapes what can be found, and the statements answer the questions as posed
here.

The division of roles follows Gottweis et al. (2026), whose system has agents
that generate, critique and refine hypotheses. The rule that a checker decides,
and not a model, follows the pairing of a language model with a systematic
evaluator in Romera-Paredes et al. (2023) and with a symbolic engine in Trinh
et al. (2024). Those systems are far larger than three runs and a test. What
is kept from them is the division of labour. The protocol, as it was fixed
before any model ran, and the record of every statement are in
`docs/notes/discussions-2026-12-22.md`.

## 3. Airlines that are not alike

*Chapter 9: "Concentration rises in this game only because there are fewer
airlines. It can also rise because one airline grows at the expense of
another, and then the result changes."*

**The addition.** At the airport, airline $`i`$ is worth $`M + g_i`$ a flight,
and the $`g_i`$ add to zero, so the mean value stays at $`M`$. On the route,
airline $`j`$ has the passenger share $`w_j`$, and a passenger who meets a
delay redistributes in proportion to the shares, so that airline $`j`$ loses
$`1 - w_j`$ of that flow. With equal airlines this is chapter 9. The indices
$`HHI_a`$ and $`HHI_r`$ now differ from $`1/n`$ and $`1/m`$.

**On the route, the index is exact.** The effort the average passenger meets
is

```math
\bar e = \frac{v + \phi\sigma\omega\,(1 - HHI_r)}{k} \tag{G.1}
```

for any shares (`D1-route-index`). The route term of chapter 9 holds with the
index in the place of $`1/m`$.

**At the airport, it is not.** While all airlines fly, traffic is that of
equal airlines, and the index is $`1/n + (n + 1)^2 G_2/(nM)^2`$, where $`G_2`$
is the sum of the squared $`g_i`$. The formula of chapter 9 read at that index
understates congestion delay by

```math
\frac{\delta M\,(n\,HHI_a - 1)}{(\beta + \theta)(n + 1)(1 + HHI_a)} \tag{G.2}
```

which is positive when the airlines differ and rises with the index at a given
number of airlines (`D1-airport-gap`). In this game the route effect is a
statement about the index, and the airport effect a statement about the number
of airlines.

**Airline by airline, the dividing line is the index.** The delay of airline
$`j`$ less the delay of the average passenger is
$`\phi\sigma\omega\,(w_j - HHI_r)/k`$. An airline with a share between $`1/m`$
and $`HHI_r`$ is later than the average airline and earlier than the average
passenger (`D1-carrier`).

**Inequality and number pull apart.** Let the same airlines have on the route
the shares they have at the airport. More inequality at a given number of
airlines raises the delay of the average passenger, by
$`\phi\sigma\omega\,(n + 1)^2/(k\,(nM)^2)`$ for each unit of $`G_2`$: traffic
does not move and effort falls, while all fly (`D1-inequality`). Fewer airlines move both
terms, and the sign is the open one of chapter 9.

**Exit through inequality brings no relief.** With two airlines worth
$`M + g`$ and $`M - g`$ a flight, the weaker one stops flying at $`g = M/3`$.
Up to there traffic does not move, and past it traffic grows with $`g`$. A
single airline reached this way never has less congestion than the two equal
ones, while the single airline of chapter 9 has less (`D1-exit`).

![Congestion delay against the index with three unequal airlines, and total flights of two airlines as the gap between them grows](../../reports/theory/figures/discussion_unequal.svg)

*Figure G.1. **[Extension]** Left: three airlines worth $`M + g`$, $`M`$ and
$`M - g`$ a flight; the falling line is the formula of chapter 9 read at the
index. Right: two airlines worth $`M + g`$ and $`M - g`$. Chapter 9's round
numbers, not calibrated and not estimated.*

| gap | HHI | congestion delay | formula at the index | understated by |
|---|---|---|---|---|
| 0 | 0.333333 | 2.25 | 2.25 | 0 |
| 1 | 0.358025 | 2.25 | 2.20909 | 0.0409091 |
| 2 | 0.432099 | 2.25 | 2.09483 | 0.155172 |
| 2.5 | 0.487654 | 2.25 | 2.0166 | 0.233402 |

*`D1.three_carriers_at_the_airport` in `reports/theory/discussions.json`. Three
airlines worth $`M + g`$, $`M`$ and $`M - g`$ a flight; the first column is
$`g`$.*

| gap | flights of the weaker | traffic | HHI | congestion delay |
|---|---|---|---|---|
| 0 | 2 | 4 | 0.5 | 2 |
| 2 | 1 | 4 | 0.625 | 2 |
| 4 | 0 | 4 | 1 | 2 |
| 6 | 0 | 4.5 | 1 | 2.25 |
| 8 | 0 | 5 | 1 | 2.5 |
| 12 | 0 | 6 | 1 | 3 |

*`D1.two_carriers_and_the_exit`. The single airline of chapter 9 flies
3.*

**What the field has.** Airlines of unequal size at a congested airport are an
established subject: Brueckner (2002) and Brueckner and Van Dender (2008) are
the references of chapter 3, and Salant, Switzer and Reynolds (1983) is the
reference for what a change of structure does in a game in quantities. The
statements above are placed beside that literature, not claimed to be new to
it.

**Open.** Exit with more than two airlines. Airlines that differ in the cost
or in the value of effort. A stage in which passenger shares are chosen.

## 4. A schedule can be padded

*Chapter 9: "An airline can also be on time by publishing a longer flight
time. The article names this limit of its measure (Section 3.3, p. 46), and
the game does not remove it."*

**The addition.** Besides effort $`e`$, an airline chooses a buffer $`p`$, the
time it adds to the published flight time. The buffer costs the airline
$`\kappa_p p^2/2`$ a passenger, and the passenger gives up $`\lambda p`$ for
the longer trip, with $`\lambda < v`$. Delay is measured against the published
time. With congestion delay $`D`$, measured delay is $`D - e - p`$ and the
time a passenger really loses is $`D - e`$. Two rules of measurement are
compared: an early flight is credited, or nothing is credited beyond on time.

**The measure moves more than the time lost.** When an early flight is
credited, route concentration raises measured delay

```math
1 + \frac{k}{\kappa_p} \tag{G.3}
```

times as much as the time really lost (`D4-measure`). The published time is
shorter on concentrated routes. Congestion moves both delays one for one.

**The airport effect can move to the timetable.** With no credit beyond on
time there is a band of congestion delay, from $`\lambda/k`$ up to what the
free choice would absorb, in which measured delay is zero. There, airport
concentration lowers the time really lost by $`k/(k + \kappa_p)`$ of its
effect on $`D`$, and all of it is in the published time (`D4-airport`). Below
the band effort alone removes the delay. Above it the whole effect shows in
both delays.

**The route effect has a starting point.** Under the same rule, route
concentration moves no delay and no published time up to

```math
H_r = 1 + \frac{v - k\,(\lambda + \kappa_p D)/(k + \kappa_p)}{\phi\sigma\omega} \tag{G.4}
```

and moves them at the rates of (G.3) above it (`D4-cutoff`). The buffer raises
that level. It need not lie between 0 and 1: where congestion is high every route
shows the effect, and where it is low none does.

**With a random delay no sign changes.** Let delay also have a random part,
with a positive density at the published time, and let an early flight earn no
credit. Where the buffer is positive, both delays rise with route
concentration and with congestion. The factor (G.3) is multiplied by the probability that a
flight is recorded late (`D4-random`). Route concentration shows more in
measured delay than in time lost only where that probability exceeds
$`\kappa_p/(k + \kappa_p)`$.

![Measured delay and time really lost against route concentration, and against congestion delay](../../reports/theory/figures/discussion_buffer.svg)

*Figure G.2. **[Extension]** Left: an early flight is credited. Right: no
credit beyond on time, on a route with $`H_r`$ of
0.5; in the shaded band a change in congestion moves the
published time and no measured delay. Round numbers, not calibrated and not
estimated.*

| route concentration | effort | buffer | time lost | measured delay |
|---|---|---|---|---|
| 0.25 | 1.1875 | 0.53125 | 0.8125 | 0.28125 |
| 0.5 | 0.875 | 0.375 | 1.125 | 0.75 |
| 0.75 | 0.5625 | 0.21875 | 1.4375 | 1.21875 |
| 1 | 0.25 | 0.0625 | 1.75 | 1.6875 |

*`D4.an_early_flight_is_credited`, with congestion delay of
2.*

| congestion delay | region | effort | buffer | time lost | measured delay |
|---|---|---|---|---|---|
| 0.0625 | effort alone | 0.0625 | 0 | 0 | 0 |
| 0.125 | effort alone | 0.125 | 0 | 0 | 0 |
| 0.5 | published time | 0.375 | 0.125 | 0.125 | 0 |
| 1 | published time | 0.708333 | 0.291667 | 0.291667 | 0 |
| 1.25 | published time | 0.875 | 0.375 | 0.375 | 0 |
| 1.5 | both delays | 0.875 | 0.375 | 0.625 | 0.25 |
| 2 | both delays | 0.875 | 0.375 | 1.125 | 0.75 |

*`D4.no_credit_beyond_on_time`, on a route with $`H_r`$ of
0.5.*

**What the field has.** Brueckner, Czerny and Gaggero (2021a) model the
airline's choice of schedule buffers when a delay propagates from one flight
to the next, and Brueckner, Czerny and Gaggero (2021b) give a version with
discrete shocks and closed forms. Eufrásio, Eller and Oliveira (2021),
discussed in [chapter 8](08-reception.md), study the scheduling strategies of
Brazilian airlines. The statements above add a buffer to the game of chapter 9
and ask one narrower question: what the buffer does to the two effects of
concentration as a statistic records them.

**Open.** The size of each effect, which needs a distribution of delay. Entry,
which lowers both concentrations at once. A buffer that also moves flights or
fares.

## 5. The game played again

*Chapter 9: "There is no entry decision and no time. The entrant arrives or
does not, and the incumbents respond once."*

**The addition.** Each stage is repeated for ever, and an airline weighs the
next period by $`\rho`$, between 0 and 1. The airlines of a stage hold one
common action. An airline that leaves it earns its best reply once and the
one-period outcome ever after. Among the common actions that no one gains by
leaving, they hold the one they prefer: the fewest flights, the lowest effort.
This is a selection, fixed by hand, and the statements depend on it.

**On the route, patience removes the effect at one half.** The effort that is
held is

```math
e = \frac{v + (1 - 2\rho)\,\phi\sigma\omega\,(1 - H_r)}{k} \tag{G.5}
```

for $`\rho`$ below one half, and $`v/k`$ from one half on (`D5-route`). Delay
rises with $`H_r`$ at $`1 - 2\rho`$ of the one-period rate. The patience that
removes the route effect is the same for any number of airlines.

**At the airport, it depends on concentration.** The airlines hold the joint
optimum from

```math
\rho = \frac{(1 + H_a)^2}{1 + 6H_a + H_a^2} \tag{G.6}
```

on, and the airport effect is gone. Below that level, delay falls with
$`H_a`$ faster than in one period if and only if

```math
\rho < \frac{(1 + H_a)^2\,(1 - 4H_a + H_a^2)}{(1 - H_a)^2\,(1 + H_a^2)} \tag{G.7}
```

(`D5-airport`). With six airlines or more, patience always makes the effect
steeper. With four or five it makes it steeper and then flatter. With two or
three any patience makes it flatter.

**At one half, entry raises delay.** One more airline, at the airport and on
the route, adds traffic and adds effort. Patience removes the second: the gain in effort is
$`\phi\sigma\omega\,(1 - 2\rho)/(k\,m\,(m + 1))`$. At $`\rho = 1/2`$ it is
zero and the gain in traffic is positive for any number of airlines, so there
entry raises delay, where in one period its sign is open (`D5-entry`).

![The effort that is held against the weight of the next period, and the regions in which patience makes the airport effect steeper or flatter](../../reports/theory/figures/discussion_repeated.svg)

*Figure G.3. **[Extension]** Left: the lowest effort that can be held. Right:
the airport effect against its one-period value, by airport concentration and
by the weight of the next period. Chapter 9's round numbers, not calibrated
and not estimated.*

| rho | effort two carriers | effort four carriers | share of the one period slope |
|---|---|---|---|
| 0 | 0.875 | 1.1875 | 1 |
| 0.25 | 0.5625 | 0.71875 | 0.5 |
| 0.5 | 0.25 | 0.25 | 0 |

*`D5.route` in `reports/theory/discussions.json`.*

| carriers | airport concentration | steeper than one period below | joint optimum from | below the joint optimum |
|---|---|---|---|---|
| 2 | 0.5 | 0 | 0.529412 | flatter at any patience |
| 3 | 0.333333 | 0 | 0.571429 | flatter at any patience |
| 4 | 0.25 | 0.163399 | 0.609756 | steeper, then flatter |
| 5 | 0.2 | 0.519231 | 0.642857 | steeper, then flatter |
| 6 | 0.166667 | 0.671233 | 0.671233 | steeper at any patience |
| 7 | 0.142857 | 0.695652 | 0.695652 | steeper at any patience |
| 8 | 0.125 | 0.716814 | 0.716814 | steeper at any patience |

*`D5.airport`. The fourth column is (G.6). The third is the smaller of (G.6) and
(G.7), and zero where (G.7) is negative.*

**What the field has.** Coordination among airlines that meet in many markets
is an empirical literature. Evans and Kessides (1994) find higher fares on
routes whose airlines meet on many other routes. Prince and Simon (2009) find
that such contact goes with more delay, more so on more concentrated routes,
with an effect that fades on the most concentrated. Ciliberto and Williams
(2014) estimate conduct as a function of it.
The game here has one airport and one route and no contact across markets, so
it does not speak to those findings.

**Open.** Punishments other than the return to the one-period outcome. An
entrant that does not join the agreement. Agreements that span the airport and
the route.

## 6. What was discussed and is not here

**The value of a passenger (item 2).** The session let the value of a retained
passenger be the margin of the route, which falls as airlines enter. Its four
final statements passed their tests. They extend a check the repository
already has, `V-erosion`, and belong beside it. They are not carried into this
appendix.

**A route has two airports (item 3).** The session put a delay at each end of
a route. Three of its final statements are new to the repository and the
fourth is a corollary of one of its checks. The work whose title is closest,
Brueckner (2005), was not read in full. The session waits for that reading.

**From the three that are here.** One final statement of the discussion on
time is left out: that pooling the airport and the route agreements lowers
delay. Its test found the pooled optimum by search on a grid, and it needs the
weight of a route in an airline's profit, which the game does not name. The
statement on entry is narrower than the session's, which claimed a level of
patience below one half from which entry raises delay; the check proves the
case of one half. The statement on random delay is proved for any
distribution with a positive density at the published time, through the two
first-order conditions; the session's numeric example with a skewed
distribution is not carried.

The record lists every statement of the five sessions with its label.

## 7. What the discussions added, and what they did not

The counts below are for the five sessions and come from the record.

| What | Count |
|---|---|
| Statements of the opening runs, all passing their tests | 15 |
| Statements added by the reviewers, all passing | 10 |
| Statements of the final sheets, all passing | 20 |
| Of the 20, new to the repository | 19 |
| Of the 19, saying something the opening run had not claimed | 11 |
| Verdicts of the reviewers on opening statements, all `holds` | 15 |
| Statements that algebra rejected | 0 |

- **No error was caught.** Every statement passed, and the reviewers said
  `holds` every time. The review was not seen catching an error.
- **The larger count of the final sheets is the size of the form.** A final
  sheet has four places and an opening sheet three.
- **No run asked one model alone for a second pass.** The eleven statements
  that go beyond the opening run cannot be credited to the discussion as
  against a second pass.
- **H3 stays without a sign.** Four of the five sessions list the entry of a
  low-cost airline among what stayed open. Chapter 9 leaves that sign free,
  and so does this appendix.

The same method was also pointed at the repository's own sentences. Four runs
read the 74 statements of chapter 9's game and of its three extensions,
looking for a point inside the declared assumptions at which a sentence does
not hold as written. Algebra reproduced 20 distinct findings, and 17 of them count by
the rule fixed in advance, on 16 checks. In each, the check was right and the
sentence left out a condition that the code imposes. The sentences were
corrected on 2026-12-22 and no result changed (`CHANGELOG.md`). This is the
use of the method in which an error was caught.

## 8. What a symbolic check does not certify

- That the assumptions fit an airport, a route or an airline.
- The choice of equilibrium. The repeated game of section 5 has one rule of
  punishment and one rule of selection, both fixed by hand.
- Welfare. No statement here is about it.
- Novelty in the literature. "New" means new to this repository. The works of
  the field were read by title and abstract, and 12 of 25 by title only.
- Independence. Every model is a Claude model, and the model that wrote the
  briefs also chose the primitives and wrote the tests.
- Variance. Each role ran once in each session.

## Where to check

- `reports/theory/discussions.md`: the assumptions, every check with the false
  statement it rejects, the closed forms and the full tables. Regenerated by
  `just theory`.
- `reports/theory/discussions.json`: `checks`, `expressions`, and the
  illustrations `D1`, `D4` and `D5`.
- `src/airline_delays/theory/discussions.py`: the three additions.
  `tests/test_theory_discussions.py` runs every check and compares the tables
  of this page with the report.
- `docs/notes/discussions-2026-12-22.md`: the protocol, every statement of the
  five sessions with its label, what departed from the protocol, and which
  statement became which check.
- `DECISIONS.md`, ADR-0029: the rule under which a statement first written by
  a model enters the repository.

Full references in [bibliography.md](bibliography.md).
