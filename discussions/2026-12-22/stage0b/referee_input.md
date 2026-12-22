# Stage 0b, referee

Three answer sheets to the brief below were written independently, by three
different models. You are the referee. You do not have the correct answers.

For each item:

1. Compare the three answers. Two expressions that are algebraically equal
   agree, however they are written.
2. Where they disagree, or where they agree and a derivation looks wrong,
   derive the item again from the primitives and decide. Agreement among
   sheets is not an argument: a majority can be wrong.
3. Give the final answer in the brief's format.

Do not use any tool, file or web page. Work from this text only, by hand.

Return one JSON object and nothing else:

    {
      "answers": {"X1_F": "...", "...": "..."},
      "adjudication": {"X1_F": "<agreed | disagreed: which sheet was wrong and why>", "...": "..."}
    }

---- THE BRIEF ----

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

---- SHEET A ----

{
 "answers": {
  "X1_F": "M*(m+r)/((m+1)*(beta+theta))",
  "X1_internalised_share": "(1-r)/(m+r)",
  "X1_merger_neutral": "M*(1-r)/(m+1)",
  "X1_merger_change": "((m+1)*Sigma - M*(1-r))/(m*(m+1)*(beta+theta))",
  "X1_merger_HHI_rise": "2/(m+r)**2",
  "X1_merger_pays": "M*(1-r)*(m*sqrt(2)-m-1)/((m+1)*(m-1))",
  "X1_simultaneous_F": "M*(m+E)/((beta+theta)*(m+1+E))",
  "X1_pinned_share": "z/(M-z)",
  "X1_unequal_F": "M*(2+r)/(3*(beta+theta))",
  "X2_tough_q": "g/2",
  "X2_tough_p": "g/(2-g**2)",
  "X2_entry_q": "g*(8-g**2)/8",
  "X2_entry_p": "g*(8-5*g**2+g**4)/(4*(2-g**2))",
  "X2_threat_q": "g*(8-g**2)/(g**2+4)",
  "X2_equal_threat_q": "(sqrt(17)-3)/2",
  "X2_equal_threat_p": "0.51",
  "X2_k_bound": "2*v**2*(2-g*psi)**2/(4-g**2)**2",
  "X3_F": "(M-T)*(k_f*m+k_f+m)/((beta+theta)*(k_f+1)*(m+1))",
  "X3_toll_share": "2/3",
  "X3_toll_share_untaxed": "4/9",
  "X3_toll_general": "M*(1-(beta+theta)*(k_f+1)*(m+1)/((beta+2*theta)*(k_f*m+k_f+m)))",
  "X3_own_toll_1": "theta*(gamma*A_2+2*theta*(A_2-A_1))/(gamma*(gamma+4*theta))",
  "X3_single_toll": "theta*(A_1+A_2)/(2*(gamma+4*theta))",
  "X3_single_gap_1": "theta*(A_2-A_1)/(2*gamma*(gamma+theta))",
  "X3_single_loss": "theta**2*(A_1-A_2)**2/(4*gamma*(gamma+theta)**2)",
  "X3_slot_price": "theta*(A_1+A_2)/(gamma+4*theta)",
  "X3_equal_parts_loss": "(A_1-A_2)**2/(4*gamma)",
  "X3_rule_leader_profit": "theta*f_1**2"
 },
 "derivations": {
  "X1_F": "Timing A FOC per dominant carrier: P = c*f*(1-r), with c=beta+theta and dF/df_i=1-r. Solving with F=(M-P)/c gives F = M(m+r)/((m+1)c).",
  "X1_internalised_share": "Absent term is theta*f*(1-r). Divided by theta*F, with f/F = 1/(m+r), gives (1-r)/(m+r).",
  "X1_merger_neutral": "With n carriers and total value V, F = (V + rM)/(c(n+1)). After the merger V = (m-1)M + Sigma, so setting F equal to the before value gives Sigma = M(1-r)/(m+1).",
  "X1_merger_change": "F_after - F_before = [(m+1)Sigma - M(1-r)]/(m(m+1)c), using the same F formula.",
  "X1_merger_HHI_rise": "At the neutral saving, before shares are 1/(m+r) each; after, the merged carrier has 2/(m+r) and the others 1/(m+r). HHI rises by 2/(m+r)^2.",
  "X1_merger_pays": "Profit of carrier j is (V_j - cF)^2(1+E)/c. Equating the merged profit to twice the pre-merger partner profit gives M+Sigma-cF_after = sqrt(2)M(1-r)/(m+1), solved for Sigma.",
  "X1_simultaneous_F": "Timing B: dF/df_i = 1, so the FOC is P = c*f. With the fringe R = sP and E=sc, F = M(m+E)/(c(m+1+E)).",
  "X1_pinned_share": "As s goes to infinity, the fringe margin forces M-z-cF to 0, so P=z, f=z/c, F=(M-z)/c. The share is z/(M-z).",
  "X1_unequal_F": "Total flights depend only on the sum of values, F=(sum V + rM)/(3c) with n=2, so g_1 cancels: F = M(2+r)/(3c).",
  "X2_tough_q": "q_N = (2a_N - g a_I)/(4-g^2), so dPi_N/de has the sign of 2psi - g. The threshold is psi = g/2.",
  "X2_tough_p": "p_N = [(2-g^2)a_N - g a_I]/(4-g^2), so the sign is that of (2-g^2)psi - g. The threshold is psi = g/(2-g^2).",
  "X2_entry_q": "D_entry = 4(2-gt)/(4-g^2)^2 - 1/2 (per a v, psi=0). Setting it to zero gives t = g(8-g^2)/8.",
  "X2_entry_p": "Price profit is p^2/(1-g^2), with p_I = a[(2-g^2)-gt]/(4-g^2). Setting D_entry=0 gives t = g(8-5g^2+g^4)/(4(2-g^2)).",
  "X2_threat_q": "D_threat = P'(Pi_I-Pi_M)+P*D_entry, and P' and P share the 1/K_bar factor. The sign reduces to (2t-g)*g*[-2(g^2+4)t^2+g(20-g^2)t+g^2(g^2-8)]. Its roots are t=g/2 and t=g(8-g^2)/(g^2+4), so the threshold is the second root.",
  "X2_equal_threat_q": "At t=1 the sign is that of (g-2)^2(g^2+3g-2). The root in (0,1) is (sqrt(17)-3)/2, about 0.5616.",
  "X2_equal_threat_p": "Numerical root of the sign of Pi_N'(Pi_I-Pi_M)+Pi_N*D_entry at t=1 in the price game. Evaluation gives a sign change between g=0.51 (negative) and g=0.52 (positive), root about 0.5109.",
  "X2_k_bound": "Pi_I = (2a_I - g a_N)^2/(4-g^2)^2, so Pi_I'' = 2v^2(2-g*psi)^2/(4-g^2)^2. The second-order condition needs k above this.",
  "X3_F": "Followers: f = (a - cL)/(c(k+1)). Leaders: a - cF = c f/(k+1), with a = M-T. Solving gives P = a/((k+1)(m+1)), and F = (a-P)/c.",
  "X3_toll_share": "With beta=0, m=k=1: F_star = M/(2theta) and T = M/3, so T/(theta*F_star) = 2/3.",
  "X3_toll_share_untaxed": "With T=0, F = 3M/(4theta), so theta*F = 3M/4 and T/(theta*F) = (M/3)/(3M/4) = 4/9.",
  "X3_toll_general": "F_star = M/(beta+2theta) from W'=0. Setting X3_F equal to F_star and solving for T gives the expression.",
  "X3_own_toll_1": "Efficient flights satisfy f_i* = (A_i-2theta F*)/gamma, F* = (A_1+A_2)/(gamma+4theta). Matching the carrier FOC gives T_1 = theta*f_2*.",
  "X3_single_toll": "Summing the two FOCs gives F = (A_1+A_2-2T)/(gamma+3theta). Setting F = F_star = (A_1+A_2)/(gamma+4theta) gives T = theta(A_1+A_2)/(2(gamma+4theta)).",
  "X3_single_gap_1": "Under the single toll, f_1 = (A_1-theta F*-T)/(gamma+theta). Subtracting f_1* and simplifying gives theta(A_2-A_1)/(2gamma(gamma+theta)).",
  "X3_single_loss": "Welfare loss is (1/2)Delta'(gamma I + 2theta J)Delta. Delta sums to zero, so the loss is gamma*Delta_1^2 with Delta_1 from X3_single_gap_1.",
  "X3_slot_price": "Carrier FOC: f_i = (A_i - theta F* - w)/gamma. Summing and setting the total equal to F* gives w = theta(A_1+A_2)/(gamma+4theta).",
  "X3_equal_parts_loss": "Delta_1 = F*/2 - f_1* = (A_2-A_1)/(2gamma). The loss is gamma*Delta_1^2 = (A_1-A_2)^2/(4gamma).",
  "X3_rule_leader_profit": "Follower best response: f_2 = M/(2theta) - f_1. Substituting into the leader profit gives theta*f_1^2 (M cancels)."
 }
}

---- SHEET B ----

{
 "answers": {
  "X1_F": "M*(m+r)/((beta+theta)*(m+1))",
  "X1_internalised_share": "(1-r)/(m+r)",
  "X1_merger_neutral": "(1-r)*M/(m+1)",
  "X1_merger_change": "(Sigma-(1-r)*M/(m+1))/((beta+theta)*m)",
  "X1_merger_HHI_rise": "2/(m+r)**2",
  "X1_merger_pays": "(1-r)*M*(sqrt(2)*m-m-1)/((m+1)*(m-1))",
  "X1_simultaneous_F": "M*(m+E)/((beta+theta)*(m+E+1))",
  "X1_pinned_share": "z/(M-z)",
  "X1_unequal_F": "M*(2+r)/(3*(beta+theta))",
  "X2_tough_q": "g/2",
  "X2_tough_p": "g/(2-g**2)",
  "X2_entry_q": "g*(8-g**2)/8",
  "X2_entry_p": "g*(8-5*g**2+g**4)/(4*(2-g**2))",
  "X2_threat_q": "g*(8-g**2)/(4+g**2)",
  "X2_equal_threat_q": "(sqrt(17)-3)/2",
  "X2_equal_threat_p": "0.51",
  "X2_k_bound": "2*v**2*(2-g*psi)**2/(4-g**2)**2",
  "X3_F": "(M-T)*(m*k_f+m+k_f)/((beta+theta)*(m+1)*(k_f+1))",
  "X3_toll_share": "2/3",
  "X3_toll_share_untaxed": "4/9",
  "X3_toll_general": "M*(1-(beta+theta)*(m+1)*(k_f+1)/((beta+2*theta)*(m*k_f+m+k_f)))",
  "X3_own_toll_1": "theta*(A_2-2*theta*(A_1+A_2)/(gamma+4*theta))/gamma",
  "X3_single_toll": "theta*(A_1+A_2)/(2*(gamma+4*theta))",
  "X3_single_gap_1": "-theta*(A_1-A_2)/(2*gamma*(gamma+theta))",
  "X3_single_loss": "theta**2*(A_1-A_2)**2/(4*gamma*(gamma+theta)**2)",
  "X3_slot_price": "theta*(A_1+A_2)/(gamma+4*theta)",
  "X3_equal_parts_loss": "(A_1-A_2)**2/(4*gamma)",
  "X3_rule_leader_profit": "theta*f_1**2"
 },
 "derivations": {
  "X1_F": "F=(D+s*M)/(1+E), so the margin is (1-r)(M-(beta+theta)D). Cournot gives (beta+theta)D = m*M/(m+1).",
  "X1_internalised_share": "The extra FOC term is theta*f_i*(1-r). Dividing by theta*F, with f/F = 1/(m+r), gives the share.",
  "X1_merger_neutral": "Set the change in total flights to zero.",
  "X1_merger_change": "After the merger, (beta+theta)D = ((m-1)M + Sigma/(1-r))/m and F = (1-r)D + r*M/(beta+theta). Subtract the pre-merger F.",
  "X1_merger_HHI_rise": "F and the others' flights are unchanged and the merged carrier flies 2f. The rise is 2(f/F)^2.",
  "X1_merger_pays": "Profit is (1-r)(beta+theta)h^2, so h = sqrt(2)*f_before. Solve for Sigma.",
  "X1_simultaneous_F": "f=(M-(beta+theta)F)/(beta+theta) and F = m*f + R.",
  "X1_pinned_share": "As s grows, (beta+theta)F tends to M-z and (beta+theta)f tends to z (interior fringe, z <= M/(m+1)).",
  "X1_unequal_F": "(beta+theta)f_j = M-(beta+theta)D +/- g_1/(1-r). g_1 cancels in the sum.",
  "X2_tough_q": "q_N is proportional to 2a_N - g*a_I. Its derivative is zero at psi = g/2.",
  "X2_tough_p": "p_N is proportional to (2-g^2)a_N - g*a_I. Its derivative is zero at psi = g/(2-g^2).",
  "X2_entry_q": "4(2-g*t)/(4-g^2)^2 = 1/2.",
  "X2_entry_p": "2(2-g^2)(2-g^2-g*t)/((4-g^2)^2(1-g^2)) = 1/2.",
  "X2_threat_q": "The sign condition is (8+2g^2)t^2 - g(20-g^2)t + g^2(8-g^2) < 0, with roots g/2 (entrant stops selling) and g(8-g^2)/(4+g^2).",
  "X2_equal_threat_q": "Setting the threshold to 1 gives (g-2)(g^2+3g-2) = 0.",
  "X2_equal_threat_p": "Root of (g^2+2g-2)(2-g)^2(1+g) + 4(1-g)^2(2+g) = 0, found by hand, about 0.511.",
  "X2_k_bound": "k must exceed the second derivative of q_I^2, with dq_I/de = v(2-g*psi)/(4-g^2).",
  "X3_F": "Followers give M-T-(beta+theta)F = (M-T-(beta+theta)L)/(1+k_f). Leaders' Cournot gives (beta+theta)L = m(M-T)/(m+1).",
  "X3_toll_share": "3(M-T)/(4*theta) = M/(2*theta) gives T = M/3, and theta*F_star = M/2.",
  "X3_toll_share_untaxed": "Untaxed theta*F = 3M/4, and (M/3)/(3M/4) = 4/9.",
  "X3_toll_general": "Set X3_F equal to F_star = M/(beta+2*theta).",
  "X3_own_toll_1": "T_1 = theta*f_2_star, with f_2_star = (A_2-2*theta*F_star)/gamma.",
  "X3_single_toll": "Nash total F = (A_1+A_2-2T)/(gamma+3*theta). Set it to (A_1+A_2)/(gamma+4*theta).",
  "X3_single_gap_1": "Totals match, but the difference f_1-f_2 is (A_1-A_2)/(gamma+theta) instead of (A_1-A_2)/gamma.",
  "X3_single_loss": "With F held at F_star, the loss is gamma*x^2, where x is the gap for carrier 1.",
  "X3_slot_price": "A_i-gamma*f_i-theta*F_star-w = 0, summed with total F_star.",
  "X3_equal_parts_loss": "gamma*x^2 with x = (A_1-A_2)/(2*gamma).",
  "X3_rule_leader_profit": "The follower sets f_2 = M/(2*theta) - f_1, and substituting gives theta*f_1^2."
 }
}

---- SHEET C ----

{
 "answers": {
  "X1_F": "M*(m + r)/((m + 1)*(beta + theta))",
  "X1_internalised_share": "(1 - r)/(m + r)",
  "X1_merger_neutral": "M*(1 - r)/(m + 1)",
  "X1_merger_change": "(Sigma - M*(1 - r)/(m + 1))/(m*(beta + theta))",
  "X1_merger_HHI_rise": "2/(m + r)**2",
  "X1_merger_pays": "M*(1 - r)*(sqrt(2)*m - m - 1)/((m + 1)*(m - 1))",
  "X1_simultaneous_F": "M*(m + E)/((beta + theta)*(1 + m + E))",
  "X1_pinned_share": "z/(M - z)",
  "X1_unequal_F": "M*(2 + r)/(3*(beta + theta))",
  "X2_tough_q": "g/2",
  "X2_tough_p": "g/(2 - g**2)",
  "X2_entry_q": "g*(8 - g**2)/8",
  "X2_entry_p": "g*(8 - 5*g**2 + g**4)/(4*(2 - g**2))",
  "X2_threat_q": "g*(8 - g**2)/(4 + g**2)",
  "X2_equal_threat_q": "(sqrt(17) - 3)/2",
  "X2_equal_threat_p": "0.51",
  "X2_k_bound": "2*v**2*(2 - g*psi)**2/(4 - g**2)**2",
  "X3_F": "(M - T)*(1 - 1/((m + 1)*(k_f + 1)))/(beta + theta)",
  "X3_toll_share": "2/3",
  "X3_toll_share_untaxed": "4/9",
  "X3_toll_general": "M - M*(beta + theta)*(m + 1)*(k_f + 1)/((beta + 2*theta)*((m + 1)*(k_f + 1) - 1))",
  "X3_own_toll_1": "theta*(A_2*(gamma + 2*theta) - 2*theta*A_1)/(gamma*(gamma + 4*theta))",
  "X3_single_toll": "theta*(A_1 + A_2)/(2*(gamma + 4*theta))",
  "X3_single_gap_1": "-theta*(A_1 - A_2)/(2*gamma*(gamma + theta))",
  "X3_single_loss": "theta**2*(A_1 - A_2)**2/(4*gamma*(gamma + theta)**2)",
  "X3_slot_price": "theta*(A_1 + A_2)/(gamma + 4*theta)",
  "X3_equal_parts_loss": "(A_1 - A_2)**2/(4*gamma)",
  "X3_rule_leader_profit": "theta*f_1**2"
 },
 "derivations": {
  "X1_F": "With b = beta+theta and D the dominant flights, the fringe answer gives M-bF = (1-r)(M-bD). Cournot in D gives bD = mM/(m+1), so M-bF = (1-r)M/(m+1).",
  "X1_internalised_share": "dF/df_i = 1-r, so the delay term is theta*f*(1-r). With f = M/(b(m+1)) and F = M(m+r)/(b(m+1)), the ratio to theta*F is (1-r)/(m+r).",
  "X1_merger_neutral": "Merged profit is (1-r)h(M+S'-bD) with S' = Sigma/(1-r). After: bD = ((m-1)M+S')/m. Equal to mM/(m+1) when S' = M/(m+1).",
  "X1_merger_change": "Change in F = (1-r)*change in D = (1-r)/b*[S'/m - M/(m(m+1))], with S' = Sigma/(1-r).",
  "X1_merger_HHI_rise": "At the neutral saving F and each rival's flights are unchanged and the merged carrier flies 2f. Share of f is 1/(m+r), so the rise is (4-2)/(m+r)^2.",
  "X1_merger_pays": "Merged profit (1-r)(b h)^2/b with bh = (M+(m-1)S')/m; before 2(1-r)M^2/(b(m+1)^2). Equate: (M+(m-1)S')/m = sqrt(2)M/(m+1), Sigma = (1-r)S'.",
  "X1_simultaneous_F": "Let x = M-bF. The first-order condition gives bf = x and the fringe gives bR = E x, so M-x = (m+E)x and x = M/(1+m+E).",
  "X1_pinned_share": "As s goes to infinity bF = M-z. The first-order condition gives bf = M-bF = z. Share = z/(M-z).",
  "X1_unequal_F": "Effective values are M +/- g_1/(1-r) in the reduced Cournot game. The gaps cancel in the sum: bD = 2M/3, bF = M-(1-r)M/3.",
  "X2_tough_q": "q_N = (2a_N-g a_I)/(4-g^2) and Pi_N = q_N^2, so the sign of the derivative is that of 2psi-g.",
  "X2_tough_p": "p_N = ((2-g^2)a_N-g a_I)/(4-g^2) and Pi_N = p_N^2/(1-g^2), so the sign is that of (2-g^2)psi-g.",
  "X2_entry_q": "dPi_I/de = 4va(2-gt)/(4-g^2)^2 and dPi_M/de = va/2. Equality: 8(2-gt) = (4-g^2)^2.",
  "X2_entry_p": "dPi_I/de = 2va(2-g^2)(2-g^2-gt)/((4-g^2)^2(1-g^2)), set equal to va/2 and solved for t.",
  "X2_threat_q": "K_bar*D_threat = -Pi_N'(Pi_M-Pi_I)+Pi_N(Pi_I'-Pi_M'). After dividing by q_N the zero is (8+2g^2)t^2-(20g-g^3)t+8g^2-g^4 = 0, with roots g/2 (entrant sells nothing) and g(8-g^2)/(4+g^2).",
  "X2_equal_threat_q": "Set t = 1: g^3+g^2-8g+4 = (g-2)(g^2+3g-2) = 0; the root in (0,1) is (sqrt(17)-3)/2.",
  "X2_equal_threat_p": "At t = 1 p_I = p_N = a(1-g)/(2-g). The condition reduces to g^4-g^3-4g^2+10g-4 = 0, about -0.0054 at 0.510 and +0.0003 at 0.511, so the root is about 0.511.",
  "X2_k_bound": "Pi_I = q_I^2 with dq_I/de = v(2-g psi)/(4-g^2); the second derivative is 2(dq_I/de)^2, which must be below k.",
  "X3_F": "With N = M-T, followers give N-bF = (N-bL)/(k_f+1) and leaders give N-bL = N/(m+1). So bF = N(1-1/((m+1)(k_f+1))).",
  "X3_toll_share": "F = 3(M-T)/(4theta) = F_star = M/(2theta) gives T = M/3; theta*F_star = M/2; ratio 2/3.",
  "X3_toll_share_untaxed": "With T = 0, theta*F = 3M/4; (M/3)/(3M/4) = 4/9.",
  "X3_toll_general": "F_star = M/(beta+2theta). Set (M-T)(Q-1)/(Q b) = F_star with Q = (m+1)(k_f+1) and solve for T.",
  "X3_own_toll_1": "Efficient: A_i-gamma f_i-2theta F = 0. Nash: A_i-gamma f_i-theta F-theta f_i-T_i = 0. So T_1 = theta*f_2_star, with F_star = (A_1+A_2)/(gamma+4theta).",
  "X3_single_toll": "Sum of the Nash conditions: A_1+A_2-(gamma+3theta)F-2T = 0 at F = (A_1+A_2)/(gamma+4theta).",
  "X3_single_gap_1": "Same total; f_1-f_2 is (A_1-A_2)/(gamma+theta) under the toll and (A_1-A_2)/gamma at the optimum. The gap is half the difference.",
  "X3_single_loss": "Total is unchanged and welfare is quadratic about the optimum, so the loss is 2*(gamma/2)*gap^2 = gamma*gap^2.",
  "X3_slot_price": "A_i-gamma f_i-theta F_star-w = 0; summing, w = (A_1+A_2-(gamma+2theta)F_star)/2.",
  "X3_equal_parts_loss": "Each carrier is (A_1-A_2)/(2gamma) away from its efficient flights with the same total; loss = gamma*gap^2.",
  "X3_rule_leader_profit": "Follower: M-2theta f_1-2theta f_2 = 0, so f_2 = M/(2theta)-f_1 (for f_1 <= M/(2theta)). Then the leader earns f_1*M/2-theta f_1(M/(2theta)-f_1) = theta f_1^2; M drops out."
 }
}
