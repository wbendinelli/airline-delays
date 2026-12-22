"""[Extension] The two concentration coefficients under every combination of the analyst's choices.

Simonsohn, Simmons and Nelson (2020) propose to list the specifications a
reasonable analyst could defend, estimate all of them and show them together.
The article made one choice at each point and explained it; its Tables 3, 5 and 6
already change one of them, the estimator. This module crosses the choices the
repository implements. It is descriptive and it is not in the article.

The list, fixed before the grid was run
---------------------------------------
=============  =======================================================  ======
Choice         Values                                                   Count
=============  =======================================================  ======
outcome        the odds of delay; the minutes of delay                       2
estimator      2SGMM (Table 3); LIML (Table 5); least squares (Table 6)      3
variance       the seven of Appendix E                                       7
sample         the article's; without the crisis months; without Boa         3
               Vista to Manaus and Manaus to Boa Vista
low-cost       with ``lcc`` and ``maxalccfu``; without both                  2
``maxprdel``   with; without                                                 2
=============  =======================================================  ======

That is 504 specifications, 252 for each outcome. Appendix E had already shown
some of them one at a time, so the list was not written blind to every result.
Nothing was added or removed after the grid was run.

What each choice fixes
----------------------
* The instruments are the article's, five for the odds and three for the minutes.
* In 2SGMM the variance also sets the efficient weight, as in the rest of
  Appendix E, so the coefficient moves with it. LIML and least squares have no
  such weight: their seven variances share one coefficient. The 504
  specifications therefore hold 216 separate point estimates.
* Least squares keeps the rows Table 6 keeps, including the first month of each
  route, where the lagged instruments do not exist.
* The two samples that leave rows out are not crossed with each other, and the
  cut of routes with five or fewer months is not applied a second time.
* Intervals are 95% with the normal quantile, as the article's stars.
* A specification whose moment covariance is not positive definite is written
  down as not estimated and counted; it does not leave the total.

The two outcomes have different units, so a curve is drawn for each.

The permutation test of the paper is not run. It needs data in which the effect
is zero by construction and the dependence is kept, and with instrumented
regressors, routes in both directions and serial correlation there is no
exchangeable unit that this repository could defend.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable, Iterator
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import linalg as _linalg

from airline_delays import paths
from airline_delays.estimation import kp as kpmod
from airline_delays.estimation import robustness as rb
from airline_delays.estimation import table3, table5, table6
from airline_delays.estimation.compare import VERDICT_STARS, stars_of
from airline_delays.estimation.loader import resolve_panel
from airline_delays.estimation.report import dump
from airline_delays.estimation.robustness_report import _table, fill_page
from airline_delays.estimation.sample import build_sample
from airline_delays.estimation.specification import LCC_TERMS, ColumnSpec

NAME = "specification_curve.json"
Payload = dict[str, Any]

#: Table 3, 5 and 6 share their column numbers: (2) is the odds, (4) the minutes.
OUTCOMES: dict[str, int] = {"odds": 2, "minutes": 4}
ESTIMATORS: dict[str, Any] = {"gmm2s": table3, "liml": table5, "ols": table6}
LEFT_OUT_PAIR = "SBBV-SBEG"
CHOICES: dict[str, dict[str, str]] = {
    "outcome": {"odds": "Odds of delay", "minutes": "Minutes of delay"},
    "estimator": {
        "gmm2s": "2SGMM (Table 3)",
        "liml": "LIML (Table 5)",
        "ols": "Least squares (Table 6)",
    },
    "variance": {c.key: c.label for c in rb.COVARIANCES},
    "sample": {
        "article": "The article's sample",
        "no_crisis": "Without the crisis months",
        "no_boa_vista_manaus": "Without Boa Vista-Manaus",
    },
    "low_cost": {"with": "With the low-cost terms", "without": "Without the low-cost terms"},
    "maxprdel": {"with": "With `maxprdel`", "without": "Without `maxprdel`"},
}
#: The article's own specification for each outcome: Table 3, columns (2) and (4).
ARTICLE_CHOICE = {
    "estimator": "gmm2s",
    "variance": rb.ARTICLE.key,
    "sample": "article",
    "low_cost": "with",
    "maxprdel": "with",
}
#: The sign the article expects; it imposes none on the low-cost terms (chapter 4).
ARTICLE_SIGN = {"rthhi": 1, "maxcthhi": -1}


def n_specifications() -> int:
    return int(np.prod([len(values) for values in CHOICES.values()]))


def k_class(block: rb.Block, estimator: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """LIML or least squares: the coefficients, the scores' regressors and the inverse bread.

    ``b = (X'(I - k M_Z) X)^-1 X'(I - k M_Z) y``, with ``k = 0`` for least squares
    and the smallest root of the LIML problem otherwise. The scores of the variance
    are ``P_Z X e``, the form ``linearmodels`` uses for Table 5. The dummies are
    among the included regressors, so projecting them out first is exact here.
    """
    y, x, z = block.y, block.x, block.z
    if estimator == "ols":
        bread = np.linalg.inv(x.T @ x)
        return bread @ (x.T @ y), x, bread
    stage_y, endog, instruments = rb._stage_blocks(block)
    system = np.column_stack([stage_y, endog])
    inside = kpmod.partial_out(system, instruments)
    kappa = _linalg.eigh(system.T @ system, inside.T @ inside, eigvals_only=True)[0]
    fitted = z @ np.linalg.lstsq(z, x, rcond=None)[0]
    mixed = (1 - kappa) * x + kappa * fitted
    bread = np.linalg.inv(mixed.T @ x)
    return bread @ (mixed.T @ y), fitted, bread


def k_class_errors(
    block: rb.Block,
    point: tuple[np.ndarray, np.ndarray, np.ndarray],
    smooth: rb.Smoother,
) -> np.ndarray:
    """Standard errors of :func:`k_class` under one covariance of the scores."""
    beta, regressors, bread = point
    residuals = block.y - block.x @ beta
    s = rb.moment_cov(smooth)(regressors * residuals[:, None]) * block.n_obs
    variance = np.diag(bread @ s @ bread.T) * block.n_obs / (block.n_obs - block.n_params)
    if variance.min() <= 0:
        raise np.linalg.LinAlgError("a variance is not positive")
    return np.sqrt(variance)


def samples(whole: pd.DataFrame) -> dict[str, pd.DataFrame]:
    first, last = rb.crisis_months()
    return {
        "article": whole,
        "no_crisis": whole[~whole["ym"].between(first, last)],
        "no_boa_vista_manaus": whole[whole["od"].map(rb.city_pair) != LEFT_OUT_PAIR],
    }


def variant(spec: ColumnSpec, low_cost: str, maxprdel: str) -> ColumnSpec:
    """The published column with the two controls kept or left out."""
    out: set[str] = set()
    if low_cost == "without":
        out |= set(LCC_TERMS)
    if maxprdel == "without":
        out.add("maxprdel")
    return replace(spec, exog=tuple(name for name in spec.exog if name not in out))


def estimate_block(block: rb.Block, estimators: Iterable[str]) -> Iterator[dict[str, Any]]:
    """The estimates of `estimators` under every variance, on one set of rows and controls."""
    kept = [name for name in rb.FOCUS if name in block.names]
    points = {name: k_class(block, name) for name in estimators if name != "gmm2s"}
    for covariance in rb.COVARIANCES:
        smooth = rb.smoother(block, covariance)
        strength: float | None = None
        for estimator in estimators:
            entry: dict[str, Any] = {"estimator": estimator, "variance": covariance.key}
            try:
                if estimator != "ols" and strength is None:
                    _, endog, instruments = rb._stage_blocks(block)
                    cov = rb.moment_cov(smooth)
                    strength = kpmod.rk_statistics(
                        endog, instruments, moment_cov=cov, n_included=block.n_included
                    ).wald_f
                if estimator == "gmm2s":
                    fitted = rb.two_step_gmm(block, smooth)
                    b, se = fitted["b"], fitted["se"]
                else:
                    errors = k_class_errors(block, points[estimator], smooth)
                    b = dict(zip(block.names, points[estimator][0].tolist(), strict=True))
                    se = dict(zip(block.names, errors.tolist(), strict=True))
                entry["estimates"] = {name: {"b": b[name], "se": se[name]} for name in kept}
            except np.linalg.LinAlgError as error:
                entry["estimates"] = None
                entry["not_estimated"] = str(error)
            if estimator != "ols":
                entry["weak_kp_f"] = strength
            yield entry


def grid(whole: pd.DataFrame) -> list[dict[str, Any]]:
    """Every specification, in the order of :data:`CHOICES`."""
    found: dict[tuple[str, ...], dict[str, Any]] = {}
    for sample_key, frame in samples(whole).items():
        for outcome, column in OUTCOMES.items():
            for low_cost in CHOICES["low_cost"]:
                for maxprdel in CHOICES["maxprdel"]:
                    # 2SGMM and LIML have the same rows and matrices; least squares its own.
                    for group in (("gmm2s", "liml"), ("ols",)):
                        spec = rb._spec(ESTIMATORS[group[0]], column)
                        block = rb.partial_block(frame, variant(spec, low_cost, maxprdel))
                        for entry in estimate_block(block, group):
                            made = {
                                "outcome": outcome,
                                "estimator": entry["estimator"],
                                "variance": entry["variance"],
                                "sample": sample_key,
                                "low_cost": low_cost,
                                "maxprdel": maxprdel,
                            }
                            found[tuple(made.values())] = made | {"n_obs": block.n_obs} | entry
    ordered: list[tuple[str, ...]] = [()]
    for values in CHOICES.values():
        ordered = [(*head, value) for head in ordered for value in values]
    return [found[key] for key in ordered]


def count(specs: Iterable[dict[str, Any]], name: str) -> dict[str, int]:
    """How many specifications carry `name`, by sign and by whether 5% separates it from zero."""
    out = dict.fromkeys(
        ("n", "not_estimated", "positive", "negative", "positive_5pct", "negative_5pct"), 0
    )
    for spec in specs:
        if name in LCC_TERMS and spec["low_cost"] == "without":
            continue
        out["n"] += 1
        if spec["estimates"] is None:
            out["not_estimated"] += 1
            continue
        cell = spec["estimates"][name]
        sign = "positive" if cell["b"] > 0 else "negative"
        out[sign] += 1
        out[f"{sign}_5pct"] += stars_of(cell["b"], cell["se"]) >= VERDICT_STARS
    return out


def tally(specs: list[dict[str, Any]]) -> dict[str, Any]:
    """The counts over the whole grid, by each value of each choice, and variance by estimator."""
    out: dict[str, Any] = {}
    for name in rb.FOCUS:
        out[name] = {
            "all": count(specs, name),
            "by_choice": {
                choice: {
                    value: count([s for s in specs if s[choice] == value], name)
                    for value in values
                    if not (name in LCC_TERMS and (choice, value) == ("low_cost", "without"))
                }
                for choice, values in CHOICES.items()
            },
            "by_variance_and_estimator": {
                variance: {
                    estimator: count(
                        [
                            s
                            for s in specs
                            if (s["variance"], s["estimator"]) == (variance, estimator)
                        ],
                        name,
                    )
                    for estimator in CHOICES["estimator"]
                }
                for variance in CHOICES["variance"]
            },
        }
    return out


def strength_range(specs: list[dict[str, Any]]) -> dict[str, Any]:
    """The smallest and largest weak-identification F, by outcome and variance."""
    out: dict[str, Any] = {}
    for outcome in CHOICES["outcome"]:
        out[outcome] = {}
        for variance in CHOICES["variance"]:
            values = [
                s["weak_kp_f"]
                for s in specs
                if (s["outcome"], s["variance"]) == (outcome, variance)
                and s.get("weak_kp_f") is not None
            ]
            out[outcome][variance] = [min(values), max(values)] if values else None
    return out


def is_article(spec: dict[str, Any]) -> bool:
    return all(spec[key] == value for key, value in ARTICLE_CHOICE.items())


def build(panel: Path | str | None = None) -> Payload:
    path = resolve_panel(panel)
    specs = grid(build_sample(path, filter_regressand="fsc_oddsarr"))
    return rb._rounded(
        {
            "meta": {
                "label": "Extension: none of this is in the article",
                "generated_by": "airline-delays robustness",
                "panel_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "choices": CHOICES,
                "article": ARTICLE_CHOICE,
                "n_specifications": len(specs),
            },
            "tally": tally(specs),
            "weak_kp_f_range": strength_range(specs),
            "specifications": specs,
        },
        8,
    )


# ------------------------------------------------------------- the tables of the page
def _signed(cell: dict[str, int], name: str) -> list[str]:
    own, other = ("positive", "negative") if ARTICLE_SIGN[name] > 0 else ("negative", "positive")
    return [str(cell[own]), str(cell[f"{own}_5pct"]), str(cell[f"{other}_5pct"])]


def _choice_rows(d: Payload, names: tuple[str, ...]) -> Iterator[tuple[str, list[dict[str, int]]]]:
    yield "All", [d["tally"][name]["all"] for name in names]
    for choice, values in d["meta"]["choices"].items():
        for value, label in values.items():
            cells = [d["tally"][name]["by_choice"][choice].get(value) for name in names]
            if None not in cells:
                yield label, cells


def table_counts(d: Payload) -> str:
    rows = [
        [label, str(cells[0]["n"])]
        + [text for name, cell in zip(rb.HHI, cells, strict=True) for text in _signed(cell, name)]
        for label, cells in _choice_rows(d, rb.HHI)
    ]
    header = ["Specifications", "number"]
    for name in rb.HHI:
        header += [
            f"`{name}`: article's sign",
            "article's sign, inside 5%",
            "other sign, inside 5%",
        ]
    return _table(header, rows)


def table_by_estimator(d: Payload) -> str:
    rows = []
    for variance, label in d["meta"]["choices"]["variance"].items():
        row = [label]
        for name in rb.HHI:
            for cell in d["tally"][name]["by_variance_and_estimator"][variance].values():
                row.append(_signed(cell, name)[1])
        for outcome in ("odds", "minutes"):
            low, high = d["weak_kp_f_range"][outcome][variance]
            row.append(f"{low:.1f} to {high:.1f}")
        rows.append(row)
    n = d["tally"]["rthhi"]["by_variance_and_estimator"]["hac_4"]["gmm2s"]["n"]
    header = ["Inference choice"]
    for name in rb.HHI:
        header += [f"`{name}`: 2SGMM, of {n}", f"LIML, of {n}", f"least squares, of {n}"]
    return _table([*header, "Weak KP F, odds", "Weak KP F, minutes"], rows)


def table_low_cost(d: Payload) -> str:
    keys = ("negative", "negative_5pct", "positive_5pct")
    rows = [
        [label, str(cells[0]["n"]), *(str(cell[key]) for cell in cells for key in keys)]
        for label, cells in _choice_rows(d, LCC_TERMS)
    ]
    header = ["Specifications", "number"]
    for name in LCC_TERMS:
        header += [f"`{name}`: negative", "negative, inside 5%", "positive, inside 5%"]
    return _table(header, rows)


PAGE_TABLES = {
    "curve_counts": table_counts,
    "curve_by_estimator": table_by_estimator,
    "curve_low_cost": table_low_cost,
}


def run(panel: Path | str | None = None, *, outdir: Path | None = None) -> Payload:
    """Write the JSON; fill the page when the output goes to its committed place."""
    payload = build(panel)
    target = Path(outdir) if outdir is not None else paths.REPLICATION_REPORTS
    target.mkdir(parents=True, exist_ok=True)
    (target / NAME).write_text(dump(payload), encoding="utf-8")
    if outdir is None and panel is None:
        text = rb.PAGE.read_text(encoding="utf-8")
        rb.PAGE.write_text(fill_page(text, payload, PAGE_TABLES), encoding="utf-8")
    return payload


def load() -> Payload:
    return json.loads((paths.REPLICATION_REPORTS / NAME).read_text(encoding="utf-8"))
