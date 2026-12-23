# Features, fact table and reconstruction panel: what each column is and why

Research note. It describes what `just fact` and `just panel`
build from `data/staged/`, which decisions are embedded in each
number and what the reconstruction panel shares with the article's estimation
panel. All the numbers were measured on this dataset
(`data/analysis/manifest.json`, `data/analysis/panel_manifest.json`,
`reports/summary.json`) and the full dictionary, generated from the registry, is in
[`docs/dictionary.md`](../dictionary.md).

## 1. One fact table, and everything else is a projection of it

ADR-0004 fixes **one** canonical grain, `group × route × month` in the replication
universe, and requires every other grain to be a tested projection of it. The reason is
simple and expensive to learn: two tables built independently on the same
cut become two sources of truth, and the one that is wrong only shows up months
later, inside a regression.

```
data/staged/year=YYYY/part-0.parquet          13,618,329 flight legs
        │  one scan per year (airline_delays.fact.build.build_fact)
        ▼
data/analysis/fact_group_route_month.parquet  165,763 cells × 87 columns
        │  airline_delays.fact.projections.aggregate(fact, grain)
        ├─► route_month  ──► airline_delays.panel.build  ──► panel_route_month  31,313 × 228
        ├─► city_month                                                          21,231 rows
        └─► airline_city_month                                                  49,801 rows
```

Measured cost (`reports/summary.json`, `reconstruction.fact.seconds` and
`reconstruction.panel.seconds`): about **11 s** for the fact table and the two
city projections, about **8 s** for the panel, on a 16 GB machine. The
scan goes year by year as a rule of the brief, not because it is slow: a single
scan of the fourteen partitions with a wide `GROUP BY` is the form that makes the
machine swap.

The unit of the scan is the **calendar year of the flight**, not the directory
`year=YYYY` (ADR-0016). The directory is the year of the source file and the column
`year` comes from `flight_date`: the two diverge in 2,702 rows, and grouping inside
the directory and concatenating emitted the same cell twice (844 rows over
422 keys in the fact table and 866 rows over 433 keys in the panel), with equal
counts and different medians, because each copy computed its own over part of the
flights. `year_source_sql()` (`src/airline_delays/fact/build.py`) selects
`WHERE year = <target>` over the whole tree (the row-group statistics of the
parquet prune the rest, and the cost does not change), `build_fact()` asserts uniqueness
on output and `src/airline_delays/panel/build.py` on input.

The additivity test (`TestAdditivity`, in `tests/test_fact.py`) and the view
`v_check_additivity` in `sql/views.sql` close the loop from both sides: the sum
of the projection has to match the direct count made over the flights. On the full
dataset the view returns **zero rows**.

### What the fact table carries

87 columns: the eight keys, the flight counts (`flights` = realised +
cancelled = the article's `f`), the symmetric departure and arrival families
(observations, delays above 0/15/30/60 minutes, early operations, outliers, sums
of minutes in three conventions), scheduled and actual block with the sum of
squares (so that the standard deviation comes out exact at any grain), in-flight
recovery, block buffer, the seven categories of ADR-0005 plus the three sets of the
article, the cancellation reasons, **24 hourly counts** and the flags for
group entry to and exit from the route.

The 24 hourly columns are what makes it possible to recompute `peak_hour_share`,
`hhi_hours` and `sh_night` at any grain without going back to the flights. They stay in the
fact table and are discarded in the projections: `slim()`
(`src/airline_delays/fact/build.py`) removes them and rounds the floats, because the
information has already been taken out of them.

Order statistics (median, p90) are **not** in the fact table: medians do not
add up. They are computed directly from the flights at the route-month grain, inside the same
scan, and that is why the ADR-0012 convention is a parameter of
`build_fact()` and not an implicit decision.

## 2. The parameter that changes everything: `empty_actual_means_on_time` (ADR-0012)

In the 2000-2009 files a `REALIZADO` flight without an occurrence comes with **empty** actual
times. Measured by year on the whole dataset
(`data/analysis/manifest.json`, block `missing_actual_by_year`):

| year | realised in the universe | without actual arrival | % |
|---|---|---|---|
| 2000 | 586,936 | 470,203 | 80.1% |
| 2001 | 610,641 | 462,878 | 75.8% |
| 2002 | 564,304 | 433,876 | 76.9% |
| 2003 | 431,583 | 332,352 | 77.0% |
| 2004 | 456,264 | 345,888 | 75.8% |
| 2005 | 476,185 | 337,936 | 71.0% |
| 2006 | 493,852 | 339,683 | 68.8% |
| 2007 | 513,069 | 303,498 | 59.2% |
| 2008 | 600,120 | 420,909 | 70.1% |
| 2009 | 673,843 | 521,945 | 77.5% |
| 2010 | 789,378 | 112 | 0.01% |
| 2011 | 898,834 | 145 | 0.02% |
| 2012 | 942,585 | 115 | 0.01% |
| 2013 | 894,592 | 11 | 0.001% |

The break in 2010 is the change of layout, not of on-time performance.

The article's estimation panel adopts the reading "empty = on time" (ADR-0012);
the staging of this repository keeps the field null, and the reading lives in the layer
that declares which convention it uses.

**What the flag does, exactly.** It imputes nothing in the fact table, which carries
the two counts side by side: `arr_delay_obs` (an actual time exists) and
`arr_missing_actual` (realised, without an actual time, with a scheduled one). The flag chooses
the **denominator** of the proportions and of the means, in `delay_denominator()`
(`src/airline_delays/fact/projections.py`):

- `True` → `arr_delay_obs + arr_missing_actual`. The flight without an occurrence enters the
  denominator and not the numerator, which is exactly "operated on time".
- `False` → `arr_delay_obs`. Absence is not data.

**What it does not do.** It changes no delay count and no sum of
minutes: a flight imputed at 0 minutes is not "above 0" and adds zero. This
is fixed by a test (`test_the_flag_does_not_move_a_single_delayed_count`,
in `tests/test_fact.py`), and it is the reason why the fact table can be neutral with
respect to the convention.

**Practical consequence.** Under `False`, the arrival delay rates of
2000-2009 are computed over the 20-40% of realised flights that had an
occurrence (a sample selected precisely for having had an occurrence) and
come out far above the published ones. It is not a better number; it is another question. The
reconstruction panel uses `True`, the convention of the article's estimation panel,
and the value in force travels with the table in the column `empty_actual_means_on_time` and
in the manifest (`data/analysis/manifest.json`). The prediction layer reads the empty
field through ADR-0017, which supersedes the prediction half of ADR-0012
(`docs/notes/prediction.md`).

## 3. Sign of the delay and truncation (ADR-0008)

This repository keeps early operations negative: a flight that arrives early has a
delay below zero, and the mean of minutes sees it that way.

For threshold counts this is irrelevant (`max(x,0) > 15` and `x > 15` are the
same test), so `fl_odel`, `fsc_prdelarr` and all the `sh_*` are equal under
both conventions. For sums of minutes it is not, and the panel publishes both:
`fsc_minsarr` signed and `fsc_minsarr_trunc` truncated at zero, likewise for
departure. The outlier cut-off is 313.25 minutes by ADR-0008, applied only to the
sums and to the absolute value of the delay (ADR-0015): the `*_outliers` counts
stay alongside so that any mean can be redone with or without them.

## 4. Groups, classes and the article's sets

`data/external/groups.csv` is the table dated to the month (ADR-0003). Two things that
look like a detail and are not:

**The class follows the absorbing group.** Pantanal inside TAM is FSC from
2009-12; Trip and Total inside Azul are LCC from 2012-05. The table already
encodes this, one row per period, and nothing downstream needs a special case.

**A carrier without a label is `other`, never null** (ADR-0011). They are 11,114 flights of the
universe, almost all foreign. Discarding them would silently shrink the
denominator of every share; calling them "regional" would be a claim about a
business model that nobody has verified. The `group` falls back to the ICAO code itself,
so they remain distinguishable competitors in the HHI.

**The article's sets are not the classes.** The article uses four groups as
FSC (TAM, Varig, Transbrasil, Vasp) and ADR-0003 also classifies Avianca
Brasil as FSC; the article's "LCC" is the Gol and Azul groups, and the LCC class
includes Webjet while independent. Both versions are computed and both
are published: `fscc_*`/`lccclass_*` by the class, `fsc_*`/`lccfu_*` by the
article's set (ADR-0013). Neither was adjusted to the other, and section 6
says which of the two is that of the article's estimation panel.

## 5. The new families

**Market structure.** `n_groups`, `hhi_flights` (Σ s² over the share of
flights), `sh_leader`, `sh_flights_{fsc,lcc,regional,other}`, `n_entries`,
`n_exits`, `entry_lcc`. The HHI is always **recomputed** at the target grain, never
averaged: `src/airline_delays/schema/columns.py` marks the rule and the test
`test_a_proportion_is_never_declared_additive` enforces it.

The article's passenger HHI (`rthhi`, `maxcthhi`, `gmchhi`) does not come out of the VRA,
which is an operations file without traffic. The columns exist and are entirely
null; the flight-based versions go alongside under another name (`rthhi_flights`, …).
`passenger_weighted_hhi()` (`src/airline_delays/definitions/concentration.py`)
is the function with the right signature that returns `None` until ANAC's statistical
data are collected. The names `gmchhi` and `maxcthhi` have a documented
antecedent from 2013: the author's undergraduate monograph already combined the two
ends of the route by a geometric mean **weighted** by the planned flights
of each end, whereas here the mean is the unweighted one; see
`docs/notes/monograph-2013.md` section 3.

**Congestion (ADR-0007).** `data/external/capacity.csv` has **one**
airport, and one row is not a panel: `prcongested` stays null and declared as
not reproduced. The internal proxy is what can be computed today: within a node
and a **year**, take the distribution of movements per day-hour and call
congested every day-hour at or above the p90 of that distribution. Two
properties matter. The threshold is relative to the scale of the airport itself, so
Congonhas is not congested merely for being large; and the threshold is fixed within the year, so
a month can have more or less than 10% of congested hours, which is precisely
the signal. The unit is the **movement** (departure at the origin + arrival at the destination),
over **scheduled** times, which makes it knowable on the day before and free of
leakage for the prediction layer.

**Hub.** The article uses Infraero's share of connecting passengers, which
is not public. The substitute is structural: the city is a hub *of a group* when
the group has ≥ 20% of its movements **and** that share is ≥ 2× the group's
share of the system in the same month, with a floor of 100 movements in the city-month and 30 of
the group itself. The floor is what separates measurement from noise: without it, the ratio promotes
a regional carrier with four monthly movements in a small city above Gol in
Rio de Janeiro.

**Context outside the universe.** `n_rows_all`, `n_extra` (DI 1 and 2), `n_return`
(DI 3), `n_intl_leg`, `n_cargo`, `n_postal`, `n_off_universe`. The universe is a
filter, not a fact about the world: those flights occupy the same runway at the same
hour and therefore enter the panel as context, without ever entering `f`.

## 6. The two panels: the same definitions

There are two route-month panels in `data/analysis/`, and they are different
products:

| | reconstruction panel | the article's estimation panel |
|---|---|---|
| file | `panel_route_month.parquet` | `article_panel_route_month.parquet` |
| origin | the 168 CSV files of the VRA, through the pipeline of this note | the authors' final dataset (December 2015), curated by `airline-delays article-panel` (ADR-0020) |
| route-months × columns | 31,313 × 228 | 24,589 × 52 |
| routes, months | 310, 168 (2000-01 to 2013-12) | 209, 144 (2002-01 to 2013-12) |
| role | the extended open dataset and the input of the predictor | the input of `airline-delays estimate` (`docs/notes/replication.md`) |
| key in `reports/summary.json` | `reconstruction.panel` | `article_panel` |

What links them is **the same definitions**, recorded in `DECISIONS.md` and
re-established by the article's first author: the flight universe (ADR-0002), the
node map (ADR-0001), the carrier sets (ADR-0003 with ADR-0013), the
taxonomy of causes (ADR-0005), the sign and the cut-off of the delay (ADR-0008 with
ADR-0015) and the reading of the empty actual time (ADR-0012). The reconstruction panel
carries the last one as a column, `empty_actual_means_on_time = 1` in every
row (`tests/test_panel.py`,
`test_the_convention_travels_with_the_table`).

**The article's columns with the same name.** The counts (`f`, `fl_can`,
`fl_odel`, `fl_ddel`, `dailyfl`, `ndays`, `prcanc`), the six regressands
(`fsc_oddsarr`, `fsc_minsarr`, `fsc_minsp15arr` and the three for departure) with the
proportions `fsc_prdelarr`/`fsc_prdeldep`, the three cause shares
(`prwheather`, `princident`, `pr_connc`), the low-cost dummies (`lcc`,
`olccfu`, `dlccfu`, `maxalccfu`) and the presence ones (`pres_glo`, `pres_azu`,
`pres_tam`) exist in both panels under the same name and the same definition;
`docs/dictionary.md` has the two layers, `panel` and `article_panel`, one
below the other. `rthhi`, `maxcthhi` and `gmchhi` exist in both, but in the
reconstruction panel they are entirely null (section 5); likewise `prcongested` (ADR-0007).

**The columns of the estimation contract (`REQUIRED_COLUMNS`) that the
reconstruction panel does not carry with a value** are the list
`reconstruction.article_columns_missing` of `reports/summary.json`: `cshare`,
`dailyflcong`, `dailyflncong`, `maxprdel`, `rthhi`, `maxcthhi` and the seven
instruments `h1_maxcthhi`, `h2_maxcthhi`, `h3_maxcthhi`, `lnh1_maxcthhi`,
`l1h1_maxcthhi`, `l1h2_maxcthhi`, `h2_rthhi`. The two HHIs and the instruments
await ANAC's statistical data (`docs/data-availability.md`, source 3);
`dailyflcong`/`dailyflncong` await the capacity declarations (source 6);
`cshare` would await a codeshare table by route-month; for `maxprdel` the
panel carries `maxprdel_proxy`, under another name, because the article's exact
definition was not recovered (`docs/dictionary.md`). The keys and the geography
(`od`, `o`, `d`, `o_region`, `d_region`, `o_uf`, `d_uf`, `km`) have other
names in the reconstruction panel (`route`, `origin_node`, `dest_node`, `distance_km`), and
`pres_web` is not published in it.

**`fsc_*` and `fscc_*` are a definitional fact, not a fitting choice.** The
`fsc_*` of both panels uses the article's carrier set: TAM, Varig
until 2007-03, Transbrasil and Vasp (ADR-0013); `fscc_*`, only in the reconstruction panel, is the
variant by the FSC class of ADR-0003, which includes Avianca Brasil. Whoever
compares an `fsc_*` column between the two panels compares the same definition
over two readings of the same raw files, collected on different dates
(the authors' dataset in 2015, today's VRA on 2026-09-05,
`data/raw/manifest.json`).

## 7. How to reproduce

```bash
uv run airline-delays reference    # validates data/external: provenance row by row and the ADR sets
uv run airline-delays fact         # fact table + city-month + airline-city-month        (~11 s)
uv run airline-delays panel        # reconstruction route-month panel, parquet and csv.gz (~8 s)
uv run airline-delays dictionary   # docs/dictionary.md, generated from the registry
uv run airline-delays datapackage  # datapackage.json (Frictionless v2), likewise
```

`just fact` and `just panel` wrap the same commands; `just panel` already
regenerates the dictionary and the datapackage. The tables in `data/analysis/` are
versioned (ADR-0014) together with the manifests that say how to rebuild them, and
`just check-analysis` fails when a committed table no longer corresponds
to the code; see [`data/analysis/README.md`](../../data/analysis/README.md).
