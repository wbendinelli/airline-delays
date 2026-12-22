# Implications: read concentration twice

This page goes beyond the article. Bendinelli, Bettini & Oliveira (2016,
*Transportation Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001)
estimate how market structure relates to flight delays; they do not evaluate a
merger, a slot rule or a toll. What follows is an **[Extension]**: what a
regulator, an airport operator and an airline strategist could argue from those
estimates. Each step from finding to policy is an implication to be defended,
not a result.

## The idea

Concentration works in opposite directions at the airport and on the route.
A merger, a slot rule or a toll must therefore be read at both levels,
separately.

**At the airport, more concentration goes with less delay.** Once concentration
is instrumented, the odds that a full-service carrier arrives late are lower
where the more concentrated endpoint city of the route is more concentrated:
-1.5144 (0.527), significant at 1% (article, Table 3, column 2). The article
reads this as evidence of internalisation: an airline that owns much of the
traffic suffers much of the queue it causes.

**On the route, more concentration goes with more delay:** +0.8192 (0.410),
significant at 5% (article, Table 3, column 2). The article reads it as
competition disciplining quality.

**How large.** Read in percentage points of late flights, a typical rise in
concentration within a route, one standard deviation, goes with about 1.8 points
more on the route and about 1.6 fewer at the city, on a mean of 23.8% late.
These are the published coefficients as Exhibit 2 of
[chapter 7](../study/07-results-and-replication.md) reads them, itself an
**[Extension]**; the numbers are in `reports/exhibits/magnitudes.json`.

**A low-cost carrier in an endpoint city is a weaker third finding.** The article
reports some evidence that it lowers the odds of delay, and none that it
shortens the delays. No recommendation here rests on it.

## The decision matrix

The rows ask who holds the airport; the columns ask who competes on the route.
Every cell is an **implication to be defended, not an estimated result**. The
article estimates two slopes. It estimates no threshold between "dominated" and
"shared", and no interaction between the levels.

| | Concentrated route | Contested route |
|---|---|---|
| **Dominated airport** | *Implication:* the signs pull apart, less delay from the airport and more from the route. *Instrument:* a remedy on the route, such as access for a rival. A full toll risks charging the dominant airline for delay it already bears. | *Implication:* both signs point to less delay. *Instrument:* the weakest case for intervention. If a toll is used, it is lower for the larger airline. |
| **Shared airport** | *Implication:* both signs point to more delay. *Instrument:* the strongest case for acting twice, with a toll or allocated slots at the airport and a remedy on the route. | *Implication:* the signs pull apart, more delay from the airport and less from the route. *Instrument:* a toll or slots. A merger remedy on the route has little to correct. |

Three results in the literature discipline the matrix.

**The toll follows the share, unless rivals refill the gap.** In Brueckner
(2002) an airline should pay only for the congestion it does not already bear,
so the toll falls as its share rises. In Brueckner and Van Dender (2008) a
leader facing a competitive fringe internalises nothing, because the fringe
takes up every flight it cuts, and the full toll returns. Daniel and Harback
(2008) reject internalisation at large United States hubs. Before exempting a
dominant airline, ask whether rivals could fill the hours it vacates.

**A slot can do the work of a toll, but someone must receive it.** Brueckner
(2009) shows that a slot auction can reproduce the toll. Slots handed to
incumbents by historical right settle the quantity and leave entry unsettled,
which is a route problem created at the airport.

**The route channel belongs to another literature.** Mazzeo (2003) and Greenfield
(2014) link competition to punctuality. A congestion toll does not restore a
lost competitor, and a merger remedy does not price a queue.

The tension is sharpest when the remedy is slot divestiture. It may discipline
the route and dilute the airport share that made the dominant airline careful.
The net effect is an empirical question, and the signs alone do not answer it.

## Three mergers, read twice

Brazil's competition authority, CADE, decided all three cases. The accounts read
here give slot shares and national shares, and no measure of concentration on
any route. The row of the matrix can be argued from them; the column cannot.

| Case | Decision | Remedy | Place in the matrix |
|---|---|---|---|
| Gol and Varig | Approved 2008-06-25, by four votes to one | No return of slots at Congonhas; a clause barring competition in cargo had to be changed | A shared airport moving towards dominance: the rapporteur weighed a possible holding of almost half the slots against the rivalry of TAM and smaller airlines |
| Gol and Webjet | Approved 2012-10-10, with a performance commitment | Use each slot at Santos Dumont at 85% or more, checked quarterly; unjustified failure returns a pair of slots | Shared airport: Gol 36% of the slots after the merger, TAM 24% |
| Azul and Trip | Approved 2013-03-06, with a performance commitment | End Trip's codeshare with TAM, in stages, by the end of 2014; the same 85% rule at Santos Dumont | Shared airport for the slot rule; the codeshare remedy moves routes towards "contested" |

**Gol and Varig.** The debate was about slots at one airport: would the merged
holding harm competition there? The article's framework would have split it. Does
a larger single holder at Congonhas schedule more carefully? On which routes from
Congonhas does the merger remove a competitor? A yes to the first does not
excuse the second.

**Gol and Webjet.** The remedy targets idle capacity, because CADE found no room
at Santos Dumont for another entrant of Webjet's size. The framework would have
asked what a minimum-use rule does to delay. It stops an airline from hoarding
slots, a behaviour for which Miranda and Oliveira (2018) find some evidence in
Brazil after a merger. It also penalises an airline that would fly less to
relieve its own queue. The rule protects use; it does not measure congestion.

**Azul and Trip.** This is the only one of the three with a remedy aimed at the
route. CADE judged the merger pro-competitive, on the condition that Trip stop
selling jointly with a leader it did not effectively compete with. The framework
would have asked for that test route by route: where Trip and TAM operated
together, did the end of the agreement add a competitor, and did punctuality
respond?

## What each reader can do with it

- **The regulator** should ask for two concentration figures in every merger
  file, one per endpoint city and one per route, and state which one the remedy
  is meant to change.
- **The airport operator** should not read a dominant airline as a congestion
  problem by default. The harder case is an airport shared by a few large
  airlines, each bearing only part of the queue.
- **The airline strategist** has a punctuality argument for dominance at
  the airport, and the opposite sign to answer for on the route.

## What this page cannot claim

- **The signs are firmer than their significance.** Under the seven inference
  choices of [Appendix E](../study/appendix-e-other-inference-choices.md), an
  **[Extension]**, neither sign changes. With standard errors clustered by
  route, the route coefficient is 0.815 (0.560), no longer distinguishable from
  zero, and the city coefficient is -1.452 (0.787), significant at 10%. The
  matrix rests on two directions, not on two precise slopes.
- **Nothing here is estimated on merger data.** The article's panel covers
  2002-2013. The last two decisions fall in its final fifteen months.
- **The delays are not the merging airlines'.** The article measures the
  full-service carriers: TAM, Varig, Transbrasil and Vasp. The buyer in all three
  cases is a low-cost carrier, Gol or Azul. The estimates speak to the punctuality
  of its full-service rivals.
- **Low-cost dominance may differ.** Calzada and Fageda (2023) find fewer delays
  for network airlines with a large presence at Spanish airports, and a higher
  likelihood of delay for low-cost airlines with a dominant one.
- **Internalisation is not universal.** Chen and Lin (2021) do not observe it at
  East Asian airports.
- **The airport level is a city.** The article's variable is the larger of the two
  endpoint-city indices, and São Paulo is one city. It cannot isolate Congonhas.
- **Welfare is out of reach.** The repository has no fares and no slot
  allocations. Its slot table has two rows and its capacity table one.

A single concentration figure hides the choice. Two figures force it.

## Where to check

- The two signs and the low-cost caution:
  [chapter 7](../study/07-results-and-replication.md), section 1; the published
  cells are in `src/airline_delays/estimation/published.json`.
- The same estimates under other inference choices:
  [Appendix E](../study/appendix-e-other-inference-choices.md);
  `reports/replication/robustness.json`, block `inference`.
- The game that holds the two channels in one model:
  [chapter 9](../study/09-one-game-for-two-literatures.md), a formalisation
  written after the estimates. The toll inside that game:
  [`efficient-concentration-and-the-toll.md`](efficient-concentration-and-the-toll.md),
  an **[Extension]**.
- The toll and slot literature: [chapter 1](../study/01-the-economics-of-congestion.md),
  sections 2, 3 and 6. The later works: [chapter 8](../study/08-reception.md),
  section 3, read from their abstracts. Full references:
  [bibliography](../study/bibliography.md).
- Dates and decisions: `data/external/events.csv`. The votes, slot shares, terms
  of the remedies and views of the rapporteurs come from the sources that file
  cites, read on 2026-12-22:
  - Gol and Varig: Consultor Jurídico, 2008-06-25,
    <https://www.conjur.com.br/2008-jun-25/cade_aprova_compra_varig_gol_restricao/>.
    This is press coverage; the decision itself was not read.
  - Gol and Webjet: CADE,
    <https://www.gov.br/cade/pt-br/assuntos/noticias/cade-aprova-com-restricao-compra-da-webjet-pela-gol>.
  - Azul and Trip: CADE,
    <https://www.gov.br/cade/pt-br/assuntos/noticias/cade-aprova-com-restricoes-fusao-entre-azul-e-trip>.
  - The two CADE pages give the weekday, day and, for the second, the month, but
    not the year. The years are those of `data/external/events.csv`; both dates
    fall on a Wednesday, as the pages say.
- The carriers behind the delay variable:
  `src/airline_delays/definitions/carriers.py`.
- Slots and capacity: `data/external/slots.csv`, `data/external/capacity.csv`.
