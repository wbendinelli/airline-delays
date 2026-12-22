"""Sections 8 and 9 of Appendix E: nearly excluded instruments, and the specification curve.

At ``delta = 0`` the interval has to be the ordinary one. On simulated panels where the
instruments do enter the outcome, the interval at the true size of that effect has to cover the
coefficient about as often as it says, and the ordinary interval less often. The curve has to
hold every combination once and to print Tables 3, 5 and 6 at the article's choices.
"""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from airline_delays import paths
from airline_delays.estimation import exclusion as ex
from airline_delays.estimation import robustness as rb
from airline_delays.estimation import specification_curve as sc
from airline_delays.estimation.compare import stars_of
from airline_delays.estimation.sample import build_sample
from airline_delays.reporting import specification_curve_report as report

SEED = 20162
TRUTH = np.array([1.0, -2.0])


@pytest.fixture(scope="module")
def nearly() -> dict:
    return ex.load()


@pytest.fixture(scope="module")
def curve() -> dict:
    return sc.load()


@pytest.fixture(scope="module")
def sample() -> pd.DataFrame:
    return build_sample()


@pytest.fixture(scope="module")
def page() -> str:
    return rb.PAGE.read_text(encoding="utf-8")


def _close(old: object, new: object, where: str = "") -> None:
    if isinstance(old, dict):
        assert isinstance(new, dict) and set(old) == set(new), where
        for key in old:
            _close(old[key], new[key], f"{where}.{key}")
    elif isinstance(old, list):
        assert isinstance(new, list) and len(old) == len(new), where
        for index, (a, b) in enumerate(zip(old, new, strict=True)):
            _close(a, b, f"{where}[{index}]")
    elif isinstance(old, float):
        assert new == pytest.approx(old, rel=1e-5, abs=1e-8), where
    else:
        assert new == old, where


# ------------------------------------------------------------------ section 8
def _simulated(rng: np.random.Generator, delta: float, n: int = 800) -> rb.Block:
    """One endogenous pair, four instruments, no controls; the direct effects are drawn."""
    basis = np.full((n, 1), 1 / np.sqrt(n))
    z = rng.normal(size=(n, 4)) @ np.linalg.cholesky(np.full((4, 4), 0.4) + 0.6 * np.eye(4)).T
    error = rng.normal(size=n)
    endog = z @ np.array([[0.8, 0.1], [0.2, 0.7], [0.3, 0.3], [0.1, -0.4]])
    endog = endog + 0.5 * error[:, None] + rng.normal(size=(n, 2))
    z, endog = z - z.mean(axis=0), endog - endog.mean(axis=0)
    y = endog @ TRUTH + error - error.mean()
    y = y + z @ (rng.normal(size=4) * delta * y.std() / z.std(axis=0))
    route = np.repeat(np.arange(n // 10), 10)
    return rb.Block(
        y=y,
        x=endog,
        z=z,
        basis=basis,
        names=("e1", "e2"),
        n_endog=2,
        n_params=3,
        zero_rows=0,
        groups={"route": route, "pair": route, "month": np.tile(np.arange(10), n // 10)},
    )


@pytest.mark.parametrize("covariance", rb.COVARIANCES[:4], ids=lambda c: c.key)
def test_at_delta_zero_the_interval_is_the_ordinary_one(covariance: rb.Covariance) -> None:
    block = _simulated(np.random.default_rng(SEED), 0.0)
    ordinary = rb.two_step_gmm(block, rb.smoother(block, covariance))
    ours = ex.sensitivity(block, covariance)
    for name in ("e1", "e2"):
        b, half = ordinary["b"][name], ex.Z95 * ordinary["se"][name]
        for version in ("normal", "bounded"):
            assert ours[name]["by_delta"]["0"][version] == pytest.approx([b - half, b + half])


def test_the_loadings_are_the_derivative_of_the_estimator() -> None:
    """With the weight held, moving ``y`` by ``Z g`` moves the coefficient by ``A g`` exactly."""
    block = _simulated(np.random.default_rng(SEED), 0.0)
    fitted = rb.two_step_gmm(block, rb.row_hac_smoother(4))
    g = np.array([0.3, -0.2, 0.1, 0.4])
    load = ex.loadings(block, fitted, np.ones(4))
    moved = fitted["bread"] @ (block.z.T @ (block.y + block.z @ g) / block.n_obs)
    assert moved - np.array(list(fitted["b"].values())) == pytest.approx(load @ g)


def test_the_interval_at_the_true_delta_covers_the_truth() -> None:
    """400 panels whose instruments enter the outcome: about 95% at the true size, less at 0."""
    rng, delta, draws = np.random.default_rng(SEED), 0.1, 400
    at_true: list[bool] = []
    at_zero: list[bool] = []
    for _ in range(draws):
        block = _simulated(rng, delta)
        fitted = rb.two_step_gmm(block, rb.row_hac_smoother(0))
        load = ex.loadings(block, fitted, ex.scales(block)["unit"])
        for row, truth in enumerate(TRUTH):
            b, se = (list(fitted[key].values())[row] for key in ("b", "se"))
            for size, seen in ((delta, at_true), (0.0, at_zero)):
                low, high = ex.intervals(b, se, load[row], size)["normal"]
                seen.append(low <= truth <= high)
    assert np.mean(at_true) == pytest.approx(0.95, abs=4 * np.sqrt(0.95 * 0.05 / draws))
    assert np.mean(at_zero) < 0.80


def test_the_threshold_is_where_the_interval_touches_zero() -> None:
    b, se, load = -1.5, 0.5, np.array([30.0, -80.0, 10.0])
    for version, delta in ex.thresholds(b, se, load).items():
        assert delta > 0
        assert ex.intervals(b, se, load, delta)[version][1] == pytest.approx(0, abs=1e-12)
    assert ex.thresholds(0.5, 0.5, load) == {"normal": 0.0, "bounded": 0.0}


def test_the_bounded_interval_is_the_union_over_the_corners() -> None:
    b, se, load, delta = 0.8, 0.2, np.array([5.0, -3.0, 2.0]), 0.05
    corners = np.array(np.meshgrid(*[[-delta, delta]] * 3)).reshape(3, -1)
    centres = b + load @ corners
    expected = [centres.min() - ex.Z95 * se, centres.max() + ex.Z95 * se]
    assert ex.intervals(b, se, load, delta)["bounded"] == pytest.approx(expected)


def test_the_exclusion_report_is_fresh(nearly: dict) -> None:
    _close(nearly, json.loads(json.dumps(ex.build())))


def test_delta_zero_prints_the_first_table_of_the_appendix(nearly: dict) -> None:
    path = paths.REPLICATION_REPORTS / "robustness.json"
    known = json.loads(path.read_text(encoding="utf-8"))["inference"]["table3"]
    for column, block in nearly["columns"].items():
        for key, cells in block["by_covariance"].items():
            for name, cell in cells.items():
                reference = known[column]["by_covariance"][key]["coefficients"][name]
                assert (cell["b"], cell["se"]) == (reference["b"], reference["se"])


# ------------------------------------------------------------------ section 9
def test_the_curve_holds_every_combination_once(curve: dict) -> None:
    specs = curve["specifications"]
    product = 1
    for values in curve["meta"]["choices"].values():
        product *= len(values)
    keys = Counter(tuple(s[choice] for choice in sc.CHOICES) for s in specs)
    assert product == sc.n_specifications() == len(specs) == len(keys) == 504
    assert curve["meta"]["n_specifications"] == 504
    assert curve["meta"]["choices"] == sc.CHOICES
    assert max(keys.values()) == 1
    assert sum(sc.is_article(s) for s in specs) == 2
    assert all(s["estimates"] is not None for s in specs)
    points = {
        (s["outcome"], s["estimator"], s["sample"], s["low_cost"], s["maxprdel"])
        + ((s["variance"],) if s["estimator"] == "gmm2s" else ())
        for s in specs
    }
    assert len(points) == 216


@pytest.mark.parametrize(
    ("estimator", "table"), [("gmm2s", "table3"), ("liml", "table5"), ("ols", "table6")]
)
def test_the_curve_prints_the_three_tables_at_the_article_choices(
    curve: dict, estimator: str, table: str
) -> None:
    path = paths.REPLICATION_REPORTS / "results.json"
    results = json.loads(path.read_text(encoding="utf-8"))
    choice = sc.ARTICLE_CHOICE | {"estimator": estimator}
    for outcome, column in sc.OUTCOMES.items():
        reference = results[table]["replicated"]["columns"][str(column)]
        spec = next(
            s
            for s in curve["specifications"]
            if s["outcome"] == outcome and all(s[k] == v for k, v in choice.items())
        )
        assert spec["n_obs"] == reference["stats"]["n_obs"]
        for name, cell in spec["estimates"].items():
            assert cell["b"] == pytest.approx(reference["b"][name], rel=1e-6)
            assert cell["se"] == pytest.approx(reference["se"][name], rel=1e-6)


def test_liml_clustered_equals_linearmodels() -> None:
    from linearmodels.iv import IVLIML

    block = _simulated(np.random.default_rng(SEED), 0.0)
    route = block.groups["route"]
    # The means are out already; two parameters are left, and the block counts them.
    block = replace(block, n_params=2)
    reference = IVLIML(block.y, None, block.x, block.z).fit(
        cov_type="clustered", clusters=route, debiased=True
    )
    point = sc.k_class(block, "liml")
    errors = sc.k_class_errors(block, point, rb.cluster_smoother(route))
    assert point[0] == pytest.approx(np.asarray(reference.params), rel=1e-8)
    assert errors == pytest.approx(np.asarray(reference.std_errors), rel=1e-6)


def test_one_corner_of_the_curve_is_fresh(curve: dict, sample: pd.DataFrame) -> None:
    """The combination farthest from the article's, re-estimated; the tallies from the file."""
    frame = sc.samples(sample)["no_crisis"]
    stored = {
        (s["estimator"], s["variance"]): s
        for s in curve["specifications"]
        if (s["outcome"], s["sample"], s["low_cost"], s["maxprdel"])
        == ("minutes", "no_crisis", "without", "without")
    }
    for group in (("gmm2s", "liml"), ("ols",)):
        spec = sc.variant(rb._spec(sc.ESTIMATORS[group[0]], 4), "without", "without")
        for entry in sc.estimate_block(rb.partial_block(frame, spec), group):
            old = stored[entry["estimator"], entry["variance"]]
            _close(old["estimates"], entry["estimates"])
    assert sc.tally(curve["specifications"]) == curve["tally"]
    assert sc.strength_range(curve["specifications"]) == curve["weak_kp_f_range"]


# ------------------------------------------------------------- the page says what the JSON says
def test_the_tables_of_the_two_sections_are_rendered_from_the_json(
    page: str, nearly: dict, curve: dict
) -> None:
    for tables, payload in ((ex.PAGE_TABLES, nearly), (sc.PAGE_TABLES, curve)):
        for name, render in tables.items():
            assert f"<!-- table:{name} -->\n\n{render(payload)}\n\n<!-- /table:{name} -->" in page


def test_the_figures_state_the_counts_of_the_json(curve: dict) -> None:
    for name in report.NAMES:
        drawn = report.figure_path(name).read_text(encoding="utf-8")
        for line in report.title(curve, name).split("\n"):
            assert line.replace("'", "&#39;") in drawn or line in drawn


def test_the_sentences_of_section_8_are_true(page: str, nearly: dict) -> None:
    text = " ".join(page.split())
    odds, minutes = nearly["columns"]["2"], nearly["columns"]["4"]

    def least(block: dict, name: str, version: str, key: str = "hac_4") -> float:
        return block["by_covariance"][key][name]["smallest_delta"][version]

    o = [f"{least(odds, n, v):.4f}" for v in ("normal", "bounded") for n in rb.HHI]
    m = [f"{least(minutes, n, v):.4f}" for v in ("normal", "bounded") for n in rb.HHI]
    direct_odds = 0.1 * least(odds, "maxcthhi", "normal") * odds["gamma_per_delta"]["h3_maxcthhi"]
    direct_minutes = (
        0.1 * least(minutes, "maxcthhi", "normal") * minutes["gamma_per_delta"]["h1_maxcthhi"]
    )
    shares = [
        100 * block["by_covariance"]["hac_4"][n]["share_of_reduced_form"]["normal"]
        for block in (odds, minutes)
        for n in rb.HHI
    ]
    corners = [
        100 * block["by_covariance"]["hac_4"][n]["share_of_reduced_form"]["bounded"]
        for block in (odds, minutes)
        for n in rb.HHI
    ]
    ends = [
        max(
            abs(cell["reestimated_end"])
            for cells in block["by_covariance"].values()
            for cell in cells.values()
            if "reestimated_end" in cell
        )
        for block in (odds, minutes)
    ]
    for sentence in (
        f"a $`\\delta`$ of {o[0]} for `rthhi` and {o[1]} for `maxcthhi` in the normal version",
        f"and {o[2]} and {o[3]} in the bounded one",
        f"the thresholds are {m[0]} and {m[1]}, and {m[2]} and {m[3]}",
        f"a direct effect of about {direct_odds:.3f} in the log-odds",
        f"In minutes it is about {direct_minutes:.2f} of a minute",
        (
            f"{odds['reduced_form_sd']:.3f} of the outcome's in the odds column and "
            f"{minutes['reduced_form_sd']:.3f} in minutes"
        ),
        f"between {min(shares):.0f}% and {max(shares):.0f}% at the four normal thresholds",
        f"At the four bounded ones it is between {min(corners):.0f}% and {max(corners):.0f}%",
        f"at most {ends[0]:.3f} in the odds column and {ends[1]:.2f} minutes",
    ):
        assert sentence in text, sentence
    for block in (odds, minutes):
        for key in ("route", "city_pair", "route_and_month"):
            assert all(least(block, n, v, key) == 0 for n in rb.HHI for v in ("normal", "bounded"))
        for key in block["by_covariance"]:
            for n in rb.HHI:
                assert least(block, n, "bounded", key) <= least(block, n, "normal", key)


def test_the_sentences_of_section_9_are_true(page: str, curve: dict) -> None:
    text = " ".join(page.split())
    specs = curve["specifications"]
    whole = "no_crisis", "no_boa_vista_manaus"
    clustered = ("route", "city_pair", "route_and_month")

    def found(name: str, sign: int, level: bool = True, **where: object) -> tuple[int, int]:
        """(how many of `sign`, inside 5% if `level`; how many carry `name`) among `where`."""
        total = hits = 0
        for s in specs:
            if name not in s["estimates"]:
                continue
            if any(s[k] not in (v if isinstance(v, tuple) else (v,)) for k, v in where.items()):
                continue
            cell = s["estimates"][name]
            total += 1
            hits += np.sign(cell["b"]) == sign and (
                not level or stars_of(cell["b"], cell["se"]) >= 2
            )
        return int(hits), total

    iv = ("gmm2s", "liml")
    assert found("rthhi", 1, False, estimator=iv) == (336, 336)
    assert found("maxcthhi", -1, False, estimator=iv) == (336, 336)
    assert found("rthhi", -1, False, estimator="ols", outcome="odds") == (84, 84)
    assert found("rthhi", -1, estimator="ols", outcome="odds") == (63, 84)
    assert found("maxcthhi", 1, False, estimator="ols") == (28, 168)
    assert found("maxcthhi", 1, False, estimator="ols", outcome="odds", sample="article")[0] == 28
    assert found("maxcthhi", 1)[0] == 0
    # The level varies most across the choices of errors.
    for name, own in (("rthhi", "positive_5pct"), ("maxcthhi", "negative_5pct")):
        spread = {}
        for choice, values in curve["tally"][name]["by_choice"].items():
            shares = [cell[own] / cell["n"] for cell in values.values()]
            spread[choice] = max(shares) - min(shares)
        assert max(spread, key=spread.get) == "variance"
    # The two bullets.
    by_errors = [found("rthhi", 1, estimator=iv, variance=v) for v in ("hac_4", *clustered)]
    assert by_errors == [(42, 48), (2, 48), (0, 48), (0, 48)]
    dk = found("rthhi", 1, estimator=iv, outcome="odds", variance="driscoll_kraay")
    assert dk[0] == 0
    for variance in clustered:
        assert found("rthhi", 1, estimator=iv, outcome="odds", variance=variance) == (0, 24)
    by_errors = [found("maxcthhi", -1, estimator=iv, variance=v) for v in ("hac_4", *clustered)]
    assert by_errors == [(48, 48), (16, 48), (12, 48), (16, 48)]
    outside = found("maxcthhi", -1, estimator=iv, variance=clustered, outcome="odds", sample=whole)
    assert outside[0] == 44
    assert found("maxcthhi", -1, estimator=iv, variance=clustered, sample="article")[0] == 0
    # The low-cost terms.
    assert found("lcc", 1, estimator=iv) == (2, 168) and found("lcc", -1, estimator=iv)[0] == 0
    assert found("lcc", 1, estimator=iv, outcome="minutes")[0] == 2
    assert found("lcc", -1, estimator="ols") == (76, 84)
    assert found("maxalccfu", -1)[0] == 60 and found("maxalccfu", 1)[0] == 0
    assert found("maxalccfu", -1, estimator=iv, outcome="odds")[0] == 60
    assert found("maxalccfu", -1, sample="no_boa_vista_manaus") == (4, 84)
    for sentence in (
        "That is 504 specifications, 252 for each outcome, and all were estimated.",
        "so the grid holds 216 separate point estimates",
        "The 336 instrumented specifications all give the article's sign",
        "in all 84 specifications for the odds, 63 of them inside 5%",
        "28 specifications, all for the odds in the article's sample, none inside 5%",
        "in 42 of 48 specifications under the article's errors. It is in 2 of 48 clustered by route",
        "in none of the 24 under Driscoll-Kraay errors either",
        "in all 48 under the article's errors, in 16 clustered by route, 12 by city pair and 16 by",
        "Those 44 are all for the odds",
        "in 2 of 168 specifications, both positive and in minutes",
        "negative inside 5% in 76 of 84",
        "inside 5% in 60, all negative, instrumented and for the odds, and 56 of them carry",
        "Without those rows 4 of 84 are",
    ):
        assert sentence in text, sentence
