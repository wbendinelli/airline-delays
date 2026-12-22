"""The five session games, typed from the briefs and solved by sympy.

Every function starts from a profit function as the brief writes it and lets
sympy take the first-order conditions. Nothing here is a typed equilibrium. The
verifier of each session (`verify_s*.py`) compares the agents' claims with what
these functions return.

    uv run --project <repository> python stage2/games.py

prints the objects each session rests on and checks that switching a session's
addition off gives the game as it stands.
"""

from __future__ import annotations

import sympy as sp

M, beta, theta, delta = sp.symbols("M beta theta delta", positive=True)
v, k, phi, sigma, omega = sp.symbols("v k phi sigma omega", positive=True)
n, m = sp.symbols("n m", positive=True)
H_a, H_r = sp.symbols("H_a H_r", positive=True)
SLOPE = beta + theta
RETAIN = phi * sigma * omega


def _route_profit(retention, effort, rivals_effort):
    q, A, B, Q_o, D, c = sp.symbols("q A B Q_o D c", positive=True)
    own = q * (A - B * (q + Q_o) - v * (D - effort) - c - k * effort**2 / 2)
    return own + retention * q * (effort - rivals_effort)


def base() -> dict:
    """The game as it stands."""
    f, rivals = sp.symbols("f R")
    flights = sp.solve(sp.diff(f * (M - SLOPE * (f + rivals)), f).subs(rivals, (n - 1) * f), f)[0]
    traffic = sp.simplify(n * flights)
    e, e_bar = sp.symbols("e e_bar")
    effort = sp.solve(sp.diff(_route_profit(RETAIN * (m - 1) / m, e, e_bar), e), e)[0]
    return {
        "F": traffic,
        "F_in_H": sp.simplify(traffic.subs(n, 1 / H_a)),
        "e": sp.simplify(effort),
        "e_in_H": sp.simplify(effort.subs(m, 1 / H_r)),
        "d": sp.simplify(delta * traffic.subs(n, 1 / H_a) - effort.subs(m, 1 / H_r)),
    }


# Session 1: carriers that are not alike.


def s1_airport(count: int) -> dict:
    """`count` carriers with net values M + g_i, the g_i summing to zero."""
    free = list(sp.symbols(f"g_1:{count}", real=True))
    gaps = [*free, -sum(free)]
    flights = sp.symbols(f"f_1:{count + 1}")
    total = sum(flights)
    conditions = [
        sp.diff(flights[i] * (M + gaps[i] - SLOPE * total), flights[i]) for i in range(count)
    ]
    solved = sp.solve(conditions, flights, dict=True)[0]
    f = [sp.simplify(solved[x]) for x in flights]
    F = sp.simplify(sum(f))
    shares = [sp.simplify(x / F) for x in f]
    return {
        "gaps": gaps,
        "f": f,
        "F": F,
        "s": shares,
        "HHI": sp.simplify(sum(s**2 for s in shares)),
        "G2": sp.expand(sum(g**2 for g in gaps)),
        # The delay term of each carrier's first-order condition, as a share of theta F.
        "internalised": shares,
    }


def s1_route(count: int) -> dict:
    """`count` carriers with passenger shares w_j; a carrier loses 1 - w_j of the flow."""
    free = list(sp.symbols(f"w_1:{count}", positive=True))
    shares = [*free, 1 - sum(free)]
    efforts = []
    for w in shares:
        e, e_bar = sp.symbols("e e_bar")
        efforts.append(sp.solve(sp.diff(_route_profit(RETAIN * (1 - w), e, e_bar), e), e)[0])
    return {
        "w": shares,
        "e": efforts,
        "mean_e": sp.simplify(sum(w * e for w, e in zip(shares, efforts))),
        "HHI": sp.expand(sum(w**2 for w in shares)),
    }


# Session 2: what a retained passenger is worth.

g, S, a_, c_ = sp.symbols("g S a c", positive=True)


def s2_margin_quantities() -> sp.Expr:
    q, others = sp.symbols("q Q_j")
    quantity = sp.solve(sp.diff(q * (a_ - q - g * others - c_), q).subs(others, (m - 1) * q), q)[0]
    return sp.simplify((a_ - quantity - g * (m - 1) * quantity - c_).subs(a_, S + c_))


def s2_direct_demand(count: int) -> tuple[sp.Expr, sp.Expr]:
    """Carrier 1's demand when it charges p and each of the others p_o, by inverting the fares."""
    q = sp.symbols(f"q_1:{count + 1}")
    p, p_o = sp.symbols("p p_o")
    fares = [p] + [p_o] * (count - 1)
    system = [sp.Eq(fares[j], a_ - q[j] - g * (sum(q) - q[j])) for j in range(count)]
    own = sp.simplify(sp.solve(system, q, dict=True)[0][q[0]])
    closed = ((1 + (count - 2) * g) * (a_ - p) - g * (count - 1) * (a_ - p_o)) / (
        (1 - g) * (1 + (count - 1) * g)
    )
    return own, closed


def s2_margin_prices() -> sp.Expr:
    p, p_o = sp.symbols("p p_o")
    demand = ((1 + (m - 2) * g) * (a_ - p) - g * (m - 1) * (a_ - p_o)) / (
        (1 - g) * (1 + (m - 1) * g)
    )
    fare = sp.solve(sp.diff((p - c_) * demand, p).subs(p_o, p), p)[0]
    return sp.simplify((fare - c_).subs(a_, S + c_))


def s2_effort(margin: sp.Expr) -> sp.Expr:
    e, e_bar = sp.symbols("e e_bar")
    return sp.solve(sp.diff(_route_profit(phi * sigma * margin * (m - 1) / m, e, e_bar), e), e)[0]


# Session 3: a route has two endpoints.

M_A, M_B, H_A, H_B = sp.symbols("M_A M_B H_A H_B", positive=True)
delta_A, delta_B, theta_A, theta_B = sp.symbols("delta_A delta_B theta_A theta_B", positive=True)
L_A, L_B, x_A, x_B = sp.symbols("L_A L_B x_A x_B", nonnegative=True)


def s3_small() -> dict:
    F_A = M_A / (SLOPE * (1 + H_A))
    F_B = M_B / (SLOPE * (1 + H_B))
    effort = base()["e_in_H"]
    return {"F_A": F_A, "F_B": F_B, "d": delta_A * F_A + delta_B * F_B - effort}


def s3_network() -> dict:
    f, rivals = sp.symbols("f R")
    route = f + rivals
    at_a, at_b = L_A + route, L_B + route
    profit = (
        f * (M - beta * route - theta_A * at_a - theta_B * at_b)
        - theta_A * at_a * x_A * L_A
        - theta_B * at_b * x_B * L_B
    )
    condition = sp.diff(profit, f)
    flights = sp.solve(condition.subs(rivals, (m - 1) * f), f)[0]
    F_R = sp.simplify(m * flights)
    F_A, F_B = L_A + F_R, L_B + F_R
    effort = base()["e"]
    return {
        "condition": sp.expand(condition),
        "f": sp.simplify(flights),
        "F_R": F_R,
        "F_A": sp.simplify(F_A),
        "F_B": sp.simplify(F_B),
        "s_A": sp.simplify((flights + x_A * L_A) / F_A),
        "s_B": sp.simplify((flights + x_B * L_B) / F_B),
        "d": sp.simplify(delta_A * F_A + delta_B * F_B - effort),
    }


# Session 4: a schedule can be padded.

D, lam, kappa = sp.symbols("D lam kappa", positive=True)


def _s4_profit(e, b, rivals_delay):
    q, A, B, Q_o, c = sp.symbols("q A B Q_o c", positive=True)
    measured = D - e - b
    own = q * (A - B * (q + Q_o) - v * measured - lam * b - c - k * e**2 / 2 - kappa * b**2 / 2)
    return own + RETAIN * ((m - 1) / m) * q * (rivals_delay - measured)


def s4_free() -> dict:
    """Setting 1: early arrivals count."""
    e, b, l_bar = sp.symbols("e b l_bar")
    profit = _s4_profit(e, b, l_bar)
    solved = sp.solve([sp.diff(profit, e), sp.diff(profit, b)], [e, b], dict=True)[0]
    effort, buffer = sp.simplify(solved[e]), sp.simplify(solved[b])
    return {
        "e": effort,
        "b": buffer,
        "measured": sp.simplify(D - effort - buffer),
        "real": sp.simplify(D - effort),
    }


def s4_capped() -> dict:
    """Setting 2 where the cap binds: e + b = D, the cheapest split."""
    e, l_bar = sp.symbols("e l_bar")
    profit = _s4_profit(e, D - e, l_bar)
    effort = sp.simplify(sp.solve(sp.diff(profit, e), e)[0])
    free = s4_free()
    return {
        "e": effort,
        "b": sp.simplify(D - effort),
        "measured": sp.Integer(0),
        "real": sp.simplify(D - effort),
        # The cap binds when congestion is below what the free choice would absorb.
        "binds_below": sp.simplify(free["e"] + free["b"]),
        # Below this the cheapest split has no buffer at all.
        "buffer_above": sp.solve(sp.simplify(D - effort), D)[0],
    }


# Session 5: the game is played again and again.

rho = sp.symbols("rho", positive=True)


def s5_airport() -> dict:
    f, rivals, common = sp.symbols("f R f_c")

    def profit(own, others):
        return own * (M - SLOPE * (own + others))

    nash = sp.solve(sp.diff(profit(f, rivals), f).subs(rivals, (n - 1) * f), f)[0]
    joint = sp.solve(sp.diff(profit(f, (n - 1) * f), f), f)[0]
    reply = sp.solve(sp.diff(profit(f, rivals), f), f)[0]

    def kept(action):
        return sp.simplify(profit(action, (n - 1) * action))

    def departing(action):
        return sp.simplify(profit(reply.subs(rivals, (n - 1) * action), (n - 1) * action))

    threshold = sp.simplify((departing(joint) - kept(joint)) / (departing(joint) - kept(nash)))
    # The common action that just holds: kept = (1 - rho) departing + rho Nash.
    binding = sp.factor(
        sp.simplify(kept(common) - (1 - rho) * departing(common) - rho * kept(nash))
    )
    roots = sp.solve(binding, common)
    partial = [r for r in roots if sp.simplify(r - nash) != 0]
    return {
        "nash": sp.simplify(nash),
        "joint": sp.simplify(joint),
        "F_nash": sp.simplify(n * nash),
        "F_joint": sp.simplify(n * joint),
        "threshold": sp.factor(threshold),
        "partial": [sp.factor(sp.simplify(r)) for r in partial],
        "F_partial": [sp.factor(sp.simplify(n * r)) for r in partial],
    }


def s5_route() -> dict:
    e, e_bar, common = sp.symbols("e e_bar e_c")
    retain = RETAIN * (m - 1) / m

    def profit(own, others):
        return v * own - k * own**2 / 2 + retain * (own - others)

    nash = sp.solve(sp.diff(profit(e, e_bar), e), e)[0]
    joint = sp.solve(sp.diff(profit(e, e), e), e)[0]

    def kept(action):
        return sp.simplify(profit(action, action))

    def departing(action):
        return sp.simplify(profit(nash, action))

    threshold = sp.simplify((departing(joint) - kept(joint)) / (departing(joint) - kept(nash)))
    binding = sp.factor(
        sp.simplify(kept(common) - (1 - rho) * departing(common) - rho * kept(nash))
    )
    roots = sp.solve(binding, common)
    partial = [r for r in roots if sp.simplify(r - nash) != 0]
    return {
        "nash": sp.simplify(nash),
        "joint": sp.simplify(joint),
        "threshold": sp.simplify(threshold),
        "partial": [sp.simplify(r) for r in partial],
    }


def main() -> None:
    game = base()
    print("base: F =", game["F_in_H"], "| e =", game["e_in_H"])

    for count in (2, 3, 4):
        airport = s1_airport(count)
        route = s1_route(count)
        off = {x: 0 for x in airport["gaps"][:-1]}
        assert sp.simplify(airport["F"].subs(off) - game["F"].subs(n, count)) == 0
        assert sp.simplify(airport["F"] - game["F"].subs(n, count)) == 0, (
            "traffic moved with the gaps"
        )
        same = {w: sp.Rational(1, count) for w in route["w"][:-1]}
        assert all(sp.simplify(x.subs(same) - game["e"].subs(m, count)) == 0 for x in route["e"])
        gap_index = sp.simplify(
            airport["HHI"]
            - sp.Rational(1, count)
            - airport["G2"] * ((count + 1) / (count * M)) ** 2
        )
        mean_gap = sp.simplify(route["mean_e"] - (v + RETAIN * (1 - route["HHI"])) / k)
        print(
            f"s1, {count} carriers: traffic unmoved by the gaps; HHI_a less its closed form = {gap_index}; mean effort less its closed form = {mean_gap}"
        )

    quantities, prices = s2_margin_quantities(), s2_margin_prices()
    for count in (2, 3, 4):
        own, closed = s2_direct_demand(count)
        assert sp.simplify(own - closed) == 0, "the direct demand used for prices is wrong"
    assert sp.simplify(s2_effort(omega) - game["e"]) == 0
    print("s2: margin in quantities =", quantities, "| in prices =", prices)
    print("s2: effort in quantities =", sp.simplify(s2_effort(quantities)))

    small, network = s3_small(), s3_network()
    assert (
        sp.simplify(
            small["d"].subs(delta_B, 0) - game["d"].subs({delta: delta_A, M: M_A, H_a: H_A})
        )
        == 0
    )
    off = {theta_B: 0, L_A: 0}
    assert sp.simplify(network["F_R"].subs(off) - game["F"].subs({n: m, theta: theta_A})) == 0
    print("s3: route flights in setting 2 =", sp.factor(network["F_R"]))
    print("s3: first-order condition =", network["condition"])

    free, capped = s4_free(), s4_capped()
    assert sp.simplify(sp.limit(free["measured"], kappa, sp.oo) - (D - game["e"])) == 0
    print("s4, setting 1: e =", free["e"], "| b =", free["b"])
    print(
        "s4, setting 2 where the cap binds: e =",
        capped["e"],
        "| b =",
        capped["b"],
        "| binds below D =",
        capped["binds_below"],
        "| buffer used above D =",
        capped["buffer_above"],
    )

    airport, route = s5_airport(), s5_route()
    assert (
        sp.simplify(airport["F_nash"] - game["F"]) == 0
        and sp.simplify(route["nash"] - game["e"]) == 0
    )
    print(
        "s5 airport: joint traffic =",
        airport["F_joint"],
        "| threshold =",
        airport["threshold"],
        "| traffic that just holds =",
        airport["F_partial"],
    )
    print(
        "s5 route: joint effort =",
        route["joint"],
        "| threshold =",
        route["threshold"],
        "| effort that just holds =",
        route["partial"],
    )


if __name__ == "__main__":
    main()
