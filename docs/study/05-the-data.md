# The data: from the flight record to the route x month panel

This chapter follows the path of the data: from the record of a flight leg in
the public files of ANAC (Brazil's civil aviation agency) to the route x month
panel on which Bendinelli, Bettini & Oliveira (2016, *Transportation Research
Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001) estimated Tables 2-7. On
finishing it, the reader knows what a flight leg carries and what the two
layouts of the files change; how the repository reads the empty actual time of
the old files; what the universe of flights is, which the 27 nodes are, and how
a delay is measured and truncated; how airlines become groups and sets; how the
fact table and the reconstruction panel are built; what the article's estimation
panel is, column by column; what the reconstruction panel does not carry, and
why; and what links the two panels. From here on, "the article". Every
definition in this chapter is a decision recorded in `DECISIONS.md`; every
number is a value of `reports/summary.json` or of a manifest in
`data/analysis/`, with the key named beside it.

## 1. The flight record

The VRA ("Voo Regular Ativo", active scheduled flight) is ANAC's operational
record. It joins the approved schedule (HOTRAN) and the "Boletins de Alteração
de Voo" (flight alteration bulletins) that the airlines file under IAC 1504, the
regulation that defines the delay and cancellation codes. One row is one flight
leg: the airline (ICAO code), the flight number, the DI authorisation code, the
line type, the origin and the destination aerodrome, the scheduled departure and
arrival, the actual departure and arrival, the status of the flight and a
justification code when there was an alteration. The repository downloads the 168
monthly files from 2000 to 2013, 2.17 GB (`reconstruction.raw.files`,
`raw.gigabytes`), in about 17 minutes (`raw.fetch_minutes`) and records the
sha256 of each one in `data/raw/manifest.json`. The raw files enter neither git
nor the Zenodo deposit: any reader can refetch them with `just fetch`, and the
hashes prove that they are the same
([appendix-c-rights-and-licences.md](appendix-c-rights-and-licences.md)).

The files do not have one layout, they have two. Up to 2009 each line carries 12
comma-separated fields; from 2010 onwards, 20 semicolon-separated fields, in
another order and with the destination airport between the departure times and
the arrival times. The justification code also changes in nature: a two-letter
code up to 2009, a written-out description afterwards, which staging remaps to
the 49 codes of annex 2 of IAC 1504 (`external.cause_codes`). The table
summarises what `airline-delays layouts` measures in the first file of each year
(`docs/notes/staging.md`, section 1).

| Years | Layout | Fields | Separator | Encoding | Justification |
|---|---|---|---|---|---|
| 2000-2009 | `legacy_12col` | 12 | comma | latin-1 | two-letter code |
| 2010-2013 | `wide_20col` | 20 | semicolon | UTF-8 | free text, remapped to the code |

Staging (`just stage`, one year at a time) brings the two layouts into a single
schema of 32 columns (`registry.columns_by_layer.staged`), written to
`data/staged/year=YYYY/part-0.parquet`: 13,652,322 flight legs in 14 annual
partitions (`reconstruction.staged.rows`, `staged.partitions`). The columns fall
into six families; the definition of each one is in the `staged` layer of
`docs/dictionary.md`.

| Family | Columns |
|---|---|
| identity of the leg | `airline`, `flight_number`, `line_type`, `di`, `status`, `cause_code` |
| geography | `origin_icao`, `dest_icao`, `origin_node`, `dest_node`, `route` |
| times | `sched_dep`, `actual_dep`, `sched_arr`, `actual_arr` |
| calendar | `flight_date`, `year`, `month`, `ym`, `dep_hour`, `arr_hour`, `dow` |
| derived measures | `dep_delay_min`, `arr_delay_min`, `sched_block_min`, `actual_block_min`, `actual_time_suspect` |
| group, class and universe | `group`, `class`, `universe_repl`, `universe_ml`, `is_realized` |

There are three things that staging does not do, by decision. It does not impute
an actual time: the empty field stays null, and so does the delay built on it.
It does not cut outliers: the cut belongs to the analysis layer (ADR-0008). It
does not discard airports: international flights and aerodromes outside the
state capitals stay in the base, outside the replication universe and present as
context.

## 2. The empty actual time (ADR-0012)

In the 2000-2009 files, a realised flight with no occurrence comes with its
actual departure and arrival empty. The table measures this year by year, over
the flights of the replication universe (`reports/summary.json`,
`reconstruction.flights_by_year`; `data/analysis/manifest.json`,
`missing_actual_by_year`).

| Year | Scheduled flights | Realised flights | Realised with no recorded arrival | Share |
|---|---|---|---|---|
| 2000 | 659,301 | 587,007 | 470,274 | 80.1% |
| 2001 | 691,582 | 610,676 | 462,913 | 75.8% |
| 2002 | 678,949 | 564,375 | 433,947 | 76.9% |
| 2003 | 565,672 | 431,646 | 332,415 | 77.0% |
| 2004 | 536,555 | 456,323 | 345,947 | 75.8% |
| 2005 | 552,056 | 476,192 | 337,941 | 71.0% |
| 2006 | 588,640 | 493,853 | 339,684 | 68.8% |
| 2007 | 641,635 | 513,081 | 303,510 | 59.2% |
| 2008 | 663,781 | 600,121 | 420,910 | 70.1% |
| 2009 | 756,194 | 686,216 | 533,389 | 77.7% |
| 2010 | 874,236 | 796,922 | 146 | 0.02% |
| 2011 | 983,073 | 898,923 | 145 | 0.02% |
| 2012 | 1,023,977 | 942,587 | 115 | 0.01% |
| 2013 | 984,956 | 894,671 | 11 | 0.001% |

The break between 2009 and 2010 is the change of layout, not of on-time
performance. What the empty field means is recorded as a decision. ADR-0012
fixes the convention on which the article's tables rest: an empty actual time is
read as an on-time flight (actual time equal to scheduled time, zero delay), and
the sign of a measured delay follows ADR-0008. In the repository this reading is
a named parameter, `empty_actual_means_on_time`: `True` in the reconstruction
panel, which thus follows the article's convention, and `False` everywhere else.
The value in force travels with the table (the reconstruction panel carries
`empty_actual_means_on_time = 1` in every row) and with the manifest
(`data/analysis/manifest.json`). The prediction layer reads the same field under
another decision, ADR-0017, described in
[appendix-a-delay-prediction.md](appendix-a-delay-prediction.md).

The parameter does one thing only. The fact table keeps side by side the
arrivals with an actual time (`arr_delay_obs`) and the realised ones without a
time (`arr_missing_actual`); the parameter chooses the denominator of the
proportions and of the means (`delay_denominator()`, in
`src/airline_delays/fact/projections.py`). Under `True` the flight with no
occurrence enters the denominator and not the numerator, which is exactly
"operated on time"; under `False` the absence is not data. No count of delayed
flights and no sum of minutes changes between the two readings (a flight read as
zero minutes is not "above 15" and adds zero), and a test fixes this
(`tests/test_fact.py`).

## 3. The universe and the 27 nodes (ADR-0002, ADR-0001)

The replication universe is that of the article's `f`: scheduled flights of line
types N, R and E, with DI 0, realised and cancelled; `prcanc = fl_can / f` is
the cancelled share. Extra flights (DI 1 and 2) and return flights (DI 3) stay
out of `f` and enter the reconstruction panel as context (`n_extra`, `n_return`,
`n_off_universe`): they occupy the same runway at the same hour without counting
as scheduled supply. The prediction universe is the same, restricted to realised
flights (`universe_ml`).

The geographical unit is the node, not the airport. The article's `f` is a
metropolitan count: São Paulo is Congonhas, Guarulhos and Viracopos together,
although the fare base labels Viracopos as "Campinas" (ADR-0001). The 27 nodes
are the 24 single-airport capitals plus three metropolitan areas, mapped in
`data/external/nodes.csv` (31 rows, `external.nodes`). Every flight table
carries `origin_icao` and `dest_icao` beside the nodes, and a design by airport
does not require re-extracting anything
([appendix-d-extensions.md](appendix-d-extensions.md), section 7).

| Node | Airports | City |
|---|---|---|
| `MRSP` | SBSP, SBGR, SBKP | São Paulo |
| `MRRJ` | SBGL, SBRJ | Rio de Janeiro |
| `MRBH` | SBBH, SBCF | Belo Horizonte |
| the 24 single-airport nodes | SBAR, SBBE, SBBR, SBBV, SBCG, SBCT, SBCY, SBEG, SBFL, SBFZ, SBGO, SBJP, SBMO, SBMQ, SBNT, SBPA, SBPJ, SBPV, SBRB, SBRF, SBSL, SBSV, SBTE, SBVT | Aracaju, Belém, Brasília, Boa Vista, Campo Grande, Curitiba, Cuiabá, Manaus, Florianópolis, Fortaleza, Goiânia, João Pessoa, Maceió, Macapá, Natal, Porto Alegre, Palmas, Porto Velho, Rio Branco, Recife, São Luís, Salvador, Teresina, Vitória |

A route is a directional pair of nodes. The fact table covers all the routes of
the universe; the reconstruction panel keeps the routes between the 27 nodes
(`panel_nodes_only`, in `src/airline_delays/panel/build.py`): 310 routes
(`reconstruction.panel.routes`). The article's estimation panel has 209
(`article_panel.routes`), over the same 27 nodes.

## 4. The delay: sign, threshold and outliers (ADR-0008, ADR-0015)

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

The outlier threshold is a named parameter with value 313.25 minutes
(`reconstruction.fact.outlier_threshold_min`; ADR-0008). ADR-0015 applies it to
the absolute value of the delay in every sum, mean and share of minutes, because
the raw files carry month typos in the actual times: delays of thousands of
negative minutes, which a one-sided cut would let through. The `*_outliers`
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
empty actual time (`reports/exhibits/delay_by_year.json`, `years`). The events
are rows of `data/external/events.csv`; the source of each one is listed in
`reports/exhibits/results.md`.*

Late arrivals peaked at 38.2% of flights in 2007, inside the crisis window that
the events file dates from October 2006 to December 2007, and were 16.3% in
2013. The years before 2010 are a floor, because an unreported delay counts as
on time there, so the rise from 2009 to 2010 coincides with the change of layout
of section 2 and cannot be read as operations alone.

## 5. Groups, classes and the article's carrier sets (ADR-0003, ADR-0011, ADR-0013)

`data/external/groups.csv` is a table dated to the month (`airline, group,
start, end, class`) with 50 rows (`external.groups`), each with a source, a URL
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
| all other codes | the code itself as the group, class `other` (ADR-0011) | n/a |

The article's sets are not the classes. The article's FSC set, the airlines
whose delay is the regressand, consists of the groups TAM, Varig until 2007-03,
Transbrasil and Vasp (`ARTICLE_FSC_GROUPS`, in
`src/airline_delays/definitions/carriers.py`; ADR-0013); the FSC class of
ADR-0003 also includes Avianca Brasil. The article's "LCC" consists of the
groups Gol and Azul (`ARTICLE_LCC_GROUPS`); the LCC class includes Webjet while
independent. The reconstruction panel computes and publishes both versions,
under distinct names: `fsc_*` and `lccfu_*` by the article's set, `fscc_*` and
`lccclass_*` by the class. Neither was adjusted to the other. An airline with no
label in the table is `other`, never null (ADR-0011): discarding it would shrink
the denominator of every proportion, and calling it regional would be a claim
about a business model that nobody has checked.

## 6. The causes of delay (ADR-0005)

The justification code of IAC 1504 says why a flight was altered. The article
uses it in three shares of flights per route-month, and the repository keeps
them exactly as they are (`ARTICLE_SETS`, in
`src/airline_delays/definitions/cause_codes.py`), with a second taxonomy
alongside, for whoever wants to separate what the article put together.

| Column in the article | What it measures | Codes |
|---|---|---|
| `prwheather` | the article's weather-and-restricted-airport set; the dominant code is AR, airport with operational restrictions | AI, AJ, AM, AR, RI, RM, WA, WO, WR, WT, XI, XJ, XM, XO, XS, XT |
| `princident` | incidents and technical failures | DF, DG, HB, MA, TD |
| `pr_connc` | aircraft rotation, which the article reads as waiting for connecting passengers | RA |

The spelling `prwheather` is the article's and is not corrected: the column
exists to be compared with the published one. The second taxonomy has seven
categories (weather; airport closed or restricted; aircraft rotation; technical;
operational and air traffic; authorised; other) and is in
`data/external/cause_codes.csv`, one row per code, and in `docs/dictionary.md`.

## 7. The fact table and the reconstruction panel (ADR-0004, ADR-0016)

There is one canonical grain, and everything else is a projection of it. The
fact table is `group × route × month` (group x route x month) in the replication
universe: 165,763 cells x 87 columns (`reconstruction.fact.rows`,
`fact.columns`), built in 10.97 s by `just fact` (`fact.seconds`), in one scan
per calendar year of the flight. Behind them are 201,055 route-months and, for
the peak measure, 4,269,847 node-day-hours (`fact.route_months`,
`fact.node_day_hours`). It carries the keys, the flight counts (`flights` =
realised + cancelled = the article's `f`), the symmetric families for departure
and arrival (observations, delays above 0, 15, 30 and 60 minutes, early
operations, outliers, sums of minutes), the scheduled and the actual block, the
seven cause categories and the article's three sets, the cancellation reasons
and 24 hourly counts. Order statistics (median, p90) do not add up and are
recomputed from the flights at each grain; that is why the convention of
ADR-0012 is a parameter of `build_fact()` (`src/airline_delays/fact/build.py`)
and not an implicit decision.

`aggregate()` (`src/airline_delays/fact/projections.py`) projects the fact table
onto three grains, and an additivity test checks that the sum of the projection
matches the direct count over the flights (`tests/test_fact.py`). The keys are
unique by construction and by test (ADR-0016): `(group, route, ym)` in the fact
table, `(route, ym)` in the panel.

| Table | Grain | Rows x columns | Key in `reports/summary.json` |
|---|---|---|---|
| `data/analysis/fact_group_route_month.parquet` | group x route x month | 165,763 x 87 | `reconstruction.fact` |
| `data/analysis/panel_route_month.parquet` | route x month: the reconstruction panel | 31,313 x 228 | `reconstruction.panel` |
| `data/analysis/city_month.parquet` | node x month | 21,231 x 91 | `reconstruction.city_month` |
| `data/analysis/airline_city_month.parquet` | group x node x month | 49,801 x 81 | `reconstruction.airline_city_month` |

The reconstruction panel is the route x month projection plus what exists only
at that grain: 31,313 route-months x 228 columns, 310 routes, 168 months from
2000-01 to 2013-12, 27 nodes (`reconstruction.panel.rows`, `columns`, `routes`,
`months`, `ym_range`, `nodes`), built in 7.63 s by `just panel`
(`panel.seconds`). Three blocks live together in it, and the names say which is
which (`src/airline_delays/panel/build.py`). The article block carries the
article's columns under the article's names, computed from the VRA under the
article's definitions: `f`, `fl_can`, `fsc_prdelarr`, `fsc_oddsarr`,
`prwheather`, `lcc`, `maxalccfu` and the others of section 9. The variants block
exists where the repository offers a second documented definition beside the
article's: `fscc_*` by the FSC class, `*_trunc` by the truncated delay. The
block of new columns is everything the article did not use: market structure on
flights (`hhi_flights`, `rthhi_flights`, `maxcthhi_flights`, `sh_leader`,
`n_groups`), the shape of the network, the taxonomy of causes, in-flight
recovery and block slack, the city aggregates at both endpoints and the
congestion proxy of ADR-0007: within a node and a year, a day-hour is congested
if it is at or above the 90th percentile of the node's own distribution of
movements (`docs/notes/features.md`, section 5).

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

Seven layers and 636 columns (`registry.layers`, `registry.columns_total`,
`registry.columns_by_layer`).

## 8. The article's estimation panel (ADR-0020)

Tables 2-7 were estimated on a route x month panel that the authors closed in
December 2015: a Stata file of 24,589 route-months and 1,829 variables, with a
header timestamp of 2015-12-03 (`article_panel.rows_in_source`,
`variables_in_source`, `source_header_timestamp`). The article's first author,
the author of this repository, holds that base and curated it once, with
`airline-delays article-panel` on his own machine, into
`data/analysis/article_panel_route_month.parquet` and the same content in
`.csv.gz`, under CC BY 4.0, with the three authors credited in every citation
(ADR-0020; [appendix-c-rights-and-licences.md](appendix-c-rights-and-licences.md)).
The result is the article's estimation panel: 24,589 route-months x 52 columns,
209 directional routes, 144 months from 2002-01 to 2013-12
(`article_panel.rows`, `columns`, `routes`, `months`, `ym_range`). To curate is
not to transform: no value was rounded, imputed or truncated; the types were
tightened only where the conversion is provably lossless; the uniqueness of
`(od, ym)` and the identities of the composite dummies are asserted, not
presumed (`src/airline_delays/estimation/article_panel.py`).
`data/analysis/article_panel_manifest.json` records the sha256 and the timestamp
of the source base, the nulls per column and the sha256 of the two published
files, never a path.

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

Six columns have nulls, and each null has a definitional reason
(`data/analysis/article_panel_manifest.json`, `nulls`).

| Column | Nulls | Reason |
|---|---|---|
| `fsc_prdelarr`, `fsc_prdeldep` | 3,043 and 3,043 | the proportion does not exist without an arrival or departure of a full-service carrier in the route-month |
| `fsc_oddsarr` | 3,934 | the log-odds do not exist when the proportion is 0 or 1 |
| `fsc_oddsdep` | 3,937 | likewise, for departures |
| `l1h1_maxcthhi`, `l1h2_maxcthhi` | 308 and 308 | the route has no previous month in the panel to lag from: 159 of these rows are the first month of a route and 149 follow a gap in its months |

What was not published is also a list. The generated dummies (the route and time
fixed effects and the region x month seasonal dummies) are rebuilt by the code
when the estimation runs (`src/airline_delays/estimation/loader.py`; chapter 6)
and do not travel with the panel. Every variable from a non-open source stays
out: the grant of meteorological data, the airport operator's report, the prices
and revenues of the fare microdata (`docs/data-availability.md`, sources 4, 9
and 13). And so does the base's internal bookkeeping.

## 9. What the reconstruction panel does not carry, and why

The reconstruction panel carries, under the same name and the same definition,
the counts (`f`, `fl_can`, `fl_odel`, `fl_ddel`, `dailyfl`, `ndays`, `prcanc`),
the six regressands and the two proportions, the three cause shares, the
low-cost dummies (`lcc`, `olccfu`, `dlccfu`, `maxalccfu`) and the presence
dummies (`pres_glo`, `pres_azu`, `pres_tam`). The last two families are read
from the operation recorded in the VRA, and not from ticket sales, which is
another measure under the same name (`docs/notes/features.md`, section 6). The
columns of the article's model that it does not carry with a value are the list
`reconstruction.article_columns_missing` of `reports/summary.json`, rendered
below in the order in which the file prints it. The reason is the source, except
for `maxprdel`, whose exact definition was not recovered.

| Column | What it is | What would bring it |
|---|---|---|
| `cshare` | codeshare agreement on the route | a table of codeshare agreements by route-month |
| `dailyflcong` | flights per day in the congested hours | ANAC's seasonal capacity declarations (`docs/data-availability.md`, source 6; ADR-0007) |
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
like `gmchhi` and `prcongested`: `passenger_weighted_hhi()`
(`src/airline_delays/definitions/concentration.py`) has the right signature and
returns null until source 3 is collected; the versions on flight shares sit
beside them under their own names, `rthhi_flights` and `maxcthhi_flights`.
Congestion by declared capacity awaits source 6: `data/external/capacity.csv`
has one row (`external.capacity`), Congonhas, and one row does not sustain a
national panel, hence the internal proxy of ADR-0007. Tables 2-7 wait for none
of this: `just estimate` runs on the article's estimation panel, which carries
the thirteen columns.

## 10. The two panels: the same definitions

| | The reconstruction panel | The article's estimation panel |
|---|---|---|
| file | `data/analysis/panel_route_month.parquet` | `data/analysis/article_panel_route_month.parquet` |
| origin | the 168 VRA files, through the chain of this chapter | the authors' final base, December 2015, curated once (ADR-0020) |
| route-months x columns | 31,313 x 228 | 24,589 x 52 |
| routes; months | 310; 168, from 2000-01 to 2013-12 | 209; 144, from 2002-01 to 2013-12 |
| nodes | the 27 of ADR-0001 | the same 27 |
| parquet size | 9,941,210 bytes | 2,202,177 bytes |
| role | the extended open base and the predictor's input | the single input of `just estimate` |
| key in `reports/summary.json` | `reconstruction.panel` | `article_panel` |

What links the two is the set of definitions recorded in `DECISIONS.md` and
restated by the article's first author: the universe of flights (ADR-0002), the
node map (ADR-0001), the carrier sets (ADR-0003 with ADR-0013), the taxonomy of
causes (ADR-0005), the sign and the cut of the delay (ADR-0008 with ADR-0015)
and the reading of the empty actual time (ADR-0012). Where the article states a
rule, the reconstruction panel follows it; where it does not, the panel declares
its own and publishes it under its own name (ADR-0007, ADR-0015). Whoever
compares an `fsc_*` column between the two panels compares the same definition
over two readings of the same raw files, collected on different dates: the
authors' base in 2015, the VRA on 2026-09-05 (`data/raw/manifest.json`).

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
