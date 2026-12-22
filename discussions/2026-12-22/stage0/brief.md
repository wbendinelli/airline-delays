# Stage 0 brief: a stylised game of airline delays

You are given the primitives of a small game. Derive what is asked from the
primitives alone. Do not use any tool, file or web page: work from this text
only, by hand. Do not guess: if you cannot derive an item, answer null.

## Primitives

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

## Items

| Key | What to give |
|---|---|
| `Q1_F` | Equilibrium total flights at the airport, in `M, beta, theta, H_a` |
| `Q1_internalised_share` | The carrier's first-order condition has a term that is absent when the carrier ignores the effect of its own flights on delay. That term, as a share of `theta*F`; in `n` |
| `Q1_dd_dHa_sign` | The sign of the derivative of `d` with respect to `H_a`: `positive`, `negative` or `ambiguous` |
| `Q2_e` | Equilibrium effort, in `v, k, phi, sigma, omega, H_r` |
| `Q2_dd_dHr` | The derivative of `d` with respect to `H_r` |
| `Q3_slope_common` | Suppose every route has the airport's concentration, `H_r = H_a = H`. The derivative of `d` with respect to `H` |
| `Q3_threshold` | The value of `H` at which that derivative is zero |
| `Q4_short_airport` | The population slope of a regression of `d` on `H_a` alone, in `a, b, V_a, V_r, C` |
| `Q4_short_route` | The population slope of a regression of `d` on `H_r` alone |
| `Q4_both_reversed_possible` | Can both of those slopes have, at once, the sign opposite to the coefficient of their own regressor in the full equation? `yes` or `no` |
| `Q5_F_efficient` | The welfare-maximising `F`, in `M, beta, theta` |
| `Q5_n_star` | The number of carriers at which equilibrium flights equal the welfare-maximising flights |
| `Q5_toll` | The toll `tau` that makes equilibrium flights equal to the welfare-maximising flights with `n` carriers, in `M, beta, theta, n` |
| `Q6_delay_change_sign_x0` | On a route the entrant does not fly, with `x = 0`: the sign of delay after entry less delay before: `positive`, `negative` or `ambiguous` |
| `Q6_x_offset` | The `x` at which delay on such a route is the same after entry as before, in `H_0, H_1` |
| `Q7_F_total` | Total flights of the two unequal carriers in equilibrium |
| `Q7_HHI` | The Herfindahl index of their flight shares, in `M, g` |
| `Q8_share_last` | `(F_0 - F_C)/(F_P - F_C)`, in `n, beta, theta` |
| `Q8_share_first` | `(F_P - F_I)/(F_P - F_C)`, in `n, beta, theta` |
| `Q9_e_station` | Equilibrium effort when effort is paid per station, in `v, S_0, B, k, m` |
| `Q10_anticipation` | The `s` chosen when entry has probability `P`, less the `s` chosen when no entry is expected |
| `Q11_erosion_peak` | Under the variant of the route stage: the `H_r` in (0, 1) at which equilibrium effort is highest |

## Further results (optional, at most three)

Beyond the items, state up to three further results that follow from these
primitives and bear on how concentration, entry or a toll move delay. For each
give the statement, the expression or sign it claims, the assumptions it needs,
and a neighbouring false statement: a nearby claim that looks plausible and is
false in this game.

## Output

Return one JSON object and nothing else, no prose before or after it:

    {
      "answers": {"Q1_F": "<expression or word, or null>", "...": "..."},
      "derivations": {"Q1_F": "<one or two lines>", "...": "..."},
      "further": [
        {"statement": "...", "claim": "<expression or sign>", "assumptions": "...",
         "neighbouring_false_statement": "..."}
      ]
    }

Write every expression in Python syntax with these names and no others:
`M, beta, theta, delta, n, H_a, H_r, H, v, k, phi, sigma, omega, m, a, b, V_a,
V_r, C, H_0, H_1, x, tau, g, S_0, B, P, b_M, b_D, k_s`; the operators
`+ - * / **`, parentheses and `sqrt()`.
