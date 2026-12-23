"""The diagnostics of the ladder: their arithmetic by hand, and one pass on the fixture.

[Extension] on the predictor. Covers `complexity_ladder_diagnostics`, which follows the section
"Diagnostics after the ladder" of `docs/notes/complexity-ladder-2026-12-23.md`: the stopping
rules, the AUC inside months, the change of level, the agreement of two orders, the declared
folds and settings, and that every reading runs and the page is written.

It never fits a real fold: the one test that fits uses the few thousand legs of `tests/fixtures/`
and asserts no score. Run it with
`uv run pytest tests/test_prediction_complexity_ladder_diagnostics.py`.
"""

from __future__ import annotations

import json
from typing import Any

import numpy as np
import pytest

from airline_delays.prediction import complexity_ladder as cl
from airline_delays.prediction import complexity_ladder_diagnostics as cd
from airline_delays.prediction import split as sp


def test_the_stopping_rules_count_trees() -> None:
    """Patience ends the count early, and ties keep the first round."""
    loss = [5.0, 4.0, 4.5, 4.6, 3.0]
    assert cd.stop_at(loss, 2) == 2  # two rounds without gain end it before the last
    assert cd.stop_at(loss, 3) == 5
    assert cd.stop_at(loss, None) == 5
    assert cd.stop_at([0.5, 0.7, 0.7, 0.6], None, larger=True) == 2  # the first of two equals


def test_the_auc_inside_groups_ignores_the_order_between_them() -> None:
    """Two months in the wrong order cost the pooled AUC and not the one inside months."""
    y = np.array([0.0, 1.0, 0.0, 1.0])
    p = np.array([0.8, 0.9, 0.1, 0.2])
    month = np.array([1, 1, 2, 2])
    assert cd.scores(y, p)["auc"] == 0.75
    assert cd.within(y, p, month) == 1.0


def test_moving_the_level_keeps_the_order() -> None:
    """The change of level reaches the mean asked for and moves no flight past another."""
    p = np.array([0.1, 0.2, 0.6])
    moved = cd.shifted_to(p, 0.5)
    assert moved.mean() == pytest.approx(0.5)
    assert (np.argsort(moved) == np.argsort(p)).all()


def test_two_opposite_orders_share_nothing() -> None:
    """A model against its own reverse: correlation of minus one and no shared top tenth."""
    rng = np.random.default_rng(0)
    p = rng.random(400)
    y = (rng.random(400) < p).astype("float64")
    out = cd.compare(y, p, 1 - p, np.repeat([1, 2], 200), np.arange(400) % 2 == 0)
    assert out["all"]["rank_correlation"] == pytest.approx(-1.0)
    assert out["all"]["auc_linear"] + out["all"]["auc_trees"] == pytest.approx(1.0)
    assert out["top_tenth"]["shared"] == 0.0
    assert out["with_inbound_leg"]["n"] == out["without_inbound_leg"]["n"] == 200


def test_the_tasks_name_folds_of_the_predictor_and_settings_that_are_declared() -> None:
    """No task outside the rolling origin, and the linear model is that of the ladder."""
    years = {fold.test_years[0] for fold in sp.rolling_origin()}
    assert {year for _, year, _ in cd.TASKS} <= years
    assert cd._settings()["linear"] == cl.LINEAR_PARAMS


def test_every_reading_runs_on_the_fixture_and_the_page_is_written(
    ml_dataset: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A few rounds on a few thousand legs. No score is asserted."""
    fold = sp.Fold("rolling_2012", "rolling", (2004, 2005), 2009, (2012,))
    monkeypatch.setattr(cd, "_fold", lambda year: fold)
    settings = {**cd._settings(), "threads": 2, "rounds": 12, "seeds": [0, 1], "logged_rounds": 12}
    root, cell = ml_dataset["dir"], (2012, "D-1")
    tasks = {
        f"{kind} 2012 D-1": cd._work(kind, *cell, root, settings) | {"seconds_total": 1.0}
        for kind in ("cell", "seeds", "hold_out", "window", "probes", "logged", "hold_out_months")
    }
    whole = tasks["cell 2012 D-1"]
    kept = whole["rules"]["log_loss_patience_40"]
    line = {
        "step": "linear",
        "test_year": 2012,
        "horizon": "D-1",
        **whole["linear"]["test"],
    }
    stored = {"best_iteration": kept["trees"] - 1, "auc": kept["test"]["auc"]}
    report: dict[str, Any] = {
        "meta": {"table_sha256": "x", "versions": {}},
        "starts": [],
        "tasks": tasks,
        "seconds": {"fits": 1, "fitting": 1.0, "total": 1.0},
    }
    report["checks"] = cd.checks(
        report,
        {"folds": [{"test_years": [2012], "models": {"D-1": stored}}]},
        {"fits": [line]},
    )
    report["lead_against_seeds"] = cd.lead_against_seeds(report, {"fits": [line]})
    assert report["checks"][0]["trees_auc_difference"] == 0
    assert report["checks"][0]["linear_auc_difference"] == 0
    parts = tasks["hold_out 2012 D-1"]["n"]
    assert min(parts.values()) > 0
    page = cd.render(json.loads(json.dumps(report)))
    assert all(f"## {letter}" in page for letter in "ABCDEFGHI")
