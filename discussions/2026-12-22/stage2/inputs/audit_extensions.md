# Audit brief: do the statements say when they hold?

Below are the primitives of a set of small games of airline delays, and then a
list of statements about them. Each statement has an identifier. The algebra
behind every statement has been checked by computer and is right. What has not
been checked is the wording: whether a statement, as written, claims more than
the game allows.

Work from this text only, by hand: no tool, no other file, no web page.

## Your task

Read each statement against the primitives and look for one thing: a region of
parameters, inside what the statement and the primitives declare, in which the
statement as written fails, or in which a quantity it relies on leaves its
domain. Typical cases: a result stated "for any" number of carriers that needs
a bound; flights, passengers or a share that would be negative or above one; an
interior solution assumed where a corner applies; a sign claimed on a range
wider than the one where it holds; a threshold that falls outside the range of
its parameter.

Report only what you can show. For each finding give the condition under which
the statement holds, and a numeric point at which it fails as written. A
finding that algebra does not confirm counts against you. A statement whose
primitives are not in this file is not to be examined: list it as such.

## Output

Return one JSON object and nothing else, no prose before or after it:

    {"findings": [{"check": "<identifier>",
                   "kind": "scope | domain | corner | sign | other",
                   "holds_if": "<the condition, in Python syntax>",
                   "fails_at": "<name = value, ...: a numeric point at which it fails as written>",
                   "what_fails": "<which quantity or which part of the sentence, in words>",
                   "reason": "<at most five lines>"}],
     "examined_and_sound": ["<identifier>", "..."],
     "not_examined": ["<identifier>", "..."]}

Write every expression in Python syntax with the names of the primitives.

## Primitives of the game of chapter 9


**Delay.** The delay of a carrier on a route out of an airport is
`d = delta*F - e`, where `F` is the total number of flights at the airport,
`delta > 0` is the delay each flight adds, and `e` is the carrier's on-time
effort on the route.

**Airport stage.** There are `n` symmetric carriers. Carrier `i` chooses its
flights `f_i`, taking the rivals' flights `R` as given; `F = f_i + R`. Its
profit is `f_i*(M - beta*F - theta*F)`, with `M > 0` the net value of the first
flight, `beta > 0` the slope of demand and `theta > 0` the congestion cost one
flight imposes on each flight. The equilibrium is Nash in flights and
symmetric. Airport concentration is `H_a = 1/n`.

**Behaviours.** A carrier may or may not take into account, when it chooses
`f_i`, that its own flights move the fare (the term `beta*F`) and the delay of
its own flights (the term `theta*F`). A side it ignores is treated as a
constant, evaluated at its equilibrium value. Four cases: both taken into
account (the Nash equilibrium above, `F_C`); the fare only (`F_0`); the delay
only (`F_I`); neither (`F_P`).

**Planner.** Welfare is `W(F) = M*F - beta*F**2/2 - theta*F**2`. A per-flight
toll `tau` changes the carrier's profit to `f_i*(M - tau - (beta + theta)*F)`.

**Route stage.** There are `m` symmetric carriers on a route. A carrier with
`q` passengers, facing `Q_o` passengers of its rivals, chooses its effort `e`.
Its profit is

    q*(A - B*(q + Q_o) - v*(D - e) - c - k*e**2/2) + phi*sigma*omega*((m - 1)/m)*q*(e - e_bar)

where `e_bar` is the rivals' effort, taken as given; `v > 0` is what a
passenger pays for a unit of punctuality, `k > 0` the cost of effort, and
`phi*sigma*omega > 0` the discounted value of the passengers that relative
effort retains. The equilibrium is symmetric: `e = e_bar`. Route concentration
is `H_r = 1/m`.

**A variant of the route stage.** Suppose the value of a retained passenger
falls with the number of carriers: `omega/(m + 1)` in place of `omega`.

**Effort paid per station.** In a reference case with no retention term,
effort costs `k*e**2/2` per station and not per passenger: profit is
`q*(A - B*(q + Q_o) - v*(D - e) - c) - k*e**2/2`. The carrier chooses `q` and
`e`; the equilibrium is symmetric, `Q_o = (m - 1)*q`. Write
`S_0 = A - c - v*D`.

**Entry.** A new carrier enters the airport. Airport concentration falls from
`H_0` to `H_1`, with `0 < H_1 < H_0`. The incumbents may move a share `x` of
their peak load away, and then `d = delta*(1 - x)*F(H_a) - e(H_r)`. On a route
the entrant does not fly, `H_r` does not change.

**Scheduling in anticipation.** An incumbent chooses a scheduling level `s`
that earns `b_M` per unit while it is alone on a route and `b_D` per unit once
an entrant is on it, and costs `k_s*s**2/2`. The entrant arrives with
probability `P`, which `s` does not change.

**Two unequal carriers.** Two carriers at an airport have net values `M + g`
and `M - g`, with `0 < g < M/3`. Carrier `j` earns
`f_j*(M_j - (beta + theta)*(f_1 + f_2))`.

**A regression.** Across observations, `d = a*H_a + b*H_r + u` with `a < 0`,
`b > 0`, `u` uncorrelated with both regressors, `Var(H_a) = V_a`,
`Var(H_r) = V_r` and `Cov(H_a, H_r) = C > 0`.

## Primitives of the three extension games

### Game 1: dominant carriers and a fringe

**Airport.** A flight is worth `M - (beta + theta)*F` to the carrier that flies
it, net of its costs. `F` is the total number of flights at the airport,
`M > 0`, `beta > 0` is the slope of demand and `theta > 0` the congestion cost
one flight imposes on each flight.

**Carriers.** `m` equal dominant carriers choose their flights at the same
time. Dominant carrier `i` earns `f_i*(M - (beta + theta)*F)`. A fringe of
small carriers takes fare and delay as given and supplies
`R = s*(M - (beta + theta)*F)` flights, with `s > 0`. Total flights are the
dominant carriers' flights plus `R`. Write `E = s*(beta + theta)` and
`r = E/(1 + E)`.

**Timing A (the default).** The dominant carriers move first. When it chooses
`f_i`, a dominant carrier takes the flights of the other dominant carriers as
given and takes into account how the fringe, and so `F`, will answer. The
equilibrium is Nash among the dominant carriers and symmetric.

**Timing B.** The dominant carriers and the fringe move at the same time: a
dominant carrier takes the flights of the fringe and of the other dominant
carriers as given. The fringe's supply rule holds in equilibrium.

**Index.** `HHI` is the sum, over the dominant carriers, of the squared share
of each in total flights `F`. Fringe carriers are atomistic and add nothing.

**A merger (timing A, `m >= 3`).** Two of the `m` dominant carriers become one
carrier. A flight of the merged carrier is worth `Sigma > 0` more: it earns
`h*(M + Sigma - (beta + theta)*F)` with `h` flights. The other `m - 2` dominant
carriers and the fringe are as before. "Before" is the symmetric equilibrium
with `m` carriers. "After" is the equilibrium with the merged carrier and the
`m - 2` equal others.

**Unequal carriers (timing A).** Two dominant carriers with net values
`M + g_1` and `M - g_1`, with `g_1 > 0` small enough that both fly: carrier `j`
earns `f_j*(M_j - (beta + theta)*F)`. The fringe supplies
`s*(M - (beta + theta)*F)` as before.

**A costlier fringe (timing B).** A fringe flight costs `z` more than a flight
of a dominant carrier, with `0 < z < M`: the fringe supplies
`R = s*(M - z - (beta + theta)*F)`.

### Game 2: an entrant on a route, in two stages

**Route.** An incumbent `I` and an entrant `N` sell on a route. Demands are
`p_I = a_I - q_I - g*q_N` and `p_N = a_N - q_N - g*q_I`, with `0 < g < 1`.
Each `a` is the value of the first passenger net of unit cost, so a carrier's
profit in the competition stage is its `p*q`.

**Effort.** Before they compete, the incumbent sets its on-time effort `e`.
Effort raises `a_I = A_I + v*e` and `a_N = A_N + psi*v*e`, with `v > 0`, and
`psi >= 0` the share of the benefit that also reaches the entrant's passengers.
Effort costs the incumbent `k*e**2/2`, a cost of the route.

**Competition.** In quantities, each carrier chooses its `q`. In prices, each
chooses its fare, with the demands obtained by solving the two equations above
for `q_I` and `q_N`. In both the equilibrium is Nash and both carriers sell.
Write `Pi_I(e)` and `Pi_N(e)` for the equilibrium profits of the competition
stage, before the cost of effort. Alone on the route (`q_N = 0`) the incumbent
makes the monopoly profit `Pi_M(e)`.

**Where derivatives are evaluated.** Call `a` the value of `a_I`, and `t*a` the
value of `a_N`, at the effort the incumbent keeps when it is alone on the
route. `t > 0` is the entrant's strength. Every derivative below is taken with
respect to `e`, with `A_I` and `A_N` fixed, and then evaluated at that point:
`a_I = a` and `a_N = t*a`.

**Entry.** `D_entry = dPi_I/de - dPi_M/de`: what the entrant's presence adds to
the marginal value of effort.

**Threat.** Effort is set before the entrant decides. The entrant sees `e` and
enters if `Pi_N(e)` is above an entry cost drawn uniformly from `[0, K_bar]`,
with `K_bar` large enough that the probability of entry is
`P(e) = Pi_N(e)/K_bar < 1`. The incumbent's expected profit before the cost of
effort is `V(e) = (1 - P(e))*Pi_M(e) + P(e)*Pi_I(e)`, and
`D_threat = dV/de - dPi_M/de`.

### Game 3: one toll, a toll by carrier, or slots

**Leaders and followers.** `m` leaders choose their flights at the same time.
Then `k_f` followers, who have seen the leaders' flights, choose theirs at the
same time. Every carrier pays a charge `T` per flight and earns
`f_i*(M - T - (beta + theta)*F)`, with `F` total flights. The equilibrium is
subgame perfect and symmetric within each group.

**Planner.** Welfare is `W(F) = M*F - beta*F**2/2 - theta*F**2`. Call `F_star`
the `F` that maximises it. The marginal damage at efficient traffic is
`theta*F_star`.

**Two carriers on routes of their own.** Fares are given. Carrier `i`
(`i = 1, 2`) values its flights at `A_i*f_i - gamma*f_i**2/2` before
congestion, with `gamma > 0` and `A_1 > A_2 > 0`. Congestion costs each flight
`theta*F`, with `F = f_1 + f_2`. Carrier `i` earns
`A_i*f_i - gamma*f_i**2/2 - theta*F*f_i` less what it pays, and the two choose
at the same time (Nash). Welfare is
`A_1*f_1 - gamma*f_1**2/2 + A_2*f_2 - gamma*f_2**2/2 - theta*F**2`. In this
part `f_1_star` and `f_2_star` are the flights that maximise it, both positive,
and `F_star = f_1_star + f_2_star`. Four instruments:

- *A toll by carrier.* Carrier `i` pays `T_i` per flight.
- *A single toll.* Both pay the same `T` per flight.
- *Slots that trade.* The regulator issues `F_star` slots. Total flights equal
  the number of slots, so each flight bears the congestion `theta*F_star`
  whatever one carrier does. Carrier `i` holds `h_i` slots and buys or sells at
  a price `w` per slot: it earns
  `A_i*f_i - gamma*f_i**2/2 - theta*F_star*f_i - w*(f_i - h_i)`.
- *Slots that do not trade.* Each carrier is given `F_star/2` slots and flies
  them.

**A rule in place of a number.** One leader, then one follower, `beta = 0`,
both with the same `M`. In place of a fixed charge, a carrier pays, per flight,
`theta` times the flights of its rival: carrier `i` earns
`f_i*(M - theta*(f_1 + f_2)) - theta*f_1*f_2`. Carrier 1 is the leader.

## The statements

- `X1-refill`: Of each flight a dominant carrier withholds, the fringe puts back r = E/(1 + E), with E = s (beta + theta): between zero (no supply) and one (perfectly elastic supply)
- `X1-traffic`: Traffic is M (m + r)/((beta + theta)(m + 1)): the atomistic level less the fraction (1 - r)/(m + 1) of it
- `X1-flights`: A dominant carrier flies M/((beta + theta)(m + 1)) whatever the refill, and the m of them hold the share m/(m + r) of traffic
- `X1-internalised`: A dominant carrier takes into account (1 - r) times its share of traffic; in equilibrium that is (1 - r)/(m + r)
- `X1-no-fringe`: With r = 0 the traffic and the internalised share are those of chapter 9
- `X1-elastic-fringe`: As r goes to 1 traffic goes to the atomistic level and nothing is internalised, while each dominant carrier still holds 1/(m + 1) of traffic
- `X1-stackelberg`: One dominant carrier and r = 1/2 give the linear leader and follower of chapter 3, with fares given (beta = 0) and with sloping demand
- `X1-lambda`: The refill is the lambda of chapter 3, also when the congestion cost is curved: lambda = E/(1 + E) with E = 1 + x
- `X1-number`: Fewer dominant carriers mean less traffic, at a rate proportional to 1 - r
- `X1-unequal`: Making the dominant carriers unequal around the same mean raises HHI and leaves traffic where it was (two and three carriers, any fringe)
- `X1-stronger`: If one of two dominant carriers becomes better, HHI and traffic rise together
- `X1-merger`: A merger of two dominant carriers lowers traffic if it saves less than M (1 - r)/(m + 1) a flight, the margin before it, and raises traffic if it saves more
- `X1-merger-index`: At that saving the merger raises HHI by twice the square of a partner's share and moves no traffic
- `X1-merger-pays`: The merger pays above a saving of M (1 - r)(sqrt(2) m - m - 1)/((m + 1)(m - 1)), always below the one that raises traffic; with no saving it pays only if m = 2
- `X1-simultaneous`: If the dominant carriers take the fringe's flights as given, traffic is M (m + E)/((beta + theta)(m + E + 1)), lower than when they anticipate the refill, with the same two limits
- `X1-pinned`: With that timing and a fringe whose flights cost z more, perfectly elastic supply fixes traffic at (M - z)/(beta + theta) for any m, although each dominant carrier keeps, and takes into account, the share z/(M - z)
- `X2-tough`: The incumbent's punctuality lowers the entrant's profit if psi < g/2 when they compete in quantities and if psi < g/(2 - g^2) in prices, and raises it above that
- `X2-strategic`: With psi = 0 the entrant's answer adds to the value of effort in quantities (it sells less) and takes from it in prices (it cuts its fare)
- `X2-direction`: After an entry the incumbent moves its effort in the direction of the marginal value at the effort kept without a rival, when effort is costly enough: k > 2 v^2 (2 - g psi)^2/(4 - g^2)^2
- `X2-entry`: With psi = 0 and quantities, an entrant that arrives raises the incumbent's punctuality if its strength t is below g (8 - g^2)/8 and lowers it above
- `X2-entry-prices`: In prices the threshold is g (8 - 5 g^2 + g^4)/(4 (2 - g^2))
- `X2-equal-rival`: An entrant as strong as the incumbent (t = 1) lowers punctuality when it arrives, in quantities and in prices, for every g in (0, 1)
- `X2-threat-terms`: The value of effort under a threat is the form of chapter 9: anticipation, P times the change in what effort is worth, plus deterrence, the fall in P times what entry costs
- `X2-threat`: With psi = 0 and quantities, the marginal value of effort under a threat, at the effort kept without a rival, is positive if t is below g (8 - g^2)/(4 + g^2) and negative above, whatever the spread of entry costs
- `X2-order`: There is always a range of entrants whose threat raises punctuality and whose arrival lowers it: in quantities g/2 < g (8 - g^2)/8 < g (8 - g^2)/(4 + g^2), and in prices the threat still raises it where the arrival is neutral
- `X2-equal-threat`: The threat of an equal entrant raises punctuality if g is above a value inside (0, 1) and lowers it below: (sqrt(17) - 3)/2, about 0.56, in quantities, and between 0.51 and 0.52, a root of g^4 - g^3 - 4 g^2 + 10 g - 4, in prices
- `X2-shared`: If the entrant's passengers receive at least g/2 of the benefit of the effort, the arrival and the threat both lower it, whatever the entrant's strength, while both sell (quantities)
- `X3-two-thirds`: With a leader, a follower and linear congestion cost, one toll of 2/3 of the marginal damage at efficient traffic, equal for both, restores efficient traffic
- `X3-two-thirds-base`: The damage is the one at efficient traffic: the same toll is 4/9 of the damage at untaxed traffic, and 2/3 of the latter would cut traffic to 3/4 of the efficient level
- `X3-two-thirds-why`: Under any single toll the leader flies 2/3 and the follower 1/3, and both leave 2/3 of the damage out: the leader counts half of its share, the follower all of its own
- `X3-together`: If the two carriers move together the single toll is 1/2 of the damage, not 2/3; with n carriers moving together it is (n - 1)/n
- `X3-order-of-moves`: With m leaders and k followers the single toll is 1 - 1/N of the damage, with N = (m + 1)(k + 1) - 1: the airport behaves like N carriers that move together
- `X3-sloping-demand`: With sloping demand the single toll is theta F*(1 - 1/N) - beta F*/N, the toll of chapter 9's extension when no one follows; with a leader and a follower it is (2 theta - beta) F*/3
- `X3-curved-cost`: With a convex congestion cost the leader and follower need (2 + x)/(3 + x) of the damage, x = f_2 c''/c': 2/3 when the cost is linear, more when it is convex, below 1
- `X3-two-tolls`: The tolls of chapter 3, 3/4 for the leader and 1/2 for the follower, reach the same efficient total with equal flights; the single toll reaches it with flights of 2 to 1
- `X3-by-carrier`: With unequal carriers the toll that gives each its efficient flights is theta (F* - f_i*): the larger the carrier, the lower its toll (two to four carriers)
- `X3-single-total`: The single toll that restores the efficient total is theta F*(n - 1)/n, the average of the tolls by carrier, however unequal the carriers (two to four carriers)
- `X3-single-split`: Under it a carrier's flights are off by theta (F*/n - f_i*)/(gamma + theta): the large fly too little and the small too much (two to four carriers)
- `X3-single-loss`: The loss is (gamma/2)(theta/(gamma + theta))^2 F*^2 (HHI* - 1/n): zero when the carriers are alike, rising with concentration (two to four carriers)
- `X3-slots`: F* slots that can be bought and sold trade at the full damage theta F* and give every carrier its efficient flights, whoever held them first (two to four carriers)
- `X3-slots-used`: At that allocation a slot is worth flying: leaving it idle would lose theta (F* - f_i*), which is positive with more than one carrier (two to four carriers)
- `X3-history`: F* slots given by any rule and not traded fix the total and lose (gamma/2) times the sum of the squared gaps to the efficient flights (two to four carriers)
- `X3-quiet`: Under a toll a carrier still counts the delay of its own flights, theta f_i, which is H1; with a binding number of slots that term is zero
- `X3-rule`: Announced as a rule, theta times the flights of the others, the toll by carrier gives the efficient flights and needs only theta and the flights (two to four carriers)
- `X3-rule-leader`: With a leader and equal costs that rule still gives efficient traffic, but the leader's profit rises in its own flights up to F*: it takes them all
- `X3-route`: With the number of slots fixed, delay still rises with route concentration, at phi sigma omega/k, and no longer depends on airport concentration
