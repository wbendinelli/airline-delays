# The congestion game: a Stackelberg leader, derived step by step

This is chapter 3 of the study, the centre of Part II. Whoever reads it
comes out able to derive, from an airline's profit to the toll that corrects
congestion, a standard model of the airport literature that Bendinelli,
Bettini & Oliveira (2016, *Transportation Research Part A* 85, 39-52, doi
10.1016/j.tra.2016.01.001) join to the literature on the route; from here on,
"the article". It is not the article's own model. The article has no formal
model: it takes its first hypothesis, internalisation at the airport, from the
line that starts with Daniel (1995) and Brueckner (2002) (article, Section
2.1). The game is set out here as background to that hypothesis and as an
**[Extension]** of it. It is the model of section 4 of the author's
undergraduate monograph (USP, 2013), cited as an outside document and called
"the monograph"; it follows Brueckner and Van Dender (2008), which the article
does not cite, and, in the reference cases, Brueckner (2002), which it does.
Chapter 2
([02-game-theory-fundamentals.md](02-game-theory-fundamentals.md))
teaches the concepts this chapter uses (best response, Nash equilibrium,
Cournot, Stackelberg, backward induction and Pigouvian toll) with the same
notation; chapter 4
([04-from-the-model-to-the-hypotheses.md](04-from-the-model-to-the-hypotheses.md))
takes the objects derived here to the article's regressors.

Three labels say whose each statement is: **[BVD]**, a result of Brueckner and
Van Dender (2008) restated; **[monograph]**, what the monograph states, quoted
literally when it is a formal statement; **[here]**, what this repository's
derivation adds. Equations (1)-(12) keep the monograph's numbering. Every
algebraic identity is checked by `sympy` and pinned by a test (section 14);
every number is printed by the same code, with its key in the table that
carries it or in "Where to check", and none is recomputed in prose.

## 1. What the model asks

Two airlines share the peak hour of a crowded airport. Each extra flight
that one of them schedules delays every flight of that hour, its own and its
rival's, and the delay costs passenger time, fuel and crew on standby. The
model's question is who pays that cost at the moment the airline decides how
many flights to operate.

The planner would say: the airline should pay the damage that the extra
flight imposes on all the flights at the airport. The airline counts only a
part, and the part depends on how many flights are its own and on how the
rival reacts. Whoever flies half of the peak suffers, in its own delays,
half of the damage it causes; it counts that half and ignores the other.
Whoever knows that the rival will occupy the space it frees counts even
less. A monopolist counts everything; an airline too small to move
congestion counts nothing. That is why the answer depends on market
structure, and the model compares four (monopoly, simultaneous duopoly
(Cournot), sequential duopoly (Stackelberg) and atomistic behaviour) by the
fraction of the marginal damage that each one leaves out of account. Measured
at the efficient allocation, that fraction is the toll per flight that would
take it there.

**Intuition box.** *Marginal congestion damage is a tax that nobody
collects. Whoever flies a lot in the peak already pays part of it in its own
delays and therefore restrains itself; whoever flies little pays almost none
of it and schedules as if the airport were empty. The efficient toll charges
each one exactly the part it does not pay.*

**What this means for the article.** The article tests whether the
concentration of an airport in few airlines reduces delays, which is the
sign of internalisation, and whether a low-cost carrier alters that effect;
the passage from the objects of this chapter to those regressors is chapter
4 ([04-from-the-model-to-the-hypotheses.md](04-from-the-model-to-the-hypotheses.md)).

## 2. Assumptions and notation

Before the equations, the game, in the terms of chapter 2. The **players**
are two airlines, 1 and 2. The **strategy** of each is its volume of flights
in the peak, $`f_i \ge 0`$; the **outcome** is total traffic
$`F = f_1 + f_2`$, which determines congestion; the **payoff** is the profit
$`\pi_i(f_1, f_2)`$ of section 3; **information** is complete. What
distinguishes the cases is **timing**. In Cournot the two choose at the same
time, and the solution concept is the Nash equilibrium: each one responds
optimally to the other's volume. In Stackelberg airline 1 chooses first and
airline 2 observes before choosing; the solution concept is the subgame
perfect equilibrium, obtained by backward induction: first the follower's
best response, then the choice of the leader that anticipates it.

The symbols, with the name each one has in
`src/airline_delays/theory/model.py`:

| symbol | name in the code | what it is |
|---|---|---|
| $`f_1`$, $`f_2`$ | `f1`, `f2` | flights of the leader and of the follower in the peak |
| $`F`$ | `F` | total traffic, $`f_1 + f_2`$ |
| $`p`$ | `p` | full price paid by the passenger (horizontal demand in the basic case) |
| $`s`$ | `s` | seats per aircraft, all sold |
| $`\tau`$ | `tau` | cost per seat without congestion |
| $`t(F)`$, $`g(F)`$ | inside `c` | time cost per passenger and extra operating cost per flight, both caused by congestion |
| $`c(F)`$, $`c'`$, $`c''`$ | `c`, `c0`, `c1`, `c2` | $`s\,t(F) + g(F)`$, the congestion cost per flight, and its derivatives |
| $`\lambda`$ | `lam` | $`-\partial f_2/\partial f_1`$: how many flights the follower cuts per extra flight of the leader |
| $`x`$ | `x` | $`f_2 c''/c'`$: the only ratio on which every bound on $`\lambda`$ depends |
| $`\partial f_2/\partial f_1`$ | `slope` | the follower's reaction, left free where the monograph leaves it free |
| $`d(Q)`$, $`d'`$, $`d''`$ | `d`, `d0`, `d1`, `d2` | inverse demand over total seats $`Q = sF`$ (section 11) |
| $`a`$, $`b`$, $`dd`$ | `a`, `b`, `dd` | the linear cost $`a + bF`$ and the slope of the linear demand $`d_0 - dd\,Q`$ of the examples |
| $`f^{*}`$ | `f_star` | the symmetric efficient volume of (11) |

What is assumed, and not proved, with the status the derivation gives it:

| id | assumption | status |
|---|---|---|
| A1 | demand perfectly elastic at the price $`p`$ in (1)-(11); consumer surplus zero and welfare equal to joint profit | assumed |
| A2 | every seat is sold; $`s`$ is exogenous and equal in the two airlines | assumed |
| A3 | $`c' > 0`$ and $`c'' \ge 0`$ (equation 5); every bound on $`\lambda`$ is conditional on this | assumed |
| A4 | airline 1 leads and airline 2 follows by hypothesis; $`f_1 > f_2`$ follows from who leads, not from size | assumed |
| A5 | the tolls of (10)-(11) are constants per flight evaluated at the efficient allocation and do not alter the follower's reaction | assumed |
| A6 | "Pressuposição 2" (Assumption 2) needs $`-1 < \partial f_2/\partial f_1 \le -\tfrac12`$ | holds if and only if $`c''/s \ge s^2 d''`$; checked symbolically for $`d'' = 0`$ and numerically for linear demand (section 11) |
| A7 | "Pressuposição 3" (Assumption 3): the entry of a low-cost carrier breaks the Stackelberg structure and the entrant has an incentive to internalise | verbal in the monograph; illustrated by this repository's Cournot extension (section 12) |
| A8 | existence and uniqueness of an interior equilibrium | verified numerically only for the chosen parameters |

**What this means for the article.** The article does not start from these
assumptions, and its setting departs from A1 and A4: prices vary by route and
no airline is declared leader. What the two share is an incentive, that an
airline counts the delay of its own flights.

## 3. The profit function, term by term

The passenger is willing to pay a full price $`p`$ for the trip. Since
congestion imposes on the passenger a time cost $`t(F)`$, with $`t' > 0`$ and
$`t'' \ge 0`$, the fare the airline can charge is the full price less that
cost. With $`s`$ seats sold per flight, the revenue of airline
$`i`$ is

```math
R_i = [\,p - t(f_1 + f_2)\,]\, s\, f_i, \qquad i = 1, 2 \tag{1}
```

**[monograph]** Revenue falls when total traffic rises, even with
$`p`$ fixed: the passenger deducts from the fare the time lost. On the cost
side, each seat costs $`\tau`$ to produce, and congestion adds an operating
cost $`g(F)`$ per flight, with $`g \ge 0`$,
$`g' > 0`$ and $`g'' \ge 0`$. Profit is revenue less cost:

```math
\pi_i = [\,p - t(f_1 + f_2)\,]\, s\, f_i - [\,\tau s + g(f_1 + f_2)\,]\, f_i \tag{2}
```

The two costs of congestion, the passenger's, $`s\,t(F)`$ per flight, and
the airline's, $`g(F)`$, enter profit in the same way: by subtracting, per
flight, an amount that grows with $`F`$. The monograph joins them in a
single function, its equation (5); the order in which it presents the
equations explains the numbering:

```math
c(F) \equiv s\, t(F) + g(F), \qquad c' > 0, \qquad c'' \ge 0 \tag{5}
```

Opening the brackets of (2) and substituting (5), profit takes the form used
from here on:

```math
\pi_1 = (p - \tau)\, s\, f_1 - c(f_1 + f_2)\, f_1 \tag{3}
```

```math
\pi_2 = (p - \tau)\, s\, f_2 - c(f_1 + f_2)\, f_2 \tag{4}
```

The first term is net revenue per flight without congestion,
$`(p - \tau)s`$, times the flights; the second is the congestion cost per
flight times the flights. What links the two airlines is only $`c(F)`$: the
profit of each depends on what the other does only through total traffic. The
signs of $`c'`$ and $`c''`$ are inherited from $`t`$ and $`g`$ and are
assumption A3.

**Intuition box.** *Why the curvature of $`c`$ matters. $`c' > 0`$
says that each extra flight makes congestion more expensive for everyone;
$`c'' \ge 0`$ says that this increase does not slow down. Everything that
comes after (how much the follower reacts, how much the leader internalises,
how much the toll is worth) depends on these two derivatives and on nothing
else. That is why the symbolic verification works with a generic $`c`$, and
the numerical examples use a linear $`c`$, where $`c'' = 0`$, and a quadratic
one, where $`c'' > 0`$.*

**What this means for the article.** $`c' > 0`$ is the reason to expect a
positive sign on peak flights (`dailyflcong`) and on the airport's
congestion state (`maxprdel`): more traffic in the congested hour, more
delay for everyone.

## 4. The social optimum

With horizontal demand consumer surplus is zero: the passenger pays exactly
what the trip is worth to them. Welfare is then joint profit,
$`W = \pi_1 + \pi_2 = (p - \tau)\, s\, F - c(F)\, F`$, and the planner
chooses $`F`$ to maximise it; the derivatives in $`f_1`$ and
$`f_2`$ are identical, because the airlines enter $`W`$ only via $`F`$. The
planner therefore fixes the total and not who flies it: with equal costs, every
split of $`F^{*}`$ between the two airlines is efficient.
Differentiating in $`F`$ and dividing by $`s`$, to read the condition per
seat,

```math
p - \tau - \frac{F\, c'(F) + c(F)}{s} = 0 \tag{6}
```

**[monograph]** The volume is efficient when the full price equals the marginal
social cost of a seat. Read the numerator. $`c(F)`$ is the congestion cost of
the flight itself. $`F\,c'(F)`$ is the cost that this flight imposes on **all**
the $`F`$ flights at the airport: each becomes $`c'`$ more expensive, and there
are $`F`$ of them. The planner counts both because no flight is "someone
else's" to the planner. The second term has a name:
$`\mathrm{MCD} \equiv F\,c'(F)`$ is the marginal congestion damage, the cost
that one more flight imposes on the set of existing flights, its own included.
It is as a fraction of $`\mathrm{MCD}`$ that every toll in this chapter will be
measured.

As a numerical line: in the linear example, with $`p = 300`$, $`\tau = 200`$,
$`s = 100`$ and $`c(F) = 1000 + 100F`$, the optimum is $`F^{*} = 45`$, with
$`\mathrm{MCD}^{*} = 4{,}500`$.

**Intuition box.** *For the planner there is no "my delay" and "the other's
delay": a minute lost on a flight of airline 2 weighs as much as on a flight
of airline 1. The airline feels only the delay of its own flights. The whole
difference between (6) and the private conditions of the following sections
lies in how many of the $`F`$ flights the airline considers its own.*

**What this means for the article.** The social optimum is the yardstick:
what the article measures in delays is the distance between the observed
behaviour of the airlines and that yardstick, market structure by market
structure.

## 5. The follower

Backward induction starts from the end. Airline 2 observes $`f_1`$ and
chooses $`f_2`$ to maximise (4), taking $`f_1`$ as given. Differentiating
(4) in $`f_2`$ (the cost $`c(F)`$ rises by $`c'`$ and multiplies $`f_2`$
flights) and dividing by $`s`$,

```math
p - \tau - \frac{f_2\, c' + c}{s} = 0 \tag{7}
```

**[monograph]** Compare with (6): where the social optimum carries $`F\,c'`$,
the follower carries only $`f_2\,c'`$. It internalises the damage it imposes
on its own flights and ignores what it imposes on the rival's flights. This
is the condition of a Cournot duopolist (chapter 2), and the root of
everything that comes after.

What backward induction does with (7) is read it as a function: for each
$`f_1`$, (7) determines the optimal $`f_2`$, which is the **reaction function**
$`f_2(f_1)`$, and the model's central question is how much $`f_2`$ falls
when $`f_1`$ rises. Write (7) before the division by $`s`$ as
$`\Phi(f_1, f_2) = (p - \tau)s - c(F) - f_2\, c'(F)`$. One more flight by the
leader moves $`\Phi`$ by $`\partial \Phi/\partial f_1 = -c' - f_2 c''`$,
because $`c`$ rises by $`c'`$ and $`f_2 c'`$ rises by $`f_2 c''`$; one more
flight by the follower itself moves $`\Phi`$ by
$`\partial \Phi/\partial f_2 = -2c' - f_2 c''`$, with two $`c'`$, because
$`f_2`$ moves $`F`$ and is also the multiplier of $`f_2 c'`$. For (7)
to keep holding, the implicit function theorem gives

```math
\frac{\partial f_2}{\partial f_1} = -\,\frac{\partial \Phi/\partial f_1}{\partial \Phi/\partial f_2} = -\,\frac{c' + f_2\, c''}{2c' + f_2\, c''} \equiv -\lambda \tag{8}
```

The follower reduces flights when the leader increases its own, and $`\lambda`$
is how many flights it cuts per extra flight of the leader.

**[here]** All the information in (8) fits in one ratio. With
$`x \equiv f_2\, c''/c' \ge 0`$, dividing numerator and denominator by $`c'`$
gives $`\lambda = (1 + x)/(2 + x)`$, and the monograph's two bounds become one
line of algebra each:

```math
\lambda - \tfrac12 = \frac{x}{2\,(2 + x)} \ge 0, \qquad 1 - \lambda = \frac{1}{2 + x} > 0
```

Hence $`\tfrac12 \le \lambda < 1`$, with $`\lambda = \tfrac12`$ if and only if
$`c'' = 0`$.

**[monograph]** The follower cuts between half and the whole of each extra
flight of the leader: exactly half under constant marginal cost, and more
the more increasing that cost is. Each bound has its intuition:

- **The lower bound, $`\tfrac12`$.** Under linear cost, one flight of the
  leader raises the follower's marginal cost by $`c'`$; each flight the
  follower cuts lowers it by $`2c'`$: $`c`$ falls by $`c'`$ and $`f_2 c'`$
  falls by another $`c'`$. To return to its condition it cuts half a flight.
  With $`c'' > 0`$ the leader's flight also raises $`c'`$, and with it the
  term $`f_2 c'`$ that the follower already counts: the incentive to cut
  grows, and it cuts more than half.
- **The upper bound, 1, never reached.** If the follower cut a whole flight
  per flight of the leader, $`F`$ and $`c(F)`$ would stay where they were, but
  its own term $`f_2 c'`$ would have fallen by $`c'`$: it would be below its
  optimum. Cutting relieves congestion, and part of the reason for cutting
  disappears along the way.

Figure 6, in chapter 2, section 3
([02-game-theory-fundamentals.md](02-game-theory-fundamentals.md)), draws this
reaction in the linear example, $`f_2(f_1) = (D - b f_1)/(2b)`$, with slope
$`-0.5`$, and the three points that the following sections derive: the
Stackelberg equilibrium at $`(45;\ 22.5)`$, the Cournot one at $`(30;\ 30)`$,
where the two reactions cross, and the symmetric optimum at $`(22.5;\ 22.5)`$,
the equal split among the efficient ones.

As a numerical line: in the quadratic example, with
$`c(F) = 1000 + 50F + F^2`$, the follower cuts $`\lambda = 0.5488`$ of a flight
per extra flight of the leader in equilibrium, above one half, because there
$`c'' > 0`$.

**What this means for the article.** The reaction function is the
theoretical form of the compensation mechanism that Daniel and Harback
(2008) describe: the space that one airline frees in the peak is partially
occupied by the other. It is through it that airport concentration may
reduce delays by less than own internalisation would suggest.

## 6. The leader

The leader knows the follower's reaction and chooses $`f_1`$ knowing that
$`f_2`$ will respond. Substitute $`f_2 = f_2(f_1)`$ in (3) and differentiate
by the chain rule: $`F`$ moves by $`1 + \partial f_2/\partial f_1`$ per extra
flight of the leader, and not by 1, so that
$`\partial c/\partial f_1 = c'\,(1 + \partial f_2/\partial f_1)`$.
Dividing by $`s`$,

```math
p - \tau - \frac{1}{s}\left[\, f_1\, c' \left(1 + \frac{\partial f_2}{\partial f_1}\right) + c \,\right] = 0 \tag{9}
```

**[monograph]** The factor $`(1 + \partial f_2/\partial f_1) = 1 - \lambda`$
is the heart of the model. Compared with Cournot, where this factor is 1, the
leader internalises **less**: it anticipates that, if it cuts flights to
relieve the peak, the follower will occupy part of the space (the
compensation mechanism of Daniel and Harback (2008)), and its incentive to
contain congestion shrinks in the proportion $`1 - \lambda`$. Since
$`\tfrac12 \le \lambda < 1`$, the factor lies between 0 and $`\tfrac12`$.
"Internalising less than Cournot" therefore has a precise meaning: a Cournot
duopolist counts $`f_i\,c'`$, the damage its flights suffer; the leader
counts $`f_1\,c'\,(1 - \lambda)`$, the same damage only on the fraction of
the extra flight that survives the follower's reaction. The rest it knows the
follower will undo, and it does not count it.

**[here]** The monograph concludes from this that $`f_1 > f_2`$; more can be
said. The same net revenue per seat appears in (7) and (9), $`p - \tau - c/s`$:
the first equates it to $`f_2\,c'/s`$, the second to
$`f_1\,c'\,(1 - \lambda)/s`$. Where both hold,
$`f_2\,c' = f_1\,c'\,(1 - \lambda)`$, that is, $`f_1 = f_2/(1 - \lambda)`$.
Since $`1 - \lambda = 1/(2 + x)`$, it follows that $`f_1 = f_2\,(2 + x)`$ and
therefore $`f_1 - 2f_2 = f_2\,x \ge 0`$: the leader operates **at least twice**
the follower's flights, and exactly twice under linear cost. This is the
monograph's inequality with the constant that was missing.

As a numerical line: in the linear example the leader flies 45 and the follower
22.5, ratio 2; in the quadratic one, 39.2613 and 17.7163, ratio 2.2161, equal
to $`1/(1 - \lambda)`$ with the $`\lambda`$ of 0.5488 of section 5.

**Intuition box.** *The advantage of moving first. The leader is not larger
because it is more efficient: the two have the same cost (A2). It is larger
because it chooses first and knows that each flight of its own drives away
half a flight of the rival's. The same knowledge that makes it large makes it
internalise less: whoever knows that the rival fills the space has less
reason to leave it empty.*

**What this means for the article.** The factor $`1 - \lambda`$ is the
theoretical reason to expect the dominant airline of an airport to
internalise, but less than its share would suggest. The article does not use it:
the negative sign it expects of airport concentration (`maxcthhi`) comes from the
literature of its Section 2.1 (chapter 4).

## 7. The tolls that restore the optimum

Leader and follower err for different reasons, and the tolls that would take
them to the optimum differ. A toll per flight enters (3) and (4) as one more
cost, and the efficient one is the Pigouvian toll of chapter 2: the marginal
damage that the airline leaves out of account. For the leader it is the
difference between the term $`F\,c'`$ of (6) and the term
$`f_1\,c'\,(1 - \lambda)`$ of (9):

```math
T_1 = F\, c' - f_1\, c'\,(1 - \lambda) = \left( f_2 - f_1\, \frac{\partial f_2}{\partial f_1} \right) c' = \frac{(f_2 + \lambda f_1)\; \mathrm{MCD}}{f_1 + f_2} \tag{10}
```

with $`\mathrm{MCD} = (f_1 + f_2)\,c'`$. The two forms coincide, and each says
one thing. The difference form says where the toll comes from: the damage to
the follower's flights, $`f_2\,c'`$, which the leader never counted, plus the
damage to its own flights that it stops counting because of the reaction,
$`\lambda f_1\,c'`$. The share form expresses it as a fraction of the marginal
damage. For the follower, the same calculation with (7) in place of (9) gives
$`T_2 = F\,c' - f_2\,c' = f_1\,c'`$: the pure Cournot toll, the **rival's**
flights times the marginal cost.

Both tolls depend on who flies what, and the optimum does not say: welfare fixes
$`F^{*}`$ and leaves its split free (section 4). Proposition 1 is stated at one
split, the symmetric one, $`f_1 = f_2 = f^{*}`$. That is a selection, natural
between equal airlines, and not a consequence of their being equal. There
$`\mathrm{MCD}^{*} = 2f^{*}c'`$ and $`T_1^{*} = f^{*}(1 + \lambda^{*})\,c'`$:

```math
T_1^{*} = \tfrac12\,(1 + \lambda^{*})\, \mathrm{MCD}^{*}, \qquad T_2^{*} = \tfrac12\, \mathrm{MCD}^{*} \tag{11}
```

**[BVD]** This is Proposition 1 of Brueckner and Van Dender (2008), which the
monograph restates:

> Proposição 1: Com um líder de Stackelberg e um seguidor, do seguidor é
> cobrada tarifa de congestionamento ao estilo Cournot. Do líder é cobrada
> uma tarifa que fica entre o valor de Cournot e da tarifa atomística (o
> que equivale a 100 por cento do dado do congestionamento marginal de um
> voo extra).
>
> (Proposition 1: With a Stackelberg leader and a follower, the follower is
> charged a Cournot-style congestion toll. The leader is charged a toll that
> lies between the Cournot value and that of the atomistic toll (which is
> equivalent to 100 per cent of the marginal congestion damage of an extra
> flight).)
>
> (monograph, section 4.3, outside document)

The leader's behaviour pushes the toll towards the atomistic structure
without reaching it: $`\tfrac12 \le (1 + \lambda^{*})/2 < 1`$,
because $`\lambda^{*} < 1`$.

**[here]** Under linear cost $`\lambda^{*} = \tfrac12`$, and at the symmetric
optimum (11) becomes a number: $`T_1^{*} = \tfrac34\,\mathrm{MCD}^{*}`$, or
0.75, **exactly halfway** between the Cournot toll (0.5) and the atomistic one
(1). The monograph writes that the toll "situa-se entre a metade da tarifa de
Cournot e a tarifa atomística" (lies between half of the Cournot toll and the
atomistic toll) (section 4.3, outside document); the sentence is a truncated
translation of *halfway between*, "a meio caminho entre", and not "a metade da
tarifa de Cournot" (half of the Cournot toll), which would be
$`\tfrac14\,\mathrm{MCD}^{*}`$ and would contradict Proposition 1 on the same
page. The value is $`\tfrac34`$.

**[here]** The three quarters depend on the selection. Let the leader fly a
share $`\sigma`$ of $`F^{*}`$. Then (10) gives

```math
\frac{T_1}{\mathrm{MCD}^{*}} = 1 - \sigma\,(1 - \lambda), \qquad \frac{T_2}{\mathrm{MCD}^{*}} = \sigma
```

and (11) is the case $`\sigma = \tfrac12`$. Under linear cost the leader's toll
is $`1 - \sigma/2`$: three quarters at the equal split and at no other. Each
pair of tolls makes the airlines fly its own split, and all of them reach the
same $`F^{*}`$. The leader pays more than the follower only where it flies less
than two thirds of the total. At $`\sigma = \tfrac23`$ the two tolls are equal,
and both are two thirds of $`\mathrm{MCD}^{*}`$: that split needs no distinction
between the airlines. This is the **single toll**, derived in
[one toll, a toll per carrier, or slots](../extensions/one-toll-a-toll-per-carrier-or-slots.md)
**[Extension]**.

**[here]** At the **Stackelberg equilibrium itself**, before any toll, the same
expression measures something else: the **share left out**, the part of the
marginal damage there that an airline does not count. Since
$`f_2 = (1 - \lambda) f_1`$ by section 6, it is the same for both:
$`(f_2 + \lambda f_1)\,c' = [(1 - \lambda) f_1 + \lambda f_1]\,c' = f_1\,c'`$,
two thirds of the damage under linear cost. The follower leaves it out because
it ignores the leader's flights, the leader because it anticipates the
compensation. This is not a toll that restores the optimum. The damage is larger
at the equilibrium than at the optimum, and under linear cost charging that
amount would cut traffic to three quarters of $`F^{*}`$. The single toll is the
same fraction of a smaller damage, $`\mathrm{MCD}^{*}`$.

The fractions keep these names on every page:

| name | over which damage | under linear cost |
|---|---|---|
| the share left out, at the Stackelberg equilibrium | the damage at the equilibrium | 2/3 for each airline |
| the leader's toll, at the symmetric optimum | $`\mathrm{MCD}^{*}`$ | 3/4 |
| the follower's toll, at the symmetric optimum, and the Cournot toll | $`\mathrm{MCD}^{*}`$ | 1/2 |
| the single toll for leader and follower | $`\mathrm{MCD}^{*}`$ | 2/3 |

![Figure 7: Tolls at the symmetric optimum by market structure](../../reports/theory/figures/fig7_tolls_by_market_structure.svg)

*The tolls of (11) as a fraction of $`\mathrm{MCD}^{*}`$, by market structure:
monopoly 0; Cournot and follower 0.5; Stackelberg leader 0.75 under linear cost
and 0.7835 under quadratic cost, where $`\lambda^{*}`$ is 0.5670; atomistic 1.
The bars of the leader and the follower belong to the equal split.*

The comparison that Figure 7 draws, at the equal split:

| structure | what it internalises | toll ÷ $`\mathrm{MCD}^{*}`$ | key in `tolls` |
|---|---|---|---|
| monopoly | all the marginal damage | 0 | `monopoly_over_MCD` |
| Cournot duopolist, and the Stackelberg follower | its own share, $`f_i/F`$ | 0.5 | `cournot_over_MCD`, `follower_over_MCD` |
| Stackelberg leader | less than its own share | $`(1 + \lambda^{*})/2`$; 0.75 under linear cost | `leader_symmetric_share`, `leader_over_MCD_linear` |
| atomistic | nothing | 1 | `atomistic_over_MCD` |

As a numerical line, in the linear example: $`\mathrm{MCD}^{*} = 4{,}500`$,
$`T_1^{*} = 3{,}375`$ and $`T_2^{*} = 2{,}250`$; the ratio of 3,375 to 4,500 is
the three quarters.

**Intuition box.** *A toll is not a punishment, it is information: it puts on
the bill of each flight the cost it imposes on those who do not belong to the
airline. The monopolist, which already counts that cost by itself, does not
need it; the atomistic airline, which counts nothing, needs all of it; the
Stackelberg leader needs three quarters at the equal split because it counts one
quarter there: half of its own share, which is half of the total.*

**What this means for the article.** Proposition 1 orders market structures
by the fraction of the damage they leave out of account. The article does not
test that order. It tests a sign that points the same way, less delay where
the airport is more concentrated (H1), and in this game a leader internalises
less than its share.

## 8. Reference cases: Cournot, atomistic, monopoly

Three structures calibrate the scale; the three cases are those of Brueckner
(2002), and each condition below is per seat. Under **Cournot**, each airline
maximises its own profit taking the other's volume as given, and (3) yields
$`p - \tau - (f_1\,c' + c)/s = 0`$: airline 1 internalises $`f_1\,c'`$, the
damage it imposes on its own flights, but not $`f_2\,c'`$, what it imposes on
the rival's flights; the toll that closes the difference is the rival's flights
times $`c'`$, at symmetry $`\tfrac12\,\mathrm{MCD}`$. Under **atomistic**
behaviour, the airline ignores that its flights cause congestion:
$`p - \tau - c/s = 0`$, with no $`c'`$ term at all, and the toll that corrects
it is the whole marginal damage. Under **monopoly**, the airline maximises
$`(p - \tau)\,s\,F - c(F)\,F`$, and its condition coincides with (6): it
internalises everything, and the toll is zero. Internalisation is not virtue,
it is a consequence of owning all the flights.

**[here]** With linear cost $`c(F) = a + bF`$ and
$`D \equiv (p - \tau)\,s - a`$ (net revenue per flight without congestion less
the fixed part of the cost) everything has a closed form. The follower's
reaction comes from (7): $`D - b f_1 - 2b f_2 = 0`$, or
$`f_2 = (D - b f_1)/(2b)`$, the line of Figure 6. The others are:

| structure | closed form | key in `linear_closed_forms` | loss ÷ $`W^{*}`$ | key |
|---|---|---|---|---|
| social optimum | $`F^{*} = D/(2b)`$ | `F_star` | 0 | n/a |
| monopoly | $`F = D/(2b)`$, the same as $`F^{*}`$ | n/a | 0 | n/a |
| Cournot | $`f = D/(3b)`$ per airline | `f_cournot` | $`1/9`$ | `loss_share_cournot` |
| Stackelberg | $`f_1 = D/(2b)`$, $`f_2 = D/(4b)`$ | `f1_stackelberg`, `f2_stackelberg` | $`1/4`$ | `loss_share_stackelberg` |
| atomistic | $`F = D/b`$, twice the efficient one | `F_atomistic` | 1 | `loss_share_atomistic` |

The losses are exact fractions of $`W^{*}`$, and their order is the lesson:
Stackelberg loses **more** than Cournot ($`1/4`$ against $`1/9`$, or 0.25
against 0.1111), because the $`1 - \lambda`$ of (9) erodes the leader's
incentive to contain flights; and the atomistic total, $`D/b`$, is twice the
efficient one and dissipates the whole surplus. As a numerical line, with
$`D = 9{,}000`$ and $`b = 100`$: each Cournot duopolist flies 30 and the
atomistic airlines fly 90 in total.

**What this means for the article.** The reference cases say that the effect
of concentration on delay is not monotonic in general: whoever leads
internalises less than a symmetric duopolist. The article separates route
concentration from airport concentration for another reason: each comes from a
literature of its own (chapter 4).

## 9. Complete numerical example

The two examples without market power use the same primitives, $`p = 300`$,
$`\tau = 200`$, $`s = 100`$, and differ in the cost: linear,
$`c(F) = 1000 + 100F`$, and quadratic, $`c(F) = 1000 + 50F + F^2`$.

| structure (`examples.linear`) | $`f_1`$ | $`f_2`$ | $`F`$ | profit 1 | profit 2 | $`W`$ | loss ÷ $`W^{*}`$ |
|---|---|---|---|---|---|---|---|
| social optimum (`social_optimum`) | 22.5 | 22.5 | 45 | n/a | n/a | 202,500 | 0 |
| monopoly (`monopoly`) | n/a | n/a | 45 | n/a | n/a | 202,500 | 0 |
| Cournot (`cournot`) | 30 | 30 | 60 | 90,000 | 90,000 | 180,000 | 0.1111 |
| Stackelberg (`stackelberg`) | 45 | 22.5 | 67.5 | 101,250 | 50,625 | 151,875 | 0.25 |
| atomistic (`atomistic`) | n/a | n/a | 90 | n/a | n/a | 0 | 1 |

The same table under quadratic cost, where $`c'' > 0`$ and nothing is an integer:

| structure (`examples.quadratic`) | $`f_1`$ | $`f_2`$ | $`F`$ | profit 1 | profit 2 | $`W`$ | loss ÷ $`W^{*}`$ |
|---|---|---|---|---|---|---|---|
| social optimum (`social_optimum`) | 20.2926 | 20.2926 | 40.5852 | n/a | n/a | 216,058.6216 | 0 |
| monopoly (`monopoly`) | n/a | n/a | 40.5852 | n/a | n/a | 216,058.6216 | 0 |
| Cournot (`cournot`) | 25.4516 | 25.4516 | 50.9032 | 98,337.5346 | 98,337.5346 | 196,675.0692 | 0.0897 |
| Stackelberg (`stackelberg`) | 39.2613 | 17.7163 | 56.9776 | 114,041.3555 | 51,460.1172 | 165,501.4727 | 0.2340 |
| atomistic (`atomistic`) | n/a | n/a | 73.1071 | n/a | n/a | 0 | 1 |

Now the linear Stackelberg equilibrium by hand, using only the closed forms
of section 8 and the block's parameters; no new number appears:

1. **Net revenue.** $`D = (p - \tau)\,s - a`$ with $`p = 300`$, $`\tau = 200`$,
   $`s = 100`$ and $`a = 1000`$ gives $`D = 9{,}000`$.
2. **The follower's reaction.** From (7) with $`c = a + bF`$:
   $`f_2(f_1) = (D - b f_1)/(2b)`$. Each flight of the leader costs the
   follower half a flight: the $`\lambda = \tfrac12`$ of section 5.
3. **The leader's choice.** Substituting the reaction in (9) with
   $`1 - \lambda = \tfrac12`$: $`D - b(f_1 + f_2(f_1)) - \tfrac12\,b f_1 = 0`$,
   which reduces to $`D - 2b f_1 = 0`$. Hence $`f_1 = D/(2b) = 45`$, the same
   number as the efficient total $`F^{*} = D/(2b) = 45`$: the leader alone
   flies what the whole airport should fly.
4. **The follower's response.** $`f_2 = (D - b f_1)/(2b) = D/(4b) = 22.5`$, and
   the total is $`F = 67.5`$, half as much again as the optimum.
5. **The damage and the share left out.** $`\mathrm{MCD} = F\,c' = 6{,}750`$, and
   each airline leaves out $`f_1\,c' = 4{,}500`$ of it, a share of 0.6667. This
   is not the toll to charge: the single toll is the same share of
   $`\mathrm{MCD}^{*} = 4{,}500`$, the damage at the optimum (section 7).
6. **The loss.** $`W^{*} = 202{,}500`$ and $`W = 151{,}875`$; the difference,
   50,625, is $`1/4`$ of $`W^{*}`$, as the closed form predicted.

**Intuition box.** *Read the linear table from bottom to top. The atomistic
airlines fly 90 and dissipate everything; the leader and the follower fly
67.5 and lose a quarter; the Cournot duopolists fly 60 and lose a ninth; the
monopolist flies 45 and loses nothing. Each step is one more fraction of the
marginal damage taken into account.*

**What this means for the article.** The numbers are stylised, chosen so that
the linear case has integer equilibria, and not calibrated to any airport. The
article uses none of them; what they show is the order of the structures, not
magnitudes.

## 10. Comparative statics: the curvature of the cost

**[here]** What changes when the marginal cost of congestion accelerates? The
table varies $`q`$ in $`c(F) = 1000 + 50F + qF^2`$, with perfectly elastic
demand and the same primitives; note that here $`b = 50`$, and for that reason
the case $`q = 0`$ has $`F^{*} = 90`$, not the 45 of the linear example of
section 9. The columns $`\lambda^{*}`$ and $`T_1^{*}/\mathrm{MCD}^{*}`$ are at the
equal split of the optimum. The column "share left out" is at the Stackelberg
equilibrium, and it is not a toll (section 7).

| $`q`$ | $`F^{*}`$ | $`\lambda^{*}`$ | $`T_1^{*}/\mathrm{MCD}^{*}`$ | $`\lambda`$ in Stackelberg | $`f_1/f_2`$ | share left out | loss ÷ $`W^{*}`$ |
|---|---|---|---|---|---|---|---|
| 0 | 90 | 0.5 | 0.75 | 0.5 | 2 | 0.6667 | 0.25 |
| 0.25 | 61.5692 | 0.5435 | 0.7717 | 0.5346 | 2.1489 | 0.6824 | 0.2394 |
| 0.5 | 50.9941 | 0.5560 | 0.7780 | 0.5424 | 2.1856 | 0.6861 | 0.2365 |
| 1 | 40.5852 | 0.5670 | 0.7835 | 0.5488 | 2.2161 | 0.6891 | 0.2340 |
| 2 | 31.2829 | 0.5758 | 0.7879 | 0.5535 | 2.2399 | 0.6913 | 0.2320 |
| 4 | 23.5346 | 0.5825 | 0.7912 | 0.5571 | 2.2576 | 0.6930 | 0.2305 |

Figure 8, in [Appendix F](appendix-f-supporting-figures.md), draws two columns
of this table, $`\lambda^{*}`$ and $`T_1^{*}/\mathrm{MCD}^{*}`$.

Four readings. The more curved the cost, the more the follower retreats
($`\lambda^{*}`$ rises), because a flight of the leader also raises $`c'`$ and
with it the own term that the follower already counts. The leader internalises
less, and its toll comes closer to the atomistic one, without reaching it,
because $`\lambda < 1`$. The ratio $`f_1/f_2`$ rises from 2 to 2.2576 at
$`q = 4`$; in every row it equals $`1/(1 - \lambda)`$ with the $`\lambda`$ of
the Stackelberg point, as section 6 shows. And the Stackelberg loss **falls**
as a fraction of $`W^{*}`$, because the optimum also shrinks when congestion
accelerates.

**What this means for the article.** The difference between the Cournot toll
and the leader's is larger precisely where congestion accelerates fastest:
the saturated airports. It is there that the distinction between
internalising one's own share and internalising less than it has the most
empirical consequence.

## 11. Inelastic demand and "Pressuposição 2"

Up to here the airlines had no market power: the price was given. The
monograph relaxes this in its section 4.4 with $`p = d(sF)`$, $`d' < 0`$: the
price falls with total seats, and each airline knows that its flights bring
it down. The leader's profit becomes
$`\pi_1 = d\big(s(f_1 + f_2(f_1))\big)\, s f_1 - \tau s f_1 - c\big(f_1 + f_2(f_1)\big)\, f_1`$;
now the chain rule reaches two places, the price and the cost, and each one
carries the factor $`1 + \partial f_2/\partial f_1`$. Dividing by $`s`$:

```math
d + s\, f_1\, d' \left(1 + \frac{\partial f_2}{\partial f_1}\right) - \tau - \frac{1}{s}\left[\, f_1\, c' \left(1 + \frac{\partial f_2}{\partial f_1}\right) + c \,\right] = 0 \tag{12}
```

The efficient condition comes from maximising total surplus,
$`\int_0^{sF} d(q)\,dq - \tau s F - c(F)\,F`$, and is (6) with $`d`$ in place
of $`p`$: $`d - \tau - [F\,c' + c]/s = 0`$. **[monograph]** Comparing (12) with
it reveals **two** distortions, of opposite signs. The term
$`s f_1 d'(1 - \lambda) < 0`$ is market power exercised: it holds traffic back
to sustain the price. **[here]** Of the marginal damage $`F c'/s`$ that the
efficient condition charges, the leader accounts for $`f_1 c'(1 - \lambda)/s`$,
the term that is in (12); what it does not internalise is the difference,
$`(f_2 + \lambda f_1)\, c'/s > 0`$: too much traffic. Subtracting the efficient
condition from (12) leaves exactly the two,
$`s f_1 d'(1 - \lambda) + (f_2 + \lambda f_1)\, c'/s`$, and the sign of the sum
is the sign of $`F - F^{*}`$. **[monograph]** The monograph reads the two
extremes of the follower's reaction. If $`\partial f_2/\partial f_1 = -1`$, the
terms with the factor vanish and (12) collapses to $`d - \tau - c/s = 0`$, the
atomistic condition: the leader internalises nothing **and** exercises no
market power at all, and only the uninternalised part needs correction, by the
whole atomistic toll. If $`\partial f_2/\partial f_1 = -\tfrac12`$, half of
each remains, $`d + s f_1 d'/2 - \tau - (f_1 c'/2 + c)/s = 0`$: half of the
market power, through the term $`s f_1 d'/2 < 0`$, and half of the damage on
its own flights internalised, through the term $`f_1 c'/(2s)`$. What remains
uninternalised is the other half and all the damage on the follower's flights,
$`(f_2 + f_1/2)\, c'/s > 0`$. Hence the statement:

> Pressuposição 2: O líder Stackelberg, quando enfrenta uma demanda
> inelástica, maximiza seu lucro no intervalo que apresenta como limite
> inferior o caso em que não explora seu poder de mercado mas falha na
> internalização do congestionamento e, como limite superior, o caso em que
> exerce metade do seu poder de mercado sendo incapaz também de
> internalizar o congestionamento.
>
> (Assumption 2: The Stackelberg leader, when it faces an inelastic demand,
> maximises its profit in the interval that has as its lower limit the case
> in which it does not exploit its market power but fails to internalise
> congestion and, as its upper limit, the case in which it exercises half of
> its market power while also being unable to internalise congestion.)
>
> (monograph, section 4.4, outside document)

Pressuposição 2 is not a new theorem: it is the reading of the extremes of
(12), conditional on $`-1 < \partial f_2/\partial f_1 \le -\tfrac12`$ holding
under inelastic demand, a bound that the monograph borrows from the elastic
case, proved in (8), without proving it again. It is assumption A6.

**[here]** The bound can be derived, and it does not always hold. Repeating
for the follower under $`p = d(sF)`$ what section 5 did under a fixed price,
$`\partial f_2/\partial f_1 = -A/B`$ with

```math
A = \frac{c' + f_2\, c''}{s} - s\, d' - s^2 f_2\, d'', \qquad B = A + \frac{c'}{s} - s\, d'
```

and the distance to the bound is one line:

```math
-\frac{\partial f_2}{\partial f_1} - \tfrac12 = \frac{f_2\left(c''/s - s^2 d''\right)}{2B}
```

so that $`\partial f_2/\partial f_1 \le -\tfrac12`$ holds if and only if
$`c''/s \ge s^2 d''`$: automatic for linear or concave demand, and **not**
guaranteed for convex demand. With $`d'' = 0`$ the slope becomes
$`-(k + f_2 c'')/(2k + f_2 c'')`$, with $`k = c' - s^2 d' > 0`$: the structure
of (8) with $`k`$ in place of $`c'`$, and for that reason the same bounds.

**[here]** With linear cost and linear demand $`d(Q) = d_0 - dd\,Q`$ everything
has a closed form again, in $`D_p \equiv s\,d_0 - s\,\tau - a`$ and
$`m \equiv b + dd\,s^2`$:

```math
f_1 = \frac{D_p}{2m}, \qquad f_2 = \frac{D_p}{4m}, \qquad F^{*} = \frac{D_p}{2b + dd\,s^2}
```

These are the forms of section 8 with $`D_p`$ in place of $`D`$ and $`m`$ in
place of $`b`$ in the airlines, but not in the optimum, whose denominator grows
only by $`dd\,s^2`$. The example with $`c = 1000 + 100F`$, $`d_0 = 400`$ and
$`dd = 0.015`$ gives:

| structure (`examples.inelastic_linear_demand`) | $`f_1`$ | $`f_2`$ | $`F`$ | price | loss ÷ $`W^{*}`$ |
|---|---|---|---|---|---|
| social optimum (`social_optimum`) | 27.1429 | 27.1429 | 54.2857 | 318.5714 | 0 |
| monopoly (`monopoly`) | n/a | n/a | 38 | 343 | 0.09 |
| Cournot (`cournot`) | 25.3333 | 25.3333 | 50.6667 | 324 | 0.0044 |
| Stackelberg (`stackelberg`) | 38 | 19 | 57 | 314.5 | 0.0025 |
| atomistic (`atomistic`) | n/a | n/a | 76 | 286 | 0.16 |

With market power the monopolist no longer coincides with the optimum: it flies
38 against 54.2857 and loses 0.09 of $`W^{*}`$, because it holds traffic back
to sustain the price. At the Stackelberg point market power is worth $`-28.5`$;
of the atomistic toll per seat of 57, the leader internalises 19 and leaves 38
uninternalised. The sum of the two distortions, $`-28.5 + 38`$, is positive,
and the total exceeds the optimum by 2.7143 flights.

![Figure 9: Inelastic demand, the Stackelberg total against the optimum](../../reports/theory/figures/fig9_inelastic_demand.svg)

*The Stackelberg total as one demand line becomes steeper, $`dd`$ from 0 to
0.03, with linear cost $`1000 + 100F`$: 67.5, 56.25, 47.25 and 42.1875 flights,
against an efficient total of 45 at every slope. The total is above the optimum
at the first three points and below it only at the last.*

**[here]** The two terms pull in opposite directions, and which one wins
depends on the slope of demand. To compare slopes, the market has to stay the
same, so the table turns one demand line around a fixed point. The point is the
efficient one of the basic case, 45 flights (4,500 seats) at a price of 300. It
is chosen because the optimum is the yardstick: at every slope the efficient
total, its price and its marginal damage stay where they were, and whatever
moves in the table is the behaviour of the airlines. The intercept is then
$`d_0 = 300 + 4{,}500\,dd`$, and the first row is the basic case, a flat line:

| $`dd`$ | $`d_0`$ | $`f_1`$ | $`f_2`$ | $`F`$ | $`F^{*}`$ | price | market power | internalised | uninternalised | loss ÷ $`W^{*}`$ |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 300 | 45 | 22.5 | 67.5 | 45 | 300 | 0 | 22.5 | 45 | 0.25 |
| 0.005 | 322.5 | 37.5 | 18.75 | 56.25 | 45 | 294.375 | -9.375 | 18.75 | 37.5 | 0.0625 |
| 0.015 | 367.5 | 31.5 | 15.75 | 47.25 | 45 | 296.625 | -23.625 | 15.75 | 31.5 | 0.0025 |
| 0.03 | 435 | 28.125 | 14.0625 | 42.1875 | 45 | 308.4375 | -42.1875 | 14.0625 | 28.125 | 0.0039 |

The sum of market power and uninternalised is positive in the first three rows
and negative in the last, like $`F - F^{*}`$. For $`dd = 0`$ the Stackelberg
total exceeds the optimum by half; for $`dd = 0.03`$ it falls to 42.1875,
**below** $`F^{*} = 45`$: demand that is steep enough makes market power
dominate, and the airlines together fly too little.

Where the sign changes does not depend on the point chosen. The closed forms
above give

```math
\frac{F}{F^{*}} = \frac{3\,(2b + dd\,s^2)}{4\,(b + dd\,s^2)}
```

with no $`d_0`$ in it. Traffic is above the optimum while $`dd < 2b/s^2`$ and
below it after that, and here $`2b/s^2 = 0.02`$. The example with $`d_0 = 400`$
is a larger market than the row with the same slope, 57 flights against 47.25,
and has the same loss, 0.0025. What the fixed point settles is the size of the
numbers in each row, not where the sign changes.

Pressuposição 2 describes the
interval of the two terms; it does not say that the sum has a fixed sign, and
that is why the net distortion is an empirical question.

**Intuition box.** *Market power and uninternalised congestion are two errors
in opposite directions. The first makes the airline fly too little, to keep
the price high; the second makes it fly too much, because the delay of others
costs it nothing. A dominant airline at a saturated airport may therefore be
closer to the optimum than either of the two errors in isolation would
suggest.*

**What this means for the article.** That is why this game leaves the sign of
route concentration (`rthhi`) open: $`d' < 0`$ reduces flights, and the
uninternalised damage increases them. The article does not leave it open. Its
second hypothesis expects a positive sign, and takes it from the literature on
competition and quality, not from this game (chapter 4).

## 12. The entry of a low-cost carrier and "Pressuposição 3"

The last piece of section 4 of the monograph is about the entrant, which the
article studies from the side of the incumbents (chapter 4):

> Pressuposição 3: A entrada de uma empresa aérea de baixo custo no
> mercado quebra a estrutura do jogo em Stackelberg. Devido à estrutura do
> modelo de negócios de uma empresa aérea de baixo custo, é coerente
> pressupor que tais empresas procurem internalizar os custos do
> congestionamento, uma vez que tais custos podem afetar o planejamento
> estratégico de longo prazo da empresa que busca o crescimento de sua
> participação de mercado.
>
> (Assumption 3: The entry of a low-cost carrier into the market breaks the
> structure of the Stackelberg game. Owing to the structure of the business
> model of a low-cost carrier, it is coherent to assume that such airlines
> seek to internalise the costs of congestion, since those costs may affect
> the long-term strategic planning of an airline that seeks growth in its
> market share.)
>
> (monograph, section 4.5, outside document)

**[monograph]** Pressuposição 3 is verbal: there is no equation behind it, and
it is assumption A7. The economic ground of the low-cost business model is in
chapter 1
([01-the-economics-of-congestion.md](01-the-economics-of-congestion.md)).

**[here]** This repository converts it into something printable; what follows
is an **extension of this repository, not of the monograph**. The breaking of
the structure is taken literally: with the entrant the game no longer has a
leader and becomes a three-airline Cournot, and the entrant costs less per
seat. Under linear cost the condition of airline $`i`$ is
$`D_i - b\,F - b\,f_i = 0`$, with $`D_i \equiv (p - \tau_i)\,s - a`$; summing
over the $`n`$ airlines, $`\sum_i D_i - (n + 1)\,b\,F = 0`$, from which

```math
F = \frac{\sum_i D_i}{(n + 1)\, b}, \qquad f_i = \frac{D_i}{b} - F
```

and $`f_i/F`$ is the share of the marginal damage that $`i`$ internalises: the
Cournot logic of section 8, now with unequal shares. With two incumbents at
$`\tau = 200`$ and an entrant at $`\tau = 170`$, net revenue per flight is
12,000 for the entrant and 9,000 for each incumbent, and:

| quantity | Cournot duopoly | triopoly with the entrant | key in `extension_lcc` |
|---|---|---|---|
| total traffic $`F`$ | 60 | 75 | `duopoly_cournot.F`, `triopoly.F` |
| flights per airline | 30 and 30 | 45 (entrant), 15 and 15 | `.flights` |
| internalised share, $`f_i/F`$ | 0.5 and 0.5 | 0.6 (entrant), 0.2 and 0.2 | `.internalised_share` |
| marginal damage $`\mathrm{MCD}`$ | 6,000 | 7,500 | `.MCD` |
| welfare (joint profit) | 180,000 | 247,500 | `.welfare` |

For comparison, the Stackelberg duopoly of the same incumbents flies 67.5.

![Figure 10: The low-cost entrant and the internalised share](../../reports/theory/figures/fig10_low_cost_entrant.svg)

*The internalised shares of the marginal damage, $`f_i/F`$, in the Cournot
duopoly (0.5 and 0.5) and in the triopoly with the entrant (0.6; 0.2; 0.2),
with the totals of 60 and 75 flights. Total traffic rises in this example, from
60 to 75, so the figure does not derive the article's low-cost sign.*

The entrant internalises more **because it flies more**, and it flies more
because its cost is lower. That is the precise sense, and the only one, in
which "a low-cost carrier has incentives to internalise its own congestion"
holds in this model: internalisation is a function of share, and share is a
function of cost; it is an argument about size, not about business model.
What the extension does **not** show: there is no time sequence, the breaking
of the game is imposed and not deduced, and there is no airport to choose nor
price to set.

**[here]** The reading this repository proposes is that "to internalise" has
at least **three margins**, and Pressuposição 3 does not say through which of
them the entrant operates. The first is **rescheduling**: moving departures
out of the peak without changing the number of flights (Ater 2012). The
second is **traffic reduction via price**: charging more and flying less, the
channel that section 13 measures. The third is the **choice of airport**:
operating where congestion does not exist (Gudmundsson, Paleari and Redondi
2014), the strategy of secondary airports that the monograph attributes to
the Brazilian entrant of its period. Whoever internalises through the third
margin does not need the second, and does not appear in a price regression.

**What this means for the article.** The article's two low-cost variables,
on the route (`lcc`) and at one of the endpoint cities (`maxalccfu`), are
where the data meet Pressuposição 3, but no expected sign for them comes from
here. The article imposes none (H3, article, Section 2.4), and in the example
above total traffic rises from 60 to 75 while each incumbent's internalised
share falls from 0.5 to 0.2, which by itself points to more congestion, not
less. The reading by margins is what allows the published coefficients to be
reconciled with the price evidence of the next section.

## 13. The formulation taken to prices: Guo, Jiang and Wan (2018)

The Cournot own-internalisation term, the own share of the marginal damage,
the $`f_i\,c'`$ of section 8, can be read inside the fare.
That is what Guo, Jiang and Wan (2018) do, building explicitly on the
separation between market concentration and airport concentration that the
article introduced.

**The model, in our notation.** An airline $`i`$ operates in several markets
from an airport A, with own traffic $`q_{iA}`$ there and congestion delay
$`D_A`$, valued at $`\beta`$ per unit of time. It
maximises, market by market, $`(p - c - \beta D_A)\,q`$, and the first-order
condition in each quantity is

```math
p = c + \beta D_A - p'\, q + \beta\, D'_A\, q_{iA}
```

The first three terms are an ordinary Cournot: cost, delay and the market
power markup. The fourth, $`\beta\, D'_A\, q_{iA}`$, is the
**own-internalisation markup**: the $`f_i\,c'`$ of section 8 written in
passengers instead of flights, the marginal delay of the airport times the
airline's own traffic **at that airport**. Whoever does not internalise does
not have this term, and the authors summarise the two cases with an indicator
that multiplies it, 1 with internalisation and 0 without. Hence the hypothesis
testable without measuring delay as a dependent variable: the regression is of
log-fare on log-delay, the log of the airline's passengers at the airport and
the **interaction** of the two, with a positive coefficient under
internalisation.

**Data, design and finding.** Fares from the DB1B, traffic from the T-100 and
delay from the AOTP, quarterly for 2014-2015, without the slot-controlled
airports (JFK, LGA and DCA) and with airline, market and quarter fixed
effects; against reverse causality (a high fare reduces traffic, which reduces
delay), a one-year lag and an instrument from AIR-21. The interaction is
positive and significant in the aggregate; by airline type, it is positive and
significant for the full-service ones, between 0.0436 and 0.0564, and not
significant for the low-cost ones, between $`-0.0190`$ and $`0.00833`$
(Guo, Jiang and Wan 2018, Table 4, outside document). The authors' conclusion
is that full-service carriers internalise airport congestion and low-cost
carriers do not; the explanation they offer is not behavioural: low-cost
carriers choose less congested airports (Gudmundsson, Paleari and Redondi
2014).

**The criticism of the article.** It is precise and falls on the design, not
on the finding: controlling for traffic at the airport level removes the
residual market effect, but removes **with it** the channel that operates
through traffic reduction via a higher price; what is left measured in delay
is rescheduling.

**[here]** Read through the three margins of section 12, Pressuposição 3 and
"low-cost carriers do not internalise via price" are no longer
contradictory: the first states an incentive to internalise, the second
measures a specific margin, and the two statements may be true at the same
time. The reception of the article, where this reading is recorded as an open
hypothesis, is chapter 8 ([08-reception.md](08-reception.md)).

**What this means for the article.** The article measured internalisation in
delay, with the route's flights in congested and in uncongested hours as
controls; 2018 measured it in price. They are
different margins of the same theoretical object, and the comparison between
them is the natural extension that Appendix D lists
([appendix-d-extensions.md](appendix-d-extensions.md)).

## 14. Symbolic and numerical verification

The algebra of this chapter is not checked by hand. In
`src/airline_delays/theory/model.py` each function (profit, first-order
condition, slope of the reaction, toll) is a `sympy` expression with generic
$`c(\cdot)`$ and $`d(\cdot)`$; the function `as_symbols` replaces the
derivatives that appear when differentiating $`c(f_1 + f_2(f_1))`$ with the
symbols `c0`, `c1`, `c2` and `slope`, and each identity is the statement that
`simplify(lhs - rhs) == 0`, or, for the bounds on $`\lambda`$, that an
expression has the declared sign under the assumptions. There are 29
statements, and all 29 hold; the "origin" column says whose each one is. Eight
further statements of this repository, on the split of the optimum and on the
rotated demand, are checked in the same way and listed after them:

| id | eq. | origin | what it states |
|---|---|---|---|
| `eq6_social_foc` | (6) | monograph | the efficient condition is $`p - \tau - [F c' + c]/s = 0`$ |
| `eq7_follower_foc` | (7) | monograph | the follower's condition is $`p - \tau - [f_2 c' + c]/s = 0`$ |
| `eq8_reaction_slope` | (8) | monograph | $`\partial f_2/\partial f_1 = -(f_2 c'' + c')/(f_2 c'' + 2c')`$ |
| `eq8_lambda_of_x` | (8) | here | $`\lambda = (1 + x)/(2 + x)`$ with $`x = f_2 c''/c'`$ |
| `eq8_lambda_minus_half` | (8) | monograph | $`\lambda - \tfrac12 = x/(2(2 + x)) \ge 0`$, hence $`\lambda \ge \tfrac12`$ |
| `eq8_one_minus_lambda` | (8) | monograph | $`1 - \lambda = 1/(2 + x) > 0`$, hence $`\lambda < 1`$ |
| `eq8_lambda_half_when_linear` | (8) | monograph | $`\lambda = \tfrac12`$ exactly when $`c'' = 0`$ |
| `eq9_leader_foc` | (9) | monograph | the leader's condition is $`p - \tau - [f_1 c'(1 + \partial f_2/\partial f_1) + c]/s = 0`$ |
| `f1_over_f2` | (7), (9) | here | at one and the same point, $`f_1 = f_2/(1 - \lambda)`$ and $`f_1 - 2f_2 = f_2 x \ge 0`$ |
| `eq10_gap` | (10) | monograph | $`F c' - f_1 c'(1 - \lambda) = (f_2 + \lambda f_1) c'`$ |
| `eq10_two_forms` | (10) | monograph | $`(f_2 - f_1\, \partial f_2/\partial f_1) c' = (f_2 + \lambda f_1)\, \mathrm{MCD}/(f_1 + f_2)`$ |
| `eq11_symmetric` | (11) | BVD | at $`f_1 = f_2 = f^{*}`$: $`T_1^{*} = \tfrac12 (1 + \lambda^{*})\, \mathrm{MCD}^{*}`$ |
| `eq11_linear_3_4` | (11) | here | with $`c'' = 0`$ the leader's toll is $`\tfrac34`$ of $`\mathrm{MCD}^{*}`$, halfway between $`\tfrac12`$ and 1 |
| `eq11_follower_half` | (11) | BVD | the follower's toll, $`F c' - f_2 c' = f_1 c'`$, is $`\tfrac12\, \mathrm{MCD}^{*}`$ at the symmetric optimum |
| `monopoly_foc_is_social` | reference | Brueckner (2002) | the monopolist's condition coincides with the efficient one |
| `cournot_toll_half_at_symmetry` | reference | Brueckner (2002) | the Cournot toll is the rival's flights times $`c'`$: $`\tfrac12\, \mathrm{MCD}`$ at symmetry |
| `eq12_leader_foc` | (12) | monograph | with $`p = d(sF)`$: $`d + s f_1 d'(1 + \partial f_2/\partial f_1) - \tau - [f_1 c'(1 + \partial f_2/\partial f_1) + c]/s = 0`$ |
| `eq12_social_foc` | (12) | monograph | the efficient condition under inelastic demand is $`d - \tau - [F c' + c]/s = 0`$ |
| `eq12_limit_minus_1` | (12) | monograph | at $`\partial f_2/\partial f_1 = -1`$ the condition collapses to $`d - \tau - c/s = 0`$ |
| `eq12_limit_minus_half` | (12) | monograph | at $`\partial f_2/\partial f_1 = -\tfrac12`$: $`d + s f_1 d'/2 - \tau - (f_1 c'/2 + c)/s = 0`$ |
| `lambda_inelastic_general` | (12) | here | $`\partial f_2/\partial f_1 = -A/B`$ and $`-\partial f_2/\partial f_1 - \tfrac12 = f_2 (c''/s - s^2 d'')/(2B)`$: the bound holds if and only if $`c''/s \ge s^2 d''`$ |
| `lambda_linear_demand` | (12) | here | with $`d'' = 0`$: $`\partial f_2/\partial f_1 = -(k + f_2 c'')/(2k + f_2 c'')`$, $`k = c' - s^2 d' > 0`$ |
| `linear_F_star` | linear | here | $`c = a + bF`$: the efficient total is $`D/(2b)`$ |
| `linear_cournot` | linear | here | $`c = a + bF`$: each Cournot duopolist flies $`D/(3b)`$ |
| `linear_stackelberg` | linear | here | $`c = a + bF`$: the leader flies $`D/(2b)`$ and the follower $`D/(4b)`$ |
| `linear_atomistic` | linear | here | $`c = a + bF`$: the atomistic airlines fly $`D/b`$ in total, twice the efficient one |
| `linear_welfare_losses` | linear | here | $`c = a + bF`$: the loss is $`1/9`$ of $`W^{*}`$ under Cournot, $`1/4`$ under Stackelberg and everything under atomism |
| `inelastic_linear_closed_forms` | (12) linear | here | $`c = a + bF`$, $`d = d_0 - dd\,Q`$: $`f_1 = D_p/(2m)`$, $`f_2 = D_p/(4m)`$, $`F^{*} = D_p/(s^2 dd + 2b)`$ |
| `T1_equals_T2_at_stackelberg` | (10) | here | at any Stackelberg equilibrium $`f_2 = (1 - \lambda) f_1`$, hence both leave out $`f_1 c'`$, written $`T_1 = T_2`$ in the code |

| id | eq. | what it states |
|---|---|---|
| `split_welfare_total_only` | (6) | with equal costs, welfare has the same derivative in $`f_1`$ and in $`f_2`$, with or without sloping demand: it fixes $`F^{*}`$ and not its split |
| `split_tolls` | (10) | where the leader flies $`\sigma F^{*}`$, the tolls over $`\mathrm{MCD}^{*}`$ are $`1 - \sigma(1 - \lambda)`$ and $`\sigma`$; $`\sigma = \tfrac12`$ gives (11) |
| `split_three_quarters_needs_symmetry` | (11) | under linear cost the leader's toll is $`\tfrac34`$ at $`\sigma = \tfrac12`$ and at no other split |
| `split_tolls_deliver` | (10) linear | the pair of tolls of a split makes the airlines fly that split |
| `split_single_toll` | (10) linear | the two tolls are equal only at $`\sigma = \tfrac23`$, and there both are $`\tfrac23`$ |
| `split_unequal_costs` | (6) | with unequal seat costs the planner gives every flight to the cheaper airline |
| `rotation_keeps_the_optimum` | (12) linear | with the demand line turned around the efficient point, $`F^{*} = D/(2b)`$ at every slope |
| `rotation_crossing` | (12) linear | $`F/F^{*}`$ does not depend on $`d_0`$ and crosses 1 at $`dd = 2b/s^2`$ |

The numbers come from `src/airline_delays/theory/equilibrium.py`, by another
path. The follower comes from a bracketed root search: for a given $`f_1`$, the
interval is doubled until (7) changes sign and the root comes from `brentq`,
with the tolerance `XTOL` of that file. The leader is solved **on top of**
that: for each candidate $`f_1`$ the follower is solved, the slope of the
reaction is computed, (9) is evaluated and the root is sought in $`f_1`$, with
no starting point and hence no sensitivity to one. Each equilibrium records
whether the residuals of its first-order conditions were below the tolerance of
$`10^{-8}`$, and all were. `tests/test_theory.py` pins the two paths to each
other and to the committed report:

| test | what it pins |
|---|---|
| `test_holds`, parametrised over `IDENTITIES` | each of the 29 identities, by its own `check` |
| `test_reaction_slope_is_minus_one_half_under_linear_cost` | equation (8) with $`c'' = 0`$, section 5 |
| `test_leader_toll_at_symmetric_optimum_is_three_quarters_of_mcd_under_linear_cost` | the three quarters of (11), section 7 |
| `test_the_supplement_holds`, parametrised over `SUPPLEMENT` | each of the eight further statements, by its own `check` |
| `test_the_efficient_split_is_free_and_three_quarters_belongs_to_one_of_them` | three splits, three pairs of tolls and one total, section 7 |
| `test_the_demand_table_is_one_market_at_four_slopes` | the fixed point of the table of section 11, and the crossing at other levels of demand |
| `test_follower_toll_has_the_cournot_form` | the Cournot form of the follower's toll, section 7 |
| `test_inelastic_slope_bounds_hold_under_linear_demand` | the condition of A6 under linear demand, section 11 |
| `test_linear_matches_the_closed_forms` | the numbers of the linear example against the closed forms of section 8 |
| `test_quadratic_agrees_with_an_independent_nsolve` | the quadratic example solved again with `sympy.nsolve` and compared with `brentq` |
| `TestTheCommittedReportIsNotStale` | `model.json`, `figures.json`, the SVGs and `results.md` rebuilt in memory and compared with the committed copy |

The last group is what makes the chapter trustworthy: an edit in
`src/airline_delays/theory/` without regenerating the report turns the suite
red. To reproduce everything this chapter cites, two commands. The
first is offline and deterministic, takes about twenty seconds and rewrites
`reports/theory/model.json`, `reports/theory/figures.json`, the figures and
`reports/theory/results.md` with no date or commit stamp, so that
a second run changes nothing; the second runs the theory suite:

```bash
just theory
uv run pytest tests/test_theory.py -q
```

**What this means for the article.** For an identity to "hold" means that the
statement follows from the assumptions of section 2; `sympy` proves algebra,
not economics. Whether airlines behave as the model supposes is the question
the article puts to the data, and chapters 4 to 7 answer it.

## Scope and next steps

The chapter covers the model of section 4 of the monograph with its limits
made explicit, and each limit points to the next step. **One leader and one
follower.** The monograph warns that "o modelo tal como está não se aplica
diretamente ao caso brasileiro, onde a presença de dois possíveis líderes
pode alterar os resultados" (the model as it stands does not apply directly
to the Brazilian case, where the presence of two possible leaders may alter
the results) (section 4, outside document); with two agents anticipating
mutual reactions, the notion of reaction function changes and the bounds of
section 5 call for a new proof. **No competitive fringe.** Daniel (1995)
models a dominant airline plus an atomistic fringe and reaches different
results: it is another game. **The symmetry of (11).** It is a selection. With
the same cost and the same $`s`$ in the two airlines, the equal split is one of
many efficient ones, and the three quarters of the leader, the half of the
follower and the $`\lambda^{*}`$ of section 10 belong to it (section 7). So does
the statement that the leader pays more than the follower. The efficient total
and the losses do not depend on it.
With different costs, as in section 12, the split is no longer free: every
efficient flight belongs to the cheaper airline, and (11) does not apply.
**The borrowed bound of Pressuposição 2.** The condition under which it
holds, $`c''/s \ge s^2 d''`$, is from this derivation and can be violated by
convex demand. **Pressuposição 3 is verbal, and the extension is
illustrative.** Section 12 does not derive the breaking of the game, has no
choice of airport and has no price. **No capacity financing and no price as a
choice.** The model charges tolls and does not ask what is done with the
revenue, and the price is given or a function of the total, never a strategy.
The next step is chapter 4
([04-from-the-model-to-the-hypotheses.md](04-from-the-model-to-the-hypotheses.md)):
to turn the objects from here (peak traffic, the own share of the damage, the
factor $`1 - \lambda`$, market power, the entrant) into the regressors the
article estimated, with the sign each one should have.

## Where to check

The key of each number and identity in the text, in order. All are in
`reports/theory/model.json` unless another file is named; an identity is a row
of the table of section 14:

| Section | What it supports | Where |
|---|---|---|
| 2 | assumptions A1 to A8 | `assumptions` |
| 4 | the marginal congestion damage | `tolls.MCD` |
| 4 | the linear example: primitives, cost, 45 flights, 4,500 of damage | `examples.linear.primitives`, `examples.linear.cost`, `examples.linear.social_optimum.F_star`, `examples.linear.tolls_at_symmetric_optimum.MCD_star` |
| 5 | equation (8), $`x`$ and $`\lambda(x)`$ | `reaction_slope`: `expression`, `x`, `lambda_of_x` |
| 5 | the two bounds of $`\lambda`$ | `reaction_slope`: `lambda_minus_half`, `one_minus_lambda`, `lambda_lower` (0.5), `lambda_upper_exclusive` (1), `lambda_linear_cost` (0.5) |
| 5 | the slope and the three points of Figure 6 | `figures.fig6` of `reports/theory/figures.json`: `quantities.reaction_slope`, `points` |
| 5 | the quadratic example, $`\lambda`$ of 0.5488 | `examples.quadratic.cost`, `examples.quadratic.stackelberg.lam` |
| 6 | the leader flies at least twice the follower's flights | `leader_follower`: `f1`, `f1_minus_2_f2`, `statement` |
| 6 | 45 and 22.5; 39.2613 and 17.7163 | `f1` and `f2` in `examples.linear.stackelberg` and in `examples.quadratic.stackelberg` |
| 6 | the ratio 2.2161 | `comparative_statics.cost_curvature`, row $`q = 1`$, `f1_over_f2` |
| 7 | the two forms of (10) | `tolls.leader_difference_form`, `tolls.leader_share_form`; identity `eq10_two_forms` |
| 7 | the follower's toll | `tolls.follower` |
| 7 | the tolls of (11) | `tolls.leader_symmetric_share`, `tolls.follower_over_MCD` (0.5) |
| 7 | three quarters, halfway between 0.5 and 1 | `tolls`: `leader_over_MCD_linear` (0.75), `leader_over_MCD_linear_exact` (3/4), `cournot_over_MCD`, `atomistic_over_MCD`; identity `eq11_linear_3_4` |
| 4, 7 | the split of the optimum is free; the tolls at each split; the single toll | `efficient_split`; `split_welfare_total_only`, `split_tolls`, `split_three_quarters_needs_symmetry`, `split_tolls_deliver` and `split_single_toll` in `supplementary_checks` |
| 7 | the same share left out by both at the Stackelberg equilibrium, two thirds | identity `T1_equals_T2_at_stackelberg`; `examples.linear.stackelberg.T1_over_MCD` |
| 7 | charging that amount cuts traffic to three quarters of the optimum; the single toll | checks `X3-two-thirds-base` and `X3-two-thirds` of `reports/theory/extensions.json` |
| 7 | the bars of Figure 7 | `figures.fig7.quantities` of `reports/theory/figures.json` |
| 7 | 4,500, 3,375 and 2,250 | `examples.linear.tolls_at_symmetric_optimum`: `MCD_star`, `T1_star`, `T2_star` |
| 8 | the first-order conditions of the three reference cases | `benchmarks`: `cournot`, `atomistic`, `monopoly`; identities `cournot_toll_half_at_symmetry`, `monopoly_foc_is_social` |
| 8 | the closed forms under linear cost | `linear_closed_forms` |
| 8 | the losses, 0.25 and 0.1111 | `linear_closed_forms`: `loss_share_stackelberg_float`, `loss_share_cournot_float`; identity `linear_welfare_losses` |
| 8 | $`D`$ of 9,000; 30 flights each; 90 in total | `extension_lcc.duopoly_cournot.D`, `examples.linear.cournot.f1`, `examples.linear.atomistic.F` |
| 9 | the two tables | `examples.linear.cost`, `examples.quadratic.cost`; each row is the block of the same name; welfare is `welfare` (`welfare_star` at the optimum) and the loss is `loss_share` |
| 9 | the equilibrium by hand, steps 1 to 5 | `extension_lcc.duopoly_cournot.D`; `examples.linear.stackelberg`: `f1`, `f2`, `F`, `MCD`, `T1`, `T2`, `T1_over_MCD` |
| 9 | the loss, step 6 | `examples.linear.social_optimum.welfare_star`; `examples.linear.stackelberg`: `welfare`, `loss`, `loss_share` (0.25) |
| 9 | the choice of the parameters | `src/airline_delays/theory/families.py` |
| 10 | the table and Figure 8 | `comparative_statics.cost_curvature`: `q`, `F_star`, `lambda_star`, `T1_star_over_MCD`, `stackelberg_lambda`, `f1_over_f2`, `T1_over_MCD`, `loss_share`, in the order of the columns |
| 11 | equation (12) and the efficient condition | `inelastic.leader_foc`, `inelastic.social_foc` |
| 11 | the two extremes of the reaction | `inelastic`: `limit_slope_minus_one`, `limit_slope_minus_half`, `market_power_term_at_minus_half`, `internalised_term_at_minus_half`, `uninternalised_term_at_minus_half` |
| 11 | the slope under inelastic demand and the condition for its bound | `inelastic`: `slope_A`, `slope_B`, `slope_general`, `slope_bounds_condition`; identity `lambda_inelastic_general` |
| 11 | the slope under linear demand | `inelastic.slope_linear_demand`; identity `lambda_linear_demand` |
| 11 | the closed forms under linear demand | `inelastic.closed_forms`; identity `inelastic_linear_closed_forms` |
| 11 | the example with $`dd = 0.015`$ | `examples.inelastic_linear_demand`: `cost`, `demand` |
| 11 | the terms of (12): -28.5, 19, 38, 57, and the excess of 2.7143 | `examples.inelastic_linear_demand.equation_12_terms_at_stackelberg`: `market_power_term`, `internalised_term`, `uninternalised_term`, `atomistic_toll_per_seat`, `F_exceeds_optimum_by` |
| 11 | the points of Figure 9 | `figures.fig9.quantities` of `reports/theory/figures.json`: `F_stackelberg`, `F_star` |
| 11 | the fixed point, 45 flights at 300, and the crossing at 0.02 | `comparative_statics.demand_slope_pivot`; `inelastic.rotated_demand`; `rotation_keeps_the_optimum` and `rotation_crossing` in `supplementary_checks` |
| 11 | the table over $`dd`$ | `comparative_statics.demand_slope`: `dd`, `d0`, `f1`, `f2`, `F`, `F_star`, `price`, `market_power_term`, `internalised_term`, `uninternalised_term`, `loss_share`, in the order of the columns |
| 12 | an extension of this repository, not of the monograph | `extension_lcc.label` |
| 12 | the costs per seat, 200 and 170; net revenues, 12,000 and 9,000 | `extension_lcc`: `incumbent_tau`, `entrant_tau`, `triopoly.D` |
| 12 | the Stackelberg duopoly flies 67.5 | `extension_lcc.stackelberg_duopoly_F` |
| 12 | the bars and totals of Figure 10 | `figures.fig10.quantities` of `reports/theory/figures.json` |
| 14 | 29 statements, all holding | `identities`, `meta.n_identities`; `theory.n_holding` in `reports/summary.json` |
| Scope | with different costs every efficient flight belongs to the cheaper airline | `split_unequal_costs` in `supplementary_checks` |
| 14 | the residuals below the tolerance | `foc_residuals_ok`, `foc_residual_tolerance` in the `stackelberg` and `cournot` blocks |

- `src/airline_delays/theory/model.py`: the symbolic algebra, the 29 identities,
  the eight further statements and the eight assumptions.
- `src/airline_delays/theory/equilibrium.py` and
  `src/airline_delays/theory/families.py`: the numerical examples and their
  primitives.
- `reports/theory/model.json`: every number cited, by the key in the table
  above; `reports/theory/results.md` is its reading in tables.
- `reports/theory/figures.json` and `reports/theory/figures/`: Figures 7, 9 and
  10, and Figures 6 (shown in chapter 2) and 8 (shown in
  [Appendix F](appendix-f-supporting-figures.md)), with the coordinates the
  captions cite.
- `tests/test_theory.py`: what pins identities, numbers, figures and report;
  `just theory` regenerates everything.
- [bibliography.md](bibliography.md): the works cited, by author and year.
