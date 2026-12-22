# Stage 0, referee

Three answer sheets to the brief below were written independently, by three
different models. You are the referee. You do not have the correct answers.

For each item:

1. Compare the three answers. Two expressions that are algebraically equal
   agree, however they are written.
2. Where they disagree, or where they agree and a derivation looks wrong,
   derive the item again from the primitives and decide. Agreement among
   sheets is not an argument: a majority can be wrong.
3. Give the final answer in the brief's format.

For the sheets' further results: derive each again from the primitives. Keep the
ones you stand by, and say in one line why you reject each of the others.

Do not use any tool, file or web page. Work from this text only, by hand.

Return one JSON object and nothing else:

    {
      "answers": {"Q1_F": "...", "...": "..."},
      "adjudication": {"Q1_F": "<agreed | disagreed: which sheet was wrong and why>", "...": "..."},
      "further": [ every further result of the sheets that you derived again and stand
                   by, duplicates merged into one entry, in the brief's format, each
                   with "from": ["<sheet>", ...] ],
      "rejected": [ {"from": "<sheet>", "statement": "...", "why": "<one line>"} ]
    }

---- THE BRIEF ----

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

---- SHEET A ----

{
 "answers": {
  "Q1_F": "M/((beta+theta)*(1+H_a))",
  "Q1_internalised_share": "1/n",
  "Q1_dd_dHa_sign": "negative",
  "Q2_e": "(v + phi*sigma*omega*(1 - H_r))/k",
  "Q2_dd_dHr": "phi*sigma*omega/k",
  "Q3_slope_common": "-delta*M/((beta+theta)*(1+H)**2) + phi*sigma*omega/k",
  "Q3_threshold": "sqrt(delta*M*k/((beta+theta)*phi*sigma*omega)) - 1",
  "Q4_short_airport": "a + b*C/V_a",
  "Q4_short_route": "b + a*C/V_r",
  "Q4_both_reversed_possible": "no",
  "Q5_F_efficient": "M/(beta + 2*theta)",
  "Q5_n_star": "(beta + theta)/theta",
  "Q5_toll": "M*(n*theta - beta - theta)/(n*(beta + 2*theta))",
  "Q6_delay_change_sign_x0": "positive",
  "Q6_x_offset": "(H_0 - H_1)/(1 + H_0)",
  "Q7_F_total": "2*M/(3*(beta+theta))",
  "Q7_HHI": "1/2 + 9*g**2/(2*M**2)",
  "Q8_share_last": "n*theta/(beta*(n+1) + theta*n)",
  "Q8_share_first": "theta*(n+1)/(beta*n + theta*(n+1))",
  "Q9_e_station": "v*S_0/(k*B*(m+1) - v**2)",
  "Q10_anticipation": "P*(b_D - b_M)/k_s",
  "Q11_erosion_peak": "sqrt(2) - 1"
 },
 "derivations": {
  "Q1_F": "FOC M - (beta+theta)*F - (beta+theta)*f_i = 0 with f_i = F/n gives F = M*n/((beta+theta)*(n+1)); n/(n+1) = 1/(1+H_a) since n = 1/H_a.",
  "Q1_internalised_share": "The own-delay term in the FOC is theta*f_i; theta*f_i/(theta*F) = f_i/F = 1/n.",
  "Q1_dd_dHa_sign": "dd/dH_a = delta*dF/dH_a = -delta*M/((beta+theta)*(1+H_a)**2) < 0; e depends only on H_r.",
  "Q2_e": "Route FOC in e: q*v - q*k*e + phi*sigma*omega*((m-1)/m)*q = 0, and (m-1)/m = 1 - H_r.",
  "Q2_dd_dHr": "d = delta*F - e(H_r) with de/dH_r = -phi*sigma*omega/k, so dd/dH_r = phi*sigma*omega/k.",
  "Q3_slope_common": "Sum of the airport and route derivatives at H_a = H_r = H: delta*dF/dH + phi*sigma*omega/k.",
  "Q3_threshold": "Set the derivative to zero: (1+H)**2 = delta*M*k/((beta+theta)*phi*sigma*omega), take the positive root and subtract 1.",
  "Q4_short_airport": "Short slope = Cov(d,H_a)/V_a = (a*V_a + b*C)/V_a.",
  "Q4_short_route": "Short slope = Cov(d,H_r)/V_r = (a*C + b*V_r)/V_r.",
  "Q4_both_reversed_possible": "Both reversals need b*C > |a|*V_a and |a|*C > b*V_r; multiplying gives C**2 > V_a*V_r, which Cauchy-Schwarz rules out.",
  "Q5_F_efficient": "W'(F) = M - beta*F - 2*theta*F = 0.",
  "Q5_n_star": "Set M*n/((beta+theta)*(n+1)) = M/(beta+2*theta), giving n*theta = beta + theta.",
  "Q5_toll": "With toll, FOC gives F = (M - tau)*n/((beta+theta)*(n+1)); set equal to M/(beta+2*theta) and solve for tau.",
  "Q6_delay_change_sign_x0": "With x = 0 and H_r unchanged, delay change = delta*(F(H_1) - F(H_0)); F falls in H_a and H_1 < H_0, so the change is positive.",
  "Q6_x_offset": "Solve (1-x)*F(H_1) = F(H_0) with F(H) proportional to 1/(1+H), so (1+H_1)/(1+H_0) = 1 - x.",
  "Q7_F_total": "Two FOCs f_j = (M_j - (beta+theta)*F)/(beta+theta) with M_1 + M_2 = 2M give F = 2M/(3*(beta+theta)).",
  "Q7_HHI": "Shares are 1/2 +/- 3g/(2M); their squares sum to 1/2 + 9*g**2/(2*M**2).",
  "Q8_share_last": "F_0 = M*n/(beta*(n+1)+theta*n), F_C = M*n/((beta+theta)*(n+1)), F_P = M/(beta+theta); the ratio reduces to n*theta/(beta*(n+1)+theta*n).",
  "Q8_share_first": "F_I = M*n/(beta*n+theta*(n+1)); F_P - F_I = M*theta/((beta+theta)*(beta*n+theta*(n+1))); ratio to F_P - F_C reduces to theta*(n+1)/(beta*n+theta*(n+1)).",
  "Q9_e_station": "FOC in e: v*q = k*e. FOC in q with Q_o taken as given: S_0 + v*e - B*(m+1)*q = 0. Substitute q = k*e/v and solve.",
  "Q10_anticipation": "Expected marginal value of s is (1-P)*b_M + P*b_D, so s* = ((1-P)*b_M + P*b_D)/k_s; subtract the P = 0 value b_M/k_s.",
  "Q11_erosion_peak": "Retention term becomes H_r*(1-H_r)/(1+H_r) times phi*sigma*omega; maximise H*(1-H)/(1+H), whose FOC is H**2 + 2*H - 1 = 0, so H = sqrt(2) - 1 in (0,1)."
 },
 "further": [
  {
   "statement": "Nash flights exceed or fall short of the welfare optimum depending on the number of carriers: F_C is below F_eff exactly when n is below (beta+theta)/theta.",
   "claim": "F_C < F_eff iff n < (beta+theta)/theta; F_C > F_eff iff n > (beta+theta)/theta, where F_C = M*n/((beta+theta)*(n+1)) and F_eff = M/(beta+2*theta).",
   "assumptions": "Symmetric Nash equilibrium in flights, interior solution, beta > 0, theta > 0, n >= 2.",
   "neighbouring_false_statement": "Nash equilibrium flights always exceed welfare-maximising flights whatever n, so entry always makes the airport more congested than it should be."
  },
  {
   "statement": "The Pigouvian toll that makes Nash flights efficient is a tax (positive) exactly when the airport has more than (beta+theta)/theta carriers.",
   "claim": "tau > 0 iff n > (beta+theta)/theta, with tau = M*(n*theta - beta - theta)/(n*(beta+2*theta)).",
   "assumptions": "A per-flight toll enters each carrier's profit as stated, symmetric carriers, M > 0, beta > 0, theta > 0, n >= 2.",
   "neighbouring_false_statement": "The correcting toll equals the marginal congestion cost at the optimum, tau = theta*F_eff, for every n."
  },
  {
   "statement": "On a route, more concentration raises delay because lower effort follows: delay rises with H_r at rate phi*sigma*omega/k.",
   "claim": "dd/dH_r = phi*sigma*omega/k > 0, with e = (v + phi*sigma*omega*(1 - H_r))/k decreasing in H_r.",
   "assumptions": "Retention term present with phi*sigma*omega > 0, k > 0, symmetric effort e = e_bar, airport flights held fixed.",
   "neighbouring_false_statement": "More concentration on a route lowers delay, because each carrier internalises its rivals' effort, so dd/dH_r = -phi*sigma*omega/k."
  }
 ]
}

---- SHEET B ----

{
 "answers": {
  "Q1_F": "M/((beta + theta)*(1 + H_a))",
  "Q1_internalised_share": "1/n",
  "Q1_dd_dHa_sign": "negative",
  "Q2_e": "(v + phi*sigma*omega*(1 - H_r))/k",
  "Q2_dd_dHr": "phi*sigma*omega/k",
  "Q3_slope_common": "phi*sigma*omega/k - delta*M/((beta + theta)*(1 + H)**2)",
  "Q3_threshold": "sqrt(delta*M*k/((beta + theta)*phi*sigma*omega)) - 1",
  "Q4_short_airport": "a + b*C/V_a",
  "Q4_short_route": "b + a*C/V_r",
  "Q4_both_reversed_possible": "no",
  "Q5_F_efficient": "M/(beta + 2*theta)",
  "Q5_n_star": "1 + beta/theta",
  "Q5_toll": "M*(n*theta - beta - theta)/(n*(beta + 2*theta))",
  "Q6_delay_change_sign_x0": "positive",
  "Q6_x_offset": "(H_0 - H_1)/(1 + H_0)",
  "Q7_F_total": "2*M/(3*(beta + theta))",
  "Q7_HHI": "1/2 + 9*g**2/(2*M**2)",
  "Q8_share_last": "n*theta/(n*(beta + theta) + beta)",
  "Q8_share_first": "(n + 1)*theta/(n*(beta + theta) + theta)",
  "Q9_e_station": "v*S_0/(B*k*(m + 1) - v**2)",
  "Q10_anticipation": "P*(b_D - b_M)/k_s",
  "Q11_erosion_peak": "sqrt(2) - 1"
 },
 "derivations": {
  "Q1_F": "FOC: M - (beta+theta)*F - (beta+theta)*f_i = 0; symmetry f_i = F/n = H_a*F gives F = M/((beta+theta)*(1+H_a)).",
  "Q1_internalised_share": "The term absent when own delay is ignored is theta*f_i = theta*F/n, a share 1/n of theta*F.",
  "Q1_dd_dHa_sign": "With e fixed by the route stage, dd/dH_a = delta*dF/dH_a = -delta*M/((beta+theta)*(1+H_a)**2) < 0.",
  "Q2_e": "FOC in e: q*(v - k*e) + phi*sigma*omega*((m-1)/m)*q = 0; q cancels and (m-1)/m = 1 - H_r.",
  "Q2_dd_dHr": "d = delta*F - e and de/dH_r = -phi*sigma*omega/k, so dd/dH_r = +phi*sigma*omega/k.",
  "Q3_slope_common": "Set H_a = H_r = H in d = delta*M/((beta+theta)*(1+H)) - (v + phi*sigma*omega*(1-H))/k and differentiate.",
  "Q3_threshold": "Slope zero: (1+H)**2 = delta*M*k/((beta+theta)*phi*sigma*omega); take the positive root. It is interior only if that ratio lies between 1 and 4.",
  "Q4_short_airport": "Cov(d,H_a)/V_a = (a*V_a + b*C)/V_a.",
  "Q4_short_route": "Cov(d,H_r)/V_r = (b*V_r + a*C)/V_r.",
  "Q4_both_reversed_possible": "Both reversed needs b*C > -a*V_a and -a*C > b*V_r; multiplying gives C**2 > V_a*V_r, which violates Cauchy-Schwarz.",
  "Q5_F_efficient": "W'(F) = M - beta*F - 2*theta*F = 0; W is concave.",
  "Q5_n_star": "n/((n+1)*(beta+theta)) = 1/(beta+2*theta) gives n*theta = beta + theta.",
  "Q5_toll": "Tolled equilibrium F = n*(M-tau)/((n+1)*(beta+theta)); set equal to M/(beta+2*theta) and solve for tau. Negative (a subsidy) when n < 1 + beta/theta.",
  "Q6_delay_change_sign_x0": "H_r and so e are unchanged; H_a falls, so F rises and delay rises by delta*(F(H_1)-F(H_0)) > 0.",
  "Q6_x_offset": "(1-x)/(1+H_1) = 1/(1+H_0), so x = 1 - (1+H_1)/(1+H_0).",
  "Q7_F_total": "FOCs: M_j = (beta+theta)*(F + f_j); summing, 2*M = 3*(beta+theta)*F.",
  "Q7_HHI": "f_j = (M/3 +/- g)/(beta+theta), shares 1/2 +/- 3*g/(2*M); sum of squares = 1/2 + 9*g**2/(2*M**2).",
  "Q8_share_last": "F_0 = n*M/(n*(beta+theta)+beta), F_C = n*M/((n+1)*(beta+theta)), F_P = M/(beta+theta); F_P-F_C = M/((n+1)*(beta+theta)); take the ratio.",
  "Q8_share_first": "F_I = n*M/(n*(beta+theta)+theta), so F_P-F_I = M*theta/((beta+theta)*(n*(beta+theta)+theta)); divide by F_P-F_C.",
  "Q9_e_station": "FOCs: v*q = k*e and S_0 + v*e = B*(m+1)*q; substitute q = k*e/v. Second-order condition: 2*B*k > v**2.",
  "Q10_anticipation": "Expected marginal benefit is (1-P)*b_M + P*b_D = k_s*s; subtract b_M/k_s.",
  "Q11_erosion_peak": "1/(m+1) = H_r/(1+H_r), so maximise H_r*(1-H_r)/(1+H_r); FOC 1 - 2*H_r - H_r**2 = 0, root sqrt(2)-1."
 },
 "further": [
  {
   "statement": "If entry lowers concentration from H_0 to H_1 both at the airport and on the route, with no load moved, delay changes by the congestion increase less the effort increase, so its sign is ambiguous. Delay falls when phi*sigma*omega/k exceeds delta*M/((beta+theta)*(1+H_0)*(1+H_1)).",
   "claim": "(H_0 - H_1)*(delta*M/((beta + theta)*(1 + H_0)*(1 + H_1)) - phi*sigma*omega/k)",
   "assumptions": "Symmetric equilibria before and after entry; H_a = H_r at both dates; x = 0; baseline retention term without erosion.",
   "neighbouring_false_statement": "Entry on a route the entrant flies always lowers delay there, because competition raises on-time effort."
  },
  {
   "statement": "A per-flight toll lowers delay only through the number of flights; equilibrium effort does not respond to it. The welfare-maximising toll is positive only if n > 1 + beta/theta and is a subsidy, which raises delay, below that number.",
   "claim": "-delta*n/((n + 1)*(beta + theta))",
   "assumptions": "The claim is the derivative of d with respect to tau; symmetric carriers, tau < M, effort set at the route stage with effort cost per passenger and not affected by tau.",
   "neighbouring_false_statement": "The welfare-maximising toll is positive for every n > 1, because each carrier ignores the delay it imposes on its rivals."
  },
  {
   "statement": "With two unequal carriers, a larger gap g raises the Herfindahl index but leaves total flights, and so delay at given effort, unchanged. Concentration that comes from asymmetry does not lower delay as a fall in the number of carriers does.",
   "claim": "0",
   "assumptions": "The claim is the derivative of d with respect to g; two carriers, 0 < g < M/3 so both fly, mean net value M held fixed, route effort held fixed.",
   "neighbouring_false_statement": "Any rise in the airport Herfindahl index, including one caused by a larger gap between two carriers, lowers total flights and delay."
  }
 ]
}

---- SHEET C ----

{
 "answers": {
  "Q1_F": "M/((beta+theta)*(1+H_a))",
  "Q1_internalised_share": "1/n",
  "Q1_dd_dHa_sign": "negative",
  "Q2_e": "(v+phi*sigma*omega*(1-H_r))/k",
  "Q2_dd_dHr": "phi*sigma*omega/k",
  "Q3_slope_common": "phi*sigma*omega/k-delta*M/((beta+theta)*(1+H)**2)",
  "Q3_threshold": "sqrt(delta*M*k/((beta+theta)*phi*sigma*omega))-1",
  "Q4_short_airport": "a+b*C/V_a",
  "Q4_short_route": "b+a*C/V_r",
  "Q4_both_reversed_possible": "no",
  "Q5_F_efficient": "M/(beta+2*theta)",
  "Q5_n_star": "1+beta/theta",
  "Q5_toll": "M*(n*theta-beta-theta)/(n*(beta+2*theta))",
  "Q6_delay_change_sign_x0": "positive",
  "Q6_x_offset": "(H_0-H_1)/(1+H_0)",
  "Q7_F_total": "2*M/(3*(beta+theta))",
  "Q7_HHI": "1/2+9*g**2/(2*M**2)",
  "Q8_share_last": "n*theta/(n*(beta+theta)+beta)",
  "Q8_share_first": "(n+1)*theta/(n*(beta+theta)+theta)",
  "Q9_e_station": "v*S_0/(k*B*(m+1)-v**2)",
  "Q10_anticipation": "P*(b_D-b_M)/k_s",
  "Q11_erosion_peak": "sqrt(2)-1"
 },
 "derivations": {
  "Q1_F": "FOC M-(beta+theta)*F-(beta+theta)*f_i=0 with f_i=F*H_a.",
  "Q1_internalised_share": "The extra term is theta*f_i = theta*F/n.",
  "Q1_dd_dHa_sign": "F falls in H_a and delta>0, with e unaffected by H_a.",
  "Q2_e": "FOC in e: q*(v-k*e+phi*sigma*omega*(m-1)/m)=0, with (m-1)/m=1-H_r.",
  "Q2_dd_dHr": "d=delta*F-e and de/dH_r=-phi*sigma*omega/k.",
  "Q3_slope_common": "Differentiate delta*M/((beta+theta)*(1+H))-(v+phi*sigma*omega*(1-H))/k.",
  "Q3_threshold": "Set the slope to zero and take the positive root of (1+H)**2. It lies in (0,1) only if the ratio under the root is between 1 and 4.",
  "Q4_short_airport": "Cov(d,H_a)/V_a.",
  "Q4_short_route": "Cov(d,H_r)/V_r.",
  "Q4_both_reversed_possible": "Both reversals require V_a/C < b/(-a) < C/V_r, so C**2>V_a*V_r, which violates Cauchy-Schwarz.",
  "Q5_F_efficient": "W'(F)=M-(beta+2*theta)*F=0.",
  "Q5_n_star": "Set M*n/((beta+theta)*(n+1)) equal to M/(beta+2*theta).",
  "Q5_toll": "Set (M-tau)*n/((beta+theta)*(n+1)) equal to M/(beta+2*theta).",
  "Q6_delay_change_sign_x0": "H_a falls so F rises, and e is unchanged because H_r is unchanged.",
  "Q6_x_offset": "(1-x)/(1+H_1)=1/(1+H_0).",
  "Q7_F_total": "Sum the two FOCs: 2*M-3*(beta+theta)*F=0.",
  "Q7_HHI": "The shares are 1/2 plus or minus 3*g/(2*M).",
  "Q8_share_last": "F_C=M/(s*(1+1/n)), F_0=M/(s+beta/n), F_P=M/s, with s=beta+theta.",
  "Q8_share_first": "Same as above, with F_I=M/(s+theta/n).",
  "Q9_e_station": "q=(S_0+v*e)/(B*(m+1)) and k*e=v*q. An interior solution needs k*B*(m+1)>v**2.",
  "Q10_anticipation": "s=((1-P)*b_M+P*b_D)/k_s, compared with b_M/k_s.",
  "Q11_erosion_peak": "e=(v+phi*sigma*omega*H_r*(1-H_r)/(1+H_r))/k. The FOC is 1-2*H_r-H_r**2=0."
 },
 "further": [
  {
   "statement": "A marginal per-flight toll lowers delay at every airport, and by less where the airport is more concentrated.",
   "claim": "-delta/((beta+theta)*(1+H_a))",
   "assumptions": "Symmetric Nash in flights with positive flights (tau<M). Route effort does not depend on tau.",
   "neighbouring_false_statement": "A marginal toll lowers delay more at more concentrated airports."
  },
  {
   "statement": "The welfare-maximising toll on flights falls with airport concentration and is a subsidy when H_a exceeds theta/(beta+theta). It equals the uninternalised congestion cost less the market-power markup.",
   "claim": "M*(theta-H_a*(beta+theta))/(beta+2*theta)",
   "assumptions": "Symmetric carriers, welfare W(F) as given, which excludes on-time effort.",
   "neighbouring_false_statement": "The optimal toll is theta*F*(1-H_a) at the efficient F, so it is never negative when H_a<=1."
  },
  {
   "statement": "When route and airport concentration move together, delay is convex in H: it falls with concentration below the threshold and rises above it, with an interior turning point only for a bounded range of parameters.",
   "claim": "1 < delta*M*k/((beta+theta)*phi*sigma*omega) < 4",
   "assumptions": "H_r=H_a=H, treated as continuous on (0,1). Symmetric equilibria at both stages.",
   "neighbouring_false_statement": "Delay is an inverted U in common concentration, highest at the threshold."
  }
 ]
}
