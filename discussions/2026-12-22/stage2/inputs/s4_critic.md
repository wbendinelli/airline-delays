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
