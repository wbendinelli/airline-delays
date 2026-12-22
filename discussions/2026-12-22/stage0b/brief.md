# Stage 0b brief: three extensions of a game of airline delays

You are given the primitives of three small games. Derive what is asked from
the primitives alone. Do not use any tool, file or web page: work from this
text only, by hand. Do not guess: if you cannot derive an item, answer null.

## Game 1: dominant carriers and a fringe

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

## Game 2: an entrant on a route, in two stages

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

## Game 3: one toll, a toll by carrier, or slots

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

## Items

| Key | What to give |
|---|---|
| `X1_F` | Timing A. Equilibrium total flights `F`, in `M, beta, theta, m, r` |
| `X1_internalised_share` | Timing A. The dominant carrier's first-order condition has a term that is absent when the carrier ignores the effect of its own flights on delay, that is, when it treats the `theta*F` in its profit as a constant, evaluated at its equilibrium value. That term, at the equilibrium, as a share of `theta*F`; in `m, r` |
| `X1_merger_neutral` | The saving `Sigma` at which total flights after the merger equal total flights before it, in `M, m, r` |
| `X1_merger_change` | Total flights after the merger less total flights before it, in `M, beta, theta, m, r, Sigma` |
| `X1_merger_HHI_rise` | At the saving of `X1_merger_neutral`: `HHI` after the merger less `HHI` before it, in `m, r` |
| `X1_merger_pays` | The saving `Sigma` at which the profit of the merged carrier equals the sum of the profits its two partners made before the merger, in `M, m, r` |
| `X1_simultaneous_F` | Timing B. Equilibrium total flights, in `M, beta, theta, m, E` |
| `X1_pinned_share` | Timing B with the costlier fringe. As `s` goes to infinity: the share of total flights that one dominant carrier flies, in `M, z` |
| `X1_unequal_F` | Unequal carriers, timing A. Equilibrium total flights, in `M, beta, theta, r` and, if it matters, `g_1` |
| `X2_tough_q` | Quantities. `dPi_N/de` is negative for `psi` below a value and positive above it. That value, in `g` |
| `X2_tough_p` | Prices. The same value, in `g` |
| `X2_entry_q` | Quantities, `psi = 0`. `D_entry` is positive for `t` below a value and negative above it. That value, in `g` |
| `X2_entry_p` | Prices, `psi = 0`. The same value, in `g` |
| `X2_threat_q` | Quantities, `psi = 0`. Among the entrants that sell, `D_threat` is positive for `t` below a value and negative above it. That value, in `g` |
| `X2_equal_threat_q` | Quantities, `psi = 0`, `t = 1`. `D_threat` is positive for `g` above a value inside (0, 1) and negative below it. That value, exact |
| `X2_equal_threat_p` | Prices, `psi = 0`, `t = 1`. The same value, as a decimal number with two decimal places |
| `X2_k_bound` | Quantities, the entrant on the route. The incumbent chooses `e` to maximise `Pi_I(e) - k*e**2/2`. The second-order condition holds only if `k` is above a bound. That bound, in `v, g, psi` |
| `X3_F` | Leaders and followers. Equilibrium total flights with the charge `T`, in `M, T, beta, theta, m, k_f` |
| `X3_toll_share` | One leader, one follower, `beta = 0`. The charge `T` at which equilibrium flights equal `F_star`, divided by `theta*F_star`. A number |
| `X3_toll_share_untaxed` | The same charge, divided by `theta` times the equilibrium flights with `T = 0`. A number |
| `X3_toll_general` | `m` leaders, `k_f` followers, `beta > 0`. The charge `T` at which equilibrium flights equal `F_star`, in `M, beta, theta, m, k_f` |
| `X3_own_toll_1` | Two carriers, a toll by carrier. The `T_1` such that, with the matching `T_2`, both carriers fly their efficient flights; in `A_1, A_2, gamma, theta` |
| `X3_single_toll` | Two carriers, a single toll. The `T` at which total flights equal `F_star`; in `A_1, A_2, gamma, theta` |
| `X3_single_gap_1` | Under that single toll: the flights of carrier 1 less `f_1_star`; in `A_1, A_2, gamma, theta` |
| `X3_single_loss` | Welfare at the efficient flights less welfare under that single toll; in `A_1, A_2, gamma, theta` |
| `X3_slot_price` | Slots that trade. The price `w` at which the two carriers together want exactly `F_star` slots; in `A_1, A_2, gamma, theta` |
| `X3_equal_parts_loss` | Slots that do not trade. Welfare at the efficient flights less welfare when each carrier flies `F_star/2`; in `A_1, A_2, gamma, theta` |
| `X3_rule_leader_profit` | A rule in place of a number. The leader's profit once the follower has answered, as a function of the leader's own flights `f_1`; in `theta, f_1` and, if it matters, `M` |

## Output

Return one JSON object and nothing else, no prose before or after it:

    {
      "answers": {"X1_F": "<expression, or null>", "...": "..."},
      "derivations": {"X1_F": "<one or two lines>", "...": "..."}
    }

Write every expression in Python syntax with these names and no others:
`M, beta, theta, m, r, E, z, Sigma, g_1, g, psi, v, k, t, a, K_bar, T, k_f,
gamma, A_1, A_2, f_1`; the operators `+ - * / **`, parentheses and `sqrt()`.
An answer that uses any other name, for instance `F_star` or `s`, cannot be
read and counts as wrong. Give numbers as exact fractions (`3/5`, not `0.6`),
except the one item that asks for a decimal number.
