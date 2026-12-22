# Seminar on the game: session 2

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

## Session 2: what a retained passenger is worth

**What the game leaves out, in the study's words.** "The value of a passenger
is fixed. If omega fell as rivals enter, the route effect could lose its single
direction. The game holds omega constant because H2 has one direction. This is
an assumption made to match the hypothesis, not a result."

**What this session adds.** The value of a retained passenger is the margin the
carrier earns on a passenger, and the margin comes out of competition on the
route. Write `mu_m` for the margin when the route has `m` carriers, and `mu_m1`
for the margin with `m + 1`. The margin replaces `omega`: the retention term is
`phi*sigma*mu_m*((m - 1)/m)*q*(e - e_bar)`. A carrier takes the margin as given
when it chooses effort, and the rest of the route stage is as in the game.

Three cases, from the general to the particular.

*Any margin.* `mu_1 > mu_2 > mu_3 > ...`, all positive.

*Quantities.* Each of the `m` carriers sells `q_j` at the fare
`p_j = a - q_j - g*Q_j`, where `Q_j` is the sum of the other carriers'
quantities and `g`, in `(0, 1]`, says how close substitutes the carriers are.
The unit cost is `c`, and `S = a - c > 0`. The carriers choose quantities at
the same time, and `mu_m` is the equilibrium fare less `c`.

*Prices.* The same demands, with `g` in `(0, 1)`, and the carriers choose fares
at the same time. `mu_m` is again the equilibrium fare less `c`.

*Switching it off.* `mu_m = omega` for every `m` gives the game as it stands.

**The question.** For which numbers of carriers does delay still rise with
route concentration? What does one more carrier do to effort? How does the
answer depend on how close substitutes the carriers are, and on whether they
compete in quantities or in prices?

**Already checked in the repository. Do not restate these.**

- If the value of a retained passenger fell with rivals at the rate
  `1/(m + 1)`, the route factor would be `H_r*(1 - H_r)/(1 + H_r)`, which peaks
  at `H_r = sqrt(2) - 1`.
- If entry moves `v` and `omega`, route delay moves by
  `-(Delta_v + phi*sigma*(1 - H_r)*Delta_omega)/k`, with no sign unless those
  two changes have one.
- Without the retention term and with effort paid per station, effort falls
  with the number of carriers.

**Names you may use in expressions.** `m, H_r, v, k, phi, sigma, omega, g, S,
a, c, mu_m, mu_m1`, the operators `+ - * / **`, parentheses and `sqrt()`.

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
       "statement": "One more carrier on the route raises effort and lowers delay if and only if the margin it leaves, as a fraction of the margin before entry, exceeds one minus the square of route concentration; so delay always falls when a monopoly route gets a second carrier, and the margin loss that entry can absorb shrinks with the square of 1/m after that.",
       "setting": "Any margin; m >= 1 carriers before entry, airport traffic F held fixed",
       "object": "The critical value of the ratio mu_m1/mu_m above which going from m to m + 1 carriers raises effort (lowers route delay), with H_r = 1/m measured before entry",
       "claim": "1 - H_r**2",
       "assumptions": "Symmetric carriers, one period, Nash in effort, margin taken as given when effort is chosen, even redistribution of delayed passengers, phi*sigma > 0, k > 0, positive margins, F given.",
       "added_assumption": null,
       "switch_off": "With mu_m = mu_m1 = omega the ratio is 1, which exceeds 1 - H_r**2 for every m, and the effort gain is phi*sigma*omega/(k*m*(m + 1)) > 0: entry always lowers delay, which is H2.",
       "neighbouring_false_statement": "Entry lowers delay if and only if the margin ratio exceeds one minus route concentration, that is, entry can absorb a margin loss of a share 1/m.",
       "false_claim": "1 - H_r",
       "touches": "H2",
       "derivation": "1. The first-order condition in e gives e_m = (v + phi*sigma*mu_m*(m - 1)/m)/k.\n2. With m + 1 carriers, e_m1 = (v + phi*sigma*mu_m1*m/(m + 1))/k.\n3. e_m1 - e_m = phi*sigma*(mu_m1*m/(m + 1) - mu_m*(m - 1)/m)/k.\n4. This is positive iff mu_m1/mu_m > (m - 1)*(m + 1)/m**2 = 1 - 1/m**2 = 1 - H_r**2.\n5. At m = 1 the threshold is 0 and any positive margin passes.\n6. With F fixed, d = delta*F - e, so delay moves by the opposite of effort.\n7. The false threshold fails, for example, at m = 2 with ratio 0.6: 0.6 > 1/2 but 0.6 < 3/4, so effort falls."
      },
      {
       "id": "P2",
       "statement": "When carriers compete in quantities, one more carrier on a route that already has at least two lowers delay only if the carriers are distant enough substitutes, g below 2/(m*(m - 1)); at that value entry leaves delay unchanged, and above it entry raises delay, so for perfect substitutes the third carrier changes nothing and every later one raises delay.",
       "setting": "Quantities; m >= 2 carriers before entry, g in (0, 1], airport traffic F held fixed",
       "object": "The critical degree of substitution g below which going from m to m + 1 carriers raises effort (lowers route delay)",
       "claim": "2/(m*(m - 1))",
       "assumptions": "Linear symmetric demands, common unit cost, S > 0, simultaneous quantities, margin equal to the equilibrium fare less c and taken as given in the effort choice, phi*sigma > 0, k > 0, F given.",
       "added_assumption": null,
       "switch_off": "With mu_m = omega for every m the effort gain is phi*sigma*omega/(k*m*(m + 1)) > 0 whatever g is, so there is no threshold and H2 returns. The limit g = 0 gives the same, with omega = S/2.",
       "neighbouring_false_statement": "The critical degree of substitution is the one computed with the number of carriers after entry, 2/(m*(m + 1)), so with close substitutes the third carrier already raises delay.",
       "false_claim": "2/(m*(m + 1))",
       "touches": "H2",
       "derivation": "1. Maximise (S - q_j - g*Q_j)*q_j: S - 2*q_j - g*Q_j = 0.\n2. By symmetry q = S/(2 + g*(m - 1)), and the fare less c equals q, so mu_m = S/(2 + g*(m - 1)) and mu_m1 = S/(2 + g*m).\n3. Effort rises iff m/((m + 1)*(2 + g*m)) > (m - 1)/(m*(2 + g*(m - 1))).\n4. Cross-multiply: m**2*(2 + g*(m - 1)) - (m**2 - 1)*(2 + g*m) = 2 - g*m*(m - 1).\n5. So effort rises iff g < 2/(m*(m - 1)); at m = 1 the difference is 2 > 0 and effort always rises.\n6. At g = 1: m = 2 gives 0 (retention term phi*sigma*S/6 with two and with three carriers); m >= 3 gives a negative number.\n7. The false threshold at m = 2 is 1/3, but at g = 1/2 the difference is 2 - 1 = 1 > 0, so effort still rises."
      },
      {
       "id": "P3",
       "statement": "When carriers compete in prices, the critical degree of substitution is lower than under quantities, 2/(m*(m - 1) + 2) against 2/(m*(m - 1)), so for g between the two, entry on the same route raises delay under price competition and lowers it under quantity competition; from two carriers to three this happens for every g between 1/2 and 1.",
       "setting": "Prices; m >= 2 carriers before entry, g in (0, 1), airport traffic F held fixed",
       "object": "The critical degree of substitution g below which going from m to m + 1 carriers raises effort (lowers route delay) when carriers choose fares",
       "claim": "2/(m*(m - 1) + 2)",
       "assumptions": "The same linear symmetric demands and unit cost, S > 0, simultaneous fares, margin equal to the equilibrium fare less c and taken as given in the effort choice, phi*sigma > 0, k > 0, F given.",
       "added_assumption": null,
       "switch_off": "With mu_m = omega for every m the effort gain is phi*sigma*omega/(k*m*(m + 1)) > 0 whatever g is, so there is no threshold and H2 returns. The limit g = 0 gives the same, with omega = S/2.",
       "neighbouring_false_statement": "The way carriers compete changes the level of the margin but not the point where entry starts to raise delay, so the critical degree of substitution under prices is the same as under quantities.",
       "false_claim": "2/(m*(m - 1))",
       "touches": "H2",
       "derivation": "1. Inverting the demands, dq_j/dp_j = -(1 + g*(m - 2))/((1 - g)*(1 + g*(m - 1))) with rival fares fixed.\n2. At equal fares q = (S - mu_m)/(1 + g*(m - 1)).\n3. The condition q + mu_m*dq_j/dp_j = 0 gives (S - mu_m)*(1 - g) = mu_m*(1 + g*(m - 2)).\n4. So mu_m = S*(1 - g)/(2 + g*(m - 3)), which is S/2 at m = 1, and mu_m1 = S*(1 - g)/(2 + g*(m - 2)).\n5. Effort rises iff m**2*(2 + g*(m - 3)) - (m**2 - 1)*(2 + g*(m - 2)) > 0.\n6. The left side equals 2*(1 - g) - g*m*(m - 1).\n7. So effort rises iff g < 2/(m*(m - 1) + 2); at m = 1 the condition is g < 1, which always holds.\n8. At m = 2 the threshold is 1/2 under prices and 1 under quantities."
      }
     ],
     "notes": "All three statements hold airport traffic F fixed: they concern the route term only. If the entrant also changes n, the airport term moves as well and the total effect on delay (H3) is not signed here. The route stage takes q as given, while the quantity and price cases determine q; the statements use only the margin from those cases, and effort does not depend on q. Effort does not feed back into demand or fares. The thresholds in P2 and P3 are for m >= 2; from one carrier to two, effort always rises. P2 at g = 1 has the 1/(m + 1) margin already checked in the repository, whose peak at H_r = sqrt(2) - 1 lies between m = 2 and m = 3, consistent with the tie found here; the new content is the dependence on g, the integer comparison and the contrast with prices."
    }
