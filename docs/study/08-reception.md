# Reception: what the field took up and what remains open

This chapter closes Part III. By the end of it, the reader knows what the
literature took from Bendinelli, Bettini & Oliveira (2016, *Transportation
Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001): three things, in
the order in which the previous chapters built them. The reader also knows the
work that took the article's formulation and carried it to fares, Guo, Jiang
and Wan (2018), and what it changes in the reading of low-cost entry; and knows
which questions remain open and where, in this repository, each one has its
starting point. From here on, "the article". This chapter neither measures nor
transcribes numbers: the 2018 coefficients are in chapter 3, marked as an
outside document, and the counted reception (how many works cite the article
and for which finding) is the subject of a separate project, not of this
repository.

## 1. What the field took up

The article left three things in the literature, and all three have a chapter
behind them in this study.

**The separation between route concentration and airport concentration.** The
article tests, in a single equation, market power where the airline sells
(`rthhi`) and internalisation where it congests (`maxcthhi`), with distinct
expected signs and an identification design for both (chapters 4 and
6). It is the piece that later works reuse the most, because it converts
the question of the internalisation debate that chapter 1 reviews (who
internalises, and how much) into something that can be estimated with
operational data.

**Internalisation measured in delay.** The negative and significant coefficient
of `maxcthhi` in the 2SGMM (chapter 7,
[07-results-and-replication.md](07-results-and-replication.md)) is
Proposition 1 of chapter 3 seen in the data: the dominant airline of the
airport suffers most of the congestion it causes and schedules more carefully.
It is the finding through which the article enters the internalisation debate
alongside the works that measure the same object in delay, among them Ater
(2012).

**The non-price spillover of low-cost entry.** The presence of a low-cost
carrier in an endpoint city reduces the delay of the incumbents on routes that
the entrant does not fly (`maxalccfu`). It is the title of the article and
"Pressuposição 3" (Assumption 3) of the author's undergraduate monograph (USP,
2013) turned into a regressor. Of the three, it is the finding whose mechanism
is least settled (chapter 3 shows that "internalising" has more than one
margin), and it is the one that section 3 leaves open.

The measured reception (how many works cite the article, for which of the three
findings and how faithfully) is the subject of a sister project of the author,
`citation-audit` (https://github.com/wbendinelli/citation-audit), with its own
method and numbers. They are updated there and are not printed by any artefact
of this repository; for that reason this chapter does not transcribe them.

## 2. The article that carried the formulation to prices

Guo, Jiang and Wan (2018, *Transportation Research Part A* 118, 648-661)
build explicitly on the separation of section 1 and move the test elsewhere:
from delay to the fare. Their model in the notation of this study, the
US data of 2014-2015 and the published coefficients are in
chapter 3, section 13
([03-the-congestion-game.md](03-the-congestion-game.md)); what
matters here is what they found and what they criticised. They found the
interaction between airport delay and own traffic (the own share of the
marginal damage written in passengers) positive and significant in the fare of
full-service carriers and not significant in that of low-cost carriers, and the
explanation they offer is not behavioural: low-cost carriers choose
less congested airports (Gudmundsson, Paleari and Redondi 2014). The
criticism of the article falls on the design, not on the finding: controlling
for traffic at the airport level removes, together with the residual market
effect, the part of internalisation that operates through traffic reduction via
a higher price; what is left, measured in delay, is the rescheduling of flight
times.

Read alongside the article, the result forces a rereading of "Pressuposição 3".
The article measured internalisation in delay, controlling for airport traffic;
2018 measured it in the price. Chapter 3, section 12, proposes, as a reading of
this repository, marked **[here]**, that "internalising" has at least three
margins: rescheduling flight times without changing the number of flights (Ater
2012), reducing traffic via price (Guo, Jiang and Wan 2018) and choosing the
airport (Gudmundsson, Paleari and Redondi 2014). Under this reading, "the
low-cost entrant internalises" and "low-cost carriers do not internalise via
price" cease to be contradictory: the first asserts an incentive, the second
measures a specific margin, and whoever internalises through the third margin
does not show up in a price regression. The reading is a hypothesis, not a
result: testing it requires separating the three margins in the same panel, and
that calls for fares.

## 3. What remains open

Each open question has, in
[appendix-d-extensions.md](appendix-d-extensions.md), what already exists to
build it and what is missing.

| Question | What is missing | Starting point in this repository | Appendix D |
|---|---|---|---|
| internalisation in prices, and the three margins | ANAC's fare microdata (`docs/data-availability.md`, source 4) | the keys `route` and `ym` of the reconstruction panel, ready for a join by route-month | section 5 |
| the passenger-weighted HHI, and the seven instruments, in the reconstruction panel | ANAC's statistical data (source 3) | `passenger_weighted_hhi()` with the right signature; `rthhi_flights` and `maxcthhi_flights` alongside | section 2 |
| weather measured, and not inferred from the justification code | METAR from REDEMET/DECEA (source 9) | the station × hour key already exists in the flight legs | section 4 |
| designs at the airport level, with Viracopos separated from São Paulo | an aggregation by `origin_icao` and `dest_icao`, not by node | both columns are in every flight leg of `data/staged/` | section 7 |
| short and long run of the low-cost effect | a pair of regressors that separates recent entry from consolidated presence | `is_entry`, `entry_lcc` and the dates in `data/external/groups.csv` | section 1 |
| the question of the 2013 monograph, at its own grain | the dummy for Azul at the airport itself, seats, monthly weather, connections | the fact table at the airline × route × month grain, `arr_delayed_gt30`, `rthhi_flights` | section 9 |

None of these extensions was implemented in this Part III; describing the path
is not walking it. The step with the widest reach is source 3: with it the
specification of chapter 6
([06-specification-and-identification.md](06-specification-and-identification.md))
can be run on both panels, and the comparison between them stops being a
comparison of definitions and becomes a comparison of estimates.

## Scope and next steps

This chapter describes the reception of the article, not that of this
repository, which is new. It does not count citations and does not re-estimate
anything; what it states about the field is what the previous chapters allow to
be stated about what the article left, and what it states about 2018 is what is
published, marked as an outside document. The next step is Appendix D, in the
order of the table in section 3, and, before it, Appendix B
([appendix-b-how-to-reproduce.md](appendix-b-how-to-reproduce.md)), which says
from which artefact and from which command each number of the study comes.

## Where to check

- No number in this chapter. The coefficients of Guo, Jiang and Wan (2018)
  are in chapter 3, section 13, transcribed from Table 4 of that article and
  marked as an outside document.
- `reports/theory/model.json`, `extension_lcc`: the low-cost extension of
  chapter 3 from which the reading by margins starts.
- `src/airline_delays/estimation/published.json` and `reports/summary.json`
  (`published`, `estimation`): the article's coefficients and their
  replication, which section 1 summarises.
- `docs/data-availability.md`, sources 3, 4 and 9: the sources that each open
  question requires.

Full references in [bibliography.md](bibliography.md).
