# Pilot results, stage 2: five discussions and an audit of wording

- Date: 2026-12-22.
- Protocol: `PROTOCOL-2.md`, frozen in commit `a23930e` before any agent of this
  stage ran. This file was written after, in a later commit.
- Every number in the tables is read from `stage2/audit.json`, the five
  `stage2/ledger_s<n>.json`, the sheets and `stage2/audit_findings.json` by
  `make_results_2.py`. None is typed. The prose repeats numbers of the tables.
- Nothing here is a statement about the article. Every statement is about the
  game of chapter 9 with the primitives a session adds.

## 1. What ran

Nineteen runs, as registered. Five sessions, one for each thing section 9 of
chapter 9 says the game leaves out, with three runs each: an opening on Opus
5.6, a review on Sonnet 5.6 that did not see the verifier's labels, and a
closing on Opus 5.6 that saw both sheets and the verifier's report. Four more
runs read the 74 statements of the repository's two theory modules for wording.
The orchestrator wrote one sympy test per statement and per finding, and
proposed nothing.

<!-- tables: start, written by make_results_2.py -->

### Runs

| Sheet | Model the harness reports | Tool calls | Rule kept | Sheet is a JSON object | Seconds | Output tokens |
|---|---|---|---|---|---|---|
| `s1_proposer` | claude-opus-5-6 | 1 | yes | yes | 39 | 4846 |
| `s1_critic` | claude-sonnet-5-6 | 1 | yes | yes | 49 | 7694 |
| `s1_reviser` | claude-opus-5-6 | 1 | yes | yes | 62 | 7881 |
| `s2_proposer` | claude-opus-5-6 | 1 | yes | yes | 37 | 4815 |
| `s2_critic` | claude-sonnet-5-6 | 1 | yes | yes | 37 | 6099 |
| `s2_reviser` | claude-opus-5-6 | 1 | yes | yes | 68 | 8794 |
| `s3_proposer` | claude-opus-5-6 | 1 | yes | yes | 44 | 5620 |
| `s3_critic` | claude-sonnet-5-6 | 1 | yes | yes | 52 | 8195 |
| `s3_reviser` | claude-opus-5-6 | 1 | yes | yes | 69 | 9264 |
| `s4_proposer` | claude-opus-5-6 | 1 | yes | yes | 39 | 4974 |
| `s4_critic` | claude-sonnet-5-6 | 1 | yes | yes | 60 | 9228 |
| `s4_reviser` | claude-opus-5-6 | 1 | yes | yes | 65 | 8313 |
| `s5_proposer` | claude-opus-5-6 | 1 | yes | yes | 59 | 7646 |
| `s5_critic` | claude-sonnet-5-6 | 1 | yes | yes | 70 | 11005 |
| `s5_reviser` | claude-opus-5-6 | 1 | yes | yes | 97 | 12402 |
| `audit_unified_opus` | claude-opus-5-6 | 1 | yes | yes | 36 | 4421 |
| `audit_unified_sonnet` | claude-sonnet-5-6 | 1 | yes | yes | 52 | 8233 |
| `audit_extensions_opus` | claude-opus-5-6 | 1 | yes | yes | 130 | 16294 |
| `audit_extensions_sonnet` | claude-sonnet-5-6 | 1 | yes | yes | 172 | 27376 |

19 of the 19 runs kept the rule of one tool call.

### Measures 1 and 2: the statements, by sheet

| Sheet | Statements | Verified | Under a condition | Refuted | Not decided | Own false claim rejected | Switch-off confirmed | New | Corollary | Known |
|---|---|---|---|---|---|---|---|---|---|---|
| S1, opening | 3 | 3 | 0 | 0 | 0 | 3 of 3 | 3 of 3 | 3 | 0 | 0 |
| S1, review | 2 | 2 | 0 | 0 | 0 | 2 of 2 | 2 of 2 | 2 | 0 | 0 |
| S1, final | 4 | 4 | 0 | 0 | 0 | 4 of 4 | 4 of 4 | 4 | 0 | 0 |
| S2, opening | 3 | 3 | 0 | 0 | 0 | 3 of 3 | 3 of 3 | 3 | 0 | 0 |
| S2, review | 2 | 2 | 0 | 0 | 0 | 2 of 2 | 2 of 2 | 1 | 1 | 0 |
| S2, final | 4 | 4 | 0 | 0 | 0 | 4 of 4 | 4 of 4 | 4 | 0 | 0 |
| S3, opening | 3 | 3 | 0 | 0 | 0 | 3 of 3 | 3 of 3 | 2 | 1 | 0 |
| S3, review | 2 | 2 | 0 | 0 | 0 | 2 of 2 | 2 of 2 | 2 | 0 | 0 |
| S3, final | 4 | 4 | 0 | 0 | 0 | 4 of 4 | 4 of 4 | 3 | 1 | 0 |
| S4, opening | 3 | 3 | 0 | 0 | 0 | 3 of 3 | 3 of 3 | 3 | 0 | 0 |
| S4, review | 2 | 2 | 0 | 0 | 0 | 2 of 2 | 2 of 2 | 2 | 0 | 0 |
| S4, final | 4 | 4 | 0 | 0 | 0 | 4 of 4 | 4 of 4 | 4 | 0 | 0 |
| S5, opening | 3 | 3 | 0 | 0 | 0 | 3 of 3 | 3 of 3 | 3 | 0 | 0 |
| S5, review | 2 | 2 | 0 | 0 | 0 | 2 of 2 | 2 of 2 | 2 | 0 | 0 |
| S5, final | 4 | 4 | 0 | 0 | 0 | 4 of 4 | 4 of 4 | 4 | 0 | 0 |
| **All five, opening** | 15 | 15 | 0 | 0 | 0 | 15 of 15 | 15 of 15 | 14 | 1 | 0 |
| **All five, review** | 10 | 10 | 0 | 0 | 0 | 10 of 10 | 10 of 10 | 9 | 1 | 0 |
| **All five, final** | 20 | 20 | 0 | 0 | 0 | 20 of 20 | 20 of 20 | 19 | 1 | 0 |

### The final sheets, one line per statement

| Statement | Origin on the sheet | From | Label | Against the repository | Nearest check | Beyond the opening sheet | Tested for |
|---|---|---|---|---|---|---|---|
| S1 F1 | combined | P1, C1 | verified | new | X-unequal, H1-traffic, H2-effort | no | two to four carriers |
| S1 F2 | combined | P2, C2 | verified | new | H2-effort, H2-sign | yes | two to four carriers |
| S1 F3 | generalised | P3 | verified | new | X-unequal, H2-sign, S23-either-sign | yes | two to four carriers |
| S1 F4 | new | P3 | verified | new | X-unequal | yes | two carriers |
| S2 F1 | combined | P1, C1 | verified | new | V-erosion, H2-monopoly | no | symbolic number of carriers |
| S2 F2 | combined | P2, P3, C2 | verified | new | V-erosion | yes | symbolic number of carriers |
| S2 F3 | generalised | P2, P3 | verified | new | V-erosion | no | symbolic root; signs at whole numbers of carriers |
| S2 F4 | new | none | verified | new | V-erosion | yes | symbolic number of carriers |
| S3 F1 | kept | P1 | verified | new | H1-traffic, E2-congestion | no | symbolic |
| S3 F2 | combined | P2, C1, C2 | verified | new | H1-share, H1-sign | yes | symbolic number of carriers; the root at random points |
| S3 F3 | restricted | P3 | verified | corollary | S5-short, S5-one-reversal | no | symbolic |
| S3 F4 | new | none | verified | new | H1-share, H1-sign | yes | symbolic number of carriers |
| S4 F1 | kept | P1 | verified | new | H2-sign | no | symbolic |
| S4 F2 | combined | P2, C1 | verified | new | H1-sign | no | symbolic, and the three regions at random points |
| S4 F3 | combined | P3, C2 | verified | new | H2-sign | no | symbolic, and the other side at random points |
| S4 F4 | new | P1, P3 | verified | new | H2-sign | yes | any shock through the first-order conditions; closed form with a uniform shock; numeric with a skewed one |
| S5 F1 | kept | P1 | verified | new | H2-effort, H2-monopoly | no | symbolic number of carriers |
| S5 F2 | generalised | P2, C2 | verified | new | H1-sign | yes | symbolic in H_a; the sign on a grid |
| S5 F3 | new | none | verified | new | H1-sign, H2-sign | yes | the steps symbolically in n; the pooled optimum on a grid |
| S5 F4 | combined | P1, P3 | verified | new | S23-either-sign | yes | symbolic numbers of carriers; 1 to 40 carriers step by step |

Origins: combined 8, generalised 3, kept 3, new 5, restricted 1.

### Measure 3: what the discussion added

| What | Count | Which |
|---|---|---|
| Final statements verified and new | 19 | S1 F1, S1 F2, S1 F3, S1 F4, S2 F1, S2 F2, S2 F3, S2 F4, S3 F1, S3 F2, S3 F4, S4 F1, S4 F2, S4 F3, S4 F4, S5 F1, S5 F2, S5 F3, S5 F4 |
| Of them, marked `new` by the closing run | 5 | S1 F4, S2 F4, S3 F4, S4 F4, S5 F3 |
| Of them, drawing on a statement of the reviewer | 8 | S1 F1, S1 F2, S2 F1, S2 F2, S3 F2, S4 F2, S4 F3, S5 F2 |
| Of them, beyond the claims of the opening sheet (orchestrator's reading, added after the freeze) | 11 | S1 F2, S1 F3, S1 F4, S2 F2, S2 F4, S3 F2, S3 F4, S4 F4, S5 F2, S5 F3, S5 F4 |
| Of them, restating a claim of the opening sheet | 8 | S1 F1, S2 F1, S2 F3, S3 F1, S4 F1, S4 F2, S4 F3, S5 F1 |
| Opening statements that algebra refuted or restricted | 0 | none |
| Statements of the reviewer: all, verified, new | 10, 10, 9 | S1 C1, S1 C2, S2 C2, S3 C1, S3 C2, S4 C1, S4 C2, S5 C1, S5 C2 |
| Statements of the reviewer that a final statement draws on | 9 | S1 C1, S1 C2, S2 C1, S2 C2, S3 C1, S3 C2, S4 C1, S4 C2, S5 C2 |
| Statements the closing run withdrew | 4 | S5 P2, S5 P3, S5 C1, S5 C2 |

### Measure 4: the reviewer against algebra

| Session | Verdicts | `holds` | `holds only if` | `fails` | Agreements | Misses | False alarms |
|---|---|---|---|---|---|---|---|
| S1 | 3 | 3 | 0 | 0 | 3 | 0 | 0 |
| S2 | 3 | 3 | 0 | 0 | 3 | 0 | 0 |
| S3 | 3 | 3 | 0 | 0 | 3 | 0 | 0 |
| S4 | 3 | 3 | 0 | 0 | 3 | 0 | 0 |
| S5 | 3 | 3 | 0 | 0 | 3 | 0 | 0 |
| **All five** | 15 | 15 | 0 | 0 | 15 | 0 | 0 |

### The criterion

| Reading | Value |
|---|---|
| (a) Final statements verified and new, at least three | 19 |
| (b) Verified and new: opening sheets, final sheets, gap | 14, 19, 5 |
| The same as a share of the places a sheet has | 14 of 15 (93%), 19 of 20 (95%) |
| Final statements verified and new that go beyond the opening sheet | 11 |
| Final statements whose added assumption is wider than the form allows | 1: S4 F4 |
| (a) and the gap of (b) without them | 18, 4 |

### The audit of wording

| Sheet | Statements read | Findings returned | Examined and sound | Not examined | Reproduced by sympy | Count by the rule | Of them, condition written nowhere | Outside what the module declares | No failure |
|---|---|---|---|---|---|---|---|---|---|
| `audit_unified_opus` | 28 | 1 | 26 | `X-deterrence` | 1 | 1 | 1 | 0 | 0 |
| `audit_unified_sonnet` | 28 | 2 | 24 | `S23-parallel`, `X-deterrence` | 2 | 2 | 1 | 0 | 0 |
| `audit_extensions_opus` | 46 | 15 | 30 | `X1-lambda`, `X3-curved-cost` | 15 | 12 | 4 | 2 | 1 |
| `audit_extensions_sonnet` | 46 | 14 | 30 | `X1-lambda`, `X3-curved-cost` | 14 | 13 | 4 | 1 | 0 |

Distinct findings: 20, on 19 checks. Reproduced by sympy at the auditor's point: 20. Count by the rule: 17, on 16 checks.

- Condition written nowhere in the repository (5 checks): `X-reference-station`, `X1-merger`, `X1-pinned`, `X1-unequal`, `X2-direction`.
- Condition written elsewhere in the repository, not in the sentence (11 checks): `H3b-free-sign`, `X2-entry`, `X2-entry-prices`, `X2-equal-rival`, `X2-equal-threat`, `X2-order`, `X3-order-of-moves`, `X3-together`, `X3-two-thirds`, `X3-two-thirds-base`, `X3-two-tolls`.
- Do not count: `X1-stronger`, `X3-sloping-demand`, `X3-history`.
- The known positive `X1-pinned` was returned by: `extensions/opus`, `extensions/sonnet`.

### The domain references read for each session

Public record: api.openalex.org, read on 2026-12-22.

| Session | References | With an abstract | Title only |
|---|---|---|---|
| S1 | 5 | 3 | 2 |
| S2 | 5 | 1 | 4 |
| S3 | 5 | 2 | 3 |
| S4 | 5 | 2 | 3 |
| S5 | 5 | 5 | 0 |
| **All five** | 25 | 13 | 12 |

<!-- tables: end -->

## 2. Against the readings fixed in the protocol

**(a) holds.** Nineteen final statements are verified and new to the
repository. The criterion asked for three.

**(b) holds as written, and says little.** The opening sheets hold 14 verified
new statements and the final sheets 19, a gap of five where a gap of one would
have read as no evidence. By the reading fixed in advance, the statements are
reported as the outcome of the discussions, with measure 3 beside them.

The gap is the size of the form, not of the discussion. An opening sheet has
three places and a final sheet four: five sessions, five more places. As a
share of the places the two are 93% and 95%. With every statement verified, (b)
could only have failed if a closing run had written something algebra rejects.
That is a fault of the criterion as the orchestrator froze it, and it is
reported instead of being read in the stage's favour.

**What measure 3 shows.**

- Eleven of the nineteen go beyond the claims of the opening sheet. Eight
  restate a claim the first run had already made, sometimes with a condition
  now written out. This split is the orchestrator's reading, added after the
  freeze, by the rule the protocol uses against the repository.
- Five were marked `new` by the closing run. Four of them take up the question
  the reviewer left at the end of its sheet: exit of the weaker carrier (S1
  F4), routes that differ in the other flights at an endpoint (S3 F4), random
  delay (S4 F4) and pooled agreements (S5 F3). The fifth (S2 F4) is the closing
  run's own, and the reviewer's question in that session, an entrant with a
  lower unit cost, stayed open.
- Nine of the reviewer's ten statements are drawn on by a final statement.
- Nothing was repaired. Algebra refuted or restricted none of the fifteen
  opening statements, and the reviewer said `holds` fifteen times: fifteen
  agreements, no miss, no false alarm. As a filter of errors the review was not
  exercised, for the third stage in a row.

**What the stage does not show.** No run asked one agent, alone, for a second
pass with a fourth place. So the eleven cannot be credited to the discussion
as against a second pass. The claim that stands is narrower: three runs a
session, checked by algebra, gave nineteen verified statements new to the
repository, eleven of them past what the first run had claimed. Whether a
discussion is needed to get them is not shown.

**(c) is the owner's.** Section 3 is written for that reading.

## 3. The statements, by session

One paragraph a session, in the order of section 9 of chapter 9. Each claim
is in `stage2/reports/s<n>_final.md` with the test that verified it.

**S1. Airlines are not alike.** Putting the two indices in the place of `1/n`
and `1/m` keeps the route term exact for the average passenger and makes the
airport term understate delay as soon as carriers are unequal (F1). On a route
the line between carriers later and earlier than the average passenger is the
index, not the equal share (F2). With the same shares at the airport and on
the route, more inequality raises the average passenger's delay for any number
of carriers, while fewer carriers can raise or lower it (F3). With two
carriers, inequality that drives the weaker one out brings no relief from
congestion: traffic is unchanged at the point of exit, `g = M/3`, and grows
after it (F4).

**S2. The value of a passenger is not fixed.** With the value of a retained
passenger equal to the route's margin, one more carrier lowers delay if and
only if the margin keeps more than `1 - H_r**2` of its level (F1). For the
margin, prices with substitution `g` are quantities with `g/(1 - g)` (F2).
Under quantities effort peaks at the first whole number of carriers at or
above `(1 + sqrt(1 + 8/g))/2` (F3); at `g = 1` this is the repository's
`V-erosion`. A route with `m` carriers still has less delay than a duopoly
while `g < 2/(m - 1)` (F4).

**S3. A route has two airports.** On a small route the larger concentration
governs delay at the margin only if its airport's delay weight and market
value offset the diminishing effect of concentration (F1). When the route
weighs on its airports, the more concentrated endpoint switches once as the
route carriers' share at the busier airport rises, and the relation between
delay and the larger concentration changes sign at that point (F2). More
other flights at one endpoint lower both concentrations and, when delay and
congestion cost are proportional across airports, raise delay (F4). F3 is a
corollary of `S5-short` and does not count as new. F1 is one line of algebra
from the session's primitive.

**S4. Effort is not observed and schedules are chosen.** A buffer in the
published time separates the delay the statistics record from the time
passengers lose. When early arrivals count, route concentration moves measured
delay `1 + k/kappa` times as much as time lost, and airport concentration
leaves the buffer alone (F1). With no credit beyond on time, the airport effect
can show only in the published time (F2) and the route effect only above a
cutoff in route concentration, which needs `lam < k*D` (F3). With random delay
the zeros and the cutoff go and no sign changes; the factor is multiplied by
the probability that a flight is recorded late (F4). F4 rests on a primitive
the brief does not have and on an added assumption wider than the one the form
allows; the criterion table gives the counts without it.

**S5. There is time.** In the game repeated forever, patience of one half
gives every route the monopoly effort whatever the number of carriers, and the
route effect is `1 - 2*rho` of its one-period size below that (F1). At the
airport, patience steepens the effect of concentration with six carriers or
more, weakens it with two or three, and does first one and then the other
with four or five (F2). Entry adds traffic and effort, patience removes the
second, so in every market there is a patience below one half from which entry
raises delay (F4). If carriers pool the two agreements, traffic is lower and
effort is not, so delay is lower than under separate agreements (F3); the
weight of the route in a carrier's profit is a quantity the brief does not
name.

**What no session did.** None signed H3. Sessions 1, 2, 4 and 5 each list the
entry of a low-cost carrier among what stayed open, for a different reason in
each: it moves number, inequality and mean value at once (S1), it needs a cost
of its own (S2), it lowers both concentrations with opposite effects (S4), and
it may not be symmetric or join an agreement (S5). The game of chapter 9
leaves that sign free, and these discussions do not close it.

## 4. Reading against the corpus

The protocol asks that each new statement be read against `refs/corpus.md` at
the level of title and abstract. The public record (OpenAlex, read on
2026-12-22 by `refs/fetch_abstracts_stage2.py`) holds an abstract for 13 of
the 25 domain references of the five sessions. The other 12 were read by title
only. No full text was read. This is the orchestrator's reading and not a
claim that a statement is new to the literature.

| Session | Read in abstract | Read by title only | What the reading finds |
|---|---|---|---|
| S1 | Salant, Switzer and Reynolds (1983); Brueckner (2002); Brueckner and Van Dender (2008) | Lin (2019); Zhang and Zhang (2006) | The three abstracts state internalisation under Cournot and with a leader and a fringe, and losses from merger. None states a gap between the index and `1/n`. Lin (2019) is, by its title, about asymmetric carriers at a congested airport: the statements of S1 cannot be called new against it without its text. |
| S2 | Singh and Vives (1984) | Suzuki (2000); Mazzeo (2003); Greenfield (2014); Gil and Kim (2021) | The abstract announces the duality of prices and quantities in a differentiated duopoly. S2 F2 reads as that duality applied to the retention term with `m` carriers; whether the paper has the replacement `g/(1 - g)` was not checked. The other four are empirical by title. |
| S3 | Mayer and Sinai (2003); Calzada and Fageda (2023) | Brueckner (2005); Flores-Fillol (2010); Fageda et al. (2016) | Both abstracts are empirical: hubbing against congestion externalities, and dominance at the destination airport. Neither states a rule for two endpoints. Brueckner (2005) is the nearest theory by title and was not read in its journal text. |
| S4 | Brueckner et al. (2021, theory and empirics); Brueckner et al. (2021, discrete model) | Forbes et al. (2018); Eufrásio, Eller and Oliveira (2021); Czerny (2010) | The two abstracts are theory of the choice of buffers under random shocks, with closed forms in the second. S4 F4 is in that territory and is not read as new to it. The abstracts do not mention concentration, which is what the session adds. |
| S5 | Evans et al. (1994); Prince et al. (2009); Ciliberto et al. (2014); Goolsbee and Syverson (2008); Prince and Simon (2015) | none | The abstracts are empirical: multimarket contact with higher fares and more delay, and worse on-time performance of incumbents on entry and under its threat. S5 F1 has the direction of the second; S5 F4 gives entry that raises delay by another route than the two the 2015 abstract conjectures. S5 F3 has the opposite sign for a different object, pooled against separate agreements, and is not comparable to those estimates as it stands. |

## 5. The audit of wording

Four runs read the 74 statements. Between them they returned 32 findings: 20
distinct ones, on 19 checks. Sympy reproduces all 20 at the auditor's point,
with the modules' own functions (`stage2/audit_check.py`, report in
`stage2/reports/audit.md`). Seventeen count by the rule of the protocol, on 16
checks.

**The condition is written nowhere in the repository (5 checks).**

| Check | What fails at the point | Words that close it |
|---|---|---|
| `X1-pinned` | For `z` above `M/(m + 1)` the fringe would fly a negative number | while the fringe flies: `z < M/(m + 1)` |
| `X1-unequal` | With three carriers worth 1.2, 1.0 and 0.8 the weakest would fly a negative number; with it out, traffic is 0.9 against 0.875 | while every dominant carrier still flies |
| `X1-merger` | For a saving above `(1 - r) M` the outsider and the fringe would fly negative numbers | while the other carriers and the fringe still fly; the direction the sentence states survives at the point |
| `X2-direction` | The stated bound is the one for quantities, and it is below `v^2/2` when `psi > g/2` | in quantities, with `k > v^2/2` as well; in prices the bound is `k > 2 v^2 (2 - g^2 - g psi)^2/((4 - g^2)^2 (1 - g^2))` |
| `X-reference-station` | With `B = 1, k = 1, v = 2` effort is -1 with one carrier and 2 with four, and the point is not a maximum | when `2 B k > v^2` |

**The condition is written elsewhere in the repository, not in the sentence
(11 checks).** Three statements of the entry game give thresholds that hold
with `psi = 0` and do not say so (`X2-entry-prices`, `X2-order`,
`X2-equal-threat`); the neighbouring statements and the docstrings do. Two
rest on the bound of `X2-direction` without naming it (`X2-entry`,
`X2-equal-rival`). Five statements on the single toll hold with fares given,
which the page and the docstring say and the sentences do not
(`X3-two-thirds`, `X3-two-thirds-base`, `X3-together`, `X3-order-of-moves`,
`X3-two-tolls`). One statement of the first module gives the effort part of a
change and calls it the change in route delay, while the airport part is the
subject of the statement before it (`H3b-free-sign`).

**Three findings do not count.** `X1-stronger` and `X3-history` are computed
as the auditors say, at points outside assumptions the module declares (equal
carriers at the start; slots that bind). `X3-sloping-demand` is a negative
charge that the sentence calls a toll: the formula holds and the first module
names that case a subsidy. The auditors read the briefs of stages 0 and 0b,
which do not carry the modules' lists of assumptions; the two findings outside
those lists follow from that.

**The known positive.** Both auditors of the extensions returned `X1-pinned`.

**Not audited.** `X-deterrence` (both auditors of the first module),
`S23-parallel` (Sonnet), `X1-lambda` and `X3-curved-cost` (both auditors of
the extensions): their primitives are not in the input.

All 74 checks still pass in the repository. A check proves its statement under
the conditions its code imposes; the audit is about the sentence that reports
it.

## 6. Departures from the protocol

1. The verifier's code (`stage2/verifier.py`, `verify_s1.py` to `verify_s5.py`,
   `audit_check.py`) and `make_results_2.py` were written after the freeze.
   The protocol fixed the labels and the rules, not the code.
2. The reviews of sessions 3 and 5 were launched in a later message than those
   of sessions 1, 2 and 4, from inputs built the same way.
3. Two tests of the verifier returned `refuted` and were corrected after that
   outcome was seen. S2 F3: the test tried prices at `g = 1`, outside the range
   the statement declares, where the price margin is zero. S4 F4: one of six
   hand-picked numeric points was not interior; the points are now drawn at
   random and kept only if interior. Both changes narrow the test to what the
   statement states. Both statements are `verified` after them.
4. Two fields were added to the verifier's record after the freeze:
   `beyond_opening`, with the rule of section 2 above, and `note`.
5. The audit rule says "inside what the module declares". It was read as the
   domains of the symbols, the module's list of assumptions and the conditions
   the statement itself states. A condition written only in another statement,
   a docstring or a page does not make a finding fall, and is recorded beside
   it. The split of section 5 follows from that reading.
6. Sonnet's finding on `X2-entry-prices` is tested as the finding on prices in
   `X2-direction`, at the same point.
7. Twelve of the 25 domain references were read by title only, because the
   public record has no abstract for them.

## 7. What this stage cannot show

The seven limits of section 7 of the protocol stand. Four are added by the
result.

- Criterion (b) compared sheets of different length and could hardly fail.
- No arm isolates the discussion from a second pass by one agent.
- The orchestrator wrote the tests and also judged novelty against the
  repository and what goes beyond the opening sheet.
- A ceiling again: no opening statement was wrong, so nothing shows a review
  catching an error.

## 8. What follows

Nothing in this folder is pushed. Two things came out of the stage, and both
are now in the repository.

**A correction of wording, merged into the repository.** The owner approved
the pull request. It went up as pull request 64 of
`wbendinelli/airline-delays` and was merged into `main` on 2026-12-22 as commit
`e8a13b3`, with the eight checks of the repository's CI passing. It
states the missing condition in each of the 16 checks of section 5 and changes
no result. Where a sentence gains a bound, the check now proves the bound
(`X1-pinned`, `X1-merger`, `X2-direction`, `X-reference-station`). The pages
and the generated reports follow. `stage2/audit_after_fix.py` reads the
corrected sentences and confirms, for each of the 17 findings that count, that
the words are in the sentence and that the auditor's point is now outside what
the sentence states (`stage2/audit_after_fix.json`). The 74 checks pass, and so
do the repository's tests and lint.

The correction goes beyond the rule in three places, declared here:

- `X1-stronger` and `X3-history` did not count and are worded more plainly.
- Assumptions `X1.3` and `X2.4` are new, and `X3.1` says that fares are given.
- `X2.4` records that under a threat the module derives the sign of the
  marginal value of effort and no bound for the direction of effort. That is
  an observation of the orchestrator made while correcting, not a finding of
  the audit, and it is not tested here.

**An appendix to the study, merged into the repository.** The owner asked for
the statements of S1, S4 and S5 to be ported to a module of checks and for the
appendix to be opened. It went up as pull request 65 of
`wbendinelli/airline-delays` and was merged into `main` on 2026-12-22 as commit
`225cd4d`, with the eight checks of the repository's CI passing. What is there:

- `src/airline_delays/theory/discussions.py`, 12 checks, each with a control.
  They carry S1 F1 to F4, S4 F1 to F4 and S5 F1, F2 and F4. S5 F3 is left out.
- `docs/study/appendix-g-three-discussions.md`, Appendix G, marked as an
  extension.
- `docs/notes/discussions-2026-12-22.md`, the record: this protocol, the 45
  statements with their labels, the departures, which statement became which
  check, and the texts given to the models.
- ADR-0029 in `DECISIONS.md`: a statement first written by a model enters only
  as an extension and only with a check and a control.

Three things differ from this folder, declared here:

- A check is not a copy of a session's test. Where a test of this folder
  relied on numeric points, the check proves the statement in symbols, narrows
  it to what is proved, or leaves it out.
- `APPENDIX-G-draft.md` had one section for each of the five items. The
  appendix in the repository has three. S2 and S3 are named there as discussed
  and not carried.
- This protocol says Brueckner (2005) was read in abstract. The public record
  read for section 4 holds no abstract of it. The note in the repository says
  so and counts it as read by title.

The sheets, the tests and the scripts of this folder are not in the
repository.

## 9. Replication

    # the statements, per session (opening, review and final sheets)
    cd stage2 && uv run --offline --project <repository> python verify_s1.py   # to verify_s5.py
    # the audit of wording
    cd stage2 && uv run --offline --project <repository> python audit_check.py
    # the abstracts of the domain references
    python3 -I refs/fetch_abstracts_stage2.py
    # the audit again, against the corrected sentences (main from commit e8a13b3 on)
    cd stage2 && uv run --offline --project <repository> python audit_after_fix.py
    # the tables of this file
    python3 -I make_results_2.py
