"""Session 4, a schedule can be padded: one test per statement."""

from __future__ import annotations

import random
from fractions import Fraction

import games as G
import sympy as sp
from verifier import Record, equal, expr, run

SESSION = "s4"
IN_H = {G.m: 1 / G.H_r}
TRAFFIC = G.M / (G.SLOPE * (1 + G.H_a))
PULL = G.v + G.RETAIN * (1 - G.H_r)  # what one unit less of measured delay is worth to the carrier


def best(pull, cost_e, cost_b, dislike, congestion):
    """Setting 2 for one carrier, by listing the corners: maximise
    pull*e + (pull - dislike)*b - cost_e*e**2/2 - cost_b*b**2/2 with e, b >= 0 and e + b <= congestion."""

    def value(e, b):
        return pull * e + (pull - dislike) * b - cost_e * e * e / 2 - cost_b * b * b / 2

    split_e = (dislike + cost_b * congestion) / (cost_e + cost_b)
    candidates = [
        (pull / cost_e, max((pull - dislike) / cost_b, Fraction(0))),
        (split_e, congestion - split_e),
        (congestion, Fraction(0)),
        (Fraction(0), congestion),
        (min(pull / cost_e, congestion), Fraction(0)),
    ]
    feasible = [(e, b) for e, b in candidates if e >= 0 and b >= 0 and e + b <= congestion]
    return max(feasible, key=lambda pair: value(*pair))


def _points(count=400, seed=20261222):
    rng = random.Random(seed)
    for _ in range(count):
        yield {
            name: Fraction(rng.randint(1, 60), rng.randint(1, 20))
            for name in ("v", "R", "k", "kappa", "D")
        } | {"lam_share": Fraction(rng.randint(0, 19), 20), "H": Fraction(rng.randint(1, 20), 20)}


def _corner_check():
    """The closed forms of the binding region against the corner search, inside and outside the region."""
    inside = agree = outside = differ = 0
    for point in _points():
        lam_ = point["lam_share"] * point["v"]
        pull = point["v"] + point["R"] * (1 - point["H"])
        e, b = best(pull, point["k"], point["kappa"], lam_, point["D"])
        split_e = (lam_ + point["kappa"] * point["D"]) / (point["k"] + point["kappa"])
        in_region = (
            lam_ / point["k"] < point["D"] < pull / point["k"] + (pull - lam_) / point["kappa"]
        )
        if in_region:
            inside += 1
            agree += (e, b) == (split_e, point["D"] - split_e)
        else:
            outside += 1
            differ += (e, b) != (split_e, point["D"] - split_e)
    return inside, agree, outside, differ


def p1(row):
    free = G.s4_free()
    ratio = sp.simplify(
        sp.diff(free["measured"].subs(IN_H), G.H_r) / sp.diff(free["real"].subs(IN_H), G.H_r)
    )
    holds = equal(ratio, expr(row["claim"]))
    rejected = not equal(ratio, expr(row["false_claim"]))
    off = sp.limit(ratio, G.kappa, sp.oo) == 1
    shorter = sp.simplify(sp.diff(free["b"].subs(IN_H), G.H_r)).is_negative is True
    return Record(
        SESSION,
        "proposer",
        "P1",
        "verified" if holds else "refuted",
        "measured delay rises with H_r at phi*sigma*omega*(1/k + 1/kappa) and time really lost at phi*sigma*omega/k; the ratio is the claim",
        f"From the two first-order conditions of setting 1. The buffer falls as H_r rises ({shorter}), which is where the excess goes.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="H2-sign",
        tested_for="symbolic",
    )


def p2(row):
    capped = G.s4_capped()
    slope = sp.simplify(sp.diff(capped["real"].subs(G.D, G.delta * TRAFFIC), G.H_a))
    holds = equal(slope, expr(row["claim"], {"F": TRAFFIC}))
    lower, _, upper = row["added_assumption"].split("<")
    region = equal(expr(lower), capped["buffer_above"]) and equal(
        expr(upper), capped["binds_below"].subs(IN_H)
    )
    inside, agree, outside, differ = _corner_check()
    off = sp.limit(expr(row["claim"], {"F": TRAFFIC}), G.kappa, sp.oo) == 0
    return Record(
        SESSION,
        "proposer",
        "P2",
        "verified" if holds and region and inside == agree and outside == differ else "refuted",
        "where the limit binds with a positive buffer, time really lost is (k*D - lam)/(k + kappa) and measured delay is zero; its derivative in H_a is the claim",
        f"The region the statement adds is the one algebra gets ({region}). Against a search over the corners of one carrier's problem at 400 random points: {agree} of {inside} points inside the region give the closed form, and {differ} of {outside} outside it give something else.",
        false_claim_rejected=sp.simplify(slope) != 0,
        switch_off_ok=off,
        novelty="new",
        nearest="H1-sign",
        tested_for="symbolic",
    )


def p3(row):
    capped = G.s4_capped()
    cutoff = sp.solve(sp.Eq(capped["binds_below"].subs(IN_H), G.D), G.H_r)[0]
    holds = equal(cutoff, expr(row["claim"]))
    rejected = not equal(cutoff, expr(row["false_claim"]))
    off = equal(sp.limit(expr(row["claim"]), G.kappa, sp.oo), expr(row["false_claim"]))
    flat = sp.diff(capped["e"], G.m) == 0 and sp.diff(capped["b"], G.m) == 0
    # Where k*D <= lam there is no buffer: the limit then stops binding where pull = k*D.
    exact = wrong = above_one = 0
    for point in _points(seed=7):
        lam_ = point["lam_share"] * point["v"]
        if point["k"] * point["D"] > lam_:
            continue
        exact += 1
        formula = (
            1
            + (
                point["v"]
                - point["k"] * (lam_ + point["kappa"] * point["D"]) / (point["k"] + point["kappa"])
            )
            / point["R"]
        )
        true = 1 + (point["v"] - point["k"] * point["D"]) / point["R"]
        wrong += formula != true
        above_one += formula > 1 and true > 1
    return Record(
        SESSION,
        "proposer",
        "P3",
        "verified" if holds and flat else "refuted",
        "the limit binds where v + phi*sigma*omega*(1 - H_r) is at least k*(lam + kappa*D)/(k + kappa), which gives the claim; inside that region effort and buffer do not contain H_r",
        f"Where k*D <= lam there is no buffer and the limit stops binding at 1 + (v - k*D)/(phi*sigma*omega), not at the claim: at {exact} random points of that kind the two differ at {wrong}, and both exceed 1 at {above_one}. So no route is on the wrong side, as the derivation of the statement says, but the expression is the exact level only when k*D > lam.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="H2-sign",
        tested_for="symbolic",
    )


def c1(row):
    free, capped = G.s4_free(), G.s4_capped()
    ratio = sp.simplify(sp.diff(free["real"], G.D) / sp.diff(capped["real"], G.D))
    holds = equal(ratio, expr(row["claim"]))
    rejected = not equal(ratio, expr(row["false_claim"]))
    return Record(
        SESSION,
        "critic",
        "C1",
        "verified" if holds else "refuted",
        "time really lost moves one for one with D where the limit is slack and by k/(k + kappa) where it binds with a buffer; the ratio is the claim",
        "The same D on both routes, so dD/dH_a cancels. This is P2 divided into the known airport slope.",
        false_claim_rejected=rejected,
        switch_off_ok=True,
        novelty="new",
        nearest="H1-sign",
        tested_for="symbolic",
    )


def c2(row):
    capped = G.s4_capped()
    cutoff = sp.solve(sp.Eq(capped["binds_below"].subs(IN_H), G.D), G.H_r)[0]
    slope = sp.simplify(sp.diff(cutoff, G.lam))
    holds = equal(slope, expr(row["claim"]))
    off = sp.limit(slope, G.kappa, sp.oo) == 0
    return Record(
        SESSION,
        "critic",
        "C2",
        "verified" if holds else "refuted",
        "the derivative of the cutoff of P3 in lam is the claim",
        "This is P3 differentiated in lam. The slope of measured delay above the cutoff does not contain lam.",
        false_claim_rejected=sp.simplify(slope) != 0,
        switch_off_ok=off,
        novelty="new",
        nearest="H2-sign",
        tested_for="symbolic",
    )


def f1(row):
    free = G.s4_free()
    ratio = sp.simplify(
        sp.diff(free["measured"].subs(IN_H), G.H_r) / sp.diff(free["real"].subs(IN_H), G.H_r)
    )
    holds = equal(ratio, expr(row["claim"]))
    rejected = not equal(ratio, expr(row["false_claim"]))
    off = sp.limit(ratio, G.kappa, sp.oo) == 1
    airport = (
        sp.diff(free["e"], G.D) == 0
        and sp.diff(free["b"], G.D) == 0
        and sp.diff(free["measured"], G.D) == 1
        and sp.diff(free["real"], G.D) == 1
    )
    return Record(
        SESSION,
        "reviser",
        "F1",
        "verified" if holds and airport else "refuted",
        "the ratio of the two slopes in H_r is the claim; congestion D enters neither effort nor buffer, so it moves both delays one for one",
        f"The same test as for P1, with the airport half of the statement: {airport}.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="H2-sign",
        tested_for="symbolic",
        beyond_opening="no: the claim is the one of P1",
    )


def _three_regions():
    """Setting 2 by a search over the corners, against the closed form of each of the three regions."""
    counts = {"lower": [0, 0], "middle": [0, 0], "upper": [0, 0]}
    for point in _points(count=600, seed=11):
        lam_ = point["lam_share"] * point["v"]
        pull = point["v"] + point["R"] * (1 - point["H"])
        found = best(pull, point["k"], point["kappa"], lam_, point["D"])
        split_e = (lam_ + point["kappa"] * point["D"]) / (point["k"] + point["kappa"])
        if point["D"] <= lam_ / point["k"]:
            name, closed = "lower", (point["D"], Fraction(0))
        elif point["D"] < pull / point["k"] + (pull - lam_) / point["kappa"]:
            name, closed = "middle", (split_e, point["D"] - split_e)
        else:
            name, closed = "upper", (pull / point["k"], (pull - lam_) / point["kappa"])
        counts[name][0] += 1
        counts[name][1] += found == closed
    return counts


def f2(row):
    capped, free = G.s4_capped(), G.s4_free()
    slope = sp.simplify(sp.diff(capped["real"].subs(G.D, G.delta * TRAFFIC), G.H_a))
    holds = equal(slope, expr(row["claim"], {"F": TRAFFIC}))
    lower, _, upper = row["added_assumption"].split("<")
    region = equal(expr(lower), capped["buffer_above"]) and equal(
        expr(upper), capped["binds_below"].subs(IN_H)
    )
    slopes = (
        sp.simplify(sp.diff(capped["real"], G.D) - G.k / (G.k + G.kappa)) == 0
        and sp.diff(free["real"], G.D) == 1
        and sp.diff(free["measured"], G.D) == 1
    )
    regions = _three_regions()
    all_match = all(seen == matched for seen, matched in regions.values())
    off = sp.limit(expr(row["claim"], {"F": TRAFFIC}), G.kappa, sp.oo) == 0
    told = ", ".join(f"{name} {matched} of {seen}" for name, (seen, matched) in regions.items())
    return Record(
        SESSION,
        "reviser",
        "F2",
        "verified" if holds and region and slopes and all_match else "refuted",
        "in the middle region time really lost is (k*D - lam)/(k + kappa), with slope k/(k + kappa) in D; below it there is no buffer and no delay, above it both delays move one for one with D",
        f"The claim and its region are those of P2. The three regions against a search over the corners of one carrier's problem at 600 random points, closed form matched: {told}.",
        false_claim_rejected=sp.simplify(slope) != 0,
        switch_off_ok=off,
        novelty="new",
        nearest="H1-sign",
        tested_for="symbolic, and the three regions at random points",
        beyond_opening="no: the claim is the one of P2; the description of the lower and the upper region is added in words",
    )


def f3(row):
    capped = G.s4_capped()
    cutoff = sp.solve(sp.Eq(capped["binds_below"].subs(IN_H), G.D), G.H_r)[0]
    holds = equal(cutoff, expr(row["claim"]))
    rejected = not equal(cutoff, expr(row["false_claim"]))
    off = equal(sp.limit(expr(row["claim"]), G.kappa, sp.oo), expr(row["false_claim"]))
    flat = sp.diff(capped["e"], G.m) == 0 and sp.diff(capped["b"], G.m) == 0
    raised = (
        sp.simplify(
            cutoff
            - expr(row["false_claim"])
            - G.k * (G.k * G.D - G.lam) / ((G.k + G.kappa) * G.RETAIN)
        )
        == 0
    )
    dislike = sp.simplify(sp.diff(cutoff, G.lam) + G.k / ((G.k + G.kappa) * G.RETAIN)) == 0
    # Where k*D <= lam the sheet says no route shows the effect: the carrier removes all delay by effort at every H_r.
    seen = hidden = 0
    for point in _points(count=600, seed=13):
        lam_ = point["lam_share"] * point["v"]
        if point["k"] * point["D"] > lam_:
            continue
        seen += 1
        pull = point["v"] + point["R"] * (1 - point["H"])
        hidden += best(pull, point["k"], point["kappa"], lam_, point["D"]) == (
            point["D"],
            Fraction(0),
        )
    return Record(
        SESSION,
        "reviser",
        "F3",
        "verified" if holds and flat and raised and dislike and seen == hidden else "refuted",
        "with k*D > lam the limit stops binding at the claim, which is above the cutoff without a buffer by k*(k*D - lam)/((k + kappa)*phi*sigma*omega) and falls with lam",
        f"The condition k*D > lam, which the first report found missing, is now the added assumption. On the other side, at {seen} random points with k*D <= lam, the carrier removes all delay by effort alone at {hidden}, whatever the route concentration: no route shows the effect, as the statement says.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="H2-sign",
        tested_for="symbolic, and the other side at random points",
        beyond_opening="no: the claim is the one of P3, with the condition it needed now stated",
    )


def _uniform_shock():
    """Setting 2 with realised delay D + shock, the shock uniform on [-a, a], and no credit for an early flight.

    Expected measured delay at x = e + b is (a - (x - D))**2/(4*a) inside the support. The payoff is the
    one of the brief with l read as that expectation.
    """
    e, b, l_bar, spread = sp.symbols("e b l_bar a_s", positive=True)
    late = (spread - (e + b - G.D)) ** 2 / (4 * spread)
    payoff = (
        -G.v * late
        - G.lam * b
        - G.k * e**2 / 2
        - G.kappa * b**2 / 2
        + G.RETAIN * (1 - G.H_r) * (l_bar - late)
    )
    solved = sp.solve([sp.diff(payoff, e), sp.diff(payoff, b)], [e, b], dict=True)[0]
    effort, buffer = sp.simplify(solved[e]), sp.simplify(solved[b])
    measured = sp.simplify(late.subs({e: effort, b: buffer}))
    return {
        "e": effort,
        "b": buffer,
        "l": measured,
        "real": G.D - effort,
        "spread": spread,
        "late_share": sp.simplify((spread - (effort + buffer - G.D)) / (2 * spread)),
    }


def _exponential_ratio(point, step=sp.Rational(1, 10**6)):
    """The same ratio with a skewed shock (an exponential less its mean s), by solving the two conditions numerically."""
    e, b = sp.symbols("e b")
    mean = point["s"]

    def solve_at(pull):
        late = sp.exp(
            -(e + b - point["D"] + mean) / mean
        )  # probability that the flight is recorded late
        found = sp.nsolve(
            [pull * late - point["k"] * e, pull * late - point["lam"] - point["kappa"] * b],
            [e, b],
            [point["D"] / 2, point["D"] / 4],
            prec=40,
        )
        effort, buffer = found[0], found[1]
        measured = mean * sp.exp(-(effort + buffer - point["D"] + mean) / mean)
        return effort, buffer, measured

    low, high = solve_at(point["W"]), solve_at(point["W"] + step)
    ratio = (high[2] - low[2]) / (low[0] - high[0])
    stated = (1 + point["k"] / point["kappa"]) * point["k"] * low[0] / point["W"]
    inside = low[0] + low[1] - point["D"] > -mean and low[1] > 0
    return ratio, stated, inside


def f4(row):
    # 1. Any distribution: differentiate the two first-order conditions W*S = k*e and W*S = lam + kappa*b in W.
    W, late, late_slope, de, db = sp.symbols("W S_late S_slope de db")
    moved = sp.solve(
        [
            late + W * late_slope * (de + db) - G.k * de,
            late + W * late_slope * (de + db) - G.kappa * db,
        ],
        [de, db],
        dict=True,
    )[0]
    general = sp.simplify(late * (moved[de] + moved[db]) / moved[de])
    any_shock = sp.simplify(general - late * (1 + G.k / G.kappa)) == 0
    # 2. A uniform shock, in closed form.
    game = _uniform_shock()
    ratio = sp.simplify(sp.diff(game["l"], G.H_r) / sp.diff(game["real"], G.H_r))
    claim = expr(row["claim"], {"e": game["e"]})
    holds = equal(ratio, claim)
    rejected = not equal(ratio, expr(row["false_claim"]))
    share = sp.simplify(game["late_share"] - G.k * game["e"] / PULL) == 0
    rng = random.Random(17)
    tried = signs = 0
    while tried < 200:
        point = {
            G.v: sp.Rational(rng.randint(10, 60), 10),
            G.phi: 1,
            G.sigma: 1,
            G.omega: sp.Rational(rng.randint(1, 40), 10),
            G.k: sp.Rational(rng.randint(5, 40), 10),
            G.kappa: sp.Rational(rng.randint(5, 40), 10),
            G.D: sp.Rational(rng.randint(10, 80), 10),
            G.H_r: sp.Rational(rng.randint(1, 19), 20),
            game["spread"]: sp.Rational(rng.randint(5, 80), 10),
        }
        point[G.lam] = point[G.v] * sp.Rational(rng.randint(0, 9), 20)
        gap = (game["e"] + game["b"] - G.D).subs(point)
        if not (-point[game["spread"]] < gap < point[game["spread"]] and game["b"].subs(point) > 0):
            continue
        tried += 1
        route = (
            sp.diff(game["l"], G.H_r).subs(point) > 0
            and sp.diff(game["real"], G.H_r).subs(point) > 0
        )
        in_d = sp.diff(game["real"], G.D).subs(point)
        airport = (
            sp.diff(game["l"], G.D).subs(point) > 0
            and point[G.k] / (point[G.k] + point[G.kappa]) < in_d < 1
            and sp.diff(game["b"], G.D).subs(point) > 0
        )
        signs += bool(route and airport)
    # 3. A skewed shock, numerically.
    # Points are kept only if the solution is interior: a positive buffer, inside the support of the shock.
    rng = random.Random(19)
    close = inside = drawn = 0
    while inside < 8 and drawn < 80:
        drawn += 1
        case = {
            "W": sp.Rational(rng.randint(20, 70), 10),
            "k": sp.Rational(rng.randint(8, 30), 10),
            "kappa": sp.Rational(rng.randint(8, 30), 10),
            "lam": sp.Rational(rng.randint(0, 10), 10),
            "D": sp.Rational(rng.randint(30, 60), 10),
            "s": sp.Rational(rng.randint(8, 30), 10),
        }
        got, stated, ok = _exponential_ratio(case)
        if not ok:
            continue
        inside += 1
        close += bool(abs(got - stated) < sp.Float("1e-4") * abs(stated))
    sure = sp.simplify(expr(row["claim"], {"e": PULL / G.k}) - (1 + G.k / G.kappa)) == 0
    ok = any_shock and holds and share and tried == signs and close == inside == 8
    return Record(
        SESSION,
        "reviser",
        "F4",
        "verified" if ok else "refuted",
        "with random delay and no credit for an early flight, the ratio of the two slopes in H_r is (1 + k/kappa) times the probability that a flight is recorded late, and that probability is k*e/(v + phi*sigma*omega*(1 - H_r))",
        f"For any shock, from the two first-order conditions differentiated ({any_shock}). With a uniform shock the game solves in closed form and the ratio equals the claim ({holds}); at {tried} random interior points both delays rise with H_r and with D, the buffer rises with D and time lost moves with D by more than k/(k + kappa) and less than one, at {signs}. With a skewed shock (an exponential less its mean) the two conditions were solved numerically until {inside} interior points were found ({drawn} drawn): the ratio is within one part in ten thousand of the claim at {close}.",
        false_claim_rejected=rejected,
        switch_off_ok=sure,
        novelty="new",
        nearest="H2-sign",
        tested_for="any shock through the first-order conditions; closed form with a uniform shock; numeric with a skewed one",
        beyond_opening="yes: a new statement, on the question the reviewer left for the closing",
        note="The added assumption brings a primitive the brief does not have (a random shock) and turns the session's limit into a floor on each flight's delay. That is wider than the one added assumption the form allows; the test takes the statement's own setting as given.",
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
