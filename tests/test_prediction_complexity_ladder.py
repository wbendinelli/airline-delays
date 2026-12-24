"""The ladder of model complexity (`src/airline_delays/prediction/complexity_ladder.py`).

It covers the design matrix of the linear model (means and levels of the training years only,
the flag of a missing number, a level never seen), the arithmetic of the share, the settings
against the protocol, the whole ladder with its page, and a second start after a stop.

It never fits a real fold: every fit is on the small fixture of `tests/fixtures/`, and the
modelling table under `data/derived/ml/` is not read. The fixture holds a few thousand legs, so
no score is asserted.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from airline_delays.prediction import complexity_ladder as cl
from airline_delays.prediction import run as prediction_run
from airline_delays.prediction import split as sp
from airline_delays.prediction import train as tx

ROOT = Path(__file__).resolve().parents[1]
FOLDS = (
    sp.Fold("rolling_2009", "rolling", (2004,), 2005, (2009,)),
    sp.Fold("rolling_2012", "rolling", (2004, 2005), 2009, (2012,)),
)


def _frame(month: list[float], hour: list[float], airline: list[Any]) -> pd.DataFrame:
    """Two numbers and one category of three levels, enough to read a design by eye."""
    return pd.DataFrame(
        {
            "month": np.array(month, dtype="float32"),
            "sched_dep_hour": np.array(hour, dtype="float32"),
            "airline": pd.Categorical(airline, categories=["x", "y", "z"]),
        }
    )


def test_the_design_reads_the_training_years_only() -> None:
    """A later frame is scaled by the training statistics, and its new level is all zeros."""
    train = _frame([1, 3, np.nan], [5, 5, 5], ["x", "z", "z"])
    later = _frame([5, np.nan, 2], [6, np.nan, 5], ["z", "y", None])
    design = cl.LinearDesign.fit(train, ("month", "sched_dep_hour", "airline"))
    # month, hour, the flag of month, then the two levels seen in training.
    assert design.n_columns == 5
    assert design.transform(train).toarray().tolist() == [
        [-1, 0, 0, 1, 0],
        [1, 0, 0, 0, 1],
        [0, 0, 1, 0, 1],
    ]
    assert design.transform(later).toarray().tolist() == [
        [3, 1, 0, 0, 1],
        [0, 0, 1, 0, 0],
        [0, 0, 0, 0, 0],
    ]


def _cell(rule: float, linear: float, boosted: float) -> dict[str, Any]:
    """A cell of the report with the given AUCs, and Brier scores that mirror them."""
    steps = {"rule": rule, "linear": linear, "boosted_trees": boosted}
    return {"steps": {k: {"auc": v, "brier": 1 - v} for k, v in steps.items()}}


def test_the_share_is_a_ratio_of_sums_and_brier_turns_its_sign() -> None:
    """Every number is a sum of powers of two, so the comparisons are exact."""
    long, short = _cell(0.5, 0.625, 0.75), _cell(0.5, 0.5625, 0.5625)
    assert cl.share("auc", [long]) == cl.share("brier", [long]) == 0.5
    assert cl.share("auc", [short]) == 1.0
    assert cl.share("auc", [long, short]) == 0.1875 / 0.3125
    assert cl.share("auc", [_cell(0.5, 0.25, 0.75)]) == -1.0
    assert cl.share("auc", [_cell(0.5, 0.5, 0.5)]) is None


def test_the_settings_are_those_of_the_protocol() -> None:
    """A change of a setting or of the stored run's table has to be made here too."""
    assert cl.LINEAR_PARAMS == {"C": 1.0, "solver": "lbfgs", "tol": 0.00001, "max_iter": 2000}
    assert cl.TREE_PARAMS["one_tree"] == {"n_estimators": 1, "learning_rate": 1.0}
    assert cl.TREE_PARAMS["first_round"] == {"n_estimators": 1}
    assert cl.TABLE_SHA256 in (ROOT / cl.PROTOCOL).read_text(encoding="utf-8")
    stored = json.loads(prediction_run.dataset_beside(cl.REFERENCE_PATH).read_text("utf-8"))
    assert stored["table_sha256"] == cl.TABLE_SHA256


@pytest.fixture(scope="module")
def ladder(ml_dataset: Any, tmp_path_factory: pytest.TempPathFactory) -> Any:
    """The whole ladder on the fixture, against a run of the predictor's own loop on it."""
    out = tmp_path_factory.mktemp("ladder")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(cl, "TABLE_SHA256", cl.table_on_disk(ml_dataset["dir"]))
        patch.setattr(tx, "ADOPTED_CHANGES", {})  # the run of the pilot's time, before ADR-0035
        entries = [
            prediction_run.run_fold(
                fold,
                target=cl.TARGET,
                horizons=cl.HORIZONS,
                dataset_dir=ml_dataset["dir"],
                learner="xgboost",
                sample_rate=1.0,
                jobs=2,
                calibrate=False,
            )
            for fold in FOLDS
        ]
        reference = out / "rolling.json"
        reference.write_text(json.dumps({"target": cl.TARGET, "folds": entries}), encoding="utf-8")
        shutil.copy(ml_dataset["dir"] / "manifest.json", out / "dataset.json")
        report = cl.run(ml_dataset["dir"], out / "report", reference, FOLDS)
        yield {
            "dir": ml_dataset["dir"],
            "out": out / "report",
            "reference": reference,
            "stored": entries,
            "report": report,
        }


def test_the_ladder_on_the_fixture(ladder: Any) -> None:
    """The two ends are the stored run's, the linear fit repeats, and a tree is one tree."""
    report = ladder["report"]
    assert len(report["fits"]) == 4 * len(cl.FITTED)
    assert len(report["cells"]) == 4
    for cell in report["cells"]:
        entry = ladder["stored"][cell["test_year"] == 2012]
        for score in cl.SCORES:
            assert cell["steps"]["rule"][score] == entry["baselines"][cl.RULE][score]
            stored = entry["models"][cell["horizon"]][score]
            assert cell["steps"]["boosted_trees"][score] == stored
        # The rate moves the probabilities of a single tree and not their order.
        one, first = cell["steps"]["one_tree"], cell["variants"]["first_round"]
        assert one["auc"] == pytest.approx(first["auc"], abs=1e-6)
    for fit in report["fits"]:
        assert ("repeat" in fit) is (fit["step"] == "linear")
        if fit["step"] == "linear":
            assert fit["converged"] and fit["repeat"]["scores_equal"]
        else:
            assert fit["trees"] == 1 and fit["leaves"] <= 2 ** tx.DEFAULT_PARAMS["max_depth"]
    page = (ladder["out"] / "complexity_ladder.md").read_text(encoding="utf-8")
    saved = json.loads((ladder["out"] / "complexity_ladder.json").read_text(encoding="utf-8"))
    assert page == cl.render(saved), "a pure rendering"


def test_a_second_start_fits_only_what_is_missing(
    ladder: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Nor does it mix fits: other settings or another table stop it."""
    kept = json.loads((ladder["out"] / "complexity_ladder.json").read_text(encoding="utf-8"))
    lost = kept["fits"].pop()
    (tmp_path / "complexity_ladder.json").write_text(json.dumps(kept), encoding="utf-8")
    calls = []

    def fit(job: cl.Job, *, repeat: bool) -> Any:
        """Note the cell asked for and hand back the record that was taken out."""
        calls.append((job.step, job.fold.name, job.horizon))
        return lost

    monkeypatch.setattr(cl, "fit_cell", fit)
    again = cl.run(ladder["dir"], tmp_path, ladder["reference"], FOLDS)
    assert calls == [(lost["step"], lost["fold"], lost["horizon"])]
    assert again["cells"] == ladder["report"]["cells"]
    monkeypatch.setattr(cl, "LINEAR_PARAMS", {**cl.LINEAR_PARAMS, "C": 2.0})
    with pytest.raises(RuntimeError, match="other settings"):
        cl.run(ladder["dir"], tmp_path, ladder["reference"], FOLDS)
    monkeypatch.setattr(cl, "TABLE_SHA256", "0" * 64)
    with pytest.raises(RuntimeError, match="has the digest"):
        cl.run(ladder["dir"], tmp_path / "other", ladder["reference"], FOLDS)
