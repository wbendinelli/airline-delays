# One game for two literatures

The article has no formal model. This chapter writes one for it, after the
fact. The game below was written after the estimates of Bendinelli, Bettini &
Oliveira (2016, *Transportation Research Part A* 85, 39-52, doi
10.1016/j.tra.2016.01.001) were published. It is exposition, not a test.
Nothing in it is estimated, and its parameters are not identified from the
data. From here on, "the article".

What the reader gets is the article's argument with its moving parts visible.
The article joins two literatures: one says that concentration at the airport
reduces delay, the other that concentration on the route increases it. It
states this in words and in one figure (article, Section 2 and Fig. 1). The
chapter turns those words into two choices by an airline, how many flights to
put in the peak and how much effort to spend on keeping the schedule, and
into one equation for delay. By the end, the reader knows which assumption
delivers each hypothesis, why the two can hold at once, why the article could
leave the sign of low-cost entry open, and what the game does not explain.

Every statement carries a mark. **[Article]** is what the article says,
paraphrased, with section and page. **[Formalisation]** is the article's
statement written as part of the game. **[Extension]** goes beyond the
article. Names in code type, such as `H1-sign`, are checks: a program derives
the statement from a profit function and must reject a neighbouring false
statement put through the same test. The derivations and the checks are in
`reports/theory/unified.md`.

This is not the game of chapter 3
([03-the-congestion-game.md](03-the-congestion-game.md)). That one has a
leader and a follower at one airport and no decision about quality. It comes
from Brueckner and Van Dender (2008), which the article does not cite, and it
speaks to the airport alone. The game here is simpler at the airport, where
the airlines move together, and it adds the route.

## 1. What the article says in words

**[Article]** Two literatures ask what makes an airline keep its schedule. The
first looks at the airport. An airline that dominates an airport delays its
own flights when it adds one more, so it has a reason to manage congestion
that a small airline lacks (Section 2.1, p. 40). The second looks at the
route. On-time performance is a dimension of quality, Suzuki (2000) finds that
it moves market share through the passengers' own experience of delay, and
concentration weakens the reason to supply it (Section 2.2, p. 41).

Each literature leaves something out. The first, since Brueckner (2002), has
treated the routes out of an airport as alike, so that one representative
route stands for the airport. The second carries no airport concentration in
its equations, which sets the airport's effect to zero. The article drops both
restrictions. It lets internalisation work in parallel with the management of
quality and puts the two concentrations in one equation, each with the reading
its own literature gives it (Section 2.3, pp. 41 to 42).

The hypotheses follow.

| Hypothesis | What it says | Direction | Where |
|---|---|---|---|
| H1 | concentration at the airport strengthens the incentive to internalise congestion | less delay | Section 2.1, p. 40 |
| H2 | concentration on the route weakens the incentive to be on time | more delay | Section 2.2, p. 41 |
| H3 | low-cost entry changes the incumbents' incentive to reduce delay: H3a, to internalise at the airport; H3b, to supply quality | none imposed | Section 2.4, p. 42 |

One more passage matters for what follows. The article says that a flight is
seldom delayed by another flight of its own route. It waits behind flights of
other routes, because all the routes of a city share the same terminal area,
so delay has a part that belongs to the route and a part that belongs to the
city (Section 3.3, p. 45). That sentence is the delay equation of this chapter
in words.

## 2. The game

**The players** are airlines. At the airport there are $`n`$ of them. On a
given route there are $`m`$. Airlines are alike, but routes are not: the
number that serves a route need not be the number that serves the airport.

**The choices** are two. Each airline chooses how many flights to operate in
the congested period at the airport, and how much effort $`e`$ to spend on
keeping the schedule on each route. Effort stands for everything that buys
punctuality and costs money, such as slack in the rotation or spare crews.

**Delay** on route $`r`$ out of airport $`a`$ is

```math
d_{r} = \delta F_a - e_{r} \tag{9.1}
```

where $`F_a`$ is the total number of flights in the congested period and
$`\delta`$ is the delay each of them adds to every flight. The first term is
common to all the routes of the airport. The second belongs to the route.

**Concentration** is measured, as in the article, by the Herfindahl-Hirschman
index. With airlines alike, it is $`H_a = 1/n`$ at the airport and
$`H_r = 1/m`$ on the route.

**The solution** is a Nash equilibrium in one period with complete
information: each airline does the best it can given what the others do.

Three things are the formalisation's own and not the article's: that airlines
are symmetric, that demand and congestion are linear, and that there is one
period. They buy closed forms. Section 8 says what they cost.

## 3. The airport: H1

Let $`M`$ be the net value of the first flight, $`\beta`$ the rate at which
more flights lower the fare, and $`\theta`$ the cost that one flight's
congestion imposes on each flight at the airport. An airline with $`f_i`$
flights earns

```math
\pi_i = f_i\,\big(M - (\beta + \theta)\,F_a\big) \tag{9.2}
```

One more flight costs it three things. It bears the average congestion cost
$`\theta F_a`$. It lowers the fare on its own flights, by $`\beta f_i`$. And it
delays its own flights, at a cost of $`\theta f_i`$. The third is
internalisation. The damage the flight does to everyone is $`\theta F_a`$, so
the part the airline takes into account is its own share:

```math
\frac{\theta f_i}{\theta F_a} = \frac{f_i}{F_a} = H_a \tag{9.3}
```

**[Formalisation]** This is H1 in one line (`H1-share`). The article says that
airport concentration raises the incentive to internalise. In the game the
internalised share of congestion **is** airport concentration. An airline with
the airport to itself takes all of it into account. One of many takes almost
none.

Adding up the conditions of the $`n`$ airlines gives total traffic:

```math
F_a = \frac{M}{(\beta + \theta)(1 + H_a)} \tag{9.4}
```

Traffic falls as concentration rises, and delay falls with it (`H1-traffic`,
`H1-sign`). The regressor is `maxcthhi`, and the sign H1 gives it is negative.

**[Extension]** The fall in traffic has two causes, and the article does not
separate them. The term $`\beta f_i`$, market power, also restrains flights.
How much of the reduction is internalisation has no single answer, because it
depends on which cause is counted first (`X-decomposition`). In the
illustration of `reports/theory/unified.md`, with two airlines, it is 0.4 if
internalisation is counted last and 0.6 if it is counted first. The sign does
not depend on this. The size of a coefficient cannot be read as pure
internalisation inside this game, and the game says nothing about how the
split falls in the data.

## 4. The route: H2

On the route, a passenger pays $`v`$ for a unit of punctuality, and effort
costs $`k e^2/2`$ per passenger. If that were all, every airline would choose
effort $`v/k`$ whatever the number of its rivals (`X-reference-passenger`).
Concentration would not matter.

What makes it matter is the channel the article takes from Suzuki (2000).
Passengers who meet a delay reconsider the airline. Suppose they spread evenly
over the $`m`$ airlines of the route. A share $`1/m`$ comes back to the same
airline and a share $`(m-1)/m = 1 - H_r`$ leaves. An airline that is more
punctual than its rivals keeps more of them. Let $`\sigma`$ be how strongly
relative effort moves that flow, $`\omega`$ what a retained passenger is worth
and $`\phi`$ the discount on it. Effort is then

```math
e_r = \frac{v + \phi\,\sigma\,\omega\,(1 - H_r)}{k} \tag{9.5}
```

**[Formalisation]** Effort falls and delay rises as the route becomes more
concentrated, at the constant rate $`\phi\sigma\omega/k`$ (`H2-effort`,
`H2-sign`). This is H2. The regressor is `rthhi`, and the sign is positive. On
a monopoly route nobody can leave, so the airline supplies only the
punctuality that passengers pay for in the fare (`H2-monopoly`). The relation
is a straight line, as in equation (1) of the article (p. 44).

**[Extension]** H2 does not follow from H1, nor from market power alone. Take
the channel away and pay for effort per station instead of per passenger: the
airline with more passengers spreads the cost over more of them, and
concentration then **raises** effort, provided effort is costly enough for the
airline's problem to have a maximum (`X-reference-station`). This is a
reference case, not a claim about airlines. It shows that H2 rests on
passengers who can leave, which is the article's own ground for it, and that
the second hypothesis has to come from the second literature.

## 5. One equation for both

Put (9.4) and (9.5) in (9.1):

```math
d_r = \frac{\delta M}{(\beta + \theta)(1 + H_a)} - \frac{v + \phi\,\sigma\,\omega\,(1 - H_r)}{k} \tag{9.6}
```

**[Formalisation]** The same word, concentration, enters twice with opposite
effects. At the airport it reduces delay, on the route it increases it, and
neither effect needs the other to be absent (`S23-parallel`). That is the
unifying step of the article's Section 2.3.

Equation (9.6) treats the two choices apart. They could be linked, because
effort changes what a flight is worth and so how many flights an airline
wants. The check solves that version too, with one profit function for both
choices. The airport effect keeps its sign wherever there is traffic, and the
route effect is reinforced. What is lost is the straight line in $`H_r`$.

**What symmetry hides.** **[Formalisation]** Suppose, as the airport
literature does, that every route has the concentration of its airport,
$`H_r = H_a = H`$. Equation (9.6) then has one slope:

```math
\frac{\phi\,\sigma\,\omega}{k} - \frac{\delta M}{(\beta + \theta)(1 + H)^2} \tag{9.7}
```

It is the route effect less the size of the airport effect, and a regression
on $`H`$ sees only the balance (`S23-symmetry`). It is negative at low
concentration and positive at high concentration, and the change of sign can
fall inside the range of the index (`S23-either-sign`). Under symmetry, a
study that finds a small effect of concentration cannot tell two weak forces
from two strong ones that offset each other. Without symmetry the two can be
told apart, because concentration on the route and at the airport move
separately.

## 6. What happens when one concentration is left out

The article runs this experiment. Its Table 4 estimates the model with both
concentrations and then drops one at a time.

![The two channels of the game, and Table 4 with both concentrations and with one at a time](../../reports/theory/figures/unified_two_concentrations.svg)

*Top: delay in the game as each concentration changes, at round numbers that
are not calibrated. Bottom: the coefficients of Table 4 of the article, 2SGMM,
published (filled) and re-estimated in this repository (hollow), with 95%
intervals. The published values are read from `reports/replication/results.json`
and collected in `estimates.table4` of `reports/theory/unified.json`.*

| Regressor | Both in, column (1) | Alone | Change |
|---|---|---|---|
| `maxcthhi`, airport | -1.5144 [0.529] \*\*\* | -1.1549 [0.482] \*\*, column (2) | +0.3595 |
| `rthhi`, route | 0.8192 [0.412] \*\* | 0.4247 [0.383], no star, column (3) | -0.3945 |

(article, Table 4; standard errors in brackets; the change is
`estimates.table4_changes`.)

**[Article]** The two rows are not alike. The airport coefficient keeps its
sign and two stars without the route variable, and the article calls the
internalisation result notably insensitive to leaving out the competition
variables (Section 5, p. 50). The route coefficient loses its stars without the
airport variable. The article reads this as a negative bias from omitting
airport concentration, given that the two concentrations are positively
correlated, and warns that leaving out a concentration variable can lead to a
false negative (Section 5, p. 50). The published correlation is 0.48 (article,
Table 2).

So **the route coefficient is the one that needs the airport term beside it**.
A study of route competition that ignores the airport is the one at risk of
missing its own effect.

**[Formalisation]** The direction is what (9.6) leads one to expect. Let the
true coefficients be $`a < 0`$ at the airport and $`b > 0`$ on the route, with
variances $`V_a`$ and $`V_r`$ and covariance $`C > 0`$. A regression on one of
them alone gives

```math
a + b\,\frac{C}{V_a} \quad \text{at the airport}, \qquad b + a\,\frac{C}{V_r} \quad \text{on the route} \tag{9.8}
```

Each moves against its own sign (`S5-short`). **[Extension]** Either can even
pass zero, but not both in the same data (`S5-one-reversal`).

Three cautions. The change between the columns is not tested, in the article
or here, and it is of the size of the standard errors. The formula is for a
simple regression, while Table 4 is estimated by 2SGMM with fixed effects and
controls, so what it offers is a direction. And the formula does not explain
the asymmetry: it says that both coefficients move, not that only one loses
its stars.

## 7. The low-cost entrant: H3

**[Article]** H3 is about the incumbents. The article measures it with two
variables: `maxalccfu`, a low-cost carrier present in one of the endpoint
cities, whether or not it flies the route, and `lcc`, a low-cost carrier on
the route itself. It imposes no sign, because the evidence conflicts. Prince
and Simon (2015) find that entry raises the incumbents' delays, since price
competition makes them cut costs. Bubalo and Gaggero (2015) find the contrary
(Section 2.4, p. 42).

### The airport side, H3a

**[Formalisation]** Suppose that with a low-cost carrier in the city the
incumbents move flights out of the congested period. Write $`x`$ for what they
move, as a share of all the flights in that period, the entrant's included. The
article suggests this reading: a depeaking of the incumbents' schedule, or
better management of the network (Section 4, p. 49). Delay becomes

```math
d_r = \delta\,(1 - x)\,F_a - e_r \tag{9.9}
```

The response sits in the airport term, so it reaches every route of the city,
including those the entrant does not fly (`H3a-spillover`). This holds by
construction. It restates the spillover of the article's title and does not
explain it.

What the game adds is the balance. Entry does two things at once. It lowers
airport concentration, from $`H_0`$ to $`H_1`$, which weakens internalisation
and raises delay. It also triggers the response $`x`$, which lowers delay. On
a route the entrant does not fly, the two cancel when

```math
x = \frac{H_0 - H_1}{1 + H_0} \tag{9.10}
```

Below that value delay still rises, but by less than it would without the
response (`H3a-moderation`). In the illustration, entry that takes the airport
from two equal airlines to three needs a response of 0.111 to leave delay
where it was (`illustration.entry.full_offset_response`).

This is the article's apparent paradox, that airlines internalise more when
they dominate an airport and keep internalising when a low-cost carrier
challenges that dominance (Section 6, p. 51). In (9.9) there is no
contradiction, because the two statements are about two factors of the same
term. `maxcthhi` follows $`F_a`$ and `maxalccfu` follows $`x`$. The article's
own words for the second are a moderating effect on the loss of
internalisation (Section 4, p. 49).

### Why the sign is open

**[Formalisation]** The article attributes the response to incumbents that
adjust their schedules in anticipation of price competition (Section 6,
p. 51). Say a unit of better scheduling is worth $`b_M`$ to the incumbent
while the entrant is off the route and $`b_D`$ once it is on it, that the
entrant arrives with probability $`P`$, and that scheduling costs
$`k_s s^2/2`$. Compared with a city that has no low-cost carrier, the
incumbent changes its schedule by

```math
\frac{P\,(b_D - b_M)}{k_s} \tag{9.11}
```

The sign is that of $`b_D - b_M`$, and nothing in the game settles it
(`H3a-free-sign`). If punctuality is worth more against a cheaper rival, the
response is positive and delay falls. If the price war makes punctuality
worth less, the response is negative and delay rises, which is the
cost-cutting reading of Prince and Simon (2015). The two findings the article
sets against each other are two values of one difference. That is a reason to
impose no sign and let the data speak.

**[Extension]** If better scheduling also makes entry less likely, a second
term appears, deterrence, and it pushes towards more punctuality
(`X-deterrence`). The article does not claim this motive for its incumbents.

### The route side, H3b

**[Formalisation]** Entry on the route may change what passengers pay for
punctuality, $`v`$, and what a retained passenger is worth, $`\omega`$. Delay
on the route moves with both, and without a sign for them there is none for
H3b (`H3b-free-sign`). The game has nothing more to say, and the article finds
little to explain: the coefficient of `lcc` is either not significant or
significant only at 10% (Section 4, p. 49).

## 8. The signs beside the estimates

The article's Table 3, column (2), is the 2SGMM on the odds of delay with
19,419 observations. The re-estimate of this repository uses 20,450
(`estimates.n_obs_published`, `estimates.n_obs_reestimated`).

| Regressor | Hypothesis | Term in the game | Sign in the game | Published (article, Table 3) | Re-estimated |
|---|---|---|---|---|---|
| `maxcthhi` | H1 | $`\delta F_a`$ through $`H_a`$ | negative | -1.5144 [0.527] \*\*\* | -1.4839 [0.521] |
| `rthhi` | H2 | $`e_r`$ through $`H_r`$ | positive | 0.8192 [0.410] \*\* | 0.9028 [0.399] |
| `maxalccfu` | H3a | $`x`$ | none imposed | -0.4234 [0.179] \*\* | -0.4417 [0.187] |
| `lcc` | H3b | a shift in $`e_r`$ | none imposed | -0.0412 [0.072] | -0.0013 [0.070] |

*Read from `estimates.table3_column_2` of `reports/theory/unified.json`.
Standard errors in brackets. The article prints this specification twice, in
Table 3 and in column (1) of Table 4, and its standard errors differ in the
third decimal between the two (0.527 and 0.529 at the airport, 0.410 and 0.412
on the route). Each table of this chapter quotes its own.*

The two signs the game gives are the two signs the article finds. That is not
evidence for the game. It was written to have those signs, from hypotheses
that had them, after the estimates were known. The estimates support H1 and
H2, which is the article's conclusion, and the game shows one set of
assumptions under which H1 and H2 are true together.

The negative `maxalccfu` corresponds to a positive $`x`$. The article calls it
some evidence, because it appears in the odds of a delay and not in its
length: the coefficient has no star in the equations in minutes (Section 4,
p. 49). The game has a single measure of delay and cannot tell the two apart.

## 9. What the game leaves out

**Airlines are alike.** Concentration rises in this game only because there
are fewer airlines. It can also rise because one airline grows at the expense
of another, and then the result changes. With two unequal airlines, the index
rises with the inequality and total traffic stays where it was (`X-unequal`).
The larger airline internalises more, as H1 says, and the smaller one less.
Chapter 3 has a case of the same kind: its Stackelberg duopoly is more
concentrated than its Cournot duopoly, with an index of 0.556 against 0.50,
and flies more, 67.5 against 60 (`duopolies_of_chapter_3`). H1 is a statement
about an incentive. That it lowers total delay needs more than the index, and
here it is symmetry that provides it.

**The value of a passenger is fixed.** If $`\omega`$ fell as rivals enter, the
route effect could lose its single direction. The game holds $`\omega`$
constant because H2 has one direction. This is an assumption made to match the
hypothesis, not a result.

**The levels do not coincide exactly.** The game has one airport. The article
measures concentration by city and takes the more concentrated of the two
endpoints (Section 3.3, p. 45). The article also controls for the route's own
flights, in congested and uncongested hours, while the traffic of (9.4) is
that of the whole airport.

**Effort is not observed, and schedules are not chosen.** An airline can also
be on time by publishing a longer flight time. The article names this limit of
its measure (Section 3.3, p. 46), and the game does not remove it.

**There is no entry decision and no time.** The entrant arrives or does not,
and the incumbents respond once. The parameters $`\delta`$, $`\theta`$,
$`\sigma`$, $`\omega`$ and $`x`$ have no estimates, and the coefficients of
the article are not estimates of them.

## 10. Checking the chapter against the article

The article prevails over this chapter wherever the two differ. The table
records the comparison, hypothesis by hypothesis.

| Item | The article | The game | Same direction |
|---|---|---|---|
| H1 | airport concentration, stronger incentive to internalise | internalised share equal to $`H_a`$; delay falls | yes |
| H2 | route concentration, weaker incentive to be on time | effort falls in $`H_r`$; delay rises | yes |
| Section 2.3 | no route symmetry, both effects in parallel | $`H_a`$ and $`H_r`$ separate in (9.6) | yes |
| H3, H3a, H3b | effects on the incumbents, no sign imposed | the incumbents' response, sign open in (9.11) | yes |
| Spillover | entry benefits routes not entered | the response is common to the city's routes | yes, by construction |
| Moderation | entry erodes internalisation, presence moderates the loss | two factors of the same term in (9.9) | yes |
| Table 4 | internalisation insensitive to omission, route coefficient not | both move; the asymmetry is reported, not explained | no conflict |

## Scope and next steps

Two consequences of the airport stage go beyond the article and have pages of
their own: how much concentration would be efficient and what toll would
replace it
([efficient concentration and the toll](../extensions/efficient-concentration-and-the-toll.md)),
and the prediction that H1 should be stronger where congestion is higher
([internalisation and the level of congestion](../extensions/internalisation-and-the-level-of-congestion.md)).
Neither is tested.

The five items of section 9 are taken up in
[Appendix G](appendix-g-discussions-of-the-game.md), also beyond the article:
airlines that are not alike, the value of a retained passenger, a route with
two endpoints, a schedule that can be padded, and the game played again.
Language models wrote its statements first, and each is kept because a check
proves it.

The article dropped an assumption on each side and let the two literatures
meet in one equation. In the game they are not in conflict: they describe two
terms of the same delay.

## Where to check

- The article, Sections 2.1 to 2.4 and Fig. 1 (the hypotheses), 3.3 (the
  equation and the variables), 4 (the reading of the results), 5 (Table 4)
  and 6 (the paradox).
- `reports/theory/unified.md`: assumptions, derivations, the checks with their
  controls, and the illustration. Regenerated by `just theory`.
- `reports/theory/unified.json`: `checks`, `expressions`, `illustration`,
  `estimates` and `duopolies_of_chapter_3`.
- `src/airline_delays/theory/unified.py`: the game.
  `tests/test_theory_unified.py` runs every check.
- `reports/replication/results.json`, `table3` and `table4`: the published and
  the re-estimated coefficients.

Full references in [bibliography.md](bibliography.md).
