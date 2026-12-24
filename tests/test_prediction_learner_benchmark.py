"""The comparison of learners: its gates, its order, its resume, and one run on the fixture.

No score is asserted, for the fixture holds a few thousand legs. What is asserted is that
the gates read what the protocol says, that a stop loses nothing, and that the comparison's
XGBoost is the predictor's own. The candidates are not dependencies of the repository, so
the tests that fit them skip where they are absent.
"""

from __future__ import annotations

import json
import math
import shutil
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from airline_delays.prediction import dataset as ds
from airline_delays.prediction import learner_benchmark as lb
from airline_delays.prediction import run as prediction_run
from airline_delays.prediction import split as sp
from airline_delays.prediction import train as tx

ROOT = Path(__file__).resolve().parents[1]

FOLDS = (
    sp.Fold("rolling_2009", "rolling", (2004,), 2005, (2009,)),
    sp.Fold("rolling_2012", "rolling", (2004, 2005), 2009, (2012,)),
)
CELLS = [(fold, horizon) for fold in ("a", "b") for horizon in ("D-1", "H-1")]


# ------------------------------------------------------------------------- gate 1


def _record(learner: str, cell: tuple[str, str], seed: int, auc: float, brier: float) -> Any:
    return {
        "kind": "fit",
        "learner": learner,
        "fold": cell[0],
        "horizon": cell[1],
        "seed": seed,
        "status": "ok",
        "auc": auc,
        "pr_auc": 0.5,
        "brier": brier,
        "seconds": 1.0,
        "seconds_total": 1.0,
        "kept": 10,
    }


def _records(candidate: str, auc: float, brier: float) -> list[Any]:
    """A reference with mean 0.5, 0.25 and spread 1/64 in both, and one candidate.

    Every number is a sum of powers of two, so the comparisons below are exact.
    """
    step = 1 / 128
    offsets = (-step, 0.0, 0.0, 0.0, step)
    reference = [
        _record("xgboost", cell, seed, 0.5 + offset, 0.25 + offset)
        for cell in CELLS
        for seed, offset in zip(lb.SEEDS, offsets, strict=True)
    ]
    own = [_record(candidate, cell, seed, auc, brier) for cell in CELLS for seed in lb.SEEDS]
    return reference + own


def _gate1(records: list[Any], candidate: str = "lightgbm") -> dict[str, Any]:
    return lb.read_gate1(lb._fits(records), candidate, CELLS)


SPREAD = 1 / 64
WIN = 1 / 32


def test_gate1_passes_when_both_gains_exceed_the_spread() -> None:
    assert _gate1(_records("lightgbm", 0.5 + WIN, 0.25 - WIN))["passed"]


def test_gate1_needs_both_scores() -> None:
    only_brier = _gate1(_records("lightgbm", 0.5, 0.25 - WIN))
    only_auc = _gate1(_records("lightgbm", 0.5 + WIN, 0.25))
    assert not only_brier["passed"] and not only_auc["passed"]
    assert all(c["brier"]["passed"] and not c["auc"]["passed"] for c in only_brier["cells"])
    assert all(c["auc"]["passed"] and not c["brier"]["passed"] for c in only_auc["cells"])


@pytest.mark.parametrize(("auc", "brier"), [(SPREAD, WIN), (WIN, SPREAD)])
def test_a_gain_equal_to_the_spread_does_not_pass(auc: float, brier: float) -> None:
    assert not _gate1(_records("lightgbm", 0.5 + auc, 0.25 - brier))["passed"]


def test_one_cell_of_four_is_enough_to_fail() -> None:
    records = _records("lightgbm", 0.5 + WIN, 0.25 - WIN)
    for record in records:
        if record["learner"] == "lightgbm" and (record["fold"], record["horizon"]) == CELLS[2]:
            record["auc"] = 0.5
    reading = _gate1(records)
    assert [cell["passed"] for cell in reading["cells"]] == [True, True, False, True]
    assert not reading["passed"]


def test_tabm_is_read_over_the_seeds_it_completed() -> None:
    records = _records("tabm", 0.5 + WIN, 0.25 - WIN)
    only_first = [r for r in records if r["learner"] != "tabm" or r["seed"] == 0]
    assert _gate1(only_first, "tabm")["passed"]


def test_tabm_without_seed_zero_in_a_cell_cannot_pass() -> None:
    records = _records("tabm", 0.5 + WIN, 0.25 - WIN)
    for record in records:
        if record["learner"] == "tabm" and record["seed"] == 0 and CELLS[3][0] == record["fold"]:
            record["status"] = "no_scored_epoch"
    reading = _gate1(records, "tabm")
    assert all(cell["passed"] for cell in reading["cells"])
    assert not reading["passed"] and reading["missing"]


def test_a_missing_seed_leaves_a_tree_learner_unread() -> None:
    records = _records("catboost", 0.5 + WIN, 0.25 - WIN)
    short = _gate1(records[:-1], "catboost")
    assert not short["passed"]
    assert len(short["cells"]) == 3, "a cell short of a seed has no reading"
    assert not _gate1(records[1:], "catboost")["passed"], "the reference needs its five seeds"


# ------------------------------------------------------------------------- gate 0


STORED = {"auc": 0.7292478836826837, "brier": 0.1897585153902724, "best_iteration": 63}


def _gate0_cell(**changed: Any) -> dict[str, Any]:
    here = {**STORED, **changed}
    detail = {"best_iteration_from_zero": here.pop("best_iteration")}
    stored = json.loads(json.dumps(STORED))
    return lb.gate0_cell({**json.loads(json.dumps(here)), "detail": detail}, stored)


def test_gate0_passes_on_equal_values_read_back_from_json() -> None:
    assert _gate0_cell()["passed"]


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("auc", math.nextafter(STORED["auc"], 1)),
        ("auc", math.nextafter(STORED["auc"], 0)),
        ("brier", math.nextafter(STORED["brier"], 1)),
        ("brier", None),
        ("best_iteration", 64),
    ],
)
def test_gate0_fails_on_the_last_digit(name: str, value: Any) -> None:
    cell = _gate0_cell(**{name: value})
    assert not cell["passed"]
    assert [key for key in lb.GATE0_VALUES if not cell[key]["equal"]] == [name]


def test_the_protocol_is_frozen_on_the_stored_runs_table() -> None:
    """The digest in the code is the one the note prints and the stored run records."""
    note = (ROOT / lb.PROTOCOL).read_text(encoding="utf-8")
    stored = json.loads((lb.REPORT_DIR / "dataset.json").read_text(encoding="utf-8"))
    assert lb.TABLE_SHA256 in note
    assert stored["table_sha256"] == lb.TABLE_SHA256
    folds = lb._stored_folds(lb.REFERENCE_PATH)
    for fold in lb.comparison_folds():
        for horizon in lb.HORIZONS:
            entry = folds[fold.name]["models"][horizon]
            row = " | ".join(repr(entry[name]) for name in lb.GATE0_VALUES)
            assert f"| `{fold.name}` | {horizon} | {row} |" in note


def test_the_outputs_do_not_touch_those_of_the_first_protocol() -> None:
    assert lb.RESULTS_NAME == "learner_benchmark_second.jsonl"
    assert lb.REPORT_NAME == "learner_benchmark_second"


def _gate(passed: bool) -> dict[str, Any]:
    compared = list(lb.GATE0_VALUES)
    rule = "exact equality"
    return {"kind": "gate0", "passed": passed, "rule": rule, "compared": compared, "cells": []}


def test_the_grid_refuses_without_gate0(tmp_path: Path) -> None:
    results = tmp_path / "results.jsonl"
    with pytest.raises(RuntimeError, match="is not recorded"):
        lb.run_grid(tmp_path, results)
    lb.append_record(results, _gate(False))
    with pytest.raises(RuntimeError, match="did not pass"):
        lb.run_grid(tmp_path, results)
    assert lb.main(["grid", "--dataset-dir", str(tmp_path), "--results", str(results)]) == 2


# ----------------------------------------------------------------- the decision rule


def test_the_decision_rule() -> None:
    def outcome(records: list[Any], passed: bool = True) -> str:
        return lb.build_report([_gate(passed), *records])["decision"]

    losing = [
        *_records("lightgbm", 0.5, 0.25),
        *_records("catboost", 0.5, 0.25),
        *_records("tabm", 0.5, 0.25),
    ]
    winning = [*losing, *_records("catboost", 0.5 + WIN, 0.25 - WIN)]
    assert "XGBoost stays" in outcome(losing)
    assert "CatBoost passed gate 1" in outcome(winning)
    assert "Gate 0 did not pass" in outcome(winning, passed=False)
    assert "not complete" in outcome(losing[:-1])
    out_of_budget = [
        {**r, "status": "not_run"} if r["learner"] == "tabm" and r["seed"] else r for r in losing
    ]
    assert "XGBoost stays" in outcome(out_of_budget)


def test_a_failed_gate0_leaves_gate1_unread() -> None:
    records = _records("lightgbm", 0.5, 0.25)
    unread = lb.render_report(lb.build_report([_gate(False), *records]))
    assert "Not read. Gate 0 did not pass" in unread
    assert "LightGBM does not pass" not in unread
    read = lb.render_report(lb.build_report([_gate(True), *records]))
    assert "- LightGBM does not pass.\n" in read


def test_only_a_complete_candidate_has_a_verdict_on_the_page() -> None:
    records = [
        *_records("lightgbm", 0.5, 0.25),
        *(r for r in _records("catboost", 0.5, 0.25)[:-1] if r["learner"] == "catboost"),
    ]
    page = lb.render_report(lb.build_report([_gate(True), *records]))
    assert "- LightGBM does not pass.\n" in page
    assert "- CatBoost: no reading of gate 1, 3 of 4 cells complete.\n" in page
    assert "- TabM: not fitted.\n" in page


# --------------------------------------------------------------- settings and order


def test_the_settings_are_those_of_the_protocol() -> None:
    lightgbm, catboost = (lb.candidate_params(name, 3) for name in ("lightgbm", "catboost"))
    assert {
        "num_iterations": 1200,
        "early_stopping_round": 40,
        "learning_rate": 0.08,
        "max_depth": 7,
        "num_leaves": 127,
        "bagging_fraction": 0.8,
        "bagging_freq": 1,
        "feature_fraction": 0.8,
        "lambda_l2": 1.0,
        "min_sum_hessian_in_leaf": 20.0,
        "max_bin": 128,
        "seed": 3,
        "num_threads": 8,
    }.items() <= lightgbm.items()
    assert {
        "iterations": 1200,
        "early_stopping_rounds": 40,
        "learning_rate": 0.08,
        "depth": 7,
        "subsample": 0.8,
        "sampling_frequency": "PerTree",
        "rsm": 0.8,
        "l2_leaf_reg": 1.0,
        "border_count": 127,
        "random_seed": 3,
        "thread_count": 8,
    }.items() <= catboost.items()
    assert lb.TABM_TRAINING == {"batch_size": 4096, "max_epochs": 30, "patience": 3}
    assert lb.TABM_MODEL == {}
    assert (lb.TABM_FIT_CAP_SECONDS, lb.TABM_TOTAL_CAP_SECONDS) == (4500, 14400)


def test_every_control_of_the_reference_is_in_the_table() -> None:
    named = {name for control in lb.controls() for name in control.xgboost}
    assert named == {*tx.DEFAULT_PARAMS, "early_stopping_rounds"} - {"random_state"}


def test_the_order_of_the_fits() -> None:
    folds = lb.comparison_folds()
    assert [fold.name for fold in folds] == ["rolling_2006", "rolling_2013"]
    assert folds[0].train_years == (2002, 2003, 2004)
    assert folds[1].train_years == tuple(range(2002, 2012))
    order = lb.grid_order(folds)
    assert list(dict.fromkeys(learner for learner, *_ in order)) == list(lb.LEARNERS)
    assert len(order) == len(set(order)) == 4 * 4 * 5
    assert [seed for learner, _, _, seed in order if learner == "tabm"] == [
        seed for seed in lb.SEEDS for _ in range(4)
    ]


# ------------------------------------------------------------------ the results file


def test_a_cut_line_is_skipped_and_the_next_record_is_whole(tmp_path: Path) -> None:
    path = tmp_path / "results.jsonl"
    lb.append_record(path, {"kind": "one"})
    with path.open("a", encoding="utf-8") as handle:
        handle.write('{"kind": "tw')
    lb.append_record(path, {"kind": "three"})
    assert [record["kind"] for record in lb.read_records(path)] == ["one", "three"]


# ------------------------------------------------------------------- on the fixture


def _shrink(patch: pytest.MonkeyPatch) -> None:
    """Few and shallow trees, a small network and two epochs."""
    patch.setattr(tx, "DEFAULT_PARAMS", {**tx.DEFAULT_PARAMS, "n_estimators": 8, "max_depth": 3})
    patch.setattr(tx, "ADOPTED_CHANGES", {})  # the run of the pilot's time, before ADR-0035
    patch.setattr(lb, "THREADS", 2)
    patch.setattr(lb, "TABM_MODEL", {"k": 4, "d_block": 16, "n_blocks": 2})
    patch.setattr(lb, "TABM_TRAINING", {"batch_size": 256, "max_epochs": 2, "patience": 3})


@pytest.fixture
def small(monkeypatch: pytest.MonkeyPatch, ml_dataset: Any) -> None:
    _shrink(monkeypatch)
    monkeypatch.setattr(lb, "TABLE_SHA256", lb.table_on_disk(ml_dataset["dir"]))


@pytest.fixture(scope="module")
def gate_on_fixture(ml_dataset: Any, tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    """Gate 0 on the fixture, against a run of the predictor's own loop on it."""
    out = tmp_path_factory.mktemp("learners")
    with pytest.MonkeyPatch.context() as patch:
        _shrink(patch)
        patch.setattr(lb, "TABLE_SHA256", lb.table_on_disk(ml_dataset["dir"]))
        entries = [
            prediction_run.run_fold(
                fold,
                target=lb.TARGET,
                horizons=lb.HORIZONS,
                dataset_dir=ml_dataset["dir"],
                learner="xgboost",
                sample_rate=1.0,
                jobs=2,
                calibrate=False,
            )
            for fold in FOLDS
        ]
        reference = out / "rolling.json"
        reference.write_text(json.dumps({"target": lb.TARGET, "folds": entries}), encoding="utf-8")
        shutil.copy(ml_dataset["dir"] / "manifest.json", out / "dataset.json")
        gate = lb.run_gate0(ml_dataset["dir"], out / "results.jsonl", reference, FOLDS)
    return {
        "dir": ml_dataset["dir"],
        "results": out / "results.jsonl",
        "reference": reference,
        "gate": gate,
    }


@pytest.fixture
def gated(small: None, gate_on_fixture: dict[str, Any], tmp_path: Path) -> dict[str, Any]:
    """A copy of the results after gate 0, which a test may add to."""
    results = tmp_path / "results.jsonl"
    shutil.copy(gate_on_fixture["results"], results)
    return {**gate_on_fixture, "results": results}


def test_the_reference_is_the_predictors_own_fit(gated: dict[str, Any]) -> None:
    """Equal to the last digit, though the predictor's loop fits both horizons in one process."""
    assert gated["gate"]["passed"]
    for cell in gated["gate"]["cells"]:
        assert all(cell[name]["here"] == cell[name]["stored"] for name in lb.GATE0_VALUES)
        assert all(rows["here"] == rows["stored"] for rows in cell["rows"].values())


def _stand_in(job: lb.Job) -> lb.Outcome:
    """A fit that costs nothing, for the tests of the order and the resume."""
    record = _record(job.learner, (job.fold.name, job.horizon), job.seed, 0.5, 0.25)
    return lb.Outcome(record, np.array([0.0, 1.0]), np.array([0.2, 0.7]))


def test_a_recorded_fit_is_not_fitted_again(
    gated: dict[str, Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[tuple[str, str, str, int]] = []

    def fit(job: lb.Job) -> lb.Outcome:
        calls.append((job.learner, job.fold.name, job.horizon, job.seed))
        if len(calls) == 40:
            raise KeyboardInterrupt
        return _stand_in(job)

    monkeypatch.setattr(lb, "fit_apart", fit)
    with pytest.raises(KeyboardInterrupt):
        lb.run_grid(gated["dir"], gated["results"], FOLDS)
    lb.run_grid(gated["dir"], gated["results"], FOLDS)
    # 80 fits less the 4 of gate 0, and the one that was cut is tried twice.
    assert len(calls) == 80 - 4 + 1
    assert not [key for key in calls if key[0] == "xgboost" and key[-1] == 0]
    assert len(set(calls)) == 76
    lb.run_grid(gated["dir"], gated["results"], FOLDS)
    assert len(calls) == 77


def test_gate0_resumes_without_refitting(
    gated: dict[str, Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    """A stop after two fits: the next start fits the other two and reads the same gate."""
    lines = gated["results"].read_text(encoding="utf-8").splitlines(keepends=True)
    recorded = {lb._key(r): r for r in map(json.loads, lines) if r["kind"] == "fit"}
    gated["results"].write_text("".join(lines[:3]), encoding="utf-8")
    fitted = []

    def fit(job: lb.Job) -> Any:
        fitted.append((job.learner, job.fold.name, job.horizon, job.seed))
        return recorded[fitted[-1]]

    monkeypatch.setattr(lb, "fit_and_score", fit)
    again = lb.run_gate0(gated["dir"], gated["results"], gated["reference"], FOLDS)
    assert fitted == list(recorded)[2:]
    assert again == gated["gate"]


def test_the_commands_of_the_protocol(
    gated: dict[str, Any],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Gate 0, the grid and the report as they are typed, with their last lines and codes."""
    monkeypatch.setattr(lb, "comparison_folds", lambda: FOLDS)
    monkeypatch.setattr(lb, "fit_apart", _stand_in)
    paths = ["--dataset-dir", str(gated["dir"]), "--results", str(gated["results"])]
    paths += ["--reference", str(gated["reference"]), "--out", str(tmp_path / "out")]
    assert lb.main(["gate0", *paths]) == 0
    assert capsys.readouterr().out.endswith("gate 0 passes\n")
    assert lb.main(["grid", *paths]) == 0
    assert "grid finished: 80 fits recorded." in capsys.readouterr().out
    assert lb.main(["report", *paths]) == 0
    page = (tmp_path / "out" / f"{lb.REPORT_NAME}.md").read_text(encoding="utf-8")
    assert page.count("| equal |") == 12 and "not equal" not in page

    stored = json.loads(gated["reference"].read_text(encoding="utf-8"))
    stored["folds"][0]["models"]["D-1"]["best_iteration"] += 1
    moved = tmp_path / "rolling.json"
    moved.write_text(json.dumps(stored), encoding="utf-8")
    shutil.copy(gated["dir"] / "manifest.json", tmp_path / "dataset.json")
    assert lb.main(["gate0", *paths, "--reference", str(moved)]) == 1
    assert capsys.readouterr().out.endswith("gate 0 does not pass\n")
    assert lb.main(["grid", *paths]) == 2


def _no_fit(job: lb.Job) -> Any:
    raise AssertionError(f"{job} was fitted")


def test_nothing_runs_on_another_table(
    gated: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The files are hashed: a manifest that names the right digest does not help."""
    monkeypatch.setattr(lb, "fit_and_score", _no_fit)
    other = tmp_path / "other"
    shutil.copytree(gated["dir"], other)
    with next(other.glob("year=*/part-0.parquet")).open("ab") as handle:
        handle.write(b"x")
    fresh = tmp_path / "fresh.jsonl"
    with pytest.raises(lb.Refused, match="has the digest"):
        lb.run_gate0(other, fresh, gated["reference"], FOLDS)
    with pytest.raises(lb.Refused, match="has the digest"):
        lb.run_grid(other, gated["results"], FOLDS)
    assert not fresh.exists()


def test_nothing_runs_against_another_stored_run(
    gated: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(lb, "fit_and_score", _no_fit)
    reference = tmp_path / "rolling.json"
    shutil.copy(gated["reference"], reference)
    (tmp_path / "dataset.json").write_text(json.dumps({"table_sha256": "0" * 64}), "utf-8")
    fresh = tmp_path / "fresh.jsonl"
    with pytest.raises(lb.Refused, match="stored run was fitted on"):
        lb.run_gate0(gated["dir"], fresh, reference, FOLDS)
    assert not fresh.exists()


def test_a_run_does_not_mix_conditions(
    gated: dict[str, Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Neither other library versions nor the file of the first protocol can be added to."""
    monkeypatch.setattr(lb, "fit_and_score", _no_fit)
    first = lb.REPORT_DIR / "learner_benchmark.jsonl"
    before = first.read_bytes()
    with pytest.raises(lb.Refused, match="another table"):
        lb.run_gate0(gated["dir"], first, gated["reference"], FOLDS)
    assert first.read_bytes() == before
    monkeypatch.setattr(lb, "library_versions", lambda: {"xgboost": "0"})
    with pytest.raises(lb.Refused, match="other library versions"):
        lb.run_grid(gated["dir"], gated["results"], FOLDS)


def test_tabm_stops_at_its_budget(gated: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> None:
    """At one second a fit and 2.5 seconds in all, the third fit starts and the fourth does not."""
    monkeypatch.setattr(lb, "fit_and_score", lambda job: _stand_in(job).record)
    monkeypatch.setattr(lb, "TABM_TOTAL_CAP_SECONDS", 2.5)
    records = lb.run_grid(gated["dir"], gated["results"], FOLDS)
    status = [r["status"] for r in records if r.get("learner") == "tabm"]
    assert status == ["ok"] * 3 + ["not_run"] * 17
    assert lb.run_grid(gated["dir"], gated["results"], FOLDS)[-2] == records[-1], "none is retried"


def test_the_encoder_reads_the_training_years_only() -> None:
    levels = ["x", "y"]
    train = pd.DataFrame(
        {
            "month": np.array([1.0, 3.0, np.nan], dtype="float32"),
            "airline": pd.Categorical(["x", "y", None], categories=levels),
        }
    )
    later = pd.DataFrame(
        {
            "month": np.array([5.0, np.nan], dtype="float32"),
            "airline": pd.Categorical([None, "y"], categories=levels),
        }
    )
    encoder = lb.TabularEncoder.fit(train, ("month", "airline"))
    assert encoder.cardinalities == [3]
    x_num, x_cat = encoder.transform(later)
    assert x_num[:, 0].tolist() == [3.0, 0.0], "mean 2, deviation 1, and a null is the mean"
    assert x_cat[:, 0].tolist() == [2, 1]


def test_the_four_learners_end_to_end(
    gated: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    for name in lb.CANDIDATES:
        pytest.importorskip(name)
    monkeypatch.setattr(lb, "SEEDS", (0, 1))
    lb.run_grid(gated["dir"], gated["results"], FOLDS)
    data, page = lb.write_report(gated["results"], tmp_path / "out")
    report = json.loads(data.read_text(encoding="utf-8"))
    assert len(report["fits"]) == 4 * 4 * 2
    for fit in report["fits"]:
        assert fit["status"] == "ok" and fit["kept"] >= 1 and fit["seconds"] >= 0
        assert 0 <= fit["auc"] <= 1 and 0 <= fit["brier"] <= 1
    text = page.read_text(encoding="utf-8")
    assert report["decision"] in text
    assert all(text.count(f"| {lb.LABEL[name]} |") >= 4 for name in lb.LEARNERS)
    assert page.read_text(encoding="utf-8") == lb.render_report(report), "a pure rendering"


@pytest.mark.parametrize("learner", lb.LEARNERS)
def test_the_seed_decides_the_fit(learner: str, small: None, ml_dataset: Any) -> None:
    """Same seed, same predictions; another seed, other predictions."""
    pytest.importorskip(learner)
    first, again, other = (
        lb.fit_apart(lb.Job(ml_dataset["dir"], learner, FOLDS[1], "H-1", seed)).predicted
        for seed in (0, 0, 1)
    )
    assert first is not None and again is not None and other is not None
    np.testing.assert_allclose(first, again, atol=1e-5)
    assert np.abs(first - other).max() > 1e-4


def test_a_tabm_fit_at_its_cap(
    small: None, ml_dataset: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    pytest.importorskip("tabm")
    job = lb.Job(ml_dataset["dir"], "tabm", FOLDS[0], "D-1", 0)
    monkeypatch.setattr(lb, "TABM_FIT_CAP_SECONDS", 0.0)
    nothing = lb.fit_and_score(job)
    assert nothing["status"] == "no_scored_epoch" and nothing["auc"] is None
    monkeypatch.setattr(lb, "TABM_FIT_CAP_SECONDS", 2.0)
    training = {"batch_size": 256, "max_epochs": 10**6, "patience": 10**6}
    monkeypatch.setattr(lb, "TABM_TRAINING", training)
    capped = lb.fit_and_score(job)
    assert capped["status"] == "capped" and capped["kept"] >= 1
    assert capped["auc"] is not None and capped["detail"]["train_seconds"] < 10


def test_catboost_reads_the_missing_category_as_a_level() -> None:
    frame = pd.DataFrame({"airline": pd.Categorical(["x", None]), "month": [1.0, np.nan]})
    matrix = lb._catboost_matrix(frame, ("airline", "month"))
    assert matrix["airline"].tolist() == [0, -1]
    assert str(frame["airline"].dtype) == "category", "the shared frame is not changed"
    assert "airline" in ds.CATEGORICAL
