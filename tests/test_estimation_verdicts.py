"""The scoreboard read at the article's own ruler: the stars at 5%."""

from __future__ import annotations

import json

from airline_delays import paths
from airline_delays.estimation.compare import stars_of, verdicts

RESULTS = paths.REPLICATION_REPORTS / "results.json"
SUMMARY = paths.REPLICATION_REPORTS / "summary.json"
TABLES = ("table3", "table4", "table5", "table6", "table7")


def test_stars_follow_the_normal_quantiles() -> None:
    assert stars_of(1.0, 1.0) == 0
    assert stars_of(1.70, 1.0) == 1
    assert stars_of(-1.97, 1.0) == 2
    assert stars_of(2.60, 1.0) == 3


def _cell(published_b: float, replicated_b: float, replicated_se: float) -> dict[str, float]:
    return {
        "published_b": published_b,
        "published_se": 1.0,
        "replicated_b": replicated_b,
        "replicated_se": replicated_se,
        "difference_in_se": abs(replicated_b - published_b),
    }


def test_a_cell_changes_when_only_one_side_reaches_five_per_cent() -> None:
    comparison = {
        "1": {
            "coefficients": {
                "keeps": _cell(2.5, 2.4, 1.0),
                "gains": _cell(1.8, 2.1, 1.0),
                "loses": _cell(2.2, 1.5, 1.0),
                "never": _cell(0.3, -0.2, 1.0),
                "not_scored": {"published_b": 1.0, "replicated_b": None},
            }
        }
    }
    published = {"1": {"stars": {"keeps": "**", "gains": "*", "loses": "**", "never": ""}}}
    out = verdicts(comparison, published)
    assert out["n_coefficients"] == 4
    assert out["same_verdict_5pct"] == 2
    assert (out["gains_5pct"], out["loses_5pct"]) == (1, 1)
    assert {change["variable"]: change["direction"] for change in out["changes"]} == {
        "gains": "gains",
        "loses": "loses",
    }


def test_the_committed_scorecard_is_a_recount_of_the_committed_results() -> None:
    results = json.loads(RESULTS.read_text(encoding="utf-8"))
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    for name in TABLES:
        recount = verdicts(results[name]["comparison"], results[name]["published"]["columns"])
        stored = summary[name]["verdict_5pct"]
        assert stored["n_coefficients"] == summary[name]["n_coefficients"]
        assert recount["same_verdict_5pct"] == stored["same_verdict_5pct"]
        assert len(recount["changes"]) == len(stored["changes"])
