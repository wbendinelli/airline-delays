#!/usr/bin/env python
"""Records of the raw VRA files that are equal in every field: where they are, what they move.

This is the state before the rule of ADR-0034, which was decided on these numbers. It stays
measurable because everything here is read from `data/raw/`, where no record is ever dropped.

A repeat is every copy of a record after the first. The script changes no table. It reads every
row of the raw files with the staging stage's own SELECT, keeping the file each row came from,
and counts the repeats by file, month and universe. As a control, the same rows without the
repeats of ADR-0034 must be those of `data/staged/`. It then builds the fact table and the
reconstruction panel twice in a temporary folder with the code of the two stages: from the rows
as they are, and from the same rows with each record counted once. The two panels are set beside each
other and beside the article's estimation panel, on the variables that the two sources share.
Last, it builds the
predictor's table from the rows as they are and counts the repeats in the years of each fold.
Nothing is fitted.

Output: ``reports/repeated_records.json``, read in ``docs/notes/repeated-records.md``.

Usage::

    uv run python scripts/measure_repeated_records.py

It needs `data/raw/` and `data/staged/`.
"""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
from typing import Any

import pandas as pd

from airline_delays import fact as fact_mod
from airline_delays import panel as panel_mod
from airline_delays import paths
from airline_delays import staging as staging_mod
from airline_delays.ingest import layout_for
from airline_delays.prediction import dataset as ds
from airline_delays.prediction import split as sp
from airline_delays.staging import build as staging_build
from airline_delays.staging.select import build_select, read_csv_sql

OUT = paths.REPO_ROOT / "reports" / "repeated_records.json"
YEARS = range(2000, 2014)
KEY = ["route", "ym"]
COUNTS = ("f", "fl_can", "fl_odel", "fl_ddel")
SHARED = (
    *COUNTS,
    "prcanc",
    "fsc_prdelarr",
    "fsc_prdeldep",
    "fsc_oddsarr",
    "fsc_oddsdep",
    "fsc_minsarr",
    "fsc_minsdep",
    "fsc_minsp15arr",
    "fsc_minsp15dep",
    "prwheather",
    "princident",
    "pr_connc",
)
"""The variables of the article that the reconstruction panel carries under the same definition
and that a flight count can move. The low-cost and presence flags share a name with the
article's and are read from ticket sales there, so they are left out."""

CONCENTRATION = ("rthhi_flights", "maxcthhi_flights", "gmchhi_flights")
THREE_MONTHS = (200903, 200912, 201001)
"""The months in which more than one record in twenty of the universe is a repeat."""

TOLERANCE = 1e-5
"""Two stored values closer than this are the same value: both panels hold 32-bit floats and the
reconstruction panel rounds to six decimals."""


def records(con: Any, sql: str) -> list[dict[str, Any]]:
    """The rows of a query as dictionaries JSON can hold."""
    return json.loads(con.execute(sql).df().to_json(orient="records"))


def tag_rows(con: Any, folder: Path) -> tuple[str, str]:
    """The staged rows with the file they came from and a hash of the raw fields.

    Returns the source to select from and the list of the staged columns. The SELECT is the
    staging stage's, with two columns carried through it and no repeat dropped.
    """
    staging_build._register_helpers(con)
    staging_build._register_groups(con, paths.EXTERNAL / "groups.csv")
    for year in YEARS:
        layout = layout_for(year)
        glob = str(paths.DATA / "raw" / "vra" / str(year) / "*.csv")
        fields = ", ".join(f"c{i}" for i in range(layout.n_columns))
        source = (
            f"(SELECT *, parse_filename(filename) AS file, hash({fields}) AS raw_key "
            f"FROM {read_csv_sql(glob, layout)})"
        )
        select = build_select("", layout, True, source=source, carried=("file", "raw_key"))
        # The file name has no fixed width for the month: VRA_20093.csv, VRA_2010_03.csv.
        month = "CAST(regexp_extract(file, 'VRA_[0-9]{4}_?([0-9]+)', 1) AS INTEGER)"
        con.execute(
            f"COPY (SELECT *, {year} * 100 + {month} AS file_ym FROM ({select})) "
            f"TO '{folder}/{year}.parquet' (FORMAT parquet)"
        )
    tagged = f"read_parquet('{folder}/*.parquet')"
    extra = ("file", "raw_key", "file_ym")
    names = [row[0] for row in con.execute(f"DESCRIBE SELECT * FROM {tagged}").fetchall()]
    columns = ", ".join(f'"{name}"' for name in names if name not in extra)
    staged = f"read_parquet('{paths.STAGED}/year=*/*.parquet', hive_partitioning=false)"
    # The rows of one hash are one record of ADR-0034, which staging keeps once.
    kept = f"(SELECT DISTINCT ON (raw_key) {columns} FROM {tagged})"
    sizes = [con.execute(f"SELECT count(*) FROM {side}").fetchone()[0] for side in (kept, staged)]
    missing = con.execute(
        f"SELECT count(*) FROM (SELECT {columns} FROM {kept} "
        f"EXCEPT ALL SELECT {columns} FROM {staged})"
    ).fetchone()[0]
    if missing or sizes[0] != sizes[1]:
        raise ValueError(f"the raw files do not give data/staged/: {sizes}, {missing} rows differ")
    return tagged, columns


def where_they_are(con: Any, tagged: str, columns: str) -> dict[str, Any]:
    """Repeats of the raw files and of the staged rows, by year, month, file and universe."""
    # Raw lines first. The two layouts have different fields, so no line crosses 2009 and 2010.
    con.execute(
        f"CREATE TEMP TABLE lines AS SELECT raw_key, file_ym // 100 AS year, count(*) AS n, "
        f"count(DISTINCT file) AS files FROM {tagged} GROUP BY raw_key, file_ym // 100"
    )
    # Then staged rows: the same record once typed, which is what a table counts.
    con.execute(
        f"CREATE TEMP TABLE groups AS SELECT {columns}, count(*) AS n, "
        "count(DISTINCT raw_key) AS raw_versions, count(DISTINCT file) AS files, "
        "min(file_ym) AS first_file, max(file_ym) AS last_file "
        f"FROM {tagged} GROUP BY ALL HAVING count(*) > 1"
    )
    counts = (
        "sum(n - 1)::BIGINT AS repeats, sum(n - files)::BIGINT AS inside_one_file, "
        "sum(files - 1)::BIGINT AS across_files, "
        "sum(raw_versions - 1)::BIGINT AS equal_only_once_typed, "
        "coalesce(sum(n - 1) FILTER (WHERE universe_repl), 0)::BIGINT AS universe_repl, "
        "coalesce(sum(n - 1) FILTER (WHERE universe_ml), 0)::BIGINT AS universe_ml"
    )
    own = (
        "CASE WHEN ym IS NULL THEN 'no date' WHEN ym = first_file THEN 'the earlier file' "
        "WHEN ym = last_file THEN 'the later file' ELSE 'neither' END"
    )
    return {
        "raw_lines_by_file_year": records(
            con,
            "SELECT year, sum(n - files)::BIGINT AS inside_one_file, "
            "sum(files - 1)::BIGINT AS across_files FROM lines GROUP BY year ORDER BY year",
        ),
        "raw_lines_in_files_of_two_years": con.execute(
            "SELECT count(*) - count(DISTINCT raw_key) FROM lines"
        ).fetchone()[0],
        "raw_lines_by_file": records(
            con,
            "WITH per_file AS (SELECT file, count(*) AS lines, count(*) - count(DISTINCT raw_key) "
            f"AS repeats_inside FROM {tagged} GROUP BY file) "
            "SELECT * FROM per_file WHERE repeats_inside >= 100 ORDER BY repeats_inside DESC",
        ),
        "total": records(con, f"SELECT {counts} FROM groups")[0],
        "without_a_date": records(con, f"SELECT {counts} FROM groups WHERE ym IS NULL")[0],
        "by_year": records(
            con, f"SELECT year, {counts} FROM groups WHERE ym IS NOT NULL GROUP BY year ORDER BY 1"
        ),
        "by_month": records(
            con, f"SELECT ym, {counts} FROM groups WHERE ym IS NOT NULL GROUP BY ym ORDER BY 1"
        ),
        "largest_months_of_the_universe": records(
            con,
            "WITH m AS (SELECT ym, sum(n - 1)::BIGINT AS repeats FROM groups WHERE universe_repl "
            "GROUP BY ym), "
            f"r AS (SELECT ym, count(*) AS rows FROM {tagged} WHERE universe_repl GROUP BY ym) "
            "SELECT ym, rows, repeats FROM m JOIN r USING (ym) WHERE repeats > 60 ORDER BY ym",
        ),
        "three_months_by_airline": records(
            con,
            "SELECT ym, airline, sum(n - 1)::BIGINT AS repeats, max(n) AS most_copies FROM groups "
            f"WHERE universe_repl AND ym IN {THREE_MONTHS} GROUP BY 1, 2 ORDER BY 1, 3 DESC, 2",
        ),
        "across_two_files_by_month_of_the_record": records(
            con,
            f"SELECT {own} AS file_of_its_own_month, sum(n - 1)::BIGINT AS repeats, "
            "coalesce(sum(n - 1) FILTER (WHERE universe_repl), 0)::BIGINT AS universe_repl "
            "FROM groups WHERE files = 2 GROUP BY 1 ORDER BY repeats DESC",
        ),
        "across_more_than_two_files": records(
            con,
            "SELECT coalesce(sum(files - 1), 0)::BIGINT AS across_files, "
            "coalesce(sum(files - 1) FILTER (WHERE ym IS NULL), 0)::BIGINT AS without_a_date "
            "FROM groups WHERE files > 2",
        )[0],
        "pairs_of_files": records(
            con,
            "SELECT first_file, last_file, sum(files - 1)::BIGINT AS across_files, "
            "coalesce(sum(files - 1) FILTER (WHERE ym = first_file), 0)::BIGINT "
            "AS of_the_first_month, "
            "coalesce(sum(files - 1) FILTER (WHERE ym = last_file), 0)::BIGINT "
            "AS of_the_last_month, "
            "coalesce(sum(files - 1) FILTER (WHERE universe_repl), 0)::BIGINT AS universe_repl "
            "FROM groups WHERE files = 2 AND ym IS NOT NULL GROUP BY 1, 2 "
            "ORDER BY across_files DESC, 1, 2",
        ),
    }


def both_panels(con: Any, tagged: str, columns: str, folder: Path) -> dict[str, pd.DataFrame]:
    """The panel from the staged rows as they are and with each record counted once."""
    panels = {}
    for name, what in (("as_they_are", ""), ("once", "DISTINCT ")):
        source = folder / name / "staged"
        for year in YEARS:
            target = source / f"year={year}"
            target.mkdir(parents=True)
            con.execute(
                f"COPY (SELECT {what}{columns} FROM {tagged} WHERE year = {year}) "
                f"TO '{target}/part-0.parquet' (FORMAT parquet)"
            )
        analysis, derived = folder / name / "analysis", folder / name / "derived"
        fact_mod.build_fact(source, analysis, derived, years=tuple(YEARS), verbose=False)
        panels[name], _ = panel_mod.build_panel(analysis, derived, write=False)
    return {name: panel.set_index(KEY) for name, panel in panels.items()}


def distribution(values: pd.Series) -> dict[str, Any]:
    """How many are not zero, and the median and the largest of those, in absolute value."""
    size = values.abs()
    moved = size[size > TOLERANCE]
    return {
        "moved": len(moved),
        "median": round(float(moved.median()), 6) if len(moved) else None,
        "largest": round(float(moved.max()), 6) if len(moved) else None,
    }


def what_moves(panels: dict[str, pd.DataFrame]) -> dict[str, Any]:
    """The reconstruction panel with the repeats counted once, against the committed one."""
    before, after = panels["as_they_are"], panels["once"]
    if not before.index.equals(after.index):
        raise ValueError("counting once adds or drops a route-month")
    fewer = (before["f"] - after["f"]).astype(float)
    touched = fewer > 0
    share = fewer / before["f"]
    route, ym = share.idxmax()
    odds = pd.DataFrame({"before": before["fsc_oddsarr"], "after": after["fsc_oddsarr"]})
    return {
        "route_months": len(before),
        "route_months_with_fewer_flights": int(touched.sum()),
        "flights": int(before["f"].sum()),
        "flights_fewer": distribution(fewer) | {"total": int(fewer.sum())},
        "flights_fewer_as_a_share": distribution(share)
        | {
            "largest_at": {
                "route": route,
                "ym": int(ym),
                "flights": int(before["f"].loc[(route, ym)]),
                "flights_once": int(after["f"].loc[(route, ym)]),
            }
        },
        "fsc_prdelarr": distribution(after["fsc_prdelarr"] - before["fsc_prdelarr"]),
        "fsc_oddsarr": distribution(odds["after"] - odds["before"])
        | {"defined_in_one_only": int((odds["before"].isna() != odds["after"].isna()).sum())},
        "concentration_of_flights": {
            name: distribution(after[name] - before[name]) for name in CONCENTRATION
        },
        "passenger_concentration_all_null": bool(
            before[["rthhi", "maxcthhi", "gmchhi"]].isna().all().all()
        ),
    }


def closeness(
    article: pd.Series, before: pd.Series, after: pd.Series, tolerance: float
) -> dict[str, Any]:
    """Which of the two readings of a variable sits closer to the article's."""
    frame = pd.DataFrame({"a": article, "b": before, "o": after}).astype(float).dropna()
    gap_before, gap_after = (frame["b"] - frame["a"]).abs(), (frame["o"] - frame["a"]).abs()
    return {
        "route_months": len(frame),
        "equal_as_they_are": int((gap_before <= tolerance).sum()),
        "equal_once": int((gap_after <= tolerance).sum()),
        "closer_once": int((gap_after < gap_before - tolerance).sum()),
        "further_once": int((gap_after > gap_before + tolerance).sum()),
        "mean_gap_as_they_are": round(float(gap_before.mean()), 6),
        "mean_gap_once": round(float(gap_after.mean()), 6),
    }


def against_the_article(panels: dict[str, pd.DataFrame]) -> dict[str, Any]:
    """Both readings beside the article's estimation panel, on the shared variables."""
    article = pd.read_parquet(paths.ANALYSIS / "article_panel_route_month.parquet")
    article = article.rename(columns={"od": "route"}).set_index(KEY)
    common = article.index.intersection(panels["once"].index)
    a, before, after = (t.loc[common] for t in (article, panels["as_they_are"], panels["once"]))
    touched = (before["f"] != after["f"]).to_numpy()
    months = common.get_level_values("ym")
    in_three = months.isin(THREE_MONTHS)
    flights = pd.DataFrame(
        {
            "ym": months,
            "article": a["f"].to_numpy(),
            "as_they_are": before["f"].to_numpy(),
            "once": after["f"].to_numpy(),
        }
    )
    by_month = []
    for ym, part in flights[touched].groupby("ym"):
        with_repeats = part["article"] == part["as_they_are"]
        once = part["article"] == part["once"]
        by_month.append(
            {
                "ym": int(ym),
                "route_months": len(part),
                "article_equals_as_they_are": int(with_repeats.sum()),
                "article_equals_once": int(once.sum()),
                "article_equals_neither": int((~with_repeats & ~once).sum()),
                "flights_article": int(part["article"].sum()),
                "flights_as_they_are": int(part["as_they_are"].sum()),
                "flights_once": int(part["once"].sum()),
            }
        )
    frame = pd.DataFrame(by_month).set_index("ym")
    three = frame.index.isin(THREE_MONTHS)
    split = {
        "2002 to 2008": frame[frame.index < 200900],
        "2009-03, 2009-12 and 2010-01": frame[three],
        "the other months of 2009 to 2011": frame[
            ~three & (frame.index > 200900) & (frame.index < 201200)
        ],
        "2013": frame[frame.index > 201200],
    }
    untouched = flights[~touched]
    tolerance = {name: 0.0 if name in COUNTS else TOLERANCE for name in SHARED}
    return {
        "route_months_of_the_article": len(article),
        "not_in_the_reconstruction_panel": len(article) - len(common),
        "touched_by_a_repeat": int(touched.sum()),
        "flights_equal_where_no_repeat": {
            "route_months": len(untouched),
            "equal": int((untouched["article"] == untouched["once"]).sum()),
        },
        "flights_split": {
            name: {"months": len(part)} | {k: int(part[k].sum()) for k in frame.columns}
            for name, part in split.items()
        },
        "flights_by_month": by_month,
        "variables": {
            label: {
                name: closeness(
                    a[name][rows], before[name][rows], after[name][rows], tolerance[name]
                )
                for name in SHARED
            }
            for label, rows in {
                "all months": touched,
                "2009-03, 2009-12 and 2010-01": touched & in_three,
                "every other month": touched & ~in_three,
            }.items()
        },
    }


def in_the_predictor(con: Any, folder: Path) -> dict[str, Any]:
    """Repeats of the modelling table, `leg_index` left out, in the years of each fold.

    `folder` holds the staged rows and the fact table as they are, from `both_panels`.
    """
    table = folder / "ml"
    fact = folder / "as_they_are" / "analysis" / "fact_group_route_month.parquet"
    ds.build_dataset(folder / "as_they_are" / "staged", table, fact_path=fact, verbose=False)
    names = ", ".join(f'"{name}"' for name in ds.DATASET_COLUMNS if name != "leg_index")
    rows = {}
    for year in ds.staged_years(table):
        source = f"read_parquet('{table}/year={year}/*.parquet', hive_partitioning=false)"
        rows[year] = records(
            con,
            "SELECT sum(n)::BIGINT AS rows, sum(n - 1)::BIGINT AS repeats, "
            "sum(n) FILTER (WHERE late15_arr IS NOT NULL)::BIGINT AS rows_with_target, "
            "coalesce(sum(n - 1) FILTER (WHERE late15_arr IS NOT NULL), 0)::BIGINT "
            "AS repeats_with_target "
            f"FROM (SELECT {names}, count(*) AS n FROM {source} GROUP BY ALL)",
        )[0]

    def part(years: tuple[int, ...]) -> dict[str, int]:
        return {
            "rows": sum(rows[year]["rows_with_target"] for year in years),
            "repeats": sum(rows[year]["repeats_with_target"] for year in years),
        }

    hashes = [(year, ds.sha256_file(table / f"year={year}" / "part-0.parquet")) for year in rows]
    return {
        "table_sha256": ds.table_digest(hashes),
        "rows": sum(row["rows"] for row in rows.values()),
        "repeats": sum(row["repeats"] for row in rows.values()),
        "by_year": [{"year": year, **row} for year, row in rows.items()],
        "folds_rows_with_a_target": [
            {
                "fold": fold.name,
                "train": part(fold.train_years),
                "valid": part((fold.valid_year,)),
                "test": part(fold.test_years),
            }
            for fold in (*sp.rolling_origin(), sp.fixed_split())
        ],
    }


def main() -> int:
    con = staging_mod.connect()
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        (folder / "tagged").mkdir()
        tagged, columns = tag_rows(con, folder / "tagged")
        document: dict[str, Any] = {
            "what": (
                "records of the raw VRA files equal in every field; a repeat is every copy of a "
                "record after the first"
            ),
            "written_by": "scripts/measure_repeated_records.py",
            "staged_rows": con.execute(f"SELECT count(*) FROM {tagged}").fetchone()[0],
            "where": where_they_are(con, tagged, columns),
        }
        panels = both_panels(con, tagged, columns, folder)
        document["reconstruction_panel"] = what_moves(panels)
        document["against_the_article_panel"] = against_the_article(panels)
        document["predictor"] = in_the_predictor(con, folder)
    con.close()
    text = json.dumps(document, indent=1)
    OUT.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
