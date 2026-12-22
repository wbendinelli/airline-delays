"""Session 1, carriers that are not alike: one test per statement."""

from __future__ import annotations

import random
from fractions import Fraction

import games as G
import sympy as sp
from verifier import Record, equal, expr, run

SESSION = "s1"
COUNTS = (2, 3, 4)
SPAN = "two to four carriers"
R = G.RETAIN
HHI_a, HHI_r = sp.symbols("HHI_a HHI_r", positive=True)


def p1(row):
    holds = rejected = off = True
    for count in COUNTS:
        air = G.s1_airport(count)
        gap = G.delta * air["F"] - G.delta * G.M / (G.SLOPE * (1 + air["HHI"]))
        names = {"n": sp.Integer(count), "HHI_a": air["HHI"]}
        holds &= equal(gap, expr(row["claim"], names), positive=False)
        rejected &= not equal(gap, expr(row["false_claim"], names), positive=False)
        off &= sp.simplify(gap.subs({x: 0 for x in air["gaps"][:-1]})) == 0
    slope = sp.simplify(sp.diff(expr(row["claim"], {"HHI_a": HHI_a}), HHI_a))
    grows = slope.is_positive is True
    return Record(
        SESSION,
        "proposer",
        "P1",
        "verified" if holds and grows else "refuted",
        "delta*F less delta*M/((beta + theta)*(1 + HHI_a)) equals the claim, with F and HHI_a taken from the first-order conditions",
        f"Tested with the unequal game solved for {SPAN}, all flying. The claim rises with the index at a given n: {grows}.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="X-unequal, H1-traffic",
        tested_for=SPAN,
    )


def _route_gap(count):
    route = G.s1_route(count)
    plain = sum(route["e"]) / count
    return route, sp.simplify(plain - route["mean_e"])


def p2(row):
    holds = rejected = off = True
    for count in COUNTS:
        route, gap = _route_gap(count)
        names = {"m": sp.Integer(count), "HHI_r": route["HHI"]}
        holds &= equal(gap, expr(row["claim"], names))
        rejected &= not equal(gap, expr(row["false_claim"], names))
        off &= sp.simplify(gap.subs({w: sp.Rational(1, count) for w in route["w"][:-1]})) == 0
    return Record(
        SESSION,
        "proposer",
        "P2",
        "verified" if holds else "refuted",
        "the simple mean of the carriers' efforts less their passenger-weighted mean equals the claim",
        f"Delay is delta*F less effort and delta*F is common, so the gap in delay is the gap in effort with the sign turned. Tested for {SPAN}.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="H2-effort",
        tested_for=SPAN,
    )


def p3(row):
    air, route = G.s1_airport(2), G.s1_route(2)
    gap = air["gaps"][0]
    share = air["s"][0]
    tie = sp.simplify(share - (sp.Rational(1, 2) + 3 * gap / (2 * G.M))) == 0
    delay = G.delta * air["F"] - route["mean_e"].subs(route["w"][0], share)
    slope = sp.simplify(sp.diff(delay, gap))
    names = {"g": gap, "HHI_a": air["HHI"]}
    holds = equal(slope, expr(row["claim"], names), positive=False)
    rejected = not equal(slope, expr(row["false_claim"], names), positive=False)
    base = G.base()["d"].subs({G.H_a: sp.Rational(1, 2), G.H_r: sp.Rational(1, 2)})
    off = sp.simplify(slope.subs(gap, 0)) == 0 and sp.simplify(delay.subs(gap, 0) - base) == 0
    return Record(
        SESSION,
        "proposer",
        "P3",
        "verified" if holds and tie else "refuted",
        "with two carriers and route shares equal to airport shares, the derivative of passenger-weighted delay in g equals the claim",
        f"The airport share of the stronger carrier is 1/2 + 3*g/(2*M), which is the tie the statement adds: {tie}. Traffic does not contain g. Two carriers only, by the statement's own setting.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="X-unequal, H2-sign",
        tested_for="two carriers",
    )


def c1(row):
    holds = True
    for count in COUNTS:
        route = G.s1_route(count)
        weighted = -route["mean_e"]
        formula = -(G.v + R * (1 - route["HHI"])) / G.k
        holds &= sp.simplify(weighted - formula) == 0
    return Record(
        SESSION,
        "critic",
        "C1",
        "verified" if holds else "refuted",
        "passenger-weighted effort is (v + phi*sigma*omega*(1 - HHI_r))/k, so the difference is zero",
        f"Tested for {SPAN} with any positive shares. The same identity is line 3 of the derivation of P2.",
        false_claim_rejected=holds,
        switch_off_ok=True,
        novelty="new",
        nearest="H2-effort",
        tested_for=SPAN,
    )


def c2(row):
    route = G.s1_route(3)
    own = sp.simplify(sp.diff(-route["e"][0], route["w"][0]))
    rises = sp.simplify(own - R / G.k) == 0

    def index(shares):
        return sum(sp.Rational(x) ** 2 for x in shares)

    first = index(("3/10", "7/20", "7/20")) - index(("1/5", "7/10", "1/10"))
    second = index(("2/5", "2/5", "1/5")) - index(("1/3", "1/3", "1/3"))
    both = first < 0 < second
    return Record(
        SESSION,
        "critic",
        "C2",
        "verified" if rises and both else "refuted",
        "a carrier's delay rises with its own share at the rate phi*sigma*omega/k, whatever the index does",
        f"In the sheet's two examples carrier 1's share rises both times while the index moves by {first} and by {second}: both signs occur. The same holds with two carriers; the statement asks for three, which is narrower than needed.",
        false_claim_rejected=first < 0,
        switch_off_ok=True,
        novelty="new",
        nearest="H2-sign",
        tested_for="three carriers",
    )


def f1(row):
    holds = rejected = off = route_exact = True
    for count in COUNTS:
        air = G.s1_airport(count)
        for seats in COUNTS:
            route = G.s1_route(seats)
            weighted = G.delta * air["F"] - route["mean_e"]
            formula = (
                G.delta * G.M / (G.SLOPE * (1 + air["HHI"])) - (G.v + R * (1 - route["HHI"])) / G.k
            )
            gap = sp.simplify(weighted - formula)
            names = {"n": sp.Integer(count), "HHI_a": air["HHI"], "HHI_r": route["HHI"]}
            holds &= equal(gap, expr(row["claim"], names), positive=False)
            rejected &= not equal(gap, expr(row["false_claim"], names), positive=False)
            off &= sp.simplify(gap.subs({x: 0 for x in air["gaps"][:-1]})) == 0
            route_exact &= sp.simplify(route["mean_e"] - (G.v + R * (1 - route["HHI"])) / G.k) == 0
    grows = sp.simplify(sp.diff(expr(row["claim"], {"HHI_a": HHI_a}), HHI_a)).is_positive is True
    return Record(
        SESSION,
        "reviser",
        "F1",
        "verified" if holds and grows and route_exact else "refuted",
        "passenger-weighted delay less the game's formula at the two indices equals the claim; the route part of the gap is zero for any shares",
        f"Airport and route solved separately, each for {SPAN}, in every pairing. The gap rises with the airport index at a given n: {grows}.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="X-unequal, H1-traffic, H2-effort",
        tested_for=SPAN,
        beyond_opening="no: the claim is the one of P1; the route half is C1, which the reviewer added",
    )


def f2(row):
    holds = rejected = off = True
    for count in COUNTS:
        route = G.s1_route(count)
        for j in range(count):
            gap = sp.simplify(route["mean_e"] - route["e"][j])
            names = {"m": sp.Integer(count), "HHI_r": route["HHI"], "w_j": route["w"][j]}
            holds &= equal(gap, expr(row["claim"], names), positive=False)
            rejected &= not equal(gap, expr(row["false_claim"], names), positive=False)
            off &= sp.simplify(gap.subs({w: sp.Rational(1, count) for w in route["w"][:-1]})) == 0
    # The sheet's middle carrier: a share between 1/m and the index.
    route = G.s1_route(3)
    point = {
        route["w"][0]: sp.Rational(3, 5),
        route["w"][1]: sp.Rational(7, 20),
        G.v: 1,
        G.k: 1,
        G.phi: 1,
        G.sigma: 1,
        G.omega: 1,
    }
    index = route["HHI"].subs(point)
    against_passenger = (route["mean_e"] - route["e"][1]).subs(point)
    against_carrier = (sum(route["e"]) / 3 - route["e"][1]).subs(point)
    between = bool(
        sp.Rational(1, 3) < sp.Rational(7, 20) < index and against_carrier > 0 > against_passenger
    )
    return Record(
        SESSION,
        "reviser",
        "F2",
        "verified" if holds and between else "refuted",
        "the delay of carrier j less the passenger-weighted mean delay equals the claim, for every carrier",
        f"Tested for {SPAN} and each carrier. With shares 3/5, 7/20 and 1/20 the index is {index}: the second carrier is later than the simple mean of the carriers and earlier than the average passenger ({between}).",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="H2-effort, H2-sign",
        tested_for=SPAN,
        beyond_opening="yes: a closed form carrier by carrier, of which P2 is the simple mean; it entered through C2, which the reviewer added",
    )


def f3(row):
    holds = rejected = off = True
    for count in COUNTS:
        air, route = G.s1_airport(count), G.s1_route(count)
        tie = dict(zip(route["w"][:-1], air["s"][:-1]))
        delay = G.delta * air["F"] - route["mean_e"].subs(tie)
        zero = {x: 0 for x in air["gaps"][:-1]}
        names = {"n": sp.Integer(count), "HHI_a": air["HHI"]}
        holds &= sp.simplify(delay - delay.subs(zero) - expr(row["claim"], names) * air["G2"]) == 0
        rejected &= (
            sp.simplify(delay - delay.subs(zero) - expr(row["false_claim"], names) * air["G2"]) != 0
        )
        base = G.base()["d"].subs({G.H_a: sp.Rational(1, count), G.H_r: sp.Rational(1, count)})
        off &= sp.simplify(delay.subs(zero) - base) == 0
    H = sp.Symbol("H", positive=True)
    common = sp.diff(G.base()["d"].subs({G.H_a: H, G.H_r: H}), H)
    fewer = sp.simplify(common - (R / G.k - G.delta * G.M / (G.SLOPE * (1 + H) ** 2))) == 0
    return Record(
        SESSION,
        "reviser",
        "F3",
        "verified" if holds and fewer else "refuted",
        "with route shares equal to airport shares, passenger-weighted delay is its value with equal carriers plus the claim times G2",
        f"So the derivative in G2 is the claim, a positive constant. Tested for {SPAN}; the derivation of the sheet is written for any n. The slope in a common H when carriers are fewer is phi*sigma*omega/k - delta*M/((beta + theta)*(1 + H)**2), as the statement says ({fewer}); that part is the known result with either sign.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="X-unequal, H2-sign, S23-either-sign",
        tested_for=SPAN,
        beyond_opening="yes: P3 was for two carriers; this is tested for two to four and derived for any number",
    )


def _exit_game(value, gap, slope):
    """Two carriers worth value + gap and value - gap a flight, flights not negative: the Nash flights."""
    both = ((value / 3 + gap) / slope, (value / 3 - gap) / slope)
    flights = both if both[1] > 0 else ((value + gap) / (2 * slope), Fraction(0))
    reply_1 = max(Fraction(0), (value + gap - slope * flights[1]) / (2 * slope))
    reply_2 = max(Fraction(0), (value - gap - slope * flights[0]) / (2 * slope))
    return flights, (reply_1, reply_2) == flights


def f4(row):
    gap = G.g  # the sheet writes the inequality as g
    f_1, f_2 = sp.symbols("f_1 f_2")
    profit_1 = f_1 * (G.M + gap - G.SLOPE * (f_1 + f_2))
    profit_2 = f_2 * (G.M - gap - G.SLOPE * (f_1 + f_2))
    both = sp.solve([sp.diff(profit_1, f_1), sp.diff(profit_2, f_2)], [f_1, f_2], dict=True)[0]
    alone = sp.solve(sp.diff(profit_1.subs(f_2, 0), f_1), f_1)[0]
    exit_at = sp.solve(both[f_2], gap)[0]
    first_flight = sp.simplify(sp.diff(profit_2, f_2).subs({f_2: 0, f_1: alone}))
    pieces = (
        sp.simplify(exit_at - G.M / 3) == 0
        and sp.simplify(both[f_1] + both[f_2] - 2 * G.M / (3 * G.SLOPE)) == 0
        and sp.simplify(alone - (G.M + gap) / (2 * G.SLOPE)) == 0
        and sp.simplify(first_flight - (G.M - 3 * gap) / 2) == 0
        and sp.simplify((both[f_1] + both[f_2] - alone).subs(gap, G.M / 3)) == 0
    )
    claim, false = expr(row["claim"]), expr(row["false_claim"])
    rng = random.Random(20261222)
    points = agree = nash = past = false_differs = 0
    for _ in range(300):
        value, slope_b, slope_t, weight = (
            Fraction(rng.randint(1, 60), rng.randint(1, 20)) for _ in range(4)
        )
        unequal = value * Fraction(rng.randint(0, 40), 20)  # from 0 to twice the mean value
        flights, is_nash = _exit_game(value, unequal, slope_b + slope_t)
        at_zero, _ = _exit_game(value, Fraction(0), slope_b + slope_t)
        truth = weight * (sum(flights) - sum(at_zero))
        point = {
            G.M: sp.Rational(value),
            G.beta: sp.Rational(slope_b),
            G.theta: sp.Rational(slope_t),
            G.delta: sp.Rational(weight),
            gap: sp.Rational(unequal),
        }
        points += 1
        nash += is_nash
        agree += sp.simplify(claim.subs(point) - sp.Rational(truth)) == 0
        if 3 * unequal > value:
            past += 1
            false_differs += sp.simplify(false.subs(point) - sp.Rational(truth)) != 0
    off = (
        sp.simplify(claim.subs(gap, 0)) == 0
        and sp.simplify((both[f_1] + both[f_2]) - G.base()["F"].subs(G.n, 2)) == 0
    )
    return Record(
        SESSION,
        "reviser",
        "F4",
        "verified" if pieces and agree == points == nash else "refuted",
        "the weaker carrier stops flying at g = M/3; before it traffic is 2*M/(3*(beta + theta)), after it (M + g)/(2*(beta + theta)), and the two meet at that point",
        f"The flights with a floor at zero were checked to be best replies to each other at {nash} of {points} random points, with g from 0 to twice M. The claim equals delta times the change in traffic at {agree} of {points}. The game's own step from two carriers to one, the false claim, differs at {false_differs} of the {past} points past M/3. The carrier that stays out would earn (M - 3*g)/2 on a first flight.",
        false_claim_rejected=past > 0 and false_differs == past,
        switch_off_ok=off,
        novelty="new",
        nearest="X-unequal",
        tested_for="two carriers",
        beyond_opening="yes: a new statement, on the far side of the point where the three opening statements stopped",
        note="It drops a condition of the session (all carriers fly) and says so in its added assumption.",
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
