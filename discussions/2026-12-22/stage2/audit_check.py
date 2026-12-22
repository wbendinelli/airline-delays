"""Stage 2, audit of wording: each finding of the four audit sheets, tried with sympy.

Written after the freeze. The protocol fixes the rule (section 6): a finding
counts only if sympy confirms it, that is, at the point the auditor gives,
inside what the module declares, the statement as written fails or a quantity
it relies on leaves its domain. This file applies the rule with the modules'
own functions and proposes nothing.

"Inside what the module declares" is read here as three things: the domains of
the symbols, the module's list of assumptions, and the conditions the statement
itself states. The protocol does not say what to do with a condition that only
another statement of the same module, a docstring or a page states. So each
finding also records where the missing condition is written, if anywhere in the
repository, and the counts are reported both ways.

Run from this folder with the repository's interpreter:
    uv run --offline --project ../../airline-delays python audit_check.py
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from fractions import Fraction
from pathlib import Path

import sympy as sp

from airline_delays.theory import extensions as x
from airline_delays.theory import unified as u

HERE = Path(__file__).parent
Q = sp.Rational
HALF = Q(1, 2)


@dataclass
class Finding:
    check: str
    claim: str  # what the auditor says is wrong, in one line
    auditors: list[str]  # which of the four runs returned it
    point: str
    computed: bool  # sympy gets the auditor's numbers at the point
    inside: bool  # the point respects the symbols, the assumptions and the statement's own words
    fails: (
        bool  # there the statement as written fails, or a quantity it relies on leaves its domain
    )
    counts: bool  # the three together: the rule of the protocol
    detail: str
    elsewhere: str | None  # where the missing condition is written, if anywhere in the repository
    sentence: (
        str | None
    )  # what happens to the sentence itself when only a quantity leaves its domain
    missing: str | None  # the words that would close it

    def __post_init__(self) -> None:
        for name in ("computed", "inside", "fails", "counts"):
            setattr(self, name, bool(getattr(self, name)))


def make(check: str, claim: str, auditors: list[str], point: str, **fields: object) -> Finding:
    computed, inside, fails = (bool(fields.pop(key)) for key in ("computed", "inside", "fails"))
    return Finding(
        check,
        claim,
        auditors,
        point,
        computed,
        inside,
        fails,
        computed and inside and fails,
        str(fields.pop("detail")),
        fields.pop("elsewhere", None),  # type: ignore[arg-type]
        fields.pop("sentence", None),  # type: ignore[arg-type]
        fields.pop("missing", None),  # type: ignore[arg-type]
    )


def show(value: object) -> str:
    """A number as the fraction it is and as a decimal."""
    exact = sp.nsimplify(value)
    return f"{exact} ({float(exact):.4g})" if not exact.is_Integer else str(exact)


def sign(expr: sp.Expr) -> int:
    value = sp.nsimplify(sp.simplify(expr))
    assert value.is_number, value
    return int(sp.sign(value))


# ---------------------------------------------------------------- unified.py
def reference_station() -> Finding:
    effort = u.route_stage()["effort_reference_station_cost"]
    at = {u.B: 1, u.k: 1, u.v: 2, u.S_0: 1}
    one, four = (effort.subs(at).subs(u.m, count) for count in (1, 4))
    station = u.q * (u.A - u.B * (u.q + u.Q_o) - u.v * (u.D - u.e) - u.c) - u.k * u.e**2 / 2
    hessian = sp.simplify(sp.hessian(station, (u.q, u.e)).det())
    w = sp.Symbol("w", positive=True)
    closed = effort.subs(u.B, (u.v**2 + w) / (2 * u.k))  # 2 B k > v^2
    from_two = closed.subs(u.m, 1 + u._j)
    closes = all(
        bool(sp.factor(sp.together(expr)).is_positive)
        for expr in (
            closed.subs(u.m, 1),
            from_two,
            -sp.diff(closed, u.m).subs(u.m, 1),
            -sp.diff(closed, u.m).subs(u.m, 1 + u._j),
        )
    )
    return make(
        "X-reference-station",
        "effort is negative and rises with the number of carriers; the point is not a maximum",
        ["unified/opus", "unified/sonnet"],
        "B = 1, k = 1, v = 2, S_0 = 1; one carrier and four",
        computed=one == -1 and four == 2 and hessian.subs(at) == -2,
        inside=True,
        fails=one < 0 and four > one,
        detail=(
            f"Effort is {one} with one carrier and {four} with four. The second-order "
            f"determinant in passengers and effort is {hessian}, here {hessian.subs(at)}. "
            f"With 2 B k > v^2 effort is positive and falls from one carrier on: {closes}. A "
            "comment of the module and the substitution the check makes carry B k (m + 1) > v^2; "
            "no statement, assumption or page does."
        ),
        elsewhere=None,
        missing="when effort is costly enough for the problem to have a maximum, 2 B k > v^2",
    )


def route_response_only() -> Finding:
    formula = u.route_response().subs({u.Delta_v: 0, u.Delta_omega: 0})
    at = {u.delta: 1, u.M: 12, u.beta: 1, u.theta: 1}
    before, after = (u.traffic(h).subs(at) for h in (HALF, Q(1, 3)))
    rise = u.delta.subs(at) * (after - before)
    return make(
        "H3b-free-sign",
        "the expression is the effort part of the change; entry also moves the airport term",
        ["unified/sonnet"],
        "delta = 1, M = 12, beta = theta = 1, H_a from 1/2 to 1/3, v and omega unchanged",
        computed=formula == 0 and rise == HALF,
        inside=True,
        fails=formula != rise,
        detail=(
            f"The expression gives {formula}; traffic goes from {before} to {after}, so delay on "
            f"the route rises by {rise}."
        ),
        elsewhere="the statement H3a-moderation of the same module gives the airport term",
        missing="through effort, with traffic at the airport unchanged",
    )


# ------------------------------------------------------------- extensions.py
UNIT = {u.M: 1, u.beta: HALF, u.theta: HALF}  # the slope beta + theta is one


def pinned() -> Finding:
    game = x.simultaneous_fringe()
    fringe = sp.simplify(game["F_gap"] * (1 - x.m * game["share_gap"]))
    at = {**UNIT, x.z: HALF}
    flights, shares = {}, {}
    for count in (2, 3):
        flights[count] = sp.limit(fringe.subs(at).subs(x.m, count), x.E, sp.oo)
        shares[count] = sp.limit((x.m * game["share_gap"]).subs(at).subs(x.m, count), x.E, sp.oo)
    without = u.airport_stage()["F_cournot"].subs(u.n, 3).subs(UNIT)
    margin = 1 - HALF - without  # of a fringe flight when only the three dominant carriers fly
    numerator = sp.factor(sp.numer(sp.together(fringe)))
    return make(
        "X1-pinned",
        "for z above M/(m + 1) the fringe would fly a negative number",
        ["extensions/opus", "extensions/sonnet"],
        "M = 1, beta = theta = 1/2, z = 1/2, two carriers (Sonnet) and three (Opus), s to infinity",
        computed=flights == {2: -HALF, 3: -1} and shares == {2: 2, 3: 3},
        inside=True,
        fails=flights[2] < 0 and flights[3] < 0,
        detail=(
            f"Fringe flights in the limit: {flights[2]} with two carriers, {flights[3]} with three; "
            f"the dominant shares add to {shares[2]} and {shares[3]}. The sign is that of "
            f"{numerator}. With the fringe out, three carriers fly {show(without)} in all, which "
            f"depends on m, and a fringe flight would lose {show(-margin)}."
        ),
        elsewhere=None,
        missing="while the fringe flies: z < M/(m + 1)",
    )


def stronger() -> Finding:
    one, two = sp.symbols("N_1 N_2", positive=True)
    game = x._unequal([one, two])
    at = {**UNIT, x.E: 1}

    def state(first: sp.Rational, second: sp.Rational) -> tuple[sp.Expr, sp.Expr]:
        where = {one: first, two: second}
        return tuple(sp.nsimplify(game[key].subs(at).subs(where)) for key in ("F", "HHI"))

    start = state(Q(11, 10), Q(9, 10))
    opus, sonnet = state(Q(11, 10), Q(11, 10)), state(Q(11, 10), Q(23, 25))
    moves = all(after[0] > start[0] and after[1] < start[1] for after in (opus, sonnet))
    return make(
        "X1-stronger",
        "when the carrier that becomes better is the weaker one, the index falls while traffic rises",
        ["extensions/opus", "extensions/sonnet"],
        "M = 1, beta = theta = 1/2, s = 1; values 1.1 and 0.9, the second rises to 0.92 or to 1.1",
        computed=moves,
        inside=False,
        fails=moves,
        detail=(
            f"Traffic and index start at {show(start[0])} and {show(start[1])}; they go to "
            f"{show(sonnet[0])} and {show(sonnet[1])} (0.92), and to {show(opus[0])} and "
            f"{show(opus[1])} (1.1). The point starts from unequal carriers. Assumptions X1.1 and "
            "X1.2 make them equal unless a check says otherwise, and the check moves one carrier "
            "up from there, so the carrier that becomes better is never the weaker one."
        ),
        elsewhere="assumptions X1.1 and X1.2",
        missing="starting from equal carriers",
    )


def unequal() -> Finding:
    at = {**UNIT, x.E: 1}
    gap = Q(1, 5)
    three = x._unequal([u.M + gap, u.M, u.M - gap])
    last = sp.nsimplify(three["f_last"].subs(at))
    equal = sp.nsimplify(x._unequal([u.M, u.M, u.M])["F"].subs(at))
    two = x._unequal([u.M + gap, u.M])
    traffic, weaker = (sp.nsimplify(two[key].subs(at)) for key in ("F", "f_last"))
    third_margin = (1 - gap) - traffic  # of a first flight of the carrier left out
    fringe_margin = 1 - traffic
    pair = x._unequal([u.M + x.g_1, u.M - x.g_1])
    bound = x._in_r(sp.solve(pair["f_last"], x.g_1)[0])
    two_bound = sp.simplify(bound - u.M * (1 - x.r) / 3) == 0
    return make(
        "X1-unequal",
        "with three carriers the weakest would fly a negative number, and traffic moves",
        ["extensions/opus"],
        "M = 1, beta = theta = 1/2, s = 1; three carriers worth 1.2, 1.0 and 0.8",
        computed=last == -Q(3, 20) and traffic == Q(9, 10) and equal == Q(7, 8),
        inside=True,
        fails=last < 0 and traffic != equal,
        detail=(
            f"The third carrier's flights come out at {show(last)}. With it out, the other two "
            f"and the fringe fly {show(traffic)} (the weaker of the two flies {show(weaker)}, a "
            f"first flight of the third would lose {show(-third_margin)}, the fringe's margin is "
            f"{show(fringe_margin)}), against {show(equal)} with three equal carriers. With two "
            f"carriers both fly while the gap is below M (1 - r)/3: {two_bound}."
        ),
        elsewhere=None,
        missing="while every dominant carrier still flies",
    )


def _kinked_total(
    dominant: Fraction, supply: Fraction, value: Fraction, slope: Fraction
) -> Fraction:
    """Total flights once a fringe that cannot fly a negative number has answered."""
    if slope * dominant < value:
        return (dominant + supply * value) / (1 + supply * slope)
    return dominant


def merger_corner() -> Finding:
    joined = x.merger()
    at = {**UNIT, x.m: 3, x.saving: Q(4, 5), x.r: HALF}
    outsider, after = (
        sp.nsimplify(joined[key].subs(at)) for key in ("outsider_flights", "F_after")
    )
    before = sp.nsimplify(x.fringe_stage()["F"].subs(at))
    bound = sp.simplify(sp.solve(u.M - x.b * joined["F_after"], x.saving)[0] - u.M * (1 - x.r)) == 0
    value, slope, supply, gain = Fraction(1), Fraction(1), Fraction(1), Fraction(4, 5)
    grid = [Fraction(step, 1000) for step in range(2001)]

    def merged(flights: Fraction) -> Fraction:
        return flights * (value + gain - slope * _kinked_total(flights, supply, value, slope))

    def other(flights: Fraction) -> Fraction:
        total = _kinked_total(1 + flights, supply, value, slope)
        return flights * (value - slope * total)

    best_merged, best_other = max(grid, key=merged), max(grid, key=other)
    at_the_kink = best_merged == 1 and best_other == 0
    return make(
        "X1-merger",
        "for a large saving the other dominant carrier and the fringe would fly negative numbers",
        ["extensions/sonnet"],
        "M = 1, beta = theta = 1/2, s = 1, three carriers, Sigma = 0.8",
        computed=outsider == -Q(1, 5) and after == Q(11, 10),
        inside=True,
        fails=outsider < 0 and after > 1,
        detail=(
            f"After the merger the outsider's flights come out at {show(outsider)} and traffic at "
            f"{show(after)}, above the M/(beta + theta) = 1 at which the fringe stops. The interior "
            f"solution holds for a saving below (1 - r) M: {bound}. With the outsider and the fringe out and "
            f"the merged carrier flying 1, neither gains by moving (grid of 2001 points each: "
            f"{at_the_kink}); traffic is then 1, against {show(before)} before."
        ),
        elsewhere=None,
        sentence=(
            "the direction the sentence states survives at the point: traffic rises from "
            f"{show(before)} to 1; only the size the check derives does not apply"
        ),
        missing="while the other carriers and the fringe still fly: Sigma < (1 - r) M",
    )


COST = x.k * x.e**2 / 2
STATED_BOUND = 2 * x.v**2 * (2 - x.g * x.psi) ** 2 / (4 - x.g**2) ** 2
PRICE_BOUND = 2 * x.v**2 * (2 - x.g**2 - x.g * x.psi) ** 2 / ((4 - x.g**2) ** 2 * (1 - x.g**2))


def _move(mode: str, at: dict[sp.Symbol, sp.Rational]) -> dict[str, sp.Expr]:
    """The effort kept alone, the effort that solves the condition against the entrant, and signs."""
    market = x.route_market(mode)
    kept = u._solve(sp.diff(market["alone"] - COST, x.e), x.e)
    chosen = u._solve(sp.diff(market["incumbent"] - COST, x.e), x.e)
    gain = sp.diff(market["incumbent"] - market["alone"], x.e).subs(x.e, kept)
    curvature = sp.diff(market["incumbent"] - COST, x.e, 2)
    return {
        key: sp.nsimplify(sp.simplify(expr.subs(at)))
        for key, expr in (
            ("kept", kept),
            ("chosen", chosen),
            ("gain", gain),
            ("curvature", curvature),
        )
    }


def direction_alone() -> Finding:
    market = x.route_market("quantities")
    alone = sp.simplify(sp.diff(market["alone"] - COST, x.e, 2))
    at = {x.g: HALF, x.psi: 1, x.v: 1, x.k: Q(2, 5)}
    bound, curvature = STATED_BOUND.subs(at), alone.subs(at)
    difference = sp.factor(x.v**2 / 2 - STATED_BOUND)
    return make(
        "X2-direction",
        "the stated bound does not make the incumbent's problem alone concave when psi > g/2",
        ["extensions/opus"],
        "g = 1/2, psi = 1, v = 1, k = 0.4 (quantities)",
        computed=bound == Q(8, 25) and curvature == Q(1, 10),
        inside=True,
        fails=at[x.k] > bound and curvature > 0,
        detail=(
            f"The stated bound is {show(bound)}, below k. Alone, the second derivative of profit "
            f"net of the cost of effort is {alone}, here {show(curvature)}: the effort kept "
            f"without a rival is a minimum. v^2/2 less the stated bound is {difference}, positive "
            "when psi > g/2. The check names k > v^2/2 only as the claim it rejects."
        ),
        elsewhere=None,
        missing="and k > v^2/2, which is the larger bound when psi > g/2",
    )


def direction_prices() -> Finding:
    market = x.route_market("prices")
    form = sp.simplify(sp.diff(market["incumbent"] - COST, x.e, 2) - (PRICE_BOUND - x.k)) == 0
    opus = {x.g: Q(4, 5), x.psi: 0, x.v: 1, x.k: Q(4, 5)}
    sonnet = {x.g: Q(9, 10), x.psi: 0, x.v: 1, x.k: Q(4, 5), x.A_I: Q(3, 8), x.A_E: Q(4, 5)}
    first = (STATED_BOUND.subs(opus), PRICE_BOUND.subs(opus))
    second = (STATED_BOUND.subs(sonnet), PRICE_BOUND.subs(sonnet))
    move = _move("prices", sonnet)
    against = move["gain"] > 0 and move["chosen"] < move["kept"] and move["curvature"] > 0
    return make(
        "X2-direction",
        "the stated bound is the one for quantities; in prices the problem is not concave under it",
        ["extensions/opus", "extensions/sonnet"],
        "prices, psi = 0, v = 1, k = 0.8; g = 0.8 (Opus); g = 0.9 with A_I = 3/8, A_N = 4/5 (Sonnet)",
        computed=form and first[0] < Q(4, 5) < first[1] and second[0] < Q(4, 5) < second[1],
        inside=True,
        fails=against,
        detail=(
            "In prices the second derivative of the incumbent's profit is "
            "2 v^2 (2 - g^2 - g psi)^2/((4 - g^2)^2 (1 - g^2)) - k "
            f"(checked: {form}). At g = 0.8 the stated bound is {show(first[0])} and the one for "
            f"prices {show(first[1])}; at g = 0.9, {show(second[0])} and {show(second[1])}. At the "
            f"second point the effort kept alone is {show(move['kept'])}, the marginal value there "
            f"is {show(move['gain'])}, and the effort that solves the condition against the "
            f"entrant is {show(move['chosen'])}: it moves against the marginal value."
        ),
        elsewhere=None,
        missing=(
            "in quantities; in prices the bound is "
            "k > 2 v^2 (2 - g^2 - g psi)^2/((4 - g^2)^2 (1 - g^2))"
        ),
    )


def entry_not_concave() -> Finding:
    at = {x.g: Q(9, 10), x.psi: 0, x.v: 1, x.k: Q(3, 5), x.A_I: Q(1, 6), x.A_E: Q(17, 20)}
    move = _move("quantities", at)
    threshold = x.entry_threshold().subs(at)
    strength = at[x.A_E] / (at[x.A_I] + move["kept"])
    bound = STATED_BOUND.subs(at)
    against = move["gain"] < 0 and move["chosen"] > move["kept"] and move["curvature"] > 0
    return make(
        "X2-entry",
        "above the threshold the effort that solves the condition rises when k is below the bound",
        ["extensions/sonnet"],
        "quantities, g = 0.9, psi = 0, v = 1, k = 0.6, A_I = 1/6, A_N = 0.85",
        computed=strength == Q(17, 20) and strength > threshold and at[x.k] < bound,
        inside=True,
        fails=against,
        detail=(
            f"The entrant's strength is {show(strength)}, above the threshold {show(threshold)}, "
            f"and the marginal value at the effort kept alone, {show(move['kept'])}, is "
            f"{show(move['gain'])}. The effort that solves the condition against the entrant is "
            f"{show(move['chosen'])}. k is below the bound of X2-direction, {show(bound)}, so the "
            "problem is not concave there."
        ),
        elsewhere="the statement X2-direction, just before it, and the page",
        missing="with effort costly enough (X2-direction)",
    )


def equal_rival_not_concave() -> Finding:
    at = {x.g: Q(9, 10), x.psi: 0, x.v: 1, x.k: Q(11, 20), x.A_I: Q(1, 11), x.A_E: 1}
    move = _move("quantities", at)
    strength = at[x.A_E] / (at[x.A_I] + move["kept"])
    bound = STATED_BOUND.subs(at)
    against = move["gain"] < 0 and move["chosen"] > move["kept"] and move["curvature"] > 0
    return make(
        "X2-equal-rival",
        "an equal entrant raises the effort that solves the condition when k is below the bound",
        ["extensions/sonnet"],
        "quantities, g = 0.9, psi = 0, v = 1, k = 0.55, A_I = 1/11, A_N = 1",
        computed=strength == 1 and Q(1, 2) < at[x.k] < bound,
        inside=True,
        fails=against,
        detail=(
            f"The marginal value at the effort kept alone, {show(move['kept'])}, is "
            f"{show(move['gain'])}, and the effort that solves the condition against the entrant "
            f"is {show(move['chosen'])}. k is above v^2/2 and below the bound of X2-direction, "
            f"{show(bound)}."
        ),
        elsewhere="the statement X2-direction and the page",
        missing="with effort costly enough (X2-direction)",
    )


def _response(mode: str, key: str, at: dict[sp.Symbol, sp.Rational]) -> int:
    """The sign of a marginal value of the module; ``a``, ``v`` and ``K_bar`` only scale it."""
    scale = {x.a: 1, x.v: 1, x.K_bar: 1}
    return sign(x.effort_response(mode)[key].subs(at).subs(scale))


def entry_prices_share() -> Finding:
    at = {x.g: HALF, x.psi: 1, x.t: Q(2, 5)}
    threshold = x.entry_threshold("prices").subs(at)
    floor, ceiling = (x.g / (2 - x.g**2)).subs(at), ((2 - x.g**2) / x.g).subs(at)
    value, at_zero = (
        _response("prices", "entry", at),
        _response("prices", "entry", {**at, x.psi: 0}),
    )
    return make(
        "X2-entry-prices",
        "the threshold is the one for psi = 0, which the sentence does not say",
        ["extensions/opus"],
        "prices, g = 1/2, psi = 1, t = 0.4",
        computed=floor < at[x.t] < threshold < ceiling and value == -1,
        inside=True,
        fails=value == -1,
        detail=(
            f"The threshold is {show(threshold)} and both sell between {show(floor)} and "
            f"{show(ceiling)}, so t = 0.4 should raise punctuality. The marginal value has sign "
            f"{value} with psi = 1 and {at_zero} with psi = 0."
        ),
        elsewhere=(
            "the statement X2-entry, which the sentence continues, opens with psi = 0, and so "
            "does the docstring of the threshold"
        ),
        missing="with psi = 0",
    )


def order_share() -> Finding:
    signs = {}
    for name, share in (("opus", HALF), ("sonnet", Q(3, 10))):
        low, high = Q(1, 4), 4  # g/2 and 2/g at g = 1/2
        grid = [low + (high - low) * Q(step, 40) for step in range(1, 40)]
        signs[name] = {
            _response("quantities", "threat", {x.g: HALF, x.psi: share, x.t: t}) for t in grid
        }
    at_zero = _response("quantities", "threat", {x.g: HALF, x.psi: 0, x.t: Q(3, 5)})
    return make(
        "X2-order",
        "with psi at or above g/2 no entrant's threat raises punctuality: there is no such range",
        ["extensions/opus", "extensions/sonnet"],
        "quantities, g = 1/2; psi = 1/2 (Opus) and psi = 0.3 (Sonnet); every t at which both sell",
        computed=signs == {"opus": {-1}, "sonnet": {-1}},
        inside=True,
        fails=signs == {"opus": {-1}, "sonnet": {-1}},
        detail=(
            "At 39 strengths between g/2 and 2/g the marginal value of effort under a threat has "
            f"signs {sorted(signs['opus'])} with psi = 1/2 and {sorted(signs['sonnet'])} with "
            f"psi = 0.3; with psi = 0 and t = 0.6 it has sign {at_zero}. The module's own check "
            "X2-shared proves the same for every psi above g/2."
        ),
        elsewhere=(
            "X2-entry and X2-threat, whose thresholds the sentence compares, open with psi = 0; "
            "X2-shared states the other case"
        ),
        missing="with psi = 0",
    )


def equal_threat_share() -> Finding:
    opus = _response("quantities", "threat", {x.g: Q(4, 5), x.psi: HALF, x.t: 1})
    sonnet = _response("quantities", "threat", {x.g: Q(9, 10), x.psi: HALF, x.t: 1})
    at_zero = _response("quantities", "threat", {x.g: Q(4, 5), x.psi: 0, x.t: 1})
    return make(
        "X2-equal-threat",
        "the threshold in g is the one for psi = 0, which the sentence does not say",
        ["extensions/opus", "extensions/sonnet"],
        "quantities, t = 1, psi = 1/2; g = 0.8 (Opus) and g = 0.9 (Sonnet)",
        computed=opus == -1 and sonnet == -1,
        inside=True,
        fails=opus == -1 and sonnet == -1,
        detail=(
            f"Both values of g are above 0.56, and the marginal value under the threat of an equal "
            f"entrant has sign {opus} and {sonnet}; with psi = 0 at g = 0.8 it has sign {at_zero}."
        ),
        elsewhere="X2-threat opens with psi = 0; the docstring of the threshold says so",
        missing="with psi = 0",
    )


def _tolls() -> dict[str, sp.Expr]:
    rule = x.one_toll()
    return {**rule, "damage": u.theta * rule["F_efficient"]}


SLOPING = {u.M: 3, u.beta: 1, u.theta: 1}
PAIR = {x.m: 1, x.kf: 1}
FARES = (
    "the docstring of the game and the page say fares are given; the statement "
    "X3-sloping-demand gives the toll once demand slopes"
)


def two_thirds() -> Finding:
    rule = _tolls()
    reached = rule["F"].subs(x.T, Q(2, 3) * rule["damage"]).subs(PAIR).subs(SLOPING)
    efficient, needed = (rule[key].subs(PAIR).subs(SLOPING) for key in ("F_efficient", "toll"))
    return make(
        "X3-two-thirds",
        "a toll of 2/3 of the damage does not restore efficient traffic when demand slopes",
        ["extensions/opus", "extensions/sonnet"],
        "M = 3, beta = 1, theta = 1, a leader and a follower",
        computed=reached == Q(7, 8) and efficient == 1 and needed == Q(1, 3),
        inside=True,
        fails=reached != efficient,
        detail=(
            f"Efficient traffic is {efficient} and the damage there {rule['damage'].subs(SLOPING)}. "
            f"A toll of 2/3 gives traffic {show(reached)}; the toll that restores it is "
            f"{show(needed)}."
        ),
        elsewhere=FARES,
        missing="with fares given (beta = 0)",
    )


def two_thirds_base() -> Finding:
    rule = _tolls()
    at = {**PAIR, **SLOPING}
    untaxed = rule["F"].subs(x.T, 0).subs(at)
    share = rule["toll"].subs(at) / (u.theta.subs(SLOPING) * untaxed)
    cut = rule["F"].subs(x.T, Q(2, 3) * untaxed).subs(at) / rule["F_efficient"].subs(at)
    return make(
        "X3-two-thirds-base",
        "the fractions 4/9 and 3/4 hold only with fares given",
        ["extensions/opus", "extensions/sonnet"],
        "M = 3, beta = 1, theta = 1, a leader and a follower",
        computed=untaxed == Q(9, 8) and share == Q(8, 27) and cut == Q(27, 32),
        inside=True,
        fails=share != Q(4, 9) and cut != Q(3, 4),
        detail=(
            f"Untaxed traffic is {show(untaxed)}. The toll that restores efficient traffic is "
            f"{show(share)} of the damage there, not 4/9, and 2/3 of that damage cuts traffic to "
            f"{show(cut)} of the efficient level, not 3/4."
        ),
        elsewhere=FARES,
        missing="with fares given (beta = 0)",
    )


def together() -> Finding:
    rule = _tolls()
    at = {x.m: 2, x.kf: 0, **SLOPING}
    share = (rule["toll"] / rule["damage"]).subs(at)
    reached = rule["F"].subs(x.T, rule["damage"] / 2).subs(at)
    return make(
        "X3-together",
        "the single toll is not 1/2 of the damage when demand slopes",
        ["extensions/opus", "extensions/sonnet"],
        "M = 3, beta = 1, theta = 1, two carriers that move together",
        computed=share == 0 and reached == Q(5, 6),
        inside=True,
        fails=share != HALF,
        detail=(
            f"The toll that restores efficient traffic is {share} of the damage: the two already "
            f"fly the efficient total. A toll of 1/2 would cut traffic to {show(reached)}."
        ),
        elsewhere=FARES,
        missing="with fares given (beta = 0)",
    )


def order_of_moves() -> Finding:
    rule = _tolls()
    alike = (x.m + 1) * (x.kf + 1) - 1
    share = (rule["toll"] / rule["damage"]).subs(PAIR).subs(SLOPING)
    form = sp.simplify(rule["F"] - (u.M - x.T) / x.b * alike / (alike + 1)) == 0
    return make(
        "X3-order-of-moves",
        "the single toll is not 1 - 1/N of the damage when demand slopes",
        ["extensions/opus", "extensions/sonnet"],
        "M = 3, beta = 1, theta = 1, a leader and a follower (N = 3)",
        computed=share == Q(1, 3) and form,
        inside=True,
        fails=share != Q(2, 3),
        detail=(
            f"The toll is {show(share)} of the damage, not 2/3. The second half of the sentence, "
            f"that the airport behaves like N carriers that move together, holds with any slope: "
            f"{form}."
        ),
        elsewhere=FARES,
        missing="with fares given (beta = 0)",
    )


def two_tolls() -> Finding:
    rule = _tolls()
    lead, follow = sp.symbols("f_1 f_2", positive=True)
    damage = rule["damage"]
    answer = u._solve(sp.diff(follow * (u.M - damage / 2 - x.b * (lead + follow)), follow), follow)
    first = u._solve(sp.diff(lead * (u.M - 3 * damage / 4 - x.b * (lead + answer)), lead), lead)
    flights = (first.subs(SLOPING), answer.subs(lead, first).subs(SLOPING))
    efficient = rule["F_efficient"].subs(SLOPING)
    given = {u.M: 3, u.beta: 0, u.theta: 1}
    flat = (
        first.subs(given),
        answer.subs(lead, first).subs(given),
        rule["F_efficient"].subs(given),
    )
    return make(
        "X3-two-tolls",
        "the two tolls of chapter 3 give neither the efficient total nor equal flights when demand slopes",
        ["extensions/opus", "extensions/sonnet"],
        "M = 3, beta = 1, theta = 1; tolls of 3/4 and 1/2 of the damage",
        computed=flights == (HALF, Q(3, 8)) and efficient == 1,
        inside=True,
        fails=sum(flights) != efficient and flights[0] != flights[1],
        detail=(
            f"The leader flies {show(flights[0])} and the follower {show(flights[1])}, "
            f"{show(sum(flights))} in all against {efficient}. With beta = 0 they fly "
            f"{show(flat[0])} and {show(flat[1])}, which add to the efficient {show(flat[2])}."
        ),
        elsewhere=FARES,
        missing="with fares given (beta = 0)",
    )


def sloping_demand() -> Finding:
    rule = _tolls()
    at = {**PAIR, u.M: 5, u.beta: 3, u.theta: 1}
    toll = rule["toll"].subs(at)
    reached, efficient = rule["F"].subs(x.T, rule["toll"]).subs(at), rule["F_efficient"].subs(at)
    return make(
        "X3-sloping-demand",
        "the charge is negative when beta > 2 theta, and the sentence calls it a toll",
        ["extensions/opus"],
        "M = 5, beta = 3, theta = 1, a leader and a follower",
        computed=toll == -Q(1, 3) and reached == efficient,
        inside=True,
        fails=False,
        detail=(
            f"The charge is {show(toll)} and with it traffic is the efficient {efficient}: the "
            "formula of the sentence holds. The module declares the charge as a real number, and "
            "E1-toll-sign of the first module says of the same formula that it is a subsidy below "
            "the efficient number of carriers."
        ),
        elsewhere="the statement E1-toll-sign of the first module",
        missing=None,
    )


def history() -> Finding:
    case = x.carriers_apart(2)
    at = {case["A"][0]: 1, case["A"][1]: Q(2, 5), x.gamma: 1, u.theta: Q(1, 10)}
    efficient = [sp.nsimplify(f.subs(at)) for f in case["f_star"]]
    own = sp.Symbol("f", positive=True)
    alone = (
        at[case["A"][1]] * own - own**2 / 2 - u.theta.subs(at) * own**2
    )  # the first holds no slot
    last_slot = sp.diff(alone, own).subs(own, 1)
    flown = sp.solve(sp.diff(alone, own), own)[0]
    return make(
        "X3-history",
        "a carrier given more slots than it wants leaves some idle, so the rule does not fix the total",
        ["extensions/opus"],
        "gamma = 1, theta = 0.1, A_1 = 1, A_2 = 0.4; every slot given to the second carrier",
        computed=efficient == [Q(4, 5), Q(1, 5)] and last_slot == -Q(4, 5) and flown == Q(1, 3),
        inside=False,
        fails=flown < 1,
        detail=(
            f"Efficient flights are {efficient[0]} and {efficient[1]}. Holding all the slots, the "
            f"second carrier would fly {show(flown)}; its last slot is worth {show(last_slot)}. At "
            "that point the number of slots does not bind, and assumption X3.2 says it binds."
        ),
        elsewhere="assumption X3.2",
        missing="by any rule under which every slot is flown",
    )


TESTS = (
    reference_station,
    route_response_only,
    pinned,
    stronger,
    unequal,
    merger_corner,
    direction_alone,
    direction_prices,
    entry_not_concave,
    entry_prices_share,
    equal_rival_not_concave,
    order_share,
    equal_threat_share,
    two_thirds,
    two_thirds_base,
    together,
    order_of_moves,
    two_tolls,
    sloping_demand,
    history,
)

#: What each sheet returned, to tie every returned finding to one test above.
RETURNED = {
    "unified/opus": 1,
    "unified/sonnet": 2,
    "extensions/opus": 15,
    "extensions/sonnet": 14,
}
#: Sonnet's finding on X2-entry-prices is the one on prices in X2-direction, at the same point.
ALSO = {
    "extensions/sonnet": ["X2-entry-prices: tested as X2-direction in prices, at the same point"]
}


def main() -> None:
    findings = [test() for test in TESTS]
    per_sheet = {}
    for sheet, returned in RETURNED.items():
        mine = [f for f in findings if sheet in f.auditors]
        extra = len(ALSO.get(sheet, []))
        assert len(mine) + extra == returned, (sheet, len(mine), extra, returned)
        per_sheet[sheet] = {
            "returned": returned,
            "computed": sum(f.computed for f in mine) + extra,
            "counts": sum(f.counts for f in mine) + extra,
            "counts and written nowhere": sum(f.counts and f.elsewhere is None for f in mine)
            + extra,
            "outside what the module declares": sum(not f.inside for f in mine),
            "no failure": sum(f.inside and not f.fails for f in mine),
        }
    sheets = {}
    for name in ("unified_opus", "unified_sonnet", "extensions_opus", "extensions_sonnet"):
        sheet = json.loads((HERE / "sheets" / f"audit_{name}.json").read_text())
        sheets[name] = {
            "findings": len(sheet["findings"]),
            "examined and sound": len(sheet["examined_and_sound"]),
            "not examined": sheet["not_examined"],
        }
    summary = {
        "distinct findings": len(findings),
        "checks flagged": len({f.check for f in findings}),
        "computed": sum(f.computed for f in findings),
        "counts": sum(f.counts for f in findings),
        "counts, condition written nowhere": sum(
            f.counts and f.elsewhere is None for f in findings
        ),
        "counts, condition written elsewhere": sum(
            f.counts and f.elsewhere is not None for f in findings
        ),
        "does not count": [f.check for f in findings if not f.counts],
        "checks that count": sorted({f.check for f in findings if f.counts}),
        "known positive returned by": [s for s in RETURNED if s in findings[2].auditors],
    }
    out = {
        "summary": summary,
        "per sheet": per_sheet,
        "sheets": sheets,
        "findings": [asdict(f) for f in findings],
    }
    (HERE / "audit_findings.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    lines = ["# Audit of wording: each finding against the module", ""]
    lines += [
        "| Check | Returned by | Computed | Inside | Fails | Counts | Condition written |",
        "|---|---|---|---|---|---|---|",
    ]
    for f in findings:
        by = ", ".join(a.split("/")[1] for a in f.auditors)
        where = "nowhere" if f.elsewhere is None else "elsewhere"
        where = where if f.counts else "n/a"
        lines.append(
            f"| `{f.check}` | {by} | {f.computed} | {f.inside} | {f.fails} | {f.counts} | {where} |"
        )
    for f in findings:
        lines += ["", f"## `{f.check}`: {f.claim}", "", f"- Point: {f.point}", f"- {f.detail}"]
        if f.elsewhere:
            lines.append(f"- Written elsewhere: {f.elsewhere}.")
        if f.sentence:
            lines.append(f"- The sentence: {f.sentence}.")
        if f.missing:
            lines.append(f"- Words that close it: {f.missing}.")
    (HERE / "reports" / "audit.md").write_text("\n".join(lines) + "\n")
    print(json.dumps({"summary": summary, "per sheet": per_sheet, "sheets": sheets}, indent=2))
    for f in findings:
        print(
            f"\n{f.check}: computed={f.computed} inside={f.inside} fails={f.fails} counts={f.counts}"
        )
        print("  " + f.detail)


if __name__ == "__main__":
    main()
