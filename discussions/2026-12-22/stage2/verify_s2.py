"""Session 2, what a retained passenger is worth: one test per statement."""

from __future__ import annotations

import games as G
import sympy as sp
from verifier import Record, equal, expr, run

SESSION = "s2"
m, g = G.m, G.g
mu_m, mu_m1 = sp.symbols("mu_m mu_m1", positive=True)
MARGINS = {"mu_m": mu_m, "mu_m1": mu_m1}
IN_M = {"H_r": 1 / m}


def _gain(margin):
    """Effort with m + 1 carriers less effort with m, for a margin written in m."""
    effort = G.s2_effort(margin)
    return sp.simplify(effort.subs(m, m + 1) - effort)


def _threshold(margin, claim):
    """The claim is a root of the gain in g, and the gain is positive just below it."""
    gain = _gain(margin)
    root = sp.simplify(gain.subs(g, claim)) == 0
    signs = []
    for count in (2, 3, 4, 7):
        point = {m: count, G.S: 1, G.phi: 1, G.sigma: 1, G.k: 1}
        edge = claim.subs(m, count)
        signs.append(
            (
                gain.subs(point).subs(g, edge * sp.Rational(9, 10)) > 0,
                gain.subs(point).subs(g, edge + (1 - edge) * sp.Rational(1, 10)) < 0
                if edge < 1
                else True,
            )
        )
    return root, all(a for a, _ in signs), all(b for _, b in signs)


def p1(row):
    gain = sp.simplify(G.s2_effort(mu_m1).subs(m, m + 1) - G.s2_effort(mu_m))
    ratio = sp.simplify(sp.solve(gain, mu_m1)[0] / mu_m)
    holds = equal(ratio, expr(row["claim"], IN_M))
    rising = sp.simplify(sp.diff(gain, mu_m1)).is_positive is True
    rejected = not equal(ratio, expr(row["false_claim"], IN_M))
    off = (
        sp.simplify(gain.subs({mu_m: G.omega, mu_m1: G.omega}) - G.RETAIN / (G.k * m * (m + 1)))
        == 0
    )
    return Record(
        SESSION,
        "proposer",
        "P1",
        "verified" if holds and rising else "refuted",
        "the gain in effort from one more carrier is zero at mu_m1/mu_m = (m - 1)*(m + 1)/m**2 and rises with mu_m1",
        "Symbolic in the number of carriers and for any two positive margins. With airport traffic given, delay moves against effort.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="V-erosion",
        tested_for="symbolic number of carriers",
    )


def p2(row):
    claim = expr(row["claim"])
    root, below, above = _threshold(G.s2_margin_quantities(), claim)
    gain = _gain(G.s2_margin_quantities())
    tie = sp.simplify(gain.subs({g: 1, m: 2})) == 0
    later = all(
        gain.subs({g: 1, m: count, G.S: 1, G.phi: 1, G.sigma: 1, G.k: 1}) < 0 for count in (3, 4, 9)
    )
    rejected = sp.simplify(gain.subs(g, expr(row["false_claim"]))) != 0
    off = sp.simplify(_gain(G.omega) - G.RETAIN / (G.k * m * (m + 1))) == 0
    return Record(
        SESSION,
        "proposer",
        "P2",
        "verified" if root and below and above and tie and later else "refuted",
        "with the margin of quantity competition, S/(2 + g*(m - 1)), the gain in effort from one more carrier has the sign of 2 - g*m*(m - 1)",
        f"The claim is a root of the gain for a symbolic number of carriers; the gain is positive below it and negative above it at m = 2, 3, 4, 7. At g = 1 the third carrier leaves effort unchanged ({tie}) and each later one lowers it ({later}).",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="V-erosion",
        tested_for="symbolic number of carriers",
    )


def p3(row):
    claim = expr(row["claim"])
    root, below, above = _threshold(G.s2_margin_prices(), claim)
    quantities = 2 / (m * (m - 1))
    lower = (
        sp.simplify(quantities - claim).subs(m, 2) > 0
        and sp.simplify(sp.together(quantities - claim) * m * (m - 1) * (m * (m - 1) + 2)) == 4
    )
    gain = _gain(G.s2_margin_prices())
    rejected = sp.simplify(gain.subs(g, expr(row["false_claim"]))) != 0
    off = sp.simplify(_gain(G.omega) - G.RETAIN / (G.k * m * (m + 1))) == 0
    return Record(
        SESSION,
        "proposer",
        "P3",
        "verified" if root and below and above and lower else "refuted",
        "with the margin of price competition, S*(1 - g)/(2 + g*(m - 3)), the gain in effort from one more carrier has the sign of 2*(1 - g) - g*m*(m - 1)",
        f"The claim is a root of the gain for a symbolic number of carriers, with the gain positive below and negative above at m = 2, 3, 4, 7. It lies below the quantity threshold for every m >= 2 ({lower}); at m = 2 the two are 1/2 and 1.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="V-erosion",
        tested_for="symbolic number of carriers",
    )


def c1(row):
    gap = sp.simplify(G.s2_effort(mu_m) - G.v / G.k)
    holds = equal(gap, expr(row["claim"], {**MARGINS, **IN_M}))
    return Record(
        SESSION,
        "critic",
        "C1",
        "verified" if holds else "refuted",
        "effort with m carriers less monopoly effort is phi*sigma*mu_m*(1 - 1/m)/k, positive for m >= 2",
        "This is the known effort less the known monopoly effort with omega renamed mu_m; the margin enters only through its sign.",
        false_claim_rejected=holds,
        switch_off_ok=equal(gap.subs(mu_m, G.omega), expr(row["switch_off"], IN_M)),
        novelty="corollary",
        nearest="H2-effort, H2-monopoly",
        tested_for="symbolic number of carriers",
    )


def c2(row):
    gap = sp.simplify(G.s2_effort(G.s2_margin_quantities()) - G.s2_effort(G.s2_margin_prices()))
    holds = equal(gap, expr(row["claim"]))
    rejected = not equal(gap, expr(row["false_claim"]))
    off = sp.simplify(gap.subs(m, 1)) == 0
    return Record(
        SESSION,
        "critic",
        "C2",
        "verified" if holds else "refuted",
        "effort under quantities less effort under prices equals the claim, which is the gap in delay with airport traffic given",
        "Symbolic in the number of carriers. Both denominators are positive for g < 1 and m >= 1.",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="V-erosion",
        tested_for="symbolic number of carriers",
    )


def f1(row):
    gain = sp.simplify(G.s2_effort(mu_m1).subs(m, m + 1) - G.s2_effort(mu_m))
    ratio = sp.simplify(sp.solve(gain, mu_m1)[0] / mu_m)
    holds = equal(ratio, expr(row["claim"], IN_M))
    rising = sp.simplify(sp.diff(gain, mu_m1)).is_positive is True
    rejected = not equal(ratio, expr(row["false_claim"], IN_M))
    off = (
        sp.simplify(gain.subs({mu_m: G.omega, mu_m1: G.omega}) - G.RETAIN / (G.k * m * (m + 1)))
        == 0
    )
    second = sp.simplify(ratio.subs(m, 1)) == 0
    over_monopoly = (
        sp.simplify(G.s2_effort(mu_m) - G.v / G.k - G.phi * G.sigma * mu_m * (1 - 1 / m) / G.k) == 0
    )
    return Record(
        SESSION,
        "reviser",
        "F1",
        "verified" if holds and rising and second and over_monopoly else "refuted",
        "the gain in effort from one more carrier is zero at mu_m1/mu_m = 1 - 1/m**2 and rises with mu_m1; effort with m carriers exceeds monopoly effort by phi*sigma*mu_m*(1 - 1/m)/k",
        f"Symbolic in the number of carriers, for any two positive margins. At m = 1 the critical ratio is zero, so the second carrier always raises effort ({second}).",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="V-erosion, H2-monopoly",
        tested_for="symbolic number of carriers",
        beyond_opening="no: the claim is the one of P1; the bound against monopoly is C1, a corollary of the repository",
    )


def f2(row):
    x = sp.Symbol("x")
    quantities, prices = G.s2_margin_quantities(), G.s2_margin_prices()
    roots = sp.solve(sp.Eq(quantities.subs(g, x), prices), x)
    claim, false = expr(row["claim"]), expr(row["false_claim"])
    holds = (
        len(roots) == 1
        and equal(roots[0], claim)
        and sp.simplify(quantities.subs(g, claim) - prices) == 0
    )
    rejected = sp.simplify(quantities.subs(g, false) - prices) != 0
    lower = (
        sp.simplify(
            prices - quantities + G.S * g**2 * (m - 1) / ((2 + g * (m - 1)) * (2 + g * (m - 3)))
        )
        == 0
    )
    carried = sp.solve(sp.Eq(claim, 2 / (m * (m - 1))), g)
    thresholds = len(carried) == 1 and sp.simplify(carried[0] - 2 / (m * (m - 1) + 2)) == 0
    off = (
        sp.limit(claim, g, 0) == 0
        and sp.limit(quantities, g, 0) == G.S / 2
        and sp.limit(prices, g, 0) == G.S / 2
    )
    return Record(
        SESSION,
        "reviser",
        "F2",
        "verified" if holds and lower and thresholds else "refuted",
        "the margin of price competition at g is the margin of quantity competition with g/(1 - g) in the place of g, for a symbolic number of carriers",
        f"It is the only replacement that does it. The price margin less the quantity margin at the same g is -S*g**2*(m - 1)/((2 + g*(m - 1))*(2 + g*(m - 3))): negative for m >= 2, zero at m = 1 ({lower}). The quantity threshold of P2 turns into the price threshold of P3 under the replacement ({thresholds}).",
        false_claim_rejected=rejected,
        switch_off_ok=off,
        novelty="new",
        nearest="V-erosion",
        tested_for="symbolic number of carriers",
        beyond_opening="yes: one relation between the two margins; the thresholds of P2 and P3 and the sign of C2 are cases of it",
    )


def _whole_steps(gain, edge_of, shares):
    """Below the critical number entry raises effort, above it lowers it, at a whole critical number it does nothing."""
    below = above = at = True
    for share in shares:
        edge = edge_of.subs(g, share)
        for count in range(1, 12):
            value = gain.subs({m: count, g: share, G.S: 1, G.phi: 1, G.sigma: 1, G.k: 1})
            if count < edge:
                below &= bool(value > 0)
            elif count > edge:
                above &= bool(value < 0)
            else:
                at &= value == 0
    return below, above, at


def f3(row):
    claim, false = expr(row["claim"]), expr(row["false_claim"])
    gain = _gain(G.s2_margin_quantities())
    root = equal(gain.subs(m, claim), sp.Integer(0))
    tried = (sp.Rational(1, 10), sp.Rational(2, 5), sp.Rational(3, 4))
    below, above, at = _whole_steps(gain, claim, (*tried, sp.Integer(1)))
    in_prices = (1 + sp.sqrt(8 / g - 7)) / 2  # the statement's own sentence for prices
    gain_p = _gain(G.s2_margin_prices())
    root_p = equal(gain_p.subs(m, in_prices), sp.Integer(0))
    # Prices are defined for g below one: at g = 1 the price margin is zero.
    below_p, above_p, _at_p = _whole_steps(gain_p, in_prices, tried)
    lower = all(bool(in_prices.subs(g, s) < claim.subs(g, s)) for s in tried)
    rejected = not equal(gain.subs(m, false), sp.Integer(0))
    example = bool(
        gain.subs({m: 3, g: sp.Rational(2, 5), G.S: 1, G.phi: 1, G.sigma: 1, G.k: 1}) < 0
        and 3 < false.subs(g, sp.Rational(2, 5))
    )
    off = sp.simplify(_gain(G.omega) - G.RETAIN / (G.k * m * (m + 1))) == 0
    ok = root and below and above and at and root_p and below_p and above_p and lower
    return Record(
        SESSION,
        "reviser",
        "F3",
        "verified" if ok else "refuted",
        "the gain in effort from one more carrier has the sign of 2 - g*m*(m - 1); its positive root in m is the claim, and (1 + sqrt(8/g - 7))/2 under prices",
        f"Whole numbers of carriers from 1 to 11 at g = 1/10, 2/5, 3/4 and, in quantities, 1: the gain is positive below the critical number, negative above it and zero at it when it is whole (g = 1/10 with five carriers, g = 1 with two). Prices give a lower critical number at each g below one that was tried ({lower}). The peak of effort with m treated as continuous, the false claim, is not a root; at g = 2/5 it is above 3 while the fourth carrier already lowers effort ({example}).",
        false_claim_rejected=rejected and example,
        switch_off_ok=off,
        novelty="new",
        nearest="V-erosion",
        tested_for="symbolic root; signs at whole numbers of carriers",
        beyond_opening="no: the thresholds of P2 and P3, solved for the number of carriers instead of g",
        note="At g = 1 this is the repository's V-erosion: the continuous peak 1 + sqrt(2) is the concentration sqrt(2) - 1 of that check.",
    )


def f4(row):
    claim, false = expr(row["claim"]), expr(row["false_claim"])
    effort = G.s2_effort(G.s2_margin_quantities())
    gap = sp.simplify(effort - effort.subs(m, 2))
    form = (
        sp.simplify(
            gap
            - G.phi
            * G.sigma
            * G.S
            * (m - 2)
            * (2 - g * (m - 1))
            / (2 * G.k * m * (2 + g) * (2 + g * (m - 1)))
        )
        == 0
    )
    root = sp.simplify(gap.subs(g, claim)) == 0
    effort_p = G.s2_effort(G.s2_margin_prices())
    gap_p = sp.simplify(effort_p - effort_p.subs(m, 2))
    root_p = sp.simplify(gap_p.subs(g, 2 / (m + 1))) == 0
    unit = {G.S: 1, G.phi: 1, G.sigma: 1, G.k: 1}
    signs = True
    for count in (4, 5, 9):
        edge, edge_p = sp.Rational(2, count - 1), sp.Rational(2, count + 1)
        signs &= bool(
            gap.subs({m: count, g: edge * sp.Rational(9, 10), **unit})
            > 0
            > gap.subs({m: count, g: edge + (1 - edge) / 10, **unit})
        )
        signs &= bool(
            gap_p.subs({m: count, g: edge_p * sp.Rational(9, 10), **unit})
            > 0
            > gap_p.subs({m: count, g: edge_p + (1 - edge_p) / 10, **unit})
        )
    three = (
        bool(gap.subs({m: 3, g: sp.Rational(9, 10), **unit}) > 0)
        and gap.subs({m: 3, g: 1, **unit}) == 0
    )
    rejected = sp.simplify(gap.subs(g, false)) != 0
    last = _gain(G.s2_margin_quantities()).subs({m: 3, g: sp.Rational(2, 5), **unit})
    example = bool(gap.subs({m: 4, g: sp.Rational(2, 5), **unit}) > 0 > last)
    fixed = G.s2_effort(G.omega)
    off = sp.simplify(fixed - fixed.subs(m, 2) - G.RETAIN * (m - 2) / (2 * G.k * m)) == 0
    return Record(
        SESSION,
        "reviser",
        "F4",
        "verified" if form and root and root_p and signs and three else "refuted",
        "effort with m carriers less effort with two is phi*sigma*S*(m - 2)*(2 - g*(m - 1))/(2*k*m*(2 + g)*(2 + g*(m - 1))), zero at the claim; under prices it is zero at 2/(m + 1)",
        f"Symbolic in the number of carriers; positive below the claim and negative above it at m = 4, 5 and 9, in quantities and in prices. With three carriers it is positive for g < 1 and zero at g = 1 ({three}). At m = 4 and g = 2/5 four carriers make more effort than two although the fourth lowered it ({example}).",
        false_claim_rejected=rejected and example,
        switch_off_ok=off,
        novelty="new",
        nearest="V-erosion",
        tested_for="symbolic number of carriers",
        beyond_opening="yes: a new statement; it compares with the duopoly, not with the route before the last entrant",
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
