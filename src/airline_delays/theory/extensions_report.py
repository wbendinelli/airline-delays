"""Writes :mod:`airline_delays.theory.extensions`: ``extensions.json``, ``extensions.md``, three figures.

The checks and the expressions come from the symbolic module. The
illustrations evaluate them at round numbers chosen to be readable. Nothing is
calibrated, and nothing is estimated.
"""

from __future__ import annotations

import json
import math
import textwrap
from collections.abc import Callable
from dataclasses import asdict
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import sympy as sp
from matplotlib.figure import Figure
from scipy.optimize import minimize_scalar

from airline_delays.theory import extensions as x
from airline_delays.theory import unified as u
from airline_delays.theory.sapians_style import COLORS, apply, save

FIGURES = {
    "X1": "figures/extension_fringe.svg",
    "X2": "figures/extension_entry.svg",
    "X3": "figures/extension_instruments.svg",
}
TITLES = {
    "X1": "Carriers and a fringe",
    "X2": "Entry in two stages",
    "X3": "One toll, a toll per carrier, or slots",
}
HALF = sp.Rational(1, 2)
REFILLS = (sp.Integer(0), HALF, sp.Rational(9, 10), sp.Integer(1))

#: X1: the round numbers of chapter 9's illustration.
AIRPORT = {u.M: sp.Integer(12), u.beta: sp.Integer(1), u.theta: sp.Integer(1)}
DELTA = HALF
#: X2: substitution, value of effort, cost of effort, the incumbent's first passenger, top entry cost.
ROUTE = {
    x.g: sp.Rational(4, 5),
    x.v: sp.Integer(1),
    x.k: sp.Integer(2),
    x.A_I: sp.Integer(9),
    x.K_bar: sp.Integer(60),
}
STRENGTHS = (sp.Rational(3, 5), sp.Integer(1), sp.Rational(7, 5))
#: X3: three carriers whose efficient flights are 5, 3 and 1.
CARRIERS = {
    x.theta: sp.Integer(1),
    x.gamma: sp.Integer(1),
    **dict(zip(sp.symbols("A_1:4", positive=True), (23, 21, 19), strict=True)),
}


def _num(expr: Any, *values: dict[Any, Any]) -> float:
    out = sp.sympify(expr)
    for given in values:
        out = out.subs(given)
    return float(f"{float(out):.6g}")


# ------------------------------------------------------------ illustrations
def fringe_illustration() -> dict[str, Any]:
    stage, joined = x.fringe_stage(), x.merger()
    free = u.airport_stage()["F_price_taking"]

    def row(count: int, refill: sp.Rational) -> dict[str, float]:
        at = {x.m: count, x.r: refill}
        return {
            "carriers": count,
            "refill": float(refill),
            "F": _num(stage["F"], at, AIRPORT),
            "F_over_atomistic": _num(stage["F"] / free, at),
            "HHI": _num(stage["HHI"], at),
            "share_of_each": _num(stage["f"] / stage["F"], at),
            "internalised_share": _num(stage["internalised_share"], at),
            "delay_saved": _num(DELTA * (free - stage["F"]), at, AIRPORT),
        }

    def joining(refill: sp.Rational, saved: sp.Expr) -> dict[str, float]:
        at = {x.m: 3, x.r: refill}
        return {
            "refill": float(refill),
            "saving": _num(saved, at, AIRPORT),
            "F_before": _num(stage["F"], at, AIRPORT),
            "F_after": _num(joined["F_after"].subs(x.saving, saved), at, AIRPORT),
            "HHI_before": _num(stage["HHI"], at),
            "HHI_after": _num(joined["HHI_after"].subs(x.saving, saved), at, AIRPORT),
            "gain_to_the_partners": _num(joined["gain"].subs(x.saving, saved), at, AIRPORT),
            "saving_that_moves_no_traffic": _num(joined["neutral_saving"], at, AIRPORT),
            "saving_above_which_it_pays": _num(x.paying_saving(), at, AIRPORT),
        }

    return {
        "parameters": {**{str(key): float(val) for key, val in AIRPORT.items()}, "delta": 0.5},
        "F_atomistic": _num(free, AIRPORT),
        "airports": [row(count, refill) for refill in REFILLS for count in (1, 2, 3, 4)],
        "same_index": [row(4, sp.Integer(0)), row(1, sp.Integer(1))],
        "merger_of_two_out_of_three": [
            joining(refill, saved)
            for saved in (sp.Integer(0), sp.Integer(2))
            for refill in (sp.Integer(0), HALF)
        ],
    }


def _threat_value(entrant: sp.Rational) -> Callable[[float], float]:
    """The incumbent's expected profit in effort; an entrant that cannot sell stays out."""
    market = x.route_market("quantities")
    fixed = {**ROUTE, x.psi: 0, x.A_E: entrant}
    alone, against, theirs, sells = (
        sp.lambdify(x.e, sp.expand(market[key].subs(fixed)), "math")
        for key in ("alone", "incumbent", "entrant", "entrant_action")
    )
    cost, top = float(ROUTE[x.k]) / 2, float(ROUTE[x.K_bar])

    def value(effort: float) -> float:
        chance = min(1.0, theirs(effort) / top) if sells(effort) > 0 else 0.0
        return float((1 - chance) * alone(effort) + chance * against(effort) - cost * effort**2)

    return value


def _highest(value: Callable[[float], float], upper: float = 12.0, steps: int = 4800) -> float:
    """The global maximiser on ``[0, upper]``: a grid, then a bounded search in the best cell."""
    grid = np.linspace(0.0, upper, steps + 1)
    best = float(grid[int(np.argmax([value(float(point)) for point in grid]))])
    width = upper / steps
    found = minimize_scalar(
        lambda effort: -value(effort),
        bounds=(max(0.0, best - width), best + width),
        method="bounded",
        options={"xatol": 1e-10},
    )
    return float(found.x)


def entry_illustration() -> dict[str, Any]:
    market = x.route_market("quantities")
    cost = x.k * x.e**2 / 2
    kept = sp.solve(sp.diff(market["alone"] - cost, x.e), x.e)[0].subs(ROUTE)
    level = (x.A_I + x.v * x.e).subs(x.e, kept).subs(ROUTE)
    rows = []
    for strength in STRENGTHS:
        entrant = strength * level
        fixed = {**ROUTE, x.psi: 0, x.A_E: entrant}
        after = sp.solve(sp.diff((market["incumbent"] - cost).subs(fixed), x.e), x.e)[0]
        threatened = _highest(_threat_value(entrant))
        rows.append(
            {
                "strength": float(strength),
                "A_E": _num(entrant),
                "effort_alone": _num(kept),
                "effort_under_threat": round(threatened, 4),
                "effort_after_entry": round(float(after), 4),
                "entry_probability_at_effort_alone": _num(
                    (market["entrant"] / x.K_bar).subs(fixed).subs(x.e, kept)
                ),
                "entrant_profit_after_entry": _num(market["entrant"].subs(fixed).subs(x.e, after)),
            }
        )
    at = {x.g: ROUTE[x.g]}
    return {
        "parameters": {str(key): float(val) for key, val in ROUTE.items()},
        "thresholds": {
            "can_sell": _num(x.g / 2, at),
            "entry": _num(x.entry_threshold(), at),
            "threat": _num(x.threat_threshold(), at),
            "entry_in_prices": _num(x.entry_threshold("prices"), at),
            "equal_threat_g": _num((sp.sqrt(17) - 3) / 2),
        },
        "entrants": rows,
    }


def instruments_illustration() -> dict[str, Any]:
    case = x.carriers_apart(3)

    def flights(values: list[sp.Expr]) -> list[float]:
        return [_num(value, CARRIERS) for value in values]

    total = case["F_star"]
    untaxed = case["untaxed_flights"]
    given = [f / sum(untaxed, sp.Integer(0)) * total for f in untaxed]
    best = _num(case["welfare"].subs(dict(zip(case["f"], case["f_star"], strict=True))), CARRIERS)

    def outcome(where: list[sp.Expr]) -> dict[str, Any]:
        loss = _num(x.split_loss(case, where), CARRIERS)
        return {
            "flights": flights(where),
            "total": _num(sum(where, sp.Integer(0)), CARRIERS),
            "loss": loss,
            "loss_over_best": float(f"{loss / best:.6g}"),
        }

    rule = x.one_toll()
    over = rule["toll"] / (x.theta * rule["F_efficient"])
    pair = {x.m: 1, x.kf: 1, x.beta: 0}
    half_damage = x.theta * rule["F_efficient"] / 2
    return {
        "parameters": {str(key): float(val) for key, val in CARRIERS.items()},
        "single_toll_over_damage": {
            "two carriers that move together": _num(over, {x.m: 2, x.kf: 0, x.beta: 0}),
            "a leader and a follower": _num(over, pair),
            "a leader and two followers": _num(over, {x.m: 1, x.kf: 2, x.beta: 0}),
            "two leaders and a follower": _num(over, {x.m: 2, x.kf: 1, x.beta: 0}),
        },
        "leader_and_follower": {
            "single_toll_over_untaxed_damage": _num(
                rule["toll"] / (x.theta * rule["F"].subs(x.T, 0)), pair
            ),
            "traffic_over_efficient_at_two_thirds_of_untaxed_damage": _num(
                rule["F"].subs(x.T, 2 * x.theta * rule["F"].subs(x.T, 0) / 3) / rule["F_efficient"],
                pair,
            ),
            "traffic_over_efficient_at_one_half": _num(
                rule["F"].subs(x.T, half_damage) / rule["F_efficient"], pair
            ),
            "curved_cost_toll_over_damage": {
                str(value): _num(x.one_toll_curved(), {x.ch3.x: value}) for value in (0, 1, 2)
            },
        },
        "best_welfare": best,
        "HHI_efficient": _num(sum(f**2 for f in case["f_star"]) / total**2, CARRIERS),
        "charges": {
            "toll_by_carrier": flights(case["own_tolls"]),
            "single_toll": _num(case["single_toll"], CARRIERS),
            "slot_price": _num(case["slot_price"], CARRIERS),
        },
        "outcomes": {
            "untaxed": outcome(untaxed),
            "toll_by_carrier_or_traded_slots": outcome(case["f_star"]),
            "single_toll": outcome(case["single_flights"]),
            "slots_by_history_not_traded": outcome(given),
        },
        "rent_of_the_slots": _num(case["slot_price"] * total, CARRIERS),
    }


# -------------------------------------------------------------------- build
def expressions() -> dict[str, str]:
    """The closed forms the pages print, as sympy writes them."""
    quantities, prices = x.effort_response("quantities"), x.effort_response("prices")
    rule = x.one_toll()
    shown: dict[str, Any] = {
        **{f"X1.{key}": expr for key, expr in x.fringe_stage().items()},
        "X1.F_simultaneous": x.simultaneous_fringe()["F"],
        "X1.merger_change": x.merger()["change"],
        "X1.merger_neutral_saving": x.merger()["neutral_saving"],
        "X1.merger_paying_saving": x.paying_saving(),
        **{f"X2.quantities.{key}": expr for key, expr in quantities.items()},
        "X2.prices.entry": prices["entry"],
        "X2.prices.tough": prices["tough"],
        "X2.threshold_entry": x.entry_threshold(),
        "X2.threshold_entry_prices": x.entry_threshold("prices"),
        "X2.threshold_threat": x.threat_threshold(),
        "X3.single_toll": rule["toll"],
        "X3.traffic_at_a_single_toll": rule["F"],
        "X3.single_toll_over_damage_curved": x.one_toll_curved(),
    }
    return {key: str(expr) for key, expr in shown.items()}


def build() -> dict[str, Any]:
    """The ``extensions.json`` payload; raises if a check fails or a control passes."""
    checks = x.verify()
    failed = [c["id"] for c in checks if not (c["holds"] and c["control_rejected"])]
    if failed:
        raise RuntimeError(f"checks of theory.extensions that fail or cannot fail: {failed}")
    return {
        "meta": {
            "generated_by": "airline-delays theory",
            "sympy": sp.__version__,
            "n_checks": len(checks),
            "status": "Extension: beyond the article. Derived, not estimated, and not a test of it. "
            "The numbers of the illustrations are round and not calibrated.",
        },
        "assumptions": [asdict(item) for item in x.ASSUMPTIONS],
        "expressions": expressions(),
        "checks": checks,
        "X1": fringe_illustration(),
        "X2": entry_illustration(),
        "X3": instruments_illustration(),
    }


# ------------------------------------------------------------------ figures
def _frame(title: str, subtitle: str, note: str, panels: int = 2) -> tuple[Figure, Any]:
    apply()
    fig, axes = plt.subplots(1, panels, figsize=(6.8, 4.5))
    fig.subplots_adjust(left=0.10, right=0.96, top=0.71, bottom=0.25, wspace=0.30)
    fig.text(0.10, 0.965, title, fontsize=11, fontweight="bold", color=COLORS["dark"], va="top")
    fig.text(0.10, 0.865, subtitle, fontsize=8, color=COLORS["muted"], va="top")
    fig.text(
        0.10,
        0.02,
        "\n".join(textwrap.wrap(note, 112)),
        fontsize=7,
        color=COLORS["muted"],
        va="bottom",
        linespacing=1.35,
    )
    return fig, axes


def _tag(ax: Any, where: tuple[float, float], text: str, color: str, **more: Any) -> None:
    ax.annotate(
        text,
        xy=where,
        xytext=more.pop("offset", (5, 0)),
        textcoords="offset points",
        fontsize=7.5,
        fontweight="bold",
        color=color,
        va=more.pop("va", "center"),
        **more,
    )


def draw_fringe(payload: dict[str, Any], path: Path) -> None:
    fig, (left, right) = _frame(
        "Concentration lowers delay only as far as\nthe fringe lets it",
        "Total flights and the refill r of the fringe; delay moves with total flights.",
        "The refill is the part of a withheld flight that the fringe puts back. Right: two of three "
        "dominant carriers merge; above the line at zero the merger raises traffic and delay. "
        "Derived at round numbers, not calibrated and not estimated.",
    )
    colors = (COLORS["blue"], COLORS["amber"], COLORS["terracotta"], COLORS["muted"])
    for refill, color in zip(REFILLS, colors, strict=True):
        rows = [a for a in payload["X1"]["airports"] if a["refill"] == float(refill)]
        left.plot(
            [a["carriers"] for a in rows],
            [a["F_over_atomistic"] for a in rows],
            color=color,
            marker="o",
            markersize=4,
        )
        up = {1.0: 5, 0.9: -4}.get(float(refill), 0)
        _tag(
            left, (4, rows[-1]["F_over_atomistic"]), f"r = {float(refill):g}", color, offset=(6, up)
        )
    left.set_xlim(0.8, 4.9)
    left.set_ylim(0.45, 1.05)
    left.set_xticks([1, 2, 3, 4])
    left.set_xlabel("Dominant carriers, m")
    left.set_ylabel("Flights / atomistic flights")
    left.set_title("Fewer carriers, less traffic", loc="left", fontsize=8.5, pad=6)
    grid = [i / 10 for i in range(41)]
    before = x.fringe_stage()["F"]
    for refill, color in zip(REFILLS[:3], colors, strict=False):
        change = x.merger()["change"].subs({x.m: 3, x.r: refill})
        base = before.subs({x.m: 3, x.r: refill})
        curve = [_num(100 * change / base, {x.saving: s}, AIRPORT) for s in grid]
        right.plot(grid, curve, color=color)
        _tag(right, (4, curve[-1]), f"r = {float(refill):g}", color)
    right.axhline(0, color=COLORS["dark"], linewidth=0.9)
    right.set_xlim(0, 4.9)
    right.set_xlabel("Saving per flight of the merged carrier")
    right.set_ylabel("Change in flights, %")
    right.set_title("A merger can go either way", loc="left", fontsize=8.5, pad=6)
    save(fig, path)


def draw_entry(payload: dict[str, Any], path: Path) -> None:
    fig, (left, right) = _frame(
        "The same rival can raise punctuality by threatening\nand lower it by arriving",
        "The incumbent's effort against the level it keeps with no rival. Quantities, private effort.",
        "Strength is the entrant's value net of cost over the incumbent's; below the lowest line the "
        "entrant cannot sell. Left: the sign of the first move. Right: the effort chosen, at g = 0.8. "
        "Derived at round numbers, not calibrated and not estimated.",
    )
    grid = [i / 100 for i in range(1, 100)]
    floor, low, high = (
        [_num(line, {x.g: g}) for g in grid]
        for line in (x.g / 2, x.entry_threshold(), x.threat_threshold())
    )
    top = 1.6
    left.fill_between(grid, floor, low, color=COLORS["sage"], alpha=0.30, linewidth=0)
    left.fill_between(grid, low, high, color=COLORS["amber"], alpha=0.30, linewidth=0)
    left.fill_between(grid, high, top, color=COLORS["terracotta"], alpha=0.22, linewidth=0)
    for line in (floor, low, high):
        left.plot(grid, line, color=COLORS["dark"], linewidth=0.9)
    for where, text in (
        ((0.27, 1.20), "both lower it"),
        ((0.665, 0.84), "threat raises,\narrival lowers"),
        ((0.79, 0.515), "both raise it"),
    ):
        left.text(*where, text, fontsize=7.5, fontweight="bold", ha="center", va="center")
    for row in payload["X2"]["entrants"]:
        left.plot(0.8, row["strength"], marker="o", markersize=3.5, color=COLORS["dark"])
    left.set_xlim(0, 1)
    left.set_ylim(0, top)
    left.grid(False)
    left.set_xlabel("How close substitutes, g")
    left.set_ylabel("Strength of the entrant, t")
    left.set_title("Where each sign holds", loc="left", fontsize=8.5, pad=6)
    rows = payload["X2"]["entrants"]
    alone = rows[0]["effort_alone"]
    for key, color, name, shift in (
        ("effort_under_threat", COLORS["blue"], "threat", -0.09),
        ("effort_after_entry", COLORS["terracotta"], "arrival", 0.09),
    ):
        for place, row in enumerate(rows):
            right.plot([place + shift] * 2, [alone, row[key]], color=color, linewidth=1.4)
            right.plot(place + shift, row[key], marker="o", markersize=5, color=color)
        side = -1 if shift < 0 else 1
        _tag(
            right,
            (shift, rows[0][key]),
            name,
            color,
            offset=(7 * side, 5 if side < 0 else 0),
            ha="right" if side < 0 else "left",
        )
    right.axhline(alone, color=COLORS["dark"], linewidth=0.9)
    right.set_xlim(-0.75, 2.5)
    right.set_xticks([0, 1, 2], [f"t = {row['strength']:g}" for row in rows])
    right.set_xlabel("Strength of the entrant")
    right.set_ylabel("Effort of the incumbent")
    right.set_title("The effort chosen; line: no rival", loc="left", fontsize=8.5, pad=6)
    save(fig, path)


def draw_instruments(payload: dict[str, Any], path: Path) -> None:
    fig, (left, right) = _frame(
        "One toll gets the total right and\nthe split wrong; traded slots get both",
        "Three carriers of unequal size, joined only by the congestion they cause each other.",
        "Left: flights of each carrier; every instrument shown reaches the efficient total. Right: "
        "what each flight pays. Slots by history are shares of the untaxed traffic, not traded. "
        "Derived at round numbers, not calibrated and not estimated.",
    )
    shown = payload["X3"]
    names = ("large", "medium", "small")
    series = (
        (
            "toll_by_carrier_or_traded_slots",
            COLORS["dark"],
            "efficient: toll by carrier, traded slots",
        ),
        ("single_toll", COLORS["terracotta"], "single toll"),
        ("slots_by_history_not_traded", COLORS["amber"], "slots by history"),
    )
    for place, (key, color, name) in enumerate(series):
        spots = [i + 0.25 * (place - 1) for i in range(3)]
        left.bar(spots, shown["outcomes"][key]["flights"], width=0.23, color=color)
        left.text(
            0.98,
            0.96 - 0.08 * place,
            name,
            transform=left.transAxes,
            fontsize=7,
            fontweight="bold",
            color=color,
            ha="right",
            va="top",
        )
    left.set_xticks(range(3), names)
    left.set_ylim(0, 7)
    left.set_ylabel("Flights")
    left.set_title("Who flies", loc="left", fontsize=8.5, pad=6)
    charges = shown["charges"]
    right.plot(range(3), charges["toll_by_carrier"], color=COLORS["dark"], marker="o")
    _tag(
        right, (0, charges["toll_by_carrier"][0]), "toll by carrier", COLORS["dark"], offset=(8, -7)
    )
    for key, color, name in (
        ("single_toll", COLORS["terracotta"], "single toll"),
        ("slot_price", COLORS["blue"], "price of a traded slot"),
    ):
        right.plot(range(3), [charges[key]] * 3, color=color, marker="o")
        _tag(right, (0, charges[key]), name, color, offset=(0, 9))
    right.set_xticks(range(3), names)
    right.set_xlim(-0.3, 2.3)
    right.set_ylim(0, 10.5)
    right.set_ylabel("Charge per flight")
    right.set_title("What a flight pays", loc="left", fontsize=8.5, pad=6)
    save(fig, path)


DRAW = {"X1": draw_fringe, "X2": draw_entry, "X3": draw_instruments}


# ----------------------------------------------------------------- markdown
def _g(value: Any) -> str:
    if isinstance(value, list):
        return ", ".join(_g(item) for item in value)
    if isinstance(value, float) and not math.isfinite(value):  # pragma: no cover
        raise ValueError("a number of the report is not finite")
    return f"{value:g}" if isinstance(value, int | float) else str(value)


def _table(rows: list[dict[str, Any]]) -> list[str]:
    keys = list(rows[0])
    return [
        "| " + " | ".join(key.replace("_", " ") for key in keys) + " |",
        "|" + "---|" * len(keys),
        *("| " + " | ".join(_g(row[key]) for key in keys) + " |" for row in rows),
        "",
    ]


def write_markdown(payload: dict[str, Any]) -> str:
    meta = payload["meta"]
    lines = [
        "# Three extensions of the game: checks and illustrations",
        "",
        f"{meta['status']} Generated by `{meta['generated_by']}`; do not edit.",
        "",
        (
            "The pages are `docs/extensions/carriers-and-a-fringe.md` (X1), "
            "`docs/extensions/entry-in-two-stages.md` (X2) and "
            "`docs/extensions/one-toll-a-toll-per-carrier-or-slots.md` (X3)."
        ),
        "",
        "## Assumptions",
        "",
        *_table(payload["assumptions"]),
        f"## The {meta['n_checks']} checks",
        "",
        (
            "The control is a neighbouring false statement put through the same test. A check counts "
            "only if it holds and its control is rejected."
        ),
        "",
        "| check | kind | statement | holds | control, rejected |",
        "|---|---|---|---|---|",
    ]
    for c in payload["checks"]:
        verdicts = ["yes" if c[key] else "no" for key in ("holds", "control_rejected")]
        lines.append(
            f"| `{c['id']}` | {c['kind']} | {c['statement']} | {verdicts[0]} | "
            f"{c['control']}: {verdicts[1]} |"
        )
    lines += ["", "## Closed forms", "", "| name | expression |", "|---|---|"]
    lines += [f"| {key} | `{expr}` |" for key, expr in payload["expressions"].items()]
    for part, title in TITLES.items():
        shown = payload[part]
        given = ", ".join(f"{key} = {_g(val)}" for key, val in shown["parameters"].items())
        lines += ["", f"## {part}: {title}", "", f"Round numbers: {given}.", ""]
        lines += [f"![{title}]({FIGURES[part]})", ""]
        loose: list[dict[str, Any]] = []
        for key, val in shown.items():
            if key == "parameters":
                continue
            if isinstance(val, list):
                lines += [f"**{key.replace('_', ' ')}**", "", *_table(val)]
            elif isinstance(val, dict) and all(isinstance(item, dict) for item in val.values()):
                lines += [f"**{key.replace('_', ' ')}**", ""]
                lines += _table(
                    [{"case": name.replace("_", " "), **row} for name, row in val.items()]
                )
            elif isinstance(val, dict):
                loose += [
                    {"quantity": f"{key}: {name}".replace("_", " "), "value": item}
                    for name, item in val.items()
                    if not isinstance(item, dict)
                ]
                loose += [
                    {"quantity": f"{name}: x = {point}".replace("_", " "), "value": number}
                    for name, item in val.items()
                    if isinstance(item, dict)
                    for point, number in item.items()
                ]
            else:
                loose.append({"quantity": key.replace("_", " "), "value": val})
        if loose:
            lines += _table(loose)
    return "\n".join(lines).replace("\n\n\n", "\n\n").rstrip() + "\n"


def write(outdir: Path) -> dict[str, Any]:
    """Write ``extensions.json``, ``extensions.md`` and the three figures under ``outdir``."""
    payload = build()
    for part, draw in DRAW.items():
        draw(payload, outdir / FIGURES[part])
    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    (outdir / "extensions.json").write_text(text, encoding="utf-8")
    (outdir / "extensions.md").write_text(write_markdown(payload), encoding="utf-8")
    return payload
