"""Writes :mod:`airline_delays.theory.learning`: ``learning.json``, ``learning.md`` and one figure.

``airline-delays learning`` runs the whole grid. ``airline-delays learning
--render`` writes the page and the figure again from the committed JSON, with no
run. Everything in the JSON is deterministic but ``meta.run``, which records how
long the grid took and on how many processes.
"""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path
from typing import Any

import numpy as np

from airline_delays.theory import learning as lab
from airline_delays.theory.extensions_report import _frame, _table
from airline_delays.theory.run import REPORT_DIR
from airline_delays.theory.sapians_style import COLORS, save
from airline_delays.theory.unified_report import PARAMETERS

FIGURE = "figures/learning_carriers.svg"
#: The finding, which `tests/test_theory_learning.py` holds against the JSON.
TITLE = "Carriers that learn fly less than Cournot,\nwith patience and without it"
WORDS = {2: "Two carriers", 3: "Three carriers"}


def _round(value: Any) -> Any:
    """Six significant digits, through lists and dictionaries."""
    if isinstance(value, dict):
        return {key: _round(val) for key, val in value.items()}
    if isinstance(value, list | tuple):
        return [_round(val) for val in value]
    if isinstance(value, bool | np.bool_):
        return bool(value)
    if isinstance(value, float | np.floating):
        return float(f"{float(value):.6g}")
    return value


# ------------------------------------------------------------------ the payload
def _pooled(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """One (n, rho): the mean over the (a, b) grid and the spread of the cell means.

    A seed gives the same draws in every cell, so the interval is taken over the
    seeds, each seed being first averaged over the cells.
    """
    mean, low, high = lab.interval(np.mean([row["delta_by_seed"] for row in rows], axis=0))
    means = [row["delta_mean"] for row in rows]
    return {
        "carriers": rows[0]["carriers"],
        "rho": rows[0]["patience"],
        "mean": mean,
        "low": low,
        "high": high,
        "lowest_cell": min(means),
        "highest_cell": max(means),
        "cells_above_zero": sum(row["delta_low"] > 0 for row in rows),
        "cells_below_zero": sum(row["delta_high"] < 0 for row in rows),
        "cells": len(rows),
    }


def _reading(row: dict[str, Any], group: list[dict[str, Any]]) -> dict[str, Any]:
    level = lab.levels(row["carriers"])
    learned = float(np.mean([item["traffic_mean"] for item in group]))
    held = lab.held(row["carriers"], row["rho"])
    return {
        "carriers": row["carriers"],
        "rho": row["rho"],
        "cournot_traffic": level.cournot,
        "learned_traffic": learned,
        "held_traffic_D5": held,
        "joint_optimum_traffic": level.joint,
        "index_of_the_learned": row["mean"],
        "index_of_the_held": level.index(held),
        "cournot_delay": lab.delay_of(level.cournot),
        "learned_delay": lab.delay_of(learned),
        "airport_concentration": float(np.mean([item["concentration_mean"] for item in group])),
        "one_over_n": 1 / row["carriers"],
    }


def assemble(results: list[dict[str, Any]], run: dict[str, Any]) -> dict[str, Any]:
    """The ``learning.json`` payload from what :func:`learning.run_grid` returned."""
    groups: dict[tuple[int, float], list[dict[str, Any]]] = {}
    for row in results:
        groups.setdefault((row["carriers"], row["patience"]), []).append(row)
    pooled = [_pooled(group) for group in groups.values()]
    tested = [row for row in results if row["patience"] > 0]
    above = sum(row["delta_low"] > 0 for row in tested)
    below = sum(row["delta_high"] < 0 for row in tested)
    first = [lab.best_responses(carriers) for carriers in lab.CARRIERS]
    gate_0 = {"passes": all(row["passes"] for row in first), "tolerance": lab.TOLERANCE}
    payload: dict[str, Any] = {
        "meta": {
            "generated_by": "airline-delays learning",
            "status": "Extension: beyond the article, which contains none of it. Simulated at "
            "round numbers, not calibrated, not estimated, and not a test of the article.",
            "run": run,
        },
        "design": {
            "parameters": {str(key): float(val) for key, val in PARAMETERS.items()},
            "levels_of_flights": lab.LEVELS,
            "margin": lab.MARGIN,
            "learning_rates": list(lab.RATES),
            "exploratory_visits_per_cell": list(lab.VISITS),
            "discount_factors": list(lab.PATIENCE),
            "carriers": list(lab.CARRIERS),
            "window": lab.WINDOW,
            "cap_in_units_of_one_over_b": lab.CAP_DECAYS,
            "seeds": list(lab.SEEDS),
        },
        "gate_0": {**gate_0, "dynamics": first},
        "gate_1": {
            "passes": above == len(tested) or below == len(tested),
            "cells_tested": len(tested),
            "cells_above_zero": above,
            "cells_below_zero": below,
            "cells_with_zero_inside": len(tested) - above - below,
            "lowest_cell_mean": min(row["delta_mean"] for row in tested),
            "highest_cell_mean": max(row["delta_mean"] for row in tested),
        },
        "one_period_game_on_the_grid": [lab.equilibria_on_the_grid(n) for n in lab.CARRIERS],
        "index": pooled,
        "traffic": [
            _reading(row, group) for row, group in zip(pooled, groups.values(), strict=True)
        ],
        "convergence": {
            "runs": len(results) * len(lab.SEEDS),
            "share_at_the_cap": float(np.mean([row["share_at_the_cap"] for row in results])),
            "largest_share_of_a_cell": max(row["share_at_the_cap"] for row in results),
            "cells_with_a_run_at_the_cap": sum(row["share_at_the_cap"] > 0 for row in results),
        },
        "cells": [
            {
                **{k: v for k, v in row.items() if not k.endswith(("_by_seed", "_seconds"))},
                "first_runs_traffic": row["traffic_by_seed"][: lab.KEPT_RUNS],
            }
            for row in results
        ],
    }
    payload["after_the_fact"] = after_the_fact(payload["cells"])
    return _round(payload)


def after_the_fact(cells: list[dict[str, Any]]) -> dict[str, Any]:
    """Two readings of the cells that the protocol did not fix. They change no gate.

    ``by_exploration`` averages the cells over the learning rates.
    ``against_the_control`` takes from each cell the cell with the same carriers,
    learning rate and exploration at rho = 0. The two share their random draws, so
    the half-width used is the sum of the two, which bounds it for any correlation.
    """
    find = {(c["carriers"], c["patience"], c["rate"], c["visits"]): c for c in cells}

    def mean(carriers: int, rho: float, visits: float) -> float:
        rows = [find[carriers, rho, rate, visits]["delta_mean"] for rate in lab.RATES]
        return float(np.mean(rows))

    def gaps(carriers: int, rho: float) -> dict[str, Any]:
        found = []
        for rate in lab.RATES:
            for visits in lab.VISITS:
                cell, zero = find[carriers, rho, rate, visits], find[carriers, 0.0, rate, visits]
                half = sum(c["delta_high"] - c["delta_mean"] for c in (cell, zero))
                found.append((cell["delta_mean"] - zero["delta_mean"], half))
        return {
            "carriers": carriers,
            "rho": rho,
            "mean_gap": float(np.mean([gap for gap, _ in found])),
            "lowest_gap": min(gap for gap, _ in found),
            "highest_gap": max(gap for gap, _ in found),
            "cells_above_the_control": sum(gap > half for gap, half in found),
            "cells_below_the_control": sum(gap < -half for gap, half in found),
            "cells": len(found),
        }

    return _round(
        {
            "against_the_control": [
                gaps(carriers, rho) for carriers in lab.CARRIERS for rho in lab.PATIENCE if rho > 0
            ],
            "by_exploration": [
                {
                    "carriers": carriers,
                    "visits": visits,
                    **{f"rho = {rho:g}": mean(carriers, rho, visits) for rho in lab.PATIENCE},
                }
                for carriers in lab.CARRIERS
                for visits in lab.VISITS
            ],
        }
    )


# -------------------------------------------------------------------- the figure
def draw(payload: dict[str, Any], path: Path) -> None:
    fig, axes = _frame(
        TITLE,
        "Coordination index of learned traffic: 0 is one-period Cournot, 1 is the joint optimum.",
        "Dots: the nine cells of learning rate and exploration, each a mean over "
        f"{len(payload['design']['seeds'])} seeds. Band: from the lowest to the highest cell. "
        "The upper line is the fewest flights that can be held at that patience (check "
        "D5-airport). Simulated at round numbers, not calibrated and not estimated.",
    )
    fine = np.linspace(0, 0.99, 100)
    for ax, carriers in zip(axes, lab.CARRIERS, strict=True):
        level = lab.levels(carriers)
        rows = [row for row in payload["index"] if row["carriers"] == carriers]
        rho = [row["rho"] for row in rows]
        ax.axhline(0, color=COLORS["muted_light"], linewidth=0.9)
        held = [level.index(lab.held(carriers, round(float(x), 4))) for x in fine]
        ax.plot(fine, held, color=COLORS["blue"], linestyle="--", linewidth=1.2)
        ax.fill_between(
            rho,
            [row["lowest_cell"] for row in rows],
            [row["highest_cell"] for row in rows],
            color=COLORS["terracotta"],
            alpha=0.18,
            linewidth=0,
        )
        ax.plot(rho, [row["mean"] for row in rows], color=COLORS["terracotta"], marker="o")
        dots = [cell for cell in payload["cells"] if cell["carriers"] == carriers]
        ax.plot(
            [cell["patience"] for cell in dots],
            [cell["delta_mean"] for cell in dots],
            linestyle="none",
            marker="o",
            markersize=2.2,
            color=COLORS["dark"],
            alpha=0.6,
        )
        ax.text(
            0.98, 1.03, "can be held", fontsize=7.5, fontweight="bold", color=COLORS["blue"],
            ha="right", va="bottom",
        )  # fmt: skip
        ax.text(
            0.98, rows[-1]["lowest_cell"] - 0.05, "learned", fontsize=7.5, fontweight="bold",
            color=COLORS["terracotta"], ha="right", va="top",
        )  # fmt: skip
        ax.set_xlim(-0.03, 1)
        ax.set_ylim(-0.15, 1.15)
        ax.set_xlabel("Weight of the next period, rho")
        ax.set_title(WORDS[carriers], loc="left", fontsize=8.5, pad=6)
    axes[0].set_ylabel("Coordination index")
    save(fig, path)


# ------------------------------------------------------------------ the markdown
def _yes(value: bool) -> str:
    return "passes" if value else "does not pass"


def tables(payload: dict[str, Any]) -> dict[str, list[str]]:
    """The tables the note carries, as the lines the report writes."""
    cells = [
        {
            "n": row["carriers"],
            "rho": row["patience"],
            "a": row["rate"],
            "visits": row["visits"],
            "b": row["b"],
            "index": row["delta_mean"],
            "low": row["delta_low"],
            "high": row["delta_high"],
            "sd over seeds": row["delta_sd"],
            "share at the cap": row["share_at_the_cap"],
            "median periods": f"{row['median_periods']:.0f}",
        }
        for row in payload["cells"]
    ]
    return {
        "gate_0": _table(
            [{**row, "passes": _yes(row["passes"])} for row in payload["gate_0"]["dynamics"]]
        ),
        "index": _table(payload["index"]),
        "traffic": _table(payload["traffic"]),
        "grid_game": _table(payload["one_period_game_on_the_grid"]),
        "against_the_control": _table(payload["after_the_fact"]["against_the_control"]),
        "by_exploration": _table(payload["after_the_fact"]["by_exploration"]),
        "convergence": _table([payload["convergence"]]),
        "run": _table([payload["meta"]["run"]]),
        "cells": _table(cells),
    }


def write_markdown(payload: dict[str, Any]) -> str:
    meta, design, shown = payload["meta"], payload["design"], tables(payload)
    gate = payload["gate_1"]
    given = ", ".join(f"{key} = {val:g}" for key, val in design["parameters"].items())
    seeds = design["seeds"]
    lines = [
        "# Carriers that learn: the pilot on the airport stage",
        "",
        f"{meta['status']} Generated by `{meta['generated_by']}`; do not edit.",
        "",
        "The protocol, its gates and the reading are `docs/notes/learning-carriers-2026-12-22.md`.",
        "",
        f"Round numbers: {given}.",
        "",
        f"Seeds: the {len(seeds)} integers from {seeds[0]} to {seeds[-1]}, the same in every cell.",
        "",
        f"![The coordination index against patience]({FIGURE})",
        "",
        "## Gate 0: best-response dynamics",
        "",
        f"The gate {_yes(payload['gate_0']['passes'])}.",
        "",
        *shown["gate_0"],
        "## Gate 1: one sign over the grid",
        "",
        (
            f"The gate {_yes(gate['passes'])}. Cells with rho above zero: {gate['cells_tested']}. "
            f"Interval above zero: {gate['cells_above_zero']}. Interval below zero: "
            f"{gate['cells_below_zero']}. Zero inside the interval: {gate['cells_with_zero_inside']}. "
            f"Cell means run from {gate['lowest_cell_mean']:g} to {gate['highest_cell_mean']:g}."
        ),
        "",
        "## The coordination index by carriers and patience",
        "",
        (
            "0 is one-period Cournot and 1 is the joint optimum. The mean is over the (a, b) grid, "
            "the interval is over the seeds, and rho = 0 is the control."
        ),
        "",
        *shown["index"],
        "## Learned traffic beside the closed forms",
        "",
        *shown["traffic"],
        "## The one-period game on the grid of flights",
        "",
        "The index of its equilibria, which is what an index near zero is read against.",
        "",
        *shown["grid_game"],
        "## Against the control",
        "",
        (
            "Not in the protocol, and no gate reads it. Each cell less the cell with the same learning "
            "rate and exploration at rho = 0. A cell counts as above or below when the gap exceeds the "
            "two half-widths added."
        ),
        "",
        *shown["against_the_control"],
        "The index by exploratory visits per cell, over the three learning rates.",
        "",
        *shown["by_exploration"],
        "## Convergence",
        "",
        *shown["convergence"],
        "## The run",
        "",
        "Minutes on the clock, minutes of processor summed over the processes, and processes.",
        "",
        *shown["run"],
        "",
        "## Every cell",
        "",
        *shown["cells"],
    ]
    return "\n".join(lines).rstrip() + "\n"


# -------------------------------------------------------------------------- run
def write(payload: dict[str, Any], outdir: Path) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    draw(payload, outdir / FIGURE)
    text = json.dumps(payload, indent=1, ensure_ascii=False) + "\n"
    (outdir / "learning.json").write_text(text, encoding="utf-8")
    (outdir / "learning.md").write_text(write_markdown(payload), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Carriers that learn at the airport stage")
    parser.add_argument("--outdir", default=None, help=f"where to write (default: {REPORT_DIR})")
    parser.add_argument("--workers", type=int, default=os.cpu_count(), help="processes")
    parser.add_argument(
        "--render", action="store_true", help="write the page and the figure from the JSON, no run"
    )
    args = parser.parse_args(argv)
    outdir = Path(args.outdir) if args.outdir else REPORT_DIR
    if args.render:
        payload = json.loads((outdir / "learning.json").read_text(encoding="utf-8"))
        payload["after_the_fact"] = after_the_fact(payload["cells"])
    else:
        started = time.perf_counter()
        for carriers in lab.CARRIERS:
            if not lab.best_responses(carriers)["passes"]:
                raise RuntimeError(f"gate 0 does not hold for {carriers} carriers")
        results = lab.run_grid(workers=args.workers)
        minutes = (time.perf_counter() - started) / 60
        spent = sum(row["cpu_seconds"] for row in results) / 60
        payload = assemble(
            results, {"minutes": minutes, "processor_minutes": spent, "processes": args.workers}
        )
    write(payload, outdir)
    gate, ends = payload["gate_1"], payload["convergence"]
    print(
        f"learning: gate 0 {_yes(payload['gate_0']['passes'])}; gate 1 {_yes(gate['passes'])} "
        f"({gate['cells_above_zero']} of {gate['cells_tested']} cells above zero); "
        f"{ends['share_at_the_cap']:.2%} of {ends['runs']} runs at the cap; "
        f"{payload['meta']['run']['minutes']:.1f} minutes; wrote learning.json, learning.md"
    )
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
