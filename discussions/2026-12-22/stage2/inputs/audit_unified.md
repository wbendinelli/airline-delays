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

## The statements

- `H1-share`: A carrier takes into account its own share of the congestion a flight causes: with symmetric carriers the internalised share is 1/n = H_a
- `H1-traffic`: Equilibrium traffic is M / ((beta + theta)(1 + H_a))
- `H1-sign`: Delay falls as airport concentration rises: dd/dH_a < 0
- `H2-effort`: On-time effort is (v + phi sigma omega (1 - H_r)) / k
- `H2-sign`: Delay rises with route concentration, at the constant rate phi sigma omega / k
- `H2-monopoly`: On a monopoly route the retention term is zero: effort is v/k
- `S23-parallel`: The two signs hold together, also when flights and effort come out of one profit function and the value of effort enters the flights choice (airport sign: wherever traffic is positive)
- `S23-symmetry`: Under route symmetry (H_r = H_a = H) one slope carries both effects: phi sigma omega / k - delta M / ((beta + theta)(1 + H)^2)
- `S23-either-sign`: That slope is negative below H = sqrt(delta M k / ((beta + theta) phi sigma omega)) - 1 and positive above it, and the change of sign can fall inside (0, 1)
- `S5-short`: With a < 0, b > 0 and positively correlated concentrations, the slope on either one alone moves against its own sign: a + b C/V_a > a and b + a C/V_r < b
- `S5-one-reversal`: A short slope can pass zero, but never both at once: that would need C^2 > V_a V_r
- `H3a-spillover`: A response in the airport term lowers the delay of every route of the city by delta x F(H_a), whatever the route's own concentration
- `H3a-moderation`: On a route the entrant does not fly, entry alone raises delay because H_a falls; a response x > 0 moderates the rise and offsets it in full at (H_0 - H_1)/(1 + H_0)
- `H3a-free-sign`: A response chosen in anticipation of entry changes the schedule by P (b_D - b_M)/k_s: positive if the schedule is worth more against the entrant, negative if worth less
- `H3b-free-sign`: If entry moves v and omega, route delay moves by -(Delta_v + phi sigma (1 - H_r) Delta_omega)/k: no sign without a sign on those two
- `X-cut`: Internalisation lowers traffic below what market power alone gives: F_0 > F_C
- `X-decomposition`: The part of the traffic cut that is internalisation depends on the order of the count: n theta/(n theta + (n + 1) beta) if it is added last, (n + 1) theta/((n + 1) theta + n beta) if it is added first, and the second is larger
- `X-unequal`: With two unequal carriers, HHI rises with the inequality and total traffic does not move: the traffic result is about the number of carriers, not about any rise in HHI
- `X-reference-passenger`: Without the market-share channel and with effort paid per passenger, effort is v/k for any number of carriers
- `X-reference-station`: Without the channel and with effort paid per station, effort is v S_0/(B k (m + 1) - v^2) and falls with the number of carriers
- `E1-n-star`: Cournot traffic is efficient at n* = 1 + beta/theta
- `E1-H-star`: The efficient airport concentration is theta/(beta + theta)
- `E1-toll`: The first-best toll is theta F*(1 - 1/n) - beta F*/n: the congestion a carrier leaves out, less its market power
- `E1-toll-sign`: The toll is theta F*(n - n*)/n: a charge above n*, zero at n*, a subsidy below it
- `E1-toll-slope`: The toll rises with the number of carriers: (beta + theta) F*/n^2 > 0
- `E2-congestion`: The airport effect is larger in size where each flight adds more delay: d|dD/dH_a|/d delta > 0
- `X-deterrence`: If the schedule also makes entry less likely, the marginal value of an extra response is (eta/K_e)(Pi_M - Pi_D) + P (b_D - b_M) at the schedule without the entrant; its sign is open, and it is the sign of the response when the problem is concave
- `V-erosion`: If omega fell with rivals at the rate 1/(m + 1), the route factor would be H_r (1 - H_r)/(1 + H_r), which peaks at sqrt(2) - 1. H2 has one direction, so omega is held constant in the number of carriers
