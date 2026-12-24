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
    """Its two ends are the stored run's, so the pages can set the four steps side by side."""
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
        assert boosted["min"] == rolling["horizons"][horizon]["auc_min"]
        assert boosted["max"] == rolling["horizons"][horizon]["auc_max"]
        assert rule["min"] == rolling["baselines"]["route_prevalence_l1"]["auc_min"]
        assert rule["max"] == rolling["baselines"]["route_prevalence_l1"]["auc_max"]
    share = report["all"]["share"]["auc"]["value"]
    assert prediction["ladder"]["linear_share_of_auc_gain"] == share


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
