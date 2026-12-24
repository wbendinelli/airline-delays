"""ADR-0035: which settings the predictor fits, and which the pilots before it fitted."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from airline_delays.prediction import complexity_ladder as cl
from airline_delays.prediction import learner_benchmark as lb
from airline_delays.prediction import run as prediction_run
from airline_delays.prediction import train as tx
from airline_delays.prediction import xgboost_tuning as xt

REPORT_DIR = Path(__file__).resolve().parents[1] / "reports" / "prediction"


def _json(name: str) -> dict[str, Any]:
    return json.loads((REPORT_DIR / name).read_text(encoding="utf-8"))


@pytest.mark.parametrize("horizon", list(tx.HORIZONS))
def test_the_adopted_changes_are_the_frozen_candidate(horizon: str) -> None:
    """Every change of the committed file and no other, on top of the settings before."""
    frozen = _json("xgboost_adoption_candidates.json")
    changes = frozen["horizons"][horizon]["changes"]
    assert tx.ADOPTED_CHANGES[frozen["target"]][horizon] == changes
    settings = tx.settings_for("late15_arr", horizon)
    assert settings == {**tx.DEFAULT_PARAMS, **changes}
    assert settings["n_estimators"] == 3000 and settings["random_state"] == 0


def test_only_one_target_changes() -> None:
    """The other targets of the fixed split keep the settings before ADR-0035."""
    assert set(tx.ADOPTED_CHANGES) == {"late15_arr"}
    for target in set(prediction_run.FIXED_TARGETS) - {"late15_arr"}:
        for horizon in tx.HORIZONS:
            assert tx.settings_for(target, horizon) == tx.DEFAULT_PARAMS
    with pytest.raises(KeyError, match="unknown horizon"):
        tx.settings_for("late15_arr", "D-3")


def test_the_settings_before_are_those_of_the_run_that_was_replaced() -> None:
    """The earlier settings by their own name, equal to what the kept copy of the run records."""
    before = tx.settings_before_adr_0035()
    assert before == tx.DEFAULT_PARAMS and before is not tx.DEFAULT_PARAMS
    recorded = _json(prediction_run.BEFORE_ADR_0035_NAME)["meta"]["params"]
    assert recorded == prediction_run._reported(before)
    assert tx.settings_before_adr_0035({"max_depth": 1}) == {**before, "max_depth": 1}
    assert _json("xgboost_tuning_choice.json")["stored_settings"] == before


@pytest.mark.parametrize("params", [None, {}, {"n_estimators": 4}])
def test_settings_that_are_not_whole_are_refused(ml_dataset: Any, params: Any) -> None:
    """`None`, an empty set and a part of one all stop: none of them picks a set in silence."""
    frame = ml_dataset["frame"]
    with pytest.raises(ValueError, match="not a full set of settings"):
        tx.train(frame, frame, horizon="D-1", params=params)


def test_the_pilots_read_the_run_of_their_time() -> None:
    """The copy, and not the file that every new run writes."""
    copy = REPORT_DIR / "rolling_before_adr_0035.json"
    assert cl.REFERENCE_PATH == lb.REFERENCE_PATH == copy
    assert xt._stored() == _json(copy.name)
    beside = prediction_run.dataset_beside(copy)
    assert beside.name == "dataset_before_adr_0035.json"
    assert json.loads(beside.read_text(encoding="utf-8"))["table_sha256"] == cl.TABLE_SHA256


def test_the_stored_run_records_the_settings_of_the_code() -> None:
    """A change of the settings asks for a new run. Reads the committed files only."""
    rolling, fixed = _json("rolling.json"), _json("fixed.json")
    recorded = {rolling["target"]: rolling["meta"]["params"]}
    for by_target in (recorded, fixed["meta"]["params"]):
        for target, by_horizon in by_target.items():
            assert set(by_horizon) == set(tx.HORIZONS)
            for horizon, used in by_horizon.items():
                now = prediction_run._reported(tx.settings_for(target, horizon))
                assert used == now, (target, horizon)


def test_the_stored_run_repeats_the_fits_of_the_checks() -> None:
    """The gate of the refit: trees and scores in every digit, in the 16 rolling cells."""
    lines = (REPORT_DIR / "xgboost_adoption_fits.jsonl").read_text(encoding="utf-8").splitlines()
    chosen = {
        (fit["year"], fit["horizon"]): fit
        for fit in map(json.loads, lines)
        if (fit["stage"], fit["setting"]) == ("path", "chosen")
    }
    cells = {
        (fold["test_years"][0], horizon): model
        for fold in _json("rolling.json")["folds"]
        for horizon, model in fold["models"].items()
    }
    assert len(chosen) == 16 and set(cells) == set(chosen)
    for key, model in cells.items():
        fit = chosen[key]
        assert model["best_iteration"] + 1 == fit["trees"], key
        assert {name: model[name] for name in cl.SCORES} == {
            name: fit["scores"][name] for name in cl.SCORES
        }, key
