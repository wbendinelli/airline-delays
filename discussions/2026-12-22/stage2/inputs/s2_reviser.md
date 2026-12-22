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

## The review

    {
     "review": [
      {
       "id": "P1",
       "verdict": "holds",
       "condition": null,
       "counterexample": null,
       "rederived_claim": "1 - H_r**2",
       "reason": "The first-order condition gives e = (v + phi*sigma*mu_m*(m - 1)/m)/k. So e rises iff mu_m1*m/(m + 1) > mu_m*(m - 1)/m, i.e. mu_m1/mu_m > 1 - 1/m**2.\nThe threshold is 0 at m = 1, and positive margins suffice. Delay moves opposite to effort because F is held fixed, as the setting declares."
      },
      {
       "id": "P2",
       "verdict": "holds",
       "condition": null,
       "counterexample": null,
       "rederived_claim": "2/(m*(m - 1))",
       "reason": "mu_m = S/(2 + g*(m - 1)) and mu_m1 = S/(2 + g*m). The sign of the effort change is that of 2 - g*m*(m - 1).\nAt g = 1 it is zero for m = 2 and negative for m >= 3. At m = 2 the threshold is the edge of the domain, so no admissible g raises delay there, consistent with the statement."
      },
      {
       "id": "P3",
       "verdict": "holds",
       "condition": null,
       "counterexample": null,
       "rederived_claim": "2/(m*(m - 1) + 2)",
       "reason": "Inverting demand gives mu_m = S*(1 - g)/(2 + g*(m - 3)), positive for g in (0, 1). The sign of the effort change is that of 2 - g*(m*(m - 1) + 2).\nThis lies below the quantity threshold for every m >= 2. At m = 2 the two are 1/2 and 1, so effort moves in opposite directions for g strictly between them."
      }
     ],
     "additions": [
      {
       "id": "C1",
       "statement": "A falling margin can reverse the local effect of entry but never the comparison with monopoly: a route with any m >= 2 carriers has more effort and less delay than a monopoly route.",
       "setting": "Any positive margin sequence, hence also quantities and prices with g < 1; m >= 2; F held fixed",
       "object": "Effort with m carriers minus effort on a monopoly route",
       "claim": "phi*sigma*mu_m*(1 - H_r)/k",
       "assumptions": "Symmetric carriers, Nash in effort, margin taken as given, mu_m > 0, phi*sigma > 0, k > 0, F given.",
       "added_assumption": null,
       "switch_off": "phi*sigma*omega*(1 - H_r)/k",
       "neighbouring_false_statement": "Once the margin falls fast enough, a route with many carriers has more delay than a monopoly route.",
       "false_claim": "negative",
       "touches": "H2",
       "derivation": "1. e_m = (v + phi*sigma*mu_m*(1 - H_r))/k.\n2. At m = 1, 1 - H_r = 0, so e_1 = v/k whatever mu_1 is.\n3. e_m - e_1 = phi*sigma*mu_m*(1 - H_r)/k > 0 for m >= 2.\n4. With F fixed, delay differs by the negative of this."
      },
      {
       "id": "C2",
       "statement": "With the same demands and the same number m >= 2 of carriers, route delay is higher under price competition than under quantity competition, because the retained passenger is worth less; on a monopoly route the two coincide.",
       "setting": "Quantities against prices; g in (0, 1); m >= 1; F held fixed",
       "object": "Route delay under prices minus route delay under quantities",
       "claim": "phi*sigma*S*g**2*(m - 1)**2/(k*m*(2 + g*(m - 1))*(2 + g*(m - 3)))",
       "assumptions": "Linear symmetric demands, common unit cost, S > 0, simultaneous choices, margin taken as given in effort, phi*sigma > 0, k > 0, F given.",
       "added_assumption": null,
       "switch_off": "zero",
       "neighbouring_false_statement": "The delay gap between the two forms of competition is the margin gap times phi*sigma/k, with no dilution by the share of passengers that stays with the same carrier.",
       "false_claim": "phi*sigma*S*g**2*(m - 1)/(k*(2 + g*(m - 1))*(2 + g*(m - 3)))",
       "touches": "H2",
       "derivation": "1. Quantity margin: S/(2 + g*(m - 1)). Price margin: S*(1 - g)/(2 + g*(m - 3)).\n2. Their difference is S*g**2*(m - 1)/((2 + g*(m - 1))*(2 + g*(m - 3))).\n3. Delay is D - e, so the delay gap is phi*sigma*((m - 1)/m)/k times the margin difference.\n4. Both denominators are positive for g < 1 and m >= 1; the gap is zero at m = 1."
      }
     ],
     "next_question": "What happens to route delay when the entrant has a lower unit cost than the incumbents, so that margins, quantities and efforts differ across carriers? H3 concerns a low-cost entrant, while every result so far assumes symmetry and therefore cannot say whose effort falls or how passenger-weighted delay on the route moves."
    }

## The verifier's report

Each line is one statement of the two sheets. The label is one of: verified,
verified under a condition (the claim holds only on a region the statement did
not state), refuted, not decided (too loose to test, or it needs a primitive
the session does not have).

- **P1: verified.** Algebra gets: the gain in effort from one more carrier is zero at mu_m1/mu_m = (m - 1)*(m + 1)/m**2 and rises with mu_m1. Symbolic in the number of carriers and for any two positive margins. With airport traffic given, delay moves against effort.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
- **P2: verified.** Algebra gets: with the margin of quantity competition, S/(2 + g*(m - 1)), the gain in effort from one more carrier has the sign of 2 - g*m*(m - 1). The claim is a root of the gain for a symbolic number of carriers; the gain is positive below it and negative above it at m = 2, 3, 4, 7. At g = 1 the third carrier leaves effort unchanged (True) and each later one lowers it (True).
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
- **P3: verified.** Algebra gets: with the margin of price competition, S*(1 - g)/(2 + g*(m - 3)), the gain in effort from one more carrier has the sign of 2*(1 - g) - g*m*(m - 1). The claim is a root of the gain for a symbolic number of carriers, with the gain positive below and negative above at m = 2, 3, 4, 7. It lies below the quantity threshold for every m >= 2 (True); at m = 2 the two are 1/2 and 1.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
- **C1: verified.** Algebra gets: effort with m carriers less monopoly effort is phi*sigma*mu_m*(1 - 1/m)/k, positive for m >= 2. This is the known effort less the known monopoly effort with omega renamed mu_m; the margin enters only through its sign.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
- **C2: verified.** Algebra gets: effort under quantities less effort under prices equals the claim, which is the gap in delay with airport traffic given. Symbolic in the number of carriers. Both denominators are positive for g < 1 and m >= 1.
  The statement's own false claim was rejected.
  The stated switch-off is what algebra gets.
