"""`robustness.md` and the tables of Appendix E, rendered from `robustness.json`.

Every table is a function of the payload. :func:`fill_page` writes the ones in
:data:`PAGE_TABLES` between the markers of the study page, so the page and the
report print the same digits.
"""

from __future__ import annotations

import csv
import re
from collections.abc import Callable, Mapping
from functools import cache
from typing import Any

from airline_delays import paths
from airline_delays.estimation.specification import COEF_LABEL

HEAD = {"rthhi": "`rthhi`", "maxcthhi": "`maxcthhi`", "lcc": "`lcc`", "maxalccfu": "`maxalccfu`"}
REGRESSAND = {
    "fsc_oddsarr": "ODDS",
    "fsc_minsarr": "MINS",
    "fsc_minsp15arr": "MINS > 15",
    "fsc_oddsdep": "ODDSD",
    "fsc_minsdep": "MINSD",
    "fsc_minsp15dep": "MINSD > 15",
}
Payload = dict[str, Any]


@cache
def _city_names() -> dict[str, str]:
    with (paths.EXTERNAL / "nodes.csv").open(encoding="utf-8") as handle:
        return {row["node"]: row["city"] for row in csv.DictReader(handle)}


def route_name(od: str, joiner: str = " to ") -> str:
    """``SBBV-SBEG`` as city names."""
    return joiner.join(_city_names().get(node, node) for node in od.split("-"))


def _cell(cell: dict[str, Any] | None) -> str:
    if cell is None:
        return "n/a"
    stars = r"\*" * cell["stars"]
    return f"{cell['b']:.3f} [{cell['se']:.3f}]" + (f" {stars}" if stars else "")


def _p(value: float) -> str:
    return "<0.001" if value < 0.001 else f"{value:.3f}"


def _table(header: list[str], rows: list[list[str]], left: int = 1) -> str:
    align = ["---"] * left + ["---:"] * (len(header) - left)
    lines = [header, align, *rows]
    return "\n".join("| " + " | ".join(line) + " |" for line in lines)


def _labels(d: Payload) -> dict[str, str]:
    return {key: value["label"] for key, value in d["meta"]["covariances"].items()}


def _column_label(table: str, column: str, block: Payload) -> str:
    return f"{table[-1]}({column}) {REGRESSAND[block['regressand']]}"


def _estimates(d: Payload, cells: list[tuple[str, str]], field: str = "coefficients") -> str:
    rows = []
    for table, column in cells:
        block = d["inference"][table][column]
        for key, label in _labels(d).items():
            entry = block["by_covariance"][key]
            rows.append(
                [
                    _column_label(table, column, block),
                    label,
                    *(_cell(entry[field].get(name)) for name in HEAD),
                    str(block["zero_rows"]),
                    f"{entry['weak_kp_f']:.1f}",
                ]
            )
    header = ["Column", "Inference choice", *HEAD.values(), "zero rows", "Weak KP F"]
    return _table(header, rows, left=2)


def headline(d: Payload) -> str:
    return _estimates(d, [("table3", "2"), ("table3", "4")])


def minutes_above_15(d: Payload) -> str:
    return _estimates(d, [("table3", "6")])


def article_coefficients(d: Payload) -> str:
    rows = []
    for column in ("2", "4", "6"):
        block = d["inference"]["table3"][column]
        for key, label in _labels(d).items():
            cells = block["by_covariance"][key]["article_coefficients"]
            rows.append(
                [
                    _column_label("table3", column, block),
                    label,
                    *(_cell(cells[name]) for name in HEAD),
                    str(block["zero_rows"]),
                ]
            )
    return _table(["Column", "Standard errors", *HEAD.values(), "zero rows"], rows, left=2)


def _identification_row(entry: Payload) -> list[str]:
    ar = entry["anderson_rubin"]
    return [
        f"{entry['kp_lm']:.1f}",
        _p(entry["kp_p"]),
        f"{entry['weak_kp_f']:.1f}",
        *(_p(ar[name]["p"]) if name in ar else "n/a" for name in ("joint", "rthhi", "maxcthhi")),
        _p(entry["j_p"]),
    ]


IDENTIFICATION_HEAD = [
    "KP rk LM",
    "KP p",
    "Weak KP F",
    "AR p, both HHI",
    "AR p, `rthhi`",
    "AR p, `maxcthhi`",
    "J p",
]


def identification(d: Payload, columns: tuple[str, ...] = ("2", "4")) -> str:
    rows = []
    for column in columns:
        block = d["inference"]["table3"][column]
        for key, label in _labels(d).items():
            rows.append(
                [
                    _column_label("table3", column, block),
                    label,
                    *_identification_row(block["by_covariance"][key]),
                ]
            )
    return _table(["Column", "Inference choice", *IDENTIFICATION_HEAD], rows, left=2)


def tally(d: Payload) -> str:
    rows = []
    for key, label in _labels(d).items():
        r, m = d["level_tally"][key]["rthhi"], d["level_tally"][key]["maxcthhi"]
        rows.append(
            [label, *(str(v[k]) for v in (r, m) for k in ("article_sign", "at_5pct", "at_10pct"))]
        )
    n = d["level_tally"]["hac_4"]["rthhi"]["n_columns"]
    header = ["Inference choice"]
    for name in ("rthhi", "maxcthhi"):
        header += [f"`{name}`: article's sign, of {n}", "inside 5%", "inside 10%"]
    return _table(header, rows)


def _checks(d: Payload, column: str) -> str:
    rows = []
    for key, label in _labels(d).items():
        row = [label]
        for check in ("without_maxprdel", "without_the_crisis"):
            entry = d["checks"][check][column]["by_covariance"][key]
            row += [_cell(entry["coefficients"][name]) for name in ("rthhi", "maxcthhi")]
            row += [f"{entry['weak_kp_f']:.1f}", _p(entry["anderson_rubin"]["joint"]["p"])]
        rows.append(row)
    header = ["Inference choice"]
    for tag in ("no `maxprdel`", "no crisis"):
        header += [f"{tag}: `rthhi`", "`maxcthhi`", "Weak KP F", "AR p, both HHI"]
    return _table(header, rows)


def checks_odds(d: Payload) -> str:
    return _checks(d, "2")


def checks_minutes(d: Payload) -> str:
    return _checks(d, "4")


def zero_counts(d: Payload) -> str:
    counts = d["potential_competition"]["counts"]
    shown = {
        "the whole panel": counts["panel"],
        "Table 3, columns (4) and (6)": counts["table3_column_4"],
        "Table 3, column (2)": counts["table3_column_2"],
    }
    routes = list(counts["panel"]["by_route"])
    rows = [["rows", *(f"{c['rows']:,}" for c in shown.values())]]
    rows.append(["rows where `maxalccfu` is 0", *(str(c["zeros"]) for c in shown.values())])
    for od in routes:
        rows.append([route_name(od), *(str(c["by_route"].get(od, 0)) for c in shown.values())])
    for year in counts["panel"]["by_year"]:
        rows.append([f"in {year}", *(str(c["by_year"].get(year, 0)) for c in shown.values())])
    return _table(["Count", *shown], rows)


def _leave_one_out(d: Payload, columns: tuple[str, ...], keys: tuple[str, ...]) -> str:
    rows = []
    for column in columns:
        whole = d["inference"]["table3"][column]
        block = d["potential_competition"]["leave_one_out"][column]
        entries = [("nothing", whole)]
        entries += [(route_name(od), e) for od, e in block["without_route"].items()]
        entries += [
            (route_name(pair, " and ") + ", both directions", e)
            for pair, e in block["without_city_pair"].items()
        ]
        for name, entry in entries:
            rows.append(
                [
                    _column_label("table3", column, whole),
                    name,
                    str(entry["zero_rows"]),
                    *(
                        _cell(entry["by_covariance"][key]["coefficients"][regressor])
                        for key in keys
                        for regressor in ("maxalccfu", "maxcthhi")
                    ),
                ]
            )
    header = ["Column", "Left out", "zero rows left"]
    for key in keys:
        header += [f"`maxalccfu`, {_labels(d)[key]}", f"`maxcthhi`, {_labels(d)[key]}"]
    return _table(header, rows, left=2)


def leave_one_out(d: Payload) -> str:
    return _leave_one_out(d, ("2",), ("hac_4",))


def bandwidths(d: Payload) -> str:
    rows = []
    for column, kinds in d["bandwidth_grid"].items():
        for kind, grid in kinds.items():
            for lags, entry in grid.items():
                rows.append(
                    [
                        f"3({column})",
                        "row order" if kind == "row_hac" else "months within the route",
                        lags,
                        *(_cell(entry["coefficients"][name]) for name in ("rthhi", "maxcthhi")),
                        f"{entry['weak_kp_f']:.1f}",
                    ]
                )
    header = ["Column", "Lag counted in", "Lags", "`rthhi`", "`maxcthhi`", "Weak KP F"]
    return _table(header, rows, left=2)


def nested(d: Payload) -> str:
    blocks = {"all five tables": d["nested_samples"]["all"]} | {
        f"Table {name[-1]}": block for name, block in d["nested_samples"]["by_table"].items()
    }
    rows = [
        [
            name,
            str(b["n_coefficients"]),
            f"{b['ruler_max']:.3f}",
            f"{b['median_gap']:.3f}",
            f"{b['median_gap_expected']:.3f}",
            str(b["beyond_twice"]),
            f"{100 * b['beyond_twice_share']:.1f}%",
            f"{100 * b['beyond_twice_share_expected']:.1f}%",
        ]
        for name, b in blocks.items()
    ]
    header = [
        "Table",
        "coefficients",
        "ruler",
        "median gap",
        "median expected",
        "gaps above twice the ruler",
        "share",
        "share expected",
    ]
    return _table(header, rows)


def directions(d: Payload) -> str:
    rows = [
        [f"`{name}`", f"{v['correlation']:.3f}", f"{100 * v['share_equal']:.1f}%"]
        for name, v in d["two_directions"]["variables"].items()
    ]
    return _table(["Variable", "correlation between directions", "equal in both"], rows)


LEVELS = ("outside 10%", "inside 10%", "inside 5%", "inside 1%")


def levels(d: Payload) -> str:
    """The level each concentration term reaches, choice by choice."""
    rows = []
    for key, label in _labels(d).items():
        row = [label]
        for column in ("2", "4"):
            cells = d["inference"]["table3"][column]["by_covariance"][key]["coefficients"]
            row += [LEVELS[cells[name]["stars"]] for name in ("rthhi", "maxcthhi")]
        rows.append(row)
    header = ["Inference choice"]
    for tag in ("3(2) ODDS", "3(4) MINS"):
        header += [f"{tag}: `rthhi`", f"{tag}: `maxcthhi`"]
    return _table(header, rows, left=len(header))


PAGE_TABLES: dict[str, Callable[[Payload], str]] = {
    "headline": headline,
    "identification": identification,
    "tally": tally,
    "checks_odds": checks_odds,
    "checks_minutes": checks_minutes,
    "zero_counts": zero_counts,
    "leave_one_out": leave_one_out,
    "nested": nested,
    "levels": levels,
}


def fill_page(
    text: str, payload: Payload, tables: Mapping[str, Callable[[Payload], str]] = PAGE_TABLES
) -> str:
    """The page with every marked table of `tables` replaced by the one the payload gives."""
    for name, render in tables.items():
        start, end = f"<!-- table:{name} -->", f"<!-- /table:{name} -->"
        pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.DOTALL)
        found = list(pattern.finditer(text))
        if len(found) != 1:
            raise ValueError(f"the page needs exactly one {start} ... {end} block")
        block = f"{start}\n\n{render(payload)}\n\n{end}"
        text = text[: found[0].start()] + block + text[found[0].end() :]
    return text


def write_markdown(d: Payload) -> str:
    """`reports/replication/robustness.md`."""
    others = [
        (table, column)
        for table in ("table3", "table4", "table7")
        for column in d["inference"][table]
        if (table, column) not in {("table3", "2"), ("table3", "4"), ("table3", "6")}
    ]
    first, last = d["checks"]["crisis_months"]
    legend = "; ".join(f"`{name}` is {COEF_LABEL[name]}" for name in HEAD)
    parts = [
        "# The article's 2SGMM columns under other inference choices",
        (
            "**[Extension]** None of this is in the article. The article tests for "
            "heteroskedasticity and autocorrelation and chooses Newey-West errors with a Bartlett "
            "kernel and a bandwidth of T^(1/3) (its section 3.4 and note 18). That choice is the "
            "first row of every table and reproduces `reports/replication/results.json`. Generated "
            "by `airline-delays robustness` from the article's estimation panel; every number is in "
            "`reports/replication/robustness.json`. The page that reads these tables is "
            "`docs/study/appendix-e-other-inference-choices.md`."
        ),
        (
            rf"Cells are coefficient [standard error]; \*\*\* p < 0.01, \*\* p < 0.05, \* p < 0.10, as "
            rf"in the article. `3(2)` is Table 3, column (2). {legend}. `zero rows` counts the rows where `maxalccfu` is 0, the only "
            "rows that separate it from the route effects: a clustered standard error that rests on "
            "so few rows is not to be trusted. KP is Kleibergen-Paap, AR is Anderson-Rubin."
        ),
        "## Table 3, columns (2) and (4)",
        headline(d),
        "## Table 3, column (6)",
        minutes_above_15(d),
        "## The article's coefficients with other standard errors",
        (
            "Above, each choice also sets the efficient weight, so the coefficients move a little. "
            "Here the weight stays the article's and only the standard error changes."
        ),
        article_coefficients(d),
        "## Instrument strength and Anderson-Rubin tests",
        (
            "The null of the KP p-value is underidentification. The null of the AR p-values is a zero "
            "coefficient; the tests of one coefficient use the projection method and are conservative."
        ),
        identification(d, ("2", "4", "6")),
        "## The other 2SGMM columns of Tables 3, 4 and 7",
        _estimates(d, others),
        "## How many columns keep the sign and the level",
        "Table 4, column (1) repeats Table 3, column (2), and is counted once.",
        tally(d),
        "## The two directions of a city pair",
        (
            f"The {d['two_directions']['pair_months']:,} pair-months in which both directions are in "
            "the sample. Every instrument is the same in both directions, so the two rows are not "
            "separate evidence on the first stage."
        ),
        directions(d),
        "## Bandwidths",
        bandwidths(d),
        "## Without the control `maxprdel`, and without the crisis months",
        (
            f"The crisis months run from {first} to {last} (`data/external/events.csv`); "
            f"{d['checks']['crisis_rows_dropped']:,} rows leave. Table 3, column (2):"
        ),
        _checks(d, "2"),
        "Table 3, column (4):",
        _checks(d, "4"),
        "Table 3, column (6):",
        _checks(d, "6"),
        "## Where `maxalccfu` is zero",
        zero_counts(d),
        "## Leaving out the routes with zeros",
        _leave_one_out(d, ("2", "4", "6"), ("hac_4", "route")),
        "## The replication gap against a nested-sample ruler",
        (
            "The ruler is the standard deviation the gap would have, in published standard errors, if "
            "the published sample were a random subset of the re-estimated one "
            "(`nested_ruler` in `src/airline_delays/estimation/robustness.py`)."
        ),
        nested(d),
    ]
    return "\n\n".join(parts) + "\n"
