#!/usr/bin/env python
"""What the cleaning step read, dropped and kept, counted once by year of the source file.

It reads every raw file again with the staging stage's own SQL, so that each record keeps the
month of the file it came from, which `data/staged/` does not store. The rows left after the rule
of ADR-0034 must be as many as the staged ones. Only the repeats are dropped; every other count
is of records that stay in the staged table and are described here, not repaired.

Output: ``reports/staging_profile.json``, read in chapter 5 of the study and in
``docs/notes/staging.md``.

Usage::

    uv run python scripts/profile_staged.py

It needs `data/raw/` and `data/staged/`.
"""

from __future__ import annotations

import json
from typing import Any

from airline_delays import paths
from airline_delays import staging as staging_mod
from airline_delays.ingest import layout_for
from airline_delays.staging import build as staging_build
from airline_delays.staging.select import build_select, mark_repeats_sql

OUT = paths.REPO_ROOT / "reports" / "staging_profile.json"
YEARS = range(2000, 2014)
RAW = paths.DATA / "raw" / "vra"

SCHEDULE = "airline, flight_number, flight_date, origin_icao, dest_icao, sched_dep"
"""What names one scheduled leg. A record without a scheduled departure is not compared."""

COUNTS = {
    "records_kept": "count(*)",
    "outside_the_month_of_the_file": "count(*) FILTER (WHERE ym <> {file_ym})",
    "outside_the_month_in_universe": "count(*) FILTER (WHERE ym <> {file_ym} AND universe_repl)",
    "without_a_date": "count(*) FILTER (WHERE flight_date IS NULL)",
    "without_a_scheduled_departure": "count(*) FILTER (WHERE sched_dep IS NULL)",
    "dated_outside_1999_to_2014": "count(*) FILTER (WHERE year NOT BETWEEN 1999 AND 2014)",
    "suspect_actual_time": "count(*) FILTER (WHERE actual_time_suspect)",
    "scheduled_block_not_positive": "count(*) FILTER (WHERE sched_arr <= sched_dep)",
}
MEANING = {
    "lines": "lines of the raw files after the header",
    "rows_read": "lines the parser accepted",
    "repeats_in_file": "dropped: equal in every raw field to an earlier line of the same file",
    "repeats_of_earlier_file": "dropped: equal in every raw field to a line of an earlier month",
    "outside_the_month_of_the_file": "dated in a month that is not the one in the file's name",
    "without_a_date": "neither a scheduled nor an actual departure that parses",
    "suspect_actual_time": "ADR-0015: a delay of a whole day or more in absolute value",
    "same_schedule": (
        "records beyond the first that share airline, flight number, date, origin, destination "
        "and scheduled departure with another of the same year of files, and differ in some "
        "other raw field"
    ),
    "same_schedule_flown_and_cancelled": (
        "scheduled legs of the universe with one record flown and one cancelled"
    ),
}


def profile_year(con: Any, year: int) -> dict[str, int]:
    """The counts of one year of raw files."""
    layout = layout_for(year)
    files = sorted((RAW / str(year)).glob("*.csv"))
    earlier = [
        path
        for past in YEARS
        if past < year and layout_for(past) is layout
        for path in sorted((RAW / str(past)).glob("*.csv"))
    ]
    con.execute(
        f"CREATE OR REPLACE TEMP TABLE marked AS {mark_repeats_sql(files, layout, earlier)}"
    )
    read, inside, across = con.execute(
        "SELECT count(*), count(*) FILTER (WHERE repeat_in_file), "
        "count(*) FILTER (WHERE repeat_of_earlier_file) FROM marked"
    ).fetchone()
    kept = "(SELECT * FROM marked WHERE NOT repeat_in_file AND NOT repeat_of_earlier_file)"
    select = build_select("", layout, True, source=kept, carried=("file_month",))
    con.execute(f"CREATE OR REPLACE TEMP TABLE kept AS {select}")
    asked = ", ".join(COUNTS.values()).format(file_ym=f"{year} * 100 + file_month")
    counts = con.execute(f"SELECT {asked} FROM kept").fetchone()
    same = con.execute(
        "SELECT coalesce(sum(n - 1), 0)::BIGINT, "
        "coalesce(sum(n_universe - 1) FILTER (WHERE n_universe > 1), 0)::BIGINT, "
        "count(*) FILTER (WHERE flown AND cancelled) FROM ("
        "SELECT count(*) AS n, count(*) FILTER (WHERE universe_repl) AS n_universe, "
        "coalesce(bool_or(is_realized) FILTER (WHERE universe_repl), false) AS flown, "
        "coalesce(bool_or(NOT is_realized) FILTER (WHERE universe_repl), false) AS cancelled "
        f"FROM kept WHERE sched_dep IS NOT NULL GROUP BY {SCHEDULE} HAVING count(*) > 1)"
    ).fetchone()
    lines = 0
    for path in files:
        body = path.read_bytes()
        lines += body.count(b"\n") + (not body.endswith(b"\n")) - 1
    names = ("same_schedule", "same_schedule_in_universe", "same_schedule_flown_and_cancelled")
    return {
        "year": year,
        "files": len(files),
        "lines": lines,
        "rows_read": read,
        "repeats_in_file": inside,
        "repeats_of_earlier_file": across,
        **dict(zip(COUNTS, counts, strict=True)),
        **dict(zip(names, same, strict=True)),
    }


def main() -> int:
    con = staging_mod.connect()
    staging_build._register_helpers(con)
    staging_build._register_groups(con, paths.EXTERNAL / "groups.csv")
    by_year = [profile_year(con, year) for year in YEARS]
    for row in by_year:
        part = paths.STAGED / f"year={row['year']}" / "part-0.parquet"
        staged = con.execute(f"SELECT count(*) FROM read_parquet('{part}')").fetchone()[0]
        if staged != row["records_kept"]:
            raise ValueError(f"{row['year']}: {row['records_kept']} records, {staged} staged")
    con.close()
    document = {
        "written_by": "scripts/profile_staged.py",
        "meaning": MEANING,
        "total": {key: sum(row[key] for row in by_year) for key in by_year[0] if key != "year"},
        "by_year_of_the_file": by_year,
    }
    text = json.dumps(document, indent=1)
    OUT.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
