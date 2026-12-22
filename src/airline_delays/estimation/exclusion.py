"""[Extension] The two concentration coefficients when the instruments are only nearly excluded.

The article's instruments are the concentration of neighbouring city pairs, and
its identification assumes that they reach the delay of a route only through the
route's and the cities' own concentration. Conley, Hansen and Rossi (2012) let
them enter the outcome equation as well::

    y = X b + Z g + D a + e ,

and ask how the interval of ``b`` changes with the size allowed to ``g``. This
module does it for columns (2) and (4) of Table 3. It is not in the article.

The choices, fixed before any estimate was computed
---------------------------------------------------
* **Scale.** ``g_j = delta * sd(y) / sd(z_j)``, in standard deviations of the
  outcome per standard deviation of the instrument. Both deviations are those of
  what is left after the route, month and seasonality dummies and the included
  regressors are projected out, because that is the variation the estimator uses.
  One number, ``delta``, then serves five instruments in different units. The
  instrument's own reduced-form coefficient was not used as the scale: the
  instruments are correlated with one another, each coefficient is a partial
  effect that can be near zero, and a scale near zero would allow no violation.
* **Normal version** (the paper's local-to-zero approximation). The ``g_j`` are
  independent normals with mean zero and standard deviation ``delta sd(y)/sd(z_j)``.
  ``A`` being the derivative of the estimator with respect to ``g``, the variance
  becomes ``V + delta^2 A S^2 A'``. The mean is zero, so the centre does not move
  and only the width does.
* **Bounded version** (the paper's union of confidence intervals). Every ``g_j``
  lies anywhere in ``[-delta sd(y)/sd(z_j), +delta sd(y)/sd(z_j)]``, with no
  distribution. The estimator is linear in ``g`` once its weight is held, so the
  union over the box has a closed form, ``b +- (delta sum_j |A_j s_j| + 1.96 se)``.
  The weight and the standard error are those of ``g = 0``. The largest shift of
  each sign is also re-estimated, weight and error included, at the threshold
  (``reestimated_end``), to show what the closed form leaves out.
* **Grid.** :data:`DELTAS`. The threshold, the smallest ``delta`` at which the
  95% interval includes zero, is solved for and does not depend on the grid. It
  is 0 where the ordinary interval already includes zero.
* **Variance.** The seven of Appendix E, the article's first; each sets its own
  weight, as in the rest of the appendix.

A yardstick from the data
-------------------------
``reduced_form_sd`` is the standard deviation of the fitted part of the outcome
in its regression on the instruments, in standard deviations of the outcome. It
is everything the instruments predict about delay, by whatever path. With
independent normals the direct part ``Z g`` has root mean square ``delta sqrt(L)``
in the same unit, whatever the correlation among the instruments, so
``delta sqrt(L) / reduced_form_sd`` says how large a violation is beside the whole
reduced form. For the bounded version the ratio is taken at the corner of the box
that moves the coefficient most. This locates a violation; it does not say
whether it is likely.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats as _stats

from airline_delays import paths
from airline_delays.estimation import robustness as rb
from airline_delays.estimation import table3
from airline_delays.estimation.loader import resolve_panel
from airline_delays.estimation.report import dump
from airline_delays.estimation.robustness_report import REGRESSAND, _table, fill_page
from airline_delays.estimation.sample import build_sample

Z95 = float(_stats.norm.ppf(0.975))
#: Fixed before estimating: from none to a tenth of a standard deviation.
DELTAS: tuple[float, ...] = (0.0, 0.0025, 0.005, 0.01, 0.02, 0.03, 0.05, 0.1)
COLUMNS: tuple[int, ...] = (2, 4)
NAME = "exclusion.json"
Payload = dict[str, Any]


def scales(block: rb.Block) -> dict[str, Any]:
    """The unit of ``delta`` for each excluded instrument, and the reduced-form yardstick."""
    y, _, instruments = rb._stage_blocks(block)
    sd_y, sd_z = float(y.std()), instruments.std(axis=0)
    fitted = instruments @ np.linalg.lstsq(instruments, y, rcond=None)[0]
    return {
        "sd_y": sd_y,
        "sd_z": sd_z,
        "unit": sd_y / sd_z,
        "reduced_form_sd": float(fitted.std()) / sd_y,
        "partialled": instruments,
    }


def loadings(block: rb.Block, fitted: dict[str, Any], unit: np.ndarray) -> np.ndarray:
    """``d b / d delta_j``: rows are coefficients, columns the excluded instruments."""
    k1 = block.x.shape[1] - block.n_endog
    return fitted["bread"] @ (block.z.T @ block.z[:, k1:] / block.n_obs) * unit


def intervals(b: float, se: float, load: np.ndarray, delta: float) -> dict[str, list[float]]:
    """The 95% interval at `delta` in both versions."""
    normal = Z95 * float(np.sqrt(se**2 + delta**2 * (load @ load)))
    bounded = Z95 * se + delta * float(np.abs(load).sum())
    return {"normal": [b - normal, b + normal], "bounded": [b - bounded, b + bounded]}


def thresholds(b: float, se: float, load: np.ndarray) -> dict[str, float]:
    """The smallest ``delta`` at which each interval of :func:`intervals` includes zero."""
    if abs(b) <= Z95 * se:
        return {"normal": 0.0, "bounded": 0.0}
    return {
        "normal": float(np.sqrt(((b / Z95) ** 2 - se**2) / (load @ load))),
        "bounded": float((abs(b) - Z95 * se) / np.abs(load).sum()),
    }


def sensitivity(block: rb.Block, covariance: rb.Covariance) -> dict[str, Any]:
    """One column under one covariance: both intervals over the grid, and the thresholds."""
    smooth = rb.smoother(block, covariance)
    fitted = rb.two_step_gmm(block, smooth)
    unit = scales(block)
    load = loadings(block, fitted, unit["unit"])
    k1 = block.x.shape[1] - block.n_endog
    out: dict[str, Any] = {}
    for row, name in enumerate(block.names[: block.n_endog]):
        b, se, own = fitted["b"][name], fitted["se"][name], load[row]
        least = thresholds(b, se, own)
        # The corner of the box that takes the coefficient towards zero.
        corner = np.sign(b) * np.sign(own) * unit["unit"]
        direct = float((unit["partialled"] @ corner).std()) / unit["sd_y"]
        cell: dict[str, Any] = {
            "b": b,
            "se": se,
            "loadings": own,
            "by_delta": {f"{delta:g}": intervals(b, se, own, delta) for delta in DELTAS},
            "smallest_delta": least,
            "share_of_reduced_form": {
                "normal": least["normal"] * float(np.sqrt(len(own))) / unit["reduced_form_sd"],
                "bounded": least["bounded"] * direct / unit["reduced_form_sd"],
            },
        }
        if least["bounded"] > 0:
            moved = replace(block, y=block.y - block.z[:, k1:] @ (least["bounded"] * corner))
            again = rb.two_step_gmm(moved, smooth)
            # The end nearest to zero, re-estimated: zero if the closed form were exact.
            cell["reestimated_end"] = float(again["b"][name] - np.sign(b) * Z95 * again["se"][name])
        out[name] = cell
    return out


def build(panel: Path | str | None = None) -> Payload:
    path = resolve_panel(panel)
    sample = build_sample(path, filter_regressand="fsc_oddsarr")
    columns: dict[str, Any] = {}
    for column in COLUMNS:
        spec = rb._spec(table3, column)
        block = rb.partial_block(sample, spec)
        unit = scales(block)
        columns[str(column)] = {
            "regressand": spec.regressand,
            "n_obs": block.n_obs,
            "n_instruments": len(spec.instruments),
            "sd_outcome": unit["sd_y"],
            "sd_instrument": dict(zip(spec.instruments, unit["sd_z"].tolist(), strict=True)),
            "gamma_per_delta": dict(zip(spec.instruments, unit["unit"].tolist(), strict=True)),
            "reduced_form_sd": unit["reduced_form_sd"],
            "by_covariance": {c.key: sensitivity(block, c) for c in rb.COVARIANCES},
        }
    return rb._rounded(
        {
            "meta": {
                "label": "Extension: none of this is in the article",
                "generated_by": "airline-delays robustness",
                "panel_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "delta_unit": "sd of the outcome per sd of the instrument, both partialled",
                "deltas": list(DELTAS),
                "covariances": {c.key: {"label": c.label} for c in rb.COVARIANCES},
            },
            "columns": _plain(columns),
        }
    )


def _plain(node: Any) -> Any:
    if isinstance(node, dict):
        return {key: _plain(value) for key, value in node.items()}
    return node.tolist() if isinstance(node, np.ndarray) else node


# ------------------------------------------------------------- the tables of the page
def _tag(d: Payload, column: str) -> str:
    return f"3({column}) {REGRESSAND[d['columns'][column]['regressand']]}"


def _threshold(value: float) -> str:
    return f"{value:.4f}" if value else "0"


def table_thresholds(d: Payload) -> str:
    rows = []
    for column, block in d["columns"].items():
        for key, meta in d["meta"]["covariances"].items():
            row = [_tag(d, column), meta["label"]]
            for name in rb.HHI:
                cell = block["by_covariance"][key][name]
                for version in ("normal", "bounded"):
                    row.append(_threshold(cell["smallest_delta"][version]))
                share = cell["share_of_reduced_form"]["normal"]
                row.append(f"{100 * share:.0f}%" if share else "0")
            rows.append(row)
    header = ["Column", "Inference choice"]
    for name in rb.HHI:
        header += [f"`{name}`: normal", "bounded", "normal, share of reduced form"]
    return _table(header, rows, left=2)


def table_intervals(d: Payload) -> str:
    rows = []
    for column, block in d["columns"].items():
        for key in ("hac_4", "route"):
            for delta in d["columns"][column]["by_covariance"][key]["rthhi"]["by_delta"]:
                row = [_tag(d, column), d["meta"]["covariances"][key]["label"], delta]
                for name in rb.HHI:
                    cell = block["by_covariance"][key][name]["by_delta"][delta]
                    for version in ("normal", "bounded"):
                        low, high = cell[version]
                        row.append(f"{low:.2f} to {high:.2f}")
                rows.append(row)
    header = ["Column", "Inference choice", "delta"]
    for name in rb.HHI:
        header += [f"`{name}`: normal", "bounded"]
    return _table(header, rows, left=2)


def table_units(d: Payload) -> str:
    rows = [
        [
            _tag(d, column),
            f"`{name}`",
            f"{block['sd_instrument'][name]:.4f}",
            f"{0.01 * 0.1 * gamma:.4f}",
        ]
        for column, block in d["columns"].items()
        for name, gamma in block["gamma_per_delta"].items()
    ]
    header = [
        "Column",
        "Instrument",
        "standard deviation left",
        "direct effect of +0.1 at delta 0.01",
    ]
    return _table(header, rows, left=2)


PAGE_TABLES = {
    "exclusion_units": table_units,
    "exclusion_thresholds": table_thresholds,
    "exclusion_intervals": table_intervals,
}


def run(panel: Path | str | None = None, *, outdir: Path | None = None) -> Payload:
    """Write ``exclusion.json``; fill the page when the output goes to its committed place."""
    payload = build(panel)
    target = Path(outdir) if outdir is not None else paths.REPLICATION_REPORTS
    target.mkdir(parents=True, exist_ok=True)
    (target / NAME).write_text(dump(payload), encoding="utf-8")
    if outdir is None and panel is None:
        fill(payload)
    return payload


def fill(payload: Payload) -> None:
    text = rb.PAGE.read_text(encoding="utf-8")
    rb.PAGE.write_text(fill_page(text, payload, PAGE_TABLES), encoding="utf-8")


def load() -> Payload:
    return json.loads((paths.REPLICATION_REPORTS / NAME).read_text(encoding="utf-8"))
