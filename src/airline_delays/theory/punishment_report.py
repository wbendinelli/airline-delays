"""Writes :mod:`airline_delays.theory.punishment`: ``punishment.json``, ``punishment.md``, one figure.

``airline-delays punishment`` runs the learners of the first pilot again and
reads their answers to a carrier that leaves. ``airline-delays punishment
--render`` writes the page and the figure again from the committed JSON, with no
run, and copies the tables into the note between its markers. Everything in the
JSON is deterministic but ``meta.run``.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import time
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np

from airline_delays.theory import learning as lab
from airline_delays.theory import punishment as pun
from airline_delays.theory.extensions_report import _table
from airline_delays.theory.learning_report import WORDS, _round, _yes
from airline_delays.theory.run import REPORT_DIR
from airline_delays.theory.sapians_style import COLORS, apply, footnote, save

FIGURE = "figures/learning_punishment.svg"
NOTE = "docs/notes/learning-punishment-2026-12-22.md"
#: The finding, which `tests/test_theory_punishment.py` holds against the JSON.
TITLE = "Rivals add flights after a carrier leaves, but not in the control"
SHADES = (COLORS["muted_light"], COLORS["blue"], COLORS["sage"], COLORS["terracotta"])
LINES = ("s", "s_less_control", "r", "r_less_control")


# ------------------------------------------------------------------ the payload
def _name(cell: lab.Cell) -> dict[str, Any]:
    return {
        "carriers": cell.carriers,
        "rho": cell.patience,
        "rate": cell.rate,
        "visits": cell.visits,
    }


def _numbers(values: np.ndarray) -> list[float | None]:
    return [None if np.isnan(value) else float(value) for value in values]


def _cell(
    reading: pun.Reading, control: pun.Reading | None, seeds: Sequence[int]
) -> dict[str, Any]:
    capped = [int(seed) for seed, at in zip(seeds, reading.capped, strict=True) if at]
    row: dict[str, Any] = {**_name(reading.cell), "counts": pun.counts([reading])}
    if control is None:
        row["s"] = pun.spread(np.where(reading.capped, np.nan, reading.s))
        row["r_at"] = [
            {"delta": rho, **pun.spread(np.where(reading.capped, np.nan, reading.valued_at(rho)))}
            for rho in pun.DISCOUNTS
        ]
        gains = {f"r at {rho:g}": _numbers(reading.valued_at(rho)) for rho in pun.DISCOUNTS}
    else:
        rho = reading.cell.patience
        row |= pun.lines(reading, control)
        row["put_back"] = pun.lines(reading, control, put_back=True)
        gains = {f"r at {rho:g}": _numbers(reading.valued_at(rho))}
    row["by_seed"] = {"seeds_at_the_cap": capped, "s": _numbers(reading.s), **gains}
    return row


def _by_patience(readings: list[pun.Reading]) -> tuple[list[Any], list[Any], list[Any]]:
    """The pooled readings, the counts and the paths, for each (n, rho)."""
    rows, behind, drawn = [], [], []
    for carriers in lab.CARRIERS:
        groups = {
            rho: [x for x in readings if (x.cell.carriers, x.cell.patience) == (carriers, rho)]
            for rho in lab.PATIENCE
        }
        for rho, group in groups.items():
            for delta in [rho] if rho else pun.DISCOUNTS:
                found = pun.pooled(group, groups[0.0], delta)
                rows.append({"carriers": carriers, "rho": rho, "delta": delta, **found})
            behind.append({"carriers": carriers, "rho": rho, **pun.counts(group)})
            means = [found for found in map(pun.paths, group) if found]
            for who in ("deviator", "rivals"):
                path = np.mean([found[who] for found in means], axis=0).tolist() if means else []
                drawn.append({"carriers": carriers, "rho": rho, "who": who, "flights": path})
    return rows, behind, drawn


def assemble(
    learned: list[pun.Learned], first_pilot: list[dict[str, Any]], run: dict[str, Any]
) -> dict[str, Any]:
    """The ``punishment.json`` payload. Nothing is read unless gates 0 and R hold."""
    zero = [pun.gate_0(carriers) for carriers in lab.CARRIERS]
    same = pun.gate_r(learned, first_pilot, _round)
    if not (all(row["passes"] for row in zero) and same["passes"]):
        raise RuntimeError(f"nothing is read: gate 0 {zero}; gate R {same}")
    readings = [pun.read(item) for item in learned]
    find = {reading.cell: reading for reading in readings}
    cells = [
        _cell(
            reading,
            find[pun.control_of(reading.cell)] if reading.cell.patience else None,
            item.seeds,
        )
        for reading, item in zip(readings, learned, strict=True)
    ]
    tested = [row for row in cells if row["rho"] > 0]
    back = [row["put_back"] for row in tested]
    gates = {
        "gate_1": pun.gate(tested, "s", "s_less_control"),
        "gate_2": pun.gate(tested, "r", "r_less_control"),
    }
    page = gates["gate_1"]["passes"] and gates["gate_2"]["passes"]
    rows, behind, drawn = _by_patience(readings)
    payload = {
        "meta": {
            "generated_by": "airline-delays punishment",
            "status": "Extension: beyond the article, which contains none of it. Simulated at "
            "round numbers, not calibrated, not estimated, and not a test of the article.",
            "run": run,
        },
        "design": {
            "learners": "those of reports/theory/learning.json",
            "seeds": list(learned[0].seeds),
            "horizon": pun.HORIZON,
            "discount_factors": list(pun.DISCOUNTS),
            "fewest_seeds": pun.FEWEST_SEEDS,
        },
        "gate_0": {"passes": True, "tolerance": pun.TOLERANCE_0, "policies": zero},
        "gate_r": same,
        **gates,
        "decision": {
            "gate_1": gates["gate_1"]["passes"],
            "gate_2": gates["gate_2"]["passes"],
            "delivers": "one page" if page else "one paragraph",
        },
        "put_back": {
            "gate_1": pun.gate(back, "s", "s_less_control"),
            "gate_2": pun.gate(back, "r", "r_less_control"),
        },
        "counts": pun.counts(readings),
        "by_patience": rows,
        "counts_by_patience": behind,
        "paths": drawn,
        "cells": cells,
    }
    payload = _round(payload)
    payload["after_the_fact"] = after_the_fact(payload["cells"])
    return payload


def after_the_fact(cells: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The middle of ``r`` over the runs, which the protocol did not ask for. No gate reads it.

    ``r`` divides by what period 0 earned, so a small gain makes it large, of
    either sign, and a mean follows the largest. The runs are those of the nine
    cells of a (n, rho) that did not stop at the cap.
    """

    def middle(carriers: int, rho: float, delta: float) -> dict[str, Any]:
        found = [
            value
            for cell in cells
            if (cell["carriers"], cell["rho"]) == (carriers, rho)
            for seed, value in enumerate(cell["by_seed"][f"r at {delta:g}"])
            if value is not None and seed not in cell["by_seed"]["seeds_at_the_cap"]
        ]
        return {
            "runs": len(found),
            "median_r": float(np.median(found)),
            "share_below_zero": float(np.mean(np.array(found) < 0)),
        }

    rows = []
    for carriers in lab.CARRIERS:
        for rho in pun.DISCOUNTS:
            control = {f"control_{k}": v for k, v in middle(carriers, 0.0, rho).items()}
            rows.append({"carriers": carriers, "rho": rho, **middle(carriers, rho, rho), **control})
    return _round(rows)


# -------------------------------------------------------------------- the figure
def draw(payload: dict[str, Any], path: Path) -> None:
    apply()
    fig, axes = plt.subplots(2, 2, figsize=(6.8, 6.0), sharex=True, sharey="row")
    fig.subplots_adjust(left=0.11, right=0.89, top=0.83, bottom=0.19, wspace=0.12, hspace=0.24)
    fig.text(0.11, 0.975, TITLE, fontsize=11, fontweight="bold", color=COLORS["dark"], va="top")
    fig.text(
        0.11,
        0.93,
        "Flights less the undisturbed path, by the weight rho of the next period. The carrier "
        "leaves in period 0.",
        fontsize=8,
        color=COLORS["muted"],
        va="top",
    )
    find = {(row["carriers"], row["rho"], row["who"]): row["flights"] for row in payload["paths"]}
    for column, carriers in enumerate(lab.CARRIERS):
        for ax, who in zip(axes[:, column], ("deviator", "rivals"), strict=True):
            ax.axhline(0, color=COLORS["muted_light"], linewidth=0.9)
            for rho, color in zip(lab.PATIENCE, SHADES, strict=True):
                flights = find[carriers, rho, who]
                ax.plot(
                    range(len(flights)), flights, color=color, marker="o", markersize=2.6,
                    linewidth=1.3, label=f"rho = {rho:g}",
                )  # fmt: skip
            name = "the deviator" if who == "deviator" else "a rival, on average"
            ax.set_title(f"{WORDS[carriers]}: {name}", loc="left", fontsize=8.5, pad=6)
    for ax in axes[1]:
        ax.set_xlabel("Periods after the carrier leaves")
        ax.set_xticks(range(0, pun.SHOWN, 2))
    for ax in axes[:, 0]:
        ax.set_ylabel("Flights, difference")
    axes[0, 1].legend(loc="upper right")
    footnote(
        fig,
        "Means over the read deviations of a run, then over the runs of a cell that did not stop at "
        "the cap, then over the nine cells of learning rate and exploration. rho = 0 is the "
        "control. The two rows have different scales. Simulated at round numbers, not calibrated "
        "and not estimated.",
    )
    save(fig, path)


# ------------------------------------------------------------------ the markdown
def _show(rows: list[dict[str, Any]]) -> list[str]:
    """A table, with ``--`` for an empty cell and words for true and false."""

    def said(value: Any) -> Any:
        if isinstance(value, bool):
            return "yes" if value else "no"
        return "--" if value is None or value == "" else value

    return _table([{key: said(value) for key, value in row.items()} for row in rows])


def _span(row: dict[str, Any] | None, name: str) -> dict[str, Any]:
    row = row or {}
    return {name: row.get("mean"), f"{name} low": row.get("low"), f"{name} high": row.get("high")}


def _where(row: dict[str, Any]) -> dict[str, Any]:
    return {"n": row["carriers"], "rho": row["rho"], "a": row["rate"], "visits": row["visits"]}


def _gate_rows(payload: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for number in (1, 2):
        for part in (1, 2):
            found = payload[f"gate_{number}"][f"line_{part}"]
            rows.append({"gate": number, "line": part, **found})
    return [{**row, "reads": row["reads"].replace("_", " ")} for row in rows]


def _passing(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Cells that pass each line, by carriers and patience."""
    rows = []
    for carriers in lab.CARRIERS:
        for rho in pun.DISCOUNTS:
            group = [c for c in payload["cells"] if (c["carriers"], c["rho"]) == (carriers, rho)]
            passed = {key: sum(c[key]["passes"] for c in group) for key in LINES}
            rows.append({"carriers": carriers, "rho": rho, **passed, "cells": len(group)})
    return rows


def tables(payload: dict[str, Any]) -> dict[str, list[str]]:
    """The tables the note carries, as the lines the report writes."""
    pooled = payload["by_patience"]
    find = {(c["carriers"], c["rho"], c["rate"], c["visits"]): c for c in payload["cells"]}
    tested = [c for c in payload["cells"] if c["rho"] > 0]

    def control(cell: dict[str, Any]) -> dict[str, Any]:
        rows = find[cell["carriers"], 0.0, cell["rate"], cell["visits"]]["r_at"]
        return next(row for row in rows if row["delta"] == cell["rho"])

    return {
        "gate_0": _show(payload["gate_0"]["policies"]),
        "gate_r": _show([payload["gate_r"]]),
        "gates": _show(_gate_rows(payload)),
        "passing": _show(_passing(payload)),
        "put_back": _show(_gate_rows(payload["put_back"])),
        "answers": _show(
            [
                {
                    "carriers": row["carriers"],
                    "rho": row["rho"],
                    **_span(row["s"], "s"),
                    **_span(row.get("s_less_control"), "less control"),
                }
                for row in pooled
                if row["rho"] > 0 or row["delta"] == pun.DISCOUNTS[0]
            ]
        ),
        "gains": _show(
            [
                {
                    "carriers": row["carriers"],
                    "rho": row["rho"],
                    "delta": row["delta"],
                    **_span(row["r"], "r"),
                    **_span(row.get("r_less_control"), "less control"),
                }
                for row in pooled
            ]
        ),
        "deviations": _show(
            [
                {
                    key: row[key]
                    for key in (
                        "carriers",
                        "rho",
                        "runs",
                        "runs_at_the_cap",
                        "runs_with_a_number",
                        "carriers_tried",
                        "no_reason_to_leave",
                        "fewer_flights",
                        "read",
                    )
                }
                for row in payload["counts_by_patience"]
            ]
        ),
        "what_follows": _show(
            [
                {
                    key: row[key]
                    for key in (
                        "carriers",
                        "rho",
                        "read",
                        "share_first_value_answers",
                        "share_with_one_such_rival",
                        "share_that_come_back",
                        "median_period_of_return",
                    )
                }
                for row in payload["counts_by_patience"]
            ]
        ),
        "after_the_fact": _show(payload["after_the_fact"]),
        "run": _show([payload["meta"]["run"]]),
        "cells_s": _show(
            [
                {
                    **_where(c),
                    "seeds": c["s"]["seeds"],
                    **_span(c["s"], "s"),
                    "line 1": c["s"].get("passes"),
                    "pairs": c.get("s_less_control", {}).get("seeds"),
                    **_span(c.get("s_less_control"), "less control"),
                    "line 2": c.get("s_less_control", {}).get("passes"),
                }
                for c in payload["cells"]
            ]
        ),
        "cells_r": _show(
            [
                {
                    **_where(c),
                    "seeds": c["r"]["seeds"],
                    **_span(c["r"], "r"),
                    "line 1": c["r"]["passes"],
                    "control seeds": control(c)["seeds"],
                    **_span(control(c), "control r"),
                    "pairs": c["r_less_control"]["seeds"],
                    **_span(c["r_less_control"], "less control"),
                    "line 2": c["r_less_control"]["passes"],
                }
                for c in tested
            ]
        ),
        "cells_counts": _show([{**_where(c), **c["counts"]} for c in payload["cells"]]),
    }


def write_markdown(payload: dict[str, Any]) -> str:
    meta, design, shown = payload["meta"], payload["design"], tables(payload)
    seeds, fewest = design["seeds"], design["fewest_seeds"]
    ends = payload["decision"]
    lines = [
        "# Carriers that learn: the pilot on answers to a carrier that leaves",
        "",
        f"{meta['status']} Generated by `{meta['generated_by']}`; do not edit.",
        "",
        f"The protocol, its gates and the reading are `{NOTE}`.",
        "",
        (
            f"The learners are those of `reports/theory/learning.md`. Seeds: the {len(seeds)} "
            f"integers from {seeds[0]} to {seeds[-1]}. Each path has {design['horizon']} periods."
        ),
        "",
        (
            "`s` is the flights the rivals add in period 1, per flight the deviator added in period "
            "0. `r` is the discounted gain of leaving, per unit of what period 0 earned."
        ),
        "",
        f"![Flights after a carrier leaves]({FIGURE})",
        "",
        "## The decision",
        "",
        (
            f"Gate 1 {_yes(ends['gate_1'])}. Gate 2 {_yes(ends['gate_2'])}. By the rule of the "
            f"protocol the pilot delivers {ends['delivers']}."
        ),
        "",
        "## Gate 0: policies whose answer is known",
        "",
        f"The gate {_yes(payload['gate_0']['passes'])}.",
        "",
        *shown["gate_0"],
        "## Gate R: the same learners",
        "",
        f"The gate {_yes(payload['gate_r']['passes'])}.",
        "",
        *shown["gate_r"],
        "## Gates 1 and 2",
        "",
        (
            "Each line is read in every cell with rho above zero. A cell passes a line when the mean "
            f"has the sign asked for, its interval excludes zero and at least {fewest} seeds give a "
            "number. Gate 1 asks for a positive sign and gate 2 for a negative one."
        ),
        "",
        *shown["gates"],
        "Cells that pass each line, by carriers and patience.",
        "",
        *shown["passing"],
        "The same lines with the runs at the cap put back: a reading, not a gate.",
        "",
        *shown["put_back"],
        "## The answer of the rivals",
        "",
        (
            "Each seed is averaged over the nine cells of learning rate and exploration in which it "
            "gives a number. The interval is over the seeds."
        ),
        "",
        *shown["answers"],
        "## The net gain of leaving",
        "",
        "The control has one row for each discount factor it is set beside.",
        "",
        *shown["gains"],
        "## Added after the fact",
        "",
        (
            "Not in the protocol, and no gate reads it. The median of `r` over the runs, and the "
            "share of runs with `r` below zero, at the discount factor of the row."
        ),
        "",
        *shown["after_the_fact"],
        "## The deviations behind the numbers",
        "",
        "Runs at the cap are counted and set aside. Every carrier of the other runs is tried.",
        "",
        *shown["deviations"],
        (
            "Shares of the read deviations. In the first share every rival plays in period 1 the "
            "action of the first values; in the second at least one does."
        ),
        "",
        *shown["what_follows"],
        "## The run",
        "",
        *shown["run"],
        "## Every cell: the answer",
        "",
        *shown["cells_s"],
        "## Every cell: the net gain",
        "",
        *shown["cells_r"],
        "## Every cell: the counts",
        "",
        *shown["cells_counts"],
    ]
    return "\n".join(lines).rstrip() + "\n"


def fill_note(page: str, payload: dict[str, Any]) -> str:
    """The note with each table between its markers written again from the payload."""
    shown = tables(payload)

    def table(match: re.Match[str]) -> str:
        body = "\n".join(shown[match["key"]]).strip()
        return f"{match['open']}\n\n{body}\n\n<!-- end -->"

    return re.sub(
        r"(?P<open><!-- table: (?P<key>\w+) -->).*?<!-- end -->", table, page, flags=re.DOTALL
    )


# -------------------------------------------------------------------------- run
def _dump(payload: dict[str, Any]) -> str:
    """Indented JSON, with each list of numbers on one line."""
    text = json.dumps(payload, indent=1, ensure_ascii=False)
    return (
        re.sub(
            r"\[\s+((?:-?\d[\d.e+-]*|null)(?:,\s+(?:-?\d[\d.e+-]*|null))*)\s+\]",
            lambda match: "[" + re.sub(r"\s+", " ", match[1]) + "]",
            text,
        )
        + "\n"
    )


def write(payload: dict[str, Any], outdir: Path) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "punishment.json").write_text(_dump(payload), encoding="utf-8")
    (outdir / "punishment.md").write_text(write_markdown(payload), encoding="utf-8")
    draw(payload, outdir / FIGURE)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Is a carrier that leaves answered?")
    parser.add_argument("--outdir", default=None, help=f"where to write (default: {REPORT_DIR})")
    parser.add_argument("--workers", type=int, default=os.cpu_count(), help="processes")
    parser.add_argument(
        "--render",
        action="store_true",
        help="write the page, the figure and the tables of the note from the JSON, no run",
    )
    args = parser.parse_args(argv)
    outdir = Path(args.outdir) if args.outdir else REPORT_DIR
    if args.render:
        payload = json.loads((outdir / "punishment.json").read_text(encoding="utf-8"))
        payload["after_the_fact"] = after_the_fact(payload["cells"])
    else:
        started = time.perf_counter()
        if not all(pun.gate_0(carriers)["passes"] for carriers in lab.CARRIERS):
            raise RuntimeError("gate 0 does not hold")
        first = json.loads((REPORT_DIR / "learning.json").read_text(encoding="utf-8"))["cells"]
        learned = pun.run_grid(workers=args.workers)
        minutes = (time.perf_counter() - started) / 60
        spent = sum(item.seconds for item in learned) / 60
        payload = assemble(
            learned,
            first,
            {"minutes": minutes, "processor_minutes": spent, "processes": args.workers},
        )
    write(payload, outdir)
    note = REPORT_DIR.parents[1] / NOTE
    if outdir == REPORT_DIR and note.exists():
        page = note.read_text(encoding="utf-8")
        note.write_text(fill_note(page, payload), encoding="utf-8")
    ends = payload["decision"]
    print(
        f"punishment: gate 1 {_yes(ends['gate_1'])}; gate 2 {_yes(ends['gate_2'])}; delivers "
        f"{ends['delivers']}; {payload['meta']['run']['minutes']:.1f} minutes; wrote "
        "punishment.json, punishment.md"
    )
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
