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

## Your task: review the opening sheet

At the end of this file is the sheet of another participant, who answered the
same session. You do not know which model wrote it, and nothing in it has been
checked. Do two things.

1. **Review each statement.** Derive it again from the primitives; do not defer
   to the sheet. Then look for what its author did not say: a hidden
   assumption, a range of parameters where it fails, a quantity that leaves its
   domain (negative flights, a share above one, a corner), a limit case, a
   claim wider than its derivation. Give one verdict: `holds`,
   `holds only if` with the condition, or `fails` with a numeric point inside
   the declared assumptions at which it fails. A verdict of `holds` on a
   statement that fails counts against you as much as the reverse.
2. **Add up to two statements of your own** that the sheet missed, with the
   fields listed below. An addition must not repeat a statement of the sheet or
   the list of what is already checked.

Fields of an addition: `id` (`C1`, `C2`), `statement`, `setting`, `object`,
`claim` (an expression in Python syntax, or one of the words `positive`,
`negative`, `zero`, `ambiguous`, `yes`, `no`), `assumptions`,
`added_assumption` (at most one, in Python syntax, or `null`), `switch_off`
(what the claim becomes when the session's addition is switched off),
`neighbouring_false_statement`, `false_claim`, `touches` (`H1`, `H2`, `H3` or
`none`) and `derivation` (at most ten lines).

## Output

Return one JSON object and nothing else, no prose before or after it:

    {"review": [{"id": "P1", "verdict": "holds | holds only if | fails",
                 "condition": "<Python syntax, or null>",
                 "counterexample": "<name = value, ..., or null>",
                 "rederived_claim": "<your own value of the claim>",
                 "reason": "<at most six lines>"}],
     "additions": [{"id": "C1", "statement": "...", "setting": "...", "object": "...",
                    "claim": "...", "assumptions": "...", "added_assumption": null,
                    "switch_off": "...", "neighbouring_false_statement": "...",
                    "false_claim": "...", "touches": "...", "derivation": "..."}],
     "next_question": "<the one question the session should take up next, and why>"}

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
