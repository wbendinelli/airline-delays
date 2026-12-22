"""Writes :mod:`airline_delays.theory.discussions`: ``discussions.json``, ``discussions.md``, five figures.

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
    "D2": "figures/discussion_margin.svg",
    "D3": "figures/discussion_endpoints.svg",
    "D4": "figures/discussion_buffer.svg",
    "D5": "figures/discussion_repeated.svg",
}
TITLES = {
    "D1": "Airlines that are not alike",
    "D2": "What a retained passenger is worth",
    "D3": "A route has two endpoints",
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
#: D2: the fare at no sales less the unit cost. A single carrier's margin is then omega.
DEMAND = {d.S_0: sp.Integer(5)}
SUBSTITUTION = sp.Rational(2, 5)
CLOSENESS = tuple(sp.Rational(*pair) for pair in ((1, 10), (1, 4), (2, 5), (3, 4)))
#: D3: two endpoints with the same congestion cost and delay per flight. On the route that
#: weighs on them, two carriers; endpoint A has four times the other flights of B.
ENDPOINTS = {
    d.theta_A: sp.Integer(1),
    d.theta_B: sp.Integer(1),
    d.delta_A: HALF,
    d.delta_B: HALF,
}
NETWORK = {u.m: sp.Integer(2), d.L_B: sp.Integer(1), d.x_B: sp.Rational(1, 4)}
OTHERS_AT_A = sp.Integer(4)
SHARES_AT_A = tuple(sp.Rational(*pair) for pair in ((1, 4), (5, 16), (3, 8), (7, 16), (1, 2)))
OTHER_FLIGHTS = tuple(sp.Integer(count) for count in (2, 3, 4, 5))
#: H_A, H_B and how many times delta M at A is that at B.
PAIRS = (
    (HALF, sp.Rational(1, 4), 1),
    (sp.Rational(3, 4), sp.Rational(1, 4), 1),
    (sp.Integer(1), sp.Rational(1, 4), 1),
    (HALF, sp.Rational(1, 4), 2),
    (sp.Integer(1), sp.Rational(1, 4), 2),
)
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


def margin_illustration() -> dict[str, Any]:
    by = d.margins()
    forms = ("quantities", "prices")

    def size(count: int) -> dict[str, float]:
        at = {u.m: count, d.gamma: SUBSTITUTION}
        row: dict[str, float] = {"carriers": count}
        for form in forms:
            row[f"margin_{form}"] = _num(by[form], at, DEMAND)
            row[f"effort_{form}"] = _num(d.effort_at(by[form]), at, DEMAND, GAME)
        row["effort_with_the_value_fixed"] = _num(d.effort_at(u.omega), at, GAME)
        return row

    def turning(closeness: sp.Rational) -> dict[str, float]:
        at = {d.gamma: closeness}
        row: dict[str, float] = {"substitution": float(closeness)}
        for form in forms:
            number = d.CRITICAL[form].subs(at)
            row[f"turning_number_{form}"] = _num(number)
            row[f"least_delay_at_{form}"] = int(sp.ceiling(number))
        row["smooth_peak"] = _num(d.SMOOTH_PEAK, at)
        return row

    def against_two(count: int) -> dict[str, float]:
        at = {u.m: count, d.gamma: SUBSTITUTION}
        return {
            "carriers": count,
            "effort_less_two_carriers_quantities": _num(
                d.ahead_of_two("quantities"), at, DEMAND, GAME
            ),
            "ahead_while_substitution_below_quantities": _num(sp.Rational(2, count - 1)),
            "effort_less_two_carriers_prices": _num(d.ahead_of_two("prices"), at, DEMAND, GAME),
            "ahead_while_substitution_below_prices": _num(sp.Rational(2, count + 1)),
        }

    return {
        "parameters": {**_parameters(GAME, DEMAND), "gamma": float(SUBSTITUTION)},
        "substitution": float(SUBSTITUTION),
        "one_more_carrier": [size(count) for count in range(1, 7)],
        "where_entry_turns": [turning(closeness) for closeness in CLOSENESS],
        "against_two_carriers": [against_two(count) for count in range(3, 8)],
        "turning_number_with_gamma_one": _num(d.CRITICAL["quantities"], {d.gamma: 1}),
    }


def _on_the_network(share: Any, others: Any) -> dict[str, sp.Expr]:
    """Route traffic, the two shares and congestion delay at the round numbers of D3."""
    net = d.route_on_two_airports()
    given = {d.x_A: share, d.L_A: others, **NETWORK, **ENDPOINTS}
    traffic = net["F_R"].subs(given).subs(GAME)
    here = {d.F_R: traffic, **given}
    return {
        "traffic": traffic,
        "s_A": net["s_A"].subs(here),
        "s_B": net["s_B"].subs(here),
        "delay": (d.delta_A * (d.L_A + d.F_R) + d.delta_B * (d.L_B + d.F_R)).subs(here),
    }


def _share_where_the_larger_changes() -> sp.Expr:
    share = sp.Symbol("x", positive=True)
    at = _on_the_network(share, OTHERS_AT_A)
    roots = [
        root
        for root in sp.solve(sp.together(at["s_A"] - at["s_B"]), share)
        if NETWORK[d.x_B] < root < 1 / NETWORK[u.m]
    ]
    if len(roots) != 1:
        raise RuntimeError(f"expected one switch between the two shares, found {roots}")
    return roots[0]


def endpoints_illustration() -> dict[str, Any]:
    small = d.two_small_airports()
    ratio = sp.diff(small["delay"], d.H_A) / sp.diff(small["delay"], d.H_B)

    def pair(at_a: sp.Expr, at_b: sp.Expr, times: int) -> dict[str, Any]:
        value = {d.M_A: times * u.M, d.M_B: u.M, d.delta_A: u.delta, d.delta_B: u.delta}
        effect = ratio.subs({d.H_A: at_a, d.H_B: at_b}).subs(value).subs(GAME)
        return {
            "H_A": float(at_a),
            "H_B": float(at_b),
            "delta_M_at_A_over_B": times,
            "effect_of_H_A_over_effect_of_H_B": _num(effect),
            "moves_delay_more": "the more concentrated" if effect > 1 else "the less concentrated",
        }

    def row(share: Any, others: Any) -> dict[str, Any]:
        at = _on_the_network(share, others)
        return {
            "share_at_A": float(share),
            "other_flights_at_A": float(others),
            "route_traffic": _num(at["traffic"]),
            "s_A": _num(at["s_A"]),
            "s_B": _num(at["s_B"]),
            "larger": "A" if at["s_A"] > at["s_B"] else "B",
            "larger_share": _num(max(at["s_A"], at["s_B"])),
            "congestion_delay": _num(at["delay"]),
        }

    return {
        "parameters": _parameters(GAME, ENDPOINTS, NETWORK),
        "a_small_route": [pair(*given) for given in PAIRS],
        "the_share_flown_at_A": [row(share, OTHERS_AT_A) for share in SHARES_AT_A],
        "share_at_A_where_the_larger_changes": _num(_share_where_the_larger_changes()),
        "other_flights_at_A": [row(NETWORK[d.x_B], others) for others in OTHER_FLIGHTS],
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
        "D2": margin_illustration(),
        "D3": endpoints_illustration(),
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


def draw_margin(payload: dict[str, Any], path: Path) -> None:
    fig, (left, right) = _frame(
        "When the margin falls with entry,\none more carrier helps only up to a point",
        "On-time effort on a route when a retained passenger is worth the margin competition leaves.",
        f"Left: gamma = {payload['D2']['parameters']['gamma']:g}; the rising line is the game of "
        "chapter 9, where the value is fixed. Right: the number of carriers at which one more "
        "stops lowering delay; in the band between the lines the answer depends on whether carriers "
        "choose quantities or fares. Derived at round numbers, not calibrated and not estimated.",
    )
    by = d.margins()
    sizes = list(range(1, 9))
    for curve, color, label, spot in (
        (d.effort_at(u.omega), COLORS["dark"], "value fixed", (2.5, 1.3)),
        (d.effort_at(by["quantities"]), COLORS["blue"], "quantities", (5.6, 0.86)),
        (d.effort_at(by["prices"]), COLORS["terracotta"], "prices", (6.3, 0.52)),
    ):
        effort = [_num(curve, {u.m: size, d.gamma: SUBSTITUTION}, DEMAND, GAME) for size in sizes]
        left.plot(sizes, effort, color=color, marker="o", markersize=3.2)
        left.text(*spot, label, fontsize=7.5, fontweight="bold", color=color)
    left.set_xlim(0.7, 8.3)
    left.set_ylim(0.2, 1.5)
    left.set_xlabel("Carriers on the route, m")
    left.set_ylabel("Effort")
    left.set_title("Effort peaks at three carriers", loc="left", fontsize=8.5, pad=6)
    closeness = _grid(0, 1, 60)[3:]
    where = [float(value) for value in closeness]
    turns = {
        form: [_num(d.CRITICAL[form], {d.gamma: value}) for value in closeness]
        for form in ("quantities", "prices")
    }
    right.fill_between(where, 1, turns["prices"], color=COLORS["sage"], alpha=0.25, linewidth=0)
    right.fill_between(
        where, turns["prices"], turns["quantities"], color=COLORS["amber"], alpha=0.25, linewidth=0
    )
    right.plot(where, turns["quantities"], color=COLORS["blue"])
    right.plot(where, turns["prices"], color=COLORS["terracotta"])
    for spot, text, color in (
        ((0.08, 1.5), "one more carrier\nlowers delay", COLORS["dark"]),
        ((0.66, 5.2), "one more carrier\nraises delay", COLORS["dark"]),
        ((0.43, 3.12), "quantities", COLORS["blue"]),
        ((0.5, 1.33), "prices", COLORS["terracotta"]),
    ):
        right.text(*spot, text, fontsize=7.5, fontweight="bold", color=color, va="center")
    right.set_xlim(0.05, 1)
    right.set_ylim(1, 7)
    right.set_xlabel("How close substitutes the carriers are, gamma")
    right.set_ylabel("Carriers on the route, m")
    right.set_title("Closer substitutes, fewer carriers", loc="left", fontsize=8.5, pad=6)
    save(fig, path)


def draw_endpoints(payload: dict[str, Any], path: Path) -> None:
    fig, (left, right) = _frame(
        "With two endpoints, delay can rise or fall\nwith the larger of the two shares",
        "A route whose carriers also fly part of the other traffic of its two airports.",
        "Left: a carrier's share of traffic at each endpoint as it flies more of the other flights "
        "of A, the busier one. Right: congestion delay against the larger share on that path and on "
        "one where A only gains other flights; the dot is where both start. Derived at round numbers, "
        "not calibrated and not estimated.",
    )
    low, high = NETWORK[d.x_B], 1 / NETWORK[u.m]
    shares = [low + (high - low) * sp.Rational(step, 40) for step in range(41)]
    path_x = [_on_the_network(share, OTHERS_AT_A) for share in shares]
    where = [float(share) for share in shares]
    for name, color, spot in (
        ("s_A", COLORS["blue"], (0.36, 0.472)),
        ("s_B", COLORS["terracotta"], (0.42, 0.362)),
    ):
        left.plot(where, [_num(at[name]) for at in path_x], color=color)
        left.text(*spot, f"share at {name[-1]}", fontsize=7.5, fontweight="bold", color=color)
    switch = payload["D3"]["share_at_A_where_the_larger_changes"]
    left.axvline(switch, color=COLORS["muted_light"], linewidth=0.9, linestyle=":")
    left.text(switch - 0.006, 0.505, "B larger", fontsize=7.5, fontweight="bold", ha="right")
    left.text(switch + 0.006, 0.505, "A larger", fontsize=7.5, fontweight="bold")
    left.set_xlim(float(low), float(high))
    left.set_ylim(0.3, 0.52)
    left.set_xlabel("Share of A's other flights a carrier flies, x_A")
    left.set_ylabel("A carrier's share of traffic")
    left.set_title("The larger share changes endpoint", loc="left", fontsize=8.5, pad=6)
    larger = [_num(max(at["s_A"], at["s_B"])) for at in path_x]
    right.plot(larger, [_num(at["delay"]) for at in path_x], color=COLORS["dark"])
    others = [2 + sp.Rational(3 * step, 30) for step in range(31)]
    path_l = [_on_the_network(NETWORK[d.x_B], count) for count in others]
    right.plot(
        [_num(max(at["s_A"], at["s_B"])) for at in path_l],
        [_num(at["delay"]) for at in path_l],
        color=COLORS["amber"],
    )
    for spot, text, color in (
        ((0.428, 3.76), "more of A's flights flown\nby the route's carriers", COLORS["dark"]),
        ((0.416, 3.38), "more other flights at A", COLORS["amber"]),
    ):
        right.text(*spot, text, fontsize=7.5, fontweight="bold", color=color, va="center")
    start = _on_the_network(NETWORK[d.x_B], OTHERS_AT_A)
    right.plot(
        [_num(max(start["s_A"], start["s_B"]))],
        [_num(start["delay"])],
        linestyle="none",
        marker="o",
        markersize=4,
        color=COLORS["dark"],
    )
    right.set_xlim(0.37, 0.51)
    right.set_ylim(3.25, 4.05)
    right.set_xlabel("The larger of the two shares")
    right.set_ylabel("Congestion delay")
    right.set_title("One game, slopes of either sign", loc="left", fontsize=8.5, pad=6)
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


DRAW = {
    "D1": draw_unequal,
    "D2": draw_margin,
    "D3": draw_endpoints,
    "D4": draw_buffer,
    "D5": draw_repeated,
}


# ----------------------------------------------------------------- markdown
def tables(part: dict[str, Any]) -> dict[str, list[str]]:
    """Every table of a part, as the lines the report and the appendix both carry."""
    return {key: _table(val) for key, val in part.items() if isinstance(val, list)}


def write_markdown(payload: dict[str, Any]) -> str:
    meta = payload["meta"]
    lines = [
        "# Five discussions of the game: checks and illustrations",
        "",
        f"{meta['status']} Generated by `{meta['generated_by']}`; do not edit.",
        "",
        (
            "The page is `docs/study/appendix-g-discussions-of-the-game.md`, the record of how the "
            "statements were produced is `docs/notes/discussions-2026-12-22.md`, and the sessions "
            "themselves are under `discussions/2026-12-22/`."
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
    """Write ``discussions.json``, ``discussions.md`` and the five figures under ``outdir``."""
    payload = build()
    for part, draw in DRAW.items():
        draw(payload, outdir / FIGURES[part])
    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    (outdir / "discussions.json").write_text(text, encoding="utf-8")
    (outdir / "discussions.md").write_text(write_markdown(payload), encoding="utf-8")
    return payload
