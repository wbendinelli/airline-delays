# One toll, a toll per carrier, or slots

This page goes beyond the article. Bendinelli, Bettini & Oliveira (2016,
*Transportation Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001)
estimates no toll and compares no instruments. What follows is an
**[Extension]** of the airport stage of chapter 9
([One game for two literatures](../study/09-one-game-for-two-literatures.md))
and of the leader and follower of chapter 3
([The congestion game](../study/03-the-congestion-game.md)). It is derived, not
estimated, and illustrative: the repository's record of Brazilian slots has two
rows and its record of capacity has one.

The reader gets the single toll that restores efficient traffic, what it gets
wrong, and why traded slots need not know who is large.

## What the article states

If dominant airlines internalise their own congestion, tolls would be
unnecessary, or necessary only at the less dominated airports (Section 2.1,
p. 40). No congestion toll had been implemented in Brazil. Slots had, at
Congonhas, by historical right with a use-it-or-lose-it rule and some preference
for new entrants (Section 3.1, p. 42).

## The set-up

A flight costs every flight at the airport $`\theta`$ in congestion. Efficient
traffic is $`F^{*}`$, and the marginal damage there is $`\theta F^{*}`$. An
airline leaves out the part that falls on others. Three instruments can correct
that: a toll for each airline, one toll for all, or a fixed number of slots.

Sections 1 and 2 follow chapter 3: airlines alike and fares given. Section 3
makes the airlines unequal.

## 1. The two-thirds toll

**The claim holds in the leader and follower game.** With linear congestion cost,
one toll of two thirds of the marginal damage, equal for the leader and the
follower, restores efficient traffic (`X3-two-thirds`):

```math
T = \tfrac{2}{3}\,\theta F^{*} \tag{1}
```

The reason is short. Under any single toll the leader flies two thirds of the
traffic and the follower one third. The follower counts all of its own share, a
third. The leader counts half of its own, because the follower refills half of
what it withholds, and half of two thirds is again a third. Both leave out the
same two thirds (`X3-two-thirds-why`).

Three conditions come with it.

**The damage is the one at efficient traffic.** Measured at the untaxed airport,
the same toll is 4/9 of the damage. Charging two thirds of the damage seen before
the toll would cut traffic to 3/4 of the efficient level (`X3-two-thirds-base`).

**Someone leads.** If the two airlines move together the toll is one half, not
two thirds (`X3-together`). A regulator that charges one half where there is a
leader ends with traffic 1.125 times the efficient level.

**Congestion cost is linear and fares are given.** With a convex cost the share is

```math
\frac{2 + x}{3 + x}, \qquad x = \frac{f_2\,c''}{c'} \tag{2}
```

which is two thirds at $`x = 0`$, larger when the cost is convex and always below
one (`X3-curved-cost`). With sloping demand the toll falls to
$`(2\theta - \beta)F^{*}/3`$, since market power already holds flights back
(`X3-sloping-demand`).

The tolls of chapter 3, three quarters for the leader and one half for the
follower, reach the same total with equal flights. The single toll reaches it
with flights of two to one (`X3-two-tolls`).

## 2. The general rule

With $`m`$ leaders, $`k`$ followers and linear cost, the single toll is
(`X3-order-of-moves`)

```math
T = \theta F^{*}\left(1 - \frac{1}{N}\right), \qquad N = (m + 1)(k + 1) - 1 \tag{3}
```

$`N`$ is the number of airlines moving together that would fly the same
traffic. Without followers it is the number of airlines, and the toll is
$`(n - 1)/n`$ of the damage. One leader and one follower count as three.

| Airport | Toll over $`\theta F^{*}`$ |
|---|---|
| two airlines that move together | 0.5 |
| a leader and a follower | 0.667 |
| a leader and two followers | 0.8 |
| two leaders and a follower | 0.8 |

*`X3.single_toll_over_damage` in `reports/theory/extensions.json`.*

## 3. When airlines are unequal

Let airline $`i`$ have routes of its own, on which its flights lose value at the
rate $`\gamma`$ as it adds more. Some airlines have better routes and should fly
more, so who flies now matters. All choose at the same time.

**A toll per airline** gets everything right:

```math
T_i = \theta\,(F^{*} - f_i^{*}) \tag{4}
```

The larger the airline, the lower its toll (`X3-by-carrier`), because it already
counts more. That is H1.

**A single toll** of $`(n - 1)/n`$ of the damage is the average of those tolls and
gets the total right, however unequal the airlines (`X3-single-total`). It gets
the split wrong. It overcharges the large, which then fly too little, and
undercharges the small (`X3-single-split`). The loss is

```math
\frac{\gamma}{2}\left(\frac{\theta}{\gamma + \theta}\right)^2 F^{*2}\left(\mathrm{HHI}^{*} - \frac{1}{n}\right) \tag{5}
```

(`X3-single-loss`). It is zero when airlines are alike and grows with
concentration at the efficient allocation. **The more concentrated the airport,
the more it costs to charge everyone the same.**

**Slots that can be traded** also get everything right, at one price for all, the
full damage $`\theta F^{*}`$ (`X3-slots`). This looks like a contradiction. Equal
tolls fail and an equal price works. The difference is that slots fix the total.
An airline that gives up a slot does not reduce delay, because another airline
uses it. So nobody internalises, large or small, and nobody needs a discount for
it. Brueckner (2009) makes the comparison for airlines with market power; see
[chapter 1](../study/01-the-economics-of-congestion.md).

**Slots by historical right, not traded,** fix the total and lose
$`\gamma/2`$ times the sum of the squared gaps between what each airline holds
and what it should fly (`X3-history`).

## A worked example

Three airlines whose efficient flights are 5, 3 and 1, with
$`\theta = \gamma = 1`$.

| Instrument | Charge per flight | Flights | Total | Loss |
|---|---|---|---|---|
| none | 0 | 5.2, 4.2, 3.2 | 12.6 | 16.12 |
| toll per airline | 4, 6, 8 | 5, 3, 1 | 9 | 0 |
| traded slots | 9 | 5, 3, 1 | 9 | 0 |
| single toll | 6 | 4, 3, 2 | 9 | 1 |
| slots by history, not traded | 0 | 3.71, 3, 2.29 | 9 | 1.65 |

*`X3.outcomes` and `X3.charges`. History is each airline's share of the untaxed
traffic.*

Most of the gain comes from the total. The single toll loses about 1% of the best
welfare, a proportion that belongs to the example.

![Flights and charges under each instrument](../../reports/theory/figures/extension_instruments.svg)

*Left: who flies. Right: what each flight pays. Round numbers, not calibrated.*

## 4. What each instrument needs, and what it leaves

| Instrument | What the regulator must know | What happens to H1 |
|---|---|---|
| toll per airline | the damage and each airline's flights | stays; the toll adds what is missing |
| single toll | the damage, the number of airlines, and who leads | stays; the toll ignores its differences |
| traded slots | the efficient total | goes quiet |

**Information.** Announced as a rule, $`\theta`$ times the flights of the others,
the toll per airline needs no efficient total and no demand (`X3-rule`). A single
toll announced as a rule restrains too much. The rule has its own weakness: with
a leader and equal costs, total traffic is right and the leader takes all of it
(`X3-rule-leader`).

**The dominant airline.** Under a toll it still counts the delay of its own
flights. With a binding number of slots that term is zero (`X3-quiet`). There,
airport concentration has no effect on delay through the number of flights.
Miranda and Oliveira (2018) find that internalisation in Brazil intensifies with
the concentration of slots, with some evidence of schedule padding ([chapter 8](../study/08-reception.md)). That margin is not in the game.

**Who gets the slots.** Traded slots end in the same hands whoever held them
first. The rent does not: 81 in the example goes to the airport under an auction
and to the incumbents under historical right. And fixing the total settles only
the first term of chapter 9's delay equation. Delay still rises with
concentration on the route (`X3-route`). Two ways to hand out the same slots give
the same congestion and can leave a route with one airline or three. That is H2,
and no instrument on this page sees it.

**Recommendation of the model.** Between these three, traded slots ask least of
the regulator when airlines are unequal. That rests on a slot market in which
nobody has power.

## What the page cannot claim

Nothing here values an instrument for a Brazilian airport. $`\theta`$, $`\gamma`$
and $`F^{*}`$ are not estimated. `data/external/slots.csv` dates changes at
Guarulhos and Santos Dumont in 2009, and `data/external/capacity.csv` has one
limit, for Congonhas. The first file and the article do not list the same
airports. The article names Congonhas as the only coordinated one and calls Guarulhos
schedules facilitated (Section 3.1, pp. 42 to 43). The file has no row
for it.

An airline with power over the slot price could hoard. In the game no one gains
from an idle slot (`X3-slots-used`), because no one has that power. Demand is
known: chapter 1 shows how uncertainty separates price from quantity. The results
on unequal airlines are checked for two, three and four of them, with fares given
and no leader.

## Where to check

- `reports/theory/extensions.md`: the checks whose names start with X3, each with
  the false statement it rejects. Regenerated by `just theory`.
- `src/airline_delays/theory/extensions.py`, functions `one_toll`,
  `one_toll_curved` and `carriers_apart`.
- `tests/test_theory_extensions.py` runs every check.

Full references in [the bibliography](../study/bibliography.md).
