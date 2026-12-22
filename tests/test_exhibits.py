"""The evidence exhibits: the values match their sources, the figures parse, the report is fresh."""

from __future__ import annotations

import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from airline_delays.reporting import exhibits

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "exhibits"
SVG = "{http://www.w3.org/2000/svg}"


def _json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _close(left, right, path: str = "") -> None:
    """Equal up to floating-point noise, so another platform's last digit is not a failure."""
    if isinstance(left, dict):
        assert left.keys() == right.keys(), path
        for key in left:
            _close(left[key], right[key], f"{path}.{key}")
    elif isinstance(left, list):
        assert len(left) == len(right), path
        for index, pair in enumerate(zip(left, right, strict=True)):
            _close(*pair, f"{path}[{index}]")
    elif isinstance(left, float) or isinstance(right, float):
        assert left == pytest.approx(right, rel=1e-6, abs=1e-7), path
    else:
        assert left == right, path


@pytest.fixture(scope="module")
def written(tmp_path_factory: pytest.TempPathFactory) -> Path:
    out = tmp_path_factory.mktemp("exhibits")
    exhibits.write(out)
    return out


@pytest.mark.parametrize("name", list(exhibits.EXHIBITS))
def test_the_committed_json_is_fresh(written: Path, name: str) -> None:
    _close(_json(written / f"{name}.json"), _json(REPORT / f"{name}.json"), name)


def test_the_committed_page_is_fresh(written: Path) -> None:
    fresh = (written / "results.md").read_text(encoding="utf-8")
    assert fresh == (REPORT / "results.md").read_text(encoding="utf-8"), "run `just exhibits`"


def test_a_second_run_changes_nothing(written: Path, tmp_path: Path) -> None:
    for path in exhibits.write(tmp_path):
        assert path.read_bytes() == (written / path.relative_to(tmp_path)).read_bytes(), path.name


@pytest.mark.parametrize("name", list(exhibits.EXHIBITS))
def test_every_svg_has_a_title_and_a_source_line(written: Path, name: str) -> None:
    for folder in (written, REPORT):
        root = ET.parse(folder / "figures" / f"{name}.svg").getroot()
        assert root.tag == f"{SVG}svg"
        title = root.findtext(f"{SVG}title")
        assert title and len(title.split()) > 8
        drawn = " ".join("".join(node.itertext()).strip() for node in root.iter(f"{SVG}text"))
        assert title in drawn
        assert f"Source: reports/exhibits/{name}.json" in drawn
        assert "airline-delays exhibits" in drawn


def test_the_yearly_series_matches_the_fact_table_and_the_events_file() -> None:
    data = _json(REPORT / "delay_by_year.json")
    fact = pd.read_parquet(ROOT / "data" / "analysis" / "fact_group_route_month.parquet")
    assert list(data["years"]) == [str(year) for year in range(2000, 2014)]
    for year, cell in data["years"].items():
        rows = fact[fact["year"] == int(year)]
        arrivals = int(rows["arr_delay_obs"].sum() + rows["arr_missing_actual"].sum())
        assert cell["arrivals"] == arrivals
        assert cell["share_late"] == pytest.approx(rows["arr_delayed_gt15"].sum() / arrivals)
    events = pd.read_csv(ROOT / "data" / "external" / "events.csv", keep_default_na=False)
    recorded = {(row.event, row.date, row.source) for row in events.itertuples()}
    for row in [data["crisis"]["start"], data["crisis"]["end"], *data["events"]]:
        assert (row["event"], row["date"], row["source"]) in recorded


def test_an_event_the_file_does_not_record_is_refused() -> None:
    events = pd.read_csv(ROOT / "data" / "external" / "events.csv", keep_default_na=False)
    with pytest.raises(ValueError, match="0 rows"):
        exhibits._event_row(events, "not an event", "label")


def test_the_magnitudes_match_the_coefficients_and_the_panel() -> None:
    data = _json(REPORT / "magnitudes.json")
    table = _json(ROOT / "reports" / "replication" / "results.json")["table3"]
    cells = table["comparison"]["2"]["coefficients"]
    stats = table["replicated"]["columns"]["2"]["stats"]
    assert data["sample"]["n_obs"] == stats["n_obs"]
    assert data["sample"]["routes"] == stats["n_routes"]
    panel = pd.read_parquet(ROOT / "data" / "analysis" / "article_panel_route_month.parquet")
    panel = panel[panel["fsc_oddsarr"].notna()]
    panel = panel[panel.groupby("od")["od"].transform("size") > 5]
    # The lagged instruments are missing in 180 of the table's route-months.
    panel = panel.dropna(subset=["l1h1_maxcthhi", "l1h2_maxcthhi"])
    assert data["sample"]["n_obs"] == len(panel)
    share = data["mean_share_late"]
    # The panel carries the proportion itself: the inverse of ODDS must return it.
    assert share == pytest.approx(panel["fsc_prdelarr"].mean(), abs=1e-6)
    for name, block in data["regressors"].items():
        values = panel[name].astype("float64")
        within = values - values.groupby(panel["od"]).transform("mean")
        expected = {
            "within_route_sd": within.std(),
            "interquartile_range": np.subtract(*np.percentile(values, [75, 25])),
        }
        for key, change in expected.items():
            effect = block["effects"][key]
            assert effect["change"] == pytest.approx(change, abs=1e-7)
            for estimate, prefix in (("re_estimated", "replicated"), ("published", "published")):
                row = effect[estimate]
                assert row["b"] == pytest.approx(cells[name][f"{prefix}_b"], abs=1e-7)
                assert row["se"] == pytest.approx(cells[name][f"{prefix}_se"], abs=1e-7)
                log_odds = math.log(share / (1 - share)) + row["b"] * change
                after = 1 / (1 + math.exp(-log_odds))
                assert row["change_pp"] == pytest.approx(100 * (after - share), abs=1e-5)


def test_a_sample_that_is_not_the_columns_is_refused() -> None:
    with pytest.raises(ValueError, match="not the estimated one"):
        exhibits.column_sample({"n_obs": 20_630, "n_routes": 190})


def test_the_delta_method_matches_a_numerical_derivative() -> None:
    share, b, se, change, step = 0.24, 0.9, 0.4, 0.12, 1e-6
    row = exhibits.effect(share, b, se, change)
    ends = [float(exhibits.share_after(share, (b + d) * change)) for d in (-step, step)]
    assert row["se_pp"] == pytest.approx(100 * se * (ends[1] - ends[0]) / (2 * step), rel=1e-6)
    low, high = row["ci95_pp"]
    assert (high - low) / 2 == pytest.approx(1.959964 * row["se_pp"], rel=1e-6)


@pytest.mark.parametrize(("b", "excludes_zero"), [(1.97, True), (1.95, False), (-1.97, True)])
def test_the_mapped_interval_agrees_with_the_test_on_the_coefficient(
    b: float, excludes_zero: bool
) -> None:
    low, high = exhibits.effect(0.24, b, 1.0, 0.12)["ci95_mapped_pp"]
    assert (low * high > 0) is excludes_zero


def test_the_market_structure_matches_the_two_reports() -> None:
    data = _json(REPORT / "market_structure.json")
    replication = ROOT / "reports" / "replication"
    results = _json(replication / "results.json")
    robust = _json(replication / "robustness.json")["inference"]["table3"]["2"]
    published = _json(ROOT / "src" / "airline_delays" / "estimation" / "published.json")
    route = robust["by_covariance"]["route"]["coefficients"]
    assert list(data["regressors"]) == list(route)
    for name, block in data["regressors"].items():
        sources = {
            "published": published["table3"]["columns"]["2"],
            "least_squares_published": published["table6"]["columns"]["2"],
            "re_estimated": results["table3"]["replicated"]["columns"]["2"],
            "least_squares": results["table6"]["replicated"]["columns"]["2"],
        }
        expected = {key: (cell["b"][name], cell["se"][name]) for key, cell in sources.items()}
        expected["clustered_by_route"] = (route[name]["b"], route[name]["se"])
        for key, (b, se) in expected.items():
            assert (block[key]["b"], block[key]["se"]) == pytest.approx((b, se), abs=1e-7)
            half = 1.959964 * se
            assert block[key]["ci95"] == pytest.approx([b - half, b + half], abs=1e-5)
    title = ET.parse(REPORT / "figures" / "market_structure.svg").getroot().findtext(f"{SVG}title")
    assert title is not None
    inside = [
        sum(b[key]["ci95"][0] * b[key]["ci95"][1] > 0 for b in data["regressors"].values())
        for key in ("published", "clustered_by_route")
    ]
    assert inside == [3, 1]
    assert "zero for three of the four published" in title and "for one with errors" in title


def test_the_horizons_match_the_stored_folds() -> None:
    data = _json(REPORT / "prediction_horizons.json")
    folds = _json(ROOT / "reports" / "prediction" / "rolling.json")["folds"]
    assert list(data["years"]) == [str(fold["test_years"][0]) for fold in folds]
    for fold, cell in zip(folds, data["years"].values(), strict=True):
        assert cell["base_rate"] == pytest.approx(fold["base_rate_test"], abs=1e-7)
        for horizon in ("D-1", "H-1"):
            for metric in ("auc", "pr_auc"):
                expected = fold["models"][horizon][metric]
                assert cell[horizon][metric] == pytest.approx(expected, abs=1e-7)


def test_the_calibration_covers_every_fold_and_adds_up() -> None:
    """The bin-weighted means are the fold's own late share, and 2006 is the audit's case."""
    data = _json(REPORT / "prediction_calibration.json")
    folds = _json(ROOT / "reports" / "prediction" / "rolling.json")["folds"]
    assert list(data["years"]) == [str(fold["test_years"][0]) for fold in folds]
    for fold, cell in zip(folds, data["years"].values(), strict=True):
        for horizon in ("D-1", "H-1"):
            assert cell[horizon]["observed"] == pytest.approx(fold["base_rate_test"], abs=1e-6)
            assert sum(row["n"] for row in cell[horizon]["bins"]) == fold["n_test"]
            gap = cell[horizon]["observed"] - cell[horizon]["mean_predicted"]
            assert cell[horizon]["gap"] == pytest.approx(gap, abs=1e-7)
    first = data["years"]["2006"]["D-1"]
    assert (round(first["mean_predicted"], 3), round(first["observed"], 3)) == (0.221, 0.302)
