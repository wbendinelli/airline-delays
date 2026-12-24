"""`reports/summary.json` is complete, finite, and fresh against the committed artefacts."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

from airline_delays import reporting
from airline_delays.reporting.summary import _fetch_minutes

ROOT = Path(__file__).resolve().parents[1]
GROUPS = (
    "reconstruction",
    "article_panel",
    "published",
    "estimation",
    "robustness",
    "prediction",
    "theory",
    "exhibits",
    "entry_event_study",
    "registry",
    "external",
    "fixture",
    "decisions",
    "meta",
)


def _leaves(node, prefix=""):
    if isinstance(node, dict):
        for key, value in node.items():
            yield from _leaves(value, f"{prefix}{key}.")
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from _leaves(value, f"{prefix}{index}.")
    else:
        yield prefix.rstrip("."), node


@pytest.fixture(scope="module")
def built() -> dict:
    return reporting.build()


def test_every_group_is_present(built: dict) -> None:
    assert set(built) == set(GROUPS)


def test_every_number_is_finite(built: dict) -> None:
    for key, value in _leaves(built):
        if isinstance(value, float):
            assert math.isfinite(value), key


def test_the_headline_values_are_what_the_artefacts_say(built: dict) -> None:
    assert built["article_panel"]["rows"] == 24_589
    assert built["article_panel"]["columns"] == 52
    assert built["estimation"]["totals"]["coefficients"] == 306
    assert built["estimation"]["hhi"]["n_comparisons"] == 12
    assert built["reconstruction"]["panel"]["nodes"] == 27
    assert built["theory"]["n_identities"] == built["theory"]["n_holding"]
    assert built["prediction"]["rolling"]["folds"] == 8
    assert built["registry"]["columns_by_layer"]["article_panel"] == 52


def test_the_ladder_stands_on_the_stored_run(built: dict) -> None:
    """Its two ends are those of the run before ADR-0035, so the pages can set the steps together."""
    path = ROOT / "reports" / "prediction" / "complexity_ladder.json"
    report = json.loads(path.read_text(encoding="utf-8"))["summary"]
    prediction = built["prediction"]
    assert set(prediction["ladder"]["horizons"]) == set(prediction["rolling"]["horizons"])
    for horizon, steps in prediction["ladder"]["horizons"].items():
        assert set(steps) == {"linear", "one_tree"}
        for step, entry in steps.items():
            stored = report[horizon]["steps"][step]["auc"]
            assert entry == {"auc_min": stored["min"], "auc_max": stored["max"]}
        boosted = report[horizon]["steps"]["boosted_trees"]["auc"]
        rule = report[horizon]["steps"]["rule"]["auc"]
        rolling = prediction["rolling"]
        before = prediction["adoption"]["horizons"][horizon]["before"]
        assert before == {"auc_min": boosted["min"], "auc_max": boosted["max"]}
        assert rule["min"] == rolling["baselines"]["route_prevalence_l1"]["auc_min"]
        assert rule["max"] == rolling["baselines"]["route_prevalence_l1"]["auc_max"]
    share = report["all"]["share"]["auc"]["value"]
    assert prediction["ladder"]["linear_share_of_auc_gain"] == share


def test_the_search_over_the_settings_is_what_its_fits_say(built: dict) -> None:
    """Ranges, counts and criterion, worked out again from the file that keeps each fit."""
    reports = ROOT / "reports" / "prediction"
    lines = (reports / "xgboost_tuning_trials.jsonl").read_text(encoding="utf-8").splitlines()
    final = [fit for fit in map(json.loads, lines) if fit["stage"] == "final"]
    tuning = built["prediction"]["tuning"]
    assert len(final) == tuning["fits"]["final"]
    for horizon, entry in tuning["horizons"].items():
        scores = {
            (setting, year, score): [
                fit["scores"][score]
                for fit in final
                if (fit["horizon"], fit["setting"], fit["year"]) == (horizon, setting, year)
            ]
            for setting in ("stored", "chosen")
            for year in range(2006, 2014)
            for score in ("auc", "pr_auc", "brier")
        }
        assert {len(values) for values in scores.values()} == {5}
        means = {key: sum(values) / 5 for key, values in scores.items()}
        for setting in ("stored", "chosen"):
            aucs = [means[setting, year, "auc"] for year in range(2006, 2014)]
            assert entry[setting]["auc_min"] == pytest.approx(min(aucs), abs=1e-12)
            assert entry[setting]["auc_max"] == pytest.approx(max(aucs), abs=1e-12)
        for score, sign in (("auc", 1), ("pr_auc", 1), ("brier", -1)):
            counts = {"gain": 0, "within": 0, "loss": 0}
            for year in range(2006, 2014):
                stored = scores["stored", year, score]
                better = sign * (means["chosen", year, score] - means["stored", year, score])
                wider = abs(better) > max(stored) - min(stored)
                counts[("gain" if better > 0 else "loss") if wider else "within"] += 1
            assert entry[score] == counts
        assert entry["criterion_met"] == (entry["auc"]["gain"] >= 5 and entry["brier"]["loss"] == 0)
    gate = tuning["gate_0"]
    assert gate["same_trees"] + gate["fewer_trees"] == gate["cells"]


def test_the_adoption_is_what_the_checks_and_the_two_runs_say(built: dict) -> None:
    """Counts, criterion, ranges and the share of the linear model, worked out again."""
    reports = ROOT / "reports" / "prediction"
    read = {
        name: json.loads((reports / f"{name}.json").read_text(encoding="utf-8"))
        for name in ("xgboost_adoption", "rolling_before_adr_0035", "rolling", "complexity_ladder")
    }
    checks, prediction = read["xgboost_adoption"], built["prediction"]
    adoption = prediction["adoption"]
    assert adoption["target"] == "late15_arr"
    assert adoption["fits"] == {"check_1": 20, "check_2": 48}
    assert {h: e["setting"] for h, e in adoption["horizons"].items()} == {
        "D-1": "trial-18",
        "H-1": "trial-11",
    }
    covered = whole = 0.0
    for horizon, entry in adoption["horizons"].items():
        assert entry["candidate"] == "chosen"
        assert entry["check_1"]["single_change_is_level"] is False
        first = entry["check_1"]
        assert first["lead_of_chosen_log_loss"] > first["larger_spread_log_loss"]
        verdicts = [
            cell["against_stored"]["chosen"]
            for cell in checks["cells"]
            if cell["horizon"] == horizon
        ]
        for score in ("auc", "brier"):
            found = [verdict[score]["verdict"] for verdict in verdicts]
            counts = {name: found.count(name) for name in ("gain", "within", "loss")}
            assert entry["check_2"][score] == counts
        assert entry["check_2"]["criterion_met"] is True
        gains = [verdict["auc"]["better_by"] for verdict in verdicts]
        assert entry["check_2"]["mean_gain_auc"] == pytest.approx(sum(gains) / 8, abs=1e-12)
        for side, name in (("before", "rolling_before_adr_0035"), ("after", "rolling")):
            aucs = [fold["models"][horizon]["auc"] for fold in read[name]["folds"]]
            assert entry[side] == {"auc_min": min(aucs), "auc_max": max(aucs)}
        assert entry["after"]["auc_max"] == prediction["rolling"]["horizons"][horizon]["auc_max"]
        trees = {
            fold["test_years"][0]: fold["models"][horizon]["auc"]
            for fold in read["rolling"]["folds"]
        }
        for cell in read["complexity_ladder"]["cells"]:
            if cell["horizon"] == horizon:
                rule = cell["steps"]["rule"]["auc"]
                covered += cell["steps"]["linear"]["auc"] - rule
                whole += trees[cell["test_year"]] - rule
    assert adoption["linear_share_of_auc_gain"] == pytest.approx(covered / whole, abs=1e-12)


def test_a_file_recorded_later_does_not_stretch_the_download_time() -> None:
    first_run = [f"2026-09-05T04:{minute:02d}:00+00:00" for minute in range(18)]
    assert _fetch_minutes(first_run) == 17.0
    assert _fetch_minutes([*first_run[:5], *first_run[6:], "2027-03-01T10:00:00+00:00"]) == 17.0
    assert _fetch_minutes([]) is None


def test_the_committed_summary_is_fresh() -> None:
    assert reporting.check() == []


def test_the_summary_carries_no_timestamp() -> None:
    text = (ROOT / "reports" / "summary.json").read_text(encoding="utf-8")
    payload = json.loads(text)
    assert "generated_at" not in json.dumps(payload["meta"])
