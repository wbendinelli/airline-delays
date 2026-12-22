"""Does the brief describe the games the module solves? The 28 items derived again from the brief's text.

    uv run --project <repository> python primitives.py

Nothing here calls a function of `airline_delays.theory.extensions` to solve a
game: every profit and welfare function is typed from `brief.md`, and sympy
derives the answers. They are then compared, by the scorer's own test, with the
answers `score.truth()` computes from the module. An item on which the two
differ is an item whose wording does not say what the module checks.
"""

from __future__ import annotations

import score
import sympy as sp

S = score.SYM
M, beta, theta, m, r, E, z = (S[n] for n in ("M", "beta", "theta", "m", "r", "E", "z"))
Sigma, g_1, g, psi, v, k, t, a, K_bar = (
    S[n] for n in ("Sigma", "g_1", "g", "psi", "v", "k", "t", "a", "K_bar")
)
T, k_f, gamma, A_1, A_2, f_1 = (S[n] for n in ("T", "k_f", "gamma", "A_1", "A_2", "f_1"))
b = beta + theta
s = E / b


def one(roots: list) -> sp.Expr:
    assert len(roots) == 1, roots
    return sp.simplify(roots[0])


def game_1() -> dict[str, sp.Expr]:
    f, h, own, rest, total = sp.symbols("f h own rest total", positive=True)

    def flights(dominant: sp.Expr, gap: sp.Expr = sp.Integer(0)) -> sp.Expr:
        """Total flights once the fringe has answered: F = dominant + s (M - gap - b F)."""
        return one(sp.solve(total - dominant - s * (M - gap - b * total), total))

    # Timing A, equal carriers.
    first = sp.diff(own * (M - b * flights(own + rest)), own)
    f_0 = one(sp.solve(first.subs({rest: (m - 1) * f, own: f}, simultaneous=True), f))
    F_0 = sp.simplify(flights(m * f_0))
    held = sp.Symbol("held", positive=True)
    blind = sp.diff(own * (M - beta * flights(own + rest) - theta * held), own)
    # The constant is the equilibrium value of the delay term, as the brief says.
    term = (blind - first).subs({rest: (m - 1) * f_0, own: f_0, held: F_0}, simultaneous=True)
    profit_0 = f_0 * (M - b * F_0)
    # The merger.
    outsider = sp.diff(own * (M - b * flights(own + rest)), own).subs(
        {rest: (m - 3) * f + h, own: f}, simultaneous=True
    )
    merged = sp.diff(own * (M + Sigma - b * flights(own + rest)), own).subs(
        {rest: (m - 2) * f, own: h}, simultaneous=True
    )
    after = sp.solve([outsider, merged], [f, h], dict=True)[0]
    F_1 = sp.simplify(flights((m - 2) * after[f] + after[h]))
    change = sp.simplify(F_1 - F_0)
    neutral = one(sp.solve(sp.numer(sp.together(change)), Sigma))
    index_0 = m * (f_0 / F_0) ** 2
    index_1 = ((m - 2) * after[f] ** 2 + after[h] ** 2) / F_1**2
    gain = after[h] * (M + Sigma - b * F_1) - 2 * profit_0
    # Sigma > 0 and m >= 3: the root that is positive at m = 3, E = 1, M = 1.
    pays = [
        root
        for root in sp.solve(sp.numer(sp.together(gain)), Sigma)
        if root.subs({m: 3, E: 1, M: 1}).evalf() > 0
    ]
    # Timing B.
    alone = one(sp.solve(sp.diff(own * (M - b * (own + rest)), own).subs(rest, total - own), own))
    F_b = one(sp.solve(total - m * alone - s * (M - z - b * total), total))
    # Unequal carriers, timing A.
    one_f, two_f = sp.symbols("one_f two_f", positive=True)
    conditions = [
        sp.diff(mine * (value - b * flights(one_f + two_f)), mine)
        for mine, value in ((one_f, M + g_1), (two_f, M - g_1))
    ]
    unequal = sp.solve(conditions, [one_f, two_f], dict=True)[0]
    return {
        "X1_F": F_0,
        "X1_internalised_share": sp.simplify(term / (theta * F_0)),
        "X1_merger_neutral": neutral,
        "X1_merger_change": change,
        "X1_merger_HHI_rise": sp.simplify((index_1 - index_0).subs(Sigma, neutral)),
        "X1_merger_pays": one(pays),
        "X1_simultaneous_F": sp.simplify(F_b.subs(z, 0)),
        "X1_pinned_share": sp.limit(sp.simplify(alone.subs(total, F_b) / F_b), E, sp.oo),
        "X1_unequal_F": sp.simplify(flights(unequal[one_f] + unequal[two_f])),
    }


def game_2() -> dict[str, sp.Expr]:
    A_I, A_N = sp.symbols("A_I A_N", positive=True)
    e = sp.Symbol("e", nonnegative=True)
    q_I, q_N, p_I, p_N = sp.symbols("q_I q_N p_I p_N", positive=True)
    a_I, a_N = A_I + v * e, A_N + psi * v * e
    fare_I, fare_N = a_I - q_I - g * q_N, a_N - q_N - g * q_I
    alone = (a_I - q_I) * q_I
    Pi_M = alone.subs(q_I, one(sp.solve(sp.diff(alone, q_I), q_I)))
    point = {A_I: a - v * e, A_N: t * a - psi * v * e}

    def at_point(expr: sp.Expr) -> sp.Expr:
        return sp.factor(sp.simplify(expr.subs(point)))

    def stage(mode: str) -> tuple[sp.Expr, sp.Expr]:
        if mode == "quantities":
            profits, choices = [fare_I * q_I, fare_N * q_N], [q_I, q_N]
        else:
            sold = sp.solve([fare_I - p_I, fare_N - p_N], [q_I, q_N], dict=True)[0]
            profits, choices = [p_I * sold[q_I], p_N * sold[q_N]], [p_I, p_N]
        played = sp.solve(
            [sp.diff(profit, choice) for profit, choice in zip(profits, choices)],
            choices,
            dict=True,
        )[0]
        return sp.factor(profits[0].subs(played)), sp.factor(profits[1].subs(played))

    out: dict[str, sp.Expr] = {}
    for mode, tag in (("quantities", "q"), ("prices", "p")):
        Pi_I, Pi_N = stage(mode)
        floor = g / 2 if mode == "quantities" else g / (2 - g**2)
        out[f"X2_tough_{tag}"] = one(sp.solve(at_point(sp.diff(Pi_N, e)), psi))
        entry = at_point(sp.diff(Pi_I, e) - sp.diff(Pi_M, e)).subs(psi, 0)
        out[f"X2_entry_{tag}"] = one(sp.solve(sp.numer(sp.together(entry)), t))
        P = Pi_N / K_bar
        threat = at_point(sp.diff((1 - P) * Pi_M + P * Pi_I, e) - sp.diff(Pi_M, e)).subs(psi, 0)
        if mode == "quantities":
            # Among the entrants that sell: the root above the strength at which it sells nothing.
            roots = sp.solve(sp.numer(sp.together(threat)), t)
            sells = [root for root in roots if (root - floor).subs(g, sp.Rational(1, 2)) > 0]
            out["X2_threat_q"] = one(sells)
            out["X2_k_bound"] = one(sp.solve(sp.diff(Pi_I - k * e**2 / 2, e, 2), k))
        equal = sp.numer(sp.together(sp.factor(threat.subs(t, 1))))
        inside = []
        for factor, _ in sp.factor_list(equal)[1]:
            if factor.free_symbols == {g}:
                poly = sp.Poly(factor, g)
                found = sp.solve(factor, g) if poly.degree() <= 2 else poly.real_roots()
                inside += [root for root in found if root.is_real and 0 < float(root) < 1]
        out[f"X2_equal_threat_{tag}"] = one(inside) if tag == "q" else inside[0].evalf(12)
        assert len(inside) == 1
    return out


def game_3() -> dict[str, sp.Expr]:
    f, own, rest, led = sp.symbols("f own rest led", positive=True)
    follower = sp.diff(own * (M - T - b * (own + rest)), own)
    answer = one(sp.solve(follower.subs({rest: led + (k_f - 1) * f, own: f}, simultaneous=True), f))

    def flights(leaders: sp.Expr) -> sp.Expr:
        return leaders + k_f * answer.subs(led, leaders)

    leader = sp.diff(own * (M - T - b * flights(own + rest)), own)
    lead = one(sp.solve(leader.subs({rest: (m - 1) * f, own: f}, simultaneous=True), f))
    F = sp.simplify(flights(m * lead))
    big = sp.Symbol("big", positive=True)
    F_star = one(sp.solve(sp.diff(M * big - beta * big**2 / 2 - theta * big**2, big), big))
    toll = one(sp.solve(F - F_star, T))
    pair = {m: 1, k_f: 1, beta: 0}
    # Two carriers on routes of their own.
    x1, x2, T_1, T_2, w, h_1, h_2 = sp.symbols("x1 x2 T_1 T_2 w h_1 h_2", real=True)
    total = x1 + x2
    worth = [A_1 * x1 - gamma * x1**2 / 2, A_2 * x2 - gamma * x2**2 / 2]
    welfare = worth[0] + worth[1] - theta * total**2
    best = sp.solve([sp.diff(welfare, x1), sp.diff(welfare, x2)], [x1, x2], dict=True)[0]
    F_two = sp.simplify(best[x1] + best[x2])

    def play(pay: list[sp.Expr], congestion: sp.Expr) -> dict:
        return sp.solve(
            [sp.diff(worth[i] - congestion * x - pay[i], x) for i, x in enumerate((x1, x2))],
            [x1, x2],
            dict=True,
        )[0]

    tolled = play([T_1 * x1, T_2 * x2], theta * total)
    own_tolls = sp.solve([tolled[x1] - best[x1], tolled[x2] - best[x2]], [T_1, T_2], dict=True)[0]
    single = play([T * x1, T * x2], theta * total)
    single_toll = one(sp.solve(sp.simplify(single[x1] + single[x2] - F_two), T))
    under = {x: sp.simplify(single[x].subs(T, single_toll)) for x in (x1, x2)}
    slots = play([w * (x1 - h_1), w * (x2 - h_2)], theta * F_two)
    slot_price = one(sp.solve(sp.simplify(slots[x1] + slots[x2] - F_two), w))
    halves = {x1: F_two / 2, x2: F_two / 2}
    # A rule in place of a number.
    f_2 = sp.Symbol("f_2", positive=True)
    reply = one(sp.solve(sp.diff(f_2 * (M - theta * (f_1 + f_2)) - theta * f_1 * f_2, f_2), f_2))
    led_profit = (f_1 * (M - theta * (f_1 + f_2)) - theta * f_1 * f_2).subs(f_2, reply)
    return {
        "X3_F": F,
        "X3_toll_share": sp.simplify((toll / (theta * F_star)).subs(pair)),
        "X3_toll_share_untaxed": sp.simplify((toll / (theta * F.subs(T, 0))).subs(pair)),
        "X3_toll_general": toll,
        "X3_own_toll_1": sp.simplify(own_tolls[T_1]),
        "X3_single_toll": single_toll,
        "X3_single_gap_1": sp.simplify(under[x1] - best[x1]),
        "X3_single_loss": sp.simplify(welfare.subs(best) - welfare.subs(under)),
        "X3_slot_price": slot_price,
        "X3_equal_parts_loss": sp.simplify(welfare.subs(best) - welfare.subs(halves)),
        "X3_rule_leader_profit": sp.factor(sp.simplify(led_profit)),
    }


def main() -> None:
    expected = score.truth()
    derived = {**game_1(), **game_2(), **game_3()}
    assert set(derived) == set(expected)
    agreed = 0
    for key, value in expected.items():
        ok, how = score.same(derived[key], value, key in score.DECIMAL)
        agreed += ok
        print(f"  {'agree ' if ok else 'DIFFER'} {key:24s} {how:9s} {sp.sstr(derived[key])}")
    print(f"the brief's primitives give the module's answer on {agreed} of {len(expected)} items")


if __name__ == "__main__":
    main()
