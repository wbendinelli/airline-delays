"""[Extension] What the instruments leave open: weak-instrument sets, subsets, dropped rows.

Three questions about columns (2) and (4) of Table 3 that the article does not ask, and that
Appendix E answers in sections 10 to 12. No specification is written here: the columns come from
the ``SPECS`` of the table modules and the covariances from
:mod:`airline_delays.estimation.robustness`.

The choices, fixed before any estimate was computed
---------------------------------------------------
* **The set.** The pairs ``(rthhi, maxcthhi)`` that the Anderson-Rubin test does not reject at
  5%, against a chi-squared on ``L`` degrees of freedom. The test never inverts the first stage,
  so the set keeps its coverage however weak the instruments are.
* **The grid.** One per column, the same for the seven covariances: steps of a tenth of the
  article's *published* standard error, :data:`HALF_WIDTH` steps on each side of the published
  coefficient, moved to the nearest multiple of the step so that zero is a node. It depends on
  nothing estimated here. It reaches ten published standard errors each way.
* **The projection.** The lowest and the highest value of each coefficient over the set. The
  other coefficient is free, so the interval covers its coefficient at least 95% of the time in
  large samples and usually more: it is conservative (Dufour and Taamouti, 2005).
* **Bounded.** ``bounded_in_grid`` says that no node on the edge of the grid is in the set.
  ``unbounded`` does not depend on the grid: along the direction ``(c, s)`` the statistic tends to
  the test that ``Y (c, s)`` is unrelated to the instruments, and the set runs to infinity when
  some direction is not rejected. A set can leave the grid and still end beyond it.
* **Subsets.** One instrument at a time leaves. ``j_without`` is the ordinary J of the smaller
  set, with its own efficient weight. ``c_stat`` is the difference-in-J statistic: J of the full
  set less J of the smaller one, *both* weighted by the moment covariance of the full set, as in
  the ``orthog()`` option of ``ivreg2`` (Baum, Schaffer and Stillman, 2007), which keeps it from
  being negative. It is therefore not exactly the difference of the two J printed beside it.
* **The dropped rows.** The regressand of the odds is missing where the share of late flights is
  0 or 1. The share itself, ``fsc_prdelarr``, takes its place, first on the rows of the column
  and then with those route-months back, the cut of routes with five or fewer months applied to
  the enlarged sample. Instruments, controls and dummies do not change.
* **Placebos.** None is run. Four were considered (section 11 of the appendix), and each fails
  for a reason that does not need its result. :func:`placebo_facts` measures the reasons that
  are about the panel; it estimates no placebo.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import ndimage as _ndimage
from scipy import stats as _stats

from airline_delays import paths
from airline_delays.estimation import robustness as rb
from airline_delays.estimation import table3
from airline_delays.estimation.loader import load_panel, resolve_panel
from airline_delays.estimation.published import load as load_published
from airline_delays.estimation.report import dump
from airline_delays.estimation.robustness_report import REGRESSAND, _cell, _p, _table, fill_page
from airline_delays.estimation.sample import build_sample
from airline_delays.estimation.specification import SINGLETON_CUTOFF

COLUMNS: tuple[int, ...] = (2, 4)
LEVEL = 0.95
STEPS_PER_SE = 10
HALF_WIDTH = 100
#: The article's errors and the clustering by route, where the other questions are asked.
TWO = rb.LEAVE_ONE_OUT
SHARE = "fsc_prdelarr"
NAME = "identification.json"
Payload = dict[str, Any]


# --------------------------------------------------------------- Anderson-Rubin sets
def published_grid(b: float, se: float) -> np.ndarray:
    """Multiples of ``se / 10``, 100 on each side of the one nearest to `b`; zero is a node."""
    step = se / STEPS_PER_SE
    middle = round(b / step)
    return step * np.arange(middle - HALF_WIDTH, middle + HALF_WIDTH + 1)


def ar_statistics(
    parts: tuple[np.ndarray, np.ndarray, np.ndarray], directions: np.ndarray, n: int
) -> np.ndarray:
    """The Anderson-Rubin statistic of ``(y, Y) d`` for each row ``d`` of `directions`.

    ``d = (1, -b)`` tests ``b``; ``d = (0, c, s)`` is its limit along a direction. The
    endogenous entries are in the units of the data.
    """
    scale, omega, means = parts
    k, n_ins = means.shape[1], means.shape[0]
    scaled = directions * np.concatenate([[1.0], scale])
    blocks = omega.reshape(k, n_ins, k, n_ins)
    s = np.einsum("ma,aibj,mb->mij", scaled, blocks, scaled, optimize=True)
    if np.linalg.eigvalsh(s).min() <= 0:
        raise np.linalg.LinAlgError("the moment covariance is not positive definite")
    d = scaled @ means.T
    return n * np.einsum("mi,mi->m", d, np.linalg.solve(s, d[:, :, None])[:, :, 0])


def ar_set(
    parts: tuple[np.ndarray, np.ndarray, np.ndarray],
    n: int,
    grids: tuple[np.ndarray, np.ndarray],
) -> tuple[np.ndarray, np.ndarray, bool]:
    """The statistic over the grid, the nodes not rejected at 5%, and whether the set is unbounded."""
    first, second = np.meshgrid(*grids, indexing="ij")
    directions = np.column_stack([np.ones(first.size), -first.ravel(), -second.ravel()])
    values = ar_statistics(parts, directions, n).reshape(first.shape)
    critical = float(_stats.chi2.ppf(LEVEL, parts[2].shape[0]))
    # The half circle is drawn in the scaled units, where the two coefficients are alike.
    angle = np.linspace(-np.pi / 2, np.pi / 2, 721)
    limit = np.column_stack([0 * angle, np.cos(angle) / parts[0][0], np.sin(angle) / parts[0][1]])
    return values, values <= critical, bool(ar_statistics(parts, limit, n).min() <= critical)


def projection(kept: np.ndarray, grid: np.ndarray, axis: int) -> dict[str, Any]:
    """Lowest and highest value of one coefficient over the set, and whether zero is in it."""
    seen = kept.any(axis=1 - axis)
    if not seen.any():
        return {"low": None, "high": None, "reaches_edge": False, "contains_zero": False}
    inside = grid[seen]
    return {
        "low": float(inside[0]),
        "high": float(inside[-1]),
        "reaches_edge": bool(seen[0] or seen[-1]),
        "contains_zero": bool(seen[int(np.abs(grid).argmin())]),
    }


def summarise(
    block: rb.Block, covariance: rb.Covariance, grids: tuple[np.ndarray, np.ndarray]
) -> tuple[dict[str, Any], np.ndarray]:
    """One set in numbers, and the set itself as a boolean grid."""
    smooth = rb.smoother(block, covariance)
    y, endog, instruments = rb._stage_blocks(block)
    parts = rb.anderson_rubin_parts(y, endog, instruments, rb.moment_cov(smooth))
    values, kept, unbounded = ar_set(parts, block.n_obs, grids)
    b = list(rb.two_step_gmm(block, smooth)["b"].values())[: block.n_endog]
    nearest = tuple(int(np.abs(grid - own).argmin()) for grid, own in zip(grids, b, strict=True))
    low = np.unravel_index(int(values.argmin()), values.shape)
    edge = kept[0].any() or kept[-1].any() or kept[:, 0].any() or kept[:, -1].any()
    zero = tuple(int(np.abs(grid).argmin()) for grid in grids)
    return {
        "empty": not kept.any(),
        "bounded_in_grid": not edge,
        "unbounded": unbounded,
        "pieces": int(_ndimage.label(kept, structure=np.ones((3, 3)))[1]),
        "share_of_grid": float(kept.mean()),
        "contains_both_zero": bool(kept[zero]),
        "least": {"stat": float(values.min()), "at": [float(grids[i][low[i]]) for i in (0, 1)]},
        "nearest_to_the_estimate": {
            "at": [float(grids[i][nearest[i]]) for i in (0, 1)],
            "stat": float(values[nearest]),
        },
        "projection": {
            name: projection(kept, grids[axis], axis)
            for axis, name in enumerate(block.names[: block.n_endog])
        },
    }, kept


def segments(kept: np.ndarray, grids: tuple[np.ndarray, np.ndarray]) -> list[list[float]]:
    """The set as ``[rthhi, lowest maxcthhi, highest maxcthhi]``, one row per unbroken run."""
    out = []
    for value, row in zip(grids[0], kept, strict=True):
        ends = np.flatnonzero(np.diff(np.concatenate([[0], row.astype(int), [0]])))
        out += [
            [float(value), float(grids[1][a]), float(grids[1][b - 1])]
            for a, b in zip(ends[::2], ends[1::2], strict=True)
        ]
    return out


def anderson_rubin_sets(sample: pd.DataFrame, published: Payload) -> Payload:
    out: Payload = {}
    for column in COLUMNS:
        spec = rb._spec(table3, column)
        block = rb.partial_block(sample, spec)
        printed = published["table3"]["columns"][str(column)]
        first, second = (published_grid(printed["b"][n], printed["se"][n]) for n in rb.HHI)
        entry: Payload = {
            "regressand": spec.regressand,
            "n_obs": block.n_obs,
            "df": len(spec.instruments),
            "critical_value": float(_stats.chi2.ppf(LEVEL, len(spec.instruments))),
            "grid": {
                name: {"low": g[0], "high": g[-1], "step": g[1] - g[0], "nodes": len(g)}
                for name, g in zip(rb.HHI, (first, second), strict=True)
            },
            "by_covariance": {},
        }
        for covariance in rb.COVARIANCES:
            numbers, kept = summarise(block, covariance, (first, second))
            entry["by_covariance"][covariance.key] = numbers
            if column == COLUMNS[0] and covariance in TWO:
                entry.setdefault("drawn", {})[covariance.key] = segments(kept, (first, second))
        out[str(column)] = entry
    return out


# --------------------------------------------------------------- subsets of the instruments
def without_instrument(block: rb.Block, position: int) -> rb.Block:
    """The block without its excluded instrument number `position`."""
    k1 = block.x.shape[1] - block.n_endog
    return replace(block, z=np.delete(block.z, k1 + position, axis=1))


def difference_in_j(block: rb.Block, smooth: rb.Smoother, position: int) -> float:
    """``C``: J of the full set less J without one instrument, under one moment covariance."""
    full = rb.two_step_gmm(block, smooth)
    s = np.linalg.inv(full["weight"])
    gone = block.x.shape[1] - block.n_endog + position
    keep = np.delete(np.arange(block.z.shape[1]), gone)
    z, w = block.z[:, keep], np.linalg.inv(s[np.ix_(keep, keep)])
    a, b = z.T @ block.x / block.n_obs, z.T @ block.y / block.n_obs
    mean = b - a @ np.linalg.solve(a.T @ w @ a, a.T @ w @ b)
    return float(full["j_stat"] - block.n_obs * mean @ w @ mean)


def _j(fitted: dict[str, Any], df: int) -> Payload:
    """J with its degrees of freedom; an exactly identified column has no test."""
    if df == 0:
        return {"stat": None, "df": 0, "p": None}
    return {"stat": fitted["j_stat"], "df": df, "p": fitted["j_p"]}


def instrument_subsets(sample: pd.DataFrame) -> Payload:
    out: Payload = {}
    for column in COLUMNS:
        spec = rb._spec(table3, column)
        block = rb.partial_block(sample, spec)
        df = len(spec.instruments) - block.n_endog
        entry: Payload = {"regressand": spec.regressand, "n_obs": block.n_obs, "by_covariance": {}}
        for covariance in TWO:
            smooth = rb.smoother(block, covariance)

            def numbers(own: rb.Block, smooth: rb.Smoother = smooth) -> dict[str, Any]:
                fitted = rb.two_step_gmm(own, smooth)
                stage = rb.first_stage(own, rb.moment_cov(smooth))
                cells = {name: rb._cells(fitted)[name] for name in rb.HHI}
                return {"fitted": fitted, "f": stage["weak_kp_f"], "cells": cells}

            whole = numbers(block)
            rows: Payload = {}
            for position, name in enumerate(spec.instruments):
                part = numbers(without_instrument(block, position))
                c = difference_in_j(block, smooth, position)
                rows[name] = {
                    "j_without": _j(part["fitted"], df - 1),
                    "c_stat": {"stat": c, "df": 1, "p": float(_stats.chi2.sf(c, 1))},
                    "weak_kp_f": part["f"],
                    "coefficients": part["cells"],
                }
            entry["by_covariance"][covariance.key] = {
                "full": {
                    "j": _j(whole["fitted"], df),
                    "weak_kp_f": whole["f"],
                    "coefficients": whole["cells"],
                },
                "without": rows,
            }
        out[str(column)] = entry
    return out


def placebo_facts(sample: pd.DataFrame) -> Payload:
    """What the panel says about two placebos that were not run.

    *Leads of the instruments, or delay in an earlier month.* The correlation of each instrument
    with its own value one month later on the same route, after the dummies and the controls are
    projected out. *Routes where concentration cannot move.* How many have a constant ``rthhi``.
    """
    persistence: dict[str, float] = {}
    for column in COLUMNS:
        spec = rb._spec(table3, column)
        block = rb.partial_block(sample, spec)
        _, _, instruments = rb._stage_blocks(block)
        frame = pd.DataFrame(instruments, columns=list(spec.instruments))
        frame["route"], frame["month"] = block.groups["route"], block.groups["month"]
        later = frame.assign(month=frame["month"] - 1)
        pairs = frame.merge(later, on=["route", "month"], suffixes=("", "_lead"))
        for name in spec.instruments:
            value = float(np.corrcoef(pairs[name], pairs[f"{name}_lead"])[0, 1])
            persistence[f"{column}.{name}"] = value
    values = sample.groupby("od")["rthhi"].nunique()
    return {
        "run": False,
        "instrument_with_its_lead": persistence,
        "routes": len(values),
        "routes_with_constant_rthhi": int((values == 1).sum()),
    }


# --------------------------------------------------------------- the dropped route-months
def with_share(frame: pd.DataFrame, path: Path) -> pd.DataFrame:
    share = pd.read_parquet(path, columns=["od", "ym", SHARE])
    share["ym"] = share["ym"].astype(int)
    out = frame.merge(share, on=["od", "ym"], how="left", validate="one_to_one")
    out[SHARE] = out[SHARE].astype("float64")
    return out


def enlarged_sample(path: Path) -> pd.DataFrame:
    """:func:`build_sample` with the share, not its log-odds, deciding which rows stay."""
    frame = with_share(load_panel(path), path)
    frame = frame[frame[SHARE].notna()]
    frame = frame[frame.groupby("od")["od"].transform("size") > SINGLETON_CUTOFF]
    frame = frame.sort_values(["od", "ym"]).reset_index(drop=True)
    frame["_route_index"] = pd.factorize(frame["od"])[0]
    frame["_time_index"] = frame["_period"] - 1
    return frame


def dropped_counts(path: Path) -> dict[str, float]:
    panel = with_share(load_panel(path), path)
    missing, share = panel["fsc_oddsarr"].isna(), panel[SHARE]
    flights = panel["dailyflcong"] + panel["dailyflncong"]
    return {
        "panel_rows": len(panel),
        "log_odds_missing": int(missing.sum()),
        "share_is_0": int((missing & (share == 0)).sum()),
        "share_is_1": int((missing & (share == 1)).sum()),
        "share_missing": int((missing & share.isna()).sum()),
        "share_0_or_1_with_log_odds": int((~missing & share.isin([0, 1])).sum()),
        "median_flights_a_day_dropped": float(flights[missing & share.notna()].median()),
        "median_flights_a_day_kept": float(flights[~missing].median()),
    }


def in_levels(sample: pd.DataFrame, path: Path) -> Payload:
    odds = rb._spec(table3, 2)
    level = replace(odds, regressand=SHARE)
    own_rows = with_share(sample.drop(columns=SHARE, errors="ignore"), path)
    variants = {
        "log_odds": (sample, odds),
        "share_same_rows": (own_rows, level),
        "share_all_rows": (enlarged_sample(path), level),
    }
    out: Payload = {"counts": dropped_counts(path), "variants": {}}
    for name, (frame, spec) in variants.items():
        fitted = rb._refit(frame, spec, TWO)
        used = frame.dropna(subset=[spec.regressand, *spec.endog, *spec.exog, *spec.instruments])
        fitted["regressand"] = spec.regressand
        fitted["rows_at_0_or_1"] = int(used[SHARE].isin([0, 1]).sum()) if SHARE in used else 0
        out["variants"][name] = fitted
    return out


# --------------------------------------------------------------- the factor of the weak-instrument F
def weak_f_conventions(results: Payload, key: str) -> Payload:
    """The gap to the published Weak KP or Weak CD, with and without the small-sample factor.

    The factor is documented in :mod:`airline_delays.estimation.kp`.
    """
    columns: Payload = {}
    for table in ("table3", "table4", "table5", "table7"):
        for column, block in results[table]["comparison"].items():
            published = block["stats"].get(key, {}).get("published")
            replicated = results[table]["replicated"]["columns"].get(column)
            if published is None or replicated is None or "kp_wald" not in replicated["stats"]:
                continue
            stats = replicated["stats"]
            n_endog = sum(name in replicated["b"] for name in rb.HHI)
            wald = stats["kp_wald"]
            if key == "weak_cd_f":
                wald = stats["n_obs"] * stats["cd_lambda_min"] / (1 - stats["cd_lambda_min"])
            plain = wald / (stats["kp_df"] + n_endog - 1)  # the df is L - k2 + 1
            columns[f"{table}.{column}"] = {
                "published": published,
                "divided_by_n": plain,
                "with_the_factor": stats[key],
                "gap_divided_by_n": plain / published - 1,
                "gap_with_the_factor": stats[key] / published - 1,
            }
    gaps = {
        form: np.array([cell[f"gap_{form}"] for cell in columns.values()])
        for form in ("divided_by_n", "with_the_factor")
    }
    closer = np.abs(gaps["with_the_factor"]) < np.abs(gaps["divided_by_n"])
    return {
        "n_columns": len(columns),
        "closer_with_the_factor": int(closer.sum()),
        "all_gaps_positive": bool(min(g.min() for g in gaps.values()) > 0),
        "median_gap": {form: float(np.median(np.abs(g))) for form, g in gaps.items()},
        "mean_gap": {form: float(np.abs(g).mean()) for form, g in gaps.items()},
        "columns": columns,
    }


# --------------------------------------------------------------------------- output
def build(panel: Path | str | None = None) -> Payload:
    path = resolve_panel(panel)
    results = json.loads((paths.REPLICATION_REPORTS / "results.json").read_text(encoding="utf-8"))
    sample = build_sample(path, filter_regressand="fsc_oddsarr")
    payload = {
        "meta": {
            "label": "Extension: none of this is in the article",
            "generated_by": "airline-delays robustness",
            "panel_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "level": LEVEL,
            "covariances": {c.key: {"label": c.label} for c in rb.COVARIANCES},
        },
        "anderson_rubin_sets": anderson_rubin_sets(sample, load_published()),
        "instrument_subsets": instrument_subsets(sample),
        "placebo": placebo_facts(sample),
        "in_levels": in_levels(sample, path),
        "weak_kp_factor": weak_f_conventions(results, "weak_kp_f"),
        "weak_cd_factor": weak_f_conventions(results, "weak_cd_f"),
    }
    return rb._rounded(payload)


def _tag(column: str, block: Payload) -> str:
    return f"3({column}) {REGRESSAND[block['regressand']]}"


def _yes(value: bool) -> str:
    return "yes" if value else "no"


def table_sets(d: Payload) -> str:
    rows = []
    for column, block in d["anderson_rubin_sets"].items():
        digits = 2 if column == "2" else 1
        for key, entry in block["by_covariance"].items():
            row = [_tag(column, block), d["meta"]["covariances"][key]["label"]]
            for name in rb.HHI:
                cell = entry["projection"][name]
                if cell["low"] is None:
                    row += ["empty", "no"]
                    continue
                low, high = f"{cell['low']:.{digits}f}", f"{cell['high']:.{digits}f}"
                if cell["reaches_edge"]:
                    grid = block["grid"][name]
                    low = f"below {low}" if cell["low"] == grid["low"] else low
                    high = f"above {high}" if cell["high"] == grid["high"] else high
                row += [f"{low} to {high}", _yes(cell["contains_zero"])]
            row += [
                _yes(entry["contains_both_zero"]),
                _yes(entry["bounded_in_grid"]),
                _yes(entry["unbounded"]),
            ]
            rows.append(row)
    header = ["Column", "Inference choice"]
    for name in rb.HHI:
        header += [f"`{name}`: projection", "zero inside"]
    header += ["both zero inside", "bounded in the grid", "runs to infinity"]
    return _table(header, rows, left=2)


def _stat(cell: Payload) -> list[str]:
    if cell["stat"] is None:
        return ["n/a", str(cell["df"]), "n/a"]
    return [f"{cell['stat']:.2f}", str(cell["df"]), _p(cell["p"])]


def table_subsets(d: Payload) -> str:
    rows = []
    for column, block in d["instrument_subsets"].items():
        for key, entry in block["by_covariance"].items():
            start = [_tag(column, block), d["meta"]["covariances"][key]["label"]]
            full = entry["full"]
            shown = [("none", full["j"], None, full)]
            shown += [
                (f"`{n}`", e["j_without"], e["c_stat"], e) for n, e in entry["without"].items()
            ]
            for name, j, c, cells in shown:
                rows.append(
                    [
                        *start,
                        name,
                        *_stat(j),
                        *(_stat(c)[::2] if c else ["", ""]),
                        *(_cell(cells["coefficients"][n]) for n in rb.HHI),
                        f"{cells['weak_kp_f']:.1f}",
                    ]
                )
    header = ["Column", "Inference choice", "Instrument left out", "J", "df", "J p"]
    header += ["C, 1 df", "C p", *(f"`{n}`" for n in rb.HHI), "Weak KP F"]
    return _table(header, rows, left=3)


VARIANTS = {
    "log_odds": "log-odds, the article's rows",
    "share_same_rows": "share, the same rows",
    "share_all_rows": "share, with the dropped route-months",
}


def table_levels(d: Payload) -> str:
    rows = []
    for key in (c.key for c in TWO):
        for name, label in VARIANTS.items():
            block = d["in_levels"]["variants"][name]
            entry = block["by_covariance"][key]
            row = [d["meta"]["covariances"][key]["label"], label, f"{block['n_obs']:,}"]
            for hhi in rb.HHI:
                cell = entry["coefficients"][hhi]
                row += [_cell(cell), f"{cell['ratio']:.2f}"]
            row += [f"{entry['weak_kp_f']:.1f}", _p(entry["anderson_rubin"]["joint"]["p"])]
            rows.append(row)
    header = ["Inference choice", "Regressand and rows", "rows"]
    for hhi in rb.HHI:
        header += [f"`{hhi}`", "ratio"]
    return _table([*header, "Weak KP F", "AR p, both HHI"], rows, left=2)


PAGE_TABLES = {
    "ar_sets": table_sets,
    "instrument_subsets": table_subsets,
    "in_levels": table_levels,
}


def run(panel: Path | str | None = None, *, outdir: Path | None = None) -> Payload:
    """Write ``identification.json``; fill the page when the output goes to its committed place."""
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
