# Seminar on the game: session 4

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

## Session 4: a schedule can be padded

**What the game leaves out, in the study's words.** "Effort is not observed,
and schedules are not chosen. An airline can also be on time by publishing a
longer flight time. The article names this limit of its measure (Section 3.3,
p. 46), and the game does not remove it."

**What this session adds.** Besides its effort `e`, a carrier chooses a buffer
`b >= 0`: time added to the published flight time. Measured delay is what the
statistics record, `l = D - e - b`. The time a passenger really loses against
the unpadded schedule is `D - e`: a buffer moves no aircraft. A passenger pays
`v` for a unit of measured punctuality, as in the game, and pays `lam` less for
each unit of buffer, because the published trip is longer, with
`0 <= lam < v`. A buffer costs the carrier `kappa*b**2/2` per passenger, in
aircraft and crew time, with `kappa > 0`. Rivals are compared on measured
delay. The carrier earns

    q*(A - B*(q + Q_o) - v*l - lam*b - c - k*e**2/2 - kappa*b**2/2) + phi*sigma*omega*((m - 1)/m)*q*(l_bar - l)

with `l_bar` the rivals' measured delay, taken as given. One period, Nash in
effort and buffer. Two settings.

*Setting 1, early arrivals count.* Measured delay may be negative: a carrier is
paid for arriving ahead of the published time as for any other unit of
punctuality.

*Setting 2, no credit beyond on time.* Measured delay cannot fall below zero:
the carrier chooses `e` and `b` subject to `e + b <= D`.

*Switching it off.* No buffer, `b = 0`, which is the limit of `kappa` going to
infinity, gives the game as it stands.

**The question.** What does the buffer do to the two effects of concentration:
on measured delay, and on the time passengers really lose? Where does the
effect of each concentration show: in measured delay, in the published flight
time, or in neither?

**Already checked in the repository. Do not restate these.**

- Effort is `(v + phi*sigma*omega*(1 - H_r))/k`, and delay rises with `H_r` at
  the rate `phi*sigma*omega/k`.
- Without the retention term and with effort paid per passenger, effort is
  `v/k` for any number of carriers.
- The airport effect is larger in size where each flight adds more delay.

**Names you may use in expressions.** `D, delta, F, M, beta, theta, H_a, H_r,
m, e, b, l, v, lam, kappa, k, phi, sigma, omega`, the operators `+ - * / **`,
parentheses and `sqrt()`.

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
       "statement": "When early arrivals count, the effect of route concentration on measured delay is larger than its effect on the time passengers really lose, by a factor that depends only on the two cost slopes; the excess is a shorter published flight time on concentrated routes.",
       "setting": "Setting 1, early arrivals count",
       "object": "ratio of the derivative of measured delay l with respect to H_r to the derivative of time really lost D - e with respect to H_r, at given D",
       "claim": "1 + k/kappa",
       "assumptions": "Quadratic per-passenger costs of effort and buffer; passengers pay v per unit of measured punctuality and lam less per unit of buffer, 0 <= lam < v; retention compares measured delay; symmetric Nash in effort and buffer; D does not depend on H_r.",
       "added_assumption": null,
       "switch_off": "As kappa goes to infinity the ratio goes to 1: measured delay and time lost are the same and both rise with H_r at the rate phi*sigma*omega/k, which is the known H2 result.",
       "neighbouring_false_statement": "Because the buffer moves no aircraft and leaves effort unchanged, measured delay and time really lost respond equally to route concentration.",
       "false_claim": "1",
       "touches": "H2",
       "derivation": "Let W = v + phi*sigma*omega*(1 - H_r), using (m - 1)/m = 1 - H_r.\nPer passenger, the first-order condition in e is W - k*e = 0, so e = W/k.\nThe first-order condition in b is W - lam - kappa*b = 0, so b = (W - lam)/kappa, positive since W >= v > lam.\nThe objective is strictly concave and separable in (e, b), so this is the unique best reply.\nl = D - W/k - (W - lam)/kappa and dW/dH_r = -phi*sigma*omega.\nd(l)/dH_r = phi*sigma*omega*(1/k + 1/kappa).\nd(D - e)/dH_r = phi*sigma*omega/k.\nd(b)/dH_r = -phi*sigma*omega/kappa: the published time carries the difference.\nRatio = (1/k + 1/kappa)/(1/k) = 1 + k/kappa.\nD enters neither e nor b, so the airport effect passes one for one into both delays and not into the buffer."
      },
      {
       "id": "P2",
       "statement": "When there is no credit beyond on time and the limit binds with a positive buffer, airport concentration still reduces the time passengers really lose, but measured delay stays at zero and the whole of this effect shows in the published flight time.",
       "setting": "Setting 2, no credit beyond on time, limit e + b <= D binding and b > 0",
       "object": "derivative with respect to H_a of the time really lost D - e, equal to the derivative of the buffer b, at given H_r",
       "claim": "-k*delta*F/((k + kappa)*(1 + H_a))",
       "assumptions": "Setting 2 constraint; quadratic costs of effort and buffer; lam per unit of buffer; airport stage traffic F = M/((beta + theta)*(1 + H_a)) and D = delta*F; the two concentrations move separately.",
       "added_assumption": "lam/k < D < (v + phi*sigma*omega*(1 - H_r))/k + (v + phi*sigma*omega*(1 - H_r) - lam)/kappa",
       "switch_off": "As kappa goes to infinity with the limit kept, b = 0, e = D and the claim goes to 0. With the limit removed as well, the game as it stands returns and the derivative is -delta*F/(1 + H_a), the known H1 result.",
       "neighbouring_false_statement": "Since measured delay is zero whatever the airport's concentration, airport concentration has no effect on the time passengers really lose.",
       "false_claim": "0",
       "touches": "H1",
       "derivation": "Let W = v + phi*sigma*omega*(1 - H_r). With multiplier mu on e + b <= D: W - k*e = mu and W - lam - kappa*b = mu.\nSubtract: k*e = lam + kappa*b. With e + b = D: e = (lam + kappa*D)/(k + kappa), b = (k*D - lam)/(k + kappa).\nb > 0 if and only if D > lam/k.\nmu > 0 if and only if W > k*(lam + kappa*D)/(k + kappa), that is D < W/k + (W - lam)/kappa.\nMeasured delay is l = D - e - b = 0, so its derivative in H_a is 0.\nTime lost is D - e = b = (k*D - lam)/(k + kappa), with derivative k/(k + kappa) in D.\nFrom F = M/((beta + theta)*(1 + H_a)), dD/dH_a = -delta*F/(1 + H_a).\nThe product gives the claim. W does not appear in e or b, so H_r moves nothing in this region.\nIf D <= lam/k, then b = 0 and e = D, and the time lost is 0."
      },
      {
       "id": "P3",
       "statement": "When there is no credit beyond on time, there is a cutoff in route concentration: at or below it route concentration moves neither measured delay, nor the published time, nor the time really lost, and only above it does measured delay rise with route concentration.",
       "setting": "Setting 2, no credit beyond on time, comparing the binding and slack regions",
       "object": "the level of H_r at which the limit e + b <= D stops binding, at given D",
       "claim": "1 + (v - k*(lam + kappa*D)/(k + kappa))/(phi*sigma*omega)",
       "assumptions": "Setting 2 constraint; quadratic costs of effort and buffer; lam per unit of buffer, 0 <= lam < v; even redistribution of delayed passengers; D given at the route stage.",
       "added_assumption": null,
       "switch_off": "As kappa goes to infinity the cutoff goes to 1 + (v - k*D)/(phi*sigma*omega), the H_r at which the known effort (v + phi*sigma*omega*(1 - H_r))/k equals D. Above it the known H2 slope phi*sigma*omega/k holds; the game as it stands has no limit and so has that slope everywhere.",
       "neighbouring_false_statement": "The route effect disappears only where the effort of the original game would by itself remove all the delay, so the buffer does not change the range of routes on which H2 shows.",
       "false_claim": "1 + (v - k*D)/(phi*sigma*omega)",
       "touches": "H2",
       "derivation": "Let W = v + phi*sigma*omega*(1 - H_r). The unconstrained choices are e = W/k and b = (W - lam)/kappa.\nThe limit binds if and only if W/k + (W - lam)/kappa >= D, that is W >= k*(lam + kappa*D)/(k + kappa).\nW falls in H_r; solving for equality gives the claimed cutoff.\nAt or below it, if k*D > lam: e = (lam + kappa*D)/(k + kappa), b = (k*D - lam)/(k + kappa), l = 0; none depends on H_r.\nIf k*D <= lam: b = 0, e = D, l = 0. Then k*(lam + kappa*D)/(k + kappa) <= lam < v, so the cutoff exceeds 1 and the limit always binds, as the formula says.\nAbove it the limit is slack: l has slope phi*sigma*omega*(1/k + 1/kappa), D - e has slope phi*sigma*omega/k, b has slope -phi*sigma*omega/kappa.\nIf v >= k*(lam + kappa*D)/(k + kappa), the cutoff is at least 1 and the route effect shows on no route, monopoly included.\nIf v + phi*sigma*omega <= k*(lam + kappa*D)/(k + kappa), the cutoff is at most 0 and the effect shows on every route.\nThe cutoff exceeds the no-buffer one exactly when k*D > lam: the buffer then widens the range where H2 is invisible."
      }
     ],
     "notes": "H_r = 1/m takes discrete values, so derivatives in H_r and the cutoff treat it as continuous; the comparisons between two values of m keep the same signs. P2 holds inside one region: a large change in H_a can move D across either bound. P3 takes D as given, so the cutoff itself moves with H_a: a lower H_a raises D and lowers the cutoff. For H3, in the binding region with a positive buffer the fall in H_r has no effect and the fall in H_a raises both the buffer and the time lost while measured delay stays at zero; this holds only if the route remains in that region after entry. Delay is deterministic here, so the exact zero of measured delay in setting 2 would not survive random delay unchanged. P2's added assumption is a chained inequality that states the region (limit binding, buffer positive), not a new primitive."
    }

## The review

    {
     "review": [
      {
       "id": "P1",
       "verdict": "holds",
       "condition": null,
       "counterexample": null,
       "rederived_claim": "1 + k/kappa",
       "reason": "With W = v + phi*sigma*omega*(1 - H_r): e = W/k and b = (W - lam)/kappa > 0 since lam < v, including monopoly.\nThe objective is concave and separable and each best reply is independent of l_bar.\nThe slopes in H_r are phi*sigma*omega*(1/k + 1/kappa) for l and phi*sigma*omega/k for D - e; their ratio is as claimed.\nb falls as H_r rises, so the published time is shorter. Setting 1 allows l < 0 and D - e < 0."
      },
      {
       "id": "P2",
       "verdict": "holds",
       "condition": null,
       "counterexample": null,
       "rederived_claim": "-k*delta*F/((k + kappa)*(1 + H_a))",
       "reason": "On e + b = D with k*e = lam + kappa*b: b = D - e = (k*D - lam)/(k + kappa), and l = 0.\ndD/dH_a = -delta*F/(1 + H_a), which gives the claim.\nThe stated chain is exactly the region where the limit binds and b > 0.\nAs kappa grows, b goes to 0 and e to D, as the switch-off says. The result is local to that region."
      },
      {
       "id": "P3",
       "verdict": "holds",
       "condition": null,
       "counterexample": null,
       "rederived_claim": "1 + (v - k*(lam + kappa*D)/(k + kappa))/(phi*sigma*omega)",
       "reason": "The limit binds iff v + phi*sigma*omega*(1 - H_r) >= k*(lam + kappa*D)/(k + kappa); inside it l = 0 and e, b do not depend on H_r.\nThe cutoff may fall outside (0, 1], and then every route is on one side.\nIf k*D < lam, the limit would really stop binding where W = k*D, not at the formula; both levels exceed 1, so no route is affected.\nThe neighbouring statement is false only when k*D > lam."
      }
     ],
     "additions": [
      {
       "id": "C1",
       "statement": "With no credit beyond on time, the two concentrations are no longer additive. Between two routes of the same airport, one where the limit is slack and one where it binds with a positive buffer, the airport effect on time really lost is larger on the slack, more concentrated route, by a factor set by the two cost slopes. On measured delay it shows only on the slack route.",
       "setting": "Setting 2, no credit beyond on time",
       "object": "derivative of D - e with respect to H_a on a slack route divided by the same derivative on a binding route with b > 0, at the same D",
       "claim": "1 + kappa/k",
       "assumptions": "Setting 2; same D on both routes; route concentrations on opposite sides of the cutoff, which lies inside (0, 1); quadratic costs; 0 <= lam < v.",
       "added_assumption": "lam < k*D",
       "switch_off": "In the game as it stands (no buffer, no limit) the ratio is 1: the effects of H_a and H_r are additive. With the limit kept and kappa going to infinity, the effect on the binding route goes to 0 and the ratio grows without bound.",
       "neighbouring_false_statement": "Since the two concentrations move separately, the airport effect on time really lost is the same on every route of the airport, whatever the route's concentration.",
       "false_claim": "1",
       "touches": "H1",
       "derivation": "Slack: D - e = D - (v + phi*sigma*omega*(1 - H_r))/k.\nIts derivative in H_a is dD/dH_a.\nBinding with b > 0: D - e = (k*D - lam)/(k + kappa).\nIts derivative in H_a is (k/(k + kappa))*dD/dH_a.\ndD/dH_a = -delta*F/(1 + H_a), equal on both routes.\nRatio = (k + kappa)/k = 1 + kappa/k.\nMeasured delay: derivative dD/dH_a on the slack route, 0 on the binding one."
      },
      {
       "id": "C2",
       "statement": "With no credit beyond on time, the more passengers dislike a longer published trip, the lower the route concentration above which route concentration shows. The dislike does not change the size of the effect where it shows, but it widens the set of routes on which it does.",
       "setting": "Setting 2, no credit beyond on time",
       "object": "derivative with respect to lam of the cutoff in H_r, at given D",
       "claim": "-k/((k + kappa)*phi*sigma*omega)",
       "assumptions": "Setting 2; quadratic costs; 0 <= lam < v; D given; H_r treated as continuous.",
       "added_assumption": "k*(lam + kappa*D)/(k + kappa) > v",
       "switch_off": "As kappa goes to infinity the derivative goes to 0: without a buffer, lam plays no part.",
       "neighbouring_false_statement": "Since lam changes neither effort nor the slope of measured delay in H_r, it has no bearing on which routes show the effect of route concentration.",
       "false_claim": "0",
       "touches": "H2",
       "derivation": "Cutoff = 1 + (v - k*(lam + kappa*D)/(k + kappa))/(phi*sigma*omega).\nDifferentiate in lam: -k/((k + kappa)*phi*sigma*omega), negative.\nReason: a higher lam lowers the unconstrained buffer (W - lam)/kappa,\nso e + b reaches D only at a higher W.\nAbove the cutoff the slope of l in H_r is phi*sigma*omega*(1/k + 1/kappa), free of lam.\nThe added assumption puts the cutoff below 1."
      }
     ],
     "next_question": "Make delay random, so that the floor applies to each flight's realised delay and measured delay is the expected value of the part above zero. The sharp results of Setting 2 (measured delay exactly zero, a cutoff in H_r, the airport effect hidden entirely in the schedule) depend on deterministic delay. The session should find which of them survive as smooth attenuation, and whether the buffer then changes the sign of either concentration effect."
    }

## The verifier's report

Each line is one statement of the two sheets. The label is one of: verified,
verified under a condition (the claim holds only on a region the statement did
not state), refuted, not decided (too loose to test, or it needs a primitive
the session does not have).

- **P1: verified.** Algebra gets: measured delay rises with H_r at phi*sigma*omega*(1/k + 1/kappa) and time really lost at phi*sigma*omega/k; the ratio is the claim. From the two first-order conditions of setting 1. The buffer falls as H_r rises (True), which is where the excess goes.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
- **P2: verified.** Algebra gets: where the limit binds with a positive buffer, time really lost is (k*D - lam)/(k + kappa) and measured delay is zero; its derivative in H_a is the claim. The region the statement adds is the one algebra gets (True). Against a search over the corners of one carrier's problem at 400 random points: 144 of 144 points inside the region give the closed form, and 256 of 256 outside it give something else.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
- **P3: verified.** Algebra gets: the limit binds where v + phi*sigma*omega*(1 - H_r) is at least k*(lam + kappa*D)/(k + kappa), which gives the claim; inside that region effort and buffer do not contain H_r. Where k*D <= lam there is no buffer and the limit stops binding at 1 + (v - k*D)/(phi*sigma*omega), not at the claim: at 61 random points of that kind the two differ at 61, and both exceed 1 at 61. So no route is on the wrong side, as the derivation of the statement says, but the expression is the exact level only when k*D > lam.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
- **C1: verified.** Algebra gets: time really lost moves one for one with D where the limit is slack and by k/(k + kappa) where it binds with a buffer; the ratio is the claim. The same D on both routes, so dD/dH_a cancels. This is P2 divided into the known airport slope.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
- **C2: verified.** Algebra gets: the derivative of the cutoff of P3 in lam is the claim. This is P3 differentiated in lam. The slope of measured delay above the cutoff does not contain lam.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
