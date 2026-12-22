"""The modelling table is written in an order that does not depend on the run.

The trees and the permutation importance sample rows by position with a fixed seed. If the
table came out of the build in a different order each time, the same seed would draw different
flights and the scores would move from one rebuild to the next (Appendix B of the study,
section 11).
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from airline_delays.prediction import dataset as ds


def test_two_builds_write_the_same_rows_in_the_same_order(
    ml_dataset, staged_tree: Path, built, groups_csv: Path, external_dir: Path, tmp_path: Path
) -> None:
    ds.build_dataset(
        staged_tree,
        tmp_path,
        fact_path=Path(built["analysis"]) / "fact_group_route_month.parquet",
        external_dir=external_dir,
        groups_path=groups_csv,
        verbose=False,
    )
    pd.testing.assert_frame_equal(ds.read_dataset(tmp_path), ml_dataset["frame"])


def test_the_order_is_a_function_of_the_rows(ml_dataset) -> None:
    frame = ml_dataset["frame"]
    shuffled = frame.sample(frac=1.0, random_state=7).reset_index(drop=True)
    for _, year in shuffled.groupby("year", sort=True):
        again = ds._in_fixed_order(year)
        stored = frame.loc[frame["year"] == year["year"].iloc[0]].reset_index(drop=True)
        pd.testing.assert_frame_equal(again, stored)
