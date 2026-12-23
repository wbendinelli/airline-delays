# The data: from the flight record to the route x month panel

This chapter follows the path of the data: from the record of a flight leg in
the public files of ANAC (Brazil's civil aviation agency) to the route x month
panel on which Bendinelli, Bettini & Oliveira (2016, *Transportation Research
Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001) estimated Tables 2-7. On
finishing it, the reader knows what a flight leg carries and what the two
layouts of the files change; how the repository reads the empty actual time of
the old files; what the universe of flights is, which the 27 nodes are, and how
a delay is measured and truncated; how airlines become groups and sets; how the
fact table and the reconstruction panel are built; what the article's
estimation panel is, column by column; what the reconstruction panel does not
carry, and why; and what links the two panels. From here on, "the article".
Every definition in this chapter is a decision recorded in `DECISIONS.md`;
every number is printed by a script, with its key in "Where to check".

## 1. The flight record

The VRA ("Voo Regular Ativo", active scheduled flight) is ANAC's operational
record. It joins the approved schedule (HOTRAN) and the "Boletins de Alteração
de Voo" (flight alteration bulletins) that the airlines file under IAC 1504,
the regulation that defines the delay and cancellation codes. One row is one
flight leg: the airline (ICAO code), the flight number, the DI authorisation
code, the line type, the origin and the destination aerodrome, the scheduled
departure and arrival, the actual departure and arrival, the status of the
flight and a justification code when there was an alteration. The repository
downloads the 168 monthly files from 2000 to 2013, 2.17 GB, in about 17 minutes
and records the sha256 of each one. The raw files enter neither git nor the
Zenodo deposit: any reader can refetch them with `just fetch`, and the hashes
prove that they are the same
([appendix-c-rights-and-licences.md](appendix-c-rights-and-licences.md)).

The files do not have one layout, they have two. Up to 2009 each line carries
12 comma-separated fields; from 2010 onwards, 20 semicolon-separated fields, in
another order and with the destination airport between the departure times and
the arrival times. The justification code also changes in nature: a two-letter
code up to 2009, a written-out description afterwards, which staging remaps to
the 49 codes of annex 2 of IAC 1504. The table summarises what
`airline-delays layouts` measures in the first file of each year.

| Years | Layout | Fields | Separator | Encoding | Justification |
|---|---|---|---|---|---|
| 2000-2009 | `legacy_12col` | 12 | comma | latin-1 | two-letter code |
| 2010-2013 | `wide_20col` | 20 | semicolon | UTF-8 | free text, remapped to the code |

Staging (`just stage`, one year at a time) brings the two layouts into a single
schema of 32 columns, written to `data/staged/year=YYYY/part-0.parquet`:
13,618,329 flight legs in 14 annual partitions. The columns fall into six
families; the definition of each one is in the `staged` layer of
`docs/dictionary.md`.

| Family | Columns |
|---|---|
| identity of the leg | `airline`, `flight_number`, `line_type`, `di`, `status`, `cause_code` |
| geography | `origin_icao`, `dest_icao`, `origin_node`, `dest_node`, `route` |
| times | `sched_dep`, `actual_dep`, `sched_arr`, `actual_arr` |
| calendar | `flight_date`, `year`, `month`, `ym`, `dep_hour`, `arr_hour`, `dow` |
| derived measures | `dep_delay_min`, `arr_delay_min`, `sched_block_min`, `actual_block_min`, `actual_time_suspect` |
| group, class and universe | `group`, `class`, `universe_repl`, `universe_ml`, `is_realized` |

Staging drops one thing. Some files carry the same record twice or more: a
record equal to an earlier one in every field the source gives is read as the
same flight and kept once, inside a file and across files. The files have no
record number, so this is a declared rule and not a fact they state. The table
gives what was dropped and what stays, by year of the file. The last three
columns count records that stay as they are: dated in another month than the
file's, without any date, and different in some field from another record of the
same scheduled leg.

| Year | Rows read | Repeats dropped | In another month's file | No date | Same leg, other fields |
|---|---|---|---|---|---|
| 2000 | 883,313 | 147 | 1,711 | 36 | 38 |
| 2001 | 927,440 | 258 | 979 | 61 | 64 |
| 2002 | 918,079 | 536 | 899 | 79 | 102 |
| 2003 | 801,739 | 293 | 1,107 | 126 | 65 |
| 2004 | 752,818 | 97 | 1,178 | 45 | 57 |
| 2005 | 787,750 | 127 | 2,067 | 109 | 5 |
| 2006 | 832,069 | 44 | 1,003 | 90 | 1 |
| 2007 | 940,217 | 95 | 1,096 | 110 | 19 |
| 2008 | 894,597 | 226 | 925 | 99 | 10 |
| 2009 | 990,233 | 16,515 | 8,642 | 89 | 12 |
| 2010 | 1,125,951 | 15,097 | 1,085 | 28 | 18 |
| 2011 | 1,253,200 | 391 | 1,208 | 316 | 5 |
| 2012 | 1,289,283 | 61 | 1,006 | 1 | 4 |
| 2013 | 1,255,633 | 106 | 1,100 | 0 | 7 |
| all | 13,652,322 | 33,993 | 24,006 | 1,189 | 407 |

There are three things that staging does not do, by decision. It does not impute
an actual time: the empty field stays null, and so does the delay built on it.
It does not cut outliers: the cut belongs to the analysis layer. It
does not discard airports: international flights and aerodromes outside the
state capitals stay in the base, outside the replication universe and present as
context.

## 2. The empty actual time

In the 2000-2009 files, a realised flight with no occurrence comes with its
actual departure and arrival empty. The table measures this year by year, over
the flights of the replication universe.

| Year | Scheduled flights | Realised flights | Realised with no recorded arrival | Share |
|---|---|---|---|---|
| 2000 | 659,225 | 586,936 | 470,203 | 80.1% |
| 2001 | 691,547 | 610,641 | 462,878 | 75.8% |
| 2002 | 678,870 | 564,304 | 433,876 | 76.9% |
| 2003 | 565,597 | 431,583 | 332,352 | 77.0% |
| 2004 | 536,492 | 456,264 | 345,888 | 75.8% |
| 2005 | 552,046 | 476,185 | 337,936 | 71.0% |
| 2006 | 588,639 | 493,852 | 339,683 | 68.8% |
| 2007 | 641,623 | 513,069 | 303,498 | 59.2% |
| 2008 | 663,777 | 600,120 | 420,909 | 70.1% |
| 2009 | 743,397 | 673,843 | 521,945 | 77.5% |
| 2010 | 864,317 | 789,378 | 112 | 0.01% |
| 2011 | 982,966 | 898,834 | 145 | 0.02% |
| 2012 | 1,023,975 | 942,585 | 115 | 0.01% |
| 2013 | 984,876 | 894,592 | 11 | 0.001% |

Scheduled flights rose by 49.4% between 2000 and 2013. The break between 2009
and 2010 is the change of layout, not of on-time performance. What the empty
field means is recorded as a decision, and it is the convention on which the
article's tables rest: an empty actual time is read as an on-time flight (actual
time equal to scheduled time, zero delay). A measured delay keeps its sign,
negative when the flight is early. In the repository this reading is a named
parameter, `empty_actual_means_on_time`: `True` in the reconstruction panel,
which thus follows the article's convention, and `False` everywhere else. The
value in force travels with the table (the reconstruction panel carries
`empty_actual_means_on_time = 1` in every row) and with the manifest of the
tables. The prediction layer reads the same field under another decision,
described in [appendix-a-delay-prediction.md](appendix-a-delay-prediction.md).

The parameter does one thing only. The fact table keeps side by side the
arrivals with an actual time (`arr_delay_obs`) and the realised ones without a
time (`arr_missing_actual`); the parameter chooses the denominator of the
proportions and of the means. Under `True` the flight with no occurrence enters
the denominator and not the numerator, which is exactly "operated on time";
under `False` the absence is not data. No count of delayed flights and no sum
of minutes changes between the two readings (a flight read as zero minutes is
not "above 15" and adds zero), and a test fixes this.

## 3. The universe and the 27 nodes

The replication universe is that of the article's `f`: scheduled flights of line
types N, R and E, with DI 0, realised and cancelled; `prcanc = fl_can / f` is
the cancelled share. Extra flights (DI 1 and 2) and return flights (DI 3) stay
out of `f` and enter the reconstruction panel as context (`n_extra`, `n_return`,
`n_off_universe`): they occupy the same runway at the same hour without counting
as scheduled supply. The prediction universe is the same, restricted to realised
flights (`universe_ml`).

The geographical unit is the node, not the airport. The article's `f` is a
metropolitan count: São Paulo is Congonhas, Guarulhos and Viracopos together,
although the fare base labels Viracopos as "Campinas". The 27 nodes
are the 24 single-airport capitals plus three metropolitan areas, mapped in a
reference table of 31 rows. Every flight table carries `origin_icao` and
`dest_icao` beside the nodes, and a design by airport does not require
re-extracting anything ([appendix-d-extensions.md](appendix-d-extensions.md),
section 7).

| Node | Airports | City |
|---|---|---|
| `MRSP` | SBSP, SBGR, SBKP | São Paulo |
| `MRRJ` | SBGL, SBRJ | Rio de Janeiro |
| `MRBH` | SBBH, SBCF | Belo Horizonte |
| the 24 single-airport nodes | SBAR, SBBE, SBBR, SBBV, SBCG, SBCT, SBCY, SBEG, SBFL, SBFZ, SBGO, SBJP, SBMO, SBMQ, SBNT, SBPA, SBPJ, SBPV, SBRB, SBRF, SBSL, SBSV, SBTE, SBVT | Aracaju, Belém, Brasília, Boa Vista, Campo Grande, Curitiba, Cuiabá, Manaus, Florianópolis, Fortaleza, Goiânia, João Pessoa, Maceió, Macapá, Natal, Porto Alegre, Palmas, Porto Velho, Rio Branco, Recife, São Luís, Salvador, Teresina, Vitória |

A route is a directional pair of nodes. The fact table covers all the routes of
the universe; the reconstruction panel keeps the routes between the 27 nodes
(the parameter `panel_nodes_only`): 310 routes. The article's estimation panel
has 209, over the same 27 nodes.

## 4. The delay: sign, threshold and outliers

The delay of a leg is the difference between the actual and the scheduled time,
in minutes, with its sign: an early arrival is a negative delay, and the mean of
minutes sees it that way (`arr_delay_min`, `dep_delay_min`). The article counts
as delayed the flight that arrives more than 15 minutes after the scheduled time
(the North American convention), and it is on this count that the proportion
`fsc_prdelarr` and its log-odds, `fsc_oddsarr`, the main regressand, are built
(chapter 6,
[06-specification-and-identification.md](06-specification-and-identification.md)).
ANAC computes its own percentages at the 30-minute cut, under ANAC Resolution
No. 218; the reconstruction panel publishes that cut as a variant,
`fsc_prdelarr30m`.

For counts by threshold the sign is irrelevant: "more than 15 minutes" is the
same test whether or not earliness is truncated at zero. For sums of minutes it
is not, and the reconstruction panel publishes both conventions: `fsc_minsarr`
with sign and `fsc_minsarr_trunc` truncated at zero, and likewise for
departures.

The outlier threshold is a named parameter with value 313.25 minutes. It applies
to the absolute value of the delay in every sum, mean and share of minutes,
because the raw files carry month typos in the actual times: delays of thousands
of negative minutes, which a one-sided cut would let through. The `*_outliers`
counts sit beside them so that any mean can be recomputed with or without them.
A second flag, `actual_time_suspect`, marks in staging the leg whose departure
or arrival delay has an absolute value of one calendar day or more (1,440
minutes); the prediction layer excludes it from the targets, and the analysis
layer never sees it in a sum of minutes, because the symmetric cut removes it
first. The counts of delayed flights at the thresholds of 0, 15, 30 and 60
minutes depend on neither of the two parameters.

![Exhibit 1: Late arrivals by year, with the events recorded in the period](../../reports/exhibits/figures/delay_by_year.svg)

***[Extension]** Share of arrivals more than 15 minutes late, all airlines and
all routes of the universe of section 3, under the article's reading of the
empty actual time. "Where to check" names the file of the series and the source
of each event.*

Late arrivals peaked at 38.2% of flights in 2007, inside the crisis window that
the events file dates from October 2006 to December 2007, and were 16.3% in
2013. The years before 2010 are a floor, because an unreported delay counts as
on time there, so the rise from 2009 to 2010 coincides with the change of layout
of section 2 and cannot be read as operations alone.

## 5. Groups, classes and the article's carrier sets

`data/external/groups.csv` is a table dated to the month
(`airline, group, start, end, class`) with 50 rows, each with a source, a URL
and a degree of confidence, validated by `just reference`. The `group` of a leg
is the airline's economic group on the date of the flight; the class (FSC, LCC,
regional or `other`) follows the absorbing group after a merger. The table
encodes the article's grouping.

| Airline (ICAO codes) | Group and class | Transition |
|---|---|---|
| Varig and the group's codes (VRG, VLO, VRN, NES, RSL) | Varig, FSC, until 2007-03 | Gol, LCC, from 2007-04 |
| Gol (GLO) | Gol, LCC, from 2001-01 | n/a |
| Webjet (WEB) | Webjet, independent LCC, from 2005-07 to 2011-10 | Gol, LCC, from 2011-11 |
| Azul (AZU) | Azul, LCC, from 2008-12 | n/a |
| Trip (TIB) | Trip, regional, until 2012-04 | Azul, LCC, from 2012-05 |
| Total (TTL) | Total, regional, until 2007-10 | Trip, regional, from 2007-11; Azul, LCC, from 2012-05 |
| Pantanal (PTN) | Pantanal, regional, until 2009-11 | TAM, FSC, from 2009-12 |
| TAM and the group's codes (TAM, BLC, SUL) | TAM, FSC | n/a |
| Transbrasil (TBA, ITB) | Transbrasil, FSC, until 2001-12 | n/a |
| Vasp (VSP) | Vasp, FSC, until 2005-01 | n/a |
| Avianca Brasil, formerly Oceanair (ONE) | Avianca Brasil, FSC | n/a |
| Passaredo (PTB) | Passaredo, regional | n/a |
| all other codes | the code itself as the group, class `other` | n/a |

The article's sets are not the classes. The article's FSC set, the airlines
whose delay is the regressand, consists of the groups TAM, Varig until 2007-03,
Transbrasil and Vasp; the FSC class of the groups table also includes
Avianca Brasil. The article's "LCC" consists of the groups Gol and Azul; the
LCC class includes Webjet while independent. The reconstruction panel computes
and publishes both versions, under distinct names: `fsc_*` and `lccfu_*` by the
article's set, `fscc_*` and `lccclass_*` by the class. Neither was adjusted to
the other. An airline with no label in the table is `other`, never null:
discarding it would shrink the denominator of every proportion, and
calling it regional would be a claim about a business model that nobody has
checked.

## 6. The causes of delay

The justification code of IAC 1504 says why a flight was altered. The article
uses it in three shares of flights per route-month, and the repository keeps
them exactly as they are, with a second taxonomy alongside, for whoever wants
to separate what the article put together.

| Column in the article | What it measures | Codes |
|---|---|---|
| `prwheather` | the article's weather-and-restricted-airport set; the dominant code is AR, airport with operational restrictions | AI, AJ, AM, AR, RI, RM, WA, WO, WR, WT, XI, XJ, XM, XO, XS, XT |
| `princident` | incidents and technical failures | DF, DG, HB, MA, TD |
| `pr_connc` | aircraft rotation, which the article reads as waiting for connecting passengers | RA |

The spelling `prwheather` is the article's and is not corrected: the column
exists to be compared with the published one. The second taxonomy has seven
categories (weather; airport closed or restricted; aircraft rotation;
technical; operational and air traffic; authorised; other), with one row per
code in its reference table.

## 7. The fact table and the reconstruction panel

There is one canonical grain, and everything else is a projection of it. The
fact table is `group × route × month` (group x route x month) in the replication
universe: 165,763 cells x 87 columns, built in 8.95 s by `just fact`, in one
scan per calendar year of the flight. Behind them are 201,055 route-months and,
for the peak measure, 4,269,847 node-day-hours. It carries the keys, the flight
counts (`flights` = realised + cancelled = the article's `f`), the symmetric
families for departure and arrival (observations, delays above 0, 15, 30 and 60
minutes, early operations, outliers, sums of minutes), the scheduled and the
actual block, the seven cause categories and the article's three sets, the
cancellation reasons and 24 hourly counts. Order statistics (median, p90) do not
add up and are recomputed from the flights at each grain; that is why the
reading of the empty actual time (section 2) is a parameter of `build_fact()`
and not an implicit decision.

`aggregate()` projects the fact table onto three grains, and an additivity test
checks that the sum of the projection matches the direct count over the
flights. The keys are unique by construction and by test:
`(group, route, ym)` in the fact table, `(route, ym)` in the panel.

| Table | Grain | Rows x columns | Key in `reports/summary.json` |
|---|---|---|---|
| `data/analysis/fact_group_route_month.parquet` | group x route x month | 165,763 x 87 | `reconstruction.fact` |
| `data/analysis/panel_route_month.parquet` | route x month: the reconstruction panel | 31,313 x 228 | `reconstruction.panel` |
| `data/analysis/city_month.parquet` | node x month | 21,231 x 91 | `reconstruction.city_month` |
| `data/analysis/airline_city_month.parquet` | group x node x month | 49,801 x 81 | `reconstruction.airline_city_month` |

The reconstruction panel is the route x month projection plus what exists only
at that grain: 31,313 route-months x 228 columns, 310 routes, 168 months from
2000-01 to 2013-12, 27 nodes, built in 7.3 s by `just panel`. Three blocks
live together in it, and the names say which is which. The article block
carries the article's columns under the article's names, computed from the VRA
under the article's definitions: `f`, `fl_can`, `fsc_prdelarr`, `fsc_oddsarr`,
`prwheather`, `lcc`, `maxalccfu` and the others of section 9. The variants
block exists where the repository offers a second documented definition beside
the article's: `fscc_*` by the FSC class, `*_trunc` by the truncated delay. The
block of new columns is everything the article did not use: market structure on
flights (`hhi_flights`, `rthhi_flights`, `maxcthhi_flights`, `sh_leader`,
`n_groups`), the shape of the network, the taxonomy of causes, in-flight
recovery and block slack, the city aggregates at both endpoints and the
congestion proxy: within a node and a year, a day-hour is congested
if it is at or above the 90th percentile of the node's own distribution of
movements.

Every column of every table has an entry in
`src/airline_delays/schema/columns.py`, the registry of which
`docs/dictionary.md` and `datapackage.json` are renderings; no column exists
outside it.

| Registry layer | Table | Columns |
|---|---|---|
| `staged` | flight legs | 32 |
| `fact` | group x route x month | 87 |
| `city` | node x month | 91 |
| `airline_city` | group x node x month | 81 |
| `panel` | the reconstruction panel | 228 |
| `article_panel` | the article's estimation panel | 52 |
| `ml` | the flight-level modelling table (Appendix A) | 65 |

Seven layers and 636 columns.

## 8. The article's estimation panel

Tables 2-7 were estimated on a route x month panel that the authors closed in
December 2015: a Stata file of 24,589 route-months and 1,829 variables, with a
header timestamp of 2015-12-03. The article's first author, the author of this
repository, holds that base and curated it once, with
`airline-delays article-panel` on his own machine, into
`data/analysis/article_panel_route_month.parquet` and the same content in
`.csv.gz`, under CC BY 4.0, with the three authors credited in every citation
([appendix-c-rights-and-licences.md](appendix-c-rights-and-licences.md)). The
result is the article's estimation panel: 24,589 route-months x 52 columns, 209
directional routes, 144 months from 2002-01 to 2013-12. To curate is not to
transform: no value was rounded, imputed or truncated; the types were tightened
only where the conversion is provably lossless; the uniqueness of `(od, ym)`
and the identities of the composite dummies are asserted, not presumed. The
panel's manifest records the sha256 and the timestamp of the source base, the
nulls per column and the sha256 of the two published files, never a path.

The 52 columns are an explicit list, the `article_panel` layer of the registry,
in seven families. The definition of each one is in `docs/dictionary.md`.

| Family | Columns | What they are |
|---|---|---|
| keys and geography | `od`, `ym`, `year`, `month`, `o`, `d`, `o_uf`, `d_uf`, `o_region`, `d_region`, `km`, `ndays` | the directional route over the 27 nodes, the month, the two endpoints, the regions from which the seasonal dummies are rebuilt, the distance and the days of the month |
| volumes | `f`, `fl_can`, `fl_odel`, `fl_ddel`, `prcanc`, `dailyfl` | the scheduled flights from which every share is built, the cancelled ones, the delayed ones and the flights per day |
| regressands | `fsc_prdelarr`, `fsc_prdeldep`, `fsc_oddsarr`, `fsc_minsarr`, `fsc_minsp15arr`, `fsc_oddsdep`, `fsc_minsdep`, `fsc_minsp15dep` | the two proportions and the six regressands of Tables 3-7 |
| exogenous | `maxprdel`, `prwheather`, `princident`, `pr_connc`, `dailyflcong`, `dailyflncong`, `cshare`, `lcc`, `maxalccfu` | the nine exogenous regressors, including the two low-cost dummies |
| concentration and congestion | `rthhi`, `maxcthhi`, `gmchhi`, `prcongested` | the two endogenous terms, the alternative city term and the share of flights in congested hours |
| instruments | `h1_maxcthhi`, `h2_maxcthhi`, `h3_maxcthhi`, `lnh1_maxcthhi`, `l1h1_maxcthhi`, `l1h2_maxcthhi`, `h2_rthhi` | the seven Hausman-type instruments, the authors' spatial construction |
| components of the low-cost dummies | `pres_glo`, `pres_azu`, `pres_tam`, `pres_web`, `olccfu`, `dlccfu` | ticket sales by airline on the route and low-cost presence at each endpoint |

Six columns have nulls, and each null has a definitional reason.

| Column | Nulls | Reason |
|---|---|---|
| `fsc_prdelarr`, `fsc_prdeldep` | 3,043 and 3,043 | the proportion does not exist without an arrival or departure of a full-service carrier in the route-month |
| `fsc_oddsarr` | 3,934 | the log-odds do not exist when the proportion is 0 or 1 |
| `fsc_oddsdep` | 3,937 | likewise, for departures |
| `l1h1_maxcthhi`, `l1h2_maxcthhi` | 308 and 308 | the route has no previous month in the panel to lag from: 159 of these rows are the first month of a route and 149 follow a gap in its months |

What was not published is also a list. The generated dummies (the route and
time fixed effects and the region x month seasonal dummies) are rebuilt by the
code when the estimation runs (chapter 6) and do not travel with the panel.
Every variable from a non-open source stays out: the grant of meteorological
data, the airport operator's report, the prices and revenues of the fare
microdata. And so does the base's internal bookkeeping.

## 9. What the reconstruction panel does not carry, and why

The reconstruction panel carries, under the same name and the same definition,
the counts (`f`, `fl_can`, `fl_odel`, `fl_ddel`, `dailyfl`, `ndays`, `prcanc`),
the six regressands and the two proportions, the three cause shares, the
low-cost dummies (`lcc`, `olccfu`, `dlccfu`, `maxalccfu`) and the presence
dummies (`pres_glo`, `pres_azu`, `pres_tam`). The last two families are read
from the operation recorded in the VRA, and not from ticket sales, which is
another measure under the same name. The columns of the article's model that it
does not carry with a value are listed below, in the order in which the code
prints them. The reason is the source, except for `maxprdel`, whose exact
definition was not recovered.

| Column | What it is | What would bring it |
|---|---|---|
| `cshare` | codeshare agreement on the route | a table of codeshare agreements by route-month |
| `dailyflcong` | flights per day in the congested hours | ANAC's seasonal capacity declarations (`docs/data-availability.md`, source 6) |
| `dailyflncong` | flights per day in the non-congested hours | likewise |
| `h1_maxcthhi` | instrument | the passenger HHIs from which it derives (source 3) |
| `h2_maxcthhi` | instrument | likewise |
| `h2_rthhi` | instrument | likewise |
| `h3_maxcthhi` | instrument | likewise |
| `l1h1_maxcthhi` | instrument | likewise |
| `l1h2_maxcthhi` | instrument | likewise |
| `lnh1_maxcthhi` | instrument | likewise |
| `maxcthhi` | passenger HHI of the more concentrated endpoint city | ANAC's statistical data, paid passengers by airline-route-month (source 3) |
| `maxprdel` | the larger proportion of delayed flights at the two endpoint cities | the article's exact definition; the panel carries `maxprdel_proxy` under another name |
| `rthhi` | passenger HHI of the route | source 3 |

The two passenger HHIs exist in the reconstruction panel and are entirely null,
like `gmchhi` and `prcongested`: `passenger_weighted_hhi()` has the right
signature and returns null until source 3 is collected; the versions on flight
shares sit beside them under their own names, `rthhi_flights` and
`maxcthhi_flights`. Congestion by declared capacity awaits source 6: the table
of declared capacity has one row, Congonhas, and one row does not sustain a
national panel, hence the internal proxy of section 7. Tables 2-7 wait for none
of this: `just estimate` runs on the article's estimation panel, which carries
the thirteen columns.

## 10. The two panels: the same definitions

| | The reconstruction panel | The article's estimation panel |
|---|---|---|
| file | `data/analysis/panel_route_month.parquet` | `data/analysis/article_panel_route_month.parquet` |
| origin | the 168 VRA files, through the chain of this chapter | the authors' final base, December 2015, curated once |
| route-months x columns | 31,313 x 228 | 24,589 x 52 |
| routes; months | 310; 168, from 2000-01 to 2013-12 | 209; 144, from 2002-01 to 2013-12 |
| nodes | the 27 of section 3 | the same 27 |
| parquet size | 9,937,185 bytes | 2,202,177 bytes |
| role | the extended open base and the predictor's input | the single input of `just estimate` |
| key in `reports/summary.json` | `reconstruction.panel` | `article_panel` |

What links the two is the set of definitions recorded in `DECISIONS.md` and
restated by the article's first author: the universe of flights, the node map,
the carrier sets, the taxonomy of causes, the sign and the cut of the delay and
the reading of the empty actual time. Where the article states a rule, the
reconstruction panel follows it; where it does not, as for congestion and for
the outliers, the panel declares its own and publishes it under its own name.
Whoever compares an `fsc_*` column between the two panels compares the same
definition over two readings of the same raw files, collected on different
dates: the authors' base in 2015, the VRA on 2026-09-05.

## Scope and next steps

This chapter describes the data and the definitions; it estimates nothing. The
next step is chapter 6, which writes the specification over the 52 columns of
section 8 (regressands, regressors, instruments, rebuilt dummies and
estimators), and chapter 7
([07-results-and-replication.md](07-results-and-replication.md)), which
re-estimates Tables 2-7 on the article's estimation panel. For the
reconstruction panel, the step with the widest reach is source 3 of
`docs/data-availability.md`: with it come the two passenger HHIs and, from them,
the seven instruments ([appendix-d-extensions.md](appendix-d-extensions.md),
section 2).

## Where to check

The key or file behind each sentence, in order. Keys are of
`reports/summary.json` unless another file is named; a decision is a
record of `DECISIONS.md`, named by its number:

| Section | What it supports | Where |
|---|---|---|
| 1 | 168 monthly files, 2.17 GB, about 17 minutes; the sha256 of each | `reconstruction.raw`: `files`, `gigabytes`, `fetch_minutes`; `data/raw/manifest.json` |
| 1 | 49 justification codes | `external.cause_codes` |
| 1 | the two layouts | `docs/notes/staging.md`, section 1 |
| 1 | 32 columns; 13,618,329 legs in 14 partitions | `registry.columns_by_layer.staged`; `reconstruction.staged`: `rows`, `partitions` |
| 1 | a repeated record is kept once; the evidence for the rule | ADR-0034; `docs/notes/repeated-records.md` |
| 1 | the table of what was dropped and what stays | `by_year_of_the_file` and `total` of `reports/staging_profile.json` |
| 1 | staging does not cut outliers | ADR-0008 |
| 2 | an empty actual time is an on-time flight; a measured delay keeps its sign | ADR-0012; ADR-0008 |
| 2 | the prediction layer's own reading of the empty field | ADR-0017 |
| 2 | the table by year | `reconstruction.flights_by_year`; `missing_actual_by_year` of `data/analysis/manifest.json` |
| 2 | the rise of 49.4% | `reconstruction.flights_growth_pct` |
| 2 | the reading in force in each table | `empty_actual_means_on_time` of `data/analysis/manifest.json` |
| 2 | the denominator, and the test that no count changes | `delay_denominator()` in `src/airline_delays/fact/projections.py`; `tests/test_fact.py` |
| 3 | the universe of flights; the node map, with Viracopos in São Paulo | ADR-0002; ADR-0001 |
| 3 | the 27 nodes, in 31 rows | `data/external/nodes.csv`; `external.nodes` |
| 3 | 310 routes and 209 routes | `reconstruction.panel.routes`, `article_panel.routes`; `panel_nodes_only` in `src/airline_delays/panel/build.py` |
| 4 | the sign and the threshold; the cut applied to the absolute value | ADR-0008; ADR-0015 |
| 4 | the outlier threshold of 313.25 minutes | `reconstruction.fact.outlier_threshold_min` |
| 4 | Exhibit 1: the shares by year and the events | `years` of `reports/exhibits/delay_by_year.json`; `data/external/events.csv`; sources in `reports/exhibits/results.md` |
| 5 | the dated groups and their classes; no label means `other`; the article's sets | ADR-0003; ADR-0011; ADR-0013 |
| 5 | 50 rows of groups | `external.groups` |
| 5 | the article's carrier sets | `ARTICLE_FSC_GROUPS`, `ARTICLE_LCC_GROUPS` in `src/airline_delays/definitions/carriers.py` |
| 6 | the three shares kept as they are, and the second taxonomy | ADR-0005 |
| 6 | the article's cause sets; the second taxonomy | `ARTICLE_SETS` in `src/airline_delays/definitions/cause_codes.py`; `data/external/cause_codes.csv`, `docs/dictionary.md` |
| 7 | the canonical grain; the unique keys; the reading of the empty time as a parameter | ADR-0004; ADR-0016; ADR-0012 |
| 7 | the size and the build time of the fact table | `reconstruction.fact`: `rows`, `columns`, `seconds`, `route_months`, `node_day_hours` |
| 7 | the parameter, the projections and the additivity test | `src/airline_delays/fact/build.py`, `src/airline_delays/fact/projections.py`, `tests/test_fact.py` |
| 7 | the size and the build time of the panel; its three blocks | `reconstruction.panel`: `rows`, `columns`, `routes`, `months`, `ym_range`, `nodes`, `seconds`; `src/airline_delays/panel/build.py` |
| 7, 9 | the congestion proxy, until the capacity declarations are collected | ADR-0007; `docs/notes/features.md`, section 5 |
| 7 | seven layers, 636 columns | `registry`: `layers`, `columns_total`, `columns_by_layer` |
| 8, 10 | the panel curated once and published, with its authors credited | ADR-0020 |
| 8 | the authors' base: rows, variables, timestamp | `article_panel`: `rows_in_source`, `variables_in_source`, `source_header_timestamp` |
| 8 | the estimation panel | `article_panel`: `rows`, `columns`, `routes`, `months`, `ym_range` |
| 8 | how it was curated; its hashes and its nulls | `src/airline_delays/estimation/article_panel.py`; `data/analysis/article_panel_manifest.json` (`nulls`) |
| 8 | the rebuilt dummies; the sources that stay out | `src/airline_delays/estimation/loader.py`; `docs/data-availability.md`, sources 4, 9 and 13 |
| 9 | presence read from the operation, not from ticket sales | `docs/notes/features.md`, section 6 |
| 9 | the columns not carried | `reconstruction.article_columns_missing` |
| 9 | the passenger HHI that awaits source 3; the one row of capacity | `src/airline_delays/definitions/concentration.py`; `data/external/capacity.csv`, `external.capacity` |
| 10 | the shared definitions: universe, nodes, carrier sets, causes, delay, empty time | ADR-0002; ADR-0001; ADR-0003 with ADR-0013; ADR-0005; ADR-0008 with ADR-0015; ADR-0012 |
| 10 | the panel's own rules where the article states none | ADR-0007; ADR-0015 |
| 10 | the date of the VRA files | `data/raw/manifest.json` |

- `reports/summary.json`: `reconstruction.raw`, `staged`, `fact`, `panel`,
  `city_month`, `airline_city_month`, `flights_by_year`,
  `article_columns_missing`; `article_panel`; `registry`; `external`.
- `reports/exhibits/delay_by_year.json`: the series and the events of Exhibit 1,
  written by `airline-delays exhibits`.
- `data/analysis/manifest.json` (`missing_actual_by_year`,
  `empty_actual_means_on_time`, `outlier_threshold_min`),
  `data/analysis/panel_manifest.json` and
  `data/analysis/article_panel_manifest.json` (`source`, `nulls`, `files`).
- `docs/dictionary.md`: the layers `staged`, `panel` and `article_panel`,
  rendered from `src/airline_delays/schema/columns.py` by
  `airline-delays dictionary`.
- `data/external/nodes.csv`, `data/external/groups.csv` and
  `data/external/cause_codes.csv`: the maps of nodes, groups and causes,
  validated by `just reference`.
- `docs/notes/staging.md` and `docs/notes/features.md`: the research notes on
  staging and on the construction of the fact table and the panel.
- `DECISIONS.md`: ADR-0001, 0002, 0003, 0004, 0005, 0007, 0008, 0011, 0012,
  0013, 0015, 0016, 0017 and 0020.
