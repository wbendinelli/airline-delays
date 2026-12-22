"""Writes :mod:`airline_delays.theory.discussions`: ``discussions.json``, ``discussions.md``, three figures.

The checks and the expressions come from the symbolic module. The
illustrations evaluate them at the round numbers of chapter 9's illustration
and a few more, chosen to be readable. Nothing is calibrated, and nothing is
estimated.
"""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

import sympy as sp

from airline_delays.theory import discussions as d
from airline_delays.theory import unified as u
from airline_delays.theory.extensions_report import _frame, _g, _num, _table
from airline_delays.theory.sapians_style import COLORS, save
from airline_delays.theory.unified_report import PARAMETERS

FIGURES = {
    "D1": "figures/discussion_unequal.svg",
    "D4": "figures/discussion_buffer.svg",
    "D5": "figures/discussion_repeated.svg",
}
TITLES = {
    "D1": "Airlines that are not alike",
    "D4": "A schedule can be padded",
    "D5": "The game played again",
}
HALF = sp.Rational(1, 2)
#: The round numbers of chapter 9's illustration.
GAME = dict(PARAMETERS)
#: D1: three carriers worth M + g, M and M - g a flight; three passenger shares on a route.
CARRIERS = 3
GAPS = (sp.Integer(0), sp.Integer(1), sp.Integer(2), sp.Rational(5, 2))
SHARES = (sp.Rational(3, 5), sp.Rational(7, 20), sp.Rational(1, 20))
DUOPOLY_GAPS = tuple(sp.Integer(gap) for gap in (0, 2, 4, 6, 8, 12))
#: D4: what a unit of buffer costs the passenger, and the slope of its cost to the carrier.
BUFFER = {d.lam: sp.Rational(1, 4), d.kappa_p: sp.Integer(4)}
CONGESTION = sp.Integer(2)
ROUTES = (sp.Rational(1, 4), HALF, sp.Rational(3, 4), sp.Integer(1))
ROUTE = HALF
DELAYS = tuple(
    sp.Rational(*pair) for pair in ((1, 16), (1, 8), (1, 2), (1, 1), (5, 4), (3, 2), (2, 1))
)
#: D5: the weight of the next period.
PATIENCE = (sp.Integer(0), sp.Rational(1, 4), HALF)
AIRPORTS = tuple(range(2, 9))


def _parameters(*given: dict[Any, Any]) -> dict[str, float]:
    return {str(key): float(val) for values in given for key, val in values.items()}


# ------------------------------------------------------------ illustrations
def _three(gap: Any) -> dict[Any, Any]:
    """Three carriers worth M + gap, M and M - gap a flight."""
    return {u.n: CARRIERS, d.G_2: 2 * gap**2}


def unequal_illustration() -> dict[str, Any]:
    air, route, out = d.unequal_airport(), d.unequal_route(), d.exit_of_the_weaker()
    index = sum(share**2 for share in SHARES)

    def airport(gap: sp.Expr) -> dict[str, float]:
        hhi = air["HHI"].subs(_three(gap))
        true = (u.delta * air["F"]).subs(_three(gap))
        formula = u.delta * u.traffic(hhi)
        return {
            "gap": float(gap),
            "HHI": _num(hhi, GAME),
            "congestion_delay": _num(true, GAME),
            "formula_at_the_index": _num(formula, GAME),
            "understated_by": _num(true - formula, GAME),
        }

    def carrier(share: sp.Rational) -> dict[str, float]:
        at = {d.w_j: share, d.HHI_r: index, u.m: len(SHARES)}
        return {
            "share": float(share),
            "effort": _num(route["effort"], at, GAME),
            "delay_less_the_average_passenger": _num(
                route["mean_effort"] - route["effort"], at, GAME
            ),
            "delay_less_the_average_carrier": _num(
                route["simple_mean_effort"] - route["effort"], at, GAME
            ),
        }

    def duopoly(gap: sp.Expr) -> dict[str, float]:
        both = bool(out["weaker"].subs(d.g, gap).subs(GAME) > 0)
        weaker = out["weaker"] if both else sp.Integer(0)
        traffic = out["F_both"] if both else out["F_alone"]
        share = weaker / traffic
        return {
            "gap": float(gap),
            "flights_of_the_weaker": _num(weaker, {d.g: gap}, GAME),
            "traffic": _num(traffic, {d.g: gap}, GAME),
            "HHI": _num(share**2 + (1 - share) ** 2, {d.g: gap}, GAME),
            "congestion_delay": _num(u.delta * traffic, {d.g: gap}, GAME),
        }

    return {
        "parameters": {**_parameters(GAME), "n": float(CARRIERS)},
        "three_carriers_at_the_airport": [airport(gap) for gap in GAPS],
        "three_carriers_on_a_route": [carrier(share) for share in SHARES],
        "index_of_the_route": _num(index),
        "two_carriers_and_the_exit": [duopoly(gap) for gap in DUOPOLY_GAPS],
        "gap_at_which_the_weaker_stops": _num(u.M / 3, GAME),
        "traffic_of_the_game_with_one_carrier": _num(u.traffic(1), GAME),
    }


def _on_time(delay: Any, route: Any) -> dict[str, Any]:
    """Effort and buffer with no credit beyond on time, and the region the choice is in."""
    free, capped = d.early_counts(), d.on_time_only()
    at = {u.m: 1 / route, u.D: delay}
    absorbed = free["absorbed"].subs(at).subs(GAME).subs(BUFFER)
    if delay <= (d.lam / u.k).subs(GAME).subs(BUFFER):
        return {"region": "effort alone", "effort": sp.sympify(delay), "buffer": sp.Integer(0)}
    chosen, region = (capped, "published time") if delay <= absorbed else (free, "both delays")
    return {
        "region": region,
        "effort": chosen["effort"].subs(at).subs(GAME).subs(BUFFER),
        "buffer": chosen["buffer"].subs(at).subs(GAME).subs(BUFFER),
    }


def buffer_illustration() -> dict[str, Any]:
    free = d.early_counts()

    def credited(route: sp.Expr) -> dict[str, float]:
        at = {u.m: 1 / route, u.D: CONGESTION}
        return {
            "route_concentration": float(route),
            **{
                key: _num(free[name], at, GAME, BUFFER)
                for key, name in (
                    ("effort", "effort"),
                    ("buffer", "buffer"),
                    ("time_lost", "lost"),
                    ("measured_delay", "measured"),
                )
            },
        }

    def limited(delay: sp.Expr) -> dict[str, Any]:
        chosen = _on_time(delay, ROUTE)
        return {
            "congestion_delay": float(delay),
            "region": chosen["region"],
            "effort": _num(chosen["effort"]),
            "buffer": _num(chosen["buffer"]),
            "time_lost": _num(delay - chosen["effort"]),
            "measured_delay": _num(delay - chosen["effort"] - chosen["buffer"]),
        }

    def level(delay: sp.Expr) -> dict[str, float]:
        plain = 1 + (u.v - u.k * u.D) / d.KEPT
        return {
            "congestion_delay": float(delay),
            "route_concentration_from_which_it_shows": _num(d.cutoff(), {u.D: delay}, GAME, BUFFER),
            "the_same_without_a_buffer": _num(plain, {u.D: delay}, GAME),
        }

    return {
        "parameters": _parameters(GAME, BUFFER),
        "an_early_flight_is_credited": [credited(route) for route in ROUTES],
        "congestion_delay_with_credit": float(CONGESTION),
        "slope_of_measured_delay_over_slope_of_time_lost": _num(1 + u.k / d.kappa_p, GAME, BUFFER),
        "no_credit_beyond_on_time": [limited(delay) for delay in DELAYS],
        "route_concentration_with_no_credit": float(ROUTE),
        "published_time_absorbs_from": _num(d.lam / u.k, GAME, BUFFER),
        "published_time_absorbs_up_to": _num(free["absorbed"], {u.m: 1 / ROUTE}, GAME, BUFFER),
        "where_route_concentration_starts_to_show": [
            level(delay) for delay in (HALF, sp.Integer(1), sp.Rational(5, 4))
        ],
    }


def _held_effort(patience: Any, carriers: Any) -> sp.Expr:
    """The lowest effort that can be held: the joint optimum from one half on."""
    route = d.route_again()
    expr = route["joint"] if patience >= HALF else route["hold"]
    return expr.subs({d.rho: patience, u.m: carriers})


def repeated_illustration() -> dict[str, Any]:
    entry = d.entry_again()

    def route(patience: sp.Expr) -> dict[str, float]:
        return {
            "rho": float(patience),
            "effort_two_carriers": _num(_held_effort(patience, 2), GAME),
            "effort_four_carriers": _num(_held_effort(patience, 4), GAME),
            "share_of_the_one_period_slope": _num(max(1 - 2 * patience, sp.Integer(0))),
        }

    def airport(count: int) -> dict[str, Any]:
        at = {u.H_a: sp.Rational(1, count)}
        full, switch = d.FULL.subs(at), d.SWITCH.subs(at)
        steeper = min(max(switch, sp.Integer(0)), full)
        if steeper == full:
            region = "steeper at any patience"
        elif steeper > 0:
            region = "steeper, then flatter"
        else:
            region = "flatter at any patience"
        return {
            "carriers": count,
            "airport_concentration": _num(at[u.H_a]),
            "steeper_than_one_period_below": _num(steeper),
            "joint_optimum_from": _num(full),
            "below_the_joint_optimum": region,
        }

    def arrival(count: int) -> dict[str, float]:
        gain = entry["traffic_gain"].subs({d.rho: HALF, u.n: count})
        return {
            "carriers_before": count,
            "gain_in_held_traffic": _num(gain * u.M / d.b, GAME),
            "change_in_delay": _num(u.delta * gain * u.M / d.b, GAME),
        }

    return {
        "parameters": _parameters(GAME),
        "route": [route(patience) for patience in PATIENCE],
        "airport": [airport(count) for count in AIRPORTS],
        "entry_at_one_half": [arrival(count) for count in (1, 2, 3, 4)],
    }


def build() -> dict[str, Any]:
    """The ``discussions.json`` payload; raises if a check fails or a control passes."""
    checks = d.verify()
    failed = [c["id"] for c in checks if not (c["holds"] and c["control_rejected"])]
    if failed:
        raise RuntimeError(f"checks of theory.discussions that fail or cannot fail: {failed}")
    return {
        "meta": {
            "generated_by": "airline-delays theory",
            "sympy": sp.__version__,
            "n_checks": len(checks),
            "status": "Extension: beyond the article. Derived, not estimated, and not a test of it. "
            "The statements were first written by a language model and are kept because the "
            "checks prove them. The numbers of the illustrations are round and not calibrated.",
        },
        "assumptions": [asdict(item) for item in d.ASSUMPTIONS],
        "expressions": d.expressions(),
        "checks": checks,
        "D1": unequal_illustration(),
        "D4": buffer_illustration(),
        "D5": repeated_illustration(),
    }


# ------------------------------------------------------------------ figures
def _grid(start: float, stop: float, steps: int) -> list[sp.Rational]:
    return [
        sp.Rational(start) + (sp.Rational(stop) - sp.Rational(start)) * i / steps
        for i in range(steps + 1)
    ]


def draw_unequal(payload: dict[str, Any], path: Path) -> None:
    fig, (left, right) = _frame(
        "The index rises with inequality;\ntraffic does not fall with it",
        "Congestion delay at the airport when carriers differ in what a flight is worth.",
        "Left: three carriers worth M + g, M and M - g a flight, all flying; the line that falls is "
        "the game's formula read at the index. Right: two carriers worth M + g and M - g; the "
        "weaker one stops at g = M/3. Derived at round numbers, not calibrated and not estimated.",
    )
    air, out = d.unequal_airport(), d.exit_of_the_weaker()
    gaps = _grid(0, 3, 30)[:-1]
    index = [_num(air["HHI"].subs(_three(gap)), GAME) for gap in gaps]
    true = [_num((u.delta * air["F"]).subs(_three(gap)), GAME) for gap in gaps]
    formula = [_num(u.delta * u.traffic(air["HHI"].subs(_three(gap))), GAME) for gap in gaps]
    left.fill_between(index, formula, true, color=COLORS["amber"], alpha=0.25, linewidth=0)
    left.plot(index, true, color=COLORS["dark"])
    left.plot(index, formula, color=COLORS["terracotta"])
    rows = payload["D1"]["three_carriers_at_the_airport"]
    left.plot(
        [row["HHI"] for row in rows],
        [row["formula_at_the_index"] for row in rows],
        linestyle="none",
        marker="o",
        markersize=3.5,
        color=COLORS["terracotta"],
    )
    left.text(0.345, true[0] + 0.03, "congestion delay", fontsize=7.5, fontweight="bold")
    left.text(
        0.345,
        formula[-1] - 0.02,
        "the formula at the index",
        fontsize=7.5,
        fontweight="bold",
        color=COLORS["terracotta"],
    )
    left.set_xlim(0.33, 0.56)
    left.set_ylim(1.75, 2.45)
    left.set_xlabel("Airport concentration, HHI")
    left.set_ylabel("Congestion delay")
    left.set_title("The same traffic at every index", loc="left", fontsize=8.5, pad=6)
    stop = payload["D1"]["gap_at_which_the_weaker_stops"]
    single = payload["D1"]["traffic_of_the_game_with_one_carrier"]
    gaps = _grid(0, 12, 48)
    traffic = [
        _num(out["F_both"] if gap < stop else out["F_alone"], {d.g: gap}, GAME) for gap in gaps
    ]
    right.plot([float(gap) for gap in gaps], traffic, color=COLORS["dark"])
    right.axhline(single, color=COLORS["blue"], linewidth=0.9, linestyle="--")
    right.axvline(stop, color=COLORS["muted_light"], linewidth=0.9, linestyle=":")
    right.text(
        11.8,
        single + 0.08,
        "the game's single carrier",
        fontsize=7.5,
        fontweight="bold",
        color=COLORS["blue"],
        ha="right",
    )
    right.text(stop + 0.3, 5.45, "one carrier\nleft", fontsize=7.5, fontweight="bold", va="top")
    right.text(stop - 0.3, 5.45, "two fly", fontsize=7.5, fontweight="bold", va="top", ha="right")
    right.set_xlim(0, 12)
    right.set_ylim(2.5, 6.5)
    right.set_xlabel("Gap in the value of a flight, g")
    right.set_ylabel("Total flights")
    right.set_title("Exit by inequality raises traffic", loc="left", fontsize=8.5, pad=6)
    save(fig, path)


def draw_buffer(payload: dict[str, Any], path: Path) -> None:
    fig, (left, right) = _frame(
        "A buffer changes what the measure shows,\nand hides part of the airport effect",
        "Measured delay against the time a passenger really loses, with a schedule that can be padded.",
        "Left: an early flight is credited. Right: no credit beyond on time, on a route with "
        f"H_r = {payload['D4']['route_concentration_with_no_credit']:g}; in the middle band a change in congestion "
        "moves the published time and no measured delay. Derived at round numbers, not calibrated "
        "and not estimated.",
    )
    free = d.early_counts()
    routes = _grid(0, 1, 20)[1:]
    for name, color, label, spot in (
        ("lost", COLORS["dark"], "time really lost", (0.05, 0.95)),
        ("measured", COLORS["terracotta"], "measured delay", (0.52, 0.42)),
    ):
        curve = [_num(free[name], {u.m: 1 / h, u.D: CONGESTION}, GAME, BUFFER) for h in routes]
        left.plot([float(h) for h in routes], curve, color=color)
        left.text(*spot, label, fontsize=7.5, fontweight="bold", color=color)
    left.set_xlim(0, 1)
    left.set_ylim(-0.2, 2.1)
    left.axhline(0, color=COLORS["muted_light"], linewidth=0.9)
    left.set_xlabel("Route concentration, H_r")
    left.set_ylabel("Delay")
    left.set_title("The measure moves more", loc="left", fontsize=8.5, pad=6)
    delays = _grid(0, 2, 64)[1:]
    chosen = [_on_time(delay, ROUTE) for delay in delays]
    lost = [_num(delay - item["effort"]) for delay, item in zip(delays, chosen, strict=True)]
    measured = [
        _num(delay - item["effort"] - item["buffer"])
        for delay, item in zip(delays, chosen, strict=True)
    ]
    low = payload["D4"]["published_time_absorbs_from"]
    high = payload["D4"]["published_time_absorbs_up_to"]
    right.axvspan(low, high, color=COLORS["amber"], alpha=0.18, linewidth=0)
    right.plot([float(delay) for delay in delays], lost, color=COLORS["dark"])
    right.plot([float(delay) for delay in delays], measured, color=COLORS["terracotta"])
    right.text(
        (low + high) / 2,
        0.92,
        "published time\nabsorbs it",
        fontsize=7.5,
        fontweight="bold",
        ha="center",
        va="top",
    )
    right.text(
        1.97, lost[-1] + 0.05, "time really lost", fontsize=7.5, fontweight="bold", ha="right"
    )
    right.text(
        high - 0.03,
        0.04,
        "measured delay",
        fontsize=7.5,
        fontweight="bold",
        color=COLORS["terracotta"],
        ha="right",
        va="bottom",
    )
    right.set_xlim(0, 2)
    right.set_ylim(-0.05, 1.3)
    right.set_xlabel("Congestion delay, D")
    right.set_ylabel("Delay")
    right.set_title("Where congestion goes", loc="left", fontsize=8.5, pad=6)
    save(fig, path)


def draw_repeated(payload: dict[str, Any], path: Path) -> None:
    fig, (left, right) = _frame(
        "Patience removes the route effect at one half;\nat the airport it depends on concentration",
        "Carriers hold the common action that no one gains by leaving. rho is the weight of the next period.",
        "Left: the lowest effort that can be held; from rho = 1/2 it is the same for any number of "
        "carriers. Right: against the one-period game, where patience makes delay fall faster or "
        "slower with airport concentration. Derived at round numbers, not calibrated and not estimated.",
    )
    weights = _grid(0, 1, 40)
    for count, color, label, spot in (
        (2, COLORS["blue"], "two carriers", (0.03, 0.42)),
        (4, COLORS["terracotta"], "four carriers", (0.17, 1.02)),
    ):
        curve = [_num(_held_effort(weight, count), GAME) for weight in weights]
        left.plot([float(weight) for weight in weights], curve, color=color)
        left.text(*spot, label, fontsize=7.5, fontweight="bold", color=color)
    left.axvline(0.5, color=COLORS["muted_light"], linewidth=0.9, linestyle=":")
    left.set_xlim(0, 1)
    left.set_ylim(0, 1.5)
    left.set_xlabel("Weight of the next period, rho")
    left.set_ylabel("Effort that is held")
    left.set_title("One effort for every route", loc="left", fontsize=8.5, pad=6)
    index = _grid(0, 1, 100)[1:-1]
    full = [_num(d.FULL, {u.H_a: h}) for h in index]
    steeper = [
        min(max(_num(d.SWITCH, {u.H_a: h}), 0.0), top) for h, top in zip(index, full, strict=True)
    ]
    where = [float(h) for h in index]
    right.fill_between(where, 0, steeper, color=COLORS["blue"], alpha=0.28, linewidth=0)
    right.fill_between(where, steeper, full, color=COLORS["amber"], alpha=0.28, linewidth=0)
    right.fill_between(where, full, 1, color=COLORS["sage"], alpha=0.25, linewidth=0)
    right.plot(where, full, color=COLORS["dark"], linewidth=0.9)
    right.plot(where, steeper, color=COLORS["dark"], linewidth=0.9)
    for spot, text in (
        ((0.11, 0.30), "steeper"),
        ((0.62, 0.26), "flatter"),
        ((0.55, 0.80), "joint optimum held:\nno airport effect"),
    ):
        right.text(*spot, text, fontsize=7.5, fontweight="bold", ha="center", va="center")
    right.set_xlim(0, 1)
    right.set_ylim(0, 1)
    right.grid(False)
    right.set_xlabel("Airport concentration, H_a")
    right.set_ylabel("Weight of the next period, rho")
    right.set_title("The airport effect against one period", loc="left", fontsize=8.5, pad=6)
    save(fig, path)


DRAW = {"D1": draw_unequal, "D4": draw_buffer, "D5": draw_repeated}


# ----------------------------------------------------------------- markdown
def tables(part: dict[str, Any]) -> dict[str, list[str]]:
    """Every table of a part, as the lines the report and the appendix both carry."""
    return {key: _table(val) for key, val in part.items() if isinstance(val, list)}


def write_markdown(payload: dict[str, Any]) -> str:
    meta = payload["meta"]
    lines = [
        "# Three discussions of the game: checks and illustrations",
        "",
        f"{meta['status']} Generated by `{meta['generated_by']}`; do not edit.",
        "",
        (
            "The page is `docs/study/appendix-g-three-discussions.md`, and the record of how the "
            "statements were produced is `docs/notes/discussions-2026-12-22.md`."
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
        for key, rows in tables(shown).items():
            lines += [f"**{key.replace('_', ' ')}**", "", *rows]
        loose = [
            {"quantity": key.replace("_", " "), "value": val}
            for key, val in shown.items()
            if key != "parameters" and not isinstance(val, list)
        ]
        if loose:
            lines += _table(loose)
    return "\n".join(lines).replace("\n\n\n", "\n\n").rstrip() + "\n"


def write(outdir: Path) -> dict[str, Any]:
    """Write ``discussions.json``, ``discussions.md`` and the three figures under ``outdir``."""
    payload = build()
    for part, draw in DRAW.items():
        draw(payload, outdir / FIGURES[part])
    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    (outdir / "discussions.json").write_text(text, encoding="utf-8")
    (outdir / "discussions.md").write_text(write_markdown(payload), encoding="utf-8")
    return payload
