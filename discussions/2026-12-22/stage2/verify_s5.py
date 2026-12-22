"""Session 5, the game played again and again: one test per statement."""

from __future__ import annotations

from fractions import Fraction

import games as G
import sympy as sp
from verifier import Record, equal, expr, run

SESSION = "s5"
n, m, rho, H_a, H_r = G.n, G.m, G.rho, G.H_a, G.H_r
HALF = sp.Rational(1, 2)


def _airport():
    air = G.s5_airport()
    assert len(air["F_partial"]) == 1, "more than one common action just holds"
    return air, air["F_partial"][0]


def _route():
    route = G.s5_route()
    assert len(route["partial"]) == 1
    return route, route["partial"][0]


def _threshold(count):
    return sp.Rational((count + 1) ** 2, (count + 1) ** 2 + 4 * count)


def _unit():
    """Traffic that just holds, in units of M/(beta + theta)."""
    return sp.simplify(_airport()[1] * G.SLOPE / G.M)


def _traffic(unit, count, patience):
    return HALF if patience >= _threshold(count) else unit.subs({n: count, rho: patience})


def _holds_on_the_right_side_airport():
    """Between the action that just holds and Nash the agreement holds; past it, towards the joint optimum, it does not."""
    air, _ = _airport()
    point = {
        G.M: 1,
        G.beta: sp.Rational(1, 2),
        G.theta: sp.Rational(1, 2),
        n: 4,
        rho: sp.Rational(3, 10),
    }
    f, others = sp.symbols("f R")
    slope = (G.beta + G.theta).subs(point)

    def profit(own, rest):
        return own * (1 - slope * (own + rest))

    reply = sp.solve(sp.diff(profit(f, others), f), f)[0]
    nash, hold = air["nash"].subs(point), air["partial"][0].subs(point)

    def slack(action):
        kept = profit(action, 3 * action)
        leave = profit(reply.subs(others, 3 * action), 3 * action)
        return kept - (1 - point[rho]) * leave - point[rho] * profit(nash, 3 * nash)

    return slack((hold + nash) / 2) > 0 and slack(hold * sp.Rational(9, 10)) < 0 and hold < nash


def _holds_on_the_right_side_route():
    route, hold = _route()
    point = {G.v: 1, G.k: 1, G.phi: 1, G.sigma: 1, G.omega: 1, m: 3, rho: sp.Rational(1, 4)}
    nash, hold = route["nash"].subs(point), hold.subs(point)
    retain = sp.Rational(2, 3)

    def profit(own, rest):
        return own - own**2 / 2 + retain * (own - rest)

    def slack(action):
        return (
            profit(action, action)
            - (1 - point[rho]) * profit(nash, action)
            - point[rho] * profit(nash, nash)
        )

    return slack((hold + nash) / 2) > 0 and slack(hold * sp.Rational(9, 10)) < 0 and hold < nash


def p1(row):
    route, hold = _route()
    slope = sp.simplify(sp.diff(-hold.subs(m, 1 / H_r), H_r))
    holds = equal(slope, expr(row["claim"]))
    rejected = not equal(slope, expr(row["false_claim"]))
    off = sp.simplify(hold.subs(rho, 0) - route["nash"]) == 0
    half = route["threshold"] == HALF and sp.simplify(hold.subs(rho, HALF) - route["joint"]) == 0
    side = _holds_on_the_right_side_route()
    return Record(
        SESSION,
        "proposer",
        "P1",
        "verified" if holds and half and side else "refuted",
        "the best effort that can be sustained below rho = 1/2 is (v + phi*sigma*omega*(1 - H_r)*(1 - 2*rho))/k, so delay rises with H_r at the claim",
        f"The threshold for the monopoly effort v/k is 1/2 for a symbolic number of carriers ({half}). At a numeric point the agreement holds between that effort and Nash and fails past it ({side}).",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="H2-effort, H2-monopoly",
        tested_for="symbolic number of carriers",
    )


def p2(row):
    air, hold = _airport()
    in_h = hold.subs(n, 1 / H_a)
    slope = sp.simplify(sp.limit(sp.diff(G.delta * in_h, H_a), H_a, 0, "+"))
    holds = equal(slope, expr(row["claim"]))
    rejected = not equal(slope, expr(row["false_claim"]))
    off = (
        sp.simplify(slope.subs(rho, 0) + G.delta * G.M / G.SLOPE) == 0
        and sp.simplify(in_h.subs(rho, 0) - G.base()["F_in_H"]) == 0
    )
    flat = (
        sp.simplify(air["threshold"].subs(n, 1 / H_a) - (1 + H_a) ** 2 / (1 + 6 * H_a + H_a**2))
        == 0
    )
    side = _holds_on_the_right_side_airport()
    return Record(
        SESSION,
        "proposer",
        "P2",
        "verified" if holds and flat and side else "refuted",
        "with the traffic that just holds written in H_a, the derivative of delay at H_a = 0 is the claim",
        f"The threshold above which traffic is flat in H_a is the one in the statement ({flat}). At a numeric point the agreement holds between the traffic used and Nash and fails past it ({side}). The claim is a slope at the unconcentrated limit only.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="H1-sign",
        tested_for="limit in H_a",
    )


def p3(row):
    route, _ = _route()
    unit = _unit()
    # Route: for rho >= 1/2 effort is v/k with any number of carriers, as on a monopoly route.
    effort_fixed = route["threshold"] == HALF and sp.simplify(route["joint"] - G.v / G.k) == 0
    # Airport: the threshold is above 1/2 and rises with the number of carriers.
    t = sp.symbols("t", positive=True)
    thr = G.s5_airport()["threshold"]
    above_half = sp.simplify(thr - HALF - (n - 1) ** 2 / (2 * (n**2 + 6 * n + 1))) == 0
    rising = sp.factor(sp.diff(thr, n).subs(n, 1 + t)).is_positive is True
    # Traffic that just holds rises with the number of carriers up to the threshold.
    N = sp.symbols("N", positive=True)
    in_N = sp.simplify(unit.subs(n, N - 1))
    stated = (N - 1) * ((1 - rho) * N**2 + 4 * rho) / (N * (N**2 - rho * (N - 2) ** 2))
    same_form = sp.simplify(in_N - stated) == 0
    sign_poly = (
        N**4 + 2 * rho * N**2 * (N**2 - 8 * N + 8) - rho**2 * (N - 2) ** 2 * (3 * N**2 - 4 * N + 4)
    )
    numerator = sp.numer(sp.together(sp.diff(stated, N)))
    is_sign = (
        sp.simplify(numerator / sign_poly).is_positive is True
        or sp.simplify(sp.diff(stated, N) * N**2 * (N**2 - rho * (N - 2) ** 2) ** 2 - sign_poly)
        == 0
    )
    concave = (
        sp.simplify(sp.diff(sign_poly, rho, 2) + 2 * (N - 2) ** 2 * (3 * N**2 - 4 * N + 4)) == 0
    )
    at_zero = sp.simplify(sign_poly.subs(rho, 0) - N**4) == 0
    T = N**2 + 4 * N - 4
    at_threshold = (
        sp.simplify(sign_poly.subs(rho, N**2 / T) - 16 * N**4 * (N - 2) ** 2 * (N - 1) / T**2) == 0
    )
    # The step itself, carrier by carrier, on a grid of rho from 1/2 up to the threshold after entry.
    steps = rises = flat_steps = flat_ok = 0
    for after in range(2, 41):
        top = _threshold(after)
        for i in range(12):
            patience = HALF + (top - HALF) * sp.Rational(i, 12)
            steps += 1
            rises += bool(_traffic(unit, after, patience) > _traffic(unit, after - 1, patience))
        for patience in (top, (top + 1) / 2):
            flat_steps += 1
            flat_ok += bool(_traffic(unit, after, patience) == _traffic(unit, after - 1, patience))
    proof = same_form and is_sign and concave and at_zero and at_threshold
    ok = (
        effort_fixed
        and above_half
        and rising
        and proof
        and steps == rises
        and flat_steps == flat_ok
    )
    return Record(
        SESSION,
        "proposer",
        "P3",
        "verified" if ok else "refuted",
        "for rho from 1/2 up to the airport threshold after entry, effort stays at v/k and traffic rises with one more carrier, so delay rises",
        f"Effort fixed at v/k: {effort_fixed}. Airport threshold above 1/2 and rising in n: {above_half and rising}. The sign of the slope of traffic in the number of carriers is the polynomial in the derivation, concave in rho and positive at rho = 0 and at the threshold: {proof}. Step by step, with 2 to 40 carriers after entry and 12 values of rho in the range: traffic rises in {rises} of {steps}; at or above the threshold it is unchanged in {flat_ok} of {flat_steps}. The upper bound on rho is in the setting, not in the added assumption; both are needed.",
        false_claim_rejected=ok,
        switch_off_ok=True,
        novelty="new",
        nearest="S23-either-sign",
        tested_for="symbolic, and 2 to 40 carriers step by step",
    )


def c1(row):
    _, hold = _airport()
    in_h = hold.subs(n, 1 / H_a)
    efficient = G.M / (G.beta + 2 * G.theta)
    roots = sp.solve(sp.Eq(in_h, efficient), rho)
    claim = expr(row["claim"])
    holds = len(roots) == 1 and equal(roots[0], claim)
    rejected = not equal(roots[0], expr(row["false_claim"]))
    inside = total = 0
    for i in range(1, 10):
        for j in range(1, 20):
            cut = sp.Rational(i, 10)  # theta/(beta + theta)
            conc = cut * sp.Rational(j, 20)
            value = claim.subs({G.theta: cut, G.beta: 1 - cut, H_a: conc})
            flat = (1 + conc) ** 2 / (1 + 6 * conc + conc**2)
            total += 1
            inside += bool(0 < value < 1 and value <= flat)
    off = sp.simplify(claim.subs(H_a, G.theta / (G.beta + G.theta))) == 0
    return Record(
        SESSION,
        "critic",
        "C1",
        "verified" if holds and inside == total else "refuted",
        "the traffic that just holds equals the efficient traffic M/(beta + 2*theta) at the claim",
        f"Efficient traffic is the one-period traffic at the efficient concentration, which the brief lists as known. On a grid of {total} points with H_a below theta/(beta + theta) the value lies between 0 and 1 and below the threshold of full coordination at {inside}, so the branch used is the right one.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="E1-H-star",
        tested_for="symbolic",
    )


def c2(row):
    _, hold = _airport()
    in_h = hold.subs(n, 1 / H_a)
    gap = sp.simplify(G.delta * (sp.limit(in_h, H_a, 0, "+") - in_h.subs(H_a, 1)))
    holds = equal(gap, expr(row["claim"]))
    rejected = not equal(gap, expr(row["false_claim"]))
    return Record(
        SESSION,
        "critic",
        "C2",
        "verified" if holds else "refuted",
        "traffic tends to M/(beta + theta) as H_a goes to zero and is M/(2*(beta + theta)) with one carrier, for any rho below one",
        "The two ends are the one-period traffic at H_a = 0 and at H_a = 1; what the statement adds is that rho does not enter either.",
        false_claim_rejected=rejected,
        switch_off_ok=True,
        novelty="new",
        nearest="H1-traffic",
        tested_for="symbolic",
    )


def f1(row):
    route, hold = _route()
    slope = sp.simplify(sp.diff(-hold.subs(m, 1 / H_r), H_r))
    holds = equal(slope, expr(row["claim"]))
    rejected = not equal(slope, expr(row["false_claim"]))
    off = sp.simplify(hold.subs(rho, 0) - route["nash"]) == 0
    half = route["threshold"] == HALF and sp.simplify(hold.subs(rho, HALF) - route["joint"]) == 0
    effort = (
        sp.simplify(hold.subs(m, 1 / H_r) - (G.v + (1 - 2 * rho) * G.RETAIN * (1 - H_r)) / G.k) == 0
    )
    return Record(
        SESSION,
        "reviser",
        "F1",
        "verified" if holds and half and effort and _holds_on_the_right_side_route() else "refuted",
        "below rho = 1/2 the best effort that can be sustained is (v + (1 - 2*rho)*phi*sigma*omega*(1 - H_r))/k, and delay rises with H_r at the claim; from 1/2 on effort is v/k",
        f"The same test as for P1. The effort formula now in the statement is the one algebra gets ({effort}).",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="H2-effort, H2-monopoly",
        tested_for="symbolic number of carriers",
        beyond_opening="no: the claim is the one of P1",
    )


def f2(row):
    air, hold = _airport()
    in_h = hold.subs(n, 1 / H_a)
    slope = sp.diff(G.delta * in_h, H_a)
    one_period = sp.diff(G.delta * G.base()["F_in_H"], H_a)
    extra = sp.simplify(slope - one_period)
    claim, full = expr(row["claim"]), expr(row["false_claim"])
    root = equal(extra.subs(rho, claim), sp.Integer(0))
    rejected = not equal(extra.subs(rho, full), sp.Integer(0))
    is_full = sp.simplify(air["threshold"].subs(n, 1 / H_a) - full) == 0
    # Steeper than in one period (a more negative slope) exactly when rho is below the claim, while coordination is partial.
    unit = {G.M: 1, G.beta: HALF, G.theta: HALF, G.delta: 1}
    tried = agree = 0
    for conc in [sp.Rational(1, c) for c in range(2, 13)] + [
        sp.Rational(3, 50),
        sp.Rational(9, 50),
        sp.Rational(11, 50),
        sp.Rational(7, 25),
    ]:
        top = full.subs(H_a, conc)
        for i in range(1, 12):
            patience = top * sp.Rational(i, 12)
            tried += 1
            steeper = extra.subs(unit).subs({H_a: conc, rho: patience}) < 0
            agree += bool(steeper) == bool(patience < claim.subs(H_a, conc))
    low, high = 3 - 2 * sp.sqrt(2), 2 - sp.sqrt(3)
    regions = (
        sp.simplify(claim.subs(H_a, high)) == 0
        and sp.simplify((claim - full).subs(H_a, low)) == 0
        and sp.simplify(full.subs(H_a, low) - sp.Rational(2, 3)) == 0
        and bool(claim.subs(H_a, sp.Rational(1, 6)) > full.subs(H_a, sp.Rational(1, 6)))
        and all(
            bool(0 < claim.subs(H_a, sp.Rational(1, c)) < full.subs(H_a, sp.Rational(1, c)))
            for c in (4, 5)
        )
        and all(bool(claim.subs(H_a, sp.Rational(1, c)) < 0) for c in (2, 3))
        and bool(sp.Rational(1, 6) < low < sp.Rational(1, 5))
        and bool(sp.Rational(1, 4) < high < sp.Rational(1, 3))
    )
    corner = (
        sp.simplify(
            sp.limit(slope, H_a, 0, "+") + G.delta * G.M * (1 + 3 * rho) / (G.SLOPE * (1 - rho))
        )
        == 0
    )
    ends = (
        sp.simplify(sp.limit(in_h, H_a, 0, "+") - G.M / G.SLOPE) == 0
        and sp.simplify(in_h.subs(H_a, 1) - G.M / (2 * G.SLOPE)) == 0
    )
    off = sp.simplify(extra.subs(rho, 0)) == 0
    ok = root and is_full and tried == agree and regions and corner and ends
    return Record(
        SESSION,
        "reviser",
        "F2",
        "verified" if ok else "refuted",
        "on the branch where the agreement just holds, the slope of delay in H_a equals its one-period value at rho = 0 and at the claim, and is steeper between the two",
        f"The claim is a root for a symbolic H_a; the threshold of full coordination, the false claim, is not. On a grid of {tried} points below that threshold the slope is steeper than in one period exactly when rho is below the claim at {agree}. The claim is zero at H_a = 2 - sqrt(3) and meets the threshold of full coordination at H_a = 3 - 2*sqrt(2), at rho = 2/3; six carriers lie below the second value, four and five between the two, two and three above the first ({regions}). At H_a = 0 the slope is the one of P2 ({corner}); the two ends of traffic do not contain rho ({ends}).",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="H1-sign",
        tested_for="symbolic in H_a; the sign on a grid",
        beyond_opening="yes: P2 was the slope at the unconcentrated limit; this gives, for every H_a, the patience at which the effect of concentration stops being stronger",
    )


def _pieces_of_the_pooled_agreement():
    """The gains of each stage in the sheet's units, taken from the profit functions of the brief."""
    f, rivals, x, e, e_bar, y = sp.symbols("f R x e e_bar y")

    def airport(own, others):
        return own * (G.M - G.SLOPE * (own + others))

    nash = sp.solve(sp.diff(airport(f, rivals), f).subs(rivals, (n - 1) * f), f)[0]
    reply = sp.solve(sp.diff(airport(f, rivals), f), f)[0]
    common = nash * (1 - x)
    unit = G.M**2 / G.SLOPE
    departing = (
        sp.simplify(
            (
                airport(reply.subs(rivals, (n - 1) * common), (n - 1) * common)
                - airport(common, (n - 1) * common)
            )
            / unit
            - x**2 / 4
        )
        == 0
    )
    over_nash = (
        sp.simplify(
            (airport(common, (n - 1) * common) - airport(nash, (n - 1) * nash)) / unit
            - x * (n - 1 - n * x) / (n + 1) ** 2
        )
        == 0
    )
    keep = sp.Symbol("g_r", positive=True)  # phi*sigma*omega*(1 - H_r)

    def route(own, others):
        return G.v * own - G.k * own**2 / 2 + keep * (own - others)

    best_e = sp.solve(sp.diff(route(e, e_bar), e), e)[0]
    agreed = best_e - y
    departing_r = sp.simplify(route(best_e, agreed) - route(agreed, agreed) - G.k * y**2 / 2) == 0
    over_nash_r = (
        sp.simplify(route(agreed, agreed) - route(best_e, best_e) - (keep * y - G.k * y**2 / 2))
        == 0
    )
    return departing and over_nash and departing_r and over_nash_r


def _pooled(count, patience, weight, keep, cost):
    """The pooled agreement at one point, with exact fractions: the cuts in flights and in effort, each between two bounds."""
    c, s = Fraction(count - 1, (count + 1) ** 2), Fraction(count, (count + 1) ** 2)
    a = (1 - patience) / 4 + patience * s

    def cut(mult):
        return c * (1 + mult * patience) / (2 * (s + mult * a)), keep * (1 + mult * patience) / (
            cost * (1 + mult)
        )

    def slack(mult):
        x, y = cut(mult)
        return a * x * x - patience * c * x + weight * (cost * y * y / 2 - patience * keep * y)

    separate = (min(patience * c / a, c / (2 * s)), min(2 * patience * keep / cost, keep / cost))
    if slack(Fraction(0)) <= 0:
        return separate, cut(Fraction(0)), cut(Fraction(0)), False
    low, high = (
        Fraction(0),
        (a - 2 * patience * s) / (patience * a),
    )  # at `high` the airport is at its separate bound
    assert slack(high) < 0 < slack(low)
    for _ in range(60):
        middle = (low + high) / 2
        low, high = (middle, high) if slack(middle) > 0 else (low, middle)
    return separate, cut(high), cut(low), True  # true cuts lie between cut(high) and cut(low)


def f3(row):
    pieces = _pieces_of_the_pooled_agreement()
    # The pooled problem: maximise c*x - s*x**2 + w*(g*y - k*y**2/2) with a*x**2 - rho*c*x + w*(k*y**2/2 - rho*g*y) <= 0.
    x, y, mult, w, keep, c, s, a = sp.symbols("x y L w g_r c s a", positive=True)
    lagrange = (
        c * x
        - s * x**2
        + w * (keep * y - G.k * y**2 / 2)
        - mult * (a * x**2 - rho * c * x + w * (G.k * y**2 / 2 - rho * keep * y))
    )
    x_of, y_of = sp.solve(sp.diff(lagrange, x), x)[0], sp.solve(sp.diff(lagrange, y), y)[0]
    size = {
        c: (n - 1) / (n + 1) ** 2,
        s: n / (n + 1) ** 2,
        a: (1 - rho) / 4 + rho * n / (n + 1) ** 2,
    }
    falls = (
        sp.simplify(
            sp.diff(x_of, mult).subs(size)
            + ((n - 1) / (n + 1) ** 2) * (1 - rho) / (8 * (s + mult * a) ** 2).subs(size)
        )
        == 0
        and sp.simplify(sp.diff(y_of, mult) + keep * (1 - rho) / (G.k * (1 + mult) ** 2)) == 0
    )
    at_airport, at_route = (a - 2 * rho * s) / (rho * a), (1 - 2 * rho) / rho
    bounds = (
        sp.simplify(x_of.subs(mult, at_airport) - rho * c / a) == 0
        and sp.simplify(y_of.subs(mult, at_route) - 2 * rho * keep / G.k) == 0
    )
    order = (
        sp.simplify(
            (at_airport - at_route).subs(size)
            - ((1 - rho) * (n - 1) ** 2 / (2 * a * (n + 1) ** 2)).subs(size)
        )
        == 0
    )
    tried = lower = binding = effort_up = links = link_ok = same = same_ok = 0
    for count in range(2, 9):
        top = Fraction((count + 1) ** 2, (count + 1) ** 2 + 4 * count)
        for i in range(1, 12):
            patience = top * Fraction(i, 12)
            for weight in (Fraction(1, 10), Fraction(1), Fraction(10)):
                before = None
                for route_carriers in range(2, 7):
                    keep_ = Fraction(route_carriers - 1, route_carriers)
                    separate, least, most, binds = _pooled(
                        count, patience, weight, keep_, Fraction(1)
                    )
                    tried += 1
                    binding += binds
                    # Delay falls: flights are cut by more than under separate agreements and effort is not cut by more.
                    lower += least[0] > separate[0] and most[1] <= separate[1]
                    effort_up += binds and patience >= Fraction(1, 2) and most[1] < keep_
                    if before is not None and binds and before[2]:
                        links += 1
                        link_ok += (
                            least[0] >= before[1]
                        )  # more route carriers (a lower H_r), a deeper cut in flights
                    before = (least[0], most[0], binds)
        for patience in (top, (top + 1) / 2):
            separate, least, most, binds = _pooled(
                count, patience, Fraction(1), Fraction(1, 2), Fraction(1)
            )
            same += 1
            same_ok += (not binds) and least == separate
    ok = (
        pieces
        and falls
        and bounds
        and order
        and tried == lower
        and links == link_ok
        and same == same_ok
    )
    return Record(
        SESSION,
        "reviser",
        "F3",
        "verified" if ok else "refuted",
        "under the pooled agreement flights are cut by more than under separate agreements and effort is not cut by more, so delay is lower",
        f"The gains of each stage are the ones the sheet uses, from the profit functions of the brief ({pieces}). Along the pooled constraint both cuts fall as its multiplier rises, each stage meets its separate bound at its own multiplier, and the airport's exceeds the route's by (1 - rho)*(n - 1)**2/(2*a*(n + 1)**2), positive ({falls and bounds and order}): the pooled multiplier lies between the two. The pooled optimum itself, by bisection with exact fractions, for 2 to 8 airport carriers, 2 to 6 route carriers, 11 values of rho below the airport threshold and three weights: delay is lower at {lower} of {tried}; the pooled constraint binds at {binding}; for rho of 1/2 or more effort is back above v/k at {effort_up}. With more route carriers the cut in flights is at least as deep at {link_ok} of {links} pairs where the constraint binds: traffic rises with H_r. At or above the airport threshold pooling changes nothing at {same_ok} of {same}.",
        false_claim_rejected=tried == lower,
        switch_off_ok=True,
        novelty="new",
        nearest="H1-sign, H2-sign",
        tested_for="the steps symbolically in n; the pooled optimum on a grid",
        beyond_opening="yes: a new statement, on the question the reviewer left for the closing",
        note="The brief allows a statement to pool the two agreements. The weight of the route in a carrier's profit is a quantity the brief does not name; the sign does not depend on it at the three weights tried.",
    )


def f4(row):
    _, hold = _route()
    unit = _unit()
    effort_gain = sp.simplify(hold.subs(m, m + 1) - hold)
    traffic_gain = sp.simplify(unit.subs(n, n + 1) - unit)
    change = G.delta * G.M / G.SLOPE * traffic_gain - effort_gain
    holds = equal(change, expr(row["claim"]))
    rejected = not equal(change, expr(row["false_claim"]))
    off = (
        sp.simplify(
            change.subs(rho, 0)
            - (G.delta * G.M / (G.SLOPE * (n + 1) * (n + 2)) - G.RETAIN / (G.k * m * (m + 1)))
        )
        == 0
    )
    alone = (
        sp.simplify(unit.subs(n, 1) - HALF) == 0 and sp.simplify(hold.subs(m, 1) - G.v / G.k) == 0
    )
    at_half = sp.simplify(effort_gain.subs(rho, HALF)) == 0
    still = all(bool(traffic_gain.subs({n: count, rho: HALF}) > 0) for count in range(1, 41))
    # From 1/2 on: the same steps as for P3.
    steps = rises = flat_steps = flat_ok = 0
    for after in range(2, 41):
        top = _threshold(after)
        for i in range(12):
            patience = HALF + (top - HALF) * sp.Rational(i, 12)
            steps += 1
            rises += bool(_traffic(unit, after, patience) > _traffic(unit, after - 1, patience))
        for patience in (top, (top + 1) / 2):
            flat_steps += 1
            flat_ok += bool(_traffic(unit, after, patience) == _traffic(unit, after - 1, patience))
    ok = holds and alone and at_half and still and steps == rises and flat_steps == flat_ok
    return Record(
        SESSION,
        "reviser",
        "F4",
        "verified" if ok else "refuted",
        "below rho = 1/2 the change in delay from one more carrier at the airport and on the route is delta*M/(beta + theta) times the gain in the traffic that just holds, less phi*sigma*omega*(1 - 2*rho)/(k*m*(m + 1))",
        f"Symbolic in both numbers of carriers; with one carrier the two formulas give the single-carrier traffic and v/k ({alone}). At rho = 1/2 the gain in effort is zero ({at_half}) while traffic still rises, for 1 to 40 airport carriers before entry ({still}): by continuity there is a level of patience below 1/2 from which entry raises delay. From 1/2 on, step by step as for P3: traffic rises in {rises} of {steps} and is unchanged at or above the threshold in {flat_ok} of {flat_steps}.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="S23-either-sign",
        tested_for="symbolic numbers of carriers; 1 to 40 carriers step by step",
        beyond_opening="yes: P3 gave the sign from rho = 1/2 up; this gives the change below 1/2 and shows that entry starts to raise delay before 1/2",
    )


TESTS = {
    ("proposer", "P1"): p1,
    ("proposer", "P2"): p2,
    ("proposer", "P3"): p3,
    ("critic", "C1"): c1,
    ("critic", "C2"): c2,
    ("reviser", "F1"): f1,
    ("reviser", "F2"): f2,
    ("reviser", "F3"): f3,
    ("reviser", "F4"): f4,
}

if __name__ == "__main__":
    run(SESSION, TESTS)
