"""The search over the settings of XGBoost: its draws, its stopping rule, its choice, its counts.

[Extension] on the predictor. Covers `xgboost_tuning`, which follows
`docs/notes/xgboost-tuning-2026-12-24.md`. It fits only synthetic rows and the few thousand legs of
`tests/fixtures/`, never a real fold, and asserts no score. Run it with
`uv run pytest tests/test_prediction_xgboost_tuning.py`.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from airline_delays.prediction import complexity_ladder as cl
from airline_delays.prediction import complexity_ladder_diagnostics as cd
from airline_delays.prediction import dataset as ds
from airline_delays.prediction import split as sp
from airline_delays.prediction import train as tx
from airline_delays.prediction import xgboost_tuning as xt


def test_the_draws_stay_in_the_space_and_repeat() -> None:
    """Fifty trials, the first the stored setting, the threshold only where it is read."""
    trials = xt.draw_trials()
    assert trials == xt.draw_trials()
    assert len(trials) == xt.TRIALS
    assert trials[xt.STORED] == {}
    for name, params in list(trials.items())[1:]:
        assert params["n_estimators"] == xt.MOST_TREES, name
        for setting, (_, low, high) in xt.SPACE.items():
            if setting in params:
                assert low <= params[setting] <= high, (name, setting)
        assert ("max_cat_threshold" in params) == (params["max_cat_to_onehot"] == 4)
        assert params["max_cat_to_onehot"] in xt.ONEHOT


def test_the_search_reads_no_test_year() -> None:
    """Every year of the two steps comes before the first test year, and each step moves on."""
    for fold in xt.STEPS:
        fold.check()
        years = {*fold.train_years, fold.valid_year, *fold.test_years}
        assert max(years) < min(sp.ROLLING_TEST_YEARS)


def _flights(rows: int, levels: int, seed: int) -> pd.DataFrame:
    """Synthetic flights with every column of the day before, some levels rarer than others."""
    rng = np.random.default_rng(seed)
    frame = pd.DataFrame(index=range(rows))
    for name in tx.HORIZONS["D-1"]:
        if name in ds.CATEGORICAL:
            frame[name] = pd.Categorical.from_codes(
                rng.integers(0, levels, rows), categories=[f"L{i}" for i in range(40)]
            )
        else:
            frame[name] = rng.random(rows).astype("float32")
    numbers = [name for name in tx.HORIZONS["D-1"] if name not in ds.CATEGORICAL]
    chance = 0.1 + 0.6 * frame[numbers[0]] * frame[numbers[1]]
    frame[cl.TARGET] = (rng.random(rows) < chance).astype("float32")
    return frame


def test_the_running_log_loss_is_that_of_a_plain_prediction() -> None:
    """Also with category levels that training never had, where the library's own log parts."""
    import xgboost as xgb

    train, stop = _flights(4000, 20, 0), _flights(2000, 40, 1)
    features = list(tx.HORIZONS["D-1"])
    stopper = xt.make_stopper(stop[features], cd._y(stop))
    model = xgb.XGBClassifier(
        **{**tx.DEFAULT_PARAMS, "learning_rate": 0.3, "n_jobs": 2}, callbacks=[stopper]
    )
    model.fit(train[features], train[cl.TARGET])
    losses = stopper.losses
    assert stopper.trees == cd.stop_at(losses, tx.EARLY_STOPPING_ROUNDS)
    assert len(losses) == stopper.trees + tx.EARLY_STOPPING_ROUNDS
    for trees in (1, stopper.trees, len(losses)):
        plain = cd.scores(cd._y(stop), cd._after(model, stop, "D-1", trees))
        assert losses[trees - 1] == pytest.approx(plain["log_loss"], abs=1e-6)
    assert xt.fit_one(train, stop, stop, "D-1", {"n_estimators": 5}, 2)["trees_grown"] == 5


def _fit(stage: str, horizon: str, year: int, setting: str, seed: int, **scores: float) -> Any:
    """A kept fit with the fields the choice and the report read."""
    started = "2026-12-24T01:00:00-0300"
    return {
        "key": f"{stage} {horizon} {year} {setting} seed-{seed}",
        "stage": stage,
        "horizon": horizon,
        "year": year,
        "setting": setting,
        "seed": seed,
        "n_train": 100,
        "trees": 10,
        "trees_grown": 50,
        "stop_log_loss_gap": 0.0,
        "scores": {"auc": 0.7, "pr_auc": 0.5, "brier": 0.2, "log_loss": 0.5} | scores,
        "seconds": 1.0,
        "seconds_total": 2.0,
        "finished_at": "2026-12-24T01:10:00-0300",
        "start": {
            "started_at": started,
            "git_commit": "x",
            "load_average": 1.0,
            "table_sha256": cl.TABLE_SHA256,
            "versions": cl._versions(),
        },
    }


STORED_RUN = {
    "folds": [
        {
            "test_years": [year],
            "n_train": 1000,
            "models": {
                h: {"best_iteration": 9, "seconds": 10.0, "auc": 0.7, "brier": 0.2}
                for h in xt.HORIZONS
            },
        }
        for year in sp.ROLLING_TEST_YEARS
    ]
}


def _search() -> list[Any]:
    """A finished search in which trial 3 leads the first pass and trial 5 the second."""
    fits = []
    for horizon in xt.HORIZONS:
        for number in range(xt.TRIALS):
            for seed in xt.SEEDS if number in (0, 3, 5, 7, 8, 9) else (0,):
                level = {0: 0.52, 3: 0.40, 5: 0.41, 7: 0.42, 8: 0.43, 9: 0.44}.get(number, 0.6)
                if number == 3 and seed > 0:
                    level = 0.45
                for year in (2004, 2005):
                    fits.append(
                        _fit("search", horizon, year, f"trial-{number:02d}", seed, log_loss=level)
                    )
    return fits


def test_the_choice_follows_the_seeds_and_keeps_the_stored_setting_in_view() -> None:
    """The leader of the first pass loses its place when five seeds are averaged."""
    choice = xt.choose(_search(), STORED_RUN)
    entry = choice["horizons"]["D-1"]
    assert entry["ranking"][0]["setting"] == "trial-03"
    assert entry["chosen"] == "trial-05"
    assert {row["setting"] for row in entry["second_pass"]} == {
        "trial-00", "trial-03", "trial-05", "trial-07", "trial-08", "trial-09",
    }  # fmt: skip
    assert entry["changes"] == xt.draw_trials()["trial-05"]
    assert xt.finalists([{"setting": f"trial-0{i}"} for i in (4, 0, 1, 2, 3, 5)]) == [
        "trial-04", "trial-00", "trial-01", "trial-02", "trial-03",
    ]  # fmt: skip
    with pytest.raises(RuntimeError, match="not finished"):
        xt.choose(_search()[:-1], STORED_RUN)


def test_the_estimate_by_hand() -> None:
    """Same trees as the stored setting: 10 kept and 40 more, at the pace of the search."""
    hours = xt.estimate(_search(), "D-1", "trial-05", STORED_RUN)
    pace = 1.0 / 50 / 100
    assert hours == pytest.approx(5 * 8 * (10.0 + pace * 50 * 1000) / 3600)


def test_a_gain_is_wider_than_the_spread_of_the_stored_setting() -> None:
    """Brier is turned so that positive is better, and a tie with the spread is no gain."""
    assert xt.verdict(0.5, 0.5) == "within"
    fits = []
    for seed in xt.SEEDS:
        fits.append(_fit("final", "D-1", 2006, "stored", seed, auc=0.70 + seed / 1000))
        fits.append(_fit("final", "D-1", 2006, "chosen", seed, auc=0.71, brier=0.21))
    cell = xt.compare(fits, "D-1", 2006)["scores"]
    assert cell["auc"]["spread_stored"] == pytest.approx(0.004)
    assert cell["auc"]["better_by"] == pytest.approx(0.008)
    assert cell["auc"]["verdict"] == "gain"
    assert cell["brier"]["better_by"] == pytest.approx(-0.01)
    assert cell["brier"]["verdict"] == "loss"


def test_the_criterion_needs_more_than_half_of_the_years() -> None:
    """Four gains of eight are not enough, five are, and one loss in Brier ends it."""

    def cells(gains: int, losses: int) -> list[Any]:
        """Eight cells with so many gains in AUC and losses in Brier."""
        within = {"verdict": "within", "better_by": 0.0}
        return [
            {
                "scores": {
                    **dict.fromkeys(("auc", "pr_auc", "brier", "log_loss"), within),
                    "auc": {"verdict": "gain" if i < gains else "within", "better_by": 0.0},
                    "brier": {"verdict": "loss" if i < losses else "within", "better_by": 0.0},
                }
            }
            for i in range(8)
        ]

    assert not xt.summarise(cells(4, 0))["criterion_met"]
    assert xt.summarise(cells(5, 0))["criterion_met"]
    assert not xt.summarise(cells(8, 1))["criterion_met"]


def test_the_final_fits_wait_for_a_committed_choice(tmp_path: Path) -> None:
    """A file that is absent, changed or not committed stops them."""

    def git(*args: str) -> None:
        """A git command in the temporary repository."""
        who = ["-c", "user.name=t", "-c", "user.email=t@localhost"]
        subprocess.run(["git", "-C", str(tmp_path), *who, *args], check=True, capture_output=True)

    path, choice = tmp_path / "choice.json", {"a": 1}
    git("init")
    git("commit", "--allow-empty", "-m", "first")
    with pytest.raises(RuntimeError, match="not what the trials give"):
        xt.frozen(path, choice)
    path.write_text(json.dumps(choice), encoding="utf-8")
    with pytest.raises(RuntimeError, match="not committed"):
        xt.frozen(path, choice)
    git("add", "choice.json")
    git("commit", "-m", "freeze")
    assert xt.frozen(path, choice)
    path.write_text(json.dumps(choice, indent=2), encoding="utf-8")
    with pytest.raises(RuntimeError, match="not committed"):
        xt.frozen(path, choice)


def test_the_final_fits_are_160_and_change_only_the_setting() -> None:
    """Eight years, two horizons, two settings, five seeds, and a key of its own for each."""
    choice = xt.choose(_search(), STORED_RUN)
    tasks = xt.final_tasks(choice)
    assert len(tasks) == len({task.key for task in tasks}) == 160
    assert {task.fold.test_years[0] for task in tasks} == set(sp.ROLLING_TEST_YEARS)
    assert all(task.params == () for task in tasks if task.setting == "stored")


def test_a_batch_on_the_fixture_is_kept_and_not_made_twice(ml_dataset: Any, tmp_path: Path) -> None:
    """One fold of the fixture, a few trees, one line for each fit, and nothing left to make."""
    fold = sp.Fold("rolling_2012", "rolling", (2004, 2005), 2009, (2012,))
    tasks = [
        xt.Task("final", "D-1", fold, "stored", seed, (("n_estimators", 4),)) for seed in (0, 1)
    ]
    start = _fit("final", "D-1", 2012, "stored", 0)["start"]
    path = tmp_path / "fits.jsonl"
    xt._batch(tasks, ml_dataset["dir"], path, start, 2)
    fits = xt.read_fits(path)
    assert [fit["key"] for fit in fits] == [task.key for task in tasks]
    assert all(abs(fit["stop_log_loss_gap"]) < 1e-6 for fit in fits)
    assert xt.make(tasks, ml_dataset["dir"], path, start) == fits
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(fits[0]) + "\n")
    with pytest.raises(RuntimeError, match="twice"):
        xt.read_fits(path)


def test_the_first_pass_is_split_by_the_handling_of_categories() -> None:
    """The stored setting stands alone, and each group has its own ranks and log losses."""
    trials: dict[str, Any] = {
        "trial-00": {},
        "trial-01": {"max_cat_to_onehot": 4},
        "trial-02": {"max_cat_to_onehot": 1000},
        "trial-03": {"max_cat_to_onehot": 4},
        "trial-04": {"max_cat_to_onehot": 4},
    }
    order = ("trial-02", "trial-04", "trial-00", "trial-01", "trial-03")
    ranking = [
        {"rank": place, "setting": name, "mean_log_loss": place / 10}
        for place, name in enumerate(order, start=1)
    ]
    stored, four, onehot = xt.by_categories(ranking, trials)
    assert (stored["group"], stored["trials"], stored["best_rank"]) == ("stored", 1, 3)
    assert (four["group"], four["trials"]) == ("4", 3)
    assert (four["best_rank"], four["worst_rank"]) == (2, 5)
    assert (four["best_log_loss"], four["median_log_loss"], four["worst_log_loss"]) == (
        0.2, 0.4, 0.5,
    )  # fmt: skip
    assert (onehot["group"], onehot["trials"], onehot["worst_rank"]) == ("1000", 1, 1)


def test_the_page_is_written_from_the_report() -> None:
    """Every section of the page, from made-up fits that need no model."""
    fits = _search()
    choice = xt.choose(fits, STORED_RUN)
    for year in sp.ROLLING_TEST_YEARS:
        for horizon in xt.HORIZONS:
            for seed in xt.SEEDS:
                fits.append(_fit("final", horizon, year, "stored", seed))
                fits.append(_fit("final", horizon, year, "chosen", seed, auc=0.71))
    report = json.loads(json.dumps(xt.build_report(fits, choice, STORED_RUN)))
    assert report["summary"]["D-1"]["auc"]["gain"] == 8
    assert len(report["gate_0"]) == 16
    assert report["seconds"]["final"]["minutes_on_the_clock"] == pytest.approx(10.0)
    page = xt.render(report, choice)
    for heading in (
        "The counts",
        "AUC, cell by cell",
        "Gate 0",
        "The first pass, by the handling of categories",
    ):
        assert f"## {heading}" in page
    assert "| D-1 | met |" in page


def test_the_page_prints_every_score_of_the_protocol() -> None:
    """PR-AUC has its counts and its cells, and a loss in it leaves the criterion alone."""
    fits = _search()
    choice = xt.choose(fits, STORED_RUN)
    for year in sp.ROLLING_TEST_YEARS:
        for horizon in xt.HORIZONS:
            for seed in xt.SEEDS:
                fits.append(_fit("final", horizon, year, "stored", seed))
                fits.append(_fit("final", horizon, year, "chosen", seed, auc=0.71, pr_auc=0.49))
    report = xt.build_report(fits, choice, STORED_RUN)
    page = xt.render(report, choice)
    assert {score for score, _ in xt.PRINTED} == {*cl.SCORES, "log_loss"}
    for heading in ("AUC", "PR-AUC", "Brier", "Log loss"):
        assert f"## {heading}, cell by cell\n" in page
    assert "| D-1 | PR-AUC | 0 of 8 | 0 of 8 | 8 of 8 | -0.0100 | -0.0100 | -0.0100 |" in page
    assert "| D-1 | 2006 | 0.5000 | 0.4900 | -0.0100 | 0.0000 | 0.0000 | loss |" in page
    assert "PR-AUC is a score of the protocol and is not part of the criterion." in page
    assert report["summary"]["D-1"]["criterion_met"]
