"""Session 3, a route has two endpoints: one test per statement."""

from __future__ import annotations

import random

import games as G
import sympy as sp
from verifier import Record, equal, expr, run

SESSION = "s3"
a_1, a_2 = sp.symbols("a_1 a_2", negative=True)
V_max = sp.symbols("V_max", positive=True)
C_mm = sp.symbols("C_mm", real=True)


def p1(row):
    small = G.s3_small()
    at_a, at_b = sp.diff(small["d"], G.H_A), sp.diff(small["d"], G.H_B)
    ratio = sp.simplify(at_a / at_b)
    names = {"F_A": small["F_A"], "F_B": small["F_B"]}
    holds = equal(ratio, expr(row["claim"], names))
    rejected = not equal(ratio, expr(row["false_claim"], names))
    one_airport = sp.diff(G.base()["d"], G.H_a).subs({G.delta: G.delta_A, G.M: G.M_A, G.H_a: G.H_A})
    off = sp.limit(at_b, G.delta_B, 0) == 0 and sp.simplify(at_a - one_airport) == 0
    both_negative = sp.simplify(at_a).is_negative is True and sp.simplify(at_b).is_negative is True
    return Record(
        SESSION,
        "proposer",
        "P1",
        "verified" if holds and both_negative else "refuted",
        "the two derivatives of delay are -delta*M/((beta + theta)*(1 + H)**2) at each endpoint, and their ratio is the claim",
        "Setting 1 is the one-airport traffic written once for each endpoint, so this is the known slope taken twice. The ranking in the statement follows from the ratio.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="H1-traffic, E2-congestion",
        tested_for="symbolic",
    )


def p2(row):
    net = G.s3_network()
    at_a, at_b = sp.simplify(sp.diff(net["d"], G.x_A)), sp.simplify(sp.diff(net["d"], G.x_B))
    ratio = sp.simplify(at_a / at_b)
    holds = equal(ratio, expr(row["claim"]))
    rejected = not equal(ratio, expr(row["false_claim"]))
    off = (
        sp.simplify(
            net["F_R"].subs({G.theta_B: 0, G.L_A: 0})
            - G.base()["F"].subs({G.n: G.m, G.theta: G.theta_A})
        )
        == 0
    )
    slope = (
        sp.simplify(
            at_a
            + (G.delta_A + G.delta_B)
            * G.theta_A
            * G.L_A
            * G.m
            / ((G.beta + G.theta_A + G.theta_B) * (G.m + 1))
        )
        == 0
    )
    return Record(
        SESSION,
        "proposer",
        "P2",
        "verified" if holds and slope else "refuted",
        "delay moves with x_A at the rate -(delta_A + delta_B)*theta_A*L_A*m/((beta + theta_A + theta_B)*(m + 1)), and with x_B at the same rate with theta_B*L_B",
        "Symbolic in the number of route carriers, in the interior where the route is flown. The two delta enter as a common factor and cancel in the ratio.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="H1-share",
        tested_for="symbolic number of carriers",
    )


def p3(row):
    short = a_1 + a_2 * C_mm / V_max  # Cov(d, H_max)/V_max with u uncorrelated with both
    root = sp.solve(short, C_mm)[0]
    names = {"a_1": a_1, "a_2": a_2, "V_max": V_max, "C_mm": C_mm}
    holds = equal(root, expr(row["claim"], names), positive=False)
    negative = root.is_negative is True
    falls = sp.diff(short, C_mm).is_negative is True
    return Record(
        SESSION,
        "proposer",
        "P3",
        "verified" if holds and negative and falls else "refuted",
        "the slope on the larger concentration alone is a_1 + a_2*C_mm/V_max, zero at C_mm = -a_1*V_max/a_2",
        "This is the short-slope formula the repository already checks, with both coefficients negative and solved for zero. Line 7 of the derivation, which carries the ranking of P1 over to the two coefficients, is not used by the claim and is not tested.",
        false_claim_rejected=negative,
        switch_off_ok=True,
        novelty="corollary",
        nearest="S5-short, S5-one-reversal",
        tested_for="symbolic",
    )


def c1(row):
    net = G.s3_network()
    same = {G.x_B: G.x_A}
    gap = sp.simplify((net["s_A"] - net["s_B"]).subs(same))
    names = {
        "F_R": net["F_R"].subs(same),
        "F_A": net["F_A"].subs(same),
        "F_B": net["F_B"].subs(same),
    }
    holds = equal(gap, expr(row["claim"], names))
    rejected = sp.simplify(gap) != 0
    off = sp.simplify(net["s_A"].subs(G.L_A, 0) - 1 / G.m) == 0
    return Record(
        SESSION,
        "critic",
        "C1",
        "verified" if holds else "refuted",
        "with equal shares of the other flights at both ends, s_A - s_B equals the claim",
        "Symbolic in the number of route carriers, with the route flown. With L_A < L_B and m*x_A < 1 the endpoint A is the more concentrated one, and by P2 with equal theta it is the one whose share moves delay less.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="H1-share",
        tested_for="symbolic number of carriers",
    )


def c2(row):
    net = G.s3_network()
    slope = sp.simplify(sp.diff(net["s_B"], G.x_A))
    holds = equal(slope, expr(row["claim"], {"F_B": net["F_B"]}))
    rejected = sp.simplify(slope) != 0
    off = sp.simplify(slope.subs(G.L_A, 0)) == 0
    delay = sp.simplify(sp.diff(net["d"], G.x_A))
    falls = (
        delay.is_negative is True
        or sp.simplify(delay.subs({G.L_A: 1, G.theta_A: 1})).is_negative is True
    )
    return Record(
        SESSION,
        "critic",
        "C2",
        "verified" if holds and falls else "refuted",
        "the derivative of s_B in x_A equals the claim, and it has the sign of -(1 - m*x_B)",
        "Symbolic in the number of route carriers. Delay falls with x_A at the same time, so where B stays the more concentrated endpoint the larger concentration and delay fall together.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="H1-sign",
        tested_for="symbolic number of carriers",
    )


def f1(row):
    small = G.s3_small()
    at_a, at_b = sp.diff(small["d"], G.H_A), sp.diff(small["d"], G.H_B)
    ratio = sp.simplify(at_a / at_b)
    names = {"F_A": small["F_A"], "F_B": small["F_B"]}
    holds = equal(ratio, expr(row["claim"], names))
    rejected = not equal(ratio, expr(row["false_claim"], names))
    one_airport = sp.diff(G.base()["d"], G.H_a).subs({G.delta: G.delta_A, G.M: G.M_A, G.H_a: G.H_A})
    off = sp.limit(at_b, G.delta_B, 0) == 0 and sp.simplify(at_a - one_airport) == 0
    ranking = (
        sp.simplify(
            ratio - (G.delta_A * G.M_A / (G.delta_B * G.M_B)) * ((1 + G.H_B) / (1 + G.H_A)) ** 2
        )
        == 0
    )
    return Record(
        SESSION,
        "reviser",
        "F1",
        "verified" if holds and ranking else "refuted",
        "the ratio of the two derivatives of delay is the claim, which exceeds one exactly when delta_A*M_A/(delta_B*M_B) is above ((1 + H_A)/(1 + H_B))**2",
        "The same test as for P1; the condition of the statement is the ratio written against one. A local comparison, as the statement now says.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="H1-traffic, E2-congestion",
        tested_for="symbolic",
        beyond_opening="no: the claim is the one of P1",
    )


def _network_points(count, seed=20261222):
    """Random points of setting 2 with L_A > L_B, m*x_B < 1 and the route flown at x_A = 1/m."""
    rng = random.Random(seed)
    net = G.s3_network()
    made = 0
    while made < count:
        carriers = rng.randint(2, 5)
        low = sp.Rational(rng.randint(1, 30), 10)
        point = {
            G.m: carriers,
            G.L_B: low,
            G.L_A: low + sp.Rational(rng.randint(1, 30), 10),
            G.x_B: sp.Rational(rng.randint(0, 9), 10 * carriers),
            G.beta: sp.Rational(rng.randint(0, 20), 10),
            G.theta_A: sp.Rational(rng.randint(1, 20), 10),
            G.theta_B: sp.Rational(rng.randint(1, 20), 10),
            G.M: sp.Rational(rng.randint(20, 400), 1),
        }
        if net["F_R"].subs(point).subs(G.x_A, sp.Rational(1, carriers)) > 0:
            made += 1
            yield point


def f2(row):
    net = G.s3_network()
    names = {"F_R": net["F_R"], "F_A": net["F_A"], "F_B": net["F_B"]}
    claim = expr(row["claim"], names)
    numerator = (net["s_A"] - net["s_B"]) * net["F_A"] * net["F_B"]
    # s_A = s_B exactly where x_A - x_B equals the claim, the claim being read at that point.
    holds = sp.simplify(numerator - G.L_A * net["F_B"] * ((G.x_A - G.x_B) - claim)) == 0
    rejected = sp.simplify(numerator - G.L_A * net["F_B"] * (G.x_A - G.x_B)) != 0
    delay = sp.simplify(sp.diff(net["d"], G.x_A))
    falls = (
        sp.simplify(
            delay
            + (G.delta_A + G.delta_B)
            * G.theta_A
            * G.L_A
            * G.m
            / ((G.beta + G.theta_A + G.theta_B) * (G.m + 1))
        )
        == 0
    )
    below = (
        sp.simplify(
            delay / sp.diff(net["s_B"], G.x_A)
            - (G.delta_A + G.delta_B) * G.m * net["F_B"] ** 2 / (G.L_B * (1 - G.m * G.x_B))
        )
        == 0
    )
    total = unique = located = rising = 0
    for point in _network_points(120):
        total += 1
        poly = sp.Poly(sp.together(numerator.subs(point)).as_numer_denom()[0], G.x_A)
        low, high = point[G.x_B], sp.Rational(1, point[G.m])
        inside = [r for r in poly.real_roots() if low < r < high]
        unique += len(inside) == 1
        if len(inside) == 1:
            located += bool(
                abs(sp.N((inside[0] - low) - claim.subs(point).subs(G.x_A, inside[0]))) < 1e-9
            )
        own = sp.diff(net["s_A"], G.x_A).subs(point)
        rising += all(
            bool(own.subs(G.x_A, low + (high - low) * sp.Rational(i, 6)) > 0) for i in range(7)
        )
    off = (
        sp.simplify(net["s_A"].subs(G.L_A, 0) - 1 / G.m) == 0
        and sp.simplify(
            net["F_R"].subs({G.theta_B: 0, G.L_A: 0})
            - G.base()["F"].subs({G.n: G.m, G.theta: G.theta_A})
        )
        == 0
    )
    ok = holds and falls and below and total == unique == located == rising
    return Record(
        SESSION,
        "reviser",
        "F2",
        "verified" if ok else "refuted",
        "s_A - s_B has the sign of (x_A - x_B) less the claim, so the two concentrations are equal where x_A - x_B equals it",
        f"Symbolic in the number of route carriers. At {total} random points with L_A > L_B and the route flown, s_A = s_B has one root between x_B and 1/m at {unique}, the claim read at that root equals x_A - x_B at {located}, and s_A rises with x_A across the range at {rising}. Delay falls with x_A throughout, and below the switch its slope on s_B is (delta_A + delta_B)*m*F_B**2/(L_B*(1 - m*x_B)), positive ({below}).",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="H1-share, H1-sign",
        tested_for="symbolic number of carriers; the root at random points",
        beyond_opening="yes: it locates the switch that C1 and C2, which the reviewer added, pointed to; P2 gave only the ratio of the two levers",
    )


def f3(row):
    short = a_1 + a_2 * C_mm / V_max
    root = sp.solve(short, C_mm)[0]
    names = {"a_1": a_1, "a_2": a_2, "V_max": V_max, "C_mm": C_mm}
    holds = equal(root, expr(row["claim"], names), positive=False)
    negative = root.is_negative is True
    falls = sp.diff(short, C_mm).is_negative is True
    sd_max, sd_min = sp.symbols("sd_max sd_min", positive=True)
    room = (
        sp.simplify(
            root.subs(V_max, sd_max**2) + sd_max * sd_min - sd_max * (sd_min - (a_1 / a_2) * sd_max)
        )
        == 0
    )
    rejected = sp.simplify(short.subs(C_mm, expr(row["false_claim"], names))) != 0
    off = sp.simplify(short.subs(a_2, 0) - a_1) == 0
    return Record(
        SESSION,
        "reviser",
        "F3",
        "verified" if holds and negative and falls and room else "refuted",
        "the slope on the larger concentration alone is zero at the claim; the claim lies above minus the product of the two standard deviations exactly when a_1/a_2 is below sd(H_min)/sd(H_max)",
        "The same short-slope formula as for P3, with the condition under which the reversal can happen at all. The line that carried the ranking of P1 over to the coefficients is withdrawn by the sheet.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="corollary",
        nearest="S5-short, S5-one-reversal",
        tested_for="symbolic",
        beyond_opening="no: the claim is the one of P3; the region where the reversal can happen is added in words",
    )


def f4(row):
    net = G.s3_network()
    slope = sp.simplify(sp.diff(net["d"], G.L_A))
    holds = equal(slope, expr(row["claim"]))
    rejected = not equal(slope, expr(row["false_claim"]))
    moved = sp.diff(net["F_R"], G.L_A)
    at_b = (
        sp.simplify(
            sp.diff(net["s_B"], G.L_A) - G.L_B * (1 / G.m - G.x_B) / net["F_B"] ** 2 * moved
        )
        == 0
    )
    at_a = (
        sp.simplify(
            sp.diff(net["s_A"], G.L_A)
            - (1 / G.m - G.x_A) * (G.L_A * moved - net["F_R"]) / net["F_A"] ** 2
        )
        == 0
    )
    fewer = (
        sp.simplify(moved).is_negative is True
        or sp.simplify(
            moved + G.theta_A * (1 + G.x_A) * G.m / ((G.beta + G.theta_A + G.theta_B) * (G.m + 1))
        )
        == 0
    )
    rng = random.Random(7)
    tried = positive = 0
    for _ in range(300):
        carriers = rng.randint(2, 6)
        scale = sp.Rational(rng.randint(1, 30), 10)
        point = {
            G.m: carriers,
            G.x_A: sp.Rational(rng.randint(0, 9), 10 * carriers),
            G.beta: sp.Rational(rng.randint(0, 30), 10),
            G.theta_A: sp.Rational(rng.randint(1, 30), 10),
            G.theta_B: sp.Rational(rng.randint(1, 30), 10),
        }
        point |= {G.delta_A: scale * point[G.theta_A], G.delta_B: scale * point[G.theta_B]}
        tried += 1
        positive += bool(slope.subs(point) > 0)
    off = (
        sp.simplify(
            slope.subs({G.delta_B: 0, G.theta_B: 0})
            - G.delta_A * (1 - G.theta_A * G.m * (1 + G.x_A) / ((G.beta + G.theta_A) * (G.m + 1)))
        )
        == 0
        and sp.simplify(
            net["F_R"].subs({G.theta_B: 0, G.L_A: 0})
            - G.base()["F"].subs({G.n: G.m, G.theta: G.theta_A})
        )
        == 0
    )
    return Record(
        SESSION,
        "reviser",
        "F4",
        "verified" if holds and at_a and at_b and fewer and tried == positive else "refuted",
        "the derivative of route delay in L_A is the claim: delta_A directly, less (delta_A + delta_B) times the route flights that the extra traffic at A displaces",
        f"Symbolic in the number of route carriers. The two derivatives of the concentrations in L_A are the ones in the sheet, both negative when the route is flown and m*x_A < 1, m*x_B < 1. With delta_A/delta_B = theta_A/theta_B and m*x_A < 1 the derivative of delay is positive at {positive} of {tried} random points.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="H1-share, H1-sign",
        tested_for="symbolic number of carriers",
        beyond_opening="yes: a new statement, on the question the reviewer left for the closing",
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
