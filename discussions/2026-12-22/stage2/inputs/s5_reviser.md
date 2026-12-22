# Seminar on the game: session 5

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

## Session 5: the game is played again and again

**What the game leaves out, in the study's words.** "There is no entry decision
and no time. The entrant arrives or does not, and the incumbents respond once."

**What this session adds.** The one-period game is played in every period,
forever. A carrier values the next period at `rho` times the current one, with
`0 < rho < 1`.

*The equilibrium, fixed for this session.* The carriers follow a common action.
If any carrier departs from it, every carrier plays the one-period Nash action
from the next period on, forever. A common action can be sustained if no
carrier gains by departing from it once. Among the common actions that can be
sustained, the carriers play the one with the highest joint profit. The airport
stage and the route stage are separate agreements, unless a statement says that
the carriers pool them.

*At the airport* the action is the carrier's flights, with `n` carriers, and
the one-period profit is `f_i*(M - (beta + theta)*F)`.

*On the route* the action is effort, with `m` carriers and passengers given.
The part of the one-period profit, per passenger, that effort moves is

    v*e - k*e**2/2 + phi*sigma*omega*((m - 1)/m)*(e - e_bar)

*Switching it off.* `rho = 0` gives the game as it stands.

**The question.** When can the carriers coordinate on flights, and when on
effort? What is delay then, and what is left of the two effects of
concentration? Is patience a substitute for concentration?

**Already checked in the repository. Do not restate these.**

- One period: traffic is `M/((beta + theta)*(1 + H_a))`, effort is
  `(v + phi*sigma*omega*(1 - H_r))/k`, and on a monopoly route effort is `v/k`.
- Cournot traffic is efficient at `n = 1 + beta/theta` carriers, and the
  efficient airport concentration is `theta/(beta + theta)`.

**Names you may use in expressions.** `rho, n, m, M, beta, theta, delta, v, k,
phi, sigma, omega, H_a, H_r`, the operators `+ - * / **`, parentheses and
`sqrt()`.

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
       "statement": "On the route, patience removes the effect of concentration at a rate that does not depend on the number of carriers: for rho below 1/2 delay rises with H_r at the one-period rate times (1 - 2*rho), and from rho = 1/2 on every route, however many carriers it has, gets the monopoly effort v/k and H2 vanishes.",
       "setting": "Route stage, separate agreement, m >= 2, 0 < rho < 1/2 (the slope is zero for rho >= 1/2)",
       "object": "Derivative of route delay d with respect to H_r at given airport traffic, for rho < 1/2",
       "claim": "phi*sigma*omega*(1 - 2*rho)/k",
       "assumptions": "Route profit per passenger as given, passengers given, common effort, one-period Nash forever after a departure, best sustainable common effort, 0 < rho < 1/2.",
       "added_assumption": null,
       "switch_off": "At rho = 0 the slope is phi*sigma*omega/k and effort is (v + phi*sigma*omega*(1 - H_r))/k, the known one-period result (H2).",
       "neighbouring_false_statement": "Coordination only scales the effect of route concentration by (1 - rho), so H2 weakens with patience but survives for every rho below one.",
       "false_claim": "phi*sigma*omega*(1 - rho)/k",
       "touches": "H2",
       "derivation": "1. Let g = phi*sigma*omega*(1 - H_r). The best departure is always eN = (v + g)/k, whatever the rivals' effort.\n2. At a common effort e the relative term is zero, so profit is C = v*e - k*e**2/2, highest at v/k. Write y = eN - e >= 0.\n3. One-period gain from departing: Dev - C = k*y**2/2.\n4. Gain from coordination over Nash: C - N = y*(g - k*y/2).\n5. No departure: (1 - rho)*(Dev - C) <= rho*(C - N), i.e. (1 - rho)*k*y/2 <= rho*(g - k*y/2), i.e. y <= 2*rho*g/k.\n6. The joint optimum v/k needs y = g/k, so it is sustained if and only if rho >= 1/2, for every m >= 2.\n7. For rho < 1/2 the constraint binds: e = (v + (1 - 2*rho)*phi*sigma*omega*(1 - H_r))/k.\n8. d = delta*F - e, so its derivative in H_r is phi*sigma*omega*(1 - 2*rho)/k; for rho >= 1/2, e = v/k and it is zero."
      },
      {
       "id": "P2",
       "statement": "At the airport patience does not simply replace concentration: near H_a = 0 it makes delay fall faster with concentration, by the factor (1 + 3*rho)/(1 - rho), while at a concentrated airport where rho >= (1 + H_a)**2/(1 + 6*H_a + H_a**2) it removes the effect of concentration altogether.",
       "setting": "Airport stage, separate agreement; the claim is the slope in the unconcentrated limit, H_a going to zero",
       "object": "Limit, as H_a goes to zero with rho fixed, of the derivative of delay with respect to H_a at given effort",
       "claim": "-delta*M*(1 + 3*rho)/((beta + theta)*(1 - rho))",
       "assumptions": "Airport profit as given, symmetric carriers, common flights, one-period Nash forever after a departure, best sustainable common flights, 0 < rho < 1, H_a = 1/n treated as continuous.",
       "added_assumption": null,
       "switch_off": "At rho = 0 the slope at H_a = 0 is -delta*M/(beta + theta), that of the known traffic M/((beta + theta)*(1 + H_a)) (H1).",
       "neighbouring_false_statement": "Patience and concentration are substitutes everywhere, so patience weakens the marginal effect of airport concentration on delay even at an unconcentrated airport.",
       "false_claim": "-delta*M*(1 - rho)/(beta + theta)",
       "touches": "H1",
       "derivation": "1. Let b = beta + theta and f = M*(1 - x)/(b*(n + 1)); x = 0 is Nash, x = (n - 1)/(2*n) is the joint optimum F = M/(2*b).\n2. In units of M**2/b: the best departure earns (1 - (n - 1)*b*f/M)**2/4, so Dev - C = x**2/4.\n3. C - N = x*((n - 1) - n*x)/(n + 1)**2.\n4. (1 - rho)*(Dev - C) <= rho*(C - N) gives x <= 4*rho*(n - 1)/((n + 1)**2 - rho*(n - 1)**2).\n5. The joint optimum is sustained iff rho >= (n + 1)**2/((n + 1)**2 + 4*n) = (1 + H_a)**2/(1 + 6*H_a + H_a**2); there F = M/(2*b), flat in H_a.\n6. Below it the constraint binds: x = 4*rho*H_a*(1 - H_a)/((1 + H_a)**2 - rho*(1 - H_a)**2) and F = M*(1 - x)/(b*(1 + H_a)).\n7. The threshold tends to 1 as H_a goes to 0, so for any rho < 1 the constraint binds near H_a = 0.\n8. There x = 4*rho*H_a/(1 - rho) + O(H_a**2), so F = (M/b)*(1 - H_a*(1 + 4*rho/(1 - rho))) + O(H_a**2).\n9. 1 + 4*rho/(1 - rho) = (1 + 3*rho)/(1 - rho); multiply by -delta*M/b."
      },
      {
       "id": "P3",
       "statement": "Once rho >= 1/2, the entry of one more symmetric carrier at the airport and on the route can no longer reduce delay: effort stays at v/k, and delay strictly rises whenever rho is below the airport threshold at the post-entry number of carriers (it is unchanged if rho is at or above that threshold).",
       "setting": "Both stages, separate agreements, rho >= 1/2, and rho < (n + 1)**2/((n + 1)**2 + 4*n) with n the number of airport carriers after entry",
       "object": "Sign of the change in delay when entry lowers both H_a and H_r",
       "claim": "positive",
       "assumptions": "The entrant is symmetric and joins both agreements; M, beta, theta, delta, v, k unchanged; best sustainable common action in each stage; n >= 2 after entry.",
       "added_assumption": "rho >= 1/2",
       "switch_off": "At rho = 0 entry raises traffic and also raises effort, so the sign is ambiguous, as the game as it stands says for H3.",
       "neighbouring_false_statement": "The effect of entry on delay stays ambiguous for every rho, because more carriers always add effort on the route as well as flights at the airport.",
       "false_claim": "ambiguous",
       "touches": "H3",
       "derivation": "1. Route: sustaining v/k needs rho >= 1/2 for every m >= 2, and v/k is also the effort at m = 1; so entry leaves effort at v/k.\n2. Airport threshold (n + 1)**2/((n + 1)**2 + 4*n) exceeds 1/2 for n >= 2 and rises with n; at or above it F = M/(2*(beta + theta)).\n3. Below it, with N = n + 1: F*(beta + theta)/M = (N - 1)*((1 - rho)*N**2 + 4*rho)/(N*(N**2 - rho*(N - 2)**2)).\n4. dF/dN has the sign of S = N**4 + 2*rho*N**2*(N**2 - 8*N + 8) - rho**2*(N - 2)**2*(3*N**2 - 4*N + 4).\n5. S is concave in rho for N > 2, and S = N**4 > 0 at rho = 0.\n6. At the threshold rho = N**2/T, T = N**2 + 4*N - 4, S = 16*N**4*(N - 2)**2*(N - 1)/T**2 > 0.\n7. So S > 0 for every rho from 0 to the threshold: F strictly rises with n there.\n8. F is continuous at the threshold and flat at M/(2*(beta + theta)) for smaller n, so entry that ends below the threshold raises F strictly, even if it started from full coordination.\n9. d = delta*F - v/k, so delay rises; if the post-entry n is still at or above the threshold, delay does not change."
      }
     ],
     "notes": "Coordination on effort raises delay (effort falls toward v/k) while coordination on flights lowers it (traffic falls toward M/(2*(beta + theta))), so the two agreements move delay in opposite directions. For rho from 1/2 up to the airport threshold, H2 is gone while H1 is still there. The results rest on symmetric carriers, passengers given on the route, Nash reversion, separate agreements, and an entrant that joins the agreements at once; pooling the two agreements is not treated. In P2 the slope is a limit with H_a treated as continuous; the strengthening is shown near H_a = 0 only, and the value of H_a at which patience starts to weaken the slope is not derived. In P3 the added inequality rho >= 1/2 only selects a range of the session's own parameter."
    }

## The review

    {
     "review": [
      {
       "id": "P1",
       "verdict": "holds",
       "condition": null,
       "counterexample": null,
       "rederived_claim": "phi*sigma*omega*(1 - 2*rho)/k",
       "reason": "With g = phi*sigma*omega*(1 - H_r) and y the effort below Nash: the departure gain is k*y**2/2 and the Nash-reversion loss is y*(g - k*y/2).\nSo y <= 2*rho*g/k, the joint optimum needs y = g/k, and e = v/k + (1 - 2*rho)*g/k.\nAt m = 1, g = 0 and e = v/k, so the limit case agrees. The threshold 1/2 is the same for every m >= 2.\nIt rests on separate agreements and symmetry, both stated."
      },
      {
       "id": "P2",
       "verdict": "holds",
       "condition": null,
       "counterexample": null,
       "rederived_claim": "-delta*M*(1 + 3*rho)/((beta + theta)*(1 - rho))",
       "reason": "With f = M*(1 - x)/((beta + theta)*(n + 1)), the departure gain is x**2/4 and the loss is x*(n - 1 - n*x)/(n + 1)**2, in units of M**2/(beta + theta).\nThe bound on x, the threshold (n + 1)**2/(n**2 + 6*n + 1) and the expansion near H_a = 0 all check.\nThe threshold falls as H_a rises, so the flat region is an upper interval of H_a. Flights stay positive.\nAt n = 1 the optimum holds for any rho, which does not contradict the sufficient condition as worded."
      },
      {
       "id": "P3",
       "verdict": "holds",
       "condition": null,
       "counterexample": null,
       "rederived_claim": "positive",
       "reason": "For rho >= 1/2 effort is v/k at every m. Below the post-entry threshold, post-entry traffic exceeds M/(2*(beta + theta)).\nIf both n are constrained, the derivative sign S is concave in rho, positive at rho = 0 and at the threshold, so traffic rises with n.\nS < 0 only well above the threshold (at rho = 1 traffic falls in n), where the constraint does not bind.\nThe claim needs the upper bound on rho in the setting as well as rho >= 1/2."
      }
     ],
     "additions": [
      {
       "id": "C1",
       "statement": "At an airport less concentrated than the efficient level, one degree of patience makes coordinated traffic exactly efficient, so patience can stand in for the missing concentration. The degree falls from 1 in the unconcentrated limit to 0 at H_a = theta/(beta + theta).",
       "setting": "Airport stage, separate agreement, H_a = 1/n with 0 < H_a < theta/(beta + theta)",
       "object": "Value of rho at which coordinated traffic equals the efficient traffic M/(beta + 2*theta)",
       "claim": "(1 + H_a)**2*(theta/(beta + theta) - H_a)/((1 - H_a)*((theta/(beta + theta))*(1 + 3*H_a) + 3*H_a + H_a**2))",
       "assumptions": "Session primitives, symmetric carriers, Nash reversion, best sustainable common flights; efficient traffic is that of one-period Cournot at n = 1 + beta/theta.",
       "added_assumption": "H_a < theta/(beta + theta)",
       "switch_off": "At rho = 0 traffic is efficient only at H_a = theta/(beta + theta), where the expression is zero.",
       "neighbouring_false_statement": "The patience needed is just the proportional shortfall of concentration from its efficient level.",
       "false_claim": "1 - H_a*(beta + theta)/theta",
       "touches": "H1",
       "derivation": "1. s = theta/(beta + theta), so efficient traffic is M/((beta + theta)*(1 + s)).\n2. Constrained traffic times (beta + theta)/M is ((1+H)**2 - rho*(1-H)*(1+3*H))/((1+H)*((1+H)**2 - rho*(1-H)**2)).\n3. Set it equal to 1/(1 + s).\n4. Then (1+H)**2*(s - H) = rho*(1-H)*(s*(1+3*H) + 3*H + H**2).\n5. Efficient traffic is at least M/(2*(beta + theta)), so the constrained branch applies.\n6. At beta = 0, s = 1 and the value equals the full-coordination threshold, as it should."
      },
      {
       "id": "C2",
       "statement": "Patience does not change the total delay that concentration removes between an unconcentrated airport and a monopoly airport. It only moves where on the range of H_a that fall happens.",
       "setting": "Airport stage, separate agreement, any fixed rho with 0 <= rho < 1, effort held fixed",
       "object": "Delay in the limit H_a going to zero minus delay at H_a = 1",
       "claim": "delta*M/(2*(beta + theta))",
       "assumptions": "Session primitives, symmetric carriers, Nash reversion, best sustainable common flights; the limit in H_a is taken at fixed rho.",
       "added_assumption": null,
       "switch_off": "At rho = 0 the difference is the same, delta*M/(beta + theta) - delta*M/(2*(beta + theta)).",
       "neighbouring_false_statement": "Patience substitutes for concentration, so the total delay removed by going to monopoly shrinks in proportion to 1 - rho.",
       "false_claim": "delta*M*(1 - rho)/(2*(beta + theta))",
       "touches": "H1",
       "derivation": "1. As H_a goes to 0 with rho < 1, the departure from Nash x = 4*rho*H_a/(1 - rho) goes to 0.\n2. So traffic tends to M/(beta + theta).\n3. At H_a = 1 the single carrier chooses M/(2*(beta + theta)) for any rho.\n4. Multiply the difference in traffic by delta.\n5. So a steeper slope near H_a = 0 (P2) must be offset by a flatter slope elsewhere."
      }
     ],
     "next_question": "What happens when the carriers pool the two agreements (same carriers at the airport and on the route, with passengers per carrier entering the weights)? For rho above 1/2 the route constraint is slack, and that slack could support fewer flights below the airport threshold. This would change both the thresholds and the sign of what concentration on one side does to delay on the other, and the opening sheet leaves it untreated."
    }

## The verifier's report

Each line is one statement of the two sheets. The label is one of: verified,
verified under a condition (the claim holds only on a region the statement did
not state), refuted, not decided (too loose to test, or it needs a primitive
the session does not have).

- **P1: verified.** Algebra gets: the best effort that can be sustained below rho = 1/2 is (v + phi*sigma*omega*(1 - H_r)*(1 - 2*rho))/k, so delay rises with H_r at the claim. The threshold for the monopoly effort v/k is 1/2 for a symbolic number of carriers (True). At a numeric point the agreement holds between that effort and Nash and fails past it (True).
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
- **P2: verified.** Algebra gets: with the traffic that just holds written in H_a, the derivative of delay at H_a = 0 is the claim. The threshold above which traffic is flat in H_a is the one in the statement (True). At a numeric point the agreement holds between the traffic used and Nash and fails past it (True). The claim is a slope at the unconcentrated limit only.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
- **P3: verified.** Algebra gets: for rho from 1/2 up to the airport threshold after entry, effort stays at v/k and traffic rises with one more carrier, so delay rises. Effort fixed at v/k: True. Airport threshold above 1/2 and rising in n: True. The sign of the slope of traffic in the number of carriers is the polynomial in the derivation, concave in rho and positive at rho = 0 and at the threshold: True. Step by step, with 2 to 40 carriers after entry and 12 values of rho in the range: traffic rises in 468 of 468; at or above the threshold it is unchanged in 78 of 78. The upper bound on rho is in the setting, not in the added assumption; both are needed.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
- **C1: verified.** Algebra gets: the traffic that just holds equals the efficient traffic M/(beta + 2*theta) at the claim. Efficient traffic is the one-period traffic at the efficient concentration, which the brief lists as known. On a grid of 171 points with H_a below theta/(beta + theta) the value lies between 0 and 1 and below the threshold of full coordination at 171, so the branch used is the right one.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
- **C2: verified.** Algebra gets: traffic tends to M/(beta + theta) as H_a goes to zero and is M/(2*(beta + theta)) with one carrier, for any rho below one. The two ends are the one-period traffic at H_a = 0 and at H_a = 1; what the statement adds is that rho does not enter either.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
