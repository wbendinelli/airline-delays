"""`prediction.run.run` on the committed fixture: the folds, the guards and the report.

The orchestrator behind `reports/prediction/`, run end to end in seconds. The
fixture holds three routes in 2004, 2009 and 2012 with a few legs filed in the
years after, so the folds of ADR-0009 do not exist in it: two folds over the
years it does hold take their place, and the trees are few and shallow. The
scores mean nothing here and none is asserted; what is asserted is that every
artefact is written, agrees with the others, and is not written at all when a
leakage or integrity check fails.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import pandas as pd
import pytest

from airline_delays.prediction import dataset as ds
from airline_delays.prediction import evaluate as ev
from airline_delays.prediction import leakage as lk
from airline_delays.prediction import run as prediction_run
from airline_delays.prediction import split as sp
from airline_delays.prediction import train as tx

FOLDS = (
    sp.Fold("rolling_2009", "rolling", (2004,), 2005, (2009,)),
    sp.Fold("rolling_2012", "rolling", (2004, 2005), 2009, (2012,)),
)
FIXED = sp.Fold("fixed", "fixed", (2004, 2005), 2009, (2012, 2013))
ADOPTED = {"late15_arr": {"D-1": {"n_estimators": 6}, "H-1": {"max_depth": 2, "gamma": 0.5}}}
"""Changes in the shape of ADR-0035, small enough for the fixture."""


@pytest.fixture(scope="module")
def on_fixture(built, staged_tree: Path):
    """The module constants `run` reads, pointed at the fixture's layers."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(ds, "FACT_PATH", built["analysis"] / "fact_group_route_month.parquet")
        patch.setattr(ds, "STAGED_DIR", staged_tree)
        patch.setattr(sp, "rolling_origin", lambda test_years: FOLDS)
        patch.setattr(sp, "fixed_split", lambda: FIXED)
        patch.setattr(
            tx, "DEFAULT_PARAMS", {**tx.DEFAULT_PARAMS, "n_estimators": 8, "max_depth": 3}
        )
        patch.setattr(tx, "ADOPTED_CHANGES", ADOPTED)
        yield


@pytest.fixture(scope="module")
def artefacts(on_fixture, ml_dataset, tmp_path_factory) -> dict[str, Any]:
    """One run, and every file it wrote."""
    out = tmp_path_factory.mktemp("prediction")
    returned = prediction_run.run(dataset_dir=ml_dataset["dir"], out_dir=out, jobs=2)
    read = {path.name: json.loads(path.read_text(encoding="utf-8")) for path in out.glob("*.json")}
    return {"dir": out, "returned": returned, **read}


def _usable(frame: pd.DataFrame, target: str, years: tuple[int, ...]) -> int:
    return int((frame["year"].isin(years) & frame[target].notna()).sum())


def test_every_artefact_is_written(artefacts) -> None:
    assert {path.name for path in artefacts["dir"].iterdir()} == {
        "calibration.json",
        "dataset.json",
        "fixed.json",
        "importance.json",
        "leakage.json",
        "results.md",
        "rolling.json",
    }


def test_the_loop_scores_every_fold_and_horizon(artefacts, ml_dataset) -> None:
    entries = artefacts["rolling.json"]["folds"]
    assert [entry["name"] for entry in entries] == [fold.name for fold in FOLDS]
    for fold, entry in zip(FOLDS, entries, strict=True):
        frame, target = ml_dataset["frame"], prediction_run.MAIN_TARGET
        assert entry["n_train"] == _usable(frame, target, fold.train_years)
        assert entry["n_valid"] == _usable(frame, target, (fold.valid_year,))
        assert entry["n_test"] == _usable(frame, target, fold.test_years)
        assert set(entry["baselines"]) == set(ev.BASELINES)
        for horizon, features in tx.HORIZONS.items():
            model = entry["models"][horizon]
            assert model["n_features"] == len(features)
            assert model["n"] == entry["n_test"]
            assert 0 <= model["auc"] <= 1
            assert entry["linked_subset"][horizon]["n"] <= entry["n_test"]
            bins = artefacts["calibration.json"][fold.name][horizon]
            assert sum(row["n"] for row in bins) == entry["n_test"]


def test_the_fixed_split_covers_the_four_targets(artefacts, ml_dataset) -> None:
    entries = {entry["target"]: entry for entry in artefacts["fixed.json"]["folds"]}
    assert tuple(entries) == prediction_run.FIXED_TARGETS
    # `cancelled` is defined on every scheduled flight, so it is scored on more rows.
    scheduled = int(ml_dataset["frame"]["year"].isin(FIXED.test_years).sum())
    assert entries["cancelled"]["n_test"] == scheduled > entries["late15_arr"]["n_test"]


def test_the_run_records_the_settings_it_used(artefacts, on_fixture) -> None:
    """By horizon in the rolling origin, by target too in the fixed split, and on the page."""
    base = prediction_run._reported(tx.DEFAULT_PARAMS)
    adopted = {horizon: base | changes for horizon, changes in ADOPTED["late15_arr"].items()}
    assert artefacts["rolling.json"]["meta"]["params"] == adopted
    fixed = artefacts["fixed.json"]["meta"]["params"]
    assert set(fixed) == set(prediction_run.FIXED_TARGETS)
    for target, used in fixed.items():
        expected = adopted if target == "late15_arr" else dict.fromkeys(tx.HORIZONS, base)
        assert used == expected, target
    page = (artefacts["dir"] / "results.md").read_text(encoding="utf-8")
    assert "| `n_estimators` | 6 | 8 | 8 |" in page
    assert "| `gamma` | library default | 0.5 | library default |" in page
    stored = json.dumps([artefacts["rolling.json"]["folds"], artefacts["fixed.json"]["folds"]])
    assert '"params"' not in stored


def test_the_importance_is_of_the_last_fold(artefacts) -> None:
    importance = artefacts["importance.json"]
    assert importance["fold"] == FOLDS[-1].name
    for horizon, features in tx.HORIZONS.items():
        assert {row["feature"] for row in importance["horizons"][horizon]} == set(features)


def test_the_run_carries_the_digest_of_the_table(artefacts, ml_dataset) -> None:
    built = json.loads((ml_dataset["dir"] / "manifest.json").read_text(encoding="utf-8"))
    assert artefacts["dataset.json"]["table_sha256"] == built["table_sha256"]


def test_the_accounting_adds_up(artefacts) -> None:
    for row in artefacts["dataset.json"]["accounting"]["by_year"]:
        assert row["scheduled"] == row["targets_available"] + sum(row["excluded"].values())


def test_the_leakage_checks_ran_and_passed(artefacts) -> None:
    checks = artefacts["leakage.json"]["checks"]
    assert [check["name"] for check in checks] == list(lk.FAMILY)
    assert all(check["passed"] for check in checks)
    assert "predates" not in (artefacts["dir"] / "results.md").read_text(encoding="utf-8")


def test_the_page_is_a_rendering_of_the_json(artefacts, tmp_path: Path) -> None:
    for source in artefacts["dir"].glob("*.json"):
        shutil.copy(source, tmp_path / source.name)
    page = (artefacts["dir"] / "results.md").read_text(encoding="utf-8")
    assert prediction_run.render(tmp_path).read_text(encoding="utf-8") == page
    for entry in artefacts["rolling.json"]["folds"]:
        assert f"| {entry['test_years'][0]} | {entry['n_test']:,d} |" in page


def test_a_leak_stops_the_run_before_any_model(on_fixture, ml_dataset, tmp_path: Path) -> None:
    """The guard is wired in: a feature that reads its own month leaves no result behind."""
    leaked, out = tmp_path / "ml", tmp_path / "out"
    shutil.copytree(ml_dataset["dir"], leaked)
    part = leaked / "year=2004" / "part-0.parquet"
    frame = pd.read_parquet(part)
    frame["route_late15_l1"] = frame.groupby("ym")["late15_arr"].transform("mean").astype("float32")
    frame.to_parquet(part, index=False)
    with pytest.raises(AssertionError, match="lag_windows_closed"):
        prediction_run.run(dataset_dir=leaked, out_dir=out, jobs=2)
    assert not (out / "rolling.json").exists()
    assert not (out / "results.md").exists()
