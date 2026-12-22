"""Three extensions of the game of chapter 9: a fringe, entry in two stages, and three instruments.

None of this is in Bendinelli, Bettini & Oliveira (2016, *Transportation
Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001), and nothing here is
estimated or is a test of it. The pages are under ``docs/extensions/``.

``X1``, carriers and a fringe. ``m`` dominant carriers choose flights and
anticipate a fringe of small carriers that takes fare and delay as given and
supplies ``R = s (M - (beta + theta) F)`` flights. One number summarises the
fringe: the refill ``r``, the part of a withheld flight that it puts back.

``X2``, entry in two stages. A low-cost carrier decides whether to enter a
route; the incumbent chooses punctuality either after that decision (entry) or
before it (threat), and the two then compete in quantities or in prices. The
signs come out of three primitives: how close substitutes the carriers are,
how strong the entrant is, and how much of the incumbent's effort also serves
the entrant's passengers.

``X3``, one toll, a toll per carrier, or slots. Which charge restores the
efficient total, who ends up flying it, and what the regulator must know.

The conventions are those of :mod:`airline_delays.theory.unified`: a check
starts from a profit or welfare function and derives its first-order
conditions, and each check carries a control, a neighbouring false statement
that the same test must reject.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any

import sympy as sp

from airline_delays.theory import model as ch3
from airline_delays.theory import unified as u
from airline_delays.theory.unified import (
    EXTENSION,
    NOT_THERE,
    Assumption,
    Check,
    M,
    _equal,
    _positive,
    _solve,
    beta,
    f_i,
    theta,
)

HALF = sp.Rational(1, 2)
#: What one more flight at the airport takes from the net value of every flight.
b = beta + theta

# ------------------------------------------------------------------- symbols
#: X1. ``m`` dominant carriers; ``E = s (beta + theta)`` is the fringe's supply slope
#: free of units, ``r = E/(1 + E)`` the refill, ``z`` a cost gap, ``sigma_c`` a saving.
m, E, s_f, r = sp.symbols("m E s r", positive=True)
z, saving, g_1, g_2 = sp.symbols("z Sigma g_1 g_2", positive=True)
_w = sp.Symbol("w", positive=True)
#: X2. Value of the first passenger to the incumbent and to the entrant, net of unit
#: cost; ``v`` and ``psi v`` what a unit of the incumbent's effort is worth to the
#: passengers of each; ``g`` in (0, 1) how close substitutes they are.
A_I, A_E, a, t, v, k = sp.symbols("A_I A_E a t v k", positive=True)
g, psi, K_bar = sp.symbols("g psi K_bar", positive=True)
e = sp.Symbol("e", nonnegative=True)
#: X3. ``T`` a charge per flight, ``kf`` followers, ``gamma`` the rate at which a
#: carrier's own flights become less valuable, ``S`` a number of slots.
T = sp.Symbol("T", real=True)
kf, gamma, S = sp.symbols("k_f gamma S", positive=True)


def _in_unit(expr: sp.Expr, symbol: sp.Symbol) -> sp.Expr:
    """``expr`` with ``symbol`` in (0, 1), written ``1/(1 + w)`` with ``w > 0``."""
    return sp.together(expr.subs(symbol, 1 / (1 + _w)))


def _in_r(expr: sp.Expr) -> sp.Expr:
    return sp.factor(sp.simplify(expr.subs(E, r / (1 - r))))


def _in_e(expr: sp.Expr) -> sp.Expr:
    return sp.simplify(expr.subs(r, E / (1 + E)))


# ---------------------------------------------------------------- X1: fringe
def _with_fringe(dominant: sp.Expr, gap: Any = 0) -> sp.Expr:
    """Total traffic once the fringe has answered ``dominant`` flights."""
    total = sp.Symbol("F_total", positive=True)
    return _solve(total - dominant - E / b * (M - gap - b * total), total)


@lru_cache(maxsize=1)
def fringe_stage() -> dict[str, sp.Expr]:
    """``m`` equal dominant carriers that anticipate the fringe, in terms of ``r``.

    Internalisation is measured as in chapter 9: the part of a carrier's
    condition that disappears when it holds the delay of its own flights fixed,
    over the full damage ``theta F``.
    """
    others, fixed = sp.symbols("R_o F_fixed", positive=True)
    f = sp.Symbol("f", positive=True)
    total = _with_fringe(f_i + others)
    profit = f_i * (M - b * total)
    condition = sp.diff(profit, f_i)
    blind = sp.diff(f_i * (M - beta * total - theta * fixed), f_i).subs(fixed, total)
    equal = {others: (m - 1) * f, f_i: f}
    flights = _solve(condition.subs(equal, simultaneous=True), f)
    traffic = sp.simplify(_with_fringe(m * flights))
    counted = (blind - condition).subs(equal, simultaneous=True).subs(f, flights)
    return {
        "refill": _in_r(1 - sp.diff(total, f_i)),
        "f": _in_r(flights),
        "F": _in_r(traffic),
        "dominant_share": _in_r(m * flights / traffic),
        "internalised_share": _in_r(counted / (theta * traffic)),
        "HHI": _in_r(m * (flights / traffic) ** 2),
        "profit": _in_r(profit.subs(equal, simultaneous=True).subs(f, flights)),
        "margin": _in_r(M - b * traffic),
        "second_order": sp.simplify(sp.diff(profit, f_i, 2)),
    }


@lru_cache(maxsize=1)
def simultaneous_fringe() -> dict[str, sp.Expr]:
    """The other timing: dominant carriers take the fringe's flights as given.

    ``z`` is what a fringe flight costs more than a flight of a dominant carrier.
    """
    others, total = sp.symbols("R_o F_total", positive=True)
    condition = sp.diff(f_i * (M - b * (f_i + others)), f_i)
    own = _solve(condition.subs(others, total - f_i), f_i)
    traffic = _solve(total - m * own - E / b * (M - z - b * total), total)
    return {
        "F": sp.simplify(traffic.subs(z, 0)),
        "F_gap": traffic,
        "share_gap": sp.simplify(own.subs(total, traffic) / traffic),
    }


def _unequal(net: list[sp.Expr]) -> dict[str, sp.Expr]:
    """Dominant carriers with net values ``net`` and the fringe at ``M``."""
    flights = sp.symbols(f"f_1:{len(net) + 1}", positive=True)
    total = _with_fringe(sum(flights, sp.Integer(0)))
    conditions = [
        sp.diff(f * (value - b * total), f) for f, value in zip(flights, net, strict=True)
    ]
    solved = sp.solve(conditions, flights, dict=True)[0]
    traffic = sp.simplify(total.subs(solved))
    return {
        "F": traffic,
        "HHI": sp.simplify(sum(solved[f] ** 2 for f in flights) / traffic**2),
        "f_last": sp.simplify(solved[flights[-1]]),
    }


@lru_cache(maxsize=1)
def merger() -> dict[str, sp.Expr]:
    """Two of ``m`` equal dominant carriers become one, whose flights are worth ``Sigma`` more."""
    f, h, others = sp.symbols("f h R_o", positive=True)
    total = _with_fringe(f_i + others)
    outsider = sp.diff(f_i * (M - b * total), f_i).subs(
        {others: (m - 3) * f + h, f_i: f}, simultaneous=True
    )
    merged = sp.diff(f_i * (M + saving - b * total), f_i).subs(
        {others: (m - 2) * f, f_i: h}, simultaneous=True
    )
    solved = sp.solve([outsider, merged], [f, h], dict=True)[0]
    traffic = sp.simplify(_with_fringe((m - 2) * solved[f] + solved[h]))
    before = fringe_stage()
    profit = solved[h] * (M + saving - b * traffic)
    change = sp.simplify(traffic - _in_e(before["F"]))
    return {
        "F_after": _in_r(traffic),
        "change": _in_r(change),
        "neutral_saving": _in_r(_solve(sp.numer(sp.together(change)), saving)),
        "merged_flights": _in_r(solved[h]),
        "outsider_flights": _in_r(solved[f]),
        "HHI_after": _in_r(((m - 2) * solved[f] ** 2 + solved[h] ** 2) / traffic**2),
        "gain": _in_r(profit - 2 * _in_e(before["profit"])),
    }


def paying_saving() -> sp.Expr:
    """The saving above which the merger pays for the two carriers that make it."""
    return M * (1 - r) * (sp.sqrt(2) * m - m - 1) / ((m + 1) * (m - 1))


# ----------------------------------------------------- X2: entry in two stages
@lru_cache(maxsize=2)
def route_market(mode: str) -> dict[str, sp.Expr]:
    """Profits on the route, alone and against the entrant, given the incumbent's effort ``e``.

    Demand comes from the quadratic utility of Singh and Vives (1984):
    ``p_i = a_i - q_i - g q_j``. Effort raises ``a_I`` by ``v`` a unit and
    ``a_E`` by ``psi v``. ``mode`` is ``quantities`` or ``prices``.
    """
    q_i, q_e, p_i, p_e = sp.symbols("q_i q_e p_i p_e", positive=True)
    a_i, a_e = A_I + v * e, A_E + psi * v * e
    utility = a_i * q_i + a_e * q_e - (q_i**2 + q_e**2) / 2 - g * q_i * q_e
    fares = [sp.diff(utility, q) for q in (q_i, q_e)]
    alone = (fares[0] * q_i).subs(q_e, 0)
    monopoly = sp.simplify(alone.subs(q_i, _solve(sp.diff(alone, q_i), q_i)))
    if mode == "quantities":
        own, rival = q_i, q_e
        profits = [fares[0] * q_i, fares[1] * q_e]
    else:
        own, rival = p_i, p_e
        sold = sp.solve([fares[0] - p_i, fares[1] - p_e], [q_i, q_e], dict=True)[0]
        profits = [p_i * sold[q_i], p_e * sold[q_e]]
    choice = sp.solve(
        [sp.diff(profits[0], own), sp.diff(profits[1], rival)], [own, rival], dict=True
    )
    solved = choice[0]
    return {
        "alone": monopoly,
        "incumbent": sp.factor(profits[0].subs(solved)),
        "entrant": sp.factor(profits[1].subs(solved)),
        "entrant_action": sp.factor(solved[rival]),
        "strategic": sp.factor(sp.diff(profits[0], rival).subs(solved) * sp.diff(solved[rival], e)),
    }


def at_no_rival(expr: sp.Expr) -> sp.Expr:
    """``expr`` at the effort kept without a rival: ``a`` for the incumbent, ``t a`` for the entrant."""
    return sp.factor(sp.simplify(expr.subs({A_I: a - v * e, A_E: t * a - psi * v * e})))


@lru_cache(maxsize=2)
def effort_response(mode: str) -> dict[str, sp.Expr]:
    """Marginal value of moving effort away from its level without a rival.

    ``entry``: the entrant is on the route when effort is chosen. ``threat``:
    effort is chosen first, and the entrant then enters if its profit covers an
    entry cost uniform on ``[0, K_bar]``.
    """
    market = route_market(mode)
    slope_alone, slope_with = sp.diff(market["alone"], e), sp.diff(market["incumbent"], e)
    probability = market["entrant"] / K_bar
    value = (1 - probability) * market["alone"] + probability * market["incumbent"]
    return {
        "entry": at_no_rival(slope_with - slope_alone),
        "threat": at_no_rival(sp.diff(value, e) - slope_alone),
        "anticipation": at_no_rival(probability * (slope_with - slope_alone)),
        "deterrence": at_no_rival(
            -sp.diff(probability, e) * (market["alone"] - market["incumbent"])
        ),
        "tough": at_no_rival(sp.diff(market["entrant"], e)),
    }


def entry_threshold(mode: str = "quantities") -> sp.Expr:
    """The entrant's strength ``t`` below which its arrival raises punctuality, with ``psi = 0``."""
    if mode == "quantities":
        return g * (8 - g**2) / 8
    return g * (8 - 5 * g**2 + g**4) / (4 * (2 - g**2))


def threat_threshold() -> sp.Expr:
    """The same for its threat, in quantities, with ``psi = 0``."""
    return g * (8 - g**2) / (4 + g**2)


def _viable(expr: sp.Expr, floor: sp.Expr) -> sp.Expr:
    """``expr`` for an entrant that can sell (``t`` above ``floor``) and ``g`` in (0, 1)."""
    return _in_unit(expr.subs(t, floor + u._j), g)


def _changes_sign_at(expr: sp.Expr, threshold: sp.Expr, floor: sp.Expr) -> bool:
    """``expr`` is ``threshold - t`` times a factor positive for every viable entrant."""
    if not _equal(expr.subs(t, threshold), 0):
        return False
    return _positive(_viable(sp.cancel(expr / (threshold - t)), floor))


def _lowers_both(share: sp.Expr) -> bool:
    """With ``psi = share`` the arrival and the threat both lower punctuality.

    The entrant can sell, ``t > g/2``, and so can the incumbent, ``g t < 2``:
    ``t`` is written as a point between the two bounds.
    """
    res = effort_response("quantities")
    low, high = g / 2, 2 / g
    inside = {t: low + (high - low) / (1 + u._z)}
    return all(
        _positive(-_in_unit(sp.factor(res[key].subs(psi, share).subs(inside)), g))
        for key in ("entry", "threat")
    )


# ----------------------------------------------------------- X3: instruments
@lru_cache(maxsize=1)
def one_toll() -> dict[str, sp.Expr]:
    """``m`` leaders, then ``k_f`` followers, all paying the same charge ``T`` per flight.

    ``toll`` takes total traffic to the efficient level. With no follower this
    is the airport of chapter 9; with one leader, one follower and ``beta = 0``
    it is the linear case of chapter 3.
    """
    f, led, others = sp.symbols("f D R_o", positive=True)
    net = M - T
    follower = sp.diff(f_i * (net - b * (f_i + others)), f_i)
    answer = _solve(follower.subs({others: led + (kf - 1) * f, f_i: f}, simultaneous=True), f)

    def total(flights: sp.Expr) -> sp.Expr:
        return flights + kf * answer.subs(led, flights)

    leader = sp.diff(f_i * (net - b * total(f_i + others)), f_i)
    own = _solve(leader.subs({others: (m - 1) * f, f_i: f}, simultaneous=True), f)
    traffic = sp.factor(sp.simplify(total(m * own)))
    efficient = u.airport_stage()["F_efficient"]
    return {
        "F": traffic,
        "leader": sp.factor(own),
        "follower": sp.factor(sp.simplify(answer.subs(led, m * own))),
        "F_efficient": efficient,
        "toll": sp.factor(_solve(traffic - efficient, T)),
    }


def _duopoly(expr: sp.Expr, followers: int = 1, slope: Any = 0) -> sp.Expr:
    """Two carriers: a leader and a follower, or two that move together."""
    return sp.simplify(expr.subs({m: 2 - followers, kf: followers, beta: slope}))


def one_toll_curved() -> sp.Expr:
    """The single toll over the marginal damage when ``c'' > 0``, in ``x = f_2 c''/c'``.

    From equations (6), (7) and (9) of chapter 3, with the toll as one more cost
    per flight; at a constant toll the follower's reaction keeps its slope.
    """
    toll_of_follower = sp.solve(sp.expand(ch3.foc_follower() * ch3.s - T), T)[0]
    first = sp.expand(ch3.foc_leader() * ch3.s - toll_of_follower).subs(ch3.slope, -ch3.lam)
    leader = sp.solve(first, ch3.f1)[0].subs(ch3.lam, ch3.lambda_of_x())
    efficient = sp.solve(ch3.foc_social().subs(ch3.F, ch3.f1 + ch3.f2), ch3.p)[0]
    share = toll_of_follower.subs(ch3.p, efficient) / ch3.marginal_congestion_damage()
    return sp.factor(sp.simplify(share.subs(ch3.f1, leader)))


@lru_cache(maxsize=4)
def carriers_apart(count: int) -> dict[str, Any]:
    """``count`` unequal carriers on routes of their own, joined only by congestion.

    A carrier's flights are worth ``A_i f_i - gamma f_i^2/2`` before congestion,
    which costs ``theta F`` a flight. Fares are given, so the only distortion is
    the congestion each carrier leaves out.
    """
    value = sp.symbols(f"A_1:{count + 1}", positive=True)
    flights = sp.symbols(f"f_1:{count + 1}", positive=True)
    charges = sp.symbols(f"T_1:{count + 1}", real=True)
    price = sp.Symbol("w_s", real=True)
    held = sp.symbols(f"h_1:{count + 1}", positive=True)
    total = sum(flights, sp.Integer(0))
    worth = [A * f - gamma * f**2 / 2 for A, f in zip(value, flights, strict=True)]
    welfare = sum(worth, sp.Integer(0)) - theta * total**2
    best = sp.solve([sp.diff(welfare, f) for f in flights], flights, dict=True)[0]

    def play(payment: list[sp.Expr], congestion: sp.Expr = theta * total) -> dict[Any, sp.Expr]:
        conditions = [
            sp.diff(w - congestion * f - pay, f)
            for w, f, pay in zip(worth, flights, payment, strict=True)
        ]
        return sp.solve(conditions, flights, dict=True)[0]

    f_star = [sp.simplify(best[f]) for f in flights]
    F_star = sp.simplify(sum(f_star, sp.Integer(0)))
    tolled = play([c * f for c, f in zip(charges, flights, strict=True)])
    own_tolls = sp.solve(
        [tolled[f] - s for f, s in zip(flights, f_star, strict=True)], charges, dict=True
    )[0]
    single = play([T * f for f in flights])
    single_total = sp.simplify(sum(single.values(), sp.Integer(0)))
    single_toll = _solve(single_total - F_star, T)
    slots = play([price * (f - h) for f, h in zip(flights, held, strict=True)], theta * S)
    slot_price = _solve(sp.simplify(sum(slots.values(), sp.Integer(0)) - S).subs(S, F_star), price)
    ruled = play([theta * f * (total - f) for f in flights])
    share = sp.Rational(count - 1, count)
    ruled_single = play([share * theta * f * total for f in flights])
    return {
        "A": value,
        "f": flights,
        "welfare": welfare,
        "f_star": f_star,
        "F_star": F_star,
        "own_tolls": [sp.simplify(own_tolls[c]) for c in charges],
        "single_toll": single_toll,
        "single_flights": [sp.simplify(single[f].subs(T, single_toll)) for f in flights],
        "untaxed_flights": [sp.simplify(single[f].subs(T, 0)) for f in flights],
        "slot_price": sp.simplify(slot_price),
        "slot_flights": [
            sp.simplify(slots[f].subs(S, F_star).subs(price, slot_price)) for f in flights
        ],
        "rule_flights": [sp.simplify(ruled[f]) for f in flights],
        "rule_single_total": sp.simplify(sum(ruled_single.values(), sp.Integer(0))),
        "idle_slot": [
            sp.simplify(sp.diff(w - theta * total * f, f).subs(best))
            for w, f in zip(worth, flights, strict=True)
        ],
    }


def split_loss(case: dict[str, Any], flights: list[sp.Expr]) -> sp.Expr:
    """Welfare at the efficient allocation less welfare at ``flights``."""
    at = [dict(zip(case["f"], where, strict=True)) for where in (case["f_star"], flights)]
    return sp.simplify(case["welfare"].subs(at[0]) - case["welfare"].subs(at[1]))


def _for_carriers(test: Any) -> bool:
    """``test`` holds with two, three and four carriers."""
    return all(bool(test(carriers_apart(count), count)) for count in (2, 3, 4))


def _all_equal(left: list[sp.Expr], right: list[sp.Expr]) -> bool:
    return all(_equal(one, two) for one, two in zip(left, right, strict=True))


def _own_congestion_in_condition(capped: bool) -> sp.Expr:
    """What a carrier's condition loses when it holds the delay of its own flights fixed."""
    others, fixed = sp.symbols("R_o F_fixed", positive=True)
    total = S if capped else f_i + others
    seen, blind = (f_i * (M - theta * delay) for delay in (total, fixed))
    return sp.simplify((sp.diff(blind, f_i) - sp.diff(seen, f_i)).subs(fixed, total))


def _leader_under_the_rule() -> dict[str, sp.Expr]:
    """Leader and follower, each flight charged ``theta`` times the rival's flights."""
    lead, follow = sp.symbols("f_1 f_2", positive=True)
    own = [f * (M - theta * (lead + follow)) - theta * lead * follow for f in (lead, follow)]
    answer = _solve(sp.diff(own[1], follow), follow)
    return {
        "lead": lead,
        "total": sp.simplify(lead + answer),
        "leader_profit": sp.factor(sp.simplify(own[0].subs(follow, answer))),
    }


# -------------------------------------------------------------------- checks
def _x1() -> tuple[Check, ...]:
    x1, nash, joined, chapter9 = fringe_stage(), simultaneous_fringe(), merger(), u.airport_stage()
    one = {m: 1, r: HALF, beta: 0}
    linear = ch3.linear_closed_forms()
    sloped = ch3.inelastic_linear_closed_forms()
    two = _unequal([M + g_1, M - g_1])
    three = _unequal([M + g_1 + g_2, M - g_1, M - g_2])
    better = _unequal([M + g_1, M])
    # The weaker of the two still flies: its margin, M/(1 + E) - g_1, is w > 0.
    flying = {M: (g_1 + _w) * (1 + E)}
    neutral = joined["neutral_saving"]
    # What the others and the fringe earn on a flight after the merger: zero at a saving of M (1 - r).
    room = M * (1 - r) - saving
    fringe_flights = nash["F_gap"] * (1 - m * nash["share_gap"])
    before = m * (1 / (m + r)) ** 2
    beyond_two = {m: 2 + u._j}

    D = sp.Symbol("D", positive=True)
    to_D = {ch3.p: (D + ch3.a) / ch3.s + ch3.tau, ch3.b: theta}
    leader, follower = (sp.simplify(linear[f"{f}_stackelberg"].subs(to_D)) for f in ("f1", "f2"))
    to_sloped = {
        ch3.d0: (D + ch3.a) / ch3.s + ch3.tau,
        ch3.b: theta,
        ch3.dd: beta / ch3.s**2,
    }
    sloped_total = sp.simplify(
        (sloped["f1_stackelberg"] + sloped["f2_stackelberg"]).subs(to_sloped)
    )
    return (
        Check(
            "X1-refill",
            EXTENSION,
            "definition",
            "Of each flight a dominant carrier withholds, the fringe puts back r = E/(1 + E), with "
            "E = s (beta + theta): between zero (no supply) and one (perfectly elastic supply)",
            NOT_THERE,
            lambda: (
                _equal(x1["refill"], r)
                and sp.limit(E / (1 + E), E, 0) == 0
                and sp.limit(E / (1 + E), E, sp.oo) == 1
            ),
            "the fringe puts back E flights",
            lambda: _equal(_in_e(x1["refill"]), E),
        ),
        Check(
            "X1-traffic",
            EXTENSION,
            "proposition",
            "Traffic is M (m + r)/((beta + theta)(m + 1)): the atomistic level less the fraction "
            "(1 - r)/(m + 1) of it",
            NOT_THERE,
            lambda: (
                _equal(x1["F"], M / b * (1 - (1 - r) / (m + 1)))
                and bool(x1["second_order"].is_negative)
            ),
            "the fraction withheld does not depend on the fringe",
            lambda: _equal(x1["F"], M / b * (1 - 1 / (m + 1))),
        ),
        Check(
            "X1-flights",
            EXTENSION,
            "corollary",
            "A dominant carrier flies M/((beta + theta)(m + 1)) whatever the refill, and the m of "
            "them hold the share m/(m + r) of traffic",
            NOT_THERE,
            lambda: (
                _equal(x1["f"], M / (b * (m + 1))) and _equal(x1["dominant_share"], m / (m + r))
            ),
            "their share does not depend on the refill either",
            lambda: sp.simplify(sp.diff(x1["dominant_share"], r)) == 0,
        ),
        Check(
            "X1-internalised",
            EXTENSION,
            "proposition",
            "A dominant carrier takes into account (1 - r) times its share of traffic; in "
            "equilibrium that is (1 - r)/(m + r)",
            NOT_THERE,
            lambda: (
                _equal(x1["internalised_share"], (1 - r) * x1["f"] / x1["F"])
                and _equal(x1["internalised_share"], (1 - r) / (m + r))
            ),
            "it takes into account its full share of traffic",
            lambda: _equal(x1["internalised_share"], x1["f"] / x1["F"]),
        ),
        Check(
            "X1-no-fringe",
            EXTENSION,
            "special case",
            "With r = 0 the traffic and the internalised share are those of chapter 9",
            NOT_THERE,
            lambda: (
                _equal(x1["F"].subs(r, 0), chapter9["F_cournot"].subs(u.n, m))
                and _equal(
                    x1["internalised_share"].subs(r, 0), chapter9["internalised_share"].subs(u.n, m)
                )
            ),
            "they are also those of chapter 9 with r = 1/2",
            lambda: _equal(x1["F"].subs(r, HALF), chapter9["F_cournot"].subs(u.n, m)),
        ),
        Check(
            "X1-elastic-fringe",
            EXTENSION,
            "special case",
            "As r goes to 1 traffic goes to the atomistic level and nothing is internalised, while "
            "each dominant carrier still holds 1/(m + 1) of traffic",
            NOT_THERE,
            lambda: (
                _equal(x1["F"].subs(r, 1), chapter9["F_price_taking"])
                and x1["internalised_share"].subs(r, 1) == 0
                and _equal((x1["f"] / x1["F"]).subs(r, 1), 1 / (m + 1))
            ),
            "the dominant carriers' share goes to zero as well",
            lambda: _equal(x1["dominant_share"].subs(r, 1), 0),
        ),
        Check(
            "X1-stackelberg",
            EXTENSION,
            "special case",
            "One dominant carrier and r = 1/2 give the linear leader and follower of chapter 3, with "
            "fares given (beta = 0) and with sloping demand",
            NOT_THERE,
            lambda: (
                _equal(x1["f"].subs(one), leader.subs(D, M))
                and _equal((x1["F"] - x1["f"]).subs(one), follower.subs(D, M))
                and _equal(x1["F"].subs({m: 1, r: HALF}), sloped_total.subs(D, M))
            ),
            "one dominant carrier and no fringe give the same traffic",
            lambda: _equal(x1["F"].subs({m: 1, r: 0, beta: 0}), (leader + follower).subs(D, M)),
        ),
        Check(
            "X1-lambda",
            EXTENSION,
            "special case",
            "The refill is the lambda of chapter 3, also when the congestion cost is curved: "
            "lambda = E/(1 + E) with E = 1 + x",
            NOT_THERE,
            lambda: _equal((E / (1 + E)).subs(E, 1 + ch3.x), ch3.lambda_of_x()),
            "the refill is one half whatever the curvature",
            lambda: _equal(ch3.lambda_of_x(), HALF),
        ),
        Check(
            "X1-number",
            EXTENSION,
            "proposition",
            "Fewer dominant carriers mean less traffic, at a rate proportional to 1 - r",
            NOT_THERE,
            lambda: (
                _equal(sp.diff(x1["F"], m), M * (1 - r) / (b * (m + 1) ** 2))
                and _positive(_in_e(sp.diff(x1["F"], m)))
            ),
            "they still do when the fringe is perfectly elastic (r = 1)",
            lambda: _positive(sp.diff(x1["F"], m).subs(r, 1)),
        ),
        Check(
            "X1-unequal",
            EXTENSION,
            "proposition",
            "Making the dominant carriers unequal around the same mean raises HHI and leaves traffic "
            "where it was, while all of them fly (two and three carriers, any fringe)",
            NOT_THERE,
            lambda: (
                _equal(two["F"], _in_e(x1["F"].subs(m, 2)))
                and _equal(three["F"], _in_e(x1["F"].subs(m, 3)))
                and _positive(sp.diff(two["HHI"], g_1))
                and _positive(three["HHI"] - _in_e(x1["HHI"].subs(m, 3)))
            ),
            "traffic falls with the inequality",
            lambda: _positive(-sp.diff(two["F"], g_1)),
        ),
        Check(
            "X1-stronger",
            EXTENSION,
            "proposition",
            "If the stronger of two dominant carriers, or one of two equal ones, becomes better, "
            "HHI and traffic rise together",
            NOT_THERE,
            lambda: (
                _positive(sp.diff(better["F"], g_1))
                and _positive(sp.factor(sp.diff(better["HHI"], g_1)).subs(flying))
            ),
            "traffic falls while HHI rises",
            lambda: _positive(-sp.diff(better["F"], g_1)),
        ),
        Check(
            "X1-merger",
            EXTENSION,
            "proposition",
            "A merger of two dominant carriers lowers traffic if it saves less than "
            "M (1 - r)/(m + 1) a flight, the margin before it, and raises traffic if it saves more, "
            "up to a saving of M (1 - r), below which the other carriers and the fringe still fly",
            NOT_THERE,
            lambda: (
                _equal(neutral, M * (1 - r) / (m + 1))
                and _equal(neutral, x1["margin"])
                and _equal(joined["change"], (saving - neutral) / (m * b))
                and _equal(joined["outsider_flights"], room / (m * b * (1 - r)))
                and _equal(M - b * joined["F_after"], room / m)
            ),
            "the threshold does not depend on the fringe",
            lambda: sp.simplify(sp.diff(neutral, r)) == 0,
        ),
        Check(
            "X1-merger-index",
            EXTENSION,
            "corollary",
            "At that saving the merger raises HHI by twice the square of a partner's share and moves "
            "no traffic",
            NOT_THERE,
            lambda: (
                _equal(joined["change"].subs(saving, neutral), 0)
                and _equal(joined["HHI_after"].subs(saving, neutral) - before, 2 / (m + r) ** 2)
            ),
            "HHI does not move either",
            lambda: _equal(joined["HHI_after"].subs(saving, neutral), before),
        ),
        Check(
            "X1-merger-pays",
            EXTENSION,
            "proposition",
            "The merger pays above a saving of M (1 - r)(sqrt(2) m - m - 1)/((m + 1)(m - 1)), always "
            "below the one that raises traffic; with no saving it pays only if m = 2",
            NOT_THERE,
            lambda: (
                _equal(joined["gain"].subs(saving, paying_saving()), 0)
                and _positive(_in_e(sp.diff(joined["gain"], saving)).subs(beyond_two))
                and _positive(_in_e(neutral - paying_saving()).subs(beyond_two))
                and _positive(-_in_e(paying_saving().subs(m, 2)))
                and _positive(_in_e(paying_saving().subs(m, 3 + u._j)))
            ),
            "with no saving it pays with three carriers too",
            lambda: _positive(_in_e(joined["gain"].subs({m: 3, saving: 0}))),
        ),
        Check(
            "X1-simultaneous",
            EXTENSION,
            "variant",
            "If the dominant carriers take the fringe's flights as given, traffic is "
            "M (m + E)/((beta + theta)(m + E + 1)), lower than when they anticipate the refill, with "
            "the same two limits",
            NOT_THERE,
            lambda: (
                _equal(nash["F"], M / b * (m + E) / (m + E + 1))
                and _positive(_in_e(x1["F"]) - nash["F"])
                and _equal(nash["F"].subs(E, 0), chapter9["F_cournot"].subs(u.n, m))
                and _equal(sp.limit(nash["F"], E, sp.oo), chapter9["F_price_taking"])
            ),
            "the two timings give the same traffic",
            lambda: _equal(_in_e(x1["F"]), nash["F"]),
        ),
        Check(
            "X1-pinned",
            EXTENSION,
            "proposition",
            "With that timing and a fringe whose flights cost z more, perfectly elastic supply fixes "
            "traffic at (M - z)/(beta + theta) for any m with which the fringe still flies, "
            "z < M/(m + 1), although each dominant carrier keeps, and takes into account, the share "
            "z/(M - z)",
            NOT_THERE,
            lambda: (
                _equal(sp.limit(nash["F_gap"], E, sp.oo), (M - z) / b)
                and _equal(sp.limit(nash["share_gap"], E, sp.oo), z / (M - z))
                and _equal(fringe_flights, E * (M - (m + 1) * z) / (b * (E + m + 1)))
            ),
            "traffic still depends on the number of dominant carriers",
            lambda: sp.simplify(sp.diff(sp.limit(nash["F_gap"], E, sp.oo), m)) != 0,
        ),
    )


def _x2() -> tuple[Check, ...]:
    qty, prc = effort_response("quantities"), effort_response("prices")
    market, market_p = route_market("quantities"), route_market("prices")
    floor, floor_p = g / 2, g / (2 - g**2)
    alone = {psi: 0}
    entry, entry_p = (res["entry"].subs(alone) for res in (qty, prc))
    threat, threat_p = (res["threat"].subs(alone) for res in (qty, prc))
    low, high = entry_threshold(), threat_threshold()
    low_p = entry_threshold("prices")
    root = (sp.sqrt(17) - 3) / 2
    equal_threat = sp.factor(threat.subs(t, 1))
    # The sign of the threat of an equal entrant; the first increases in g, so one root is enough.
    kernel, kernel_p = g**2 + 3 * g - 2, g**4 - g**3 - 4 * g**2 + 10 * g - 4
    quartic = sp.Poly(kernel_p, g)
    cost = k * e**2 / 2
    chosen = _solve(sp.diff(market["incumbent"] - cost, e), e)
    curvature = sp.simplify(sp.diff(market["incumbent"] - cost, e, 2))
    kept = _solve(sp.diff(market["alone"] - cost, e), e)
    gain_at_kept = sp.diff(market["incumbent"] - market["alone"], e).subs(e, kept)
    chosen_p = _solve(sp.diff(market_p["incumbent"] - cost, e), e)
    curvature_p = sp.simplify(sp.diff(market_p["incumbent"] - cost, e, 2))
    kept_p = _solve(sp.diff(market_p["alone"] - cost, e), e)
    gain_at_kept_p = sp.diff(market_p["incumbent"] - market_p["alone"], e).subs(e, kept_p)
    bound = 2 * v**2 * (2 - g * psi) ** 2 / (4 - g**2) ** 2
    bound_p = 2 * v**2 * (2 - g**2 - g * psi) ** 2 / ((4 - g**2) ** 2 * (1 - g**2))
    strategic = at_no_rival(market["strategic"]).subs(alone)
    strategic_p = at_no_rival(market_p["strategic"]).subs(alone)
    sells = {t: floor + (2 / g - floor) / (1 + u._z)}
    sells_p = {t: floor_p + ((2 - g**2) / g - floor_p) / (1 + u._z)}
    return (
        Check(
            "X2-tough",
            EXTENSION,
            "proposition",
            "The incumbent's punctuality lowers the entrant's profit if psi < g/2 when they compete "
            "in quantities and if psi < g/(2 - g^2) in prices, and raises it above that",
            NOT_THERE,
            lambda: (
                _changes_sign_in_psi(qty["tough"], g / 2, sells)
                and _changes_sign_in_psi(prc["tough"], g / (2 - g**2), sells_p)
            ),
            "it lowers the entrant's profit whatever the share the entrant receives",
            lambda: _positive(-_in_unit(sp.factor(qty["tough"].subs(psi, g).subs(sells)), g)),
        ),
        Check(
            "X2-strategic",
            EXTENSION,
            "proposition",
            "With psi = 0 the entrant's answer adds to the value of effort in quantities (it sells "
            "less) and takes from it in prices (it cuts its fare)",
            NOT_THERE,
            lambda: (
                _positive(_in_unit(sp.factor(strategic.subs(sells)), g))
                and _positive(-_in_unit(sp.factor(strategic_p.subs(sells_p)), g))
            ),
            "it adds to the value of effort in prices as well",
            lambda: _positive(_in_unit(sp.factor(strategic_p.subs(sells_p)), g)),
        ),
        Check(
            "X2-direction",
            EXTENSION,
            "proposition",
            "After an entry the incumbent moves its effort in the direction of the marginal value at "
            "the effort kept without a rival, when effort is costly enough for its problem to be "
            "concave alone, k > v^2/2, and against the entrant: k > 2 v^2 (2 - g psi)^2/(4 - g^2)^2 "
            "in quantities and k > 2 v^2 (2 - g^2 - g psi)^2/((4 - g^2)^2 (1 - g^2)) in prices",
            NOT_THERE,
            lambda: (
                _equal(curvature, bound - k)
                and _equal(curvature_p, bound_p - k)
                and all(
                    _equal(sp.diff(case["alone"] - cost, e, 2), v**2 / 2 - k)
                    for case in (market, market_p)
                )
                and _equal(-(chosen - kept) * curvature, gain_at_kept)
                and _equal(-(chosen_p - kept_p) * curvature_p, gain_at_kept_p)
            ),
            "against the entrant the bound is k > v^2/2, that of an incumbent alone",
            lambda: _equal(curvature, v**2 / 2 - k) or _equal(curvature_p, v**2 / 2 - k),
        ),
        Check(
            "X2-entry",
            EXTENSION,
            "proposition",
            "With psi = 0, quantities and effort costly enough (X2-direction), an entrant that "
            "arrives raises the incumbent's punctuality if its strength t is below g (8 - g^2)/8 and "
            "lowers it above",
            NOT_THERE,
            lambda: _changes_sign_at(entry, low, floor),
            "the sign changes at t = g/2, where the entrant can just sell",
            lambda: _changes_sign_at(entry, floor, floor),
        ),
        Check(
            "X2-entry-prices",
            EXTENSION,
            "proposition",
            "With psi = 0 and prices, under the bound for prices of X2-direction, the threshold is "
            "g (8 - 5 g^2 + g^4)/(4 (2 - g^2))",
            NOT_THERE,
            lambda: _changes_sign_at(entry_p, low_p, floor_p),
            "it is the threshold in quantities",
            lambda: _changes_sign_at(entry_p, low, floor_p),
        ),
        Check(
            "X2-equal-rival",
            EXTENSION,
            "corollary",
            "With psi = 0 and effort costly enough (X2-direction), an entrant as strong as the "
            "incumbent (t = 1) lowers punctuality when it arrives, in quantities and in prices, for "
            "every g in (0, 1)",
            NOT_THERE,
            lambda: all(
                _positive(-_in_unit(sp.factor(expr.subs(t, 1)), g)) for expr in (entry, entry_p)
            ),
            "so does an entrant that can only just sell",
            lambda: _positive(-_viable(entry, floor).subs(u._j, 0)),
        ),
        Check(
            "X2-threat-terms",
            EXTENSION,
            "proposition",
            "The value of effort under a threat is the form of chapter 9: anticipation, P times the "
            "change in what effort is worth, plus deterrence, the fall in P times what entry costs",
            NOT_THERE,
            lambda: all(
                _equal(res["threat"], res["anticipation"] + res["deterrence"]) for res in (qty, prc)
            ),
            "it is anticipation alone",
            lambda: _equal(qty["threat"], qty["anticipation"]),
        ),
        Check(
            "X2-threat",
            EXTENSION,
            "proposition",
            "With psi = 0 and quantities, the marginal value of effort under a threat, at the effort "
            "kept without a rival, is positive if t is below g (8 - g^2)/(4 + g^2) and negative "
            "above, whatever the spread of entry costs",
            NOT_THERE,
            lambda: _changes_sign_at(threat, high, floor),
            "the threshold is that of an entrant on the route",
            lambda: _changes_sign_at(threat, low, floor),
        ),
        Check(
            "X2-order",
            EXTENSION,
            "corollary",
            "With psi = 0 there is always a range of entrants whose threat raises punctuality and "
            "whose arrival lowers it: in quantities g/2 < g (8 - g^2)/8 < g (8 - g^2)/(4 + g^2), and "
            "in prices the threat still raises it where the arrival is neutral",
            NOT_THERE,
            lambda: (
                _positive(_in_unit(low - floor, g))
                and _positive(_in_unit(high - low, g))
                and _positive(_in_unit(low_p - floor_p, g))
                and _positive(_in_unit(sp.factor(threat_p.subs(t, low_p)), g))
            ),
            "the threat is neutral where the arrival is",
            lambda: _equal(threat.subs(t, low), 0),
        ),
        Check(
            "X2-equal-threat",
            EXTENSION,
            "corollary",
            "With psi = 0 the threat of an equal entrant raises punctuality if g is above a value "
            "inside (0, 1) and lowers it below: (sqrt(17) - 3)/2, about 0.56, in quantities, and "
            "between 0.51 and 0.52, a root of g^4 - g^3 - 4 g^2 + 10 g - 4, in prices",
            NOT_THERE,
            lambda: (
                _positive(_in_unit(sp.cancel(equal_threat / kernel), g))
                and _equal(kernel.subs(g, root), 0)
                and _positive(sp.diff(kernel, g))
                and bool(0 < root < 1)
                and _positive(_in_unit(sp.cancel(sp.factor(threat_p.subs(t, 1)) / kernel_p), g))
                and quartic.count_roots(0, 1) == 1
                and quartic.eval(sp.Rational(51, 100)) < 0 < quartic.eval(sp.Rational(52, 100))
            ),
            "it raises punctuality for every g",
            lambda: _positive(_in_unit(equal_threat, g)),
        ),
        Check(
            "X2-shared",
            EXTENSION,
            "proposition",
            "If the entrant's passengers receive at least g/2 of the benefit of the effort, the "
            "arrival and the threat both lower it, whatever the entrant's strength, while both sell "
            "(quantities)",
            NOT_THERE,
            lambda: _lowers_both(g / 2 + u._j),
            "they also both lower it when the entrant's passengers receive nothing",
            lambda: _lowers_both(sp.Integer(0)),
        ),
    )


def _changes_sign_in_psi(expr: sp.Expr, threshold: sp.Expr, sells: dict[Any, sp.Expr]) -> bool:
    """``expr`` is ``psi - threshold`` times a factor positive while both carriers sell."""
    factor = sp.cancel(expr / (psi - threshold))
    return _equal(expr.subs(psi, threshold), 0) and _positive(
        _in_unit(sp.factor(factor.subs(sells)), g)
    )


def _x3() -> tuple[Check, ...]:
    rule = one_toll()
    F_S, toll, total = rule["F_efficient"], rule["toll"], rule["F"]
    damage = theta * F_S
    # The number of simultaneous carriers that would fly the same traffic.
    alike = (m + 1) * (kf + 1) - 1
    two_thirds = sp.Rational(2, 3)
    pair = {key: _duopoly(expr) for key, expr in rule.items()}
    linear = ch3.linear_closed_forms()
    D = sp.Symbol("D", positive=True)
    to_D = {ch3.p: (D + ch3.a) / ch3.s + ch3.tau, ch3.b: theta}
    untaxed = _duopoly(total.subs(T, 0))
    chapter3_total = sp.simplify(
        (linear["f1_stackelberg"] + linear["f2_stackelberg"]).subs(to_D)
    ).subs(D, M)
    curved = one_toll_curved()
    f_1, f_2 = sp.symbols("f_1 f_2", positive=True)
    pair_damage = _duopoly(damage)
    answer = _solve(sp.diff(f_2 * (M - pair_damage / 2 - theta * (f_1 + f_2)), f_2), f_2)
    lead = _solve(sp.diff(f_1 * (M - 3 * pair_damage / 4 - theta * (f_1 + answer)), f_1), f_1)
    led = _leader_under_the_rule()

    def hhi_gap(case: dict[str, Any], count: int) -> sp.Expr:
        index = sum(f**2 for f in case["f_star"]) / case["F_star"] ** 2
        return index - sp.Rational(1, count)

    def loss_form(case: dict[str, Any], count: int) -> sp.Expr:
        return (
            gamma / 2 * (theta / (gamma + theta)) ** 2 * case["F_star"] ** 2 * hhi_gap(case, count)
        )

    def history(case: dict[str, Any], count: int) -> bool:
        given = list(sp.symbols(f"y_1:{count}", positive=True))
        given.append(case["F_star"] - sum(given, sp.Integer(0)))
        gaps = [(h - f) ** 2 for h, f in zip(given, case["f_star"], strict=True)]
        return _equal(split_loss(case, given), gamma / 2 * sum(gaps, sp.Integer(0)))

    route = u.route_stage()["effort"]
    capped = u.delta * S - route
    retention = u.phi * u.sigma * u.omega / u.k
    return (
        Check(
            "X3-two-thirds",
            EXTENSION,
            "proposition",
            "With a leader, a follower, given fares and linear congestion cost, one toll of 2/3 of "
            "the marginal damage at efficient traffic, equal for both, restores efficient traffic",
            NOT_THERE,
            lambda: (
                _equal(untaxed, chapter3_total)
                and _equal(pair["toll"] / _duopoly(damage), two_thirds)
                and _equal(pair["F"].subs(T, two_thirds * _duopoly(damage)), pair["F_efficient"])
            ),
            "a toll of one half does",
            lambda: _equal(pair["F"].subs(T, _duopoly(damage) / 2), pair["F_efficient"]),
        ),
        Check(
            "X3-two-thirds-base",
            EXTENSION,
            "corollary",
            "The damage is the one at efficient traffic: at given fares the same toll is 4/9 of the "
            "damage at untaxed traffic, and 2/3 of the latter would cut traffic to 3/4 of the "
            "efficient level",
            NOT_THERE,
            lambda: (
                _equal(pair["toll"] / (theta * untaxed), sp.Rational(4, 9))
                and _equal(
                    pair["F"].subs(T, two_thirds * theta * untaxed) / pair["F_efficient"],
                    sp.Rational(3, 4),
                )
            ),
            "2/3 of the damage at untaxed traffic restores efficient traffic",
            lambda: _equal(pair["F"].subs(T, two_thirds * theta * untaxed), pair["F_efficient"]),
        ),
        Check(
            "X3-two-thirds-why",
            EXTENSION,
            "corollary",
            "Under any single toll the leader flies 2/3 and the follower 1/3, and both leave 2/3 of "
            "the damage out: the leader counts half of its share, the follower all of its own",
            NOT_THERE,
            lambda: (
                _equal(pair["leader"] / pair["F"], two_thirds)
                and _equal(pair["follower"] / pair["F"], 1 - two_thirds)
                and _equal(1 - HALF * pair["leader"] / pair["F"], two_thirds)
            ),
            "the two fly the same",
            lambda: _equal(pair["leader"], pair["follower"]),
        ),
        Check(
            "X3-together",
            EXTENSION,
            "proposition",
            "At given fares, if the two carriers move together the single toll is 1/2 of the damage, "
            "not 2/3; with n carriers moving together it is (n - 1)/n",
            NOT_THERE,
            lambda: (
                _equal(_duopoly(toll, 0) / _duopoly(damage), HALF)
                and _equal((toll / damage).subs({kf: 0, beta: 0}), (m - 1) / m)
            ),
            "it is 2/3 for two carriers that move together",
            lambda: _equal(_duopoly(toll, 0) / _duopoly(damage), two_thirds),
        ),
        Check(
            "X3-order-of-moves",
            EXTENSION,
            "proposition",
            "At given fares, with m leaders and k followers the single toll is 1 - 1/N of the damage, "
            "with N = (m + 1)(k + 1) - 1; at any fares the airport behaves like N carriers that move "
            "together",
            NOT_THERE,
            lambda: (
                _equal((toll / damage).subs(beta, 0), 1 - 1 / alike)
                and _equal(total, (M - T) / b * alike / (alike + 1))
            ),
            "N is the number of carriers, m + k",
            lambda: _equal((toll / damage).subs(beta, 0), 1 - 1 / (m + kf)),
        ),
        Check(
            "X3-sloping-demand",
            EXTENSION,
            "proposition",
            "With sloping demand the single toll is theta F*(1 - 1/N) - beta F*/N, the toll of "
            "chapter 9's extension when no one follows; with a leader and a follower it is "
            "(2 theta - beta) F*/3",
            NOT_THERE,
            lambda: (
                _equal(toll, damage * (1 - 1 / alike) - beta * F_S / alike)
                and _equal(toll.subs(kf, 0), u.toll_stage()["toll"].subs(u.n, m))
                and _equal(_duopoly(toll, 1, beta), (2 * theta - beta) * F_S / 3)
            ),
            "it is still 2/3 of the damage",
            lambda: _equal(_duopoly(toll, 1, beta), two_thirds * damage),
        ),
        Check(
            "X3-curved-cost",
            EXTENSION,
            "proposition",
            "With a convex congestion cost the leader and follower need (2 + x)/(3 + x) of the "
            "damage, x = f_2 c''/c': 2/3 when the cost is linear, more when it is convex, below 1",
            NOT_THERE,
            lambda: (
                _equal(curved, (2 + ch3.x) / (3 + ch3.x))
                and _equal(curved.subs(ch3.x, 0), two_thirds)
                and _positive(sp.diff(curved, ch3.x))
                and _positive(1 - curved)
            ),
            "it is 2/3 for any convex cost",
            lambda: _equal(curved, two_thirds),
        ),
        Check(
            "X3-two-tolls",
            EXTENSION,
            "special case",
            "At given fares the tolls of chapter 3, 3/4 for the leader and 1/2 for the follower, "
            "reach the same efficient total with equal flights; the single toll reaches it with "
            "flights of 2 to 1",
            NOT_THERE,
            lambda: (
                _equal(lead, pair["F_efficient"] / 2)
                and _equal(answer.subs(f_1, lead), pair["F_efficient"] / 2)
                and _equal((pair["leader"] / pair["follower"]), 2)
            ),
            "the leader flies the same under both",
            lambda: _equal(lead, pair["leader"].subs(T, pair["toll"])),
        ),
        Check(
            "X3-by-carrier",
            EXTENSION,
            "proposition",
            "With unequal carriers the toll that gives each its efficient flights is "
            "theta (F* - f_i*): the larger the carrier, the lower its toll (two to four carriers)",
            NOT_THERE,
            lambda: _for_carriers(
                lambda c, n: _all_equal(
                    c["own_tolls"], [theta * (c["F_star"] - f) for f in c["f_star"]]
                )
            ),
            "it is the same for all",
            lambda: _for_carriers(lambda c, n: _all_equal(c["own_tolls"], [c["single_toll"]] * n)),
        ),
        Check(
            "X3-single-total",
            EXTENSION,
            "proposition",
            "The single toll that restores the efficient total is theta F*(n - 1)/n, the average of "
            "the tolls by carrier, however unequal the carriers (two to four carriers)",
            NOT_THERE,
            lambda: _for_carriers(
                lambda c, n: (
                    _equal(c["single_toll"], theta * c["F_star"] * sp.Rational(n - 1, n))
                    and _equal(c["single_toll"], sum(c["own_tolls"], sp.Integer(0)) / n)
                )
            ),
            "it is the full damage theta F*",
            lambda: _for_carriers(lambda c, n: _equal(c["single_toll"], theta * c["F_star"])),
        ),
        Check(
            "X3-single-split",
            EXTENSION,
            "proposition",
            "Under it a carrier's flights are off by theta (F*/n - f_i*)/(gamma + theta): the large "
            "fly too little and the small too much (two to four carriers)",
            NOT_THERE,
            lambda: _for_carriers(
                lambda c, n: _all_equal(
                    [
                        one - best
                        for one, best in zip(c["single_flights"], c["f_star"], strict=True)
                    ],
                    [theta * (c["F_star"] / n - best) / (gamma + theta) for best in c["f_star"]],
                )
            ),
            "it gives each carrier its efficient flights",
            lambda: _for_carriers(lambda c, n: _all_equal(c["single_flights"], c["f_star"])),
        ),
        Check(
            "X3-single-loss",
            EXTENSION,
            "corollary",
            "The loss is (gamma/2)(theta/(gamma + theta))^2 F*^2 (HHI* - 1/n): zero when the carriers "
            "are alike, rising with concentration (two to four carriers)",
            NOT_THERE,
            lambda: _for_carriers(
                lambda c, n: _equal(split_loss(c, c["single_flights"]), loss_form(c, n))
            ),
            "there is no loss",
            lambda: _for_carriers(lambda c, n: _equal(split_loss(c, c["single_flights"]), 0)),
        ),
        Check(
            "X3-slots",
            EXTENSION,
            "proposition",
            "F* slots that can be bought and sold trade at the full damage theta F* and give every "
            "carrier its efficient flights, whoever held them first (two to four carriers)",
            NOT_THERE,
            lambda: _for_carriers(
                lambda c, n: (
                    _equal(c["slot_price"], theta * c["F_star"])
                    and _all_equal(c["slot_flights"], c["f_star"])
                )
            ),
            "they trade at the single toll",
            lambda: _for_carriers(lambda c, n: _equal(c["slot_price"], c["single_toll"])),
        ),
        Check(
            "X3-slots-used",
            EXTENSION,
            "corollary",
            "At that allocation a slot is worth flying: leaving it idle would lose "
            "theta (F* - f_i*), which is positive with more than one carrier (two to four carriers)",
            NOT_THERE,
            lambda: _for_carriers(
                lambda c, n: _all_equal(
                    c["idle_slot"], [theta * (c["F_star"] - f) for f in c["f_star"]]
                )
            ),
            "an idle slot loses nothing",
            lambda: _for_carriers(lambda c, n: _all_equal(c["idle_slot"], [sp.Integer(0)] * n)),
        ),
        Check(
            "X3-history",
            EXTENSION,
            "proposition",
            "F* slots given by any rule, not traded and all flown, fix the total and lose (gamma/2) "
            "times the sum of the squared gaps to the efficient flights (two to four carriers)",
            NOT_THERE,
            lambda: _for_carriers(history),
            "equal parts lose nothing",
            lambda: _for_carriers(lambda c, n: _equal(split_loss(c, [c["F_star"] / n] * n), 0)),
        ),
        Check(
            "X3-quiet",
            EXTENSION,
            "proposition",
            "Under a toll a carrier still counts the delay of its own flights, theta f_i, which is "
            "H1; with a binding number of slots that term is zero",
            NOT_THERE,
            lambda: (
                _equal(_own_congestion_in_condition(False), theta * f_i)
                and _own_congestion_in_condition(True) == 0
            ),
            "the term is the same under slots",
            lambda: _equal(_own_congestion_in_condition(True), theta * f_i),
        ),
        Check(
            "X3-rule",
            EXTENSION,
            "proposition",
            "Announced as a rule, theta times the flights of the others, the toll by carrier gives "
            "the efficient flights and needs only theta and the flights (two to four carriers)",
            NOT_THERE,
            lambda: _for_carriers(lambda c, n: _all_equal(c["rule_flights"], c["f_star"])),
            "so does the single toll announced as a rule, (n - 1)/n times theta F",
            lambda: _for_carriers(lambda c, n: _equal(c["rule_single_total"], c["F_star"])),
        ),
        Check(
            "X3-rule-leader",
            EXTENSION,
            "scope",
            "With a leader and equal costs that rule still gives efficient traffic, but the leader's "
            "profit rises in its own flights up to F*: it takes them all",
            NOT_THERE,
            lambda: (
                _equal(led["total"], pair["F_efficient"])
                and _equal(led["leader_profit"], theta * led["lead"] ** 2)
            ),
            "total traffic depends on what the leader does",
            lambda: sp.simplify(sp.diff(led["total"], led["lead"])) != 0,
        ),
        Check(
            "X3-route",
            EXTENSION,
            "proposition",
            "With the number of slots fixed, delay still rises with route concentration, at "
            "phi sigma omega/k, and no longer depends on airport concentration",
            NOT_THERE,
            lambda: (
                _equal(sp.diff(capped, u.H_r), retention)
                and _positive(sp.diff(capped, u.H_r))
                and sp.diff(capped, u.H_a) == 0
            ),
            "the number of slots settles the delay of every route",
            lambda: sp.simplify(sp.diff(capped, u.H_r)) == 0,
        ),
    )


CHECKS: tuple[Check, ...] = (*_x1(), *_x2(), *_x3())


def verify() -> list[dict[str, Any]]:
    """Every check and its control, in the form of ``unified.verify``."""
    return u.verify(CHECKS)


# --------------------------------------------------------------- assumptions
ASSUMPTIONS: tuple[Assumption, ...] = (
    Assumption(
        "X1.1",
        "m equal dominant carriers move first and together; the fringe takes fare and delay as "
        "given and supplies s (M - (beta + theta) F) flights.",
        "Brueckner and Van Dender (2008) for the leader and the fringe; the linear supply is this "
        "extension's",
    ),
    Assumption(
        "X1.2",
        "A flight is worth the same whoever flies it, unless a check says otherwise.",
        "this extension; it keeps welfare out of X1",
    ),
    Assumption(
        "X1.3",
        "Every dominant carrier and the fringe fly. A check that moves a value, a cost or a saving "
        "holds while they do, and says where that stops when it has the bound.",
        "this extension; the conditions solved are those of an interior equilibrium",
    ),
    Assumption(
        "X2.1",
        "Effort is a cost of the route, k e^2/2, not a cost per passenger as in chapter 9, and it "
        "is fixed before the carriers compete.",
        "this extension; the reference case X-reference-station of chapter 9 has the same cost",
    ),
    Assumption(
        "X2.2",
        "The two carriers' demands come from one quadratic utility with substitution g in (0, 1).",
        "Singh and Vives (1984)",
    ),
    Assumption(
        "X2.3",
        "Under a threat effort is chosen before the entry decision and seen by the entrant, whose "
        "entry cost is uniform on [0, K_bar].",
        "as in the check X-deterrence of chapter 9",
    ),
    Assumption(
        "X2.4",
        "Effort is costly enough for each problem of the incumbent to have one solution, so that "
        "effort moves in the direction of its marginal value at the effort kept without a rival. "
        "X2-direction gives the bounds alone and against an entrant; under a threat no bound is "
        "derived. A threshold in t or g is for psi = 0 unless the check gives the share.",
        "this extension",
    ),
    Assumption(
        "X3.1",
        "Congestion cost is linear and fares are given (beta = 0) unless a check says otherwise. "
        "Unequal carriers fly routes of their own at given fares and choose at the same time.",
        "this extension; the only distortion left is congestion",
    ),
    Assumption(
        "X3.2",
        "No carrier has power over the price of a slot, and the number of slots binds.",
        "this extension",
    ),
)
