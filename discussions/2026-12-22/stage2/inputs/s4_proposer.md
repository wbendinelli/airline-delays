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
