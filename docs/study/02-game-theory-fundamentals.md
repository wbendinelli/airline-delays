# Game theory: the fundamentals the model needs

This chapter teaches, from scratch and with airline examples only, the tools
that chapter 3
([03-the-congestion-game.md](03-the-congestion-game.md)) uses
to derive the Stackelberg leader model, and not one more. Whoever reads it
comes away knowing what a game is and how one is described; what a best
response, a dominant strategy and a Nash equilibrium are, in a two-strategy
game in which two airlines decide whether to add a flight to the peak of a
full airport; how the same logic becomes a reaction function when flights are
quantities; what changes when one airline chooses before the other; what
"internalising an externality" means in terms of a game; why the social
planner is the cooperative reference and the Pigouvian toll is the mechanism
that aligns the private with the social; and why internalisation is ordered by
market structure: monopoly, Cournot, Stackelberg leader, atomism. Each section
follows the same order: the definition before the symbol, the intuition before
the algebra, a numerical example after each result, and a sentence on what it
means for Bendinelli, Bettini & Oliveira
(2016, *Transportation Research Part A* 85, 39-52, doi
10.1016/j.tra.2016.01.001), from here on "the article".

The notation is that of chapter 3, so that the reader arrives there fluent.
Every number in this chapter is printed by this repository's code, and "Where
to check" gives its key. The running example has a linear cost, and the
two-strategy game is cut out of the same example, so the two tell the same
story with the same parameters. The standard definitions of game, Nash
equilibrium, Cournot and Stackelberg are those of any strategy course, for
example Besanko et al. (2012); the application to congestion is that of
Brueckner (2002) and Brueckner and Van Dender (2008).

| symbol | name in `src/airline_delays/theory/model.py` | what it is |
|---|---|---|
| $`f_1`$, $`f_2`$ | `f1`, `f2` | flights of airline 1 (the leader, when there is an order) and of airline 2 (the follower) |
| $`F = f_1 + f_2`$ | `F` | total peak traffic |
| $`p`$ | `p` | full price paid by the passenger; perfectly elastic demand in the basic case |
| $`\tau`$ | `tau` | cost per seat without congestion |
| $`s`$ | `s` | seats per aircraft, all sold |
| $`c(F)`$, $`c'`$, $`c''`$ | `c0`, `c1`, `c2` | congestion cost per flight and its derivatives, $`c' > 0`$, $`c'' \ge 0`$ |
| $`\pi_i`$ | n/a | profit of airline $`i`$ |
| $`\lambda = -\partial f_2/\partial f_1`$ | `lam` | how many flights the follower cuts per extra flight of the leader |
| $`\mathrm{MCD} = F\,c'(F)`$ | `tolls.MCD` in `model.json` | marginal congestion damage: the cost that one more flight imposes on all flights |
| $`T_1`$, $`T_2`$ | n/a | tolls per flight that take each airline to the optimum |
| $`F^{*}`$, $`f^{*}`$ | n/a | efficient traffic, and the volume per airline when it is split equally, $`F^{*}/2`$ |
| $`D = (p - \tau)\,s - a`$ | `D` in `linear_closed_forms` | net revenue per flight, less the fixed part of the congestion cost, in the linear case $`c(F) = a + b\,F`$ |

## 1. What a game is

A game is a situation in which each one's outcome depends on everyone's
choices. Describing it takes five pieces: who plays (the **players**); what
each one can choose (the **strategies**); what each one receives in each
combination of choices (the **payoffs**, or gains); who chooses when (the
**order of moves**); and what each one knows at the time of choosing (the
**information**). A market with few firms is a game because each firm's profit
depends on what the others do. That is what separates oligopoly from perfect
competition, in which no one is large enough to affect the rest.

At the congested airport the game is this. The players are two airlines, 1 and
2. Each one's strategy is how many flights to schedule in the peak,
$`f_1`$ and $`f_2`$; total traffic is $`F = f_1 + f_2`$. The payoff is profit,
$`\pi_1`$ and $`\pi_2`$. The order varies with the section: in sections 2 and 3
the two choose at the same time; in section 4 one chooses first and the other
observes and responds. Information is complete: each airline knows the demand,
the costs and the rules of the game, and knows that its rival knows them too.

What links the players is the cost. Each flight yields $`(p - \tau)\,s`$ before
congestion (the full price $`p`$ paid by the passenger minus the cost
$`\tau`$ of a seat, times the $`s`$ seats, all sold) and costs
$`c(F)`$ in congestion, with $`c' > 0`$. The cost of a flight of **mine**
depends on how many flights **you** schedule; that dependence is the
externality of chapter 1, now inside the profit function. The profit of
airline $`i`$ is

```math
\pi_i = (p - \tau)\, s\, f_i - c(F)\, f_i, \qquad F = f_1 + f_2 \tag{2.1}
```

and chapter 3 writes it twice, as equations (3) and (4), one for each airline.
The example that runs through the chapter fixes the primitives below and a
linear congestion cost, $`c(F) = a + b\,F`$, in which $`b`$ is what one more
flight adds to the cost of **each** flight.

| primitive | symbol | value | key in `reports/theory/model.json` |
|---|---|---|---|
| full price paid by the passenger | $`p`$ | 300 | `examples.linear.primitives.p` |
| cost per seat without congestion | $`\tau`$ | 200 | `examples.linear.primitives.tau` |
| seats per aircraft | $`s`$ | 100 | `examples.linear.primitives.s` |
| net revenue per flight before congestion | $`(p - \tau)\,s`$ | 10,000 | `primer.primitives.A` |
| congestion cost per flight | $`c(F) = a + b\,F`$ | $`a`$ of 1,000 and $`b`$ of 100 | `examples.linear.cost.a`, `.b` |
| net revenue per flight less the fixed part of congestion | $`D`$ | 9,000 | `primer.primitives.D` |

The values are stylised, chosen so that the equilibria come out in round
numbers; nothing here was calibrated to Brazilian data.

**What this means for the article.** In the article the players are the
airlines that serve an airport, the strategy is the number of daily flights in
the peak (the variable `dailyflcong` of the estimation panel) and the payoff is
not observed; what is observed is the delay, the $`c(F)`$ of the model, and it
is the delay that Tables 2-7 explain.

## 2. Dominant strategy and Nash equilibrium: the dilemma of peak flights

Before continuous quantities, a two-strategy game. Reduce each airline's
options to two: schedule **22.5** flights in the peak, the volume per airline
that a planner would choose, $`f^{*}`$, or schedule **30**, the volume that
each one chooses on its own in the Cournot equilibrium of section 3. The two
numbers come from the linear example, so that the small game and the large
model tell the same story. The profits of the four combinations come from
(2.1): the margin per flight, $`(p - \tau)\,s - c(F)`$, times the airline's own
flights.

| profit of airline 1, profit of airline 2 | airline 2 flies 22.5 | airline 2 flies 30 |
|---|---|---|
| **airline 1 flies 22.5** | 101,250, 101,250 | 84,375, 112,500 |
| **airline 1 flies 30** | 112,500, 84,375 | 90,000, 90,000 |

What changes from one cell to another is total traffic and, with it, the cost
of each flight:

| cell | $`F`$ | $`c(F)`$ | total profit | keys in `primer.two_by_two.cells` |
|---|---|---|---|---|
| both fly 22.5 | 45 | 5,500 | 202,500 | `low_low.F`, `.c`, `.total_profit` |
| one flies 30, the other 22.5 | 52.5 | 6,250 | 196,875 | `high_low.F`, `.c`, `.total_profit` |
| both fly 30 | 60 | 7,000 | 180,000 | `high_high.F`, `.c`, `.total_profit` |

Three definitions, and the game solves itself. A player's **best response** to
a strategy of the rival is the strategy that maximises its payoff given that
strategy of the rival. A **dominant strategy** is a best response to **every**
strategy of the rival: it is chosen without having to guess what the other will
do. A **Nash equilibrium** is a combination of strategies in which each one is
a best response to the other, so no one gains by deviating alone:

```math
\pi_1(f_1^{N}, f_2^{N}) \ge \pi_1(f_1, f_2^{N}) \;\; \text{for all } f_1, \qquad \pi_2(f_1^{N}, f_2^{N}) \ge \pi_2(f_1^{N}, f_2) \;\; \text{for all } f_2 \tag{2.2}
```

Read the table along the row of airline 1. If airline 2 flies 22.5, airline 1
compares 101,250 (fly 22.5) with 112,500 (fly 30) and chooses 30. If airline 2
flies 30, airline 1 compares 84,375 with 90,000 and chooses 30 again. Flying 30
is dominant. The game is symmetric, and airline 2 reasons in the same way. The
only cell in which the two give a best response to each other is (30, 30), the
Nash equilibrium, with 90,000 for each one. The cooperative cell (22.5, 22.5)
would give 101,250 to each one, and the total profit there, 202,500, is exactly
the welfare of the social optimum. Both prefer cooperation to the equilibrium,
and neither of them can get there alone.

This pattern has a name: **prisoner's dilemma**. The four payoffs of a player
are ordered as temptation, reward, punishment and the loss of the one who
cooperates alone: 112,500 above 101,250, above 90,000, above 84,375. The
externality fits in one line of arithmetic. When an airline goes from 22.5 to
30 flights with its rival standing still, it adds 7.5 flights to the peak and
raises the cost of **each** flight by 750; the rival's 22.5 flights carry
16,875 of that cost, and that is what the rival loses; the deviator gains
11,250 and the total falls by 5,625.

| effect of one airline going from 22.5 to 30 flights, with the rival at 22.5 | value | key in `deviation_from_cooperation` |
|---|---|---|
| flights added to the peak | 7.5 | `extra_flights` |
| additional cost per flight, $`b`$ times the flights added | 750 | `extra_cost_per_flight` |
| gain of the airline that deviates | 11,250 | `gain_to_deviator` |
| loss of the rival, the additional cost times its flights | 16,875 | `loss_to_rival` |
| change in total profit | -5,625 | `change_in_total_profit` |

The deviator counts the gain of 11,250 and does not count the loss of 16,875,
because the loss falls on the other's flights. Each one does this arithmetic,
both deviate, and the result is the 90,000 cell. Congestion is a social
dilemma: the extra flight pays for the one who schedules it and does not pay
for the group.

**What this means for the article.** The dilemma is the mechanism behind the
delay: each airline adds to the peak flights that pay for it and cost everyone.
The positive coefficient of flights in the congested period on
delay, `dailyflcong` in the article, is the $`c' > 0`$ of this table; the
article's question is whether market structure takes the airlines from the Nash
cell towards the cooperative cell.

## 3. Best responses in continuous strategies: Cournot and the reaction function

Now each airline chooses any number of flights, not only two. The best response
of airline $`i`$ to a given $`f_j`$ is the $`f_i`$ that maximises (2.1); the
derivative in $`f_i`$ set equal to zero and divided by $`s`$ gives

```math
p - \tau - \frac{f_i\, c'(F) + c(F)}{s} = 0 \tag{7}
```

which is equation (7) of chapter 3, written there for the follower. Each term
has a name. $`p - \tau`$ is what a seat yields; $`c(F)/s`$ is the congestion
cost per seat of the new flight; and $`f_i\,c'(F)/s`$ is what the new flight
adds to the cost of the **airline's own other flights**. The airline counts
this last term, and does not count $`f_j\,c'`$, what the new flight adds to the
rival's flights. It is the same asymmetry as in the dilemma of section 2, now
in derivatives.

Solved for $`f_i`$, condition (7) is a **reaction function**: for each volume
of the rival, the volume that the airline chooses. Under linear cost,
$`c(F) = a + b\,F`$ and $`c' = b`$, the condition becomes
$`D - b\,(f_1 + f_2) - b\,f_2 = 0`$, and the reaction of airline 2 is

```math
f_2 = \frac{D - b\, f_1}{2b} \tag{2.3}
```

The line has intercept $`D/2b`$, what airline 2 would fly alone, and slope
$`-\tfrac{1}{2}`$: for each extra flight of the rival, the airline cuts half a
flight.

| flights of airline 1, $`f_1`$ | best response of airline 2, $`f_2`$ | what this point is |
|---|---|---|
| 0 | 45 | airline 2 alone: the monopoly volume, `examples.linear.monopoly.F` |
| 22.5 | 33.75 | the response to the efficient volume per airline |
| 30 | 30 | the response to the Cournot volume: it responds to itself |
| 45 | 22.5 | the response to the Stackelberg leader's volume (section 4) |
| 60 | 15 | the response to twice the Cournot volume |
| 90 | 0 | airline 2 leaves the peak: the atomistic traffic, `examples.linear.atomistic.F` |

The table shows what the dilemma of section 2 hid: in the two-option game, 30
was dominant because it is the better of the two responses to any choice of the
rival; in the continuous game, 30 is the exact best response to 30, and only to
it.

The **Cournot equilibrium** is the Nash equilibrium of the continuous game with
simultaneous moves: the pair in which each airline is on its reaction function.
As the two reactions are symmetric, it lies on the diagonal, where
$`f = (D - b\,f)/2b`$, that is $`f = D/3b`$: 30 flights each, 60 in total, with
90,000 of profit for each one. It is the Nash cell of section 2, found again.

![Figure 6. The follower's reaction function and the equilibria (linear example)](../../reports/theory/figures/fig6_reaction_function.svg)

*What to see: the downward-sloping line is the reaction function (2.3) of
airline 2; the second line is the reaction of airline 1 in the simultaneous
game, and the crossing of the two is the Cournot point (30, 30). Also on the
reaction of airline 2 is the Stackelberg point (45, 22.5) of section 4 and, off
it, the symmetric optimum (22.5, 22.5) of section 6, which is no one's best
response. Coordinates in `reports/theory/figures.json`, key `fig6`.*

The slope of the reaction is the central object of chapter 3, and there it is
derived for any cost. Differentiating (7) for airline 2 by the implicit
function theorem,

```math
\frac{\partial f_2}{\partial f_1} = -\,\frac{c' + f_2\, c''}{2c' + f_2\, c''} \equiv -\lambda \tag{8}
```

equation (8) of chapter 3. The parameter $`\lambda`$ is **how many flights the
follower cuts per extra flight of the leader**, and it always lies between one
half and one: $`\lambda`$ is exactly $`\tfrac{1}{2}`$ when the cost is linear,
$`c'' = 0`$, and grows towards 1 the more convex the cost, without getting
there. Example, in the table above: when $`f_1`$ goes from 30 to 45, fifteen
more flights, $`f_2`$ falls from 30 to 22.5, seven and a half fewer flights:
half.

**What this means for the article.** The reaction function is not observed;
what is observed is total traffic and each airline's share of it. The slope is
what makes the airport share a measure of internalisation, and not only of
market power: the term $`f_i\,c'`$ of (7) grows with the airline's own flights,
and the airport share of the largest airline, `maxcthhi` in the article, is the
empirical counterpart of that term.

## 4. Sequential moves: backward induction and the Stackelberg equilibrium

So far the two airlines chose at the same time. In a **sequential game** one
chooses first, the **leader**, and the other observes the choice and responds,
the **follower**. A game like this is solved from back to front, by **backward
induction**: first what the follower will do for **each** possible choice of
the leader, which is the reaction function of section 3; then what the leader
chooses knowing that. The leader does not choose a point; it chooses a point
**on the rival's reaction**.

The leader's profit, with the follower already on its reaction, is
$`\pi_1(f_1) = f_1\,[(p - \tau)\,s - c(f_1 + f_2(f_1))]`$. Under linear cost,
substituting (2.3) gives

```math
\pi_1(f_1) = \frac{f_1\,(D - b\, f_1)}{2} \tag{2.4}
```

a parabola in $`f_1`$ with its maximum at $`f_1 = D/2b`$. The table runs along
it with the four volumes that have already appeared:

| leader's flights, $`f_1`$ | follower's reaction, $`f_2`$ | traffic $`F`$ | leader's profit | follower's profit |
|---|---|---|---|---|
| 22.5 | 33.75 | 56.25 | 75,937.5 | 113,906.25 |
| 30 | 30 | 60 | 90,000 | 90,000 |
| 45 | 22.5 | 67.5 | 101,250 | 50,625 |
| 60 | 15 | 75 | 90,000 | 22,500 |

The leader that flies 30, the Cournot volume, earns 90,000; the one that flies
45 earns 101,250, because it knows that the follower will retreat to 22.5. The
**Stackelberg equilibrium** is that point: $`f_1 = 45`$, $`f_2 = 22.5`$,
$`F = 67.5`$, with profits of 101,250 and 50,625. The **first-mover advantage**
is the difference between the row of 45 and that of 30: the leader earns more
than under Cournot, and the follower, less.

The leader's first-order condition is equation (9) of chapter 3. When
$`\pi_1`$ is differentiated by the chain rule, $`F`$ moves by
$`1 + \partial f_2/\partial f_1`$ per extra flight of the leader, and not by 1:

```math
p - \tau - \frac{1}{s}\left[f_1\, c'(F)\left(1 + \frac{\partial f_2}{\partial f_1}\right) + c(F)\right] = 0 \tag{9}
```

Compare with (7). Where the follower carries $`f_2\,c'`$, the leader carries
$`f_1\,c'\,(1 - \lambda)`$: it counts only the fraction $`1 - \lambda`$ of the
congestion it imposes on its own flights, because it foresees that each flight
it cut would be partly replaced by the follower, the offsetting mechanism of
Daniel and Harback (2008). Under linear cost that fraction is $`\tfrac{1}{2}`$.
Where (7) and (9) hold at the same time, $`f_2\,c' = f_1\,c'\,(1 - \lambda)`$,
and therefore

```math
f_1 = \frac{f_2}{1 - \lambda} \ge 2\, f_2 \tag{2.5}
```

The leader operates at least twice the flights of the follower, exactly twice
under linear cost: 45 against 22.5.

| structure | $`F`$ | welfare | fraction of $`W^{*}`$ lost | keys in `examples.linear` |
|---|---|---|---|---|
| social optimum | 45 | 202,500 | 0 | `social_optimum.F_star`, `.welfare_star` |
| Cournot | 60 | 180,000 | 0.1111 | `cournot.F`, `.welfare`, `.loss_share` |
| Stackelberg | 67.5 | 151,875 | 0.25 | `stackelberg.F`, `.welfare`, `.loss_share` |
| atomistic | 90 | 0 | 1 | `atomistic.F`, `.welfare`, `.loss_share` |

Note the order: Stackelberg loses **more** welfare than Cournot, because the
factor $`1 - \lambda`$ erodes the leader's incentive to hold back flights. The
one that moves first gains for itself and makes the group worse off.

**What this means for the article.** The dominant airline of an airport is the
natural candidate for leader, and the model says that leadership weakens
internalisation without cancelling it: traffic stays below the atomistic
level, but above the Cournot one. This gradation is what Proposition 1 of
chapter 3 formalises. It belongs to the model; the article does not test it.

## 5. Internalising an externality, in terms of a game

To internalise an externality is **to count, in one's own decision, a cost that
is imposed on others**. In terms of a game the definition becomes a comparison
of first-order conditions: how much of the total damage caused by one more
flight enters the arithmetic of the one who decides. The total damage is the
marginal congestion damage,

```math
\mathrm{MCD} \equiv F\, c'(F) \tag{2.6}
```

This is what one more flight adds to the cost of **all** $`F`$ flights, itself
included. It is the $`\mathrm{MEC}`$ of chapter 1 written in the variables of
the model. Each structure counts a fraction of it. The social planner counts
$`F\,c'`$, all of it: this is equation (6) of section 6. The Cournot airline,
and the Stackelberg follower, count $`f_i\,c'`$ in (7), the fraction $`f_i/F`$
of the MCD: its **share** of traffic. The leader counts
$`f_1\,c'\,(1 - \lambda)`$ in (9), the fraction $`(1 - \lambda)\,f_1/F`$: its
share, discounted by the follower's reaction. The atomistic airline, too small
to affect the cost of the others, counts nothing. The monopolist, owner of all
the flights, counts everything.

| who decides | what it counts in $`c'`$ | fraction of the MCD internalised | value in the linear example | key in `primer.internalised_share_of_MCD` |
|---|---|---|---|---|
| social planner, and the monopolist | $`F`$ | 1 | 1 | `monopoly` |
| Cournot airline, under symmetry | $`f_i`$ | $`f_i/F`$ | 0.5 | `cournot_symmetric` |
| follower, at the Stackelberg equilibrium | $`f_2`$ | $`f_2/F`$ | 0.3333 | `stackelberg_follower_at_equilibrium` |
| leader, at the Stackelberg equilibrium | $`f_1\,(1 - \lambda)`$ | $`(1 - \lambda)\,f_1/F`$ | 0.3333 | `stackelberg_leader_at_equilibrium` |
| atomistic airline | nothing | 0 | 0 | `atomistic` |

Two things in the table deserve a pause. First, the rest of the damage is the
**share left out**: 0.5 of the MCD for Cournot, and 0.6667 for the leader and
for the follower at the Stackelberg equilibrium. It says what each airline
ignores where it is. It is not yet the toll, which has to cover what the airline
would leave out at the optimum, where the damage is smaller (section 6). Second,
at the Stackelberg point leader and follower internalise the **same** fraction,
one third, for opposite reasons: the leader flies twice as much and discounts
half; the follower flies half as much and discounts nothing. It is one of the
identities of chapter 3.

**What this means for the article.** Concentration at the more concentrated
endpoint city, `maxcthhi`, is the empirical counterpart of $`f_i/F`$, the
fraction internalised by construction of the model. The article expects a
negative sign on delay from the airport literature, not from this model; the
model shows one reason for that sign, which is not that concentration is good in
itself.

## 6. The social planner and the Pigouvian toll as a mechanism

The **cooperative reference** of a game is what the players would do if they
could decide together and keep to the agreement. Here it is the social planner,
who maximises joint profit $`W = \pi_1 + \pi_2`$: under perfectly elastic
demand consumer surplus is zero, and welfare is the profit of the two airlines.
As $`W`$ depends on the airlines only through $`F`$, there is a single
condition, per seat:

```math
p - \tau - \frac{F\, c'(F) + c(F)}{s} = 0 \tag{6}
```

equation (6) of chapter 3. Compare with (7): where the airline carries
$`f_i\,c'`$, the planner carries $`F\,c'`$, the whole MCD. Under linear cost
efficient traffic is $`F^{*} = D/2b`$: 45 flights, with welfare of 202,500.
Welfare does not say who flies them; the equal split, 22.5 per airline, is the
one this chapter selects. It is the cooperative cell of section 2 and the point
(22.5, 22.5) of Figure 6, which is on no one's reaction, and for that reason no
airline reaches it alone.

The **Pigouvian toll** is the mechanism that turns the cooperative cell into
the equilibrium. Each airline is charged, per flight, exactly the fraction of
the MCD that it does not count, evaluated at the optimum. For the Cournot
airline, which counts only its own share, what is missing is the flights of the
**rival** times $`c'`$: half of the MCD at the symmetric optimum, or 2,250 of
the 4,500 of the linear example. The leader counts less than its share, so its
toll is larger. These two values belong to the equal split. Chapter 3, section 7
([03-the-congestion-game.md](03-the-congestion-game.md)), derives both tolls,
equations (10) and (11), and gives their values.

See the mechanism work in the game of section 2. Charge each flight the Cournot
toll at the optimum, 2,250, and recompute the four cells:

| profit of airline 1, profit of airline 2, with the toll | airline 2 flies 22.5 | airline 2 flies 30 |
|---|---|---|
| **airline 1 flies 22.5** | 50,625, 50,625 | 33,750, 45,000 |
| **airline 1 flies 30** | 45,000, 33,750 | 22,500, 22,500 |

Now, if the rival flies 22.5, flying 22.5 yields 50,625 against 45,000; if the
rival flies 30, flying 22.5 yields 33,750 against 22,500. Flying 22.5 has
become the dominant strategy, and the Nash cell is the cooperative one. The
toll did not destroy value: in each cell, profits plus toll revenue add up to
the total profit of the cell without the toll. In (22.5, 22.5), 101,250 of
profit and 101,250 of revenue restore the 202,500 of the optimum. The toll is a
transfer that changes incentives: the Nash cell changes and the sum does not.

**What this means for the article.** In the Brazil of 2000-2013 there was no
congestion toll; the instrument that reached the saturated airports was that of
quantity, the schedule coordination of Guarulhos and Santos Dumont from 2009
onwards. Without the price mechanism, what can move the airlines from the Nash
cell towards the cooperative one is market structure, and that is what the
article tests.

## 7. The hierarchy of internalisation by market structure

Put sections 5 and 6 together and internalisation falls into order. The toll
that each structure needs is the fraction of the MCD that it does not count,
measured at the optimum, and that fraction depends on who decides and on how the
rival reacts. The values below are those of the equal split.

A monopoly needs no toll and an atomistic airline needs the whole MCD. A
Cournot airline needs half, and a Stackelberg leader needs more than a Cournot
airline and less than an atomistic one: three quarters under linear cost, and
the closer to all of it the more the follower reacts. Figure 7 draws this order
in chapter 3, section 7
([03-the-congestion-game.md](03-the-congestion-game.md)), where the table
beside it gives each toll and its formula.

**[BVD]** This is Proposition 1 of Brueckner and Van Dender (2008), which
chapter 3 derives and states. The economic reading is the one that chapter 1
announced: internalisation is a consequence of size and of structure, not of
virtue. The monopolist internalises everything because every delayed flight is
its own; the atomistic airline nothing, because none is; the Cournot airline
its share; the leader less than its share, because the follower gives back part
of each flight that it cuts. **[here]** The same principle gives the result of
the low-cost entrant of chapter 1: the one that flies more internalises more,
and the one that costs less flies more.

**What this means for the article.** The hierarchy points the same way as the
article's first hypothesis: more concentration at the airport, more
internalisation, less delay. In the model it is tempered by leadership, which
weakens the effect, and redistributed by the entry of a low-cost carrier, which
changes everyone's shares. The article's two low-cost dummies, `lcc` on the
route and `maxalccfu` in the cities of the route, carry this second part, and
the article expects no sign of them (chapter 4).

## 8. Reading map for chapter 3

Chapter 3 derives the model with the numbering of equations (1)-(12) of the
author's undergraduate monograph (USP, 2013) and of Brueckner and Van Dender
(2008). Each tool of this chapter enters there at a precise place.

| tool of this chapter | where chapter 3 uses it |
|---|---|
| players, strategies, payoffs, information (section 1) | the assumptions and the notation; the profit function, equations (1) to (5) |
| best response, dominant strategy, Nash equilibrium (section 2) | the reason why atomistic traffic is twice the efficient one and Cournot lies in the middle: the linear closed forms |
| reaction function and its slope (section 3) | the follower: equation (7), the slope (8), the bounds $`\tfrac{1}{2} \le \lambda < 1`$ and the ratio $`x = f_2\,c''/c'`$ |
| backward induction and Stackelberg (section 4) | the leader: equation (9) and the factor $`1 - \lambda`$; $`f_1 = f_2/(1 - \lambda)`$ |
| internalisation as a fraction of the MCD (section 5) | the tolls (10) and (11); the equal share left out by leader and follower at the Stackelberg equilibrium |
| planner and Pigouvian toll (section 6) | the social optimum, equation (6); Proposition 1 |
| hierarchy by structure (section 7) | the reference cases (Cournot, atomistic, monopoly), Figure 7 and the comparative statics of Figure 8 |
| everything together | inelastic demand, equation (12), where market power is added to internalisation and "Pressuposição 2" (Assumption 2) is born; and the low-cost entrant of "Pressuposição 3" (Assumption 3) |

Three objects are enough to follow chapter 3 without coming back here. The
first is $`\lambda`$, the slope of the reaction with its sign changed:
everything the leader does differently from the follower passes through the
factor $`1 - \lambda`$. The second is $`\mathrm{MCD} = F\,c'`$, the unit in
which every toll is measured. The third is the **fraction** of the MCD that
each structure counts (the share, discounted or not), because it is the source
of Proposition 1, Figure 7 and the article's market structure regressors.

## Scope and next steps

This chapter covers exactly the tools that chapter 3 needs: games with complete
information, simultaneous and sequential moves, Nash equilibrium in pure
strategies, Cournot and Stackelberg, and the Pigouvian toll. Left out are mixed
strategies, repeated games and incomplete information, which the model does not
use. The two-strategy game restricts each airline to two volumes cut out of the
continuous example, and the Nash equilibrium of that game coincides with that
of Cournot because the Cournot volume is a best response to itself and the
efficient volume is a best response to neither volume of that game; Figure 6
shows the two points. The parameters of the example are stylised; nothing here was estimated.

The next step is chapter 3
([03-the-congestion-game.md](03-the-congestion-game.md)), which
derives the model step by step with any congestion cost, proves the bounds of
$`\lambda`$, states Proposition 1, extends the game to inelastic demand and to
the low-cost entrant, and checks each identity
with `src/airline_delays/theory/model.py`. Chapter 4
([04-from-the-model-to-the-hypotheses.md](04-from-the-model-to-the-hypotheses.md))
then says which regressor of the article corresponds to which object of the
model.

## Where to check

The key of each number in the text, in order. All are in
`reports/theory/model.json` unless another file is named:

| Section | What it supports | Where |
|---|---|---|
| 2 | the two volumes, 22.5 and 30 | `primer.two_by_two.strategies.low.volume`, `primer.two_by_two.strategies.high.volume` |
| 2 | the payoff table | `primer.two_by_two.cells`: `low_low`, `low_high`, `high_low`, `high_high`, the first word being the strategy of airline 1; `profit1` and `profit2` in each cell |
| 2 | flying 30 is the best response to both volumes, hence dominant | `primer.two_by_two.best_response_of_airline_1` (`to_low` and `to_high` are `high`), `primer.two_by_two.dominant_strategy` |
| 2 | the Nash cell and the cooperative cell | `primer.two_by_two.nash`, `primer.two_by_two.cooperative` |
| 2 | 202,500 is the welfare of the optimum | `primer.two_by_two.cooperative_total_equals_welfare_star`, `examples.linear.social_optimum.welfare_star` |
| 2 | the order of the four payoffs | `primer.two_by_two.ordering`, `primer.two_by_two.is_prisoners_dilemma` |
| 2 | the arithmetic of the deviation | `primer.two_by_two.deviation_from_cooperation` |
| 3 | the reaction function (2.3), its intercept and slope, and the pairs of the table | `primer.reaction_function`: `expression`, `intercept` (45), `slope` (-0.5), `points` |
| 3 | the Cournot equilibrium: $`D/3b`$, 30 each, 60 in total, 90,000 of profit | `linear_closed_forms.f_cournot`; `examples.linear.cournot`: `f1`, `F`, `profit1` |
| 3 | equation (8) and the bounds of $`\lambda`$ | `reaction_slope`: `expression`, `lambda_linear_cost`, `lambda_lower`, `lambda_upper_exclusive` |
| 4 | the leader's profit along the follower's reaction | `primer.leader_profit_along_reaction` |
| 4 | the Stackelberg equilibrium and its profits | `examples.linear.stackelberg`: `f1`, `f2`, `F`, `profit1`, `profit2` |
| 4 | the leader flies at least twice the follower's flights, (2.5) | `leader_follower.statement` |
| 5 | the marginal congestion damage, (2.6) | `tolls.MCD` |
| 5 | the share left out: 0.5 and 0.6667 | `examples.linear.cournot.T1_over_MCD`; `examples.linear.stackelberg`: `T1_over_MCD`, `T2_over_MCD` |
| 5 | leader and follower internalise the same fraction | identity `T1_equals_T2_at_stackelberg` (chapter 3, section 14) |
| 6 | the efficient traffic, 45, 22.5 per airline, and its welfare | `linear_closed_forms.F_star`; `examples.linear.social_optimum`: `F_star`, `f_star`, `welfare_star` |
| 6 | welfare does not fix the split | `split_welfare_total_only` in `supplementary_checks` |
| 6 | the Cournot toll, 2,250, and the 4,500 it halves | `examples.linear.tolls_at_symmetric_optimum`: `T2_star`, `MCD_star`; `primer.two_by_two.with_toll.toll_per_flight` |
| 6 | the game with the toll: cells, dominant strategy, Nash cell, revenue | `primer.two_by_two.with_toll`: `cells`, `dominant_strategy` (`low`), `nash` (`low_low`), `cells.low_low.total_profit`, `cells.low_low.toll_revenue` |
| 6 | the Nash cell changes and the sum does not | `tests/test_theory.py` |
| 6 | schedule coordination at Guarulhos and Santos Dumont from 2009 | `data/external/slots.csv` |
| 7 | the leader's three quarters under linear cost | `tolls.leader_over_MCD_linear` |
| 7 | the airline that flies more internalises more | `extension_lcc.triopoly.internalised_share` |

- `reports/theory/model.json`: the `primer` block (the 2×2 game with and
  without the toll, the reaction function, the leader's profit along it, the
  internalised fractions) and the `examples.linear` block; the keys `tolls`,
  `reaction_slope`, `leader_follower` and `linear_closed_forms`.
- `src/airline_delays/theory/primer.py`: the code that cuts the games out of
  the closed forms of `src/airline_delays/theory/model.py`;
  `tests/test_theory.py`, class `TestPrimer`, pins down the order of the
  payoffs, the Nash cell with and without the toll and the coincidence with the
  linear example.
- `reports/theory/results.md`, section 9: the two payoff matrices printed by
  the same command.
- `reports/theory/figures.json`, key `fig6`, with the SVG in
  `reports/theory/figures/`; Figure 7 and its key `fig7` are in chapter 3,
  section 7.
- `uv run airline-delays theory` (or `just theory`) regenerates everything in
  about twelve seconds, offline; `uv run pytest -q tests/test_theory.py` runs the
  theory suite.
- Full references in [bibliography.md](bibliography.md).
