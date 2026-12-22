"""Sections 10 to 12 of Appendix E: the Anderson-Rubin sets, the subsets, the dropped rows.

On simulated panels with a known coefficient the set has to cover it about as often as it says,
and to run to infinity when the instruments say nothing. The difference-in-J statistic is checked
against its definition, minimised numerically. The numbers typed in the three sections come from the JSON.
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from airline_delays import paths
from airline_delays.estimation import identification as ident
from airline_delays.estimation import robustness as rb
from airline_delays.estimation.loader import resolve_panel
from airline_delays.estimation.sample import build_sample
from airline_delays.reporting import identification_report as report

SEED = 20163
TRUTH = np.array([1.0, -2.0])
STRONG = np.array([[0.8, 0.1], [0.2, 0.7], [0.3, 0.3], [0.1, -0.4]])


@pytest.fixture(scope="module")
def committed() -> dict:
    return ident.load()


@pytest.fixture(scope="module")
def sample() -> pd.DataFrame:
    return build_sample()


@pytest.fixture(scope="module")
def page() -> str:
    return rb.PAGE.read_text(encoding="utf-8")


def _simulated(rng: np.random.Generator, first_stage: np.ndarray, n: int = 600) -> rb.Block:
    """Two endogenous regressors, four instruments, no controls beyond the mean."""
    z = rng.normal(size=(n, 4))
    error = rng.normal(size=n)
    endog = z @ first_stage + 0.6 * error[:, None] + rng.normal(size=(n, 2))
    y = endog @ TRUTH + error
    route = np.repeat(np.arange(n // 10), 10)
    return rb.Block(
        y=y - y.mean(),
        x=endog - endog.mean(axis=0),
        z=z - z.mean(axis=0),
        basis=np.full((n, 1), 1 / np.sqrt(n)),
        names=("e1", "e2"),
        n_endog=2,
        n_params=3,
        zero_rows=0,
        groups={"route": route, "pair": route, "month": np.tile(np.arange(10), n // 10)},
    )


#: Zero and the truth are both nodes.
GRIDS = (0.05 * np.arange(-60, 101), 0.05 * np.arange(-140, 61))


# ------------------------------------------------------------------ section 10
def test_the_grid_is_centred_on_the_published_value_and_has_zero() -> None:
    grid = ident.published_grid(0.8192, 0.41)
    assert len(grid) == 2 * ident.HALF_WIDTH + 1
    assert 0.0 in grid
    assert np.diff(grid) == pytest.approx(0.041)
    assert abs(grid[ident.HALF_WIDTH] - 0.8192) <= 0.041 / 2


def test_the_grid_statistic_is_the_anderson_rubin_test() -> None:
    block = _simulated(np.random.default_rng(SEED), STRONG)
    y, endog, instruments = rb._stage_blocks(block)
    cov = rb.moment_cov(rb.cluster_smoother(block.groups["route"]))
    parts = rb.anderson_rubin_parts(y, endog, instruments, cov)
    for null in ([0.0, 0.0], [1.0, -2.0], [3.0, 0.5]):
        one = rb.anderson_rubin(y, endog, instruments, cov, null=null)["joint"]["stat"]
        ours = ident.ar_statistics(parts, np.array([[1.0, -null[0], -null[1]]]), block.n_obs)
        assert ours[0] == pytest.approx(one, rel=1e-9)
    # Far along a direction the statistic is the one of the direction itself.
    far = ident.ar_statistics(parts, np.array([[1.0, -1e8, -2e8]]), block.n_obs)
    limit = ident.ar_statistics(parts, np.array([[0.0, 1.0, 2.0]]), block.n_obs)
    assert far[0] == pytest.approx(limit[0], rel=1e-5)


def test_the_set_covers_the_truth_at_the_nominal_rate_with_strong_instruments() -> None:
    rng, draws = np.random.default_rng(SEED), 500
    at = tuple(int(np.abs(grid - b).argmin()) for grid, b in zip(GRIDS, TRUTH, strict=True))
    covered, projected = [], []
    for _ in range(draws):
        block = _simulated(rng, STRONG)
        parts = rb.anderson_rubin_parts(
            *rb._stage_blocks(block), rb.moment_cov(rb.row_hac_smoother(0))
        )
        _, kept, unbounded = ident.ar_set(parts, block.n_obs, GRIDS)
        assert not unbounded
        covered.append(kept[at])
        first = ident.projection(kept, GRIDS[0], 0)
        projected.append(first["low"] is not None and first["low"] <= 1.0 <= first["high"])
    margin = 4 * np.sqrt(0.95 * 0.05 / draws)
    assert np.mean(covered) == pytest.approx(0.95, abs=margin)
    assert np.mean(projected) >= np.mean(covered)


def test_with_irrelevant_instruments_the_set_reaches_the_edge_and_has_no_end() -> None:
    rng = np.random.default_rng(SEED)
    open_ended = []
    for _ in range(40):
        block = _simulated(rng, np.zeros((4, 2)))
        numbers, _ = ident.summarise(block, rb.ARTICLE, GRIDS)
        open_ended.append(numbers["unbounded"] and not numbers["bounded_in_grid"])
    # Irrelevance is rejected in some direction by chance only.
    assert np.mean(open_ended) > 0.9


def test_an_empty_set_is_reported_as_empty() -> None:
    cell = ident.projection(np.zeros((3, 4), dtype=bool), np.array([-1.0, 0.0, 1.0]), 0)
    assert cell == {"low": None, "high": None, "reaches_edge": False, "contains_zero": False}


def test_the_node_nearest_to_the_estimate_is_in_every_set(committed: dict) -> None:
    for block in committed["anderson_rubin_sets"].values():
        for entry in block["by_covariance"].values():
            assert entry["nearest_to_the_estimate"]["stat"] < block["critical_value"]
            assert not entry["empty"]


def test_zero_in_a_projection_agrees_with_the_projection_test_of_section_2(
    committed: dict,
) -> None:
    path = paths.REPLICATION_REPORTS / "robustness.json"
    known = json.loads(path.read_text(encoding="utf-8"))["inference"]["table3"]
    for column, block in committed["anderson_rubin_sets"].items():
        for key, entry in block["by_covariance"].items():
            tests = known[column]["by_covariance"][key]["anderson_rubin"]
            assert entry["contains_both_zero"] == (tests["joint"]["p"] >= 0.05)
            for name in rb.HHI:
                assert entry["projection"][name]["contains_zero"] == (tests[name]["p"] >= 0.05)


# ------------------------------------------------------------------ section 11
def test_c_is_the_difference_of_two_j_under_one_weight() -> None:
    """Against the definition, with the smaller J minimised numerically."""
    from scipy.optimize import minimize

    block = _simulated(np.random.default_rng(SEED), STRONG)
    smooth = rb.row_hac_smoother(4)
    full = rb.two_step_gmm(block, smooth)
    s = np.linalg.inv(full["weight"])
    for position in range(4):
        keep = [i for i in range(4) if i != position]
        w = np.linalg.inv(s[np.ix_(keep, keep)])

        def j(b: np.ndarray, keep: list[int] = keep, w: np.ndarray = w) -> float:
            mean = block.z[:, keep].T @ (block.y - block.x @ b) / block.n_obs
            return float(block.n_obs * mean @ w @ mean)

        least = minimize(j, TRUTH, method="BFGS", options={"gtol": 1e-9}).fun
        c = ident.difference_in_j(block, smooth, position)
        assert c == pytest.approx(full["j_stat"] - least, abs=1e-6)
        assert c >= -1e-9


def test_c_finds_the_instrument_that_is_not_excluded() -> None:
    block = _simulated(np.random.default_rng(SEED), STRONG)
    from dataclasses import replace

    wrong = replace(block, y=block.y + 0.5 * block.z[:, 2])
    c = [ident.difference_in_j(wrong, rb.row_hac_smoother(0), i) for i in range(4)]
    assert stats.chi2.sf(c[2], 1) < 0.001


def test_an_exactly_identified_subset_has_no_j(committed: dict) -> None:
    for entry in committed["instrument_subsets"]["4"]["by_covariance"].values():
        for row in entry["without"].values():
            assert row["j_without"] == {"stat": None, "df": 0, "p": None}
            assert row["c_stat"]["stat"] == pytest.approx(entry["full"]["j"]["stat"], rel=1e-6)


# ------------------------------------------------------------------ section 12
def test_the_dropped_route_months_are_the_shares_of_0_and_1(committed: dict) -> None:
    panel = pd.read_parquet(resolve_panel(None), columns=["fsc_oddsarr", "fsc_prdelarr"])
    counts = committed["in_levels"]["counts"]
    missing = panel["fsc_oddsarr"].isna()
    assert counts["log_odds_missing"] == missing.sum() == 3_934
    assert counts["share_is_0"] == (panel["fsc_prdelarr"] == 0).sum() == 833
    assert counts["share_is_1"] == (panel["fsc_prdelarr"] == 1).sum() == 58
    assert counts["share_is_0"] + counts["share_is_1"] + counts["share_missing"] == missing.sum()
    # Where both exist, the log-odds is the log-odds of this share.
    share = panel.loc[~missing, "fsc_prdelarr"].astype("float64")
    odds = np.log(share / (1 - share))
    assert odds.to_numpy() == pytest.approx(
        panel.loc[~missing, "fsc_oddsarr"].to_numpy("float64"), abs=1e-3
    )


# ------------------------------------------------------------------ freshness and the page
def _close(old: object, new: object, where: str = "") -> None:
    if isinstance(old, dict):
        assert isinstance(new, dict) and set(old) == set(new), where
        for key in old:
            _close(old[key], new[key], f"{where}.{key}")
    elif isinstance(old, list):
        assert isinstance(new, list) and len(old) == len(new), where
        for index, (a, b) in enumerate(zip(old, new, strict=True)):
            _close(a, b, f"{where}[{index}]")
    elif isinstance(old, float) and "h3_maxcthhi" in where and ".4." in where:
        # Without the third band the column is not identified: the digits are noise.
        assert new == pytest.approx(old, rel=1e-2, abs=1e-6), where
    elif isinstance(old, float):
        assert new == pytest.approx(old, rel=1e-5, abs=1e-8), where
    else:
        assert new == old, where


def test_the_report_is_fresh(committed: dict) -> None:
    _close(committed, json.loads(json.dumps(ident.build())))


def test_the_tables_are_rendered_from_the_json(page: str, committed: dict) -> None:
    for name, render in ident.PAGE_TABLES.items():
        assert f"<!-- table:{name} -->\n\n{render(committed)}\n\n<!-- /table:{name} -->" in page


def test_the_figure_states_what_the_json_says(committed: dict) -> None:
    drawn = report.figure_path().read_text(encoding="utf-8")
    for line in report.title(committed).split("\n"):
        assert line in drawn or line.replace("'", "&#39;") in drawn


def test_the_sentences_of_the_three_sections_are_true(page: str, committed: dict) -> None:
    text = " ".join(page.split())
    sets = committed["anderson_rubin_sets"]
    odds, minutes = sets["2"]["by_covariance"], sets["4"]["by_covariance"]

    def ends(entry: dict, name: str, digits: int) -> str:
        cell = entry["projection"][name]
        return f"{cell['low']:.{digits}f} to {cell['high']:.{digits}f} for `{name}`"

    assert all(e["bounded_in_grid"] and not e["unbounded"] for e in odds.values())
    assert all(e["projection"][n]["contains_zero"] for e in odds.values() for n in rb.HHI)
    assert [e["contains_both_zero"] for e in odds.values()] == [False] * 2 + [True] * 5
    assert not any(minutes["hac_4"]["projection"][n]["contains_zero"] for n in rb.HHI)
    clustered = {"route", "city_pair", "route_and_month"}
    assert {key for key, e in minutes.items() if e["unbounded"]} == clustered
    assert {key for key, e in minutes.items() if not e["bounded_in_grid"]} == clustered
    assert not minutes["route"]["contains_both_zero"]

    subsets = committed["instrument_subsets"]
    article = subsets["2"]["by_covariance"]["hac_4"]
    p_values = [
        row[key]["p"]
        for entry in subsets["2"]["by_covariance"].values()
        for row in entry["without"].values()
        for key in ("j_without", "c_stat")
    ]
    assert min(p_values) > 0.10
    least_c = min(
        row["c_stat"]["p"]
        for entry in subsets["2"]["by_covariance"].values()
        for row in entry["without"].values()
    )
    stars = {k: v["coefficients"]["maxcthhi"]["stars"] for k, v in article["without"].items()}
    assert sum(value == 3 for value in stars.values()) == 4 and stars["h3_maxcthhi"] == 0
    third = article["without"]["h3_maxcthhi"]["coefficients"]
    assert third["rthhi"]["stars"] == 0
    second = article["without"]["h2_rthhi"]
    for entry in subsets["4"]["by_covariance"].values():
        assert f"{entry['without']['h3_maxcthhi']['weak_kp_f']:.1f}" == "0.0"

    def cell(value: dict) -> str:
        return f"{value['b']:.3f} [{value['se']:.3f}]"

    leads = committed["placebo"]["instrument_with_its_lead"].values()
    assert committed["placebo"]["run"] is False
    assert committed["placebo"]["routes_with_constant_rthhi"] == 0
    counts, variants = committed["in_levels"]["counts"], committed["in_levels"]["variants"]
    more = variants["share_all_rows"]["n_obs"] - variants["log_odds"]["n_obs"]
    at_ends = variants["share_all_rows"]["rows_at_0_or_1"]
    assert variants["share_same_rows"]["n_obs"] == variants["log_odds"]["n_obs"]

    def ratio(variant: str, key: str, name: str) -> str:
        value = variants[variant]["by_covariance"][key]["coefficients"][name]["ratio"]
        return f"{value:.2f}"

    for block in variants.values():
        for entry in block["by_covariance"].values():
            assert entry["coefficients"]["rthhi"]["b"] > 0 > entry["coefficients"]["maxcthhi"]["b"]
    for name in ("share_same_rows", "share_all_rows"):
        for entry in variants[name]["by_covariance"].values():
            assert entry["anderson_rubin"]["joint"]["p"] > 0.10
        route = variants[name]["by_covariance"]["route"]["coefficients"]
        assert route["maxcthhi"]["stars"] == 0
    everything = variants["share_all_rows"]["by_covariance"]
    assert everything["hac_4"]["coefficients"]["maxcthhi"]["stars"] == 0
    assert everything["route"]["coefficients"]["rthhi"]["stars"] == 2

    cd = committed["weak_cd_factor"]
    assert cd["n_columns"] == cd["closer_with_the_factor"] == 24
    factor = committed["weak_kp_factor"]
    assert factor["n_columns"] == factor["closer_with_the_factor"] == 24
    assert factor["all_gaps_positive"]
    for sentence in (
        (
            f"the projections are {ends(odds['hac_4'], 'rthhi', 2)} and "
            f"{ends(odds['hac_4'], 'maxcthhi', 2)}"
        ),
        f"{ends(minutes['hac_4'], 'rthhi', 1)} and {ends(minutes['hac_4'], 'maxcthhi', 1)}",
        f"the smallest p-value of C is {least_c:.3f}",
        f"it is {cell(third['maxcthhi'])} and `rthhi` is {cell(third['rthhi'])}",
        (
            f"the F falls from {article['full']['weak_kp_f']:.1f} to {second['weak_kp_f']:.1f} and "
            f"`rthhi` goes to {cell(second['coefficients']['rthhi'])}"
        ),
        f"is between {min(leads):.2f} and {max(leads):.2f}",
        f"Among the {committed['placebo']['routes']} routes",
        f"missing in {counts['log_odds_missing']:,} route-months",
        f"In {counts['share_missing']:,} the share itself is missing",
        (
            f"In the other {counts['share_is_0'] + counts['share_is_1']} the share is known and is "
            f"exactly 0 ({counts['share_is_0']}) or exactly 1 ({counts['share_is_1']})"
        ),
        (
            f"{more} more rows in the regression, {at_ends} of them at 0 or 1. The other "
            f"{more - at_ends} belong"
        ),
        (
            f"their median is {counts['median_flights_a_day_dropped']:.1f} scheduled flights a day, "
            f"against {counts['median_flights_a_day_kept']:.1f}"
        ),
        (
            f"a ratio of {ratio('log_odds', 'hac_4', 'rthhi')} in column (2) and "
            f"{ratio('share_all_rows', 'hac_4', 'rthhi')} with"
        ),
        (
            f"it goes from {ratio('log_odds', 'route', 'rthhi')} to "
            f"{ratio('share_all_rows', 'route', 'rthhi')}, inside 5%"
        ),
        (
            f"goes from {ratio('log_odds', 'hac_4', 'maxcthhi')} to "
            f"{ratio('share_same_rows', 'hac_4', 'maxcthhi')} when only the outcome changes, and to "
            f"{ratio('share_all_rows', 'hac_4', 'maxcthhi')}"
        ),
        (
            f"would be {100 * factor['median_gap']['divided_by_n']:.1f}%; with it, it is "
            f"{100 * factor['median_gap']['with_the_factor']:.1f}%"
        ),
        (
            f"Its median gap goes from {100 * cd['median_gap']['divided_by_n']:.1f}% to "
            f"{100 * cd['median_gap']['with_the_factor']:.1f}%"
        ),
    ):
        assert sentence in text, sentence
