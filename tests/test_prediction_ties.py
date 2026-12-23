"""ADR-0033: the modelling table is a function of the staged rows, ties included.

Where two records of one airline, flight number and day tie, the rule decides what the table
reads, and not the order in which DuckDB returns the records. `test_prediction_row_order.py`
holds the order of the rows; this file holds their values and the digest that compares builds.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd
import pytest

from airline_delays.prediction import dataset as ds

ROOT = Path(__file__).resolve().parents[1]
YEAR = 2012

Outcome = tuple[float | None, bool]
"""A record's delay in minutes, None where no time is written, and whether it was cancelled."""


@pytest.fixture
def build(built, groups_csv: Path, external_dir: Path):
    """Build a staged tree into a folder and return the manifest."""

    def _build(staged: Path, out: Path) -> dict:
        ds.build_dataset(
            staged,
            out,
            fact_path=Path(built["analysis"]) / "fact_group_route_month.parquet",
            external_dir=external_dir,
            groups_path=groups_csv,
            verbose=False,
        )
        return _manifest(out)

    return _build


def _manifest(folder: Path) -> dict:
    return json.loads((folder / "manifest.json").read_text(encoding="utf-8"))


def test_the_files_do_not_depend_on_the_order_of_the_staged_rows(
    ml_dataset, staged_tree: Path, build, tmp_path: Path
) -> None:
    """Three builds, the last from the staged rows shuffled, give the same bytes."""
    shuffled = tmp_path / "staged"
    for source in staged_tree.glob("year=*/part-0.parquet"):
        target = shuffled / source.parent.name / source.name
        target.parent.mkdir(parents=True)
        pd.read_parquet(source).sample(frac=1.0, random_state=11).to_parquet(target, index=False)
    first = _manifest(ml_dataset["dir"])
    second = build(staged_tree, tmp_path / "second")
    third = build(shuffled, tmp_path / "third")
    hashes = [[row["sha256"] for row in each["by_year"]] for each in (first, second, third)]
    assert hashes[0] == hashes[1] == hashes[2]
    assert first["table_sha256"] == second["table_sha256"] == third["table_sha256"]


def test_the_manifest_carries_the_digest_of_each_file_and_of_the_table(ml_dataset) -> None:
    """The recipe a reader follows: hash the files, list them, hash the list."""
    folder, lines = ml_dataset["dir"], ""
    manifest = _manifest(folder)
    for row in manifest["by_year"]:
        name = f"year={row['year']}/part-0.parquet"
        assert row["sha256"] == hashlib.sha256((folder / name).read_bytes()).hexdigest()
        lines += f"{row['sha256']}  {name}\n"
    assert manifest["table_sha256"] == hashlib.sha256(lines.encode()).hexdigest()


def _record(leg: pd.Series, outcome: Outcome) -> pd.Series:
    """The staged record `leg` with this outcome and the same schedule."""
    delay, cancelled = outcome
    record = leg.copy()
    for side in ("dep", "arr"):
        planned = leg[f"sched_{side}"]
        record[f"actual_{side}"] = (
            pd.NaT if delay is None else planned + pd.Timedelta(f"{delay}min")
        )
        record[f"{side}_delay_min"] = float("nan") if delay is None else delay
    record["status"] = "cancelled" if cancelled else "realized"
    record["is_realized"] = not cancelled
    record["actual_time_suspect"] = delay is not None and abs(delay) >= ds.SUSPECT_DELAY_MIN
    return record


@pytest.mark.parametrize("read_comes_first", [True, False])
@pytest.mark.parametrize(
    ("read", "other"),
    [
        pytest.param((None, False), (None, True), id="flown before cancelled"),
        pytest.param((None, False), (1494.0, False), id="empty before suspect"),
        pytest.param((-60.0, False), (None, False), id="written before empty"),
        pytest.param((32.0, False), (-60.0, False), id="later before earlier"),
    ],
)
def test_two_records_of_one_inbound_leg(
    staged_tree: Path, build, tmp_path: Path, read: Outcome, other: Outcome, read_comes_first: bool
) -> None:
    """A tie put before the builder: two records of the inbound leg with one schedule.

    The flight reads the record the rule names, wherever it stands in the file. The two records
    share position 1 of the day, so no position tells the outcome, and the flight is third.
    """
    rows = pd.read_parquet(staged_tree / f"year={YEAR}" / "part-0.parquet")
    usable = rows["universe_repl"] & rows["sched_dep"].dt.hour.between(6, 12)
    inbound = rows[usable].iloc[0]
    flight = inbound.copy()
    for kind in ("icao", "node"):
        flight[f"origin_{kind}"] = inbound[f"dest_{kind}"]
        flight[f"dest_{kind}"] = inbound[f"origin_{kind}"]
    flight["route"] = f"{flight['origin_node']}-{flight['dest_node']}"
    for name in ("sched_dep", "sched_arr", "actual_dep", "actual_arr"):
        flight[name] = inbound[name] + pd.Timedelta("240min")
    records = [_record(inbound, read), _record(inbound, other)]
    day = pd.DataFrame([*(records if read_comes_first else records[::-1]), flight])
    target = tmp_path / "staged" / f"year={YEAR}" / "part-0.parquet"
    target.parent.mkdir(parents=True)
    day.astype(rows.dtypes.to_dict()).to_parquet(target, index=False)

    build(tmp_path / "staged", tmp_path / "ml")
    table = ds.read_dataset(tmp_path / "ml").sort_values("sched_dep_hour")
    assert table["leg_index"].tolist() == [1, 1, 3]
    linked = table[table["prev_leg"] == 1]
    assert len(linked) == 1
    found, (delay, cancelled) = linked["prev_arr_delay_min"].iloc[0], read
    assert pd.isna(found) if delay is None else found == delay
    assert linked["prev_cancelled"].iloc[0] == cancelled


def test_the_pages_quote_the_stored_comparison() -> None:
    """The counts in the prose are those of `reports/prediction/build_comparison.json`."""
    stored = ROOT / "reports" / "prediction" / "build_comparison.json"
    pairs = {
        (pair["first"], pair["second"]): pair
        for pair in json.loads(stored.read_text(encoding="utf-8"))["pairs"]
    }
    before = pairs["before_1", "before_2"]
    after = [pairs[name, "with_rule"] for name in ("before_1", "before_2")]
    low, high = sorted(pair["rows_unmatched"] for pair in after)
    least, most = sorted(pair["rows_unmatched_without_leg_index"] for pair in after)
    total = f"{before['rows_unmatched']:,d} of {before['rows']:,d} rows"
    changed = f"{low:,d} and {high:,d} rows"
    details = (
        f"{before['years_that_differ']} of the {len(before['by_year'])} years",
        f"{before['rows_unmatched_without_leg_index']:,d} of them",
        f"{least:,d} and {most:,d}",
    )
    for page, phrases in {
        "docs/notes/prediction.md": (total, changed, *details),
        "DECISIONS.md": (total, changed, *details),
        "CHANGELOG.md": (total, changed),
        "docs/study/appendix-a-delay-prediction.md": (total,),
        "docs/study/appendix-b-how-to-reproduce.md": (total,),
    }.items():
        text = " ".join((ROOT / page).read_text(encoding="utf-8").split())
        for phrase in phrases:
            assert phrase in text, f"{page} does not say {phrase!r}"
