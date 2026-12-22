"""The two concentration terms with the control variables entered flexibly.

**Extension.** Bendinelli, Bettini and Oliveira (2016) enter their control
variables linearly. This module keeps their sample, their two endogenous
regressors, their excluded instruments, their fixed effects and their two-step
GMM, and lets the controls enter through a function learned from the data. The
protocol, fixed before any estimate, is ``docs/notes/flexible-controls-2026-12-22.md``.

The model is partially linear with two endogenous regressors ``Y``::

    y = Y b + g(W) + u ,   E[u | Z, W] = 0

with every variable already free of the route, month and region-by-month dummies
(:func:`~airline_delays.estimation.robustness.partial_block`). The score is the
partialled-out one, written by hand because it needs two regressors::

    m(b) = (Z - E[Z|W]) ((y - E[y|W]) - (Y - E[Y|W]) b)

Each conditional mean is predicted out of fold, with all months of a route in one
fold. The residuals go to
:func:`~airline_delays.estimation.robustness.two_step_gmm`.

**The switch-off.** With least squares as the learner and one fold that is both
fitted and predicted, the residuals are those of the Frisch-Waugh-Lovell theorem.
The argument that lets ``robustness`` project the dummies out then holds for the
controls too, so the coefficients, the standard errors and the first-stage F are
those of the linear column. The basis handed to the second step therefore spans
the dummies and the controls. The parameter count is that of the linear column
for every learner, which keeps the finite-sample factors on one scale.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.utils.parallel import Parallel, delayed

from airline_delays import paths
from airline_delays.estimation import kp as kpmod
from airline_delays.estimation import robustness as rb
from airline_delays.estimation import table3
from airline_delays.estimation.flexible_controls_report import (
    fill_appendix,
    fill_note,
    write_markdown,
)
from airline_delays.estimation.loader import resolve_panel
from airline_delays.estimation.published import load as load_published
from airline_delays.estimation.report import dump
from airline_delays.estimation.sample import build_sample
from airline_delays.estimation.specification import ColumnSpec

NOTE = paths.REPO_ROOT / "docs" / "notes" / "flexible-controls-2026-12-22.md"
APPENDIX = paths.REPO_ROOT / "docs" / "study" / "appendix-e-other-inference-choices.md"

BASELINE = 2
N_FOLDS = 5
SEEDS: tuple[int, ...] = tuple(range(2016001, 2016021))
SIMULATION_SEED = 20161222
N_REPETITIONS = 500
CALIBRATION_DRAWS = 200
Z95 = 1.96
#: Gate 0, as the protocol fixes it.
COVERAGE_BAND = (0.90, 0.98)
SIGN_SHARE = 0.90

COVARIANCES: tuple[rb.Covariance, ...] = tuple(
    c for c in rb.COVARIANCES if c.key in ("hac_4", "route")
)
CLUSTERED = "route"

#: The settings of the protocol. They were chosen on running time, on noise targets.
SETTINGS: dict[str, dict[str, Any]] = {
    "trees": {
        "max_iter": 100,
        "learning_rate": 0.1,
        "max_leaf_nodes": 15,
        "min_samples_leaf": 50,
        "early_stopping": False,
    },
    "forest": {
        "n_estimators": 50,
        "min_samples_leaf": 20,
        "max_features": 3,
        "max_samples": 0.5,
    },
}
LEARNERS: tuple[str, ...] = tuple(SETTINGS)
LINEAR = "least_squares"


# --------------------------------------------------------------------- residuals
def make_learner(name: str, seed: int) -> Any:
    """The scikit-learn regressor `name`, with the settings of the protocol."""
    if name == LINEAR:
        from sklearn.linear_model import LinearRegression

        return LinearRegression(fit_intercept=False)
    if name == "trees":
        from sklearn.ensemble import HistGradientBoostingRegressor

        return HistGradientBoostingRegressor(random_state=seed, **SETTINGS[name])
    if name == "forest":
        from sklearn.ensemble import RandomForestRegressor

        return RandomForestRegressor(random_state=seed, n_jobs=1, **SETTINGS[name])
    raise ValueError(f"unknown learner {name!r}")


def route_folds(route: np.ndarray, seed: int, n_folds: int = N_FOLDS) -> np.ndarray:
    """The fold of every row. A route is in one fold, and folds hold as many routes as they can."""
    n_routes = int(route.max()) + 1
    order = np.random.default_rng(seed).permutation(n_routes)
    fold = np.empty(n_routes, dtype=np.int64)
    fold[order] = np.arange(n_routes) % n_folds
    return fold[route]


def out_of_fold_residual(
    target: np.ndarray, controls: np.ndarray, folds: np.ndarray | None, learner: str, seed: int
) -> np.ndarray:
    """`target` less its prediction from `controls`, each fold predicted from the others.

    With `folds` left out the learner is fitted and evaluated on the same rows:
    that is the switch-off check, and it is meant for least squares only.
    """
    if folds is None:
        return target - make_learner(learner, seed).fit(controls, target).predict(controls)
    residual = np.empty_like(target)
    for k in np.unique(folds):
        held = folds == k
        model = make_learner(learner, seed).fit(controls[~held], target[~held])
        residual[held] = target[held] - model.predict(controls[held])
    return residual


@dataclass(frozen=True)
class Column:
    """One column with the dummies projected out, split into the parts of the model."""

    spec: ColumnSpec
    block: rb.Block
    #: Spans the dummies and the controls.
    basis: np.ndarray

    @property
    def controls(self) -> np.ndarray:
        return self.block.x[:, self.block.n_endog :]

    @property
    def endog(self) -> np.ndarray:
        return self.block.x[:, : self.block.n_endog]

    @property
    def instruments(self) -> np.ndarray:
        return self.block.z[:, self.controls.shape[1] :]

    @property
    def route(self) -> np.ndarray:
        return self.block.groups["route"]


def load_column(sample: pd.DataFrame, number: int) -> Column:
    """Column `number` of Table 3."""
    spec = next(s for s in table3.SPECS if s.column == number)
    block = rb.partial_block(sample, spec)
    controls = block.x[:, block.n_endog :]
    return Column(spec, block, np.hstack([block.basis, np.linalg.qr(controls)[0]]))


def residual_block(
    column: Column, y: np.ndarray, endog: np.ndarray, instruments: np.ndarray
) -> rb.Block:
    """The second-step problem: two regressors, the excluded instruments, nothing else."""
    return replace(
        column.block,
        y=y,
        x=endog,
        z=instruments,
        basis=column.basis,
        names=column.block.names[: column.block.n_endog],
    )


def weak_f(column: Column, endog: np.ndarray, instruments: np.ndarray, key: str) -> float:
    """The Kleibergen-Paap F of residualised blocks, as the repository measures it."""
    covariance = next(c for c in COVARIANCES if c.key == key)
    cov = rb.moment_cov(rb.smoother(column.block, covariance))
    return kpmod.rk_statistics(
        endog, instruments, moment_cov=cov, n_included=column.block.n_included
    ).wald_f


def second_step(block: rb.Block) -> dict[str, dict[str, Any]]:
    """Coefficients and standard errors of the residualised problem, by covariance."""
    out = {}
    for covariance in COVARIANCES:
        fitted = rb.two_step_gmm(block, rb.smoother(block, covariance))
        out[covariance.key] = {"b": fitted["b"], "se": fitted["se"], "j_p": fitted["j_p"]}
    return out


def linear_residuals(column: Column, target: np.ndarray) -> np.ndarray:
    """The switch-off: least squares, one fold, fitted and predicted on the same rows."""
    return out_of_fold_residual(target, column.controls, None, LINEAR, 0)


# --------------------------------------------------------------- over the draws
def combine(draws: Sequence[dict[str, dict[str, Any]]]) -> dict[str, Any]:
    """Median coefficient and median-adjusted standard error over the draws of folds."""
    out: dict[str, Any] = {}
    for key in draws[0]:
        out[key] = {}
        for name in draws[0][key]["b"]:
            b = np.array([draw[key]["b"][name] for draw in draws])
            se = np.array([draw[key]["se"][name] for draw in draws])
            centre = float(np.median(b))
            error = float(np.sqrt(np.median(se**2 + (b - centre) ** 2)))
            out[key][name] = {
                "b": centre,
                "se": error,
                "ci95": [centre - Z95 * error, centre + Z95 * error],
                "b_min": float(b.min()),
                "b_max": float(b.max()),
            }
    return out


def _parallel(tasks: Sequence[Any], n_jobs: int) -> list[Any]:
    return list(Parallel(n_jobs=n_jobs)(tasks))


def residuals_over_seeds(
    column: Column, targets: np.ndarray, learner: str, seeds: Sequence[int], n_jobs: int
) -> np.ndarray:
    """Out-of-fold residuals of every column of `targets`, stacked over the draws of folds."""
    tasks = [
        delayed(out_of_fold_residual)(
            targets[:, j], column.controls, route_folds(column.route, seed), learner, seed
        )
        for seed in seeds
        for j in range(targets.shape[1])
    ]
    flat = _parallel(tasks, n_jobs)
    k = targets.shape[1]
    return np.array([np.column_stack(flat[i * k : (i + 1) * k]) for i in range(len(seeds))])


@dataclass(frozen=True)
class FirstStage:
    """Residualised regressors and instruments of one learner, one block per draw."""

    endog: np.ndarray
    instruments: np.ndarray


def first_stage_residuals(
    column: Column, learner: str, seeds: Sequence[int], n_jobs: int
) -> FirstStage:
    """Everything gate 1 needs. The outcome is not read here."""
    k2 = column.block.n_endog
    both = residuals_over_seeds(
        column, np.hstack([column.endog, column.instruments]), learner, seeds, n_jobs
    )
    return FirstStage(both[:, :, :k2], both[:, :, k2:])


def _same_first_stage(one: Column, other: Column) -> bool:
    return all(
        np.array_equal(getattr(one, part), getattr(other, part))
        for part in ("route", "controls", "endog", "instruments")
    )


def gate_one(
    columns: dict[int, Column], stages: dict[int, dict[str, FirstStage]]
) -> dict[str, Any]:
    """The first-stage F of every learner against the linear one. Read on the baseline column."""
    out: dict[str, Any] = {"columns": {}}
    for number, column in columns.items():
        endog, instruments = (
            np.column_stack([linear_residuals(column, block[:, j]) for j in range(block.shape[1])])
            for block in (column.endog, column.instruments)
        )
        entry: dict[str, Any] = {
            "regressand": column.spec.regressand,
            "linear": {c.key: weak_f(column, endog, instruments, c.key) for c in COVARIANCES},
        }
        for learner, stage in stages[number].items():
            entry[learner] = {}
            for c in COVARIANCES:
                values = [
                    weak_f(column, e, z, c.key)
                    for e, z in zip(stage.endog, stage.instruments, strict=True)
                ]
                entry[learner][c.key] = {
                    "median": float(np.median(values)),
                    "min": float(np.min(values)),
                    "max": float(np.max(values)),
                }
        out["columns"][str(number)] = entry
    baseline = out["columns"][str(BASELINE)]
    out["read_on"] = {"column": BASELINE, "covariance": CLUSTERED}
    out["passed_by"] = {
        learner: baseline[learner][CLUSTERED]["median"] >= baseline["linear"][CLUSTERED]
        for learner in LEARNERS
    }
    out["passed"] = all(out["passed_by"].values())
    return out


# ------------------------------------------------------------- gate 0, simulation
@dataclass(frozen=True)
class Truth:
    """The parts the simulated panels are built from."""

    beta: np.ndarray
    #: ``Z pi`` before the common factor, and the factor.
    signal: np.ndarray
    strength: float
    #: Linear and nonlinear functions of the controls, regressors first, outcome last.
    linear: np.ndarray
    nonlinear: np.ndarray
    #: Residuals of the linear equations, in the same order.
    errors: np.ndarray


def _project_out(basis: np.ndarray, values: np.ndarray) -> np.ndarray:
    return values - basis @ (basis.T @ values)


def nonlinear_functions(
    controls: np.ndarray, names: Sequence[str], basis: np.ndarray, sizes: np.ndarray
) -> np.ndarray:
    """Three bounded functions of the controls that share one term, scaled to `sizes`."""
    centred = controls - controls.mean(axis=0)
    t = dict(zip(names, np.tanh(centred / centred.std(axis=0)).T, strict=True))
    common = t["dailyflncong"] ** 2
    functions = np.column_stack(
        [
            common + t["dailyflcong"] * t["pr_connc"],
            common + t["dailyflcong"] * t["prwheather"],
            common + t["dailyflcong"] * t["maxprdel"],
        ]
    )
    functions -= functions.mean(axis=0)
    return functions * sizes / _project_out(basis, functions).std(axis=0)


def _route_signs(repetition: int, route: np.ndarray, stream: int) -> np.ndarray:
    rng = np.random.default_rng([SIMULATION_SEED, stream, repetition])
    return rng.choice([-1.0, 1.0], size=int(route.max()) + 1)[route][:, None]


def build_truth(column: Column, raw_controls: np.ndarray | None = None) -> Truth:
    """Calibrate the simulated panels on the linear first stage and the linear re-estimate.

    `raw_controls` puts the nonlinear functions on the controls in levels.
    """
    block, w, z = column.block, column.controls, column.instruments
    k2, n_ins = block.n_endog, z.shape[1]
    fitted = rb.two_step_gmm(block, rb.smoother(block, rb.ARTICLE))
    b = np.array([fitted["b"][name] for name in block.names])
    first = np.linalg.lstsq(np.hstack([z, w]), column.endog, rcond=None)[0]
    signal = z @ first[:n_ins]
    linear = np.column_stack([w @ first[n_ins:], w @ b[k2:]])
    errors = np.column_stack([column.endog - signal - w @ first[n_ins:], block.y - block.x @ b])
    nonlinear = nonlinear_functions(
        w if raw_controls is None else raw_controls,
        column.spec.exog,
        block.basis,
        linear.std(axis=0),
    )

    # The linear F of the real panel, and the factor that gives it back on average.
    z_linear = kpmod.partial_out(z, w)
    target = weak_f(column, kpmod.partial_out(column.endog, w), z_linear, CLUSTERED)
    signal_linear = kpmod.partial_out(signal, w)
    noise = []
    for draw in range(CALIBRATION_DRAWS):
        flipped = errors[:, :k2] * _route_signs(draw, column.route, stream=1)
        noise.append(kpmod.partial_out(_project_out(block.basis, flipped), w))

    def median_f(strength: float) -> float:
        return float(
            np.median(
                [weak_f(column, strength * signal_linear + v, z_linear, CLUSTERED) for v in noise]
            )
        )

    low, high = 0.0, 2.0
    if not median_f(low) < target < median_f(high):
        raise ValueError("the first-stage strength of the real panel is outside the search range")
    for _ in range(12):
        middle = (low + high) / 2
        low, high = (middle, high) if median_f(middle) < target else (low, middle)
    return Truth(b[:k2], signal, (low + high) / 2, linear, nonlinear, errors)


def simulate(
    column: Column, truth: Truth, repetition: int, *, nonlinear: bool = True
) -> tuple[np.ndarray, np.ndarray]:
    """One generated outcome and its regressors, the dummies projected out again."""
    k2 = len(truth.beta)
    errors = truth.errors * _route_signs(repetition, column.route, stream=0)
    controls = truth.linear + (truth.nonlinear if nonlinear else 0.0)
    endog = truth.strength * truth.signal + controls[:, :k2] + errors[:, :k2]
    y = endog @ truth.beta + controls[:, k2] + errors[:, k2]
    both = _project_out(column.block.basis, np.column_stack([y, endog]))
    return both[:, 0], both[:, 1:]


def _one_repetition(
    column: Column,
    truth: Truth,
    repetition: int,
    learners: tuple[str, ...],
    instruments: dict[str, np.ndarray],
    linear_instruments: np.ndarray,
) -> dict[str, Any]:
    y, endog = simulate(column, truth, repetition)
    targets = np.column_stack([y, endog])
    draw = repetition % len(SEEDS)
    folds = route_folds(column.route, SEEDS[draw])
    out: dict[str, Any] = {}
    for learner in ("linear", *learners):
        if learner == "linear":
            resid = kpmod.partial_out(targets, column.controls)
            z = linear_instruments
        else:
            resid = np.column_stack(
                [
                    out_of_fold_residual(t, column.controls, folds, learner, SEEDS[draw])
                    for t in targets.T
                ]
            )
            z = instruments[learner][draw]
        fitted = second_step(residual_block(column, resid[:, 0], resid[:, 1:], z))
        out[learner] = {
            "b": {key: list(cells["b"].values()) for key, cells in fitted.items()},
            "se": {key: list(cells["se"].values()) for key, cells in fitted.items()},
            "f": weak_f(column, resid[:, 1:], z, CLUSTERED),
        }
    return out


def _score(
    runs: list[dict[str, Any]], truth: Truth, names: Sequence[str], learner: str
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "median_weak_kp_f_route": float(np.median([run[learner]["f"] for run in runs])),
        "coefficients": {},
    }
    for j, name in enumerate(names):
        true = float(truth.beta[j])
        cell: dict[str, Any] = {"true": true}
        for c in COVARIANCES:
            b = np.array([run[learner]["b"][c.key][j] for run in runs])
            se = np.array([run[learner]["se"][c.key][j] for run in runs])
            cell[c.key] = {
                "median": float(np.median(b)),
                "sd": float(b.std(ddof=1)),
                "median_se": float(np.median(se)),
                "right_sign": float((np.sign(b) == np.sign(true)).mean()),
                "coverage": float((np.abs(b - true) <= Z95 * se).mean()),
            }
        read = cell[CLUSTERED]
        cell["passed"] = bool(
            np.sign(read["median"]) == np.sign(true)
            and read["right_sign"] >= SIGN_SHARE
            and COVERAGE_BAND[0] <= read["coverage"] <= COVERAGE_BAND[1]
        )
        out["coefficients"][name] = cell
    out["passed"] = all(cell["passed"] for cell in out["coefficients"].values())
    return out


def gate_zero(
    column: Column,
    stages: dict[str, FirstStage],
    *,
    learners: tuple[str, ...] = LEARNERS,
    raw_controls: np.ndarray | None = None,
    n_repetitions: int = N_REPETITIONS,
    n_jobs: int = -1,
) -> dict[str, Any]:
    """The procedure on panels whose coefficients are known."""
    truth = build_truth(column, raw_controls)
    instruments = {learner: stages[learner].instruments for learner in learners}
    linear_instruments = kpmod.partial_out(column.instruments, column.controls)
    runs = _parallel(
        [
            delayed(_one_repetition)(
                column, truth, repetition, learners, instruments, linear_instruments
            )
            for repetition in range(n_repetitions)
        ],
        n_jobs,
    )
    names = column.block.names[: column.block.n_endog]
    scores = {learner: _score(runs, truth, names, learner) for learner in ("linear", *learners)}
    return {
        "column": column.spec.column,
        "n_repetitions": n_repetitions,
        "functions_of": "transformed controls" if raw_controls is None else "controls in levels",
        "strength_factor": truth.strength,
        "by_learner": scores,
        "passed_by": {learner: scores[learner]["passed"] for learner in learners},
        "passed": all(scores[learner]["passed"] for learner in learners),
    }


def raw_controls_of(sample: pd.DataFrame, column: Column) -> np.ndarray:
    """The controls in levels, on the rows and in the order of the column's block."""
    spec = column.spec
    needed = [spec.regressand, *spec.endog, *spec.exog, *spec.instruments]
    data = sample.dropna(subset=needed).sort_values(["od", "ym"])
    return data[list(spec.exog)].to_numpy(np.float64)


# ------------------------------------------------------------------ the estimates
def switch_off(column: Column) -> dict[str, Any]:
    """The procedure with least squares and one fold, beside the repository's linear column."""
    parts = np.column_stack([column.block.y, column.endog, column.instruments])
    parts = np.column_stack([linear_residuals(column, t) for t in parts.T])
    k2 = column.block.n_endog
    endog, instruments = parts[:, 1 : 1 + k2], parts[:, 1 + k2 :]
    ours = second_step(residual_block(column, parts[:, 0], endog, instruments))
    out: dict[str, Any] = {}
    for c in COVARIANCES:
        theirs = rb.two_step_gmm(column.block, rb.smoother(column.block, c))
        cov = rb.moment_cov(rb.smoother(column.block, c))
        out[c.key] = {
            "weak_kp_f": {
                "procedure": weak_f(column, endog, instruments, c.key),
                "repository": rb.first_stage(column.block, cov)["weak_kp_f"],
            }
        }
        for name in column.block.names[:k2]:
            out[c.key][name] = {
                "b": {"procedure": ours[c.key]["b"][name], "repository": theirs["b"][name]},
                "se": {"procedure": ours[c.key]["se"][name], "repository": theirs["se"][name]},
            }
    return out


def estimates(
    columns: dict[int, Column],
    stages: dict[int, dict[str, FirstStage]],
    first: dict[str, Any],
    seeds: Sequence[int],
    n_jobs: int,
) -> dict[str, Any]:
    """Published, linear and flexible, for every column. Called only when both gates pass."""
    published = load_published()
    out: dict[str, Any] = {}
    for number, column in columns.items():
        names = column.block.names[: column.block.n_endog]
        linear = {}
        for c in COVARIANCES:
            fitted = rb.two_step_gmm(column.block, rb.smoother(column.block, c))
            linear[c.key] = {
                name: {
                    "b": fitted["b"][name],
                    "se": fitted["se"][name],
                    "ci95": [
                        fitted["b"][name] - Z95 * fitted["se"][name],
                        fitted["b"][name] + Z95 * fitted["se"][name],
                    ],
                }
                for name in names
            }
        printed = published["table3"]["columns"][str(number)]
        entry: dict[str, Any] = {
            "regressand": column.spec.regressand,
            "n_obs": column.block.n_obs,
            "published": {n: {"b": printed["b"][n], "se": printed["se"][n]} for n in names},
            "linear": linear,
            "weak_kp_f": first["columns"][str(number)],
        }
        for learner, stage in stages[number].items():
            y = residuals_over_seeds(column, column.block.y[:, None], learner, seeds, n_jobs)
            draws = [
                second_step(
                    residual_block(column, y[i, :, 0], stage.endog[i], stage.instruments[i])
                )
                for i in range(len(seeds))
            ]
            entry[learner] = combine(draws)
        out[str(number)] = entry
    return out


# ------------------------------------------------------------------------- output
def build(
    panel: Path | str | None = None,
    *,
    n_repetitions: int = N_REPETITIONS,
    n_jobs: int = -1,
    say: Callable[[str], None] = lambda _: None,
) -> dict[str, Any]:
    """Gate 0, gate 1 and, only when both pass, the estimates."""
    import sklearn

    path = resolve_panel(panel)
    sample = build_sample(path, filter_regressand="fsc_oddsarr")
    columns = {number: load_column(sample, number) for number in rb.HEADLINE_COLUMNS}
    baseline = columns[BASELINE]
    start = time.perf_counter()

    def clock(label: str) -> None:
        say(f"{label}: {time.perf_counter() - start:.0f} s since the start")

    learners = (LINEAR, *LEARNERS)
    stages: dict[int, dict[str, FirstStage]] = {}
    for number, column in columns.items():
        # The two columns in minutes have the same rows, regressors and instruments.
        twin = next((n for n in stages if _same_first_stage(columns[n], column)), None)
        stages[number] = (
            {name: first_stage_residuals(column, name, SEEDS, n_jobs) for name in learners}
            if twin is None
            else stages[twin]
        )
    clock("first-stage residuals")
    zero = gate_zero(baseline, stages[BASELINE], n_repetitions=n_repetitions, n_jobs=n_jobs)
    clock(f"gate 0 ({'passed' if zero['passed'] else 'not passed'})")
    levels = gate_zero(
        baseline,
        stages[BASELINE],
        learners=("trees",),
        raw_controls=raw_controls_of(sample, baseline),
        n_repetitions=n_repetitions,
        n_jobs=n_jobs,
    )
    clock("second set of panels")
    one = gate_one(columns, stages)
    clock(f"gate 1 ({'passed' if one['passed'] else 'not passed'})")
    payload: dict[str, Any] = {
        "meta": {
            "label": "Extension: none of this is in the article",
            "generated_by": "airline-delays flexible-controls",
            "panel_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "scikit_learn": sklearn.__version__,
            "n_folds": N_FOLDS,
            "seeds": list(SEEDS),
            "simulation_seed": SIMULATION_SEED,
            "settings": SETTINGS,
            "covariances": {c.key: c.label for c in COVARIANCES},
            "coverage_band": list(COVERAGE_BAND),
            "sign_share": SIGN_SHARE,
        },
        "switch_off": {str(number): switch_off(column) for number, column in columns.items()},
        "gate_0": zero,
        "gate_0_levels": levels,
        "gate_1": one,
        "both_gates_passed": zero["passed"] and one["passed"],
        "estimates": None,
    }
    if payload["both_gates_passed"]:
        payload["estimates"] = estimates(columns, stages, one, SEEDS, n_jobs)
        clock("estimates")
    return rb._rounded(payload, 8)


def write_pages(payload: dict[str, Any], target: Path, *, pages: bool) -> None:
    """``flexible_controls.md`` and, for the committed report, the tables of its two pages."""
    (target / "flexible_controls.md").write_text(write_markdown(payload), encoding="utf-8")
    if not pages:
        return
    for page, fill in ((NOTE, fill_note), (APPENDIX, fill_appendix)):
        if page.exists():
            page.write_text(fill(page.read_text(encoding="utf-8"), payload), encoding="utf-8")


def run(
    panel: Path | str | None = None, *, outdir: Path | None = None, **options: Any
) -> dict[str, Any]:
    """Write ``flexible_controls.json`` and ``.md``, and refresh the tables of the two pages."""
    payload = build(panel, **options)
    target = Path(outdir) if outdir is not None else paths.REPLICATION_REPORTS
    target.mkdir(parents=True, exist_ok=True)
    text = dump(payload)
    (target / "flexible_controls.json").write_text(text, encoding="utf-8")
    payload = json.loads(text)
    write_pages(payload, target, pages=outdir is None and panel is None)
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="airline-delays flexible-controls",
        description="Extension: the two concentration terms with the controls entered flexibly",
    )
    parser.add_argument("--panel", default=None, help="Defaults to the committed article panel")
    parser.add_argument("--outdir", default=None, help="Defaults to reports/replication/")
    parser.add_argument("--repetitions", type=int, default=N_REPETITIONS)
    parser.add_argument("--jobs", type=int, default=-1, help="Processes; -1 is every core")
    parser.add_argument(
        "--render",
        action="store_true",
        help="Rewrite the Markdown report and the tables of the note and of Appendix E "
        "from the committed JSON; nothing is estimated",
    )
    args = parser.parse_args(argv)
    if args.render:
        if args.panel or args.outdir:
            parser.error("--render reads the committed report: it takes no --panel and no --outdir")
        committed = paths.REPLICATION_REPORTS / "flexible_controls.json"
        write_pages(
            json.loads(committed.read_text(encoding="utf-8")),
            paths.REPLICATION_REPORTS,
            pages=True,
        )
        return 0
    if args.repetitions != N_REPETITIONS and args.outdir is None:
        parser.error("another number of repetitions is not the committed report: pass --outdir")
    payload = run(
        args.panel,
        outdir=Path(args.outdir) if args.outdir else None,
        n_repetitions=args.repetitions,
        n_jobs=args.jobs,
        say=lambda line: print(line, flush=True),
    )
    print(f"gate 0 passed: {payload['gate_0']['passed']}")
    print(f"gate 1 passed: {payload['gate_1']['passed']}")
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI entry point
    raise SystemExit(main())
