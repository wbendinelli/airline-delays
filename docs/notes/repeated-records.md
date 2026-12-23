# Records equal in every field in the VRA files

What this note measures: how many records of ANAC's monthly files are equal in every
field, where they are, and what counting each of them once would move. It is the
evidence for ADR-0034, which was decided on it the same day: staging now keeps a record
repeated in every raw field once. Everything below describes the state before that rule.

Every number is in `reports/repeated_records.json`, written by
`scripts/measure_repeated_records.py`; the keys are named section by section. The
measurement is of 2026-12-23, on the raw files of `data/raw/manifest.json`.

A **repeat** is every copy of a record after the first. "As it is" is the reconstruction
panel as it was before the rule. "Once" is the same panel built by the same code from the same rows
with each record counted once, where records are compared as typed. ADR-0034 compares the
raw fields instead, so it keeps the 240 records of section 2 that are equal only once
typed. The script reads the raw files, where nothing is ever dropped, so it gives these
numbers after the rule as well. It stops unless the raw rows without the repeats of
ADR-0034 are those of `data/staged/`.

## 1. The article's panel

Keys: `against_the_article_panel`.

The article's estimation panel carries flight counts under the same definition as the
reconstruction panel, so the two can be set side by side where a repeat falls. 948 of
its 24,589 route-months hold one. The table counts, for the scheduled flights `f`, which
reading the article's count equals (`flights_split`).

| Months | Route-months with a repeat | Article equals the panel as it is | Article equals it with repeats once | Equals neither |
|---|---|---|---|---|
| 2002 to 2008 | 159 | 143 | 4 | 12 |
| 2009-03, 2009-12 and 2010-01 | 418 | 1 | 394 | 23 |
| the other months of 2009 to 2011 | 331 | 62 | 219 | 50 |
| 2013 | 40 | 37 | 0 | 3 |

In the three months that hold most of the repeats the article's count is the one without
them. In 2002 to 2008, and in 2013, it is mostly the one with them. So neither reading
is the article's in every month: its panel was not built from these files as they stand
today, and it was not built by counting every repeated record once either. The form of a
repeat does not separate the two cases: those of 2009-03 and of 2002 to 2004 are mostly
across two files, and those of 2009-12 and of 2013-12 are inside one (`where.by_month`).
A base read from other copies of the files would look like this. The repository holds no
copy of the files the authors read, so the reason is not measured.

Months that show the two patterns (`flights_by_month`; all the months are there):

| Month | Route-months with a repeat | Equal as it is | Equal once | Neither | Flights, article | Flights, as it is | Flights, once |
|---|---|---|---|---|---|---|---|
| 2009-02 | 17 | 0 | 16 | 1 | 8,400 | 8,475 | 8,399 |
| 2009-03 | 185 | 0 | 181 | 4 | 43,912 | 48,051 | 43,771 |
| 2009-04 | 10 | 0 | 9 | 1 | 4,549 | 4,585 | 4,523 |
| 2009-12 | 54 | 0 | 51 | 3 | 30,395 | 36,213 | 30,296 |
| 2010-01 | 179 | 1 | 162 | 16 | 49,511 | 55,713 | 49,360 |
| 2010-03 | 16 | 15 | 0 | 1 | 4,449 | 4,430 | 4,413 |
| 2010-07 | 92 | 1 | 84 | 7 | 40,109 | 40,089 | 39,910 |
| 2010-10 | 57 | 4 | 46 | 7 | 27,861 | 27,821 | 27,729 |
| 2011-06 | 31 | 5 | 21 | 5 | 20,167 | 20,036 | 20,002 |
| 2013-12 | 37 | 37 | 0 | 0 | 15,154 | 15,154 | 15,091 |

Where no repeat falls, the two panels have the same count in 21,908 of 23,603
route-months (`flights_equal_where_no_repeat`), so a count that equals neither reading
is not peculiar to the repeats.

The other shared variables say the same in the three months (`variables`; the gap is the
absolute difference from the article's value):

| Variable | Route-months | Closer once | Further once | Mean gap, as it is | Mean gap, once |
|---|---|---|---|---|---|
| `f` | 418 | 415 | 3 | 38.66 | 0.9354 |
| `fl_can` | 418 | 184 | 4 | 2.9904 | 0.4928 |
| `fl_odel` | 418 | 302 | 8 | 12.41 | 0.6866 |
| `fl_ddel` | 418 | 304 | 7 | 15.26 | 3.3421 |
| `prcanc` | 418 | 326 | 5 | 0.0066 | 0.0003 |
| `fsc_prdelarr` | 372 | 330 | 15 | 0.0505 | 0.0041 |
| `fsc_oddsarr` | 351 | 330 | 14 | 0.3339 | 0.0376 |
| `fsc_minsarr` | 418 | 308 | 50 | 1.6995 | 0.7060 |
| `fsc_minsp15arr` | 418 | 332 | 20 | 1.1823 | 0.1344 |
| `fsc_prdeldep` | 372 | 338 | 9 | 0.0518 | 0.0032 |
| `fsc_oddsdep` | 354 | 338 | 9 | 0.3365 | 0.0314 |
| `prwheather` | 418 | 402 | 5 | 0.0260 | 0.0003 |
| `princident` | 418 | 282 | 2 | 0.0024 | 0.0000 |
| `pr_connc` | 418 | 293 | 2 | 0.0028 | 0.0000 |

In every other month together the two readings are about as far from the article:

| Variable | Route-months | Closer once | Further once | Mean gap, as it is | Mean gap, once |
|---|---|---|---|---|---|
| `f` | 530 | 232 | 291 | 5.9566 | 5.8962 |
| `fl_can` | 530 | 46 | 29 | 1.5415 | 1.4528 |
| `fl_odel` | 530 | 135 | 53 | 2.2170 | 2.0321 |
| `fl_ddel` | 530 | 176 | 34 | 6.2943 | 5.9472 |
| `prcanc` | 530 | 239 | 242 | 0.0015 | 0.0013 |
| `fsc_prdelarr` | 494 | 55 | 83 | 0.0101 | 0.0103 |
| `fsc_oddsarr` | 483 | 55 | 83 | 0.0586 | 0.0595 |
| `fsc_minsarr` | 530 | 237 | 193 | 0.5574 | 0.5516 |
| `fsc_minsp15arr` | 530 | 217 | 211 | 0.4880 | 0.4860 |
| `fsc_prdeldep` | 494 | 62 | 76 | 0.0075 | 0.0076 |
| `fsc_oddsdep` | 484 | 62 | 76 | 0.0425 | 0.0429 |
| `prwheather` | 530 | 290 | 231 | 0.0027 | 0.0019 |
| `princident` | 530 | 176 | 181 | 0.0002 | 0.0002 |
| `pr_connc` | 530 | 236 | 211 | 0.0014 | 0.0013 |

The low-cost and presence flags have the same names in the two panels and another source
in the article, ticket sales, so they are not compared.

This section compares the two panels value by value. ADR-0020 (3) relates them by their
definitions, "not by a verification", and its item (4) retired the agreement rates that
earlier versions published. The comparison here answers one question about the source
files and is not a score of the reconstruction.

## 2. Where they are

Keys: `where`. The raw columns count lines equal in every raw field
(`raw_lines_by_file_year`), by the year of the file. The typed columns count rows of
`data/staged/` equal in every column (`by_year`), by the year of the flight.

| Year | Raw lines, inside one file | Raw lines, across files of the year | Typed records | In `universe_repl` | In `universe_ml` |
|---|---|---|---|---|---|
| 2000 | 53 | 94 | 147 | 76 | 71 |
| 2001 | 176 | 78 | 183 | 35 | 35 |
| 2002 | 391 | 118 | 111 | 79 | 71 |
| 2003 | 159 | 95 | 154 | 75 | 63 |
| 2004 | 52 | 37 | 87 | 63 | 59 |
| 2005 | 109 | 7 | 97 | 10 | 7 |
| 2006 | 27 | 7 | 30 | 1 | 1 |
| 2007 | 66 | 21 | 86 | 12 | 12 |
| 2008 | 194 | 13 | 95 | 4 | 1 |
| 2009 | 8,769 | 7,718 | 16,403 | 12,797 | 12,373 |
| 2010 | 15,097 | 0 | 15,158 | 9,921 | 7,546 |
| 2011 | 391 | 0 | 405 | 108 | 90 |
| 2012 | 61 | 0 | 66 | 2 | 2 |
| 2013 | 106 | 0 | 115 | 82 | 81 |

The 13,652,322 staged rows hold 34,233 repeats, 23,265 of them in the replication
universe and 20,412 in the prediction universe (`total`). 1,096 have no date and belong
to neither universe (`without_a_date`); they are not in the table. 240 are equal once
typed and differ in a raw field that staging does not keep or reads as empty. 154 raw
lines appear in files of two years.

The months of the universe with more than 60 repeats (`largest_months_of_the_universe`):

| Month | Records of the universe | Repeats | Share |
|---|---|---|---|
| 2009-02 | 54,162 | 78 | 0.1% |
| 2009-03 | 66,145 | 5,845 | 8.8% |
| 2009-04 | 59,770 | 64 | 0.1% |
| 2009-12 | 77,545 | 6,798 | 8.8% |
| 2010-01 | 77,892 | 9,390 | 12.1% |
| 2010-07 | 73,907 | 225 | 0.3% |
| 2010-10 | 77,148 | 125 | 0.2% |
| 2013-12 | 84,545 | 72 | 0.1% |

Three months hold 22,033 of the 23,265. In 2009-12 one airline, TAM, has 6,756 of the
6,798, and one record of it is there 7 times; in the other two months the repeats are
spread over the airlines (`three_months_by_airline`). They come in two forms.

- **Inside one file.** `VRA_200912.csv` holds 8,415 repeats in 101,506 lines, and
  `VRA_2010_01.csv` 14,206 in 104,214 (`raw_lines_by_file`).
- **Across two files.** 7,707 records are in both `VRA_20092.csv` and
  `VRA_20093.csv`, and 7,703 of them are flights of March: the February file
  carries them too (`pairs_of_files`).

Of the records with a date that are in exactly two files, 8,045 belong to the month of
the later file, 116 to the month of the earlier one and 2 to neither. In the replication
universe all 6,057 belong to the later file (`across_two_files_by_month_of_the_record`).
The pairs are mostly neighbouring months; a few join the same month of two years.

## 3. What would move in the reconstruction panel

Keys: `reconstruction_panel`. 1,080 of 31,313 route-months would hold fewer flights,
17,636 fewer in all out of 7,163,359 (routes between the 27 nodes). No route-month would
disappear. The median and the largest are over the route-months that move, in absolute
value.

| Column | Route-months that move | Median change | Largest change |
|---|---|---|---|
| `flights`, fewer | 1,080 | 2 | 527 |
| `flights`, as a share of the count | 1,080 | 0.0127 | 0.5425 |
| `fsc_prdelarr` | 577 | 0.0063 | 0.2022 |
| `fsc_oddsarr` | 577 | 0.0903 | 1.3715 |
| `rthhi_flights` | 940 | 0.00110 | 0.24690 |
| `maxcthhi_flights` | 5,219 | 0.00012 | 0.04570 |
| `gmchhi_flights` | 7,618 | 0.00006 | 0.04561 |

The largest share is `MRSP-SBEG` in 2009-12: 553 flights as it is, 253 once.
`fsc_prdelarr` is the share of late arrivals of the full-service carriers and
`fsc_oddsarr` its log-odds, the article's main regressand. It moves in fewer
route-months than the count: a share can stay where it was when its count falls, and a
repeat of another carrier's flight does not enter it. No log-odds would appear or
disappear (`defined_in_one_only`).

The three concentration measures in the table are built from flights. The two of a city
move in more route-months than the count does, because a city's flights enter every
route that touches it. The article's `rthhi`, `maxcthhi` and `gmchhi` are built from
paid passengers, a separate source. The reconstruction panel carries them empty, so a
repeat of the VRA does not move them.

## 4. What is built from the staged flights

These would be written again if a record were counted once; `docs/architecture.md` has
the table of what each stage reads.

| Stage | What it would write again |
|---|---|
| staging or fact, wherever the rule were placed | `data/staged/` if in staging; `data/analysis/fact_group_route_month.parquet`, `city_month.parquet`, `airline_city_month.parquet` |
| panel | `data/analysis/panel_route_month.parquet` and `.csv.gz` |
| prediction | `data/derived/ml/`, every score under `reports/prediction/`, and `reports/prediction/null_actual_by_carrier.csv` |
| event study | `reports/extensions/`, read from the reconstruction panel and the fact table |
| exhibits | `reports/exhibits/delay_by_year.json` from the fact table, and the two of the predictor |
| reporting | `reports/summary.json`, `datapackage.json`, and the pages that quote them |
| tests | `tests/fixtures/vra_sample.parquet`, cut from the staged rows, and the expected values computed on it |

None of the article's tables depends on them. Tables 2-7, their variants of Appendix E
and the theory read the article's estimation panel or its published values, and that
panel is not built by this pipeline.

## 5. The predictor

Keys: `predictor`. 23,273 of the 10,200,560 rows of the modelling table are equal to
another in every column but `leg_index`. The table counts the rows that enter a fit,
those with a value of `late15_arr` (`folds_rows_with_a_target`).

| Test year | Train | Validation | Test |
|---|---|---|---|
| 2006 | 194 of 1,383,718 | 7 of 455,094 | 0 of 465,175 |
| 2007 | 201 of 1,838,812 | 0 of 465,175 | 5 of 477,330 |
| 2008 | 201 of 2,303,987 | 5 of 477,330 | 0 of 574,534 |
| 2009 | 206 of 2,781,317 | 0 of 574,534 | 12,196 of 665,407 |
| 2010 | 206 of 3,355,851 | 12,196 of 665,407 | 7,492 of 796,359 |
| 2011 | 12,402 of 4,021,258 | 7,492 of 796,359 | 84 of 898,116 |
| 2012 | 19,894 of 4,817,617 | 84 of 898,116 | 2 of 942,102 |
| 2013 | 19,978 of 5,715,733 | 2 of 942,102 | 81 of 893,670 |
| 2012 and 2013, fixed split | 19,894 of 4,817,617 | 84 of 898,116 | 83 of 1,835,772 |

The copies of a record have the same date, so they fall in the same part of a fold, and
none is both a training and a test row. Nothing was fitted, so what the repeats do to a
score was not measured here. After the rule the run was made:
`reports/prediction/run_comparison.md`, section 2.

## 6. What this note cannot say

- Why the files hold these records, or which copies of the files the authors read.
- Whether two records equal in every field are one flight. The files carry no
  record number and no aircraft registration that could tell.
- What a score of the predictor or the event study would be with each record
  counted once: neither was run for this note. Both were run after the rule of
  ADR-0034 (`reports/prediction/run_comparison.md`,
  `reports/extensions/entry_event_study.md`).

## How to reproduce

`uv run python scripts/measure_repeated_records.py`. It needs `data/raw/` and
`data/staged/`, which are not in git, and works in a temporary folder.
