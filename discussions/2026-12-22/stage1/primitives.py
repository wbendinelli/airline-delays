"""The primitives of `stage0/brief.md`, written from its text, and nothing derived by hand.

Every function starts from a profit or welfare function of the brief and lets
sympy take the first-order condition. `agrees_with_repository()` compares them
with the functions of the repository's own module, so that a check written on
these primitives is a check on chapter 9's game.
"""

from __future__ import annotations

import sympy as sp

M, beta, theta, delta = sp.symbols("M beta theta delta", positive=True)
n, F, f_i, R = sp.symbols("n F f_i R", positive=True)
H_a, H_r, H = sp.symbols("H_a H_r H", positive=True)
v, k, phi, sigma, omega, m = sp.symbols("v k phi sigma omega m", positive=True)
q, Q_o, e, e_bar = sp.symbols("q Q_o e e_bar", positive=True)
A, B, c, D, S_0 = sp.symbols("A B c D S_0", positive=True)
tau, x = sp.symbols("tau x", real=True)
z = sp.Symbol("z", positive=True)  # auxiliary: H = 1/(1 + z) puts a concentration in (0, 1)


def one_root(condition: sp.Expr, unknown: sp.Symbol) -> sp.Expr:
    roots = sp.solve(condition, unknown)
    if len(roots) != 1:
        raise RuntimeError(f"expected one root in {unknown}, found {roots}")
    return sp.simplify(roots[0])


def airport_profit(toll: sp.Expr | int = 0) -> sp.Expr:
    """`f_i*(M - tau - beta*F - theta*F)` with `F = f_i + R`."""
    return f_i * (M - toll - (beta + theta) * (f_i + R))


def flights(toll: sp.Expr | int = 0, carriers: sp.Expr = n) -> sp.Expr:
    """Symmetric Nash total flights with `carriers` airlines and a per-flight toll."""
    condition = sp.diff(airport_profit(toll), f_i).subs({f_i: F / n, R: F * (n - 1) / n})
    return sp.simplify(one_root(condition, F).subs(n, carriers))


def flights_in_h(toll: sp.Expr | int = 0, h: sp.Expr = H_a) -> sp.Expr:
    return sp.simplify(flights(toll).subs(n, 1 / h))


def welfare(total: sp.Expr = F) -> sp.Expr:
    return M * total - beta * total**2 / 2 - theta * total**2


def route_profit(value: sp.Expr = omega) -> sp.Expr:
    return q * (A - B * (q + Q_o) - v * (D - e) - c - k * e**2 / 2) + phi * sigma * value * (
        (m - 1) / m
    ) * q * (e - e_bar)


def effort(value: sp.Expr = omega, h: sp.Expr = H_r) -> sp.Expr:
    """Symmetric Nash effort on a route of concentration `h = 1/m`."""
    return sp.simplify(one_root(sp.diff(route_profit(value), e) / q, e).subs(m, 1 / h))


def delay(
    h_a: sp.Expr = H_a, h_r: sp.Expr = H_r, toll: sp.Expr | int = 0, moved: sp.Expr | int = 0
) -> sp.Expr:
    """`d = delta*(1 - x)*F(H_a) - e(H_r)`."""
    return delta * (1 - moved) * flights_in_h(toll, h_a) - effort(h=h_r)


def proves_positive(expr: sp.Expr) -> bool:
    """True only if sympy proves the sign from the symbols' own assumptions."""
    return bool(sp.factor(sp.simplify(expr)).is_positive)


def proves_negative(expr: sp.Expr) -> bool:
    return bool(sp.factor(sp.simplify(expr)).is_negative)


def equal(left: sp.Expr, right: sp.Expr | int) -> bool:
    return sp.simplify(left - right) == 0


def in_unit_interval(expr: sp.Expr, *concentrations: sp.Symbol) -> sp.Expr:
    """`expr` with each concentration written `1/(1 + z_i)`, so that it lies in (0, 1)."""
    for i, h in enumerate(concentrations):
        expr = expr.subs(h, 1 / (1 + sp.Symbol(f"z_{i}", positive=True)))
    return expr


def agrees_with_repository() -> bool:
    from airline_delays.theory import unified as u

    same = {
        u.M: M,
        u.beta: beta,
        u.theta: theta,
        u.delta: delta,
        u.H_a: H_a,
        u.H_r: H_r,
        u.v: v,
        u.k: k,
        u.phi: phi,
        u.sigma: sigma,
        u.omega: omega,
        u.n: n,
    }
    return (
        equal(u.traffic().subs(same), flights_in_h())
        and equal(u.route_stage()["effort"].subs(same), effort())
        and equal(u.delay().subs(same), delay())
        and equal(u.toll_stage()["F_efficient"].subs(same), one_root(sp.diff(welfare(), F), F))
    )


if __name__ == "__main__":
    print("primitives agree with the repository's module:", agrees_with_repository())
    print("F =", flights_in_h(), "| e =", effort(), "| d =", delay())
