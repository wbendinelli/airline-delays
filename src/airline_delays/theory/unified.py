"""One game for two literatures: an airport stage, a route stage and one delay equation.

Bendinelli, Bettini & Oliveira (2016, *Transportation Research Part A* 85,
39-52, doi 10.1016/j.tra.2016.01.001) has no formal model. It has a conceptual
one (its Section 2 and Fig. 1): H1, airport concentration raises the incentive
to internalise congestion; H2, route concentration lowers the incentive to
keep the schedule; H3, with H3a and H3b, low-cost entry changes both
incentives, with no sign imposed. This module writes those words as a game,
after the fact: it is exposition, not a test of the article.

The delay of carrier ``i`` on route ``r`` out of airport ``a`` is

    d_ir = delta F_a - e_ir

traffic at the airport times the delay each flight adds, less the on-time
effort of the carrier on the route. H1 lives in the first term, H2 in the
second.

Every statement carries a mark. ``Formalisation``: the article says it in
words and the game writes it. ``Extension``: the article does not say it.
``Variant``: an alternative that is not adopted.

Every :class:`Check` starts from a profit or welfare function and derives the
statement; no first-order condition is typed in. Each check also carries a
``control``: the same test applied to a neighbouring model in which the
statement is false (a mechanism switched off, a wrong closed form). The control
must be rejected, which is what shows that the check can fail.

sympy checks that the statements follow from the assumptions. It says nothing
about whether the assumptions hold, and nothing here is estimated.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

import sympy as sp

FORMALISATION = "Formalisation"
EXTENSION = "Extension"
VARIANT = "Variant"

# ------------------------------------------------------------------- symbols
#: Airport stage. ``M`` is the net value of the first flight, ``beta`` the slope
#: of demand, ``theta = (v_a + kappa) delta`` the congestion cost one flight
#: imposes on each flight, ``n`` the number of symmetric carriers.
M, beta, theta, delta, v_a, kappa = sp.symbols("M beta theta delta v_a kappa", positive=True)
n, F, f_i, R = sp.symbols("n F f_i R", positive=True)
H_a, H_r = sp.symbols("H_a H_r", positive=True)
#: Route stage. ``v`` is what a passenger pays for a unit of punctuality, ``k``
#: the cost of effort, ``phi sigma omega`` the discounted value of the
#: passengers that relative effort retains, ``m`` the number of carriers.
v, k, phi, sigma, omega, m = sp.symbols("v k phi sigma omega m", positive=True)
e, e_bar, q, Q_o, D = sp.symbols("e e_bar q Q_o D", positive=True)
A, B, c, S_0 = sp.symbols("A B c S_0", positive=True)
#: Low-cost entry. ``x`` is the share of all peak flights, the entrant's included, that the
#: incumbents move away.
x = sp.Symbol("x", real=True)
H_0, gap = sp.symbols("H_0 gap", positive=True)
s = sp.Symbol("s", real=True)
P_e, K_e, eta, k_s, G = sp.symbols("P K_e eta k_s G", positive=True)
b_M, b_D, Pi_M, Pi_D, pi_E = sp.symbols("b_M b_D Pi_M Pi_D pi_E", real=True)
Delta_v, Delta_omega = sp.symbols("Delta_v Delta_omega", real=True)
#: Auxiliary positive numbers that put ``n > n*`` and ``H < 1`` into sympy's signs.
_j, _z = sp.symbols("j z", positive=True)


# ---------------------------------------------------------------- utilities
def _equal(left: sp.Expr, right: Any) -> bool:
    return sp.simplify(left - right) == 0


def _positive(expr: sp.Expr) -> bool:
    """True only if sympy proves the sign from the symbols' own assumptions."""
    return bool(sp.factor(sp.simplify(expr)).is_positive)


def _below_one(expr: sp.Expr, h: sp.Symbol = H_r) -> sp.Expr:
    """``expr`` with the concentration ``h`` in (0, 1), written ``1/(1 + z)``."""
    return expr.subs(h, 1 / (1 + _z))


def _solve(condition: sp.Expr, unknown: sp.Symbol) -> sp.Expr:
    roots = sp.solve(condition, unknown)
    if len(roots) != 1:
        raise RuntimeError(f"expected one root in {unknown}, found {roots}")
    return sp.simplify(roots[0])


# ------------------------------------------------------------- airport stage
@lru_cache(maxsize=1)
def airport_stage() -> dict[str, sp.Expr]:
    """Traffic under four behaviours of ``n`` symmetric carriers, and the planner's.

    A carrier with ``f_i`` flights against ``R`` rival flights earns
    ``f_i (M - beta F - theta F)``. It may or may not take into account that its
    own flight moves the fare (``beta``) and the delay of its own flights
    (``theta``). A side it ignores is held at the equilibrium value.
    """
    fixed = sp.Symbol("F_fixed", positive=True)

    def first_order(own_price: bool, own_delay: bool) -> sp.Expr:
        total = f_i + R
        fare = M - beta * (total if own_price else fixed)
        congestion = theta * (total if own_delay else fixed)
        return sp.diff(f_i * (fare - congestion), f_i).subs(
            {fixed: F, f_i: F / n, R: F * (n - 1) / n}
        )

    cournot = first_order(True, True)
    no_internalisation = first_order(True, False)
    welfare = M * F - beta * F**2 / 2 - theta * F**2
    profit = f_i * (M - (beta + theta) * (f_i + R))
    return {
        "F_cournot": _solve(cournot, F),
        "F_no_internalisation": _solve(no_internalisation, F),
        "F_internalisation_only": _solve(first_order(False, True), F),
        "F_price_taking": _solve(first_order(False, False), F),
        "F_efficient": _solve(sp.diff(welfare, F), F),
        "internalised_share": sp.simplify((no_internalisation - cournot) / (theta * F)),
        "second_order": sp.simplify(sp.diff(profit, f_i, 2)),
    }


def traffic(h: Any = H_a) -> sp.Expr:
    """Equilibrium traffic as a function of airport concentration, ``H_a = 1/n``."""
    return sp.simplify(airport_stage()["F_cournot"].subs(n, 1 / h))


# --------------------------------------------------------------- route stage
def _profit_per_passenger_cost() -> sp.Expr:
    """Fare ``A - B Q - v (D - e)``, unit cost ``c`` and effort cost ``k e^2/2`` per passenger."""
    return q * (A - B * (q + Q_o) - v * (D - e) - c - k * e**2 / 2)


@lru_cache(maxsize=1)
def route_stage() -> dict[str, sp.Expr]:
    """On-time effort with the market-share channel, and the two reference cases without it.

    A passenger who meets a delay redistributes over the ``m`` carriers of the
    route, so a share ``(m - 1)/m`` of the disappointed leaves. Relative effort
    ``e - e_bar`` moves that flow at the rate ``sigma``, and a passenger kept is
    worth ``omega``, discounted by ``phi``.
    """
    retained = phi * sigma * omega * (m - 1) / m * q * (e - e_bar)
    with_channel = _profit_per_passenger_cost() + retained
    effort = _solve(sp.diff(with_channel, e) / q, e)
    per_passenger = _solve(sp.diff(_profit_per_passenger_cost(), e) / q, e)
    station = q * (A - B * (q + Q_o) - v * (D - e) - c) - k * e**2 / 2
    solution = sp.solve(
        [sp.diff(station, q).subs(Q_o, (m - 1) * q), sp.diff(station, e)], [q, e], dict=True
    )[0]
    return {
        "effort_m": effort,
        "effort": sp.simplify(effort.subs(m, 1 / H_r)),
        "effort_reference_per_passenger_cost": per_passenger,
        "effort_reference_station_cost": sp.simplify(solution[e].subs(A, S_0 + c + v * D)),
        "station_second_order": sp.simplify(sp.hessian(station, (q, e)).det()),
        "second_order": sp.simplify(sp.diff(with_channel, e, 2)),
    }


# ----------------------------------------------------------- the one equation
def delay(h_a: Any = H_a, h_r: Any = H_r) -> sp.Expr:
    """``d = delta F(H_a) - e(H_r)``: both concentrations in one equation."""
    return delta * traffic(h_a) - route_stage()["effort"].subs(H_r, h_r)


def symmetric_slope() -> sp.Expr:
    """The one slope left when every route has the airport's concentration, ``H``."""
    h = sp.Symbol("H", positive=True)
    return sp.simplify(sp.diff(delay(h, h), h))


def symmetric_threshold() -> sp.Expr:
    """The concentration at which the slope under route symmetry changes sign."""
    return sp.sqrt(delta * M * k / ((beta + theta) * phi * sigma * omega)) - 1


@lru_cache(maxsize=1)
def joint_profit() -> dict[str, sp.Expr]:
    """Both choices out of one profit function, when effort's value also enters the flights choice.

    A share ``w`` of each carrier's flights is on routes with ``m`` carriers;
    the value of effort there adds to what a flight is worth. Flights and
    efforts are chosen together.
    """
    w = sp.Symbol("w", positive=True)
    value = v * e - k * e**2 / 2 + phi * sigma * omega * (m - 1) / m * (e - e_bar)
    profit = f_i * (M - (beta + theta) * (f_i + R) + w * value)
    effort = _solve(sp.diff(profit, e) / (f_i * w), e)
    condition = sp.diff(profit, f_i).subs(e_bar, e).subs(e, effort)
    flights = _solve(condition.subs({f_i: F / n, R: F * (n - 1) / n}), F)
    in_h = {m: 1 / H_r, n: 1 / H_a}
    effort_h, flights_h = sp.simplify(effort.subs(in_h)), sp.simplify(flights.subs(in_h))
    return {"w": w, "effort": effort_h, "F": flights_h, "delay": delta * flights_h - effort_h}


# ------------------------------------------------- one concentration left out
@lru_cache(maxsize=1)
def short_regressions() -> dict[str, sp.Expr]:
    """Population slopes when one of two correlated regressors is left out.

    ``d = a H_a + b H_r + u`` with ``u`` uncorrelated with both. The short slope
    minimises the mean squared error of a projection on one regressor.
    """
    a = sp.Symbol("a", negative=True)
    b, var_a, var_r, cov = sp.symbols("b V_a V_r C", positive=True)
    g = sp.Symbol("g", real=True)
    cov_d_a, cov_d_r = a * var_a + b * cov, a * cov + b * var_r
    on_airport = _solve(sp.diff(g**2 * var_a - 2 * g * cov_d_a, g), g)
    on_route = _solve(sp.diff(g**2 * var_r - 2 * g * cov_d_r, g), g)
    return {
        "a": a,
        "b": b,
        "V_a": var_a,
        "V_r": var_r,
        "C": cov,
        "airport_alone": sp.expand(on_airport),
        "route_alone": sp.expand(on_route),
    }


def _short_slopes_move_against_their_sign(cov_sign: int = 1) -> bool:
    r = short_regressions()
    flip = {r["C"]: cov_sign * r["C"]}
    return bool(
        (r["airport_alone"].subs(flip) - r["a"]).is_positive
        and (r["route_alone"].subs(flip) - r["b"]).is_negative
    )


def _never_both_reversed() -> bool:
    """Both short slopes reversed would need ``C^2 > V_a V_r``, which no covariance allows.

    ``airport_alone * V_a > 0`` reads ``b C > |a| V_a`` and ``route_alone * V_r < 0``
    reads ``|a| C > b V_r``. Multiplied, they give ``|a| b (C^2 - V_a V_r) > 0``.
    """
    r = short_regressions()
    a, b, var_a, var_r, cov = r["a"], r["b"], r["V_a"], r["V_r"], r["C"]
    products = (b * cov) * (-a * cov) - (-a * var_a) * (b * var_r)
    return (
        _equal(r["airport_alone"] * var_a, b * cov - (-a) * var_a)
        and _equal(-r["route_alone"] * var_r, (-a) * cov - b * var_r)
        and _equal(products, -a * b * (cov**2 - var_a * var_r))
    )


# --------------------------------------------------------------- the entrant
def delay_with_entrant(h_a: Any = H_a, h_r: Any = H_r) -> sp.Expr:
    """``d = delta (1 - x) F(H_a) - e(H_r)``: ``x`` is the share of all peak flights the incumbents
    move away."""
    return delta * (1 - x) * traffic(h_a) - route_stage()["effort"].subs(H_r, h_r)


def entry_effect() -> sp.Expr:
    """Delay after less delay before, on a route the entrant does not fly.

    Entry lowers airport concentration from ``H_0`` to ``H_0 - gap``; the route's
    own concentration does not move, so the route term cancels.
    """
    return sp.simplify(delay_with_entrant(H_0 - gap) - delay(H_0))


def full_offset_response() -> sp.Expr:
    """The response at which entry leaves the delay of a non-entered route unchanged."""
    return _solve(sp.numer(sp.together(entry_effect())), x)


@lru_cache(maxsize=1)
def scheduling_response() -> dict[str, sp.Expr]:
    """The incumbent's scheduling level ``s`` without and with a low-cost carrier in the city.

    ``s`` earns ``b_M`` per unit while the incumbent is alone and ``b_D`` once
    the entrant is on the route, and costs ``k_s s^2/2``. The entrant arrives
    with probability ``P``. ``anticipation`` holds ``P`` fixed. ``deterrence``
    lets the schedule lower it: the entrant earns ``pi_E - eta s`` against an
    entry cost uniform on ``[0, K_e]``.
    """
    alone, contested = Pi_M + b_M * s, Pi_D + b_D * s
    cost = k_s * s**2 / 2
    baseline = _solve(sp.diff(alone - cost, s), s)
    anticipated = _solve(sp.diff((1 - P_e) * alone + P_e * contested - cost, s), s)
    entry = (pi_E - eta * s) / K_e
    value = (1 - entry) * alone + entry * contested - cost
    return {
        "baseline": baseline,
        "anticipation": sp.simplify(anticipated - baseline),
        "deterrence_marginal": sp.simplify(sp.diff(value, s).subs(s, baseline)),
        "deterrence_expected_form": sp.simplify(
            eta / K_e * (alone - contested).subs(s, baseline)
            + entry.subs(s, baseline) * (b_D - b_M)
        ),
        "deterrence_in_G": eta / K_e * G + P_e * (b_D - b_M),
        "deterrence_second_order": sp.simplify(sp.diff(value, s, 2)),
        "deterrence_response": sp.simplify(_solve(sp.diff(value, s), s) - baseline),
    }


def _takes_both_signs(expr: sp.Expr) -> bool:
    """``expr`` rises strictly and linearly in ``b_D`` and has one root, so both signs occur."""
    if b_D not in expr.free_symbols or not _positive(sp.diff(expr, b_D)):
        return False
    return sp.diff(expr, b_D, 2) == 0 and len(sp.solve(expr, b_D)) == 1


def route_response() -> sp.Expr:
    """Change in the route term of delay if entry moves ``v`` and ``omega``: H3b, signs left free.

    The airport term, which entry also moves, is the subject of ``H3a-moderation``.
    """
    effort = route_stage()["effort"]
    after = effort.subs({v: v + Delta_v, omega: omega + Delta_omega}, simultaneous=True)
    return sp.simplify(effort - after)


# --------------------------------------------------------- toll and efficiency
@lru_cache(maxsize=1)
def toll_stage() -> dict[str, sp.Expr]:
    """The per-flight charge that takes Cournot traffic to the efficient level."""
    tau = sp.Symbol("tau", real=True)
    stage = airport_stage()
    profit = f_i * (M - tau - (beta + theta) * (f_i + R))
    condition = sp.diff(profit, f_i).subs({f_i: F / n, R: F * (n - 1) / n})
    n_star = _solve(sp.numer(sp.together(stage["F_cournot"] - stage["F_efficient"])), n)
    return {
        "toll": _solve(condition.subs(F, stage["F_efficient"]), tau),
        "n_star": n_star,
        "H_star": sp.simplify(1 / n_star),
        "F_efficient": stage["F_efficient"],
    }


def congestion_slope() -> sp.Expr:
    """``dD/dH_a`` with ``theta = (v_a + kappa) delta`` written out."""
    return sp.simplify(sp.diff(delta * traffic().subs(theta, (v_a + kappa) * delta), H_a))


@lru_cache(maxsize=1)
def unequal_duopoly() -> dict[str, sp.Expr]:
    """Two carriers whose net values are ``M + g`` and ``M - g``: traffic and concentration."""
    g, f_1, f_2 = sp.symbols("g f_1 f_2", positive=True)
    conditions = [
        sp.diff(own * (net - (beta + theta) * (f_1 + f_2)), own)
        for own, net in ((f_1, M + g), (f_2, M - g))
    ]
    flights = sp.solve(conditions, [f_1, f_2], dict=True)[0]
    total = sp.simplify(flights[f_1] + flights[f_2])
    hhi = sp.simplify((flights[f_1] ** 2 + flights[f_2] ** 2) / total**2)
    return {"g": g, "F": total, "HHI": hhi}


def eroding_value_factor() -> sp.Expr:
    """The route factor if ``omega`` fell with rivals at the Cournot rate ``1/(m + 1)``."""
    return sp.simplify(((m - 1) / m / (m + 1)).subs(m, 1 / H_r))


# -------------------------------------------------------------------- checks
@dataclass(frozen=True)
class Check:
    """One statement, how it is checked, and a neighbouring false statement it must reject."""

    id: str
    mark: str
    kind: str
    statement: str
    article: str
    check: Callable[[], bool]
    control_statement: str
    control: Callable[[], bool]


NOT_THERE = "not in the article"


def _checks() -> tuple[Check, ...]:
    air, route, joint = airport_stage(), route_stage(), joint_profit()
    toll, response, short = toll_stage(), scheduling_response(), short_regressions()
    unequal, w = unequal_duopoly(), joint["w"]
    F_C, F_0, F_1 = air["F_cournot"], air["F_no_internalisation"], air["F_internalisation_only"]
    F_PT, F_S = air["F_price_taking"], air["F_efficient"]
    cut = F_PT - F_C
    effort, retention = route["effort"], phi * sigma * omega / k
    h = sp.Symbol("H", positive=True)
    slope, threshold = symmetric_slope(), symmetric_threshold()
    erosion = eroding_value_factor()
    F_form = M / ((beta + theta) * (1 + H_a))
    # A station's problem in passengers and effort is concave when 2 B k > v^2;
    # mu is that margin. The number of carriers is one, or more than one.
    station = route["effort_reference_station_cost"]
    concave = {B: (sp.Symbol("mu", positive=True) + v**2) / (2 * k)}
    counts = ({m: 1}, {m: 1 + _j})
    station_slope = sp.diff(station, m).subs(concave)
    half = sp.Rational(1, 2)
    inside = {delta: 2, M: 1, k: 1, beta: half, theta: half, phi: 1, sigma: 1, omega: 1}
    return (
        Check(
            "H1-share",
            FORMALISATION,
            "proposition",
            "A carrier takes into account its own share of the congestion a flight causes: with "
            "symmetric carriers the internalised share is 1/n = H_a",
            "H1, Section 2.1, p. 40",
            lambda: (
                _equal(air["internalised_share"], 1 / n) and bool(air["second_order"].is_negative)
            ),
            "the carrier takes all of it into account",
            lambda: _equal(air["internalised_share"], 1),
        ),
        Check(
            "H1-traffic",
            FORMALISATION,
            "proposition",
            "Equilibrium traffic is M / ((beta + theta)(1 + H_a))",
            "H1, Section 2.1, p. 40",
            lambda: _equal(F_C.subs(n, 1 / H_a), F_form),
            "the same form holds when carriers ignore their own congestion",
            lambda: _equal(F_0.subs(n, 1 / H_a), F_form),
        ),
        Check(
            "H1-sign",
            FORMALISATION,
            "proposition",
            "Delay falls as airport concentration rises: dd/dH_a < 0",
            "H1, Section 2.1, p. 40; Section 4, p. 49",
            lambda: _positive(-sp.diff(delay(), H_a)),
            "delay also falls when carriers take fare and delay as given",
            lambda: _positive(sp.diff(F_PT, n)),
        ),
        Check(
            "H2-effort",
            FORMALISATION,
            "proposition",
            "On-time effort is (v + phi sigma omega (1 - H_r)) / k",
            "H2, Section 2.2, p. 41",
            lambda: (
                _equal(effort, (v + phi * sigma * omega * (1 - H_r)) / k)
                and bool(route["second_order"].is_negative)
            ),
            "the same effort is chosen without the market-share channel",
            lambda: _equal(route["effort_reference_per_passenger_cost"], effort),
        ),
        Check(
            "H2-sign",
            FORMALISATION,
            "proposition",
            "Delay rises with route concentration, at the constant rate phi sigma omega / k",
            "H2, Section 2.2, p. 41; equation (1), p. 44",
            lambda: _equal(sp.diff(delay(), H_r), retention) and _positive(sp.diff(delay(), H_r)),
            "delay still rises when relative effort moves no passenger (sigma = 0)",
            lambda: _positive(sp.diff(delay(), H_r).subs(sigma, 0)),
        ),
        Check(
            "H2-monopoly",
            FORMALISATION,
            "corollary",
            "On a monopoly route the retention term is zero: effort is v/k",
            "H2, Section 2.2, p. 41",
            lambda: _equal(effort.subs(H_r, 1), v / k),
            "the retention term is also zero on a duopoly route",
            lambda: _equal(effort.subs(H_r, half), v / k),
        ),
        Check(
            "S23-parallel",
            FORMALISATION,
            "proposition",
            "The two signs hold together, also when flights and effort come out of one profit "
            "function and the value of effort enters the flights choice (airport sign: wherever "
            "traffic is positive)",
            "Section 2.3, p. 41",
            lambda: (
                _equal(joint["effort"], effort)
                and _equal(joint["F"].subs(w, 0), F_form)
                and _equal(sp.diff(joint["F"], H_a), -joint["F"] / (1 + H_a))
                and _positive(_below_one(sp.diff(joint["delay"], H_r)))
            ),
            "with sigma = 0 the route sign still holds",
            lambda: _positive(_below_one(sp.diff(joint["delay"], H_r)).subs(sigma, 0)),
        ),
        Check(
            "S23-symmetry",
            FORMALISATION,
            "proposition",
            "Under route symmetry (H_r = H_a = H) one slope carries both effects: "
            "phi sigma omega / k - delta M / ((beta + theta)(1 + H)^2)",
            "Section 2.3, p. 41",
            lambda: _equal(slope, retention - delta * M / ((beta + theta) * (1 + h) ** 2)),
            "the slope is the airport effect alone",
            lambda: _equal(slope, -delta * M / ((beta + theta) * (1 + h) ** 2)),
        ),
        Check(
            "S23-either-sign",
            FORMALISATION,
            "proposition",
            "That slope is negative below H = sqrt(delta M k / ((beta + theta) phi sigma omega)) - 1 "
            "and positive above it, and the change of sign can fall inside (0, 1)",
            "Section 2.3, p. 41",
            lambda: (
                _equal(slope.subs(h, threshold), 0)
                and _positive(sp.diff(slope, h))
                and bool(0 < threshold.subs(inside) < 1)
            ),
            "without the route channel the slope also reaches zero",
            lambda: _equal(slope.subs(sigma, 0), 0),
        ),
        Check(
            "S5-short",
            FORMALISATION,
            "proposition",
            "With a < 0, b > 0 and positively correlated concentrations, the slope on either one "
            "alone moves against its own sign: a + b C/V_a > a and b + a C/V_r < b",
            "Section 5, p. 50, for the route coefficient",
            lambda: (
                _equal(short["airport_alone"], short["a"] + short["b"] * short["C"] / short["V_a"])
                and _equal(
                    short["route_alone"], short["b"] + short["a"] * short["C"] / short["V_r"]
                )
                and _short_slopes_move_against_their_sign()
            ),
            "the same holds when the two concentrations are negatively correlated",
            lambda: _short_slopes_move_against_their_sign(-1),
        ),
        Check(
            "S5-one-reversal",
            EXTENSION,
            "proposition",
            "A short slope can pass zero, but never both at once: that would need C^2 > V_a V_r",
            NOT_THERE,
            _never_both_reversed,
            "a single short slope cannot pass zero either",
            lambda: (
                not bool(
                    short["airport_alone"].subs(
                        {short["a"]: -1, short["b"]: 3, short["C"]: 1, short["V_a"]: 2}
                    )
                    > 0
                )
            ),
        ),
        Check(
            "H3a-spillover",
            FORMALISATION,
            "by construction",
            "A response in the airport term lowers the delay of every route of the city by "
            "delta x F(H_a), whatever the route's own concentration",
            "H3a, Section 2.4, p. 42; Section 4, p. 49",
            lambda: (
                _equal(delay() - delay_with_entrant(), delta * x * traffic())
                and sp.simplify(sp.diff(delay() - delay_with_entrant(), H_r)) == 0
            ),
            "a response in the route term is also the same whatever the route's concentration",
            lambda: sp.simplify(sp.diff(route_response(), H_r)) == 0,
        ),
        Check(
            "H3a-moderation",
            FORMALISATION,
            "proposition",
            "On a route the entrant does not fly, entry alone raises delay because H_a falls; a "
            "response x > 0 moderates the rise and offsets it in full at (H_0 - H_1)/(1 + H_0)",
            "Section 4, p. 49; Section 6, p. 51",
            lambda: (
                _positive(entry_effect().subs(x, 0).subs(H_0, gap + _z))
                and _positive(-sp.diff(entry_effect(), x).subs(H_0, gap + _z))
                and _equal(full_offset_response(), gap / (1 + H_0))
            ),
            "entry raises delay even at the full response x = 1",
            lambda: _positive(entry_effect().subs(x, 1).subs(H_0, gap + _z)),
        ),
        Check(
            "H3a-free-sign",
            FORMALISATION,
            "proposition",
            "A response chosen in anticipation of entry changes the schedule by P (b_D - b_M)/k_s: "
            "positive if the schedule is worth more against the entrant, negative if worth less",
            "H3, Section 2.4, p. 42; Section 6, p. 51",
            lambda: (
                _equal(response["anticipation"], P_e * (b_D - b_M) / k_s)
                and _takes_both_signs(response["anticipation"])
            ),
            "with no entrant in the city (P = 0) the sign is still open",
            lambda: _takes_both_signs(response["anticipation"].subs(P_e, 0)),
        ),
        Check(
            "H3b-free-sign",
            FORMALISATION,
            "by construction",
            "If entry moves v and omega, the route term of delay moves by "
            "-(Delta_v + phi sigma (1 - H_r) Delta_omega)/k: no sign without a sign on those two",
            "H3b, Section 2.4, p. 42",
            lambda: _equal(
                route_response(), -(Delta_v + phi * sigma * (1 - H_r) * Delta_omega) / k
            ),
            "the size of the change does not depend on the route's concentration",
            lambda: _equal(route_response(), route_response().subs(H_r, 1)),
        ),
        # ------------------------------------------------------ extensions
        Check(
            "X-cut",
            EXTENSION,
            "proposition",
            "Internalisation lowers traffic below what market power alone gives: F_0 > F_C",
            NOT_THERE,
            lambda: _positive(F_0 - F_C),
            "it does so even with no congestion cost (theta = 0)",
            lambda: _positive((F_0 - F_C).subs(theta, 0)),
        ),
        Check(
            "X-decomposition",
            EXTENSION,
            "proposition",
            "The part of the traffic cut that is internalisation depends on the order of the "
            "count: n theta/(n theta + (n + 1) beta) if it is added last, "
            "(n + 1) theta/((n + 1) theta + n beta) if it is added first, and the second is larger",
            NOT_THERE,
            lambda: (
                _equal((F_0 - F_C) / cut, n * theta / (n * theta + (n + 1) * beta))
                and _equal((F_PT - F_1) / cut, (n + 1) * theta / ((n + 1) * theta + n * beta))
                and _positive(((F_PT - F_1) - (F_0 - F_C)) / cut)
            ),
            "the two orders give the same part",
            lambda: _equal(F_0 - F_C, F_PT - F_1),
        ),
        Check(
            "X-unequal",
            EXTENSION,
            "scope",
            "With two unequal carriers, HHI rises with the inequality and total traffic does not "
            "move: the traffic result is about the number of carriers, not about any rise in HHI",
            NOT_THERE,
            lambda: (
                sp.diff(unequal["F"], unequal["g"]) == 0
                and _positive(sp.diff(unequal["HHI"], unequal["g"]))
            ),
            "traffic falls as the two carriers become unequal",
            lambda: _positive(-sp.diff(unequal["F"], unequal["g"])),
        ),
        Check(
            "X-reference-passenger",
            EXTENSION,
            "reference case",
            "Without the market-share channel and with effort paid per passenger, effort is v/k "
            "for any number of carriers",
            NOT_THERE,
            lambda: _equal(route["effort_reference_per_passenger_cost"], v / k),
            "with the channel, effort is v/k as well",
            lambda: _equal(route["effort_m"], v / k),
        ),
        Check(
            "X-reference-station",
            EXTENSION,
            "reference case",
            "Without the channel and with effort paid per station, effort is "
            "v S_0/(B k (m + 1) - v^2); when the station's problem is concave, 2 B k > v^2, it "
            "is positive and falls with the number of carriers",
            NOT_THERE,
            lambda: (
                _equal(station, v * S_0 / (B * k * (m + 1) - v**2))
                and _equal(route["station_second_order"], 2 * B * k - v**2)
                and all(
                    _positive(station.subs(concave).subs(count))
                    and _positive(-station_slope.subs(count))
                    for count in counts
                )
            ),
            "it rises with the number of carriers, as H2 needs",
            lambda: any(_positive(station_slope.subs(count)) for count in counts),
        ),
        Check(
            "E1-n-star",
            EXTENSION,
            "proposition",
            "Cournot traffic is efficient at n* = 1 + beta/theta",
            NOT_THERE,
            lambda: _equal(toll["n_star"], 1 + beta / theta),
            "it is efficient under monopoly",
            lambda: _equal(toll["n_star"], 1),
        ),
        Check(
            "E1-H-star",
            EXTENSION,
            "corollary",
            "The efficient airport concentration is theta/(beta + theta)",
            NOT_THERE,
            lambda: _equal(toll["H_star"], theta / (beta + theta)),
            "it is beta/(beta + theta)",
            lambda: _equal(toll["H_star"], beta / (beta + theta)),
        ),
        Check(
            "E1-toll",
            EXTENSION,
            "proposition",
            "The first-best toll is theta F*(1 - 1/n) - beta F*/n: the congestion a carrier leaves "
            "out, less its market power",
            NOT_THERE,
            lambda: _equal(toll["toll"], theta * F_S * (1 - 1 / n) - beta * F_S / n),
            "the toll is the congestion term alone",
            lambda: _equal(toll["toll"], theta * F_S * (1 - 1 / n)),
        ),
        Check(
            "E1-toll-sign",
            EXTENSION,
            "corollary",
            "The toll is theta F*(n - n*)/n: a charge above n*, zero at n*, a subsidy below it",
            NOT_THERE,
            lambda: (
                _equal(toll["toll"], theta * F_S * (n - toll["n_star"]) / n)
                and _positive(toll["toll"].subs(n, toll["n_star"] + _j))
                and _positive(-toll["toll"].subs(beta, theta * (n + _j - 1)))
            ),
            "the toll is a charge under monopoly",
            lambda: _positive(toll["toll"].subs(n, 1)),
        ),
        Check(
            "E1-toll-slope",
            EXTENSION,
            "corollary",
            "The toll rises with the number of carriers: (beta + theta) F*/n^2 > 0",
            NOT_THERE,
            lambda: (
                _equal(sp.diff(toll["toll"], n), (beta + theta) * F_S / n**2)
                and _positive(sp.diff(toll["toll"], n))
            ),
            "it rises at the rate of the congestion term alone",
            lambda: _equal(sp.diff(toll["toll"], n), theta * F_S / n**2),
        ),
        Check(
            "E2-congestion",
            EXTENSION,
            "proposition",
            "The airport effect is larger in size where each flight adds more delay: "
            "d|dD/dH_a|/d delta > 0",
            NOT_THERE,
            lambda: (
                _positive(-congestion_slope()) and _positive(sp.diff(-congestion_slope(), delta))
            ),
            "it is larger also when demand is flat (beta = 0)",
            lambda: _positive(sp.diff(-congestion_slope().subs(beta, 0), delta)),
        ),
        Check(
            "X-deterrence",
            EXTENSION,
            "proposition",
            "If the schedule also makes entry less likely, the marginal value of an extra response "
            "is (eta/K_e)(Pi_M - Pi_D) + P (b_D - b_M) at the schedule without the entrant; its "
            "sign is open, and it is the sign of the response when the problem is concave",
            NOT_THERE,
            lambda: (
                _equal(response["deterrence_marginal"], response["deterrence_expected_form"])
                and _takes_both_signs(response["deterrence_in_G"])
                and _equal(
                    -response["deterrence_response"] * response["deterrence_second_order"],
                    response["deterrence_marginal"],
                )
            ),
            "the marginal value is the anticipation term alone",
            lambda: _equal(
                response["deterrence_marginal"], response["deterrence_marginal"].subs(eta, 0)
            ),
        ),
        Check(
            "V-erosion",
            VARIANT,
            "not adopted",
            "If omega fell with rivals at the rate 1/(m + 1), the route factor would be "
            "H_r (1 - H_r)/(1 + H_r), which peaks at sqrt(2) - 1. H2 has one direction, so omega "
            "is held constant in the number of carriers",
            "outside the article, not adopted",
            lambda: (
                _equal(erosion, H_r * (1 - H_r) / (1 + H_r))
                and [r for r in sp.solve(sp.diff(erosion, H_r), H_r) if r.is_positive]
                == [sp.sqrt(2) - 1]
            ),
            "the factor falls over the whole range",
            lambda: _positive(-sp.diff(erosion, H_r).subs(H_r, sp.Rational(1, 10))),
        ),
    )


CHECKS: tuple[Check, ...] = _checks()


def verify(checks: tuple[Check, ...] = CHECKS) -> list[dict[str, Any]]:
    """Run every check and its control; both verdicts are computed, never assumed."""
    return [
        {
            "id": item.id,
            "mark": item.mark,
            "kind": item.kind,
            "statement": item.statement,
            "article": item.article,
            "holds": bool(item.check()),
            "control": item.control_statement,
            "control_rejected": not bool(item.control()),
        }
        for item in checks
    ]


def derived() -> dict[str, sp.Expr]:
    """Every derived expression, by name."""
    joint, response, short = joint_profit(), scheduling_response(), short_regressions()
    unequal, toll = unequal_duopoly(), toll_stage()
    return {
        **{f"airport.{key}": expr for key, expr in airport_stage().items()},
        "airport.F_of_H_a": sp.factor(traffic()),
        **{f"route.{key}": expr for key, expr in route_stage().items()},
        "delay": delay(),
        "delay.d_H_a": sp.factor(sp.simplify(sp.diff(delay(), H_a))),
        "delay.d_H_r": sp.simplify(sp.diff(delay(), H_r)),
        "symmetry.slope": symmetric_slope(),
        "symmetry.threshold": symmetric_threshold(),
        "joint.F": joint["F"],
        "joint.delay": joint["delay"],
        "short.airport_alone": short["airport_alone"],
        "short.route_alone": short["route_alone"],
        "entry.delay": delay_with_entrant(),
        "entry.effect": entry_effect(),
        "entry.full_offset_response": full_offset_response(),
        "entry.anticipation": response["anticipation"],
        "entry.route_response": route_response(),
        "extension.deterrence_marginal": response["deterrence_marginal"],
        "extension.deterrence_second_order": response["deterrence_second_order"],
        "extension.toll": sp.factor(toll["toll"]),
        "extension.n_star": toll["n_star"],
        "extension.H_star": toll["H_star"],
        "extension.congestion_slope": sp.factor(congestion_slope()),
        "extension.unequal_F": unequal["F"],
        "extension.unequal_HHI": unequal["HHI"],
        "variant.eroding_factor": eroding_value_factor(),
    }


def expressions() -> dict[str, str]:
    """:func:`derived`, as sympy prints it."""
    return {key: str(expr) for key, expr in derived().items()}


# -------------------------------------------------------------- assumptions
@dataclass(frozen=True)
class Assumption:
    id: str
    statement: str
    source: str


ASSUMPTIONS: tuple[Assumption, ...] = (
    Assumption(
        "G1",
        "Delay on a route is delta F_a - e_ir: congestion common to the airport, less effort on "
        "the route.",
        "article, Section 3.3, p. 45: routes of a city share the terminal area, and delay has a "
        "route part and a city part",
    ),
    Assumption(
        "G2",
        "n symmetric carriers choose flights at the same time, so H_a = 1/n. Demand and the "
        "congestion cost are linear.",
        "this formalisation; the symmetry is across carriers, not across routes",
    ),
    Assumption(
        "G3",
        "A carrier takes into account the delay its flight causes to its own flights.",
        "article, Section 2.1, p. 40",
    ),
    Assumption(
        "G4",
        "On the route, m symmetric carriers choose effort at a convex cost, so H_r = 1/m. A "
        "delayed passenger redistributes evenly over the carriers, and relative effort moves "
        "that flow.",
        "article, Section 2.2, p. 41, on Suzuki (2000); the even redistribution is this "
        "formalisation's",
    ),
    Assumption(
        "G5",
        "The value of a retained passenger, omega, does not depend on the number of carriers.",
        "this formalisation; the check V-erosion shows what it rules out",
    ),
    Assumption(
        "G6",
        "H_a and H_r move separately: a route need not have the airport's concentration.",
        "article, Section 2.3, p. 41",
    ),
    Assumption(
        "G7",
        "A low-cost carrier in the city may change the incumbents' scheduling (x) and their "
        "effort on the route; neither change has an imposed sign.",
        "article, Section 2.4, p. 42; Section 4, p. 49",
    ),
    Assumption("G8", "One period, complete information.", "this formalisation"),
)
