"""`flexible_controls.md` and the tables of the pilot's pages, from `flexible_controls.json`.

Every table is a function of the payload, so the report, the note and section 13
of Appendix E print the same digits.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from airline_delays.estimation.robustness_report import REGRESSAND, fill_page

Payload = dict[str, Any]

LEARNER = {
    "linear": "Linear controls",
    "least_squares": "Least squares, five folds",
    "trees": "Boosted trees, five folds",
    "forest": "Random forest, five folds",
}
SHORT = {"hac_4": "Newey-West, 4 lags", "route": "Clustered by route"}
NAMES = ("rthhi", "maxcthhi")


def _table(header: list[str], rows: list[list[str]], left: int = 1) -> str:
    align = ["---"] * left + ["---:"] * (len(header) - left)
    return "\n".join("| " + " | ".join(line) + " |" for line in [header, align, *rows])


def _cell(cell: Payload) -> str:
    return f"{cell['b']:.3f} [{cell['se']:.3f}]"


def _interval(cell: Payload) -> str:
    low, high = cell["ci95"]
    return f"{low:.3f} to {high:.3f}"


def _column(number: str, block: Payload) -> str:
    return f"3({number}) {REGRESSAND[block['regressand']]}"


def _verdict(passed: bool) -> str:
    return "passed" if passed else "not passed"


def switch_off(d: Payload) -> str:
    rows = []
    for number, block in d["switch_off"].items():
        for key, cells in block.items():
            for name in NAMES:
                for part, label in (("b", "coefficient"), ("se", "standard error")):
                    pair = cells[name][part]
                    rows.append(
                        [
                            f"3({number})",
                            SHORT[key],
                            f"`{name}`, {label}",
                            f"{pair['repository']:.6f}",
                            f"{pair['procedure']:.6f}",
                        ]
                    )
            pair = cells["weak_kp_f"]
            rows.append(
                [
                    f"3({number})",
                    SHORT[key],
                    "Weak KP F",
                    f"{pair['repository']:.6f}",
                    f"{pair['procedure']:.6f}",
                ]
            )
    header = ["Column", "Inference choice", "Quantity", "Linear column", "Procedure switched off"]
    return _table(header, rows, left=3)


def _simulation(gate: Payload) -> str:
    rows = []
    for learner, score in gate["by_learner"].items():
        for name in NAMES:
            cell = score["coefficients"][name]
            route, article = cell["route"], cell["hac_4"]
            rows.append(
                [
                    LEARNER[learner],
                    f"`{name}`",
                    f"{cell['true']:.3f}",
                    f"{route['median']:.3f}",
                    f"{route['sd']:.3f}",
                    f"{route['median_se']:.3f}",
                    f"{100 * route['right_sign']:.1f}%",
                    f"{100 * route['coverage']:.1f}%",
                    f"{100 * article['coverage']:.1f}%",
                    f"{score['median_weak_kp_f_route']:.1f}",
                ]
            )
    header = [
        "Controls",
        "Term",
        "True value",
        "Median estimate",
        "Spread (sd)",
        "Median standard error",
        "Right sign",
        "Coverage, by route",
        "Coverage, Newey-West",
        "Weak KP F",
    ]
    return _table(header, rows, left=2)


def gate_zero(d: Payload) -> str:
    return _simulation(d["gate_0"])


def gate_zero_levels(d: Payload) -> str:
    return _simulation(d["gate_0_levels"])


STRENGTH_HEADER = [
    "Controls",
    "Weak KP F, by route",
    "over the draws",
    "Weak KP F, Newey-West",
    "over the draws",
]


def _strength(block: Payload, learner: str) -> list[str]:
    """The first-stage F of one learner: clustered by route, then the article's choice."""
    cells = [LEARNER[learner]]
    for key in ("route", "hac_4"):
        if learner == "linear":
            cells += [f"{block[learner][key]:.2f}", "--"]
        else:
            cell = block[learner][key]
            cells += [f"{cell['median']:.2f}", f"{cell['min']:.2f} to {cell['max']:.2f}"]
    return cells


def gate_one(d: Payload) -> str:
    rows = [
        [_column(number, block), *_strength(block, learner)]
        for number, block in d["gate_1"]["columns"].items()
        for learner in LEARNER
    ]
    return _table(["Column", *STRENGTH_HEADER], rows, left=2)


def first_stage(d: Payload) -> str:
    """The first stage of the column the gate reads: the table of Appendix E, section 13."""
    block = d["gate_1"]["columns"][str(d["gate_1"]["read_on"]["column"])]
    return _table(STRENGTH_HEADER, [_strength(block, learner) for learner in LEARNER])


def estimates(d: Payload) -> str:
    if d["estimates"] is None:
        return "No estimate was made: the protocol asks for both gates to pass first."
    rows = []
    for number, block in d["estimates"].items():
        printed = block["published"]
        rows.append(
            [
                _column(number, block),
                "Published (the article)",
                "Newey-West",
                _cell(printed["rthhi"]),
                "--",
                _cell(printed["maxcthhi"]),
                "--",
                "--",
            ]
        )
        for learner, label in LEARNER.items():
            for key, short in SHORT.items():
                cells = block[learner][key]
                strength = block["weak_kp_f"][learner][key]
                rows.append(
                    [
                        _column(number, block),
                        label,
                        short,
                        _cell(cells["rthhi"]),
                        _interval(cells["rthhi"]),
                        _cell(cells["maxcthhi"]),
                        _interval(cells["maxcthhi"]),
                        f"{strength if learner == 'linear' else strength['median']:.1f}",
                    ]
                )
    header = [
        "Column",
        "Controls",
        "Standard errors",
        "`rthhi`",
        "95% interval",
        "`maxcthhi`",
        "95% interval",
        "Weak KP F",
    ]
    return _table(header, rows, left=3)


NOTE_TABLES: dict[str, Callable[[Payload], str]] = {
    "switch_off": switch_off,
    "gate_zero": gate_zero,
    "gate_zero_levels": gate_zero_levels,
    "gate_one": gate_one,
    "estimates": estimates,
}


APPENDIX_TABLES: dict[str, Callable[[Payload], str]] = {"flexible_controls": first_stage}


def fill_note(text: str, payload: Payload) -> str:
    """The note with every marked table replaced by the one the payload gives."""
    return fill_page(text, payload, NOTE_TABLES)


def fill_appendix(text: str, payload: Payload) -> str:
    """Appendix E with the table of its section 13 replaced by the one the payload gives."""
    return fill_page(text, payload, APPENDIX_TABLES)


def write_markdown(d: Payload) -> str:
    """`reports/replication/flexible_controls.md`."""
    zero, one = d["gate_0"], d["gate_1"]
    low, high = (f"{100 * value:.0f}%" for value in d["meta"]["coverage_band"])
    parts = [
        "# The two concentration terms with the controls entered flexibly",
        (
            "**[Extension]** None of this is in the article, whose controls enter linearly. The "
            "sample, the two endogenous regressors, the instruments, the fixed effects and the "
            "two-step GMM are the article's. Generated by `airline-delays flexible-controls` from "
            "the article's estimation panel; every number is in "
            "`reports/replication/flexible_controls.json`. The protocol and the reading are in "
            "`docs/notes/flexible-controls-2026-12-22.md`."
        ),
        (
            "`rthhi` is the concentration of the route and `maxcthhi` that of the more "
            "concentrated endpoint city. `3(2)` is Table 3, column (2). Cells with brackets are "
            "coefficient [standard error]. Weak KP F is the Kleibergen-Paap F of the first stage. "
            f"The controls are predicted out of fold, with {d['meta']['n_folds']} folds of routes "
            f"drawn {len(d['meta']['seeds'])} times; the median over the draws is shown."
        ),
        "## The procedure switched off",
        switch_off(d),
        f"## Gate 0, simulated panels: {_verdict(zero['passed'])}",
        (
            f"{zero['n_repetitions']} repetitions of column (2), with nonlinear functions of the "
            f"{zero['functions_of']}. The gate reads the two learners, the sign and the coverage by "
            f"route, which has to be between {low} and {high}. "
            f"The instruments' coefficients are multiplied by {zero['strength_factor']:.3f}."
        ),
        gate_zero(d),
        "## A second set of panels, outside the gate",
        (
            f"{d['gate_0_levels']['n_repetitions']} repetitions, with nonlinear functions of the "
            f"{d['gate_0_levels']['functions_of']}."
        ),
        gate_zero_levels(d),
        f"## Gate 1, first-stage strength: {_verdict(one['passed'])}",
        (
            f"Read on column ({one['read_on']['column']}), clustered by route: the median of each "
            "learner against the linear value."
        ),
        gate_one(d),
        "## Estimates",
        estimates(d),
    ]
    return "\n\n".join(parts) + "\n"
