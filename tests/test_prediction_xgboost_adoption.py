"""The two checks before the searched settings are adopted: the rules, the gates and the page.

[Extension] on the predictor. Covers `xgboost_adoption`, which follows
`docs/notes/xgboost-adoption-checks-2026-12-24.md`. It fits only a few trees on the legs of
`tests/fixtures/`, never a real fold, and asserts no score. Run it with
`uv run pytest tests/test_prediction_xgboost_adoption.py`.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from airline_delays.prediction import complexity_ladder as cl
from airline_delays.prediction import split as sp
from airline_delays.prediction import train as tx
from airline_delays.prediction import xgboost_adoption as xa
from airline_delays.prediction import xgboost_tuning as xt

CHOICE: dict[str, Any] = {
    "horizons": {
        "D-1": {"chosen": "trial-18", "changes": {"n_estimators": 3000, "max_depth": 8}},
        "H-1": {"chosen": "trial-11", "changes": {"n_estimators": 3000, "max_depth": 9}},
    }
}


def _fit(stage: str, horizon: str, year: int, setting: str, seed: int, **scores: float) -> Any:
    """A kept fit with the fields the rule, the gate and the report read."""
    return {
        "key": f"{stage} {horizon} {year} {setting} seed-{seed}",
        "stage": stage,
        "horizon": horizon,
        "year": year,
        "setting": setting,
        "seed": seed,
        "trees": 10,
        "trees_grown": 50,
        "limit": 1200,
        "scores": {
            "n": 1000, "auc": 0.7, "pr_auc": 0.5, "brier": 0.15, "log_loss": 0.5,
            "late": 0.2, "mean_predicted": 0.25,
        } | scores,
        "top": {
            str(percent): {"flights": percent * 10, "late": percent * 5, "tied": 1, "tied_inside": 1}
            for percent in xa.TOP
        },
        "seconds": 1.0,
        "seconds_total": 2.0,
        "finished_at": "2026-12-24T01:10:00-0300",
        "start": {
            "started_at": "2026-12-24T01:00:00-0300",
            "git_commit": "x",
            "load_average": 1.0,
            "table_sha256": cl.TABLE_SHA256,
            "versions": cl._versions(),
        },
    }  # fmt: skip


def _check_1(single: float, chosen: float, slope: float = 0.0) -> tuple[list[Any], list[Any]]:
    """The fits of the search and those of check 1. `slope` widens the single change's seeds."""
    searched, own = [], []
    for horizon, entry in CHOICE["horizons"].items():
        for year in (2004, 2005):
            for seed in xt.SEEDS:
                for name, value in ((xt.STORED, 0.52), (entry["chosen"], chosen)):
                    searched.append(_fit("search", horizon, year, name, seed, log_loss=value))
                value = single + slope * (seed - 2)
                own.append(_fit("search", horizon, year, "single", seed, log_loss=value))
    return searched, own


def test_the_single_change_alters_one_setting() -> None:
    """One value of the predictor's settings, on the search years, 20 fits."""
    assert xa.SINGLE == {"max_cat_to_onehot": 1000}
    assert tx.DEFAULT_PARAMS["max_cat_to_onehot"] == 4
    tasks = xa.single_tasks()
    assert len(tasks) == len({task.key for task in tasks}) == 20
    assert all(dict(task.params) == xa.SINGLE for task in tasks)
    assert max(year for task in tasks for year in task.fold.years) < min(sp.ROLLING_TEST_YEARS)


def test_level_is_a_lead_not_wider_than_the_larger_spread() -> None:
    """A tie with the spread is level, and so is a single change that is ahead."""
    assert xa.level(0.5, [0.1, 0.5])
    assert not xa.level(0.51, [0.1, 0.5])
    assert xa.level(-3.0, [0.0, 0.0])


@pytest.mark.parametrize(
    ("single", "slope", "kept"),
    [
        (0.41, 0.0, "chosen"),
        (0.41, 0.003, "single"),
        (0.41, 0.002, "chosen"),
        (0.39, 0.0, "single"),
    ],
)
def test_the_candidate_follows_the_rule(single: float, slope: float, kept: str) -> None:
    """The lead is 0.01 in the first three: spreads of 0, 0.012 and 0.008 stand against it."""
    entry = xa.candidates(*_check_1(single, 0.40, slope), CHOICE)["horizons"]["D-1"]
    assert entry["candidate"] == kept
    assert entry["lead_of_chosen"] == pytest.approx(single - 0.40)
    assert entry["settings"]["single"]["spread"] == pytest.approx(4 * slope)
    assert entry["changes"] == (
        xa.SINGLE if kept == "single" else CHOICE["horizons"]["D-1"]["changes"]
    )


def test_the_rule_needs_every_fit_of_check_1() -> None:
    """A missing seed stops the freeze."""
    searched, own = _check_1(0.41, 0.40)
    with pytest.raises(RuntimeError, match="not finished"):
        xa.candidates(searched, own[:-1], CHOICE)


def test_check_2_waits_for_committed_candidates(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No fit is made while the file is absent, not committed or not what the fits give."""

    def git(*args: str) -> None:
        """A git command in the temporary repository."""
        who = ["-c", "user.name=t", "-c", "user.email=t@localhost"]
        subprocess.run(["git", "-C", str(tmp_path), *who, *args], check=True, capture_output=True)

    def started(root: Path) -> None:
        """Stands where the fits would begin."""
        raise LookupError("past the freeze")

    files = (*_check_1(0.41, 0.40), CHOICE)
    monkeypatch.setattr(xa, "_files", lambda out_dir: files)
    monkeypatch.setattr(xt, "new_start", started)
    git("init")
    git("commit", "--allow-empty", "-m", "first")
    with pytest.raises(RuntimeError, match="not what"):
        xa.run_path(tmp_path, tmp_path)
    document = xa.run_freeze(tmp_path)
    with pytest.raises(RuntimeError, match="not committed"):
        xa.run_path(tmp_path, tmp_path)
    git("add", ".")
    git("commit", "-m", "freeze")
    with pytest.raises(LookupError, match="past the freeze"):
        xa.run_path(tmp_path, tmp_path)
    document["horizons"]["D-1"]["candidate"] = "single"
    cl._write(tmp_path / "xgboost_adoption_candidates.json", document)
    git("commit", "-am", "another")
    with pytest.raises(RuntimeError, match="not what"):
        xa.run_path(tmp_path, tmp_path)


def test_check_2_is_48_fits_of_seed_0() -> None:
    """Three settings, eight years and two horizons, each setting with its own changes."""
    tasks = xa.path_tasks(CHOICE, xa.SETTINGS, sp.ROLLING_TEST_YEARS)
    assert len(tasks) == len({task.key for task in tasks}) == 48
    assert {task.seed for task in tasks} == {0}
    for task in tasks:
        assert dict(task.params) == xa.changes(CHOICE, task.horizon, task.setting)
    assert xa.changes(CHOICE, "H-1", "stored") == {}


def test_the_top_is_rounded_up_and_ties_keep_the_order_of_the_table() -> None:
    """Of 21 flights 10% is three: the highest, then the first two of the four that tie."""
    p = np.full(21, 0.1)
    p[[4, 7, 11, 15]] = 0.5
    p[20] = 0.9
    y = np.zeros(21)
    y[[7, 11, 15]] = 1.0
    assert xa.top_of(y, p, 10) == {"flights": 3, "late": 1, "tied": 4, "tied_inside": 2}
    assert xa.top_of(y, p, 5)["flights"] == 2
    assert xa.top_of(y[:20], p[:20], 5)["flights"] == 1
    assert xa.top_of(y[::-1], p[::-1], 10)["late"] == 2


STORED_RUN: dict[str, Any] = {
    "folds": [
        {
            "test_years": [year],
            "models": {
                h: {"best_iteration": 9, "auc": 0.7, "pr_auc": 0.5, "brier": 0.15}
                for h in xa.HORIZONS
            },
        }
        for year in sp.ROLLING_TEST_YEARS
    ]
}


def _path(**scores: dict[str, float]) -> list[Any]:
    """The 48 fits of check 2; `scores` replaces some of a setting's."""
    return [
        _fit("path", horizon, year, setting, 0, **scores.get(setting, {}))
        for year in sp.ROLLING_TEST_YEARS
        for horizon in xa.HORIZONS
        for setting in xa.SETTINGS
    ]


def test_gate_0_asks_for_every_digit_in_every_cell() -> None:
    """The last digit of one score, one tree more, or a missing cell is seen."""
    fits = _path()
    assert [row["equal"] for row in xa.gate(fits, STORED_RUN)] == [True] * 16
    fits[0]["scores"]["pr_auc"] = np.nextafter(0.5, 1.0)
    fits[3]["trees"] = 11
    assert [(row["horizon"], row["test_year"]) for row in xa.gate(fits, STORED_RUN) if not row["equal"]] == [
        ("D-1", 2006), ("H-1", 2006),
    ]  # fmt: skip
    with pytest.raises(RuntimeError, match="not fitted in every cell"):
        xa.gate(fits[3:], STORED_RUN)


TUNING: dict[str, Any] = {
    "cells": [
        {
            "horizon": horizon,
            "test_year": year,
            "scores": {s: {"spread_stored": 0.004} for s in ("auc", "pr_auc", "brier", "log_loss")},
        }
        for horizon in xa.HORIZONS
        for year in sp.ROLLING_TEST_YEARS
    ]
}


@pytest.mark.parametrize(("gains", "losses", "met"), [(4, 0, False), (5, 0, True), (8, 1, False)])
def test_the_criterion_needs_five_gains_and_no_loss(gains: int, losses: int, met: bool) -> None:
    """AUC turns up in the first years and Brier up, which is worse, in the first few."""
    fits = _path()
    for fit in fits:
        place = sp.ROLLING_TEST_YEARS.index(fit["year"])
        if fit["setting"] == "chosen":
            fit["scores"]["auc"] += 0.005 if place < gains else 0.003
            fit["scores"]["brier"] += 0.005 if place < losses else 0.003
    cells = [xa.compare(fits, TUNING, "D-1", year) for year in sp.ROLLING_TEST_YEARS]
    counts = xa.summarise(cells, "chosen")
    assert (counts["auc"]["gain"], counts["auc"]["within"]) == (gains, 8 - gains)
    assert counts["brier"]["loss"] == losses
    assert counts["meets_criterion"] is met
    assert "gain" not in counts["pr_auc"]
    assert not xa.summarise(cells, "single")["meets_criterion"]


def test_the_described_readings_by_hand() -> None:
    """The year's share is 0.2, so always answering it has a Brier score of 0.16."""
    fit = _fit("path", "D-1", 2006, "stored", 0)
    reading = xa.read_fit(fit)
    assert reading["brier_skill"] == pytest.approx(1 - 0.15 / 0.16)
    assert reading["level_difference"] == pytest.approx(0.05)
    top = reading["top"]["10"]
    assert top["late_share"] == pytest.approx(0.5)
    assert top["held"] == pytest.approx(50 / 200)
    assert top["times_the_year"] == pytest.approx(2.5)
    assert not reading["near_limit"]
    assert xa.read_fit(fit | {"trees_grown": 1160})["near_limit"]
    assert not xa.read_fit(fit | {"trees_grown": 1159})["near_limit"]


def _finals() -> list[Any]:
    """The final fits of the search: later years take 3 seconds stored and 5 chosen."""
    fits = []
    for year in sp.ROLLING_TEST_YEARS:
        for horizon in xa.HORIZONS:
            for setting, later in (("stored", 3.0), ("chosen", 5.0)):
                fit = _fit("final", horizon, year, setting, 0)
                fits.append(fit | {"seconds": 1.0 if year == 2006 else later})
    return fits


def test_the_estimate_by_hand() -> None:
    """Growths of 22 and 36, the single change with the larger, and two seconds in 2006."""
    assert xa.growths(_finals(), "D-1") == {"stored": 22.0, "chosen": 36.0, "single": 36.0}
    first = [fit for fit in _path() if fit["year"] == 2006]
    assert xa.estimate(first, _finals()) == pytest.approx(2 * 2 * (22 + 36 + 36) / 3600)


def test_a_fit_on_the_path_is_the_predictors_own(ml_dataset: Any, tmp_path: Path) -> None:
    """One fold of the fixture: the limit reached, the scores of `train`, and one line kept."""
    fold = sp.Fold("rolling_2012", "rolling", (2004, 2005), 2009, (2012,))
    task = xt.Task("path", "D-1", fold, "stored", 0, (("n_estimators", 4),))
    path = tmp_path / "fits.jsonl"
    start = _fit("path", "D-1", 2012, "stored", 0)["start"]
    xt._batch([task], ml_dataset["dir"], path, start, 2, xa.fit_path)
    (fit,) = xt.read_fits(path)
    assert (fit["trees_grown"], fit["limit"]) == (4, 4)
    train, stop, scored = xt.cd._frames(ml_dataset["dir"], "D-1", (2004, 2005), (2009,), (2012,))
    params = tx.settings_before_adr_0035({"n_estimators": 4})
    own = tx.train(train, stop, horizon="D-1", params=params, n_jobs=2)
    assert fit["scores"] == xt.cd.scores(xt.cd._y(scored), own.predict(scored))
    assert fit["top"]["20"]["flights"] == -(-len(scored) * 20 // 100)
    assert xt.make([task], ml_dataset["dir"], path, start, xa.fit_path) == [fit]


def test_the_page_prints_every_table_of_the_protocol() -> None:
    """Every section, from made-up fits, with the verdict read for the frozen candidate."""
    searched, own = _check_1(0.41, 0.40, 0.003)
    frozen = xa.candidates(searched, own, CHOICE)
    fits = [*own, *_path(single={"auc": 0.71}, chosen={"auc": 0.72, "brier": 0.16})]
    report = xa.build_report(fits, frozen, CHOICE, TUNING, STORED_RUN)
    report["estimated_hours_of_check_2"] = 1.5
    report = json.loads(json.dumps(report))
    assert report["judged"]["D-1"]["criterion_met"]
    assert not report["judged"]["D-1"]["counts"]["chosen"]["meets_criterion"]
    page = xa.render(report)
    for heading in (
        "Check 1: the single change on the search years",
        "Gate 0",
        "Check 2: the counts on the predictor's own path",
        "AUC, cell by cell",
        "PR-AUC, cell by cell",
        "Brier, cell by cell",
        "Log loss, cell by cell",
        "The Brier score against the year's share",
        "The level of the predictions",
        "The top of the ranking",
        "Trees kept and seconds",
        "Conditions",
    ):
        assert f"## {heading}\n" in page, heading
    assert "| D-1 | single change | met |" in page
    assert "| D-1 | single change | candidate | AUC | 8 of 8 | 0 of 8 | 0 of 8 |" in page
    assert "| D-1 | chosen | beside it | Brier | 0 of 8 | 0 of 8 | 8 of 8 |" in page
    assert "16 of 16 cells are equal in every digit." in page
    assert "rounds of their limit of trees: none." in page
