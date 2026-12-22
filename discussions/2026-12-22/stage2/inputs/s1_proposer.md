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
