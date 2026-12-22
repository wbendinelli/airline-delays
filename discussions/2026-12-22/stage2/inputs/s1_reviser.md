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

## The review

    {
     "review": [
      {
       "id": "P1",
       "verdict": "holds",
       "condition": null,
       "counterexample": null,
       "rederived_claim": "delta*M*(n*HHI_a - 1)/((beta + theta)*(n + 1)*(1 + HHI_a))",
       "reason": "Summing the conditions gives traffic n*M/((beta + theta)*(n + 1)), and HHI_a = 1/n + (n + 1)**2*G2/(n**2*M**2).\nThe gap is zero at HHI_a = 1/n and increases in HHI_a at fixed n and M.\nThe comparison with fewer carriers needs the same mean M in both cases, and 1/HHI_a an integer for an exact symmetric counterpart.\nIt covers congestion delay only, not d net of effort."
      },
      {
       "id": "P2",
       "verdict": "holds",
       "condition": null,
       "counterexample": null,
       "rederived_claim": "phi*sigma*omega*(HHI_r - 1/m)/k",
       "reason": "e_j = (v + phi*sigma*omega*(1 - w_j))/k. Weighting by w_j puts HHI_r where the simple mean has 1/m, and delta*F cancels.\nImplicit: every w_j is positive. At w_j = 0 the profit is identically zero, that effort is indeterminate and the simple mean is not defined.\n'Unchanged' means at given m and F."
      },
      {
       "id": "P3",
       "verdict": "holds",
       "condition": null,
       "counterexample": null,
       "rederived_claim": "9*phi*sigma*omega*g/(k*M**2)",
       "reason": "Traffic is 2*M/(3*(beta + theta)), free of g, and HHI = 1/2 + 9*g**2/(2*M**2), so only effort moves.\nPositive on 0 < g < M/3, zero at g = 0.\nIt rests on the declared tie w_1 = s_1, on a fixed mean M and on w_2 = 1 - w_1. With route shares held fixed the derivative is zero."
      }
     ],
     "additions": [
      {
       "id": "C1",
       "statement": "On the route, the index is all that matters for the delay of the average passenger: H2 holds exactly with HHI_r in the place of H_r, whether the index comes from fewer carriers or from unequal shares. This is the opposite of the airport, where traffic follows the number of carriers and not the index.",
       "setting": "Route, any m, any positive passenger shares w_j summing to one, traffic given",
       "object": "Passenger-weighted mean delay of the route minus the game's route delay evaluated at H_r = HHI_r",
       "claim": "zero",
       "assumptions": "Common v and k, quadratic effort cost, redistribution in proportion to shares, shares given, rivals' effort taken as given, Nash in effort",
       "added_assumption": null,
       "switch_off": "With all w_j = 1/m, HHI_r = 1/m = H_r and the statement is H2 itself: the difference stays zero.",
       "neighbouring_false_statement": "As at the airport, putting the index in the place of 1/m in the route formula understates the delay when concentration comes from inequality.",
       "false_claim": "positive",
       "touches": "H2",
       "derivation": "1. e_j = (v + phi*sigma*omega*(1 - w_j))/k.\n2. Sum of w_j*e_j = (v + phi*sigma*omega*(1 - HHI_r))/k.\n3. The traffic term delta*F is common to all carriers, so the weighted delay is delta*F minus line 2.\n4. This is the game's formula at H_r = HHI_r; m does not appear separately."
      },
      {
       "id": "C2",
       "statement": "Carrier by carrier, route delay follows the carrier's own share and not the index: a carrier's delay can rise while route concentration falls, so H2 read through the index says nothing about the sign for a given carrier.",
       "setting": "Route, m >= 3 carriers, traffic given, shares moving from one distribution to another",
       "object": "Sign of the change in one carrier's delay relative to the sign of the change in HHI_r",
       "claim": "ambiguous",
       "assumptions": "Common v and k, delayed passengers redistributed in proportion to shares, all shares positive, Nash in effort",
       "added_assumption": null,
       "switch_off": "With all w_j = 1/m before and after, w_j = HHI_r and each carrier's delay rises with the index: the sign is positive.",
       "neighbouring_false_statement": "When the route index rises, the delay of every carrier on the route rises.",
       "false_claim": "positive",
       "touches": "H2",
       "derivation": "1. Delay of j = delta*F - (v + phi*sigma*omega*(1 - w_j))/k, increasing in w_j at rate phi*sigma*omega/k.\n2. From shares (0.2, 0.7, 0.1) to (0.3, 0.35, 0.35), HHI_r falls from 0.54 to 0.335.\n3. Carrier 1's share rises by 0.1, so its delay rises by 0.1*phi*sigma*omega/k.\n4. From (1/3, 1/3, 1/3) to (0.4, 0.4, 0.2), HHI_r rises and carrier 1's delay rises too, so both signs occur."
      }
     ],
     "next_question": "What happens when inequality reaches the point where the weakest carrier stops flying (g_i <= -M/(n + 1), or g >= M/3 with two carriers)? All three statements stop there, traffic then depends on the values of the survivors, and this is where inequality and the number of carriers stop being separate sources of concentration, which is what H3 needs for entry and exit."
    }

## The verifier's report

Each line is one statement of the two sheets. The label is one of: verified,
verified under a condition (the claim holds only on a region the statement did
not state), refuted, not decided (too loose to test, or it needs a primitive
the session does not have).

- **P1: verified.** Algebra gets: delta*F less delta*M/((beta + theta)*(1 + HHI_a)) equals the claim, with F and HHI_a taken from the first-order conditions. Tested with the unequal game solved for two to four carriers, all flying. The claim rises with the index at a given n: True.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
- **P2: verified.** Algebra gets: the simple mean of the carriers' efforts less their passenger-weighted mean equals the claim. Delay is delta*F less effort and delta*F is common, so the gap in delay is the gap in effort with the sign turned. Tested for two to four carriers.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
- **P3: verified.** Algebra gets: with two carriers and route shares equal to airport shares, the derivative of passenger-weighted delay in g equals the claim. The airport share of the stronger carrier is 1/2 + 3*g/(2*M), which is the tie the statement adds: True. Traffic does not contain g. Two carriers only, by the statement's own setting.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
- **C1: verified.** Algebra gets: passenger-weighted effort is (v + phi*sigma*omega*(1 - HHI_r))/k, so the difference is zero. Tested for two to four carriers with any positive shares. The same identity is line 3 of the derivation of P2.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
- **C2: verified.** Algebra gets: a carrier's delay rises with its own share at the rate phi*sigma*omega/k, whatever the index does. In the sheet's two examples carrier 1's share rises both times while the index moves by -41/200 and by 2/75: both signs occur. The same holds with two carriers; the statement asks for three, which is narrower than needed.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
