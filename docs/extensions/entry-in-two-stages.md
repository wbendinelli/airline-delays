# Entry in two stages

This page goes beyond the article. Bendinelli, Bettini & Oliveira (2016,
*Transportation Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001)
has no model of entry and imposes no sign on the incumbents' response. What
follows is an **[Extension]** of the entrant of chapter 9 of the study
([One game for two literatures](../study/09-one-game-for-two-literatures.md)).
It is derived, not estimated. Its prediction is not tested here.

The reader gets the conditions under which a low-cost carrier makes an incumbent
more punctual or less, first when it only threatens a route and then when it
flies it. The two signs can differ for the same rival.

## What the article states

Low-cost entry changes the incumbents' incentives, at the airport (H3a) and on
the route (H3b), and the article gives no direction because the evidence
conflicts (Section 2.4, p. 42). Prince and Simon (2015) find that incumbents'
on-time performance worsens on entry and even on the threat of entry by
Southwest. Bubalo and Gaggero (2015) find the contrary.

Chapter 9 leaves the sign to two numbers it does not explain: what better
scheduling is worth to the incumbent alone, and against the entrant. This page
derives both from demand.

## The set-up

One incumbent serves a route. A low-cost carrier stands at an endpoint city.

**The choice of the incumbent** is effort $`e`$ on punctuality. It costs
$`k e^2/2`$ for the route, whatever the number of passengers, as slack in the
rotation does. Chapter 9 has a cost per passenger. The difference matters: here
an incumbent that expects fewer passengers has less reason to pay.

**Demand** is that of Singh and Vives (1984). The fare of each carrier falls
with its own passengers, and by $`g`$ times the other's, with $`0 < g < 1`$. A
large $`g`$ means close substitutes. The first passenger is worth
$`A_I + v e`$ to the incumbent and $`A_E + \psi v e`$ to the entrant, net of
unit cost. So $`v`$ is what a unit of punctuality is worth, and $`\psi`$ is the
part of it that the entrant's passengers also enjoy. Slack in the incumbent's
own rotation has $`\psi = 0`$. Moving flights out of the peak clears the runway
for everyone and has a larger $`\psi`$.

**The strength of the entrant** is $`t`$, its first passenger's value over the
incumbent's, both at the effort the incumbent keeps with no rival. A low unit
cost makes $`t`$ large. It can pass one. Below $`g/2`$ the entrant cannot sell.

**Two timings.** In the *arrival*, the carrier decides whether to enter, the
incumbent then chooses effort, and the two compete. In the *threat*, the
incumbent commits to its effort first. The carrier sees it and enters if its
profit covers a cost of entry drawn evenly from zero to $`\bar{K}`$.

## Does punctuality keep the entrant out?

That depends on who enjoys it. The incumbent's effort lowers the entrant's
profit if

```math
\psi < \frac{g}{2} \tag{1}
```

and raises it otherwise (`X2-tough`). In the terms of Fudenberg and Tirole
(1984), private punctuality makes the incumbent tough, and punctuality shared
widely enough makes it soft. The line is $`g/(2 - g^2)`$ when the carriers
compete in fares.

The way they compete enters elsewhere. With private effort, the entrant answers
by selling less if they compete in quantities, which adds to the value of effort.
It answers by cutting its fare if they compete in prices, which takes from it
(`X2-strategic`). The lines below are for quantities. In prices the checks cover
the arrival, the order of the lines and the equal rival, with the same pattern.

## The arrival

Take private effort. An entrant on the route does two things to the value of
punctuality. It takes passengers, so the same effort serves fewer of them. And it
gives passengers somewhere to go, so punctuality wins some back. In quantities
the second is larger if

```math
t < \frac{g\,(8 - g^2)}{8} \tag{2}
```

(`X2-entry`; `X2-entry-prices` has the line for prices). **A weak entrant that
sells a close substitute raises the incumbent's punctuality. A strong one lowers
it.** An entrant as strong as the incumbent always lowers it, however close a
substitute it is and whichever way they compete (`X2-equal-rival`). The direction
requires effort to be costly enough for the incumbent's problem to have one
solution, alone and against the entrant. The bound is not the same in quantities
and in prices (`X2-direction`).

## The threat

A threat has the two terms of chapter 9 (`X2-threat-terms`). *Anticipation* is
the response to arrival, weighted by the chance of it. *Deterrence* is the entry
that effort prevents, times what entry would cost. With private effort the second
is positive. The sum is positive if

```math
t < \frac{g\,(8 - g^2)}{4 + g^2} \tag{3}
```

(`X2-threat`). The spread of entry costs drops out. Since $`4 + g^2 < 8`$, the
line in (3) is above the line in (2), and there is always a range between them
(`X2-order`):

| Entrant | On the threat | On the arrival |
|---|---|---|
| weak, below (2) | punctuality rises | rises |
| between (2) and (3) | **rises** | **falls** |
| strong, above (3) | falls | falls |

In the middle range the incumbent is punctual to keep the rival out, and gives
it up once the rival is in. For an equal entrant this happens when $`g`$ is above
0.56 in quantities, and above a value between 0.51 and 0.52 in prices
(`X2-equal-threat`).

**Shared effort changes everything.** If the entrant's passengers enjoy at least
$`g/2`$ of the benefit, threat and arrival both lower effort, for every entrant
that leaves the incumbent some passengers (`X2-shared`). The effort would invite the rival, and serve it once in.

## A worked example

Take $`g = 0.8`$, $`v = 1`$, $`k = 2`$, $`A_I = 9`$, $`\bar{K} = 60`$ and
$`\psi = 0`$. With no rival the incumbent's effort is 3. The lines (2) and (3)
are at 0.736 and 1.269.

| Strength $`t`$ | Effort under the threat | Effort after the arrival |
|---|---|---|
| 0.6 | 3.06 | 3.36 |
| 1 | 3.23 | 2.30 |
| 1.4 | 2.60 | 1.25 |

*`X2.entrants` in `reports/theory/extensions.json`. The effort under the threat
is the global maximum of expected profit, searched numerically.*

![Where the threat and the arrival raise or lower punctuality](../../reports/theory/figures/extension_entry.svg)

*Left: the sign of each response. Right: the effort chosen by the incumbent in
the example. Round numbers, not calibrated.*

## Beside the evidence, with care

**Prince and Simon (2015).** Worse punctuality on the threat and on the arrival
is the third row of the table: a strong entrant. It is also what shared effort
gives. The authors offer two readings of their own, cost cutting for price
competition and differentiation. The mechanism here is neither: the incumbent
saves on punctuality because it has fewer passengers to spread it over.

**The article.** It reports some evidence that a low-cost carrier present at an
endpoint city lowers the odds of delay of the incumbents, and none for the
minutes. For the carrier on the route itself, the coefficient is not significant
or significant only at 10% (Section 4, p. 49; chapter 7 of the study,
[Results and replication](../study/07-results-and-replication.md)). Lower odds
with a rival in the city and little on the route is a pattern that the first two
rows can produce, with entrants near line (2). They are not the only thing that
can produce it. And the article suggests that the response may be a depeaking of
the schedule (Section 4, p. 49). If the entrant's passengers enjoyed much of
that, this game would give the opposite sign.

**The event study.** [The low-cost carrier's arrival as an
event](low-cost-entry-as-an-event.md) looks for these two responses, to the
threat and to the entry, and is inconclusive. It neither supports nor excludes
any row of the table.

## What the page cannot claim

The prediction is not tested. A test needs a measure of the entrant's strength
and of substitution on each route, before the entry. Neither is in the
repository, which has no fares.

Under a threat the checks give the sign of the marginal value of effort, at the
effort kept without a rival. That effort then moves the same way is assumed, not
derived. The example searches the maximum numerically.

The threat works only if effort is a commitment. If the incumbent can revise it
the day the rival arrives, and the rival knows, deterrence disappears and so does
the middle range. Slack in a published timetable is a commitment for a season,
not for longer.

Lines (2) and (3) are for private effort. Line (3) gives the direction of a first
move from the effort with no rival. In the example the chosen effort goes the
same way.

The game has one route, one incumbent and one entrant. Delay from congestion,
the first term of chapter 9's equation, stays outside, although entry changes
that term as well.

## Where to check

- `reports/theory/extensions.md`: the checks whose names start with X2, each with
  the false statement it rejects. Regenerated by `just theory`.
- `src/airline_delays/theory/extensions.py`, functions `route_market` and
  `effort_response`.
- `tests/test_theory_extensions.py` runs every check.

Full references in [the bibliography](../study/bibliography.md).
