"""The article's 2SGMM estimates under inference choices the article did not make.

**Extension.** Bendinelli, Bettini and Oliveira (2016) test for
heteroskedasticity and autocorrelation and then choose Newey-West errors with a
Bartlett kernel and a bandwidth of ``T^(1/3)`` (section 3.4 and its note 18).
:mod:`airline_delays.estimation.estimators` reproduces that choice. This module
asks what the article did not ask: the same coefficients under other bandwidths,
clustered by route, by city pair, by route and month, and with Driscoll-Kraay
errors; without one control, without the 2006-2007 months, and without each of
the routes that identify the potential-competition dummy. The columns come from
the ``SPECS`` of the table modules; no specification is written here.

The dummies are partialled out, and no estimate changes
------------------------------------------------------
With 190 routes and about 400 moments, the covariance of the full moment vector
clustered by route is singular and the efficient weight does not exist. The
route, month and seasonality dummies ``D`` are therefore projected out of every
other variable first. This is exact, not an approximation. The full moments are
``(Z'u, D'u)`` and the dummy coefficients enter them through ``(Z'D, D'D)``.
Because ``D'D`` is invertible, minimising the quadratic form over the dummy
coefficients leaves the quadratic form in
``Z'u - Z'D (D'D)^-1 D'u = (M_D Z)'u`` weighted by the inverse of the covariance
of ``(M_D z_i) u_i``. The first step is 2SLS, where the same result is the
Frisch-Waugh-Lovell theorem, so the residuals that build the weight are the same
too. The coefficients and Hansen's J are those of the full problem.

One detail matters for the standard errors. In the second step the efficient
weight does not set ``D'u`` to zero: it trades it against the overidentified
moments. With ``Q`` an orthonormal basis of ``D``, the minimising value is
``Q'u = S_QZ S_ZZ^-1 Z'u``, so the residual that enters the final covariance is
``M_D(y - X b) + Q S_QZ S_ZZ^-1 Z'u``. :func:`two_step_gmm` adds that term. With
it the Newey-West column equals ``results.json``, which comes from the full
problem in ``linearmodels``; without it the errors differ in the third
significant digit. ``tests/test_estimation_robustness.py`` asserts the equality.

Finite-sample factors
---------------------
Every variance of a coefficient carries ``N / (N - K)``, with ``K`` counting the
dummies, as the article's column does. A cluster sum carries
``G / (G - 1) * (N - 1) / N`` as in ``linearmodels``; the two-way estimator
applies each dimension's own factor. ``K`` counts the route dummies even when the
clusters are routes, which is the conservative convention. Stars use the
article's levels and the normal quantiles; ``p_t`` gives the p-value against a t
with ``G - 1`` degrees of freedom where the covariance has a natural ``G``.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, Literal

import numpy as np
import pandas as pd
from scipy import optimize as _optimize
from scipy import stats as _stats

from airline_delays import paths
from airline_delays.estimation import kp as kpmod
from airline_delays.estimation import table3, table4, table7
from airline_delays.estimation.compare import VERDICT_STARS, stars_of
from airline_delays.estimation.loader import load_panel, resolve_panel
from airline_delays.estimation.published import load as load_published
from airline_delays.estimation.report import dump
from airline_delays.estimation.robustness_report import fill_page, write_markdown
from airline_delays.estimation.sample import build_sample, design
from airline_delays.estimation.specification import (
    ALL_INSTRUMENTS,
    HAC_BANDWIDTH,
    ColumnSpec,
)

#: The market-structure regressors, the ones the article's hypotheses are about.
FOCUS: tuple[str, ...] = ("rthhi", "maxcthhi", "lcc", "maxalccfu")
HHI: tuple[str, ...] = ("rthhi", "maxcthhi")
#: The columns of Table 3 with the low-cost dummies: ODDS, MINS, MINS > 15.
HEADLINE_COLUMNS: tuple[int, ...] = (2, 4, 6)
POTENTIAL = "maxalccfu"
#: The study page whose tables this command writes between its markers.
PAGE = paths.REPO_ROOT / "docs" / "study" / "appendix-e-other-inference-choices.md"

MomentCov = Callable[[np.ndarray], np.ndarray]


# ------------------------------------------------------------------ covariances
@dataclass(frozen=True)
class Covariance:
    """One estimator of the long-run covariance of the moments."""

    key: str
    label: str
    kind: Literal["row_hac", "route_hac", "cluster", "driscoll_kraay"]
    bandwidth: int = HAC_BANDWIDTH
    clusters: tuple[str, ...] = ()


ARTICLE = Covariance("hac_4", "Newey-West, 4 lags (the article's choice)", "row_hac")
COVARIANCES: tuple[Covariance, ...] = (
    ARTICLE,
    Covariance("hac_4_within_route", "Newey-West, 4 lags within the route", "route_hac"),
    Covariance("hac_13_within_route", "Newey-West, 13 lags within the route", "route_hac", 13),
    Covariance("route", "Clustered by route", "cluster", clusters=("route",)),
    Covariance("city_pair", "Clustered by undirected city pair", "cluster", clusters=("pair",)),
    Covariance(
        "route_and_month", "Clustered by route and month", "cluster", clusters=("route", "month")
    ),
    Covariance("driscoll_kraay", "Driscoll-Kraay, 4 lags", "driscoll_kraay"),
)
#: 0 is heteroskedasticity only; 13 is the order at which the article's own test
#: finds autocorrelation; 24 is two years.
BANDWIDTHS: tuple[int, ...] = (0, 2, 4, 8, 13, 24)


#: Every estimator here is ``S = G' K(G) / N`` with ``K`` linear: for row ``i``,
#: ``K`` returns the weighted sum of the rows that ``i`` is allowed to be
#: correlated with. Writing ``K`` once gives the covariance and its cross blocks.
Smoother = Callable[[np.ndarray], np.ndarray]


def row_hac_smoother(bandwidth: int) -> Smoother:
    """Newey and West (1987) with the lag in row order, as ``linearmodels`` counts it."""

    def smooth(g: np.ndarray) -> np.ndarray:
        out = g.copy()
        for lag, weight in enumerate(kpmod.bartlett_weights(bandwidth), start=1):
            out[lag:] += weight * g[:-lag]
            out[:-lag] += weight * g[lag:]
        return out

    return smooth


def route_hac_smoother(route: np.ndarray, period: np.ndarray, bandwidth: int) -> Smoother:
    """Newey and West (1987) with the lag in months between two rows of the same route."""
    position = -np.ones((int(route.max()) + 1, int(period.max()) + 1), dtype=np.int64)
    position[route, period] = np.arange(len(route))
    pairs = []
    for lag in range(1, bandwidth + 1):
        later, earlier = position[:, lag:], position[:, :-lag]
        both = (later >= 0) & (earlier >= 0)
        pairs.append((later[both], earlier[both]))

    def smooth(g: np.ndarray) -> np.ndarray:
        out = g.copy()
        weights = kpmod.bartlett_weights(bandwidth)
        for weight, (later, earlier) in zip(weights, pairs, strict=True):
            out[later] += weight * g[earlier]
            out[earlier] += weight * g[later]
        return out

    return smooth


def _group_sums(g: np.ndarray, codes: np.ndarray, n_groups: int) -> np.ndarray:
    sums = np.zeros((n_groups, g.shape[1]))
    np.add.at(sums, codes, g)
    return sums


def cluster_smoother(clusters: np.ndarray) -> Smoother:
    """``S = (G/(G-1)) ((N-1)/N) (1/N) sum_g h_g h_g'`` with ``h_g`` the cluster sums."""
    codes = pd.factorize(clusters)[0]
    n, n_groups = len(codes), int(codes.max()) + 1
    if n_groups < 2:
        raise ValueError("a clustered covariance needs at least two clusters")
    factor = (n_groups / (n_groups - 1)) * ((n - 1) / n)
    return lambda g: factor * _group_sums(g, codes, n_groups)[codes]


def two_way_smoother(first: np.ndarray, second: np.ndarray) -> Smoother:
    """Cameron, Gelbach and Miller (2011): the two one-way sums less that of the cells.

    Each of the three terms keeps its own finite-sample factor. The difference is
    not guaranteed to be positive semidefinite; :func:`_inverse` refuses it when
    it is not.
    """
    cells = pd.factorize(pd.MultiIndex.from_arrays([first, second]))[0]
    one, two, both = (cluster_smoother(codes) for codes in (first, second, cells))
    return lambda g: one(g) + two(g) - both(g)


def driscoll_kraay_smoother(period: np.ndarray, bandwidth: int) -> Smoother:
    """Driscoll and Kraay (1998): a Bartlett HAC of the monthly cross-section sums.

    The sums sit on the calendar grid from the first month to the last, so a
    month without observations is a zero and the lags stay in months.
    """
    index = period - period.min()
    n_periods = int(index.max()) + 1
    along_time = row_hac_smoother(bandwidth)
    return lambda g: along_time(_group_sums(g, index, n_periods))[index]


def moment_cov(smooth: Smoother) -> MomentCov:
    """``S = G' K(G) / N``, symmetrised against rounding."""

    def cov(g: np.ndarray) -> np.ndarray:
        s = g.T @ smooth(g) / len(g)
        return (s + s.T) / 2

    return cov


# ------------------------------------------------------------------- estimation
@dataclass(frozen=True)
class Block:
    """One column's variables with the dummies projected out, and the group codes."""

    y: np.ndarray
    x: np.ndarray
    z: np.ndarray
    basis: np.ndarray
    names: tuple[str, ...]
    n_endog: int
    n_params: int
    #: Rows where the potential-competition dummy is zero: what identifies it.
    zero_rows: int
    groups: dict[str, np.ndarray]

    @property
    def n_obs(self) -> int:
        return len(self.y)

    @property
    def n_included(self) -> int:
        """The included exogenous variables, dummies counted."""
        return self.n_params - self.n_endog


def city_pair(od: str) -> str:
    """The undirected pair of a directional route: ``SBEG-SBBV`` and ``SBBV-SBEG`` are one."""
    return "-".join(sorted(od.split("-")))


def partial_block(sample: pd.DataFrame, spec: ColumnSpec) -> Block:
    """The rows ``estimators.fit`` uses, with the same dummies projected out.

    A least-squares column has no excluded instrument: its regressors are their
    own instruments, so ``z`` is ``x``.
    """
    names = [*spec.endog, *spec.exog]
    needed = [spec.regressand, *names, *spec.instruments]
    data = sample.dropna(subset=needed).sort_values(["od", "ym"]).reset_index(drop=True)
    data["_route_index"] = pd.factorize(data["od"])[0]
    dummies, _, _ = design(data, [], with_seasonality=True)
    basis = np.linalg.qr(dummies)[0]
    raw = data[needed].to_numpy(np.float64)
    values = raw
    for _ in range(2):  # the second pass removes the rounding error of the first
        values = values - basis @ (basis.T @ values)
    if np.linalg.matrix_rank(values / np.linalg.norm(raw, axis=0), tol=1e-7) < len(needed):
        raise ValueError("a variable is a combination of the dummies and the others")
    k2, k = len(spec.endog), len(names)
    x = values[:, 1 : 1 + k]
    return Block(
        y=values[:, 0],
        x=x,
        z=np.hstack([x[:, k2:], values[:, 1 + k :]]) if spec.is_iv else x,
        basis=basis,
        names=tuple(names),
        n_endog=k2,
        n_params=dummies.shape[1] + k,
        zero_rows=int((data[POTENTIAL] == 0).sum()),
        groups={
            "route": data["_route_index"].to_numpy(),
            "pair": pd.factorize(data["od"].map(city_pair))[0],
            "month": data["_time_index"].to_numpy(),
        },
    )


def smoother(block: Block, covariance: Covariance) -> Smoother:
    """The estimator `covariance` names, on the rows of `block`."""
    groups = block.groups
    if covariance.kind == "row_hac":
        return row_hac_smoother(covariance.bandwidth)
    if covariance.kind == "route_hac":
        return route_hac_smoother(groups["route"], groups["month"], covariance.bandwidth)
    if covariance.kind == "driscoll_kraay":
        return driscoll_kraay_smoother(groups["month"], covariance.bandwidth)
    if len(covariance.clusters) == 1:
        return cluster_smoother(groups[covariance.clusters[0]])
    first, second = (groups[name] for name in covariance.clusters)
    return two_way_smoother(first, second)


def _inverse(matrix: np.ndarray) -> np.ndarray:
    """Inverse of a moment covariance, refusing one that is not positive definite."""
    scale = np.sqrt(np.clip(np.diag(matrix), 1e-300, None))
    if np.linalg.eigvalsh(matrix / np.outer(scale, scale)).min() <= 1e-10:
        raise np.linalg.LinAlgError("the moment covariance is not positive definite")
    return np.linalg.inv(matrix)


def two_step_gmm(block: Block, weight: Smoother, errors: Smoother | None = None) -> dict[str, Any]:
    """Two-step GMM with the weight from one covariance and the errors from another.

    With `errors` left out both come from `weight`, as in the article. Passing a
    different `errors` keeps the coefficients still and changes only the standard
    errors, through the sandwich ``(A'WA)^-1 A'W S W A (A'WA)^-1``.
    """
    y, x, z, n = block.y, block.x, block.z, block.n_obs
    a, b = z.T @ x / n, z.T @ y / n

    def solve(w: np.ndarray) -> np.ndarray:
        return np.linalg.solve(a.T @ w @ a, a.T @ w @ b)

    first = y - x @ solve(np.linalg.inv(z.T @ z / n))
    moments = z * first[:, None]
    w = _inverse(moment_cov(weight)(moments))
    beta = solve(w)
    partialled = y - x @ beta
    mean = z.T @ partialled / n
    # What the efficient weight leaves in the dummies: Q S_QZ S_ZZ^-1 Z'u.
    traded = weight((moments @ (w @ mean))[:, None])[:, 0]
    residuals = partialled + block.basis @ (block.basis.T @ (first * traded))
    s = moment_cov(errors or weight)(z * residuals[:, None])
    bread = np.linalg.solve(a.T @ w @ a, a.T @ w)
    variance = bread @ s @ bread.T / (n - block.n_params)
    j_df = z.shape[1] - x.shape[1]
    j_stat = float(n * mean @ w @ mean)
    return {
        "b": dict(zip(block.names, beta.tolist(), strict=True)),
        "se": dict(zip(block.names, np.sqrt(np.diag(variance)).tolist(), strict=True)),
        "j_stat": j_stat,
        "j_p": float(_stats.chi2.sf(j_stat, j_df)) if j_df else float("nan"),
        # d b / d (Z'y / N) with the weight held: what a direct effect of Z is multiplied by.
        "bread": bread,
        "weight": w,
    }


def _stage_blocks(block: Block) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """``y``, the endogenous regressors and the excluded instruments, the controls partialled."""
    k2, k1 = block.n_endog, block.x.shape[1] - block.n_endog
    controls = block.z[:, :k1]
    stacked = np.column_stack([block.y, block.x[:, :k2], block.z[:, k1:]])
    stacked = kpmod.partial_out(stacked, controls)
    return stacked[:, 0], stacked[:, 1 : 1 + k2], stacked[:, 1 + k2 :]


def anderson_rubin_parts(
    y: np.ndarray, endog: np.ndarray, instruments: np.ndarray, cov: MomentCov
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """What every Anderson-Rubin statistic is a function of, whatever the null.

    The scale of each endogenous regressor, the covariance of the stacked
    reduced-form moments and the means ``Z'(y, Y/scale) / N``.
    """
    # Column scales make the half circle well spread whatever the units are.
    scale = endog.std(axis=0) / y.std()
    system = np.column_stack([y, endog / scale])
    residuals = system - instruments @ np.linalg.lstsq(instruments, system, rcond=None)[0]
    moments = np.hstack([instruments * residuals[:, [j]] for j in range(system.shape[1])])
    return scale, cov(moments), instruments.T @ system / len(y)


def anderson_rubin(
    y: np.ndarray,
    endog: np.ndarray,
    instruments: np.ndarray,
    cov: MomentCov,
    *,
    null: Sequence[float] | None = None,
) -> dict[str, Any]:
    """The Anderson and Rubin (1949) test of the endogenous coefficients, joint and one by one.

    The three blocks arrive with every included regressor partialled out. If the
    coefficients are ``b0`` and the instruments are excluded, ``y - Y b0`` does
    not depend on the instruments. The statistic is the Wald test of that, in the
    reduced form of Chernozhukov and Hansen (2008), with the covariance `cov`::

        d(b0)  = Z'(y - Y b0) / N
        AR(b0) = N d' S(b0)^-1 d ,   S(b0) = cov of z_i e_i(b0)

    with ``e(b0)`` the residual of ``y - Y b0`` on ``Z``. Under the null it is
    chi-squared with ``L`` degrees of freedom however weak the instruments are,
    because the first stage is never inverted. A rejection can also come from an
    instrument that does not belong in the exclusion restriction.

    *Joint*: ``b0`` is `null`, zero by default. *One at a time*: the other
    coefficient is unknown, so the statistic is minimised over it and compared
    with the same chi-squared on ``L`` degrees of freedom. That is the projection
    method (Dufour and Taamouti, 2005): it never rejects too often in large
    samples, and it is conservative. The minimum is taken over directions
    ``(1, -b)`` on a half circle, which covers the whole line and its limit at
    infinity; a grid locates it and a bounded search refines it.
    """
    n, n_ins = instruments.shape
    k2 = endog.shape[1]
    target = np.zeros(k2) if null is None else np.asarray(null, dtype=float)
    scale, omega, means = anderson_rubin_parts(y, endog, instruments, cov)
    target = target * scale

    def statistic(direction: np.ndarray) -> float:
        d = means @ direction
        mix = np.kron(direction, np.eye(n_ins))
        return float(n * d @ np.linalg.solve(mix @ omega @ mix.T, d))

    joint = statistic(np.concatenate([[1.0], -target]))
    out: dict[str, Any] = {
        "df": n_ins,
        "joint": {"stat": joint, "p": float(_stats.chi2.sf(joint, n_ins))},
    }
    if k2 == 1:
        return out
    if k2 != 2:
        raise ValueError("the one-at-a-time test is written for two endogenous regressors")
    out["one_at_a_time"] = []
    for tested in range(2):
        other = 1 - tested

        def profile(angle: float, tested: int = tested, other: int = other) -> float:
            direction = np.empty(3)
            direction[0] = np.cos(angle)
            direction[1 + tested] = -target[tested] * np.cos(angle)
            direction[1 + other] = -np.sin(angle)
            return statistic(direction)

        grid = np.linspace(-np.pi / 2, np.pi / 2, 721)
        values = np.array([profile(angle) for angle in grid])
        best = int(values.argmin())
        step = grid[1] - grid[0]
        refined = _optimize.minimize_scalar(
            profile,
            bounds=(grid[best] - step, grid[best] + step),
            method="bounded",
            options={"xatol": 1e-10},
        )
        least = min(float(refined.fun), float(values[best]))
        out["one_at_a_time"].append({"stat": least, "p": float(_stats.chi2.sf(least, n_ins))})
    return out


def first_stage(block: Block, cov: MomentCov) -> dict[str, Any]:
    """The article's two Kleibergen-Paap statistics and the Anderson-Rubin tests under `cov`."""
    y, endog, instruments = _stage_blocks(block)
    rk = kpmod.rk_statistics(endog, instruments, moment_cov=cov, n_included=block.n_included)
    ar = anderson_rubin(y, endog, instruments, cov)
    names = block.names[: block.n_endog]
    single = ar.get("one_at_a_time", [ar["joint"]])
    return {
        "kp_lm": rk.lm,
        "kp_p": rk.lm_pvalue,
        "weak_kp_f": rk.wald_f,
        "anderson_rubin": {
            "df": ar["df"],
            "joint": ar["joint"],
            **dict(zip(names, single, strict=True)),
        },
    }


def _degrees(block: Block, covariance: Covariance) -> int | None:
    if covariance.kind == "cluster":
        return min(len(np.unique(block.groups[name])) for name in covariance.clusters) - 1
    if covariance.kind == "driscoll_kraay":
        return len(np.unique(block.groups["month"])) - 1
    return None


def _cells(fitted: dict[str, Any], df: int | None = None) -> dict[str, dict[str, Any]]:
    """Coefficient, error, ratio and stars of the market-structure regressors."""
    out = {}
    for name in FOCUS:
        if name not in fitted["b"]:
            continue
        b, se = fitted["b"][name], fitted["se"][name]
        cell: dict[str, Any] = {
            "b": b,
            "se": se,
            "ratio": b / se,
            "p": float(2 * _stats.norm.sf(abs(b / se))),
            "stars": stars_of(b, se),
        }
        if df is not None:
            cell["p_t"] = float(2 * _stats.t.sf(abs(b / se), df))
        out[name] = cell
    return out


def estimate_under(
    block: Block, covariance: Covariance, *, with_article_weight: bool = False
) -> dict[str, Any]:
    """One column under one covariance: its own efficient weight, and the first stage.

    `with_article_weight` adds the article's coefficients, those of the
    Newey-West weight, with the errors of `covariance`.
    """
    smooth = smoother(block, covariance)
    df = _degrees(block, covariance)
    fitted = two_step_gmm(block, smooth)
    out: dict[str, Any] = {
        "coefficients": _cells(fitted, df),
        "j_stat": fitted["j_stat"],
        "j_p": fitted["j_p"],
        **first_stage(block, moment_cov(smooth)),
    }
    if df is not None:
        out["df_t"] = df
    if with_article_weight:
        held = two_step_gmm(block, smoother(block, ARTICLE), smooth)
        out["article_coefficients"] = _cells(held, df)
    return out


# ------------------------------------------------------------------ the questions
def _spec(module: Any, column: int) -> ColumnSpec:
    return next(spec for spec in module.SPECS if spec.column == column)


def _published_cells(published: dict[str, Any], table: str, column: int) -> dict[str, Any]:
    printed = published[table]["columns"][str(column)]
    return {
        name: {
            "b": printed["b"][name],
            "se": printed["se"][name],
            "stars": len(printed.get("stars", {}).get(name) or ""),
        }
        for name in FOCUS
        if printed["b"].get(name) is not None
    }


def _sizes(block: Block) -> dict[str, int]:
    return {
        "n_obs": block.n_obs,
        "n_params": block.n_params,
        "zero_rows": block.zero_rows,
        "n_routes": len(np.unique(block.groups["route"])),
        "n_city_pairs": len(np.unique(block.groups["pair"])),
        "n_months": len(np.unique(block.groups["month"])),
    }


def inference(samples: dict[str, pd.DataFrame], published: dict[str, Any]) -> dict[str, Any]:
    """Every 2SGMM column of Tables 3, 4 and 7 under every covariance.

    Column 1 of Table 4 is column 2 of Table 3 printed again, and is left out so
    that no estimate is counted twice.
    """
    out: dict[str, Any] = {}
    for name, module in (("table3", table3), ("table4", table4), ("table7", table7)):
        out[name] = {}
        for spec in module.SPECS:
            if not spec.is_iv or (name == "table4" and spec.column == 1):
                continue
            block = partial_block(samples[name], spec)
            out[name][str(spec.column)] = {
                "regressand": spec.regressand,
                **_sizes(block),
                "published": _published_cells(published, name, spec.column),
                "by_covariance": {
                    covariance.key: estimate_under(block, covariance, with_article_weight=True)
                    for covariance in COVARIANCES
                },
            }
    return out


def level_tally(estimates: dict[str, Any]) -> dict[str, Any]:
    """Per covariance and HHI term: the columns with the article's sign and at each level.

    The article expects a positive sign on ``rthhi`` and a negative one on
    ``maxcthhi``. The columns share one panel, so the counts are not independent
    pieces of evidence.
    """
    expected = {"rthhi": 1, "maxcthhi": -1}
    out: dict[str, Any] = {}
    for covariance in COVARIANCES:
        out[covariance.key] = {}
        for name in HHI:
            cells = [
                column["by_covariance"][covariance.key]["coefficients"][name]
                for table in estimates.values()
                for column in table.values()
                if name in column["by_covariance"][covariance.key]["coefficients"]
            ]
            out[covariance.key][name] = {
                "n_columns": len(cells),
                "article_sign": sum(int(np.sign(cell["b"]) == expected[name]) for cell in cells),
                "at_5pct": sum(cell["stars"] >= VERDICT_STARS for cell in cells),
                "at_10pct": sum(cell["stars"] >= 1 for cell in cells),
            }
    return out


def bandwidth_grid(sample: pd.DataFrame) -> dict[str, Any]:
    """The headline columns over :data:`BANDWIDTHS`, with both ways of counting lags."""
    out: dict[str, Any] = {}
    for column in HEADLINE_COLUMNS:
        block = partial_block(sample, _spec(table3, column))
        out[str(column)] = {
            kind: {
                str(bandwidth): estimate_under(block, Covariance(kind, kind, kind, bandwidth))
                for bandwidth in BANDWIDTHS
            }
            for kind in ("row_hac", "route_hac")
        }
    return out


def _zero_rows(frame: pd.DataFrame) -> dict[str, Any]:
    zeros = frame[frame[POTENTIAL] == 0]
    varies = frame.groupby("od")[POTENTIAL].nunique() > 1
    return {
        "rows": len(frame),
        "zeros": len(zeros),
        "mean": float(frame[POTENTIAL].mean()),
        "sd": float(frame[POTENTIAL].std()),
        "routes": int(frame["od"].nunique()),
        "routes_with_zeros": int(zeros["od"].nunique()),
        "routes_where_it_varies": int(varies.sum()),
        "ym_range": [int(zeros["ym"].min()), int(zeros["ym"].max())],
        "by_route": {str(k): int(v) for k, v in zeros.groupby("od").size().items()},
        "by_year": {str(k): int(v) for k, v in zeros.groupby(zeros["ym"] // 100).size().items()},
    }


def two_directions(sample: pd.DataFrame) -> dict[str, Any]:
    """How alike the two directions of a city pair are in the same month.

    This is why the undirected pair is a cluster of its own: where the
    instruments are the same in both directions, the rows of the two are not
    separate evidence on the first stage.
    """
    frame = sample.assign(pair=sample["od"].map(city_pair)).sort_values(["pair", "ym", "od"])
    both = frame[frame.groupby(["pair", "ym"])["od"].transform("size") == 2]
    there, back = both.iloc[0::2], both.iloc[1::2]
    names = (*HHI, *ALL_INSTRUMENTS, "fsc_oddsarr", "fsc_minsarr")
    out: dict[str, Any] = {"pair_months": len(there), "rows": len(both), "variables": {}}
    for name in names:
        a, b = there[name].to_numpy(float), back[name].to_numpy(float)
        seen = np.isfinite(a) & np.isfinite(b)
        out["variables"][name] = {
            "correlation": float(np.corrcoef(a[seen], b[seen])[0, 1]),
            "share_equal": float(np.isclose(a[seen], b[seen], rtol=1e-6, atol=1e-9).mean()),
        }
    return out


#: The leave-one-out reports these two: the article's choice, and clustering by route.
LEAVE_ONE_OUT = tuple(c for c in COVARIANCES if c.key in ("hac_4", "route"))


def _refit(
    sample: pd.DataFrame, spec: ColumnSpec, covariances: Sequence[Covariance] = COVARIANCES
) -> dict[str, Any]:
    block = partial_block(sample, spec)
    return {
        **_sizes(block),
        "by_covariance": {
            covariance.key: estimate_under(block, covariance) for covariance in covariances
        },
    }


def potential_competition(panel: pd.DataFrame, sample: pd.DataFrame) -> dict[str, Any]:
    """Where ``maxalccfu`` is zero, and the estimates without each of those routes."""
    counts = {"panel": _zero_rows(panel), "tables_3_to_6": _zero_rows(sample)}
    columns: dict[str, Any] = {}
    for column in HEADLINE_COLUMNS:
        spec = _spec(table3, column)
        used = sample.dropna(subset=[spec.regressand, *spec.exog, *spec.endog, *spec.instruments])
        counts[f"table3_column_{column}"] = _zero_rows(used)
        routes = sorted(used.loc[used[POTENTIAL] == 0, "od"].unique())
        pairs = sorted({city_pair(route) for route in routes})
        without = replace(spec, exog=tuple(name for name in spec.exog if name != POTENTIAL))
        columns[str(column)] = {
            "without_route": {
                route: _refit(sample[sample["od"] != route], spec, LEAVE_ONE_OUT)
                for route in routes
            },
            "without_city_pair": {
                pair: _refit(sample[sample["od"].map(city_pair) != pair], spec, LEAVE_ONE_OUT)
                for pair in pairs
            },
            # Without its zeros the dummy is a constant: it leaves the equation.
            "without_the_zero_rows": _refit(sample[sample[POTENTIAL] != 0], without, LEAVE_ONE_OUT),
        }
    return {"counts": counts, "leave_one_out": columns}


def crisis_months(path: Path | None = None) -> tuple[int, int]:
    """First and last month of the 2006-2007 crisis, read from ``data/external/events.csv``."""
    with (path or paths.EXTERNAL / "events.csv").open(encoding="utf-8") as handle:
        rows = [row for row in csv.DictReader(handle) if "periodo regulatorio" in row["event"]]
    months = sorted(int(row["date"][:7].replace("-", "")) for row in rows)
    if len(months) != 2:
        raise ValueError(f"expected the start and the end of the crisis, found {len(months)} rows")
    return months[0], months[1]


def checks(sample: pd.DataFrame) -> dict[str, Any]:
    """The headline columns without ``maxprdel`` and without the crisis months.

    The crisis months leave the estimation sample after the article's filters;
    the cut of routes with five or fewer months is not applied a second time.
    """
    first, last = crisis_months()
    calm = sample[~sample["ym"].between(first, last)]
    out: dict[str, Any] = {
        "crisis_months": [first, last],
        "crisis_rows_dropped": len(sample) - len(calm),
        "without_maxprdel": {},
        "without_the_crisis": {},
    }
    for column in HEADLINE_COLUMNS:
        spec = _spec(table3, column)
        bare = replace(spec, exog=tuple(name for name in spec.exog if name != "maxprdel"))
        out["without_maxprdel"][str(column)] = _refit(sample, bare)
        out["without_the_crisis"][str(column)] = _refit(calm, spec)
    return out


def nested_ruler(n_published: int, n_replicated: int) -> float:
    """The standard deviation of the replication gap, in published standard errors, if nested.

    Suppose the published sample is a random subset of ``n`` of the ``N``
    re-estimated rows, drawn without regard to the data. Both estimators average
    the same influence function, ``b_n = beta + mean_n(psi)`` and
    ``b_N = beta + mean_N(psi)``. Averaged over the draws the subset mean equals
    the full mean, so ``E[b_n | full sample] = b_N``,
    ``Cov(b_n, b_N) = Var(b_N)`` and::

        Var(b_n - b_N) = Var(b_n) - Var(b_N)

    Write ``g`` for the variance of ``psi`` and ``c`` for the average covariance
    between two different rows. Then ``Var(b_m) = c + (g - c)/m`` for both sizes and::

        Var(b_n - b_N) = (g - c) (1/n - 1/N)

    The published squared error estimates ``Var(b_n) = c + (g - c)/n``, so::

        sd(b_n - b_N) / se(b_n) = sqrt(1 - n/N) * sqrt((g - c) / (g - c + n c))

    The second factor is 1 when the rows are uncorrelated and below 1 when they
    are positively correlated on average. ``sqrt(1 - n/N)`` is therefore exact
    in the first case and an upper bound in the second, the case the article's
    autocorrelation test points to. It is a standard deviation, not a mean
    absolute deviation. The result is first order: it takes ``n`` large and the
    estimator, its weight included, asymptotically linear.
    """
    if not 0 < n_published <= n_replicated:
        raise ValueError("the published sample must be the smaller of the two")
    return float(np.sqrt(1 - n_published / n_replicated))


def nested_samples(results: dict[str, Any]) -> dict[str, Any]:
    """Every gap of the replication scoreboard against :func:`nested_ruler`.

    The expected share is the normal one. The cells share a sample and some
    estimates are printed twice, so the share has no simple sampling error.
    """
    out: dict[str, Any] = {}
    gaps: list[float] = []
    rulers: list[float] = []
    for table in ("table3", "table4", "table5", "table6", "table7"):
        table_gaps, table_rulers = [], []
        for column in results[table]["comparison"].values():
            size = column["stats"]["n_obs"]
            ruler = nested_ruler(size["published"], size["replicated"])
            for entry in column["coefficients"].values():
                if "difference_in_se" in entry:
                    table_gaps.append(entry["difference_in_se"])
                    table_rulers.append(ruler)
        out[table] = _ruler_score(table_gaps, table_rulers)
        gaps += table_gaps
        rulers += table_rulers
    return {"all": _ruler_score(gaps, rulers), "by_table": out}


def _ruler_score(gaps: Sequence[float], rulers: Sequence[float]) -> dict[str, Any]:
    gap, ruler = np.asarray(gaps), np.asarray(rulers)
    beyond = int((gap > 2 * ruler).sum())
    return {
        "n_coefficients": len(gap),
        "ruler_min": float(ruler.min()),
        "ruler_max": float(ruler.max()),
        "median_gap": float(np.median(gap)),
        "median_gap_expected": float(_stats.norm.ppf(0.75) * np.median(ruler)),
        "beyond_twice": beyond,
        "beyond_twice_share": beyond / len(gap),
        "beyond_twice_share_expected": float(2 * _stats.norm.sf(2)),
    }


# ----------------------------------------------------------------------- output
def _rounded(node: Any, digits: int = 10) -> Any:
    """Ten significant digits: the last bits depend on the linear-algebra library."""
    if isinstance(node, dict):
        return {key: _rounded(value, digits) for key, value in node.items()}
    if isinstance(node, list | tuple):
        return [_rounded(value, digits) for value in node]
    if isinstance(node, np.integer):
        return int(node)
    if isinstance(node, float | np.floating):
        return float(f"{float(node):.{digits}g}")
    return node


def build(panel: Path | str | None = None, *, results: dict[str, Any]) -> dict[str, Any]:
    """The whole block, as a dictionary; `results` is the committed ``results.json``."""
    path = resolve_panel(panel)
    arrivals = build_sample(path, filter_regressand="fsc_oddsarr")
    departures = build_sample(path, filter_regressand=table7.FILTER_REGRESSAND)
    estimates = inference(
        {"table3": arrivals, "table4": arrivals, "table7": departures}, load_published()
    )
    meta = {
        "label": "Extension: none of this is in the article",
        "generated_by": "airline-delays robustness",
        "panel_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "focus": list(FOCUS),
        "headline_columns": [f"table3.{column}" for column in HEADLINE_COLUMNS],
        "covariances": {
            covariance.key: {
                "label": covariance.label,
                "kind": covariance.kind,
                "bandwidth": None if covariance.clusters else covariance.bandwidth,
            }
            for covariance in COVARIANCES
        },
        "bandwidths": list(BANDWIDTHS),
    }
    return _rounded(
        {
            "meta": meta,
            "inference": estimates,
            "level_tally": level_tally(estimates),
            "two_directions": two_directions(arrivals),
            "bandwidth_grid": bandwidth_grid(arrivals),
            "potential_competition": potential_competition(load_panel(path), arrivals),
            "checks": checks(arrivals),
            "nested_samples": nested_samples(results),
        }
    )


def run(panel: Path | str | None = None, *, outdir: Path | None = None) -> dict[str, Any]:
    """Write ``robustness.json`` and ``robustness.md``, and refresh the tables of the study page.

    The page is touched only when the output goes to its committed place.
    """
    results = json.loads((paths.REPLICATION_REPORTS / "results.json").read_text(encoding="utf-8"))
    payload = build(panel, results=results)
    target = Path(outdir) if outdir is not None else paths.REPLICATION_REPORTS
    target.mkdir(parents=True, exist_ok=True)
    (target / "robustness.json").write_text(dump(payload), encoding="utf-8")
    (target / "robustness.md").write_text(write_markdown(payload), encoding="utf-8")
    if outdir is None and panel is None and PAGE.exists():
        PAGE.write_text(fill_page(PAGE.read_text(encoding="utf-8"), payload), encoding="utf-8")
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="airline-delays robustness",
        description="Extension: the article's 2SGMM columns under other inference choices",
    )
    parser.add_argument("--panel", default=None, help="Defaults to the committed article panel")
    parser.add_argument("--outdir", default=None, help="Defaults to reports/replication/")
    args = parser.parse_args(argv)
    payload = run(args.panel, outdir=Path(args.outdir) if args.outdir else None)
    column = payload["inference"]["table3"]["2"]["by_covariance"]
    for key, block in column.items():
        cells = block["coefficients"]
        print(
            f"{key}: "
            + ", ".join(f"{name} {cells[name]['b']:.3f} [{cells[name]['se']:.3f}]" for name in HHI)
            + f", weak KP F {block['weak_kp_f']:.1f}"
        )
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI entry point
    raise SystemExit(main())
