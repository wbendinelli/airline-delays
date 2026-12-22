"""The controls entered flexibly: the switch-off, the folds, a small recovery, the report.

The first test is the one that matters. With least squares as the learner and one
fold, the procedure has to return the linear column of the repository, in the
coefficients, the standard errors and the first-stage F.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from threadpoolctl import threadpool_limits

from airline_delays import paths
from airline_delays.estimation import flexible_controls as fc
from airline_delays.estimation import kp as kpmod
from airline_delays.estimation import robustness as rb
from airline_delays.estimation.flexible_controls_report import (
    fill_appendix,
    fill_note,
    write_markdown,
)
from airline_delays.estimation.sample import build_sample
from airline_delays.estimation.specification import ColumnSpec

REPORTS = paths.REPLICATION_REPORTS


@pytest.fixture(scope="module", autouse=True)
def one_thread() -> Iterator[None]:
    """These fits are small: on a busy machine the threads cost more than they save."""
    with threadpool_limits(1):
        yield


@pytest.fixture(scope="module")
def committed() -> dict:
    return json.loads((REPORTS / "flexible_controls.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def sample() -> pd.DataFrame:
    return build_sample()


@pytest.fixture(scope="module")
def baseline(sample: pd.DataFrame) -> fc.Column:
    return fc.load_column(sample, fc.BASELINE)


# ---------------------------------------------------------------- the switch-off
@pytest.mark.parametrize("number", rb.HEADLINE_COLUMNS)
def test_least_squares_and_one_fold_give_the_linear_column(
    sample: pd.DataFrame, number: int
) -> None:
    result = fc.switch_off(fc.load_column(sample, number))
    for cells in result.values():
        strength = cells["weak_kp_f"]
        assert strength["procedure"] == pytest.approx(strength["repository"], rel=1e-8)
        for name in rb.HHI:
            for part in ("b", "se"):
                pair = cells[name][part]
                assert pair["procedure"] == pytest.approx(pair["repository"], rel=1e-8)


def test_the_switch_off_equals_the_committed_replication(baseline: fc.Column) -> None:
    """The same check against ``results.json``, which comes from ``linearmodels``."""
    column = json.loads((REPORTS / "results.json").read_text(encoding="utf-8"))
    printed = column["table3"]["replicated"]["columns"][str(fc.BASELINE)]
    ours = fc.switch_off(baseline)["hac_4"]
    for name in rb.HHI:
        assert ours[name]["b"]["procedure"] == pytest.approx(printed["b"][name], rel=1e-6)
        assert ours[name]["se"]["procedure"] == pytest.approx(printed["se"][name], rel=1e-6)


# --------------------------------------------------------------------- the folds
def test_a_route_is_in_one_fold_and_the_draw_is_fixed_by_its_seed(baseline: fc.Column) -> None:
    folds = fc.route_folds(baseline.route, fc.SEEDS[0])
    assert (pd.Series(folds).groupby(baseline.route).nunique() == 1).all()
    assert set(folds) == set(range(fc.N_FOLDS))
    assert np.array_equal(folds, fc.route_folds(baseline.route, fc.SEEDS[0]))
    assert not np.array_equal(folds, fc.route_folds(baseline.route, fc.SEEDS[1]))


def test_a_row_is_never_predicted_from_its_own_route() -> None:
    """A target that is only a route's own level cannot be predicted from the other routes."""
    route = np.repeat(np.arange(20), 150)
    level = np.random.default_rng(1).normal(size=20)[route]
    controls = np.column_stack([route, route]).astype(float)
    folds = fc.route_folds(route, 3)
    held_out = fc.out_of_fold_residual(level, controls, folds, "trees", 3)
    leaky = fc.out_of_fold_residual(level, controls, np.arange(len(route)) % 5, "trees", 3)
    assert leaky.std() < 0.2 * level.std()
    assert held_out.std() > 0.8 * level.std()


# -------------------------------------------------------------------- small panel
def _small_column(seed: int, n_routes: int = 80, n_periods: int = 60) -> fc.Column:
    """Two regressors, three instruments, three controls that enter through a bounded square."""
    rng = np.random.default_rng(seed)
    route = np.repeat(np.arange(n_routes), n_periods)
    n = len(route)
    controls = rng.normal(size=(n, 3))
    square = 2 * np.tanh(controls[:, 0]) ** 2
    instruments = rng.normal(size=(n, 3)) + 0.8 * square[:, None]
    shock = rng.normal(size=n)
    noise = rng.normal(size=(n, 2)) + shock[:, None]
    endog = instruments @ np.array([[1.0, 0.0], [0.0, 1.0], [0.5, 0.5]]) + noise
    endog += square[:, None]
    y = endog @ np.array([1.0, -1.5]) + 3 * square + shock + rng.normal(size=n)
    basis = np.linalg.qr(np.ones((n, 1)))[0]
    y, endog, controls, instruments = (
        v - basis @ (basis.T @ v) for v in (y, endog, controls, instruments)
    )
    names = ("rthhi", "maxcthhi", "w1", "w2", "w3")
    block = rb.Block(
        y=y,
        x=np.hstack([endog, controls]),
        z=np.hstack([controls, instruments]),
        basis=basis,
        names=names,
        n_endog=2,
        n_params=6,
        zero_rows=0,
        groups={"route": route, "month": np.tile(np.arange(n_periods), n_routes)},
    )
    spec = ColumnSpec(0, "y", names[2:], names[:2], ("z1", "z2", "z3"))
    return fc.Column(spec, block, np.hstack([basis, np.linalg.qr(controls)[0]]))


def _estimate(column: fc.Column, learner: str) -> np.ndarray:
    folds = fc.route_folds(column.route, 5)
    parts = np.column_stack([column.block.y, column.endog, column.instruments])
    parts = np.column_stack(
        [fc.out_of_fold_residual(t, column.controls, folds, learner, 5) for t in parts.T]
    )
    fitted = fc.second_step(fc.residual_block(column, parts[:, 0], parts[:, 1:3], parts[:, 3:]))
    return np.array(list(fitted["route"]["b"].values()))


def test_the_trees_recover_what_linear_controls_miss() -> None:
    column = _small_column(11)
    truth = np.array([1.0, -1.5])
    flexible = np.abs(_estimate(column, "trees") - truth)
    linear = np.abs(_estimate(column, fc.LINEAR) - truth)
    assert (flexible < 0.2).all()
    assert linear.max() > 3 * flexible.max()


@pytest.mark.parametrize("learner", fc.LEARNERS)
def test_the_same_seed_gives_the_same_estimate(learner: str) -> None:
    column = _small_column(12, n_periods=15)
    assert np.array_equal(_estimate(column, learner), _estimate(column, learner))


def test_the_median_adjusted_error_adds_the_spread_of_the_draws() -> None:
    draws = [{"route": {"b": {"x": b}, "se": {"x": 3.0}}} for b in (-4.0, 0.0, 4.0)]
    cell = fc.combine(draws)["route"]["x"]
    assert cell["b"] == 0.0
    assert cell["se"] == pytest.approx(5.0)  # the median of 25, 9 and 25


# ----------------------------------------------------------- the simulated panels
def test_the_simulated_panel_has_the_coefficients_it_was_given(
    baseline: fc.Column, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Take the known functions and errors out: what is left is exactly ``Y b``."""
    monkeypatch.setattr(fc, "CALIBRATION_DRAWS", 10)
    truth = fc.build_truth(baseline)
    assert truth.beta[0] > 0 > truth.beta[1]
    y, endog = fc.simulate(baseline, truth, 0)
    again, _ = fc.simulate(baseline, truth, 0)
    other, _ = fc.simulate(baseline, truth, 1)
    assert np.array_equal(y, again)
    assert not np.allclose(y, other)
    errors = truth.errors * fc._route_signs(0, baseline.route, stream=0)
    rest = fc._project_out(
        baseline.block.basis, truth.linear[:, 2] + truth.nonlinear[:, 2] + errors[:, 2]
    )
    assert y - rest == pytest.approx(endog @ truth.beta, abs=1e-9)


def test_the_gate_reads_the_first_stage_without_the_outcome(baseline: fc.Column) -> None:
    """Gate 1 is a function of the regressors and the instruments alone."""
    stage = fc.FirstStage(
        kpmod.partial_out(baseline.endog, baseline.controls)[None],
        kpmod.partial_out(baseline.instruments, baseline.controls)[None],
    )
    stages = {fc.BASELINE: {name: stage for name in fc.LEARNERS}}
    result = fc.gate_one({fc.BASELINE: baseline}, stages)
    entry = result["columns"][str(fc.BASELINE)]
    assert entry["trees"]["route"]["median"] == pytest.approx(entry["linear"]["route"], rel=1e-8)


# --------------------------------------------------------------------- the report
def test_the_committed_markdown_is_what_the_json_renders(committed: dict) -> None:
    text = (REPORTS / "flexible_controls.md").read_text(encoding="utf-8")
    assert text == write_markdown(committed)


def test_the_tables_of_the_note_are_what_the_json_renders(committed: dict) -> None:
    text = fc.NOTE.read_text(encoding="utf-8")
    assert text == fill_note(text, committed)


def test_the_table_of_appendix_e_is_what_the_json_renders(committed: dict) -> None:
    text = fc.APPENDIX.read_text(encoding="utf-8")
    assert text == fill_appendix(text, committed)


def test_section_13_of_appendix_e_quotes_the_report(committed: dict) -> None:
    """Every number the section states in a sentence is a value of the committed report."""
    text = fc.APPENDIX.read_text(encoding="utf-8")
    start = text.index("## 13. The controls entered flexibly")
    section = " ".join(text[start : text.index("## Scope and next steps")].split())
    zero, one = committed["gate_0"], committed["gate_1"]
    block = one["columns"][str(fc.BASELINE)]
    linear = block["linear"]["route"]
    draws = len(committed["meta"]["seeds"])

    assert zero["passed"] and all(zero["passed_by"].values())
    assert not one["passed"] and committed["estimates"] is None
    assert f"{zero['n_repetitions']} simulated panels" in section
    assert f"{committed['meta']['n_folds']} folds of routes drawn {draws} times" in section
    assert f"gives {block['least_squares']['route']['median']:.2f}" in section
    assert (
        f"the F is {block['trees']['route']['median']:.2f} and with a random forest "
        f"{block['forest']['route']['median']:.2f}"
    ) in section
    assert f"the highest of the {draws} draws is below {linear:.2f}" in section
    assert max(block[name]["route"]["max"] for name in fc.LEARNERS) < linear

    simulated = {
        name: f"{score['median_weak_kp_f_route']:.1f}" for name, score in zero["by_learner"].items()
    }
    assert simulated["trees"] == simulated["forest"] < simulated["linear"]
    assert (
        f"from {simulated['linear']} with linear controls to {simulated['trees']} with either"
        in section
    )


def test_the_pages_are_a_function_of_the_committed_report(
    committed: dict, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """What `--render` writes, on copies: the Markdown report and both pages come out unchanged."""
    copies = {}
    for name, page in (("NOTE", fc.NOTE), ("APPENDIX", fc.APPENDIX)):
        copies[page] = tmp_path / page.name
        copies[page].write_bytes(page.read_bytes())
        monkeypatch.setattr(fc, name, copies[page])
    fc.write_pages(committed, tmp_path, pages=True)
    written = (tmp_path / "flexible_controls.md").read_bytes()
    assert written == (REPORTS / "flexible_controls.md").read_bytes()
    for page, copy in copies.items():
        assert copy.read_bytes() == page.read_bytes()


def test_no_estimate_is_committed_unless_both_gates_passed(committed: dict) -> None:
    both = committed["gate_0"]["passed"] and committed["gate_1"]["passed"]
    assert committed["both_gates_passed"] == both
    assert (committed["estimates"] is not None) == both


def test_the_report_was_run_with_the_settings_of_the_code(committed: dict) -> None:
    assert committed["meta"]["settings"] == fc.SETTINGS
    assert committed["meta"]["seeds"] == list(fc.SEEDS)
    assert committed["gate_0"]["n_repetitions"] == fc.N_REPETITIONS


def test_the_linear_strength_is_the_one_of_the_summary(committed: dict) -> None:
    robustness = json.loads((REPORTS / "robustness.json").read_text(encoding="utf-8"))
    published = robustness["inference"]["table3"][str(fc.BASELINE)]["by_covariance"]
    ours = committed["gate_1"]["columns"][str(fc.BASELINE)]["linear"]
    for key in ("hac_4", "route"):
        assert ours[key] == pytest.approx(published[key]["weak_kp_f"], rel=1e-6)
