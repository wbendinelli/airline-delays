"""Validation of `data/external/`: provenance and primary key of every table, and
the ADR sets two of them encode.

Each check returns the problems it finds as sentences, so one run reports them
all; an empty list means the table is clean. The stage writes nothing.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from airline_delays.definitions import carriers, cause_codes
from airline_delays.schema.datapackage import EXTERNAL_TABLES

#: The grades `data/external/README.md` defines: A, a primary source read directly; B, the rest.
CONFIDENCE_GRADES = ("A", "B")


def check_provenance(path: Path) -> list[str]:
    """Problems with the `source`, `url` and `confidence` columns of one reference table.

    All three columns must exist, and `source` and `confidence` must be filled on
    every row, `confidence` with one of `CONFIDENCE_GRADES`. A blank `url` is
    accepted: some sources are a computation or a document that has no address.
    """
    frame = pd.read_csv(path, dtype=str, keep_default_na=False)
    problems = []
    for column in ("source", "url", "confidence"):
        if column not in frame.columns:
            problems.append(f"{path.name}: no `{column}` column")
            continue
        blank = int((frame[column].fillna("").str.strip() == "").sum())
        # `url` is allowed to be blank when `source` is a computation rather than
        # a document -- observances.csv computes Easter and cites the algorithm.
        if blank and column != "url":
            problems.append(f"{path.name}: {blank} rows without `{column}`")
    if "confidence" in frame.columns:
        grades = set(frame["confidence"].str.strip()) - {"", *CONFIDENCE_GRADES}
        if grades:
            problems.append(
                f"{path.name}: unknown `confidence` grades {sorted(grades)}, "
                f"expected one of {list(CONFIDENCE_GRADES)}"
            )
    return problems


def check_reference_tables(target: Path) -> list[str]:
    """Problems where the CSVs in `target` disagree with the ADR constants the code compiles in."""
    problems = []
    try:
        carriers.GroupTable.load(target / "groups.csv")
    except ValueError as exc:
        problems.append(f"groups.csv: {exc}")
    declared = cause_codes.sets_from_file(target / "cause_codes.csv")
    for name, expected in cause_codes.ARTICLE_SETS.items():
        if declared.get(name, ()) != tuple(sorted(expected)):
            problems.append(
                f"cause_codes.csv: article set {name} is {declared.get(name)}, "
                f"ADR-0005 declares {tuple(sorted(expected))}"
            )
    for name, expected_codes in cause_codes.CATEGORIES.items():
        found = cause_codes.categories_from_file(target / "cause_codes.csv").get(name, ())
        if found != tuple(sorted(expected_codes)):
            problems.append(
                f"cause_codes.csv: category {name} is {found}, ADR-0005 declares {tuple(sorted(expected_codes))}"
            )
    return problems


def check_primary_keys(target: Path) -> list[str]:
    """Problems with the primary key `datapackage.json` declares for each table in `target`."""
    problems = []
    for stem, (_, key, _) in EXTERNAL_TABLES.items():
        path = target / f"{stem}.csv"
        if not key or not path.exists():
            continue
        frame = pd.read_csv(path, dtype=str, keep_default_na=False)
        missing = [column for column in key if column not in frame.columns]
        if missing:
            problems.append(f"{path.name}: no key column {missing}")
            continue
        blank = int((frame[key] == "").any(axis=1).sum())
        if blank:
            problems.append(f"{path.name}: {blank} rows with a blank in the key {key}")
        repeated = frame.loc[frame.duplicated(key), key]
        if len(repeated):
            problems.append(
                f"{path.name}: {len(repeated)} rows repeat the key {key}, "
                f"e.g. {repeated.iloc[0].to_dict()}"
            )
    return problems


def reference_summary(target: Path) -> list[str]:
    """One line per table in `target`: its name, its rows and the count of each confidence grade."""
    out = []
    for path in sorted(target.glob("*.csv")):
        frame = pd.read_csv(path, dtype=str, keep_default_na=False)
        grades = ""
        if "confidence" in frame.columns:
            counts = frame["confidence"].value_counts().to_dict()
            grades = "  " + " ".join(f"{grade}={count}" for grade, count in sorted(counts.items()))
        out.append(f"{path.name:<20} {len(frame):>6,d} rows{grades}")
    return out
