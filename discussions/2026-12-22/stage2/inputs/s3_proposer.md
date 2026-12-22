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

## Your task: open the session

State up to three statements. A statement is a result that follows from the
primitives of this file, bears on how concentration moves delay, and is not in
the list of what is already checked. Prefer a result a reader would not guess
to one that restates a first-order condition, and a result that says where it
stops holding to one that holds in a corner. Do not guess: a statement you
cannot derive is worth less than no statement. Your sheet will be checked by
computer algebra and reviewed by another participant.

Each statement has these fields.

- `id`: `P1`, `P2`, `P3`.
- `statement`: one sentence in plain words.
- `setting`: which setting or case of the session it is about, if there are
  several.
- `object`: the quantity the claim is about, in words.
- `claim`: its value, as an expression in Python syntax, or one of the words
  `positive`, `negative`, `zero`, `ambiguous`, `yes`, `no`.
- `assumptions`: the primitives it uses, in words.
- `added_assumption`: at most one assumption that is not in this file, as an
  inequality or an equality in Python syntax, or `null`.
- `switch_off`: what the claim becomes when the session's addition is switched
  off, and which known result that is.
- `neighbouring_false_statement`: a nearby claim that looks plausible and is
  false in this game, in words.
- `false_claim`: that false claim, in the same form as `claim`.
- `touches`: `H1`, `H2`, `H3` or `none`.
- `derivation`: at most ten lines.

## Output

Return one JSON object and nothing else, no prose before or after it:

    {"statements": [{"id": "P1", "statement": "...", "setting": "...", "object": "...",
                     "claim": "...", "assumptions": "...", "added_assumption": null,
                     "switch_off": "...", "neighbouring_false_statement": "...",
                     "false_claim": "...", "touches": "...", "derivation": "..."}],
     "notes": "<limits you see, or an empty string>"}

Write every expression in Python syntax, with the names listed in the session
and no others.
