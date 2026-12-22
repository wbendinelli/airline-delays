"""The estimates under other inference choices: the algebra, the anchor, and the page.

Three layers. The Newey-West row has to reproduce ``results.json``, which comes
from ``linearmodels`` on the full design matrix. Each covariance has to equal the
double sum that defines it, and the clustered two-step GMM has to equal
``linearmodels`` on a small panel. The Anderson-Rubin test has to equal the Wald
test of an ordinary regression and to reject at its level when the null is true
and the instruments are weak.
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from airline_delays import paths
from airline_delays.estimation import robustness as rb
from airline_delays.estimation.kp import hac_moment_cov
from airline_delays.estimation.robustness_report import PAGE_TABLES, write_markdown
from airline_delays.estimation.sample import build_sample

SEED = 20161
REPORTS = paths.REPLICATION_REPORTS


@pytest.fixture(scope="module")
def committed() -> dict:
    return json.loads((REPORTS / "robustness.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def results() -> dict:
    return json.loads((REPORTS / "results.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def sample() -> pd.DataFrame:
    return build_sample()


# --------------------------------------------------------- the covariances, by hand
@pytest.fixture(scope="module")
def small() -> dict[str, np.ndarray]:
    """Eight routes over twelve months, a fifth of the rows missing, sorted by route and month."""
    rng = np.random.default_rng(SEED)
    route, month = (a.ravel() for a in np.meshgrid(np.arange(8), np.arange(12), indexing="ij"))
    keep = rng.uniform(size=len(route)) > 0.2
    route, month = route[keep], month[keep]
    return {"route": route, "month": month, "g": rng.normal(size=(keep.sum(), 3))}


def _double_sum(g: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """``(1/N) sum_i sum_j w_ij g_i g_j'``, the definition every estimator shares."""
    return g.T @ weights @ g / len(g)


def _bartlett(distance: np.ndarray, bandwidth: int) -> np.ndarray:
    return np.clip(1 - distance / (bandwidth + 1), 0, None)


def test_each_covariance_is_its_double_sum(small: dict[str, np.ndarray]) -> None:
    g, route, month = small["g"], small["route"], small["month"]
    n = len(g)
    same_route = np.equal.outer(route, route).astype(float)
    same_month = np.equal.outer(month, month).astype(float)
    months_apart = np.abs(np.subtract.outer(month, month))
    rows_apart = np.abs(np.subtract.outer(np.arange(n), np.arange(n)))

    def factor(groups: int) -> float:
        return groups / (groups - 1) * (n - 1) / n

    expected = {
        "row": (rb.row_hac_smoother(4), _bartlett(rows_apart, 4)),
        "within": (
            rb.route_hac_smoother(route, month, 4),
            same_route * _bartlett(months_apart, 4),
        ),
        "cluster": (rb.cluster_smoother(route), factor(8) * same_route),
        "two_way": (
            rb.two_way_smoother(route, month),
            # A route-month is one row, so the cells are the rows and their factor is 1.
            factor(8) * same_route + factor(12) * same_month - np.eye(n),
        ),
        "driscoll_kraay": (rb.driscoll_kraay_smoother(month, 4), _bartlett(months_apart, 4)),
    }
    for name, (smooth, weights) in expected.items():
        assert rb.moment_cov(smooth)(g) == pytest.approx(_double_sum(g, weights), abs=1e-12), name


def test_the_two_newey_west_forms_equal_the_ones_of_the_replication(small) -> None:
    g, route, month = small["g"], small["route"], small["month"]
    assert rb.moment_cov(rb.row_hac_smoother(4))(g) == pytest.approx(hac_moment_cov(g, 4))
    assert rb.moment_cov(rb.route_hac_smoother(route, month, 4))(g) == pytest.approx(
        hac_moment_cov(g, 4, route, month)
    )


def test_a_month_without_rows_keeps_its_place_in_the_driscoll_kraay_lags() -> None:
    """Months 0 and 2: two months apart, weight 1/3 at bandwidth 2, not one lag with 2/3."""
    g = np.array([[1.0], [1.0]])
    cov = rb.moment_cov(rb.driscoll_kraay_smoother(np.array([0, 2]), 2))(g)
    assert cov[0, 0] == pytest.approx((1 + 1 + 2 / 3) / 2)


def test_a_single_cluster_is_refused() -> None:
    with pytest.raises(ValueError, match="at least two clusters"):
        rb.cluster_smoother(np.zeros(5))


def test_the_undirected_pair_ignores_the_direction() -> None:
    assert rb.city_pair("SBEG-SBBV") == rb.city_pair("SBBV-SBEG") == "SBBV-SBEG"


# ------------------------------------------------------- the estimator, against linearmodels
def _synthetic_block(n_groups: int = 60, n_periods: int = 10) -> tuple[rb.Block, dict]:
    """An overidentified panel with four dummies, small enough for the full problem."""
    rng = np.random.default_rng(SEED)
    route = np.repeat(np.arange(n_groups), n_periods)
    month = np.tile(np.arange(n_periods), n_groups)
    n = len(route)
    dummies = np.column_stack([np.ones(n), *(month % 4 == k for k in (1, 2, 3))]).astype(float)
    shock = rng.normal(size=n_groups)[route]
    exog = rng.normal(size=(n, 1)) + dummies[:, [1]]
    instruments = rng.normal(size=(n, 4)) + 0.5 * dummies[:, [2]]
    error = 0.7 * shock + rng.normal(size=n) * (1 + 0.5 * dummies[:, 3])
    endog = instruments @ np.array([[0.8, 0.1], [0.2, 0.7], [0.3, 0.3], [0.1, -0.4]])
    endog = endog + 0.5 * error[:, None] + rng.normal(size=(n, 2))
    y = endog @ np.array([1.0, -2.0]) + 0.5 * exog[:, 0] + dummies @ np.arange(4.0) + error
    basis = np.linalg.qr(dummies)[0]

    def out(a: np.ndarray) -> np.ndarray:
        return a - basis @ (basis.T @ a)

    block = rb.Block(
        y=out(y),
        x=out(np.hstack([endog, exog])),
        z=out(np.hstack([exog, instruments])),
        basis=basis,
        names=("e1", "e2", "x1"),
        n_endog=2,
        n_params=7,
        zero_rows=0,
        groups={"route": route, "pair": route // 2, "month": month},
    )
    full = {"y": y, "endog": endog, "exog": np.hstack([dummies, exog]), "z": instruments}
    return block, full


@pytest.mark.parametrize("kind", ["clustered", "kernel"])
def test_partialled_gmm_equals_the_full_problem_in_linearmodels(kind: str) -> None:
    from linearmodels.iv import IVGMM

    block, full = _synthetic_block()
    route = block.groups["route"]
    if kind == "clustered":
        options = {"clusters": route}
        smooth = rb.cluster_smoother(route)
    else:
        options = {"kernel": "bartlett", "bandwidth": 4}
        smooth = rb.row_hac_smoother(4)
    model = IVGMM(full["y"], full["exog"], full["endog"], full["z"], weight_type=kind, **options)
    reference = model.fit(iter_limit=2, cov_type=kind, debiased=True, **options)
    ours = rb.two_step_gmm(block, smooth)
    # linearmodels orders the parameters exogenous first: four dummies, x1, e1, e2.
    b, se = np.asarray(reference.params), np.asarray(reference.std_errors)
    for name, position in (("x1", 4), ("e1", 5), ("e2", 6)):
        assert ours["b"][name] == pytest.approx(b[position], rel=1e-8)
        assert ours["se"][name] == pytest.approx(se[position], rel=1e-8)
    # linearmodels leaves the finite-sample cluster factor out of the weight, and so out of J;
    # here one covariance serves the weight, the errors and every test.
    n, groups = len(route), len(np.unique(route))
    factor = groups / (groups - 1) * (n - 1) / n if kind == "clustered" else 1.0
    assert ours["j_stat"] * factor == pytest.approx(reference.j_stat.stat, rel=1e-8)


def test_other_errors_leave_the_coefficients_where_they_were() -> None:
    block, _ = _synthetic_block()
    weight, errors = rb.row_hac_smoother(4), rb.cluster_smoother(block.groups["route"])
    own, held = rb.two_step_gmm(block, weight), rb.two_step_gmm(block, weight, errors)
    assert held["b"] == own["b"]
    assert held["se"] != own["se"]


def test_a_covariance_that_is_not_positive_definite_is_refused() -> None:
    with pytest.raises(np.linalg.LinAlgError, match="not positive definite"):
        rb._inverse(np.array([[1.0, 2.0], [2.0, 1.0]]))


# ------------------------------------------------------------------- Anderson-Rubin
def test_the_joint_test_is_the_wald_test_of_the_reduced_form() -> None:
    """Regress ``y - Y b0`` on everything exogenous; test the instruments, clustered."""
    from linearmodels.iv import IV2SLS

    block, full = _synthetic_block()
    route = block.groups["route"]
    y, endog, instruments = rb._stage_blocks(block)
    cov = rb.moment_cov(rb.cluster_smoother(route))
    for null in ([0.0, 0.0], [1.0, -2.0]):
        ours = rb.anderson_rubin(y, endog, instruments, cov, null=null)["joint"]["stat"]
        exog = np.hstack([full["exog"], full["z"]])
        fitted = IV2SLS(full["y"] - full["endog"] @ np.array(null), exog, None, None).fit(
            cov_type="clustered", clusters=route, debiased=True
        )
        b, v = np.asarray(fitted.params)[-4:], np.asarray(fitted.cov)[-4:, -4:]
        n, k = exog.shape
        # Its covariance carries N / (N - K), which ours does not: undo it in the statistic.
        assert ours == pytest.approx(b @ np.linalg.solve(v, b) * n / (n - k), rel=1e-8)


def test_the_projection_is_the_least_joint_statistic_over_the_other_coefficient() -> None:
    from scipy.optimize import minimize_scalar

    block, _ = _synthetic_block()
    y, endog, instruments = rb._stage_blocks(block)
    cov = rb.moment_cov(rb.cluster_smoother(block.groups["route"]))

    def joint(first: float, second: float) -> float:
        out = rb.anderson_rubin(y, endog, instruments, cov, null=[first, second])
        return out["joint"]["stat"]

    single = rb.anderson_rubin(y, endog, instruments, cov, null=[0.8, -1.7])["one_at_a_time"]
    over_second = minimize_scalar(lambda b: joint(0.8, b), bracket=(-3, -1), tol=1e-10)
    over_first = minimize_scalar(lambda b: joint(b, -1.7), bracket=(0, 2), tol=1e-10)
    assert single[0]["stat"] == pytest.approx(over_second.fun, rel=1e-6)
    assert single[1]["stat"] == pytest.approx(over_first.fun, rel=1e-6)


def test_the_test_keeps_its_level_when_the_instruments_say_nothing() -> None:
    """600 draws with irrelevant instruments and a true null: about 5% joint, less one by one.

    The band is four Monte Carlo standard errors wide on each side, widened
    upwards for the 60 clusters, for which the chi-squared is an approximation.
    """
    rng = np.random.default_rng(SEED)
    groups = np.repeat(np.arange(60), 5)
    cov = rb.moment_cov(rb.cluster_smoother(groups))
    truth = np.array([1.0, -2.0])
    joint, single = [], []
    for _ in range(600):
        instruments = rng.normal(size=(300, 3)) + 0.5 * rng.normal(size=(60, 3))[groups]
        error = rng.normal(size=300) + 0.7 * rng.normal(size=60)[groups]
        endog = 0.9 * error[:, None] + rng.normal(size=(300, 2))  # no first stage at all
        out = rb.anderson_rubin(endog @ truth + error, endog, instruments, cov, null=truth)
        joint.append(out["joint"]["p"])
        single.append(out["one_at_a_time"][0]["p"])
    rate = np.mean(np.array(joint) < 0.05)
    margin = 4 * np.sqrt(0.05 * 0.95 / 600)
    assert 0.05 - margin < rate < 0.05 + margin + 0.03
    assert np.mean(np.array(single) < 0.05) <= rate


# --------------------------------------------------------------- the nested ruler
def test_the_nested_ruler_is_the_spread_of_a_random_subset() -> None:
    """Means of a random subset against the full mean: the closed form, by simulation."""
    rng = np.random.default_rng(SEED)
    n, total = 900, 1000
    gaps = []
    for _ in range(4000):
        values = rng.normal(size=total)
        gaps.append((values[:n].mean() - values.mean()) * np.sqrt(n))
    assert np.std(gaps) == pytest.approx(rb.nested_ruler(n, total), rel=0.05)
    assert rb.nested_ruler(5, 5) == 0
    with pytest.raises(ValueError, match="smaller"):
        rb.nested_ruler(6, 5)


# ------------------------------------------------------------- the article's panel
@pytest.mark.parametrize("column", [1, 2, 3, 4, 5, 6])
def test_the_article_row_reproduces_the_committed_replication(
    column: int, sample: pd.DataFrame, results: dict
) -> None:
    """The anchor: every coefficient, error and first-stage statistic of Table 3."""
    reference = results["table3"]["replicated"]["columns"][str(column)]
    block = rb.partial_block(sample, rb._spec(rb.table3, column))
    smooth = rb.smoother(block, rb.ARTICLE)
    fitted = rb.two_step_gmm(block, smooth)
    stage = rb.first_stage(block, rb.moment_cov(smooth))
    assert block.n_params == reference["stats"]["n_params"]
    assert set(fitted["b"]) == set(reference["b"])
    for name in reference["b"]:
        assert fitted["b"][name] == pytest.approx(reference["b"][name], rel=1e-6)
        assert fitted["se"][name] == pytest.approx(reference["se"][name], rel=1e-6)
    assert fitted["j_stat"] == pytest.approx(reference["stats"]["j_stat"], rel=1e-6)
    for name in ("kp_lm", "weak_kp_f"):
        assert stage[name] == pytest.approx(reference["stats"][name], rel=1e-6)


def test_the_committed_article_rows_print_the_replication(committed: dict, results: dict) -> None:
    """The same, for all the columns in the file, to the four digits the tables print."""
    compared = 0
    for table, columns in committed["inference"].items():
        for column, block in columns.items():
            reference = results[table]["replicated"]["columns"][column]
            for name, cell in block["by_covariance"]["hac_4"]["coefficients"].items():
                assert f"{cell['b']:.4f}" == f"{reference['b'][name]:.4f}"
                assert f"{cell['se']:.4f}" == f"{reference['se'][name]:.4f}"
                compared += 1
    assert compared == 54


def _assert_close(old: object, new: object, where: str = "") -> None:
    if isinstance(old, dict):
        assert isinstance(new, dict) and set(old) == set(new), where
        for key in old:
            _assert_close(old[key], new[key], f"{where}.{key}")
    elif isinstance(old, float):
        assert new == pytest.approx(old, rel=1e-5, abs=1e-9), where
    else:
        assert new == old, where


@pytest.mark.parametrize("column", [2, 4])
def test_the_headline_columns_are_fresh(column: int, sample, committed: dict) -> None:
    block = rb.partial_block(sample, rb._spec(rb.table3, column))
    stored = committed["inference"]["table3"][str(column)]["by_covariance"]
    for covariance in rb.COVARIANCES:
        fresh = rb.estimate_under(block, covariance, with_article_weight=True)
        _assert_close(stored[covariance.key], fresh, covariance.key)


def test_the_counts_of_potential_competition(sample: pd.DataFrame, committed: dict) -> None:
    counts = committed["potential_competition"]["counts"]
    assert counts["panel"]["zeros"] == 35 and counts["panel"]["rows"] == 24_589
    assert rb._zero_rows(sample)["zeros"] == counts["table3_column_4"]["zeros"] == 26
    column = counts["table3_column_2"]
    assert (column["zeros"], column["rows"], column["routes_with_zeros"]) == (18, 20_450, 5)
    assert column["ym_range"] == [200202, 200405]
    for block in counts.values():
        assert sum(block["by_route"].values()) == sum(block["by_year"].values()) == block["zeros"]


def test_the_crisis_dates_come_from_the_events_table() -> None:
    assert rb.crisis_months() == (200610, 200712)


def test_the_nested_samples_are_fresh(committed: dict, results: dict) -> None:
    _assert_close(committed["nested_samples"], rb._rounded(rb.nested_samples(results)))
    assert committed["nested_samples"]["all"]["beyond_twice_share_expected"] == pytest.approx(
        2 * stats.norm.sf(2)
    )


# ------------------------------------------------------------- the pages say what the JSON says
def test_the_report_and_the_page_tables_are_rendered_from_the_json(committed: dict) -> None:
    assert (REPORTS / "robustness.md").read_text(encoding="utf-8") == write_markdown(committed)
    page = rb.PAGE.read_text(encoding="utf-8")
    for name, render in PAGE_TABLES.items():
        assert f"<!-- table:{name} -->\n\n{render(committed)}\n\n<!-- /table:{name} -->" in page


def test_the_sentences_of_the_page_are_true(committed: dict) -> None:
    """Every number typed in the prose of Appendix E, and every claim over all seven choices."""
    page = " ".join(rb.PAGE.read_text(encoding="utf-8").split())
    table3 = committed["inference"]["table3"]
    odds, minutes = table3["2"]["by_covariance"], table3["4"]["by_covariance"]
    loo = committed["potential_competition"]["leave_one_out"]["2"]
    checks, nested = committed["checks"], committed["nested_samples"]["all"]
    same = committed["two_directions"]["variables"]

    def cell(entry: dict, name: str) -> str:
        value = entry["coefficients"][name]
        return f"{value['b']:.3f} [{value['se']:.3f}]"

    def joint(entry: dict) -> str:
        return f"{entry['anderson_rubin']['joint']['p']:.3f}"

    calm_odds = checks["without_the_crisis"]["2"]["by_covariance"]
    calm_minutes = checks["without_the_crisis"]["4"]["by_covariance"]
    one_way = loo["without_route"]["SBBV-SBEG"]["by_covariance"]["hac_4"]
    both_ways = loo["without_city_pair"]["SBBV-SBEG"]["by_covariance"]["hac_4"]
    for text in (
        (
            f"{same['rthhi']['correlation']:.3f} for `rthhi` and "
            f"{same['maxcthhi']['correlation']:.3f} for `maxcthhi`"
        ),
        f"{table3['2']['n_routes']} routes and {table3['2']['n_city_pairs']} city pairs",
        f"{checks['crisis_rows_dropped']:,} rows leave",
        f"{cell(calm_odds['route'], 'rthhi')} when clustered by route, outside 10%",
        (
            f"falls from {minutes['hac_4']['coefficients']['rthhi']['b']:.3f} to "
            f"{calm_minutes['hac_4']['coefficients']['rthhi']['b']:.3f}"
        ),
        f"the coefficient is {cell(one_way, 'maxalccfu')}, inside 10%",
        f"it is {cell(both_ways, 'maxalccfu')}, outside 10%",
        (
            f"Of the {nested['n_coefficients']} gaps, {nested['beyond_twice']} are larger than twice "
            f"the ruler, {100 * nested['beyond_twice_share']:.1f}% against the "
            f"{100 * nested['beyond_twice_share_expected']:.1f}%"
        ),
        (
            f"from {minutes['hac_4']['weak_kp_f']:.1f} under the article's errors to "
            f"{minutes['route']['weak_kp_f']:.1f} clustered by route and "
            f"{minutes['city_pair']['weak_kp_f']:.1f} clustered by city pair"
        ),
        f"(p of {minutes['route']['kp_p']:.3f} and {minutes['city_pair']['kp_p']:.3f})",
        (
            f"p-value is {joint(odds['hac_4'])} under the article's errors, "
            f"{joint(odds['driscoll_kraay'])} under Driscoll-Kraay and "
            f"{joint(odds['route'])} clustered by route"
        ),
        (
            f"it is {joint(minutes['route'])} clustered by route and "
            f"{joint(minutes['city_pair'])} clustered by city pair"
        ),
    ):
        assert text in page, text

    third, fifth = (committed["inference"]["table4"][c]["by_covariance"] for c in ("3", "5"))
    for key, form in (("hac_4", "(p of {} and {})"), ("route", "({} and {})")):
        text = form.format(f"{third[key]['j_p']:.3f}", f"{fifth[key]['j_p']:.3f}")
        assert text in page, text

    n = len(rb.COVARIANCES)
    assert n == 7
    tally = committed["level_tally"].values()
    assert all(
        t[name]["article_sign"] == t[name]["n_columns"] == 16 for t in tally for name in rb.HHI
    )
    assert all(entry["kp_p"] < 0.01 for entry in odds.values())
    assert all(e["j_p"] > 0.10 for block in (odds, minutes) for e in block.values())
    assert all(e["coefficients"]["lcc"]["stars"] == 0 for b in (odds, minutes) for e in b.values())
    assert all(entry["coefficients"]["maxalccfu"]["stars"] == 0 for entry in minutes.values())
    assert all(entry["coefficients"]["maxalccfu"]["stars"] >= 2 for entry in odds.values())
    for block in (odds, minutes):
        for name in rb.HHI:
            assert min(entry["coefficients"][name]["stars"] for entry in block.values()) < 2
    held = odds["driscoll_kraay"]["article_coefficients"]
    assert (held["rthhi"]["stars"], held["maxcthhi"]["stars"]) == (0, 1)
    assert all(same[name]["share_equal"] == 1 for name in rb.ALL_INSTRUMENTS)
    # Section 4.
    assert all(entry["coefficients"]["maxcthhi"]["stars"] >= 2 for entry in calm_odds.values())
    assert sum(e["anderson_rubin"]["joint"]["p"] < 0.05 for e in calm_odds.values()) == 4
    assert calm_minutes["hac_4"]["coefficients"]["rthhi"]["stars"] == 2
    # Section 5.
    entries = loo["without_route"] | {f"pair {k}": v for k, v in loo["without_city_pair"].items()}
    for name, entry in entries.items():
        cells = entry["by_covariance"]["hac_4"]["coefficients"]
        assert cells["maxcthhi"]["stars"] == 3
        if name not in ("SBBV-SBEG", "pair SBBV-SBEG"):
            assert cells["maxalccfu"]["stars"] >= 2
