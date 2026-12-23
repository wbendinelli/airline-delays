# VRA staging: raw layouts, field mapping and cleaning decisions

This note describes what ANAC's raw files really are, year by year, and what
`src/airline_delays/staging/build.py` does with each field. All the numbers were
measured on the downloaded files, not estimated; the exact count per year is in
`data/staged/manifest.json`.

Source: `https://siros.anac.gov.br/siros/registros/diversos/vra/{year}/`, an IIS
directory listing. The listing is the authority on which files exist:
`airline-delays fetch` reads the index and falls back on the known name patterns
only if the index does not open.

## 1. Two layouts, not one

Measured with `airline-delays layouts` (which runs `inspect_file()`, from
`src/airline_delays/ingest/layouts.py`, on the first file of each year). **It is
not 12 or 17 columns across the whole series: it is 12 up to 2009 and 20 from
2010 onwards.**

| Years | Internal name | Columns | Separator | Encoding | Line ending | Quotes | Justification |
|---|---|---|---|---|---|---|---|
| 2000-2009 | `legacy_12col` | 12 | comma | latin-1 | CRLF | none | 2-letter code |
| 2010-2013 | `wide_20col` | 20 | semicolon | UTF-8 | LF | none | free text |

Name pattern: `VRA_{year}{month}` without a leading zero up to 2009
(`VRA_20071.csv`, `VRA_200712.csv`); `VRA_{year}_{MM}` from 2010 onwards
(`VRA_2010_01.csv`). Twelve files per year, 168 in total, with no gap.

### 1.1 Old layout (2000-2009), literal header

```
ICAO Empresa Aérea,Número Voo,Código Autorização (DI),Código Tipo Linha,
ICAO Aeródromo Origem,ICAO Aeródromoo Destino,Partida Prevista,Partida Real,
Chegada Prevista,Chegada Real,Situação Voo,Código Justificativa
```

The typo "Aeródromoo" is in ANAC's file and is preserved in
`LAYOUT_LEGACY.columns` (`src/airline_delays/ingest/layouts.py`): renaming it
here would hide what the file is.
The DI field is called "Código Autorização (DI)" (Authorisation Code (DI)), not
"Código DI" (DI Code).

### 1.2 New layout (2010-2013), literal header

```
Sigla ICAO Empresa Aérea;Empresa Aérea;Número Voo;Código DI;Código Tipo Linha;
Modelo Equipamento;Número de Assentos;Sigla ICAO Aeroporto Origem;
Descrição Aeroporto Origem;Partida Prevista;Partida Real;
Sigla ICAO Aeroporto Destino;Descrição Aeroporto Destino;Chegada Prevista;
Chegada Real;Situação Voo;Justificativa;Referência;Situação Partida;Situação Chegada
```

There are **20** fields, not the 19 that ANAC's metadata page lists: there is a
`Referência` column (the flight date in ISO) that the official table does not
document.

**The order of the columns changes between the two layouts.** In the new layout
the destination airport sits *between* the departure times and the arrival times.
A positional read with the old order would put a time inside `dest_icao` without
any error. That is why
`TestWideLayout::test_the_column_order_of_this_layout_is_respected`, in
`tests/test_staging.py`, requires more than 99% of the ICAO codes to have four
letters.

### 1.3 Measured quirks

* **No quotes anywhere.** Airline names with a comma ("AMERICAN AIRLINES,
  INC.") exist only in the new layout, where the separator is `;`. There is no
  quoted field in either of the two layouts, and the read runs with `quote=''`.
* **No decimal separator.** No numeric field with decimal places; there is no
  decimal comma to handle.
* **No leftover separator at the end of the line.** The histogram of field
  counts per line has a single value in each layout (12 and 20).
* **The line ending changes with the layout**: CRLF in 2000-2009, LF in
  2010-2013. Measured with `airline-delays layouts`, not presumed: the first
  version of this note declared CRLF for both and was wrong.
* **Dates** in `DD/MM/YYYY HH:MM` in both layouts, Brasília time, without
  seconds and without a time zone.
* **Wrong year at the source.** There are timestamps with the year mistyped (for
  example `2088` in place of `2002` in ARG flights in August 2002). They are
  ANAC's errors, not the parser's: the scheduled time is right and the actual
  one comes with the year swapped. No row is dropped because of this; the
  resulting delay is absurd and is a problem for the downstream outlier filter
  (ADR-0008), not for staging.

## 2. Field-by-field mapping

| Staged column | Old layout | New layout | Transformation |
|---|---|---|---|
| `airline` | col. 1 | col. 1 | `upper(trim(x))`, empty becomes null |
| `flight_number` | col. 2 | col. 3 | `TRY_CAST` to integer; leading zeros of the new layout are dropped; non-numeric becomes null |
| `di` | col. 3 | col. 4 | digit becomes integer; `A`→10, `B`→11; anything else becomes null |
| `line_type` | col. 4 | col. 5 | `upper(trim(x))`; `NA`, `N/A`, `N/I`, `NI` and empty become null |
| `origin_icao` | col. 5 | col. 8 | `upper(trim(x))` |
| `dest_icao` | col. 6 | **col. 12** | `upper(trim(x))` |
| `sched_dep` | col. 7 | col. 10 | `try_strptime(x, '%d/%m/%Y %H:%M')` |
| `actual_dep` | col. 8 | col. 11 | same |
| `sched_arr` | col. 9 | col. 14 | same |
| `actual_arr` | col. 10 | col. 15 | same |
| `status` | col. 11 | col. 16 | `REALIZADO`→`realized`, `CANCELADO`→`cancelled`, rest→`other` |
| `cause_code` | col. 12 | col. 17 | old: code validated against `^[A-Z]{2}$`; new: free text mapped back to the code |

Fields of the new layout that do **not** enter staged: `Empresa Aérea` (name),
`Modelo Equipamento`, `Número de Assentos`, the two `Descrição Aeroporto`,
`Referência`, `Situação Partida` and `Situação Chegada`. The last two are delay
bands already classified by ANAC; keeping them would invite the use of the
agency's classification instead of the project's declared definition, and they do
not exist before 2010, which would break the series. `Modelo Equipamento` and
`Número de Assentos` are natural candidates for a future extension (2010+ only).

`group` and `class` come from `data/external/groups.csv` (ADR-0003), by interval
dated to the month. The table carries `start`/`end` in the format `YYYY-MM`; the
join compares `YYYYMM` keys, not dates. A `TRY_CAST` to `DATE` would nullify
every `"2007-03"` and the interval test would become "always true", duplicating
each flight of an airline that changed group. `_register_groups` refuses the
table if two intervals of the same airline overlap, instead of widening the
join. Changes checked in the output: Varig→Gol in 2007-04, Webjet→Gol in
2011-11, Trip→Azul in 2012-05. 1,532,111 rows are left with a null `group`:
airlines outside the table, mostly foreign.

Derived columns: `flight_date` (date of the scheduled departure, with a fallback
to the actual departure), `year`, `month`, `ym`, `origin_node`, `dest_node`,
`route` (ADR-0001), `dep_delay_min`, `arr_delay_min` (ADR-0008),
`sched_block_min`, `actual_block_min`, `dep_hour`, `arr_hour`, `dow`,
`universe_repl`, `universe_ml`, `is_realized` (ADR-0002). The definition of each
one is in `src/airline_delays/schema/columns.py`.

## 3. Justification: code in 2000-2009, text in 2010-2013

This is the layout difference that is most expensive to discover and easiest to
ignore.

Up to 2009 the field carries the two-letter code of IAC 1504 directly (`RA`,
`AR`, `XS`) or the literal `N/A` when the flight was operated without an
occurrence. From 2010 onwards the same field carries the **description in
full**: `CONEXÃO DE AERONAVE` (aircraft connection),
`AEROPORTO COM RESTRIÇÕES OPERACIONAIS` (airport with operational restrictions),
`ATRASOS NÃO ESPECÍFICOS, OUTROS` (non-specific delays, others).

`src/airline_delays/staging/clean.py` remaps the text to the code with the table
of annex 2 of IAC 1504 (`IAC1504_CODES`, 49 codes transcribed from ANAC's PDF).
The comparison is made on a normalised key (accents removed, everything in upper
case, any sequence of punctuation or space collapsed into one space) because the
punctuation of the file differs from that of the PDF (a comma where the PDF has
a dash, for example). The normalisation exists in two forms, `normalise_text`
(Python) and `normalise_text_sql` (DuckDB); staging uses the SQL one so as not
to make ten million rows cross the Python boundary, and a test requires the two
to agree on all 49 texts.

**One text is ambiguous**: `AUTORIZADO` (authorised) is the description of two
codes, `OA` (authorised delay) and `XB` (authorised cancellation). The
disambiguation is by flight status: cancelled → `XB`, otherwise → `OA`. It is a
decision, not a deduction; it is isolated in `AMBIGUOUS_CAUSE_TEXTS` so that it
can be revised.

Measured coverage: **all** the distinct texts found in 2010-2013 map to an IAC
1504 code. No row was left without a code for lack of a match.

## 4. Cleaning decisions, with counts

Counts measured over the 168 raw files (2000-2013).

| Decision | Effect | Rows affected |
|---|---|---|
| `DI` outside `0-9`, `A`, `B` (`O`, `NA`, `?`, `I`, `C`, `D`, `E`, `U`, `S`) becomes null | `di` null, outside the replication universe | ~105 in the old layout |
| `A`→10, `B`→11 | keeps the value instead of losing it | 1,502 + 2,277 in the old layout |
| `line_type` equal to `NA`/`N/A`/`N/I` becomes null | outside the universe | 582 in the old layout |
| `line_type` with a digit or letter outside the IAC (`0`,`1`,`3`,`4`,`5`,`6`,`8`,`9`,`S`) is kept as it came | does not invent a value; stays outside the universe because it is not N/R/E | ~41 in the old layout |
| `Código Justificativa` = `N/A` becomes null | distinguishes "no occurrence" from "unknown occurrence" | ~5.8 million in the old layout |
| `Código Justificativa` that is not two letters (`00`, `M`, `X0`, `30`, …) becomes null | same | ~1,220 in the old layout |
| Timestamp that does not parse becomes null | a delay built on it is also null | check `rows_without_flight_date` in the manifest |
| `flight_date` uses the scheduled departure, with a fallback to the actual departure | rows without a scheduled departure (DI 7 and 9, mostly) do not lose the date | see manifest |
| A record equal to an earlier one in every raw field is dropped (ADR-0034, section 4.3) | one record is one flight | 33,993 |
| No airport is dropped | international flights and aerodromes outside the capitals stay in the dataset | n/a |
| No outlier is cut in staging | the cut is a decision of the analysis layer (ADR-0008) | n/a |

### 4.1 The finding that most affects interpretation: empty actual time in the old layout

In 2002, of the 785,448 flights with status `REALIZADO`, only **152,104** have
`Partida Real` filled in, and 154,338 have a justification code. The two sets
almost coincide. That is, **in the old layout the actual time is recorded only
when there was an occurrence**; a flight operated without an occurrence comes
with both "actual" fields empty.

The natural reading is that an empty field means "operated at the scheduled
time", and in the new layout (2010-2013) that is exactly how it appears: the
on-time flight carries `Partida Real` equal to `Partida Prevista` and
`Situação Partida = Pontual`. In 2010 more than 99% of the operated flights have
the actual time filled in.

**Staging does not impute.** The specification is explicit: null delay when the
actual time is missing (ADR-0008), and imputing zero would turn an absence into
a datum. The practical consequence is large and needs to be in front of whoever
uses the dataset: delay means and proportions computed on
`dep_delay_min`/`arr_delay_min` in 2000-2009 are computed on a **selected sample
of flights with an occurrence**, which is strongly biased towards delay. In 2002
the median arrival delay in that sample is 35 minutes.

The article's estimation panel adopts the reading "empty = on time" (ADR-0012);
staging keeps the null. Whoever wants to treat empty as on time must do so
explicitly, in a layer above, and declare the choice; it changes every delay
mean of 2000-2009. That is what the reconstruction panel does, with the
parameter `empty_actual_means_on_time` (`docs/notes/features.md`, section 2).

**And it is what ADR-0017 started to do, outside staging.** A panel of three
reviewers (ADR-0010, opinions in `docs/notes/review-panel-adr0012.md`) read IAC
1504 and concluded that the empty field is the absence of a Boletim de Alteração
de Vôo (Flight Change Bulletin), that is, "no change reported": the prediction
layer now reads delay 0 in that case, with the mark `on_time_no_bav`, and only
for airlines of class FSC, LCC or regional. Staging still imputes nothing: the
raw column stays null, and the reading lives in the layer that declares which
convention it uses.

### 4.2 `actual_time_suspect`: a month typo, not an operation

The raw files carry actual times with the wrong month. The case cited in
ADR-0015 is VSP 4374 of December 2003, whose actual arrival is dated November:
-43,170 minutes. Staging does not repair and does not drop; it flags.
`actual_time_suspect` is true when the departure **or** arrival delay has an
absolute value of one civil day or more (|delay| ≥ 1,440 minutes), and false
when there is no actual time at all: absence is not a suspect time. The
prediction layer excludes these rows from the targets and counts how many there
are per year; the analysis layer never sees them in a sum of minutes, because
the outlier cut of ADR-0015 is symmetric (|delay| < 313.25).

### 4.3 A repeated record is kept once

Some monthly files carry a record more than once. Staging keeps one copy of a
record equal in every raw field, and reads two that differ in any field as two
records (ADR-0034). The text of the fields is compared before it is typed, and the
copy kept is the one of the earliest month. The files have no record number, so the
rule is a declared reading and not a fact the source states.

| Source file | Rows read | Repeats inside the file | Repeats of an earlier file |
|---|---|---|---|
| `VRA_20093.csv` | 79,857 | 67 | 7,707 |
| `VRA_200912.csv` | 101,506 | 8,415 | 0 |
| `VRA_2010_01.csv` | 104,214 | 14,206 | 0 |
| all 168 | 13,652,322 | 25,651 | 8,342 |

`data/staged/manifest.json` has these counts for every file.
`docs/notes/repeated-records.md` measures the state before the rule and gives the
evidence for it. The two layouts have different fields, so a record of one never
equals a record of the other.

### 4.4 What the cleaned table still carries

`scripts/profile_staged.py` reads the raw files again with the same rule and counts,
by year of the file, what stays in the table (`reports/staging_profile.json`). None of
these records is dropped or repaired in staging.

| What | Records | In the replication universe |
|---|---|---|
| dated outside the month of their file | 24,006 | 10,765 |
| without a date | 1,189 | 0 |
| without a scheduled departure | 1,169,210 | n/a |
| with an actual time a whole day or more away (ADR-0015) | 13,475 | n/a |
| scheduled to arrive at or before the departure | 168 | n/a |
| of a scheduled leg that already has a record, and different from it in some field | 407 | 348 |

The first line includes the March records that `VRA_20092.csv` carries, which are the
copies kept. Of the last, 40 scheduled legs of the universe have one record flown
and one cancelled. The parser accepts every line: 13,652,322 lines, 13,652,322 rows read.

## 5. Count per year (staged)

Measured on 2026-12-23, DuckDB 1.5.5, PyArrow
25.0.1, Python 3.12.13. Source:
`data/staged/manifest.json`.

| year | layout | rows read | repeats dropped | rows | parquet (MB) | without `flight_date` | derived year ≠ file year |
|---|---|---|---|---|---|---|---|
| 2000 | legacy_12col | 883,313 | 147 | 883,166 | 16.3 | 36 | 306 |
| 2001 | legacy_12col | 927,440 | 258 | 927,182 | 16.9 | 61 | 129 |
| 2002 | legacy_12col | 918,079 | 536 | 917,543 | 16.6 | 79 | 155 |
| 2003 | legacy_12col | 801,739 | 293 | 801,446 | 14.0 | 126 | 212 |
| 2004 | legacy_12col | 752,818 | 97 | 752,721 | 13.2 | 45 | 154 |
| 2005 | legacy_12col | 787,750 | 127 | 787,623 | 14.6 | 109 | 214 |
| 2006 | legacy_12col | 832,069 | 44 | 832,025 | 15.1 | 90 | 205 |
| 2007 | legacy_12col | 940,217 | 95 | 940,122 | 17.9 | 110 | 206 |
| 2008 | legacy_12col | 894,597 | 226 | 894,371 | 16.1 | 99 | 191 |
| 2009 | legacy_12col | 990,233 | 16,515 | 973,718 | 16.3 | 89 | 216 |
| 2010 | wide_20col | 1,125,951 | 15,097 | 1,110,854 | 28.6 | 28 | 151 |
| 2011 | wide_20col | 1,253,200 | 391 | 1,252,809 | 33.3 | 316 | 408 |
| 2012 | wide_20col | 1,289,283 | 61 | 1,289,222 | 34.5 | 1 | 85 |
| 2013 | wide_20col | 1,255,633 | 106 | 1,255,527 | 33.2 | 0 | 70 |

Total: **13,618,329 flight legs** in 168 files, 287 MB of parquet from 2.17 GB
of CSV. The last two columns measure date dirt at the source: 2,702 rows in
total (0.03%) have a derived year different from the file year, and 1,189 of
them have no date at all. No row is dropped because of this.

Most of the other 1,513 are calendar boundary (a December file that carries legs
scheduled for 1 January, and vice versa), and the rest are year typos: 136 rows
dated 2099, 88 dated 2020, 7 dated 2088 and nine more scattered between 2018 and
2071. **None of the rows with a typographical year is in the replication
universe**; the boundary ones are: 453 rows ±1 year, 18 of them dated January
2014 in the 2013 files.

It was exactly this divergence that produced the duplicate keys of ADR-0016. The
consumer cannot read the directory as if it were the year: `build_fact()`
(`src/airline_delays/fact/build.py`) selects `WHERE year = <target>` over the whole
tree (`year_source_sql()`), asserts the uniqueness of the keys and reports the
rows dated outside the constructed window in `rows_outside_years`
(`data/analysis/manifest.json`). The 18 rows of 2014-01 stay out of the panel,
which now has exactly 168 months, 2000-01 to 2013-12.

## 6. Output format

`data/staged/year=YYYY/part-0.parquet`, one file per year, zstd level 9,
`ROW_GROUP_SIZE` 262,144. Tight types: `int8` for month, DI, hours and day of
the week; `int16` for year and block times; `int32` for `ym` and flight number;
`float32` for the delays.

One caveat on format: the registry declares `timestamp[s]` and DuckDB carries
`TIMESTAMP_S`, but Parquet **has no second unit** (the smallest units of the
format are milliseconds and microseconds), so the file stores `timestamp[us]`.
`dtype_matches()` (`src/airline_delays/schema/columns.py`) accepts both, and no
precision is lost: the source has minute resolution.

The partitioning is by the **year of the source file**, and the `year` column is
derived from `flight_date`. The two almost always coincide; `rows_year_mismatch`
in the manifest counts the exceptions, and section 5 shows what they caused. For
that reason every reader of the layer (`src/airline_delays/fact/build.py` and the
staging step itself, `src/airline_delays/staging/build.py`) sets
`hive_partitioning=false`: otherwise the directory name `year=YYYY` would create
a second `year` column in conflict with the derived one, and the mismatch would
be zero by construction, without ceasing to exist.

`data/staged/manifest.json` records, per year: rows, source files, layout, path,
bytes, sha256, rows read and repeats dropped, by source file as well,
rows without a date, rows with a divergent year and the time
spent; and, in the header, `git_commit`, whether the tree had uncommitted
changes, and the versions of Python, DuckDB and PyArrow. A list of inputs gives
the sha256 of every raw file and of `groups.csv`.

## 7. How to reproduce

```bash
uv run airline-delays fetch      # 168 files, 2.17 GB, sequential and polite (~17 min)
uv run airline-delays layouts    # measures the layout of the first file of each year
uv run airline-delays stage      # one year at a time
uv run python scripts/profile_staged.py    # what the cleaned table holds, by year
uv run airline-delays fixture    # regenerates tests/fixtures from the real data
```

`just fetch` and `just stage` wrap the first and third commands.
`airline-delays fetch` is idempotent: a file already on disk whose sha256 matches
`data/raw/manifest.json` is skipped. A download that differs from its entry is
refused and the command exits with code 1; `data/raw/README.md` has the rules.
