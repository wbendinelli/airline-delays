#!/usr/bin/env python
"""How many flights differ between builds of the modelling table, year by year.

Two builds of `data/derived/ml/` from the same staged files must be the same table. When their
digests differ (`table_sha256` in each `manifest.json`), this script says by how much: it
compares every pair of builds as multisets of rows, one year at a time, and counts the rows of
the first that have no equal in the second. It counts again with `leg_index` left out, which
separates the position of a leg in its day from the outcome read from the inbound leg.

`reports/prediction/build_comparison.json` is the record of the comparison behind ADR-0033: two
builds made before the rule, `before_1` and `before_2`, and one made with it, `with_rule`. The
first two came from code that did not repeat itself, so they cannot be built again.

Usage::

    uv run python scripts/compare_modelling_tables.py mine=data/derived/ml theirs=<folder>
    uv run python scripts/compare_modelling_tables.py a=<folder> b=<folder> --out <file.json>
"""

from __future__ import annotations

import argparse
import json
from itertools import combinations
from pathlib import Path
from typing import Any

from airline_delays import staging as staging_mod
from airline_delays.prediction import dataset as ds


def unmatched(con: Any, first: Path, second: Path, leave_out: tuple[str, ...] = ()) -> int:
    """Rows of `first` with no equal row in `second`, copies counted, `leave_out` ignored."""
    columns = ", ".join(f'"{name}"' for name in ds.DATASET_COLUMNS if name not in leave_out)
    sides = [
        f"SELECT {columns} FROM read_parquet('{path}', hive_partitioning=false)"
        for path in (first, second)
    ]
    query = f"SELECT count(*) FROM ({sides[0]} EXCEPT ALL {sides[1]})"
    return int(con.execute(query).fetchone()[0])


def compare(con: Any, first: Path, second: Path) -> dict[str, Any]:
    """The counts of one pair of builds, by year and in total."""
    years = ds.staged_years(first)
    if years != ds.staged_years(second):
        raise ValueError(f"{first} and {second} do not hold the same years")
    by_year = []
    for year in years:
        one, two = (folder / f"year={year}" / "part-0.parquet" for folder in (first, second))
        rows = [
            con.execute(f"SELECT count(*) FROM read_parquet('{path}')").fetchone()[0]
            for path in (one, two)
        ]
        if rows[0] != rows[1]:
            raise ValueError(f"{year}: {rows[0]:,d} rows against {rows[1]:,d}")
        by_year.append(
            {
                "year": year,
                "rows": int(rows[0]),
                "rows_unmatched": unmatched(con, one, two),
                "rows_unmatched_without_leg_index": unmatched(con, one, two, ("leg_index",)),
            }
        )
    totals = {key: sum(row[key] for row in by_year) for key in by_year[0] if key != "year"}
    return {
        **totals,
        "years_that_differ": sum(r["rows_unmatched"] > 0 for r in by_year),
        "by_year": by_year,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("builds", nargs="+", metavar="NAME=FOLDER", help="two builds or more")
    parser.add_argument("--out", type=Path, help="write the counts to this JSON file")
    args = parser.parse_args(argv)
    builds = {name: Path(folder) for name, folder in (item.split("=", 1) for item in args.builds)}
    if len(builds) < 2:
        parser.error("give two builds or more, each under its own name")
    con = staging_mod.connect()
    document: dict[str, Any] = {
        "what": (
            "rows of the first build of a pair with no equal row in the second, copies counted; "
            "both builds have the same number of rows, so the count is the same the other way"
        ),
        "written_by": "scripts/compare_modelling_tables.py",
        "builds": {},
        "pairs": [],
    }
    for name, folder in builds.items():
        manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
        hashes = [
            (year, ds.sha256_file(folder / f"year={year}" / "part-0.parquet"))
            for year in ds.staged_years(folder)
        ]
        document["builds"][name] = {
            "generated_at": manifest["generated_at"],
            "tool_versions": manifest["tool_versions"],
            "table_sha256": ds.table_digest(hashes),
        }
    for first, second in combinations(builds, 2):
        pair = compare(con, builds[first], builds[second])
        document["pairs"].append({"first": first, "second": second, **pair})
        print(
            f"{first} against {second}: {pair['rows_unmatched']:,d} of {pair['rows']:,d} rows "
            f"differ, {pair['rows_unmatched_without_leg_index']:,d} with leg_index left out"
        )
    con.close()
    if args.out:
        args.out.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
