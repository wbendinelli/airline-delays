"""[Extension] The imputation estimator recovers known effects; the committed report is fresh."""

from __future__ import annotations

import json
import re

import numpy as np
import pandas as pd
import pytest

from airline_delays import paths
from airline_delays.estimation import event_study

HORIZONS = range(12)


def staggered_panel(
    seed: int, noise: float = 0.02, effect: float = 1.0
) -> tuple[pd.DataFrame, float]:
    """Staggered adoption with parallel trends and effects that differ by cohort and grow.

    Early cohorts have the large effects, which is the case in which already-treated units are bad
    controls. Cells go missing at random, as route-months do. Returns the panel and the true mean
    effect over the treated cells of event months 0 to 11.
    """
    rng = np.random.default_rng(seed)
    cohorts = {12: (30, 0.010), 20: (30, 0.004), 30: (30, 0.001), None: (30, 0.0)}
    season = 0.05 * np.sin(np.arange(48) / 3) + 0.002 * np.arange(48)
    rows = []
    unit = 0
    for start, (size, slope) in cohorts.items():
        for _ in range(size):
            level = rng.normal(0.2, 0.05)
            shock = rng.normal(0, noise)
            for t in range(48):
                shock = 0.5 * shock + rng.normal(0, noise)
                if rng.random() < 0.05:
                    continue
                k = np.nan if start is None else t - start
                tau = effect * slope * (k + 1) if k >= 0 else 0.0
                event = np.nan if start is None else float(start)
                rows.append((f"u{unit:03d}", t, event, level + season[t] + tau + shock, tau))
            unit += 1
    data = pd.DataFrame(rows, columns=["unit", "t", "event", "y", "tau"])
    k = data["t"] - data["event"]
    return data, float(data.loc[k.isin(HORIZONS), "tau"].mean())


def test_exact_recovery_without_noise() -> None:
    data, truth = staggered_panel(0, noise=0.0)
    model = event_study.Imputation(data)
    assert model.average(HORIZONS).value == pytest.approx(truth, abs=1e-9)
    k = data["t"] - data["event"]
    for horizon in HORIZONS:
        expected = data.loc[k == horizon, "tau"].mean()
        assert model.average([horizon]).value == pytest.approx(expected, abs=1e-9)


def test_two_way_fixed_effects_misses_where_imputation_does_not() -> None:
    """Goodman-Bacon and Sun-Abraham, on a panel whose truth is known and has no noise."""
    data, _ = staggered_panel(0, noise=0.0)
    truth = data.loc[data["t"] >= data["event"], "tau"].mean()
    everything = event_study.Imputation(data).average(range(48)).value
    static = event_study.two_way_fixed_effects(data).loc["post", "b"]
    assert everything == pytest.approx(truth, abs=1e-9)
    assert abs(static - truth) > 0.25 * truth
    # The dynamic version invents a pre-trend: there is none in this panel.
    leads = range(-6, -1)
    dynamic = event_study.two_way_fixed_effects(data, leads=leads, lags=HORIZONS)
    assert dynamic.loc[[str(h) for h in leads], "b"].abs().max() > 0.01


def _units(model: event_study.Imputation) -> pd.DataFrame:
    """Each unit its own route, in its own pair of cities."""
    return pd.DataFrame(
        {
            "route": model.units,
            "city_pair": model.units,
            "origin_node": [f"a{u}" for u in model.units],
            "dest_node": [f"b{u}" for u in model.units],
        }
    )


def test_interval_covers_the_truth_under_noise() -> None:
    """60 draws: coverage of the 95% interval and size of the pre-trend test."""
    covered, rejected, errors = 0, 0, []
    for seed in range(60):
        data, truth = staggered_panel(seed)
        model = event_study.Imputation(data)
        estimate = model.average(HORIZONS)
        low, high = event_study.inference(estimate, _units(model))["route"]["ci"]
        covered += low <= truth <= high
        errors.append(estimate.value - truth)
        rejected += event_study.pre_trend_test(data, data["unit"])["p"] < 0.05
    assert covered >= 54
    assert rejected <= 9
    assert abs(np.mean(errors)) < 0.002


def test_pre_trend_test_finds_a_pre_trend() -> None:
    data, _ = staggered_panel(1)
    k = data["t"] - data["event"]
    data["y"] = data["y"] + np.where(k.between(-6, -1), 0.01 * (k + 7), 0.0)
    assert event_study.pre_trend_test(data, data["unit"])["p"] < 0.001


def test_a_treated_cell_without_support_is_refused() -> None:
    data, _ = staggered_panel(2, noise=0.0)
    always = data[~((data["unit"] == "u000") & (data["t"] < 12))]
    with pytest.raises(ValueError, match="no untreated row"):
        event_study.Imputation(always)


def test_dyadic_variance_counts_routes_that_share_a_city() -> None:
    units = pd.DataFrame(
        {
            "route": ["A-B", "B-A", "A-C", "D-E"],
            "city_pair": ["A-B", "A-B", "A-C", "D-E"],
            "origin_node": ["A", "B", "A", "D"],
            "dest_node": ["B", "A", "C", "E"],
        }
    )
    estimate = event_study.Estimate(0.0, 4, np.array([1.0, 1.0, 1.0, 1.0]))
    out = event_study.inference(estimate, units)
    assert out["route"]["se"] == pytest.approx(2.0)
    assert out["city_pair"]["se"] == pytest.approx(np.sqrt(6))
    assert out["dyadic"]["se"] == pytest.approx(np.sqrt(10))


# --------------------------------------------------------------------- the committed report

REPORT = paths.EXTENSION_REPORTS / "entry_event_study.json"
PAGE = paths.REPO_ROOT / "docs" / "extensions" / "low-cost-entry-as-an-event.md"


@pytest.fixture(scope="module")
def committed() -> dict:
    return json.loads(REPORT.read_text(encoding="utf-8"))


def _leaves(node: object, path: str = "") -> dict[str, object]:
    if isinstance(node, dict):
        return {
            k: v for key, item in node.items() for k, v in _leaves(item, f"{path}.{key}").items()
        }
    if isinstance(node, list):
        return {
            k: v for i, item in enumerate(node) for k, v in _leaves(item, f"{path}.{i}").items()
        }
    return {path: node}


def test_the_committed_report_is_fresh(committed: dict) -> None:
    fresh, stored = _leaves(event_study.build()), _leaves(committed)
    assert fresh.keys() == stored.keys()
    for key, value in stored.items():
        if isinstance(value, float):
            assert fresh[key] == pytest.approx(value, abs=2e-4), key
        else:
            assert fresh[key] == value, key


def test_the_generated_page_is_a_function_of_the_json(committed: dict) -> None:
    page = REPORT.with_suffix(".md").read_text(encoding="utf-8")
    assert page == event_study.write_markdown(committed)


def test_the_incumbents_outcome_holds_no_entrant_flight() -> None:
    """`fsc_prdelarr` is rebuilt from the incumbents' own rows of the fact table."""
    panel = event_study.load()
    fact = panel.attrs["fact"]
    own = fact[fact["group"].isin(event_study.ARTICLE_FSC_GROUPS)]
    own = own.groupby(["route", "ym"], as_index=False)[
        ["arr_delayed_gt15", "arr_delay_obs", "arr_missing_actual"]
    ].sum()
    merged = panel.merge(own, on=["route", "ym"])
    share = merged["arr_delayed_gt15"] / (merged["arr_delay_obs"] + merged["arr_missing_actual"])
    known = merged["fsc_prdelarr"].notna()
    assert np.allclose(share[known], merged.loc[known, "fsc_prdelarr"], atol=1e-5)


def test_the_primary_samples_hold_the_design() -> None:
    panel = event_study.load()
    threat, _ = event_study.sample(panel, event_study.Design("threat"))
    entry, _ = event_study.sample(panel, event_study.Design("entry"))
    assert not (threat["t"] >= threat["entry"]).any()
    for data in (threat, entry):
        assert data["ym"].max() <= event_study.STUDY_END_YM
        clean = data[~(data["t"] >= data["event"])]
        assert clean.groupby("t")["route"].nunique().min() >= event_study.MIN_CONTROL_ROUTES
        assert clean.groupby("route").size().min() >= event_study.MIN_PRE_MONTHS
        assert set(data["t"]) == set(clean["t"])


def test_every_decimal_of_the_page_is_in_the_report(committed: dict) -> None:
    """Shares may be quoted as percentage points; the article's two numbers are listed."""
    accepted = set()
    for value in _leaves(committed).values():
        if isinstance(value, int | float) and not isinstance(value, bool):
            for scaled in (abs(value), abs(100 * value)):
                accepted |= {f"{scaled:,.{digits}f}" for digits in range(5)}
    accepted |= {"0.4234", "1.00"}  # (article, Table 3, column (2)) and (article, Table 2)
    text = re.sub(r"`[^`]*`|\]\([^)]*\)|10\.1016/\S+|Section \d\.\d", " ", PAGE.read_text("utf-8"))
    numbers = re.findall(r"(?<![\w.])\d[\d,]*\.\d+|\d{1,3},\d{3}", text)
    assert len(numbers) > 40
    assert [n for n in numbers if n not in accepted] == []
