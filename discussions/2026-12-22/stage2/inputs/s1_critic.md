# Seminar on the game: session 1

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

## Session 1: carriers that are not alike

**What the game leaves out, in the study's words.** "Airlines are alike.
Concentration rises in this game only because there are fewer airlines. It can
also rise because one airline grows at the expense of another, and then the
result changes."

**What this session adds.**

*At the airport.* The `n` carriers have net values `M + g_i`, with the `g_i`
summing to zero, so that `M` is their mean. Carrier `i` earns
`f_i*(M + g_i - (beta + theta)*F)`. All of them fly: every `g_i` is above
`-M/(n + 1)`. The share of carrier `i` in traffic is `s_i = f_i/F`, and airport
concentration is the index `HHI_a`, the sum of the squared `s_i`. Write `G2`
for the sum of the squared `g_i`. With two carriers write `g_1 = g` and
`g_2 = -g`. One period, Nash in flights.

*On the route.* The `m` carriers have passenger shares `w_j`, given, that sum
to one. A delayed passenger redistributes over the carriers in proportion to
their shares, so carrier `j` loses the share `1 - w_j` of the flow its own
delay sets off. Its retention term is
`phi*sigma*omega*(1 - w_j)*q_j*(e_j - e_bar)`, and the rest of its profit is as
in the game. Route concentration is the index `HHI_r`, the sum of the squared
`w_j`. The delay of carrier `j` on the route is `delta*F - e_j`, and the delay
of the route is the passenger-weighted mean of those. One period, Nash in
effort.

*Switching it off.* All `g_i = 0` and all `w_j = 1/m` give the game as it
stands.

**The question.** When concentration rises because carriers become unequal,
and not because they become fewer, what happens to traffic, to effort and to
delay: at the airport, on the route, and carrier by carrier? Which results of
the game are about the index, and which are about the number of carriers?

**Not part of this session.** Welfare and tolls.

**Already checked in the repository. Do not restate these.**

- With two unequal carriers, the index rises with the inequality and total
  traffic does not move.
- With a fringe, making two or three dominant carriers unequal around the same
  mean raises the index and leaves traffic where it was.
- If one of two dominant carriers becomes better (its value rises and the
  other's does not fall), the index and traffic rise together.
- With symmetric carriers the internalised share is `1/n`, and effort is
  `(v + phi*sigma*omega*(1 - H_r))/k`.

**Names you may use in expressions.** `M, beta, theta, delta, n, m, v, k, phi,
sigma, omega, H_a, H_r, HHI_a, HHI_r, G2, g, g_i, s_i, w_j, w_1, w_2`, the
operators `+ - * / **`, parentheses and `sqrt()`.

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
       "statement": "At an airport whose carriers are unequal around a given mean value, putting the index in the place of 1/n in the game's traffic formula understates congestion delay, by an amount that grows with the index: the same index means more delay when it comes from inequality than when it comes from fewer carriers.",
       "setting": "Airport, n carriers with net values M + g_i, all flying, n fixed",
       "object": "True congestion delay delta*F minus the delay obtained by putting HHI_a in the place of H_a in the game's formula, delta*M/((beta + theta)*(1 + HHI_a))",
       "claim": "delta*M*(n*HHI_a - 1)/((beta + theta)*(n + 1)*(1 + HHI_a))",
       "assumptions": "Linear airport profits, common beta and theta, Nash in flights, g_i summing to zero, every g_i above -M/(n + 1) so that all carriers fly",
       "added_assumption": null,
       "switch_off": "With all g_i = 0, HHI_a = 1/n and the gap is zero: the known traffic formula F = M/((beta + theta)*(1 + H_a)) is recovered.",
       "neighbouring_false_statement": "The game's traffic formula stays exact when the index HHI_a replaces 1/n, so the gap is zero whatever the source of concentration.",
       "false_claim": "0",
       "touches": "H1",
       "derivation": "1. First-order condition of i: M + g_i - (beta + theta)*F - (beta + theta)*f_i = 0.\n2. Sum over i, with the g_i summing to zero: F = n*M/((beta + theta)*(n + 1)).\n3. Then f_i = (M/(n + 1) + g_i)/(beta + theta), positive if and only if g_i > -M/(n + 1).\n4. s_i = 1/n + (n + 1)*g_i/(n*M), so HHI_a = 1/n + (n + 1)**2*G2/(n**2*M**2).\n5. Gap = (delta*M/(beta + theta))*(n/(n + 1) - 1/(1 + HHI_a)).\n6. n/(n + 1) - 1/(1 + HHI_a) = (n*HHI_a - 1)/((n + 1)*(1 + HHI_a)).\n7. By line 4, n*HHI_a - 1 = (n + 1)**2*G2/(n*M**2), positive as soon as one g_i is not zero.\n8. In line 5 only -1/(1 + HHI_a) varies with the index at fixed n, so the gap increases in HHI_a."
      },
      {
       "id": "P2",
       "statement": "On a route with a given number of carriers, inequality raises the delay of the average passenger but leaves the simple average of the carriers' delays unchanged, so the gap between the two averages is proportional to the excess of the index over 1/m.",
       "setting": "Route, m carriers with given passenger shares w_j, F given",
       "object": "Passenger-weighted mean delay of the route minus the unweighted mean of the m carriers' delays",
       "claim": "phi*sigma*omega*(HHI_r - 1/m)/k",
       "assumptions": "Quadratic effort cost, common v and k, delayed passengers redistributed in proportion to shares, shares given, rivals' effort taken as given, Nash in effort",
       "added_assumption": null,
       "switch_off": "With all w_j = 1/m, HHI_r = 1/m and the gap is zero: every carrier makes the known effort (v + phi*sigma*omega*(1 - H_r))/k and both averages give the known delay of H2.",
       "neighbouring_false_statement": "Inequality raises the delay of the average carrier as much as that of the average passenger, so the two averages coincide and either one measures H2.",
       "false_claim": "0",
       "touches": "H2",
       "derivation": "1. First-order condition of j, divided by q_j: v - k*e_j + phi*sigma*omega*(1 - w_j) = 0.\n2. So e_j = (v + phi*sigma*omega*(1 - w_j))/k: the larger carrier makes less effort and has more delay.\n3. Passenger-weighted mean effort, with the w_j summing to one: (v + phi*sigma*omega*(1 - HHI_r))/k.\n4. Unweighted mean effort, with mean share 1/m: (v + phi*sigma*omega*(1 - 1/m))/k.\n5. The second depends on m only; the first depends on HHI_r only.\n6. delta*F is common to all carriers and cancels in the difference of delays.\n7. Gap = line 4 minus line 3 = phi*sigma*omega*(HHI_r - 1/m)/k, positive for unequal shares."
      },
      {
       "id": "P3",
       "statement": "When two carriers have the same shares on the route as at the airport, making them more unequal always raises route delay, because the airport effect of concentration is absent and only the loss of effort is left, whereas a fall in the number of carriers would set the two effects against each other.",
       "setting": "Airport and route together, n = m = 2, values M + g and M - g, with 0 < g < M/3",
       "object": "Derivative with respect to g of the passenger-weighted mean delay of the route",
       "claim": "9*phi*sigma*omega*g/(k*M**2)",
       "assumptions": "Primitives of both stages with two carriers, both flying, mean value M fixed, passenger shares taken as given when effort is chosen",
       "added_assumption": "w_1 == 1/2 + 3*g/(2*M)",
       "switch_off": "At g = 0 the derivative is zero and delay is that of the game with H_a = H_r = 1/2: 2*delta*M/(3*(beta + theta)) - (v + phi*sigma*omega/2)/k.",
       "neighbouring_false_statement": "The rise in the airport index caused by inequality also cuts congestion as in H1, so the effect on route delay is the sum of the two opposed index effects and has no definite sign.",
       "false_claim": "(9*g/M**2)*(phi*sigma*omega/k - delta*M/((beta + theta)*(1 + HHI_a)**2))",
       "touches": "H3",
       "derivation": "1. With n = 2, F = 2*M/(3*(beta + theta)), which does not contain g.\n2. f_1 = (M/3 + g)/(beta + theta), so s_1 = 1/2 + 3*g/(2*M); the added assumption sets w_1 = s_1 and w_2 = 1 - w_1.\n3. HHI_r = HHI_a = 1/2 + 9*g**2/(2*M**2).\n4. e_j = (v + phi*sigma*omega*(1 - w_j))/k, so mean effort is (v + phi*sigma*omega*(1 - HHI_r))/k.\n5. Route delay = 2*delta*M/(3*(beta + theta)) - (v + phi*sigma*omega*(1 - HHI_r))/k.\n6. Its derivative in g is (phi*sigma*omega/k)*9*g/M**2, positive for g > 0.\n7. In the symmetric game with a common index H, the slope of delay in H is phi*sigma*omega/k - delta*M/((beta + theta)*(1 + H)**2), of either sign.\n8. The result stops at g = M/3, where the weaker carrier no longer flies and F starts to depend on g."
      }
     ],
     "notes": "P1 and P3 need a fixed mean value M and all carriers flying. If the mean moves, traffic moves with it, and if a carrier leaves, traffic depends on the values of those that stay. P1 takes from the checked list the fact that inequality leaves traffic unchanged; what it adds is the size of the error made by using the index in the H1 formula, for any n. P2 takes passenger shares as given and v and k as common to all carriers. P3 rests on equal shares at the airport and on the route, which the file does not impose; without it the route effect follows HHI_r alone. P3 describes a change in inequality between two carriers, not entry, so it bears on H3 only by separating the inequality part of a change in concentration from the part due to numbers."
    }
