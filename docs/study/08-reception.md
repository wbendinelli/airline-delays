# Reception: what the field took up and what remains open

This chapter closes Part III. By the end of it, the reader knows what the
literature took from Bendinelli, Bettini & Oliveira (2016, *Transportation
Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001): three things, in
the order in which the previous chapters built them. The reader also knows the
work that took the article's formulation and carried it to fares, Guo, Jiang
and Wan (2018), and what it changes in the reading of low-cost entry; knows
what later work found for and against each finding; and knows which questions
remain open and where, in this repository, each one has its starting point.
From here on, "the article". This chapter neither measures nor transcribes
numbers: the 2018 coefficients are in chapter 3, marked as an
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
6). It is the piece that Guo, Jiang and Wan (2018) build on explicitly
(section 2), because it converts
the question of the internalisation debate that chapter 1 reviews (who
internalises, and how much) into something that can be estimated with
operational data. Later work describes it in the same terms. Calzada and
Fageda (2023) present the article as a single econometric model that tests
both the internalisation effect and the competition-quality effect, and their
own equation carries the route index next to the airline's share at each
airport. Roucolle, Seregina and Urdanoz (2020) name two branches of the
literature, delay as an externality and delay as a sign of quality, say that
Rupp (2009) and the article combine them, and follow the article in
controlling for concentration at the airport and at the market level. Chen and
Lin (2021), who cite the article, assign internalisation to the airport and
competition in quality to the route, and put a concentration index of each in
one equation.

**Internalisation measured in delay.** The negative and significant coefficient
of `maxcthhi` in the 2SGMM (chapter 7,
[07-results-and-replication.md](07-results-and-replication.md)) has
the sign that H1 states and that Proposition 1 of chapter 3 predicts, without
measuring the proposition: the dominant airline of the
airport suffers most of the congestion it causes and schedules more carefully.
It is the finding through which the article enters the internalisation debate
alongside the works that measure the same object in delay, among them Ater
(2012).

**The non-price spillover of low-cost entry.** The presence of a low-cost
carrier in an endpoint city lowers the odds that the incumbents are late on
routes that the entrant does not fly (`maxalccfu`); the article calls it some
evidence, for the odds of a delay and not for its length (chapter 7,
[07-results-and-replication.md](07-results-and-replication.md)). It is the
title of the article and
"Pressuposição 3" (Assumption 3) of the author's undergraduate monograph (USP,
2013) turned into a regressor. Of the three, it is the finding whose mechanism
is least settled (chapter 3 shows that "internalising" has more than one
margin), and it is the one that section 4 leaves open.

The measured reception (how many works cite the article, for which of the three
findings and how faithfully) is the subject of a sister project of the author,
`citation-audit` (https://github.com/wbendinelli/citation-audit), with its own
method and numbers. They are updated there and are not printed by any artefact
of this repository; for that reason this chapter does not transcribe them.

## 2. The article that carried the formulation to prices

Guo, Jiang and Wan (2018, *Transportation Research Part A* 118, 648-661)
build explicitly on the separation of section 1 and move the test elsewhere:
from delay to the fare. Their introduction credits the article with
reconciling the two strands of the literature, by separating concentration at
the market level from concentration at the airport level, and their fare
equation follows it in keeping airport delay apart from market delay. Their
model in the notation of this study, the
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

**[here]** The two texts describe that control differently, and this study
records both. In the article, the two traffic variables count the daily
flights of the city pair that operate in congested and in uncongested hours,
an hour being congested when its operations, arrivals plus departures, exceed
the declared capacity (article, Section 3.3). Guo, Jiang and Wan describe them
as traffic at the airport level. The reservation is about what a delay
regression can show of internalisation. It is not about testing the two levels
in one equation, which their own model keeps.

Read alongside the article, the result forces a rereading of "Pressuposição 3".
The article measured internalisation in delay, with those traffic controls;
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

## 3. What later work found, for and against

The works below bear on the three findings of section 1. All of them cite the
article except Goolsbee and Syverson (2008), which is earlier, and Bubalo and
Gaggero (2021), who do not cite it. None is re-estimated here, and no
coefficient is transcribed. The text was read on 2026-12-26 for Bubalo and
Gaggero (2021), Calzada and Fageda (2023), Chen and Lin (2021), Gil and Kim
(2021), Guo, Jiang and Wan (2018) and Roucolle, Seregina and Urdanoz (2020).
What the other three found is taken from the abstract, read on 2026-12-22. They
are outside documents.

**Internalisation at the airport.** Four later works test it. Miranda and
Oliveira (2018) return to the Brazilian domestic market with airport slots:
they find evidence that dominant carriers internalise congestion and that the
internalisation intensifies as the concentration of slots rises, together with
some evidence of schedule padding and of slot hoarding after a merger. Calzada
and Fageda (2023), with daily flights at six Spanish airports in 2017-2018,
find fewer delays for network airlines with a large presence at the
destination airport, in line with internalisation, and a higher likelihood of
delay for low-cost airlines with a dominant presence there, which, they
suggest, could come from the route configuration of those airlines and from
their few connecting passengers. Two works report a different result. For East
Asian airports in the second half of 2017, Chen and Lin (2021) find more delay
where the airport is more concentrated, which contradicts the internalisation
hypothesis; they suggest that it could be due to the low concentration of those
airports beside those of the United States. For the main United States carriers
between 2008 and 2017, Roucolle, Seregina and Urdanoz (2020) find longer excess
travel time where the airline has a larger share of the airport, and read it as
no internalisation.

**Competition on the route and the threat of entry.** Gil and Kim (2021) use,
in the United States, mergers between airlines that were each present at a
different endpoint of a route as a source of entry threat. Incumbents that do
not merge lower their cancellation rates and their departure delays both when
the merger is announced and when the merged airline enters, lower their
arrival delays only on entry, and keep their prices. Goolsbee and Syverson
(2008), which the article does not cite, is the price counterpart: incumbents
cut fares when Southwest comes to operate at both endpoints of a route without
flying it, and the response stays on the threatened route. Roucolle, Seregina
and Urdanoz (2020) qualify the route channel: for the main United States
carriers between 2008 and 2017, competition at the city-pair level has a
nonlinear effect on excess travel time, and the result holds for observed
delays. In Chen and Lin (2021) the sign of the article on the route, more delay
with more concentration, appears at airports outside China or on international
routes, and not in the full sample.

**The two levels in one equation.** The works above were chosen because they
bear on the findings of the article. The joint design raises a wider question:
whether later work on market structure and delay, citing the article or not,
treats the two levels together. Of 21 journal articles published from 2017 on,
the model of 19 could be read. Ten carry a variable at each level, five the
route alone, two the airport alone, and two neither. When a hub does not count
as an airport variable, and only a share or a concentration does, six of the 19
carry both. Two of the ten keep one idea for each level, as the article does:
Roucolle, Seregina and Urdanoz (2020) and Chen and Lin (2021). Bubalo and
Gaggero (2021), who do not cite the article, find its two signs for
hub-and-spoke carriers in Europe: more delay with the carrier's share of the
route, less with its share of the airport of origin. The rule, the table work
by work and the limits are in
[later-works-2026-12-26.md](../notes/later-works-2026-12-26.md).

**[here]** The airport did not leave the models after the article. It is in 12
of the 19, in ten of them beside the route, and the route is in 15. What differs
is how often a level goes alone: the route in five works, the airport in two. The
five works on the route share a design. Each compares the same route, or the same
airline on the same route, across time, so what does not change at an airport is
already absorbed. Three start from an event that is seen route by route: a
merger, the entry of a low-cost rival, the opening of high-speed rail. Four argue
competition in quality and nothing else. That question can be put without the
airport. A question about internalisation is harder to put without the route,
because an airline that is large at an airport is also a stronger seller there.
This is a reading of a few works, and not a test. The works before the article
are those it reviews, and the later ones come from a search, so the numbers
before and after are not a trend.

**What a delay measures.** Eufrásio, Eller and Oliveira (2021) study the
schedule itself: airlines may manage their on-time performance by lengthening
planned flight times, and in Brazil a disclosure rule of 2012 may have induced
that padding, while slot regulation may prevent it. It is the limit that the
article states about its own regressand (chapter 4, section 6), examined on
the same market.

**[here]** Read side by side, the later works leave the three findings in
different states. Internalisation at the airport is corroborated in the
country of the article and, for network airlines, in Spain; it is not found in
East Asia, nor, in excess travel time, among the main United States carriers,
and low-cost airlines with a dominant presence are more likely to be late, not
less. A response of incumbents to a threat that arrives through
the endpoints of a route is found twice in the United States, with two
identifications: in fares (Goolsbee and Syverson) and in quality at unchanged
prices (Gil and Kim). It is the kind of response that the spillover of
section 1 supposes. And delay against the schedule, the measure of the
article, is one that the airline may partly manage. None of these works
re-estimates the article's equation: the comparison is of findings, not of
coefficients.

**[here]** What these works disagree about is internalisation at the airport,
and that debate was already divided before the article (chapter 4, section
1.1). The joint design is another matter. In what was read of them, none of
the works of this chapter argues against testing the two levels in one
equation, and four of those that cite the article use the design or credit it:
Guo, Jiang and Wan (2018), Roucolle, Seregina and Urdanoz (2020), Chen and Lin
(2021) and Calzada and Fageda (2023). The one reservation is that of section 2.
The article joined the two lines in its own equation. In the field, the joint
equation is now one way of working among others. This is a statement about what
was read, and not about everything that cites the article; the sister project
of section 1 is where the stance of each citing work is recorded.

## 4. What remains open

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
anything; what it states about the field is what the previous chapters allow
to be stated about what the article left, and what it states about 2018 is
what is published, marked as an outside document. What it states about the
later works of section 3 is what the pages named in "Where to check" state and,
for those not read in the text, what their abstracts state. The next step
is Appendix D, in the order of the table in section 4, and, before it,
Appendix B ([appendix-b-how-to-reproduce.md](appendix-b-how-to-reproduce.md)),
which says from which artefact and from which command each number of the study
comes.

## Where to check

- The only counts in this chapter are those of the later works and their
  levels, in section 3: `reports/later_works.json`, written by
  `scripts/count_later_works.py` from the tables of
  `docs/notes/later-works-2026-12-26.md`. The coefficients of Guo, Jiang and Wan
  (2018) are in chapter 3, section 13, transcribed from Table 4 of that article
  and marked as an outside document.
- Sections 1 and 2, what later work says of the design, read on 2026-12-26.
  Calzada and Fageda (2023), published version: Section 2, page 3 of the file,
  for the single model; footnote 14, page 10, for the endogeneity of market
  structure; Table 4, page 11, for their equation. Guo, Jiang and Wan (2018),
  accepted manuscript: the Introduction, page 4 of the file, for the credit,
  pages 4 and 5 for the reservation, and page 6 for what they take from the
  article; the text before Model (6), page 11, for what they follow. Roucolle,
  Seregina and Urdanoz (2020), published version: page 140 for the two branches
  and for what they follow. Chen and Lin (2021), published version: page 1 for
  the two levels, and Table 3, page 6, for the equation. The open copies are
  named in the bibliography.
- Section 2, the article's traffic controls: the article, Section 3.3, the
  definitions under equation (1).
- Section 3, in the published versions. Chen and Lin (2021): Table 3, page 6,
  and page 8. Roucolle, Seregina and Urdanoz (2020): Table 2, page 144, and page
  147. Gil and Kim (2021): Table 5, page 12. Bubalo and Gaggero (2021): Table 3,
  column 2, page 9, and page 10.
- Section 3, the other works: the abstract, by the DOI in the bibliography, read
  on 2026-12-22. That each later work cites the article is read on the same
  date in the `referenced_works` of its OpenAlex record and in the reference
  list of its Crossref record.
- `reports/theory/model.json`, `extension_lcc`: the low-cost extension of
  chapter 3 from which the reading by margins starts.
- `src/airline_delays/estimation/published.json` and `reports/summary.json`
  (`published`, `estimation`): the article's coefficients and their
  replication, which section 1 summarises.
- `docs/data-availability.md`, sources 3, 4 and 9: the sources that each open
  question requires.

Full references in [bibliography.md](bibliography.md).
