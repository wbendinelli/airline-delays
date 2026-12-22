# Carriers and a fringe

This page goes beyond the article. Bendinelli, Bettini & Oliveira (2016,
*Transportation Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001)
has no fringe of small airlines and no model of one. What follows is an
**[Extension]** of the airport stage of the game in chapter 9 of the study
([One game for two literatures](../study/09-one-game-for-two-literatures.md)).
It is derived, not estimated, and it is not a test of the article.

The reader gets one number that says how far concentration can lower delay: the
part of a withheld flight that small airlines put back. With it, the airport of
chapter 9, the atomistic airport and the leader and follower of chapter 3 are
three points of the same formula.

## What the article states

The article's first hypothesis is that concentration at the airport strengthens
the incentive to internalise congestion (H1, Section 2.1, p. 40). It also
records the evidence on the other side: Daniel and Harback (2008), among
others, find no internalisation (Section 2.1, p. 41). The page leaves the
article there, and asks what in the structure of an airport would make each
side right.

The reason for doubt is Daniel (1995). If a dominant airline withholds a
flight, small airlines may fly in its place, and the restraint buys nothing.
Brueckner and Van Dender (2008) put both views in one framework.

## The set-up

There are $`m`$ dominant airlines, all alike. A flight is worth
$`M - (\beta + \theta)F`$, where $`F`$ is total traffic, $`\beta`$ the slope of
demand and $`\theta`$ the congestion cost that one flight imposes on each
flight. This is chapter 9. Beside them stands a fringe of airlines so small that
each takes the fare and the delay as given. The fringe supplies more flights
when a flight is worth more:

```math
R = s\,\big(M - (\beta + \theta)F\big) \tag{1}
```

The slope $`s`$ is the primitive. The dominant airlines choose at the same time
as each other, before the fringe, and foresee its answer. If one of them
withholds a flight, the fringe puts back

```math
r = \frac{E}{1 + E}, \qquad E = s\,(\beta + \theta) \tag{2}
```

of it (`X1-refill`). Call $`r`$ the **refill**. It is zero when the fringe
cannot supply and approaches one when its supply is perfectly elastic.

## Traffic and internalisation

```math
F = \frac{M}{\beta + \theta}\left(1 - \frac{1 - r}{m + 1}\right) \tag{3}
```

The first factor is atomistic traffic. The bracket is what the dominant airlines
take off it, and the refill scales it down one for one (`X1-traffic`). A
dominant airline flies $`M/((\beta + \theta)(m + 1))`$ whatever the refill. The
fringe changes the airport by what it adds, not by what it makes the others do
(`X1-flights`).

How much of the congestion is internalised? In chapter 9 an airline takes into
account its share of traffic, $`f_i/F`$. Here it takes into account

```math
(1 - r)\,\frac{f_i}{F} = \frac{1 - r}{m + r} \tag{4}
```

(`X1-internalised`). The share of the airline still matters. It is multiplied
by the part of its restraint that survives. Flights of the fringe internalise
nothing.

**H1 holds in this airport and loses size with the refill.** At $`r`$ near one,
an airline can hold a large share and have almost no reason to restrain itself.

## The special cases

| Case | Values | What comes out | Check |
|---|---|---|---|
| Chapter 9 | $`r = 0`$ | traffic and internalised share of chapter 9 | `X1-no-fringe` |
| The atomistic airport | $`r \to 1`$ | atomistic traffic; nothing is internalised, though each dominant airline still holds $`1/(m + 1)`$ of traffic | `X1-elastic-fringe` |
| Chapter 3, leader and follower | $`m = 1`$, $`r = 1/2`$ | the same flights for each, with given fares and with sloping demand | `X1-stackelberg` |

The third needs a word. The follower of chapter 3 is not atomistic, since it
counts the delay of its own flights. But under linear cost its reaction is that
of a fringe with $`E = 1`$, and the leader cares only about the reaction. The
refill is the $`\lambda`$ of that chapter, also when the congestion cost is
curved (`X1-lambda`).

## When does concentration lower delay?

The index of concentration can rise for three reasons. They do different things
to traffic, and so to delay.

**Fewer airlines: yes.** With fewer dominant airlines traffic falls, at a rate
proportional to $`1 - r`$ (`X1-number`). With a perfectly elastic fringe it does
not move.

**More unequal airlines: no.** Spread the dominant airlines around the same
average value, and the index rises while traffic stays where it was, as long as
all of them still fly (`X1-unequal`). If one of two equal airlines becomes
better, or the stronger of two, and the other does not change, the index and
traffic rise together (`X1-stronger`). There concentration comes with more
delay, because what raised it also raised the flights.

**A merger: it depends on what it saves.** Two of the $`m`$ dominant airlines
become one, and each flight of the merged airline is worth $`\Sigma`$ more.
Traffic falls if

```math
\Sigma < \frac{M(1 - r)}{m + 1} \tag{5}
```

and rises if the saving is larger (`X1-merger`). The comparison holds up to a
saving of $`M(1 - r)`$: below it the other airlines and the fringe still fly. The
right side of (5) is what a flight earned before the merger. An elastic fringe brings it near zero, so there a small
saving is enough for the merger to raise traffic. At the threshold itself the
index rises by twice the square of a partner's share and no flight moves
(`X1-merger-index`).

Would the airlines merge? With no saving, only if they are the last two
(`X1-merger-pays`). This is the loss from merging that Salant, Switzer and
Reynolds (1983) study. With three or more, a merger that pays needs a saving,
and the saving that makes it pay is always smaller than the one in (5). There
are mergers that pay and lower traffic, and mergers that pay and raise it.

## A worked example

Take chapter 9's round numbers, $`M = 12`$ and $`\beta = \theta = 1`$.
Atomistic traffic is 6.

| Dominant airlines | Refill | Traffic | HHI | Internalised by each |
|---|---|---|---|---|
| 1 | 0 | 3 | 1 | 1 |
| 1 | 0.5 | 4.5 | 0.444 | 0.333 |
| 1 | 0.9 | 5.7 | 0.277 | 0.053 |
| 4 | 0 | 4.8 | 0.25 | 0.25 |
| 1 | 1 | 6 | 0.25 | 0 |

*`X1.airports` in `reports/theory/extensions.json`.*

The last two rows have the same index. In one, four equal airlines each
internalise a quarter of the congestion. In the other, one airline holds half
the airport beside a perfectly elastic fringe and internalises none.

Now let two of three dominant airlines merge and save 2 per flight.

| Refill | Traffic before | Traffic after | HHI before | HHI after |
|---|---|---|---|---|
| 0 | 4.5 | 4.33 | 0.333 | 0.527 |
| 0.5 | 5.25 | 5.33 | 0.245 | 0.453 |

*`X1.merger_of_two_out_of_three`.*

The same merger lowers traffic at one airport and raises it at the other. The
index rises at both.

![Traffic by number of dominant carriers and refill, and the effect of a merger](../../reports/theory/figures/extension_fringe.svg)

*Left: traffic as a share of the atomistic level. Right: a merger of two of
three dominant carriers, by the saving it brings. Round numbers, not calibrated.*

## If the dominant airlines do not foresee the fringe

The timing is an assumption. If the dominant airlines take the flights of the
fringe as given, traffic is lower than in (3), and the two limits are the same
(`X1-simultaneous`). One difference is worth keeping. Suppose fringe flights
cost $`z`$ more, and supply is perfectly elastic. Each dominant airline then
keeps the share $`z/(M - z)`$ of traffic and takes it into account in full, but
traffic is $`(M - z)/(\beta + \theta)`$ for any number of them with which the
fringe still flies, $`z < M/(m + 1)`$ (`X1-pinned`). Internalisation is there, and
delay does not respond to it.

## What the page cannot claim

It says nothing about which airport is which. The refill of a Brazilian airport
is not measured here, and neither is the supply slope behind it. A refill needs
spare capacity: where runway slots bind, there is nothing to put back.

It does not reinterpret the article's coefficient on airport concentration. That
estimate is negative, which in this game is what a refill well below one would
give, and it is also what other mechanisms would give. The game compares numbers
of flights. The article notes that airlines also manage delay by the way they
spread flights (Section 2.1, p. 41, note 4), a margin that is absent here.

The dominant airlines are alike except where a check says otherwise, the results
on unequal airlines are checked for two and for three of them, and demand,
congestion and the fringe's supply are linear. Every result is for an equilibrium
in which all the dominant airlines and the fringe fly.

## Where to check

- `reports/theory/extensions.md`: the checks whose names start with X1, each with
  the false statement it rejects, and the full tables. Regenerated by
  `just theory`.
- `src/airline_delays/theory/extensions.py`, functions `fringe_stage`,
  `simultaneous_fringe` and `merger`.
- `tests/test_theory_extensions.py` runs every check.

Full references in [the bibliography](../study/bibliography.md).
