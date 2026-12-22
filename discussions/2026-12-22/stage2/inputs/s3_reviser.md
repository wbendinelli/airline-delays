# Seminar on the game: session 3

You take part in a seminar on a small game of airline delays. This file gives
the game as it stands, one thing the game leaves out, the primitives this
session adds for it, and your task. Work from this text only, by hand: no tool,
no other file, no web page.

## The game as it stands

**Delay.** On a route out of an airport, `d = delta*F - e`: `F` is the total
number of flights at the airport, `delta > 0` the delay each flight adds, and
`e` the carrier's on-time effort on the route.

**Airport stage.** There are `n` symmetric carriers. Carrier `i` chooses its
flights `f_i` and earns `f_i*(M - beta*F - theta*F)`, with `F` the sum of all
flights, `M > 0` the net value of the first flight, `beta >= 0` the slope of
demand (zero when fares are given) and `theta > 0` the congestion cost one
flight imposes on each flight. One period, Nash in flights. Airport
concentration is `H_a = 1/n`. Known results: traffic is
`F = M/((beta + theta)*(1 + H_a))`; a carrier takes into account the share
`H_a` of the congestion a flight causes; delay falls as `H_a` rises. This is
H1.

**Route stage.** There are `m` symmetric carriers. A carrier with `q`
passengers, given, chooses its effort `e` and earns

    q*(A - B*(q + Q_o) - v*(D - e) - c - k*e**2/2) + phi*sigma*omega*((m - 1)/m)*q*(e - e_bar)

`D = delta*F` is the delay congestion causes, `Q_o` the rivals' passengers,
`e_bar` the rivals' effort, taken as given, `v > 0` what a passenger pays for a
unit of punctuality, `k > 0` the cost of effort, and `phi*sigma*omega > 0` the
value of the passengers that relative effort retains. A delayed passenger
redistributes evenly over the `m` carriers, so a carrier loses the share
`(m - 1)/m` of the flow its own delay sets off. One period, Nash in effort.
Route concentration is `H_r = 1/m`. Known results: effort is
`e = (v + phi*sigma*omega*(1 - H_r))/k`; delay rises with `H_r` at the rate
`phi*sigma*omega/k`; on a monopoly route effort is `v/k`. This is H2.

**Together.** `d = delta*M/((beta + theta)*(1 + H_a)) - (v + phi*sigma*omega*(1 - H_r))/k`.
The two concentrations move separately: a route need not have the airport's
concentration. H3 is about a low-cost entrant: its arrival lowers both
concentrations, and the game imposes no sign on what follows.

## Session 3: a route has two endpoints

**What the game leaves out, in the study's words.** "The levels do not coincide
exactly. The game has one airport. The article measures concentration by city
and takes the more concentrated of the two endpoints (Section 3.3, p. 45)."

**What this session adds.** A route joins airports `A` and `B`, and a flight is
delayed at both: `d = delta_A*F_A + delta_B*F_B - e`. Effort is as in the game.
Two settings.

*Setting 1, a small route.* The route's own flights are a negligible part of
the traffic of either airport. Each airport is the airport stage of the game
with its own carriers and its own value: `F_A = M_A/((beta + theta)*(1 + H_A))`
and `F_B = M_B/((beta + theta)*(1 + H_B))`.

*Setting 2, a route that weighs on its airports.* `m` symmetric carriers fly
the route. Carrier `i` chooses its flights `f_i` on it, and `F_R` is their sum.
Each airport also has other flights, `L_A` and `L_B`, given, so that
`F_A = L_A + F_R` and `F_B = L_B + F_R`. Each carrier of the route also
operates the share `x_A` of the other flights at `A` and the share `x_B` of
those at `B`, with `m*x_A <= 1` and `m*x_B <= 1`. The fares of those other
flights are given, and each of them bears the congestion cost of its airport.
Carrier `i` earns

    f_i*(M - beta*F_R - theta_A*F_A - theta_B*F_B) - theta_A*F_A*x_A*L_A - theta_B*F_B*x_B*L_B

One period, Nash in flights. The carrier's share of the traffic of airport `A`
is `s_A = (f_i + x_A*L_A)/F_A`, and of airport `B`,
`s_B = (f_i + x_B*L_B)/F_B`.

*A convention to examine.* The article summarises the two endpoints by the
larger of the two concentrations. Write `H_max` and `H_min` for the larger and
the smaller of `H_A` and `H_B`. Where a statement is about a regression across
routes, take `d = a_1*H_max + a_2*H_min + u`, with `u` uncorrelated with both
regressors, `Var(H_max) = V_max` and `Cov(H_max, H_min) = C_mm`.

*Switching it off.* `delta_B = 0` gives the game as it stands. In setting 2
also set `theta_B = 0` and `L_A = 0`: the route's carriers are then the
airport's.

**The question.** Which endpoint's concentration governs the delay of the
route? Under what conditions is the larger of the two the right summary, and
what does a regression on the larger one alone recover?

**Already checked in the repository. Do not restate these.**

- With one airport, traffic is `M/((beta + theta)*(1 + H_a))` and delay falls
  as `H_a` rises.
- With `d = a*H_a + b*H_r + u`, `a < 0`, `b > 0` and positively correlated
  concentrations, the slope on either one alone moves against its own sign, and
  the two short slopes cannot both be reversed.
- The airport effect is larger in size where each flight adds more delay.

**Names you may use in expressions.** `M, M_A, M_B, beta, theta, theta_A,
theta_B, delta_A, delta_B, H_A, H_B, H_max, H_min, H_r, m, L_A, L_B, x_A, x_B,
s_A, s_B, F_A, F_B, F_R, a_1, a_2, V_max, C_mm, v, k, phi, sigma, omega`, the
operators `+ - * / **`, parentheses and `sqrt()`.

## Your task: close the session

At the end of this file are three things: the opening sheet of a first
participant, the review of a second participant, and the report of a verifier.
The verifier is computer algebra. For each statement of the two sheets it
derived the object from the primitives of this file and compared it with the
claim. Its label is a fact about the algebra. The review is an opinion. Where
the two disagree, think again from the primitives.

Write the final sheet of the session: up to four statements.

- Keep what holds. Restrict what holds only under a condition, and state the
  condition. Correct what the verifier refuted, or withdraw it.
- Go deeper where the first round stopped short. A statement that gives a
  condition and says what happens on each side of it is worth more than one
  that holds in a corner. Two statements that are cases of one result are worth
  more as the one result.
- You may add a statement of your own. It will be checked like the others.
- Take up the reviewer's next question if you can derive an answer.

Each final statement has the fields of an opening statement (`statement`,
`setting`, `object`, `claim`, `assumptions`, `added_assumption`, `switch_off`,
`neighbouring_false_statement`, `false_claim`, `touches`, `derivation`) and
three more: `id` (`F1` to `F4`), `origin` (one of `kept`, `restricted`,
`corrected`, `generalised`, `combined`, `new`), `from` (the ids it comes from,
possibly empty) and `reply` (how the review and the verifier's report were
answered, at most four lines).

## Output

Return one JSON object and nothing else, no prose before or after it:

    {"final": [{"id": "F1", "origin": "...", "from": ["P1"], "statement": "...",
                "setting": "...", "object": "...", "claim": "...", "assumptions": "...",
                "added_assumption": null, "switch_off": "...",
                "neighbouring_false_statement": "...", "false_claim": "...",
                "touches": "...", "derivation": "...", "reply": "..."}],
     "withdrawn": [{"id": "P2", "why": "..."}],
     "open": ["<what stayed open>"],
     "discussion": "<at most 200 words: what the session establishes, in plain words, with no verdict on the article>"}

Write every expression in Python syntax, with the names listed in the session
and no others.

## The opening sheet

    {
     "statements": [
      {
       "id": "P1",
       "statement": "On a small route whose endpoint A is the more concentrated one, the marginal effect on delay of concentration at A relative to that at B is the ratio of delta*M/(1 + H)**2 at the two endpoints, so between airports with equal delta*M the less concentrated endpoint governs delay at the margin, and the larger concentration governs only if delta_A*M_A/(delta_B*M_B) exceeds ((1 + H_A)/(1 + H_B))**2.",
       "setting": "Setting 1, small route, with H_A > H_B so that H_max = H_A and H_min = H_B",
       "object": "Ratio of the derivative of route delay d with respect to H_A to its derivative with respect to H_B, effort held fixed",
       "claim": "delta_A*M_A*(1 + H_B)**2/(delta_B*M_B*(1 + H_A)**2)",
       "assumptions": "Airport stage at each endpoint with its own value and concentration; common beta and theta; delay additive over endpoints; the route is negligible at both airports; effort does not depend on H_A or H_B; delta_A, delta_B, M_A, M_B positive.",
       "added_assumption": null,
       "switch_off": "As delta_B goes to 0 the derivative with respect to H_B goes to 0 and the ratio grows without bound: only airport A matters, and the derivative with respect to H_A is that of the one-airport game, negative (H1).",
       "neighbouring_false_statement": "The relative marginal effect of the two concentrations equals the relative congestion delay the two airports cause, so the endpoint that contributes more delay always governs. This omits the factor (1 + H_B)/(1 + H_A).",
       "false_claim": "delta_A*F_A/(delta_B*F_B)",
       "touches": "H1",
       "derivation": "1. d = delta_A*M_A/((beta + theta)*(1 + H_A)) + delta_B*M_B/((beta + theta)*(1 + H_B)) - e.\n2. The derivative in H_A is -delta_A*M_A/((beta + theta)*(1 + H_A)**2); in H_B it is -delta_B*M_B/((beta + theta)*(1 + H_B)**2).\n3. Both are negative; beta + theta cancels in the ratio, which gives the claim.\n4. In terms of traffic the ratio is delta_A*F_A*(1 + H_B)/(delta_B*F_B*(1 + H_A)), below delta_A*F_A/(delta_B*F_B) when H_A > H_B.\n5. With delta_A*M_A = delta_B*M_B it is ((1 + H_B)/(1 + H_A))**2 < 1: the smaller concentration has the larger marginal effect.\n6. The ratio exceeds 1 exactly when delta_A*M_A/(delta_B*M_B) > ((1 + H_A)/(1 + H_B))**2."
      },
      {
       "id": "P2",
       "statement": "On a route that weighs on its airports, the relative effect on delay of the route carriers' shares of the other flights at A and at B is theta_A*L_A/(theta_B*L_B), whatever the delay each flight adds at each airport: the endpoint that governs is the one where the other flights bear more congestion cost, not the one where a flight adds more delay.",
       "setting": "Setting 2, route that weighs on its airports, interior equilibrium with F_R > 0",
       "object": "Ratio of the derivative of equilibrium route delay d with respect to x_A to its derivative with respect to x_B, with L_A, L_B and m fixed",
       "claim": "theta_A*L_A/(theta_B*L_B)",
       "assumptions": "Setting 2 payoff; symmetric Nash in flights; L_A, L_B given and positive; theta_A, theta_B positive; delta_A + delta_B positive; effort depends on m but not on x_A or x_B; F_R > 0.",
       "added_assumption": null,
       "switch_off": "With delta_B = 0, theta_B = 0 and L_A = 0 both derivatives are zero, so the ratio is no longer defined; traffic becomes F_R = M/((beta + theta_A)*(1 + H_r)), the known one-airport traffic with H_a = H_r (H1).",
       "neighbouring_false_statement": "Concentration at an endpoint matters in proportion to the delay each flight adds there, so the relative effect also carries the factor delta_A/delta_B, as it does in setting 1.",
       "false_claim": "delta_A*theta_A*L_A/(delta_B*theta_B*L_B)",
       "touches": "H1",
       "derivation": "1. First-order condition: M - beta*F_R - theta_A*F_A - theta_B*F_B - f_i*(beta + theta_A + theta_B) - theta_A*x_A*L_A - theta_B*x_B*L_B = 0.\n2. The second derivative is -2*(beta + theta_A + theta_B) < 0.\n3. Put f_i = F_R/m, F_A = L_A + F_R, F_B = L_B + F_R.\n4. F_R = (M - theta_A*L_A*(1 + x_A) - theta_B*L_B*(1 + x_B))/((beta + theta_A + theta_B)*(1 + 1/m)).\n5. d = delta_A*L_A + delta_B*L_B + (delta_A + delta_B)*F_R - e.\n6. The derivative of d in x_A is -(delta_A + delta_B)*theta_A*L_A/((beta + theta_A + theta_B)*(1 + 1/m)), negative.\n7. The derivative in x_B is the same with theta_B*L_B in place of theta_A*L_A.\n8. A flight withdrawn from the route leaves both airports, whichever endpoint gave the motive, so delta_A + delta_B is common and cancels.\n9. The ratio is theta_A*L_A/(theta_B*L_B). It stops holding at the corner F_R = 0, where neither share moves delay."
      },
      {
       "id": "P3",
       "statement": "When both endpoint concentrations lower delay, a regression on the larger one alone has a slope of zero when the covariance of the two equals -a_1*V_max/a_2, a negative number: above it the slope keeps its negative sign, below it the slope turns positive, so a negative covariance is necessary for reversal but not sufficient.",
       "setting": "Regression across routes, d = a_1*H_max + a_2*H_min + u, with the signs a_1 < 0 and a_2 < 0 that setting 1 implies",
       "object": "Value of Cov(H_max, H_min) at which the population slope of d on H_max alone is zero",
       "claim": "-a_1*V_max/a_2",
       "assumptions": "The linear form given in the session; u uncorrelated with both regressors; V_max > 0; a_1 < 0 and a_2 < 0, the signs of the two marginal effects in setting 1.",
       "added_assumption": null,
       "switch_off": "If only the more concentrated endpoint delays flights, a_2 = 0 and the slope on H_max is a_1 for any covariance: no reversal threshold exists, and the slope is the negative one-airport effect (H1).",
       "neighbouring_false_statement": "Any negative covariance between the two concentrations reverses the sign of the slope on the larger one, so the threshold is zero.",
       "false_claim": "0",
       "touches": "H1",
       "derivation": "1. Short slope: b = Cov(d, H_max)/V_max = a_1 + a_2*C_mm/V_max.\n2. b = 0 gives C_mm = -a_1*V_max/a_2, negative because a_1/a_2 > 0.\n3. b falls with C_mm because a_2 < 0, so b < 0 above the threshold and b > 0 below it.\n4. If C_mm > 0, b < a_1: the regression overstates the size of the effect of H_max.\n5. If C_mm is between the threshold and 0, a_1 < b < 0: the sign is right and the size understated.\n6. b equals a_1 only if C_mm = 0, and equals the joint effect a_1 + a_2 only if C_mm = V_max.\n7. By P1, with equal delta*M at the endpoints, the effect of H_max is the smaller in size, so a_1/a_2 < 1 and the threshold lies above -V_max.\n8. By Cauchy-Schwarz the threshold can be crossed only if a_1/a_2 is below the ratio of the standard deviation of H_min to that of H_max."
      }
     ],
     "notes": "P1 is a marginal comparison at given H_A and H_B; a large change in concentration needs the levels of F_A and F_B. P2 varies the route carriers' shares x_A and x_B, not a full airport concentration index: the file does not say how the remaining other flights are split among carriers, and L_A and L_B do not respond. P3 takes the linear form as given; the setting 1 delay is nonlinear in the concentrations, so a_1 and a_2 are local or average effects, and M, delta and H_r are assumed not to be left in u in a way that correlates with the regressors. The short-slope formula in P3 is standard omitted-variable algebra; what the session adds is the common sign of a_1 and a_2 and, through P1, their relative size."
    }

## The review

    {
     "review": [
      {
       "id": "P1",
       "verdict": "holds",
       "condition": null,
       "counterexample": null,
       "rederived_claim": "delta_A*M_A*(1 + H_B)**2/(delta_B*M_B*(1 + H_A)**2)",
       "reason": "Differentiating M/((beta + theta)*(1 + H)) at each endpoint gives this ratio; beta + theta cancels, and the threshold in the statement follows.\nIt is local, and treats H = 1/n as continuous. A finite change, such as a merger, needs the difference in F at each endpoint.\nThe equal delta*M ranking comes from the convexity of 1/(1 + H)."
      },
      {
       "id": "P2",
       "verdict": "holds",
       "condition": null,
       "counterexample": null,
       "rederived_claim": "theta_A*L_A/(theta_B*L_B)",
       "reason": "FOC and F_R confirmed; delta_A + delta_B and the common denominator cancel in the interior F_R > 0.\n'Bear more congestion cost' is right only at the margin, theta_A*L_A. The total borne, theta_A*F_A*L_A, can rank the other way.\nThe ratio is per unit of share x (L flights), not per flight (theta_A/theta_B) and not per unit of concentration s_A, which moves with F_R."
      },
      {
       "id": "P3",
       "verdict": "holds",
       "condition": null,
       "counterexample": null,
       "rederived_claim": "-a_1*V_max/a_2",
       "reason": "Short slope is a_1 + a_2*C_mm/V_max; it is zero at the stated value and decreasing in C_mm when a_2 < 0.\nThe threshold is attainable only if a_1/a_2 does not exceed the ratio of the standard deviations of H_min and H_max; otherwise the reversal branch is empty.\nDerivation line 7 carries a local ranking to regression coefficients. Setting 1 is nonlinear, so that step is not established; the claim does not use it."
      }
     ],
     "additions": [
      {
       "id": "C1",
       "statement": "When the route carriers hold the same share of the other flights at both ends, the more concentrated endpoint is the one with fewer other flights. With equal theta it is then the endpoint whose share of other flights moves delay less. Taking the larger concentration picks the weaker lever.",
       "setting": "Setting 2, interior symmetric equilibrium, x_A = x_B",
       "object": "Difference s_A - s_B between the route carrier's concentration at the two endpoints in equilibrium",
       "claim": "F_R*(1/m - x_A)*(L_B - L_A)/(F_A*F_B)",
       "assumptions": "Setting 2; F_R > 0; m*x_A < 1; common share x_A = x_B; L_A, L_B non-negative and F_A, F_B positive.",
       "added_assumption": "x_A == x_B",
       "switch_off": "With L_A = 0, s_A = 1/m = H_r, the one-airport concentration, and the difference is (1/m - x_A)*L_B/F_B. Endpoint B then has no effect on delay because delta_B = 0 and theta_B = 0.",
       "neighbouring_false_statement": "With equal shares of the other flights, the two endpoints are equally concentrated whatever their size.",
       "false_claim": "0",
       "touches": "H1",
       "derivation": "1. f_i = F_R/m, s_A = (F_R/m + x_A*L_A)/(L_A + F_R), and the same for B with x_B = x_A.\n2. Subtract over the common denominator F_A*F_B.\n3. The numerator is (L_B - L_A)*(F_R/m - x_A*F_R).\n4. So L_A < L_B gives s_A > s_B when m*x_A < 1.\n5. By the first-order condition F_R is common to both ends, so no other term enters.\n6. With theta_A = theta_B the delay response to x_A relative to x_B is L_A/L_B < 1 (the ratio of P2)."
      },
      {
       "id": "C2",
       "statement": "A rise in the route carriers' share of the other flights at A lowers their measured concentration at B, although nothing changed in ownership at B. Delay falls. If B remains the more concentrated endpoint, delay and the larger concentration fall together, so the max convention shows the wrong sign.",
       "setting": "Setting 2, interior symmetric equilibrium, change in x_A with x_B, L_A, L_B and m fixed",
       "object": "Derivative of s_B with respect to x_A in equilibrium",
       "claim": "-theta_A*L_A*L_B*(1 - m*x_B)/((beta + theta_A + theta_B)*(m + 1)*F_B**2)",
       "assumptions": "Setting 2; F_R > 0; theta_A, L_A, L_B positive; m*x_B < 1. For the statement on H_max, also s_B > s_A before and after the change.",
       "added_assumption": "m*x_B < 1",
       "switch_off": "With L_A = 0 the derivative is zero: there are no other flights at A to hold, and traffic is that of the one-airport game.",
       "neighbouring_false_statement": "A change in the carriers' holdings at A leaves their concentration at B unchanged, so the two endpoint measures can be moved one at a time.",
       "false_claim": "0",
       "touches": "H1",
       "derivation": "1. s_B = (F_R/m + x_B*L_B)/(L_B + F_R) depends on x_A only through F_R.\n2. ds_B/dF_R = L_B*(1/m - x_B)/F_B**2.\n3. dF_R/dx_A = -theta_A*L_A*m/((beta + theta_A + theta_B)*(m + 1)).\n4. The product gives the claim.\n5. ds_A/dx_A = (L_A/F_A)*(1 - theta_A*L_A*(1 - m*x_A)/((beta + theta_A + theta_B)*(m + 1)*F_A)) > 0.\n6. Delay moves with (delta_A + delta_B)*F_R, so it falls.\n7. With H_max = s_B, delay and H_max both fall."
      }
     ],
     "next_question": "In setting 2, what does a regression of delay on the larger of s_A and s_B recover across routes that differ in x_A, x_B, L_A and L_B? The concentrations are equilibrium outcomes that move with F_R, and L_A and L_B enter delay directly, so the form with u uncorrelated with H_max and H_min cannot be assumed there. It decides whether the article's convention measures the airport effect or the composition of route and airport traffic."
    }

## The verifier's report

Each line is one statement of the two sheets. The label is one of: verified,
verified under a condition (the claim holds only on a region the statement did
not state), refuted, not decided (too loose to test, or it needs a primitive
the session does not have).

- **P1: verified.** Algebra gets: the two derivatives of delay are -delta*M/((beta + theta)*(1 + H)**2) at each endpoint, and their ratio is the claim. Setting 1 is the one-airport traffic written once for each endpoint, so this is the known slope taken twice. The ranking in the statement follows from the ratio.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
- **P2: verified.** Algebra gets: delay moves with x_A at the rate -(delta_A + delta_B)*theta_A*L_A*m/((beta + theta_A + theta_B)*(m + 1)), and with x_B at the same rate with theta_B*L_B. Symbolic in the number of route carriers, in the interior where the route is flown. The two delta enter as a common factor and cancel in the ratio.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
- **P3: verified.** Algebra gets: the slope on the larger concentration alone is a_1 + a_2*C_mm/V_max, zero at C_mm = -a_1*V_max/a_2. This is the short-slope formula the repository already checks, with both coefficients negative and solved for zero. Line 7 of the derivation, which carries the ranking of P1 over to the two coefficients, is not used by the claim and is not tested.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
- **C1: verified.** Algebra gets: with equal shares of the other flights at both ends, s_A - s_B equals the claim. Symbolic in the number of route carriers, with the route flown. With L_A < L_B and m*x_A < 1 the endpoint A is the more concentrated one, and by P2 with equal theta it is the one whose share moves delay less.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
- **C2: verified.** Algebra gets: the derivative of s_B in x_A equals the claim, and it has the sign of -(1 - m*x_B). Symbolic in the number of route carriers. Delay falls with x_A at the same time, so where B stays the more concentrated endpoint the larger concentration and delay fall together.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
