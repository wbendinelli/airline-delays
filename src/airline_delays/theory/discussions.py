"""Five things the game of chapter 9 leaves out, added to it one at a time.

None of this is in Bendinelli, Bettini & Oliveira (2016, *Transportation
Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001), and nothing here is
estimated or is a test of it. The page is ``docs/study/appendix-g-discussions-of-the-game.md``.

Chapter 9 ends with a list of five things its game leaves out. Each is taken
up here and keeps the number of its place in the list.

``D1``, airlines that are not alike. At the airport carrier ``i`` is worth
``M + g_i`` a flight, the ``g_i`` adding to zero. On the route carrier ``j``
has the passenger share ``w_j``, and a passenger who meets a delay
redistributes in proportion to the shares. The question is what the two
indices of concentration still say once they are no longer ``1/n`` and ``1/m``.

``D2``, what a retained passenger is worth. The value ``omega`` becomes the
margin ``mu_m`` that competition among the ``m`` carriers of a route leaves,
under quantity or price competition with substitution ``gamma``. The question
is for which numbers of carriers one more of them still lowers delay.

``D3``, a route has two endpoints. A flight is delayed at both airports. The
question is which endpoint's concentration moves delay, and what the larger of
the two shows.

``D4``, a schedule can be padded. A carrier may also publish a flight time
that is ``p`` longer. Delay is then measured against the published time, and
it differs from the time a passenger really loses.

``D5``, the game is played again. Each stage is repeated, carriers value the
next period at ``rho`` of this one, and they hold the common action that no one
gains by leaving, on pain of the one-period outcome for ever after.

Every statement was first written by a language model in a session of
2026-12-22 and is kept here only because the test below proves it
(``DECISIONS.md`` ADR-0029 and ADR-0030; the record is
``docs/notes/discussions-2026-12-22.md`` and the sessions themselves are under
``discussions/2026-12-22/``). :data:`SOURCES` names the statement each check
comes from.
The conventions are those of :mod:`airline_delays.theory.unified`: a check
starts from a profit function and derives its first-order conditions, and each
check carries a control, a neighbouring false statement that the same test must
reject.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any

import sympy as sp

from airline_delays.theory import unified as u
from airline_delays.theory.unified import (
    EXTENSION,
    NOT_THERE,
    Assumption,
    Check,
    D,
    F,
    H_a,
    H_r,
    M,
    R,
    _equal,
    _j,
    _positive,
    _solve,
    _z,
    beta,
    delta,
    e,
    e_bar,
    f_i,
    k,
    m,
    n,
    omega,
    phi,
    q,
    sigma,
    theta,
    v,
)

HALF = sp.Rational(1, 2)
#: What one more flight at the airport takes from the net value of every flight.
b = beta + theta
#: What relative effort is worth on a passenger who would leave: ``phi sigma omega``.
KEPT = phi * sigma * omega

# ------------------------------------------------------------------- symbols
#: D1. ``g_i`` is what a flight of carrier ``i`` is worth above the mean ``M``,
#: ``G_2`` the sum of the squared ``g_i``, ``w_j`` a passenger share on the route.
g_i = sp.Symbol("g_i", real=True)
G_2, w_j, g = sp.symbols("G_2 w_j g", positive=True)
HHI_a, HHI_r = sp.symbols("HHI_a HHI_r", positive=True)
#: D2. ``mu_m`` and ``mu_m1`` are the margin on a passenger with ``m`` and with
#: ``m + 1`` carriers. With linear demands ``S_0`` is the fare at no sales less the
#: unit cost and ``gamma`` says how close substitutes the carriers are.
mu_m, mu_next = sp.symbols("mu_m mu_m1", positive=True)
gamma, S_0 = sp.symbols("gamma S_0", positive=True)
#: D3. An endpoint has its own value of a flight, concentration, delay per flight
#: and congestion cost. ``L`` are an endpoint's other flights and ``x`` the share
#: of them a carrier of the route flies; ``F_R`` is the traffic of the route.
M_A, M_B, H_A, H_B = sp.symbols("M_A M_B H_A H_B", positive=True)
delta_A, delta_B, theta_A, theta_B = sp.symbols("delta_A delta_B theta_A theta_B", positive=True)
L_A, L_B, x_A, x_B, F_R = sp.symbols("L_A L_B x_A x_B F_R", positive=True)
#: The slopes of a linear form in the larger and the smaller concentration.
a_1, a_2 = sp.symbols("a_1 a_2", negative=True)
V_max, sd_max, sd_min = sp.symbols("V_max sd_max sd_min", positive=True)
C_mm = sp.Symbol("C_mm", real=True)
_tau = sp.Symbol("tau", positive=True)
#: D4. ``p`` is the time added to the published flight time, ``lambda`` what a
#: passenger gives up for a unit of it, ``kappa_p`` the slope of its cost.
p = sp.Symbol("p", real=True)
lam, kappa_p = sp.symbols("lambda kappa_p", positive=True)
l_bar, mu, nu, _t = sp.symbols("l_bar mu nu t", real=True)
#: With a random delay: the probability that a flight is recorded late, and the
#: density of delay at the published time.
S_late, density = sp.symbols("S_late h_0", positive=True)
_late = sp.Function("S")
#: D5. ``rho`` in (0, 1) is the weight of the next period, ``a`` a common action.
rho, a = sp.symbols("rho a", positive=True)
_w = sp.Symbol("w", positive=True)

#: The switch of D5-airport: below it patience steepens the airport effect.
SWITCH = (1 + H_a) ** 2 * (1 - 4 * H_a + H_a**2) / ((1 - H_a) ** 2 * (1 + H_a**2))
#: Patience from which the carriers of an airport hold the joint optimum.
FULL = (1 + H_a) ** 2 / (1 + 6 * H_a + H_a**2)


def _patient(expr: sp.Expr) -> sp.Expr:
    """``expr`` with ``rho`` in (0, 1), written ``1/(1 + w)`` with ``w > 0``."""
    return sp.together(expr.subs(rho, 1 / (1 + _w)))


def _summed(term: sp.Expr, x: sp.Symbol, count: Any, first: Any, second: Any) -> sp.Expr:
    """The sum over the carriers of ``term``, a polynomial of degree two at most in ``x``.

    ``count`` is the number of carriers, ``first`` the sum of ``x`` over them and
    ``second`` the sum of ``x**2``. Nothing else about the carriers is used.
    """
    poly = sp.Poly(sp.expand(term), x)
    if poly.degree() > 2:
        raise RuntimeError(f"expected degree two at most in {x}, found {poly.degree()}")
    parts = (poly.coeff_monomial(1), poly.coeff_monomial(x), poly.coeff_monomial(x**2))
    return sp.simplify(count * parts[0] + first * parts[1] + second * parts[2])


# ------------------------------------------------- D1: airlines not alike
@lru_cache(maxsize=1)
def unequal_airport() -> dict[str, sp.Expr]:
    """``n`` carriers worth ``M + g_i`` a flight, the ``g_i`` adding to zero, all flying.

    Each first-order condition gives a carrier's flights for a given total, and
    their sum gives the total. Only two facts about the ``g_i`` are used: their
    sum is zero and the sum of their squares is ``G_2``.
    """
    condition = sp.diff(f_i * (M + g_i - b * (f_i + R)), f_i)
    own = _solve(condition.subs(R, F - f_i), f_i)
    total = _solve(_summed(own, g_i, n, 0, G_2) - F, F)
    flights = sp.simplify(own.subs(F, total))
    share = sp.simplify(flights / total)
    return {
        "f": flights,
        "F": total,
        "share": share,
        "HHI": _summed(share**2, g_i, n, 0, G_2),
    }


def carriers_by_name(count: int) -> dict[str, sp.Expr]:
    """The same airport with ``count`` named carriers, every condition solved at once."""
    free = list(sp.symbols(f"g_1:{count}", real=True))
    gaps = [*free, -sum(free)]
    flights = sp.symbols(f"f_1:{count + 1}", real=True)
    conditions = [
        sp.diff(own * (M + gap - b * sum(flights)), own)
        for own, gap in zip(flights, gaps, strict=True)
    ]
    solved = sp.solve(conditions, flights, dict=True)[0]
    total = sp.simplify(sum(solved[own] for own in flights))
    return {
        "F": total,
        "HHI": sp.simplify(sum((solved[own] / total) ** 2 for own in flights)),
        "G_2": sp.expand(sum(gap**2 for gap in gaps)),
    }


@lru_cache(maxsize=1)
def unequal_route() -> dict[str, sp.Expr]:
    """Effort of a carrier with passenger share ``w_j``, and the two means over the route.

    A passenger who meets a delay redistributes in proportion to the shares, so
    carrier ``j`` loses ``1 - w_j`` of that flow. With equal shares this is the
    ``(m - 1)/m`` of chapter 9.
    """
    kept = KEPT * (1 - w_j) * q * (e - e_bar)
    effort = _solve(sp.diff(u._profit_per_passenger_cost() + kept, e) / q, e)
    return {
        "effort": effort,
        "mean_effort": _summed(w_j * effort, w_j, m, 1, HHI_r),
        "simple_mean_effort": sp.simplify(_summed(effort, w_j, m, 1, HHI_r) / m),
    }


@lru_cache(maxsize=1)
def exit_of_the_weaker() -> dict[str, sp.Expr]:
    """Two carriers worth ``M + g`` and ``M - g`` a flight, each free not to fly."""
    f_1, f_2 = sp.symbols("f_1 f_2", real=True)
    total = f_1 + f_2
    marginal = {
        f_1: sp.diff(f_1 * (M + g - b * total), f_1),
        f_2: sp.diff(f_2 * (M - g - b * total), f_2),
    }
    both = sp.solve(list(marginal.values()), [f_1, f_2], dict=True)[0]
    stronger_alone = _solve(marginal[f_1].subs(f_2, 0), f_1)
    weaker_alone = _solve(marginal[f_2].subs(f_1, 0), f_2)
    return {
        "weaker": sp.simplify(both[f_2]),
        "F_both": sp.simplify(both[f_1] + both[f_2]),
        "F_alone": stronger_alone,
        # What a first flight would earn the carrier that stays out.
        "first_flight_weaker": sp.simplify(marginal[f_2].subs({f_2: 0, f_1: stronger_alone})),
        "first_flight_stronger": sp.simplify(marginal[f_1].subs({f_1: 0, f_2: weaker_alone})),
        "first_flight_at_all": sp.simplify(marginal[f_1].subs({f_1: 0, f_2: 0})),
        "second_order": sp.simplify(sp.diff(marginal[f_2], f_2)),
    }


# ------------------------------------- D2: what a retained passenger is worth
def effort_at(margin: Any, count: Any = m) -> sp.Expr:
    """Effort on a route of ``count`` carriers when a passenger kept is worth ``margin``.

    The route stage of chapter 9 with ``margin`` in the place of ``omega``. A
    carrier takes the margin as given when it chooses effort.
    """
    kept = phi * sigma * margin * (count - 1) / count * q * (e - e_bar)
    return _solve(sp.diff(u._profit_per_passenger_cost() + kept, e) / q, e)


def _demand(own: Any, rival: Any, count: Any) -> sp.Expr:
    """What a carrier sells at the margin ``own`` when each of the others earns ``rival``."""
    return ((1 + (count - 2) * gamma) * (S_0 - own) - gamma * (count - 1) * (S_0 - rival)) / (
        (1 - gamma) * (1 + (count - 1) * gamma)
    )


def demand_by_name(count: int) -> bool:
    """:func:`_demand` found again by inverting the fares of ``count`` named carriers."""
    own, rival = sp.symbols("r r_o", real=True)
    sold = sp.symbols(f"q_1:{count + 1}", real=True)
    earned = [own, *[rival] * (count - 1)]
    fares = [
        sp.Eq(margin, S_0 - sale - gamma * (sum(sold) - sale))
        for margin, sale in zip(earned, sold, strict=True)
    ]
    return _equal(sp.solve(fares, sold, dict=True)[0][sold[0]], _demand(own, rival, count))


@lru_cache(maxsize=1)
def margins() -> dict[str, sp.Expr]:
    """The margin on a passenger with ``m`` carriers, chosen in quantities and in fares.

    Carrier ``j`` sells ``q_j`` at the fare ``c + S_0 - q_j - gamma Q_j``, where
    ``Q_j`` is what the others sell. The margin is the equilibrium fare less ``c``.
    """
    own, others = sp.symbols("q_j Q_j", real=True)
    sale = _solve(sp.diff(own * (S_0 - own - gamma * others), own).subs(others, (m - 1) * own), own)
    fare, rival = sp.symbols("r r_o", real=True)
    in_fares = _solve(sp.diff(fare * _demand(fare, rival, m), fare).subs(rival, fare), fare)
    return {
        "quantities": sp.simplify(S_0 - sale - gamma * (m - 1) * sale),
        "prices": sp.simplify(in_fares),
    }


#: D2-peak: the sign of the gain in effort from one more carrier, and where it turns.
TURN = {"quantities": 2 - gamma * m * (m - 1), "prices": 2 * (1 - gamma) - gamma * m * (m - 1)}
CRITICAL = {
    "quantities": (1 + sp.sqrt(1 + 8 / gamma)) / 2,
    "prices": (1 + sp.sqrt(8 / gamma - 7)) / 2,
}
#: Where effort peaks when the number of carriers is treated as continuous.
SMOOTH_PEAK = 1 + sp.sqrt(2 / gamma)


def entry_gain(form: str) -> sp.Expr:
    """Effort with ``m + 1`` carriers less effort with ``m``, the margin moving with entry."""
    margin = margins()[form]
    return effort_at(margin.subs(m, m + 1), m + 1) - effort_at(margin, m)


def ahead_of_two(form: str) -> sp.Expr:
    """Effort with ``m`` carriers less effort with two."""
    margin = margins()[form]
    return effort_at(margin, m) - effort_at(margin.subs(m, 2), 2)


# ------------------------------------------- D3: a route has two endpoints
@lru_cache(maxsize=1)
def two_small_airports() -> dict[str, sp.Expr]:
    """A route that is a negligible part of both its airports, each the airport of chapter 9."""
    at_a, at_b = u.traffic(H_A).subs(M, M_A), u.traffic(H_B).subs(M, M_B)
    return {
        "F_A": at_a,
        "F_B": at_b,
        "delay": delta_A * at_a + delta_B * at_b - u.route_stage()["effort"],
    }


@lru_cache(maxsize=1)
def route_on_two_airports() -> dict[str, sp.Expr]:
    """``m`` carriers choose the flights of a route that weighs on both its airports.

    Each airport also has other flights, ``L_A`` and ``L_B``, and each carrier of
    the route flies the share ``x_A`` and ``x_B`` of them. A flight of the route
    is worth ``M - beta F_R - theta_A F_A - theta_B F_B``, and the carrier's other
    flights bear the congestion cost of their airport. ``s_A`` and ``s_B`` are a
    carrier's share of the traffic of each endpoint, written for a route traffic
    ``F_R`` so that their signs can be read with ``F_R > 0``.
    """
    route = f_i + R
    at_a, at_b = L_A + route, L_B + route
    profit = (
        f_i * (M - beta * route - theta_A * at_a - theta_B * at_b)
        - theta_A * at_a * x_A * L_A
        - theta_B * at_b * x_B * L_B
    )
    total = sp.simplify(m * _solve(sp.diff(profit, f_i).subs(R, (m - 1) * f_i), f_i))
    return {
        "F_R": total,
        "delay": delta_A * (L_A + total) + delta_B * (L_B + total) - u.route_stage()["effort_m"],
        "s_A": (F_R / m + x_A * L_A) / (L_A + F_R),
        "s_B": (F_R / m + x_B * L_B) / (L_B + F_R),
        # The gap between the two shares x_A and x_B at which s_A = s_B.
        "switch": F_R * (L_A - L_B) * (1 / m - x_B) / (L_A * (L_B + F_R)),
    }


@lru_cache(maxsize=1)
def short_on_the_larger() -> sp.Expr:
    """The slope on ``H_max`` alone when ``d = a_1 H_max + a_2 H_min + u``.

    The projection of :func:`airline_delays.theory.unified.short_regressions`,
    with both slopes negative.
    """
    slope = sp.Symbol("g", real=True)
    covariance = a_1 * V_max + a_2 * C_mm
    return sp.expand(_solve(sp.diff(slope**2 * V_max - 2 * slope * covariance, slope), slope))


# ---------------------------------------------- D4: a schedule can be padded
def _padded(measured: sp.Expr) -> sp.Expr:
    """Profit of chapter 9's route stage with a buffer ``p`` and delay as it is measured.

    The fare falls with measured delay and with the longer published trip, the
    buffer has a convex cost per passenger, and a passenger compares the
    carriers by measured delay.
    """
    own = q * (
        u.A - u.B * (q + u.Q_o) - v * measured - lam * p - u.c - k * e**2 / 2 - kappa_p * p**2 / 2
    )
    return own + KEPT * (m - 1) / m * q * (l_bar - measured)


@lru_cache(maxsize=1)
def early_counts() -> dict[str, sp.Expr]:
    """Effort and buffer when a flight that arrives early is credited for it."""
    profit = _padded(D - e - p) / q
    solved = sp.solve([sp.diff(profit, e), sp.diff(profit, p)], [e, p], dict=True)[0]
    effort, buffer = sp.simplify(solved[e]), sp.simplify(solved[p])
    return {
        "effort": effort,
        "buffer": buffer,
        "measured": sp.simplify(D - effort - buffer),
        "lost": sp.simplify(D - effort),
        "absorbed": sp.simplify(effort + buffer),
        "hessian": sp.hessian(profit, (e, p)),
    }


@lru_cache(maxsize=1)
def on_time_only() -> dict[str, sp.Expr]:
    """No credit beyond on time: effort and buffer cannot exceed the delay there is.

    ``mu`` is the multiplier of ``e + p <= D`` and ``nu`` that of ``p >= 0``.
    The problem is concave, so the conditions below are sufficient.
    """
    lagrangian = _padded(D - e - p) / q - mu * (e + p - D) + nu * p
    conditions = [sp.diff(lagrangian, e), sp.diff(lagrangian, p)]
    middle = sp.solve(
        [*(item.subs(nu, 0) for item in conditions), e + p - D], [e, p, mu], dict=True
    )[0]
    lower = sp.solve([item.subs({e: D, p: 0}) for item in conditions], [mu, nu], dict=True)[0]
    return {
        "effort": sp.simplify(middle[e]),
        "buffer": sp.simplify(middle[p]),
        "mu": sp.simplify(middle[mu]),
        "lost": sp.simplify(D - middle[e]),
        "mu_without_buffer": sp.simplify(lower[mu]),
        "nu_without_buffer": sp.simplify(lower[nu]),
    }


def cutoff() -> sp.Expr:
    """Route concentration at which the limit ``e + p <= D`` stops binding."""
    absorbed = early_counts()["absorbed"].subs(m, 1 / H_r)
    return _solve(sp.numer(sp.together(absorbed - D)), H_r)


def _at_the_published_time(expr: Any) -> Any:
    """``expr`` with the late probability written ``S_late`` and the density there ``h_0``."""
    slope = lambda item: isinstance(item, (sp.Subs, sp.Derivative))
    return expr.replace(slope, lambda item: -density).replace(_late, lambda *args: S_late)


@lru_cache(maxsize=1)
def random_delay() -> dict[str, sp.Expr]:
    """Delay with a random part, and no credit for a flight that arrives early.

    Realised delay is ``D`` plus a shock, and ``S(t)`` is the probability that
    the shock exceeds ``t``. A flight is recorded late by what its delay
    exceeds ``e + p``, so expected measured delay is the integral of ``S`` from
    ``e + p - D`` on. Effort and buffer are chosen before the shock. The
    responses come from differentiating the two first-order conditions.
    """
    measured = sp.Integral(_late(_t), (_t, e + p - D, sp.oo))
    profit = (_padded(measured) / q).subs(m, 1 / H_r)
    conditions = sp.Matrix([sp.diff(profit, e), sp.diff(profit, p)])
    hessian = _at_the_published_time(conditions.jacobian([e, p]))

    def responses(to: sp.Symbol) -> tuple[sp.Expr, sp.Expr]:
        moved = hessian.LUsolve(-_at_the_published_time(conditions.diff(to)))
        return sp.simplify(moved[0]), sp.simplify(moved[1])

    route, airport = responses(H_r), responses(D)
    first = _at_the_published_time(conditions[0])
    return {
        "condition_effort": first,
        "S_late": _solve(first, S_late),
        "buffer": _solve(
            _at_the_published_time(conditions[1]).subs(S_late, _solve(first, S_late)), p
        ),
        "effort_in_H_r": route[0],
        "lost_in_H_r": sp.simplify(-route[0]),
        "measured_in_H_r": sp.simplify(-S_late * (route[0] + route[1])),
        "lost_in_D": sp.simplify(1 - airport[0]),
        "measured_in_D": sp.simplify(S_late * (1 - airport[0] - airport[1])),
        "hessian": hessian,
    }


# ------------------------------------------------ D5: the game played again
def _just_holds(payoff: Any, reply: Any, nash: sp.Expr) -> dict[str, sp.Expr]:
    """The common action ``a`` that no one gains by leaving, for a stage game.

    ``payoff(own, common)`` is a carrier's profit when the others play
    ``common``, ``reply(common)`` its best reply. Leaving earns the best reply
    once and the one-period outcome ever after, so staying is worth it when
    ``payoff(a, a) >= (1 - rho) payoff(reply(a), a) + rho payoff(nash, nash)``.
    """
    slack = sp.simplify(payoff(a, a) - (1 - rho) * payoff(reply(a), a) - rho * payoff(nash, nash))
    others = [root for root in sp.solve(slack, a) if sp.simplify(root - nash) != 0]
    if len(others) != 1:
        raise RuntimeError(f"expected one action that just holds, found {others}")
    hold = sp.simplify(others[0])
    return {
        "slack": slack,
        "hold": hold,
        # slack = leading (a - nash)(a - hold): its sign says on which side staying pays.
        "leading": sp.simplify(slack / ((a - nash) * (a - hold))),
    }


@lru_cache(maxsize=1)
def route_again() -> dict[str, sp.Expr]:
    """The route stage of chapter 9, repeated: the lowest effort that can be held."""
    profit = (u._profit_per_passenger_cost() + KEPT * (m - 1) / m * q * (e - e_bar)) / q

    def payoff(own: Any, common: Any) -> sp.Expr:
        return profit.subs({e: own, e_bar: common}, simultaneous=True)

    nash = _solve(sp.diff(profit, e), e)
    joint = _solve(sp.diff(payoff(e, e), e), e)
    out = _just_holds(payoff, lambda common: nash, nash)
    return {
        **out,
        "nash": nash,
        "joint": joint,
        "slack_at_joint": sp.simplify(out["slack"].subs(a, joint)),
        "reply_moves_with_rivals": sp.diff(sp.diff(profit, e), e_bar),
    }


@lru_cache(maxsize=1)
def airport_again() -> dict[str, sp.Expr]:
    """The airport stage of chapter 9, repeated: the fewest flights that can be held."""
    own, others = sp.symbols("f R_o", positive=True)

    def profit(mine: Any, theirs: Any) -> sp.Expr:
        return mine * (M - b * (mine + theirs))

    def payoff(mine: Any, common: Any) -> sp.Expr:
        return profit(mine, (n - 1) * common)

    best = _solve(sp.diff(profit(own, others), own), own)
    nash = _solve(sp.diff(profit(own, others), own).subs(others, (n - 1) * own), own)
    joint = _solve(sp.diff(payoff(own, own), own), own)
    out = _just_holds(payoff, lambda common: best.subs(others, (n - 1) * common), nash)
    leaving = payoff(best.subs(others, (n - 1) * joint), joint)
    return {
        **out,
        "nash": nash,
        "joint": joint,
        "full": sp.simplify((leaving - payoff(joint, joint)) / (leaving - payoff(nash, nash))),
        # Leaving the joint optimum once, against the one-period outcome for ever.
        "temptation": sp.simplify(leaving - payoff(nash, nash)),
        "slack_at_joint": sp.simplify(out["slack"].subs(a, joint)),
        # Traffic that just holds, in units of M/(beta + theta).
        "unit": sp.factor(sp.simplify(n * out["hold"] * b / M)),
    }


def held_traffic() -> sp.Expr:
    """Traffic that just holds as a function of airport concentration, ``H_a = 1/n``."""
    air = airport_again()
    return sp.simplify((n * air["hold"]).subs(n, 1 / H_a))


def steeper_by() -> sp.Expr:
    """The slope of delay in ``H_a`` when the game is repeated, less its one-period value."""
    return sp.simplify(sp.diff(delta * held_traffic(), H_a) - sp.diff(delta * u.traffic(), H_a))


def entry_again() -> dict[str, sp.Expr]:
    """One more symmetric carrier at the airport and on the route, both stages repeated."""
    air, route = airport_again(), route_again()
    return {
        "traffic_gain": sp.simplify(air["unit"].subs(n, n + 1) - air["unit"]),
        "effort_gain": sp.simplify(route["hold"].subs(m, m + 1) - route["hold"]),
    }


# -------------------------------------------------------------------- checks
def _d1() -> tuple[Check, ...]:
    air, route, out = unequal_airport(), unequal_route(), exit_of_the_weaker()
    index_gap = delta * M * (n * HHI_a - 1) / (b * (n + 1) * (1 + HHI_a))
    understated = delta * air["F"] - delta * M / (b * (1 + air["HHI"]))
    per_carrier = route["mean_effort"] - route["effort"]
    tied = delta * air["F"] - route["mean_effort"].subs(HHI_r, air["HHI"])
    rate = KEPT * (n + 1) ** 2 / (k * n**2 * M**2)
    past = {g: M / 3 + _j}
    # The example of D1-carrier: shares 3/5, 7/20 and 1/20.
    shares = (sp.Rational(3, 5), sp.Rational(7, 20), sp.Rational(1, 20))
    index = sum(share**2 for share in shares)
    middle = {w_j: shares[1], HHI_r: index, m: len(shares)}

    def named(count: int) -> bool:
        by_name = carriers_by_name(count)
        at = {n: count, G_2: by_name["G_2"]}
        return _equal(by_name["F"], air["F"].subs(at)) and _equal(
            by_name["HHI"], air["HHI"].subs(at)
        )

    return (
        Check(
            "D1-route-index",
            EXTENSION,
            "proposition",
            "With unequal passenger shares on a route and delayed passengers who redistribute in "
            "proportion to them, the effort the average passenger meets is "
            "(v + phi sigma omega (1 - HHI_r))/k: the route term of the game holds with the index "
            "in the place of 1/m, for any shares",
            NOT_THERE,
            lambda: (
                _equal(route["effort"], (v + KEPT * (1 - w_j)) / k)
                and _equal(route["mean_effort"], u.route_stage()["effort"].subs(H_r, HHI_r))
                and _equal(route["effort"].subs(w_j, 1 / m), u.route_stage()["effort_m"])
            ),
            "the simple mean of the carriers' efforts is given by the index too",
            lambda: _equal(route["simple_mean_effort"], route["mean_effort"]),
        ),
        Check(
            "D1-airport-gap",
            EXTENSION,
            "proposition",
            "With n carriers worth M + g_i a flight, the g_i adding to zero and all flying "
            "(g_i > -M/(n + 1)), traffic is that of equal carriers and the index is "
            "1/n + (n + 1)^2 G_2/(n M)^2: the game's formula at that index understates congestion "
            "delay by delta M (n HHI_a - 1)/((beta + theta)(n + 1)(1 + HHI_a)), which is positive "
            "when the carriers differ and rises with the index at a given n",
            NOT_THERE,
            lambda: (
                _equal(air["F"], u.airport_stage()["F_cournot"])
                and _equal(air["f"], (g_i + M / (n + 1)) / b)
                and _equal(air["HHI"], 1 / n + (n + 1) ** 2 * G_2 / (n * M) ** 2)
                and named(2)
                and named(3)
                and _equal(understated, index_gap.subs(HHI_a, air["HHI"]))
                and _positive(understated)
                and _positive(sp.diff(index_gap, HHI_a))
            ),
            "the game's formula stays exact when the index replaces 1/n",
            lambda: _equal(understated, 0),
        ),
        Check(
            "D1-carrier",
            EXTENSION,
            "proposition",
            "A carrier's delay less the delay of the route's average passenger is "
            "phi sigma omega (w_j - HHI_r)/k: the dividing line is the index, not the equal share, "
            "so a carrier with a share between 1/m and HHI_r is later than the average carrier and "
            "earlier than the average passenger (shares 3/5, 7/20 and 1/20: the second)",
            NOT_THERE,
            lambda: (
                _equal(per_carrier, KEPT * (w_j - HHI_r) / k)
                and bool(sp.Rational(1, 3) < shares[1] < index)
                and _positive(-per_carrier.subs(middle))
                and _positive((route["simple_mean_effort"] - route["effort"]).subs(middle))
            ),
            "the dividing line is the equal share 1/m",
            lambda: _equal(per_carrier, KEPT * (w_j - 1 / m) / k),
        ),
        Check(
            "D1-inequality",
            EXTENSION,
            "proposition",
            "If the n carriers of D1-airport-gap have on the route the shares they have at the "
            "airport, inequality at a given n and M raises the delay of the average passenger by "
            "phi sigma omega (n + 1)^2/(k (n M)^2) for each unit of G_2: traffic does not move and "
            "effort falls, while all fly",
            NOT_THERE,
            lambda: (
                _equal(sp.diff(tied, G_2), rate)
                and _positive(sp.diff(tied, G_2))
                and sp.diff(air["F"], G_2) == 0
                and _equal(tied.subs(G_2, 0), u.delay(1 / n, 1 / n))
            ),
            "inequality also cuts congestion, so its effect has the open sign of S23-either-sign",
            lambda: _equal(
                sp.diff(tied, G_2),
                (n + 1) ** 2 / (n * M) ** 2 * (KEPT / k - delta * M / (b * (1 + air["HHI"]) ** 2)),
            ),
        ),
        Check(
            "D1-exit",
            EXTENSION,
            "proposition",
            "With two carriers worth M + g and M - g a flight, each free not to fly, the weaker "
            "one stops at g = M/3; up to there traffic is 2 M/(3 (beta + theta)) and past it "
            "(M + g)/(2 (beta + theta)), with no jump: a single carrier reached through inequality "
            "never has less congestion than the two equal ones, while the game's own single "
            "carrier has less",
            NOT_THERE,
            lambda: (
                _equal(out["weaker"], (M / 3 - g) / b)
                and _equal(out["F_both"], 2 * M / (3 * b))
                and _equal(out["F_alone"], (M + g) / (2 * b))
                and _equal(out["F_alone"].subs(g, M / 3), out["F_both"])
                and _positive(-out["first_flight_weaker"].subs(past))
                and _positive(out["first_flight_stronger"])
                and _positive(out["first_flight_at_all"])
                and bool(out["second_order"].is_negative)
                and _positive((out["F_alone"] - out["F_both"]).subs(past))
                and _positive(out["F_both"] - u.traffic(1))
            ),
            "once the weaker carrier has left, congestion is lower than with two equal carriers",
            lambda: _positive((out["F_both"] - out["F_alone"]).subs(past)),
        ),
    )


def _d2() -> tuple[Check, ...]:
    by_quantity, by_price = margins()["quantities"], margins()["prices"]
    gain = effort_at(mu_next, m + 1) - effort_at(mu_m, m)
    front = phi * sigma * m / (k * (m + 1))
    gain_q, gain_p = entry_gain("quantities"), entry_gain("prices")
    ahead_q, ahead_p = ahead_of_two("quantities"), ahead_of_two("prices")
    lower = by_quantity - by_price
    as_prices = {gamma: gamma / (1 - gamma)}
    several = {m: 1 + _j}
    below_one = {gamma: 1 / (1 + _w)}
    # The example of D2-peak and D2-duopoly: gamma = 2/5.
    example = {gamma: sp.Rational(2, 5)}
    turn = TURN["quantities"]

    return (
        Check(
            "D2-ratio",
            EXTENSION,
            "proposition",
            "If a retained passenger is worth the margin mu_m that competition among the m "
            "carriers of a route leaves, one more carrier raises effort, and lowers delay, exactly "
            "when the margin after its entry is more than 1 - H_r^2 of the margin before it, "
            "H_r = 1/m: the gain in effort is phi sigma m (mu_{m+1} - (1 - 1/m^2) mu_m)/(k (m + 1)). "
            "Whatever the margins, a route with two carriers or more makes more effort than a "
            "single carrier, by phi sigma mu_m (1 - H_r)/k; with mu_m = omega the game of chapter 9 "
            "returns",
            NOT_THERE,
            lambda: (
                _equal(gain, front * (mu_next - mu_m * (1 - 1 / m**2)))
                and _equal(effort_at(omega), u.route_stage()["effort_m"])
                and _equal(effort_at(mu_m, 1), v / k)
                and _equal(effort_at(mu_m) - v / k, phi * sigma * mu_m * (1 - 1 / m) / k)
                and _positive((effort_at(mu_m) - v / k).subs(several))
                and _positive(gain.subs({mu_next: omega, mu_m: omega}))
            ),
            "entry can absorb a loss of margin of 1/m: the critical ratio is 1 - H_r",
            lambda: _equal(gain, front * (mu_next - mu_m * (1 - 1 / m))),
        ),
        Check(
            "D2-forms",
            EXTENSION,
            "proposition",
            "With linear demands p_j = c + S_0 - q_j - gamma Q_j and m carriers, the margin is "
            "S_0/(2 + gamma (m - 1)) when carriers choose quantities and "
            "S_0 (1 - gamma)/(2 + gamma (m - 3)) when they choose fares: the second is the first "
            "with gamma/(1 - gamma) in the place of gamma, so every threshold in quantities becomes "
            "one in prices by that replacement. At the same gamma below one and with two carriers "
            "or more the price margin is the lower one, by "
            "S_0 gamma^2 (m - 1)/((2 + gamma (m - 1))(2 + gamma (m - 3))); with one carrier the two "
            "are equal",
            NOT_THERE,
            lambda: (
                _equal(by_quantity, S_0 / (2 + gamma * (m - 1)))
                and _equal(by_price, S_0 * (1 - gamma) / (2 + gamma * (m - 3)))
                and all(demand_by_name(count) for count in (2, 3, 4))
                and _equal(by_price, by_quantity.subs(as_prices))
                and _equal(
                    lower,
                    S_0 * gamma**2 * (m - 1) / ((2 + gamma * (m - 1)) * (2 + gamma * (m - 3))),
                )
                and _positive(lower.subs(several).subs(below_one))
                and _equal(lower.subs(m, 1), 0)
            ),
            "the form of competition does not move the margin: at the same gamma the two are equal",
            lambda: _equal(by_price, by_quantity),
        ),
        Check(
            "D2-peak",
            EXTENSION,
            "proposition",
            "Under quantities the gain in effort from one more carrier has the sign of "
            "2 - gamma m (m - 1), which falls from 2 at m = 1 and crosses zero once, at "
            "m = (1 + sqrt(1 + 8/gamma))/2: entry lowers delay below that number of carriers and "
            "raises it above, so delay is lowest at the first whole number at or above it. Under "
            "prices the number is (1 + sqrt(8/gamma - 7))/2, a lower one. With gamma = 2/5 the "
            "third carrier lowers delay and the fourth raises it, although effort read as a smooth "
            "function of m peaks past three, at 1 + sqrt(2/gamma). At gamma = 1 the route factor is "
            "H_r (1 - H_r)/(1 + H_r), the case of V-erosion",
            NOT_THERE,
            lambda: (
                _equal(
                    gain_q,
                    phi
                    * sigma
                    * S_0
                    * turn
                    / (k * m * (m + 1) * (2 + gamma * (m - 1)) * (2 + gamma * m)),
                )
                and _equal(turn.subs(m, CRITICAL["quantities"]), 0)
                and _equal(turn.subs(m, 1), 2)
                and _positive(-sp.diff(turn, m).subs(several))
                and _equal(gain_p, gain_q.subs(as_prices))
                and _equal(TURN["prices"].subs(m, CRITICAL["prices"]), 0)
                and _positive(
                    (2 * CRITICAL["quantities"] - 1) ** 2 - (2 * CRITICAL["prices"] - 1) ** 2
                )
                and _equal(sp.diff(effort_at(by_quantity), m).subs(m, SMOOTH_PEAK), 0)
                and bool(turn.subs(example).subs(m, 2) > 0)
                and bool(turn.subs(example).subs(m, 3) < 0)
                and bool(SMOOTH_PEAK.subs(example) > 3)
                and _equal(
                    (effort_at(by_quantity) - v / k).subs({gamma: 1, m: 1 / H_r}),
                    phi * sigma * S_0 * H_r * (1 - H_r) / (k * (1 + H_r)),
                )
            ),
            "the critical number of carriers is the peak of effort with m read as continuous, "
            "1 + sqrt(2/gamma)",
            lambda: _equal(turn.subs(m, SMOOTH_PEAK), 0),
        ),
        Check(
            "D2-duopoly",
            EXTENSION,
            "proposition",
            "Under quantities a route with m carriers makes more effort than a route with two "
            "exactly when gamma < 2/(m - 1): the difference is "
            "phi sigma S_0 (m - 2)(2 - gamma (m - 1))/(2 k m (2 + gamma)(2 + gamma (m - 1))). Under "
            "prices the condition is gamma < 2/(m + 1). Three carriers under quantities are never "
            "behind two, and level with them only at gamma = 1. A carrier whose own entry raises "
            "delay can therefore leave the route with less delay than two carriers have: "
            "gamma = 2/5 and four carriers",
            NOT_THERE,
            lambda: (
                _equal(
                    ahead_q,
                    phi
                    * sigma
                    * S_0
                    * (m - 2)
                    * (2 - gamma * (m - 1))
                    / (2 * k * m * (2 + gamma) * (2 + gamma * (m - 1))),
                )
                and _equal(ahead_q.subs(gamma, 2 / (m - 1)), 0)
                and _equal(ahead_p, ahead_q.subs(as_prices))
                and _equal(ahead_p.subs(gamma, 2 / (m + 1)), 0)
                and _positive(ahead_q.subs(m, 3).subs(below_one))
                and _equal(ahead_q.subs({m: 3, gamma: 1}), 0)
                and bool(turn.subs(example).subs(m, 3) < 0)
                and _positive(ahead_q.subs(example).subs(m, 4))
            ),
            "a route is ahead of two carriers only while one more carrier would still lower "
            "delay: the critical gamma is 2/(m (m - 1))",
            lambda: _equal(ahead_q.subs(gamma, 2 / (m * (m - 1))), 0),
        ),
    )


def _d3() -> tuple[Check, ...]:
    small, net = two_small_airports(), route_on_two_airports()
    ratio = sp.simplify(sp.diff(small["delay"], H_A) / sp.diff(small["delay"], H_B))
    cost = beta + theta_A + theta_B
    s_a, s_b = net["s_A"], net["s_B"]
    gap = s_a - s_b
    # A carrier of the route flies less than all of an endpoint's other flights.
    few_at_a, few_at_b = {x_A: 1 / (m * (1 + _z))}, {x_B: 1 / (m * (1 + _w))}
    by_share = sp.diff(net["F_R"], x_A)
    by_others = sp.diff(net["F_R"], L_A)
    s_a_by_share = sp.diff(s_a, x_A) + sp.diff(s_a, F_R) * by_share
    s_a_by_others = sp.diff(s_a, L_A) + sp.diff(s_a, F_R) * by_others
    delay_by_others = sp.diff(net["delay"], L_A)
    short = short_on_the_larger()
    turns_at = -a_1 * V_max / a_2
    positive = sp.Symbol("C_pos", positive=True)

    return (
        Check(
            "D3-margin",
            EXTENSION,
            "proposition",
            "On a route between airports A and B, each the airport of chapter 9 with its own "
            "value and concentration and the route a negligible part of both, delay is "
            "delta_A F_A + delta_B F_B - e and falls with either concentration. A small change in "
            "H_A moves it delta_A M_A (1 + H_B)^2/(delta_B M_B (1 + H_A)^2) times what the same "
            "change in H_B does. With delta M equal at the two endpoints that is "
            "((1 + H_B)/(1 + H_A))^2: the less concentrated endpoint moves delay more at the "
            "margin. With delta_B = 0 the delay equation of chapter 9 returns",
            NOT_THERE,
            lambda: (
                _equal(ratio, delta_A * M_A * (1 + H_B) ** 2 / (delta_B * M_B * (1 + H_A) ** 2))
                and _positive(-sp.diff(small["delay"], H_A))
                and _positive(-sp.diff(small["delay"], H_B))
                and _positive((1 - ratio).subs({delta_A: delta_B * M_B / M_A, H_A: H_B + _j}))
                and _equal(
                    small["delay"].subs({delta_B: 0, delta_A: delta, M_A: M, H_A: H_a}), u.delay()
                )
            ),
            "the two effects stand in the ratio of the congestion delay each endpoint adds, "
            "delta_A F_A/(delta_B F_B)",
            lambda: _equal(ratio, delta_A * small["F_A"] / (delta_B * small["F_B"])),
        ),
        Check(
            "D3-switch",
            EXTENSION,
            "proposition",
            "When the m carriers of a route also fly the shares x_A and x_B of the other flights "
            "L_A > L_B of its two airports, route traffic is "
            "F_R = m (M - theta_A L_A (1 + x_A) - theta_B L_B (1 + x_B))/((m + 1)(beta + theta_A + theta_B)). "
            "A carrier's share of traffic is larger at B while x_A - x_B is below "
            "F_R (L_A - L_B)(1/m - x_B)/(L_A F_B), and larger at A above it; there is one such "
            "switch as x_A rises from x_B to 1/m. Delay falls as x_A rises, throughout. Before the "
            "switch the larger of the two shares is B's, and it falls together with delay; after "
            "it the larger is A's, and it rises as delay falls. The share flown at A moves delay "
            "theta_A L_A/(theta_B L_B) times as much as the share flown at B",
            NOT_THERE,
            lambda: (
                _equal(
                    net["F_R"],
                    m
                    * (M - theta_A * L_A * (1 + x_A) - theta_B * L_B * (1 + x_B))
                    / ((m + 1) * cost),
                )
                and _equal(
                    net["F_R"].subs({theta_B: 0, L_A: 0, theta_A: theta}),
                    u.airport_stage()["F_cournot"].subs(n, m),
                )
                and _equal(gap, L_A * (x_A - x_B - net["switch"]) / (L_A + F_R))
                and _equal(by_share, -theta_A * L_A * m / ((m + 1) * cost))
                and _equal(sp.diff(net["delay"], x_A), (delta_A + delta_B) * by_share)
                and _equal(
                    sp.diff(net["delay"], x_A) / sp.diff(net["delay"], x_B),
                    theta_A * L_A / (theta_B * L_B),
                )
                and _positive(-sp.diff(net["delay"], x_A))
                and _positive(sp.diff(s_b, F_R).subs(few_at_b))
                and _positive(s_a_by_share.subs(few_at_a))
                and _positive(-gap.subs(x_A, x_B).subs(L_A, L_B + _j).subs(few_at_b))
                and _positive(gap.subs(x_A, 1 / m).subs(few_at_b))
            ),
            "the endpoint where the route's carriers fly the larger share of the other flights is "
            "the one where their share of traffic is larger, so the switch is at x_A = x_B",
            lambda: _equal(gap.subs(x_A, x_B), 0),
        ),
        Check(
            "D3-short",
            EXTENSION,
            "corollary",
            "Where delay is linear in the two endpoints' concentrations, "
            "d = a_1 H_max + a_2 H_min + u with both slopes negative, the slope on the larger one "
            "alone is a_1 + a_2 C/V_max. It is larger in size than a_1 when the two are positively "
            "correlated, and it changes sign only below C = -a_1 V_max/a_2, a negative covariance "
            "that no pair of concentrations has unless a_1/a_2 is below sd(H_min)/sd(H_max). A "
            "corollary of S5-short",
            NOT_THERE,
            lambda: (
                _equal(short, a_1 + a_2 * C_mm / V_max)
                and _equal(short.subs(C_mm, turns_at), 0)
                and bool(turns_at.is_negative)
                and bool(sp.diff(short, C_mm).is_negative)
                and bool((short.subs(C_mm, positive) - a_1).is_negative)
                and _equal(
                    turns_at.subs(V_max, sd_max**2) + sd_max * sd_min,
                    sd_max * (sd_min - a_1 / a_2 * sd_max),
                )
            ),
            "any negative covariance reverses the sign of the short slope: the threshold is zero",
            lambda: _equal(short.subs(C_mm, 0), 0),
        ),
        Check(
            "D3-mix",
            EXTENSION,
            "proposition",
            "With the shares x_A and x_B held, more other flights at A lower a route carrier's "
            "share of traffic at both endpoints and move delay by "
            "delta_A - (delta_A + delta_B) theta_A m (1 + x_A)/((m + 1)(beta + theta_A + theta_B)): "
            "what the flights add at A, less the route flights they displace at both. Delay rises "
            "whenever delta_A/delta_B = theta_A/theta_B and m x_A < 1. Routes that differ only in "
            "L_A then show delay falling as the larger share rises, although no carrier's share of "
            "the other flights differs",
            NOT_THERE,
            lambda: (
                _equal(by_others, -theta_A * m * (1 + x_A) / ((m + 1) * cost))
                and _equal(
                    delay_by_others,
                    delta_A - (delta_A + delta_B) * theta_A * m * (1 + x_A) / ((m + 1) * cost),
                )
                and _positive(-(sp.diff(s_b, F_R) * by_others).subs(few_at_b))
                and _positive(-s_a_by_others.subs(few_at_a))
                and _positive(
                    delay_by_others.subs({delta_A: _tau * theta_A, delta_B: _tau * theta_B}).subs(
                        few_at_a
                    )
                )
            ),
            "other flights at A add to the route's delay only what they add at A: the derivative "
            "is delta_A",
            lambda: _equal(delay_by_others, delta_A),
        ),
    )


def _d4() -> tuple[Check, ...]:
    free, capped, shock = early_counts(), on_time_only(), random_delay()
    pull = v + KEPT * (1 - H_r)
    in_h = {m: 1 / H_r}
    ratio = sp.simplify(
        sp.diff(free["measured"].subs(in_h), H_r) / sp.diff(free["lost"].subs(in_h), H_r)
    )
    absorbed = free["absorbed"].subs(in_h)
    lost_in_h_a = sp.diff(capped["lost"], D) * sp.diff(delta * u.traffic(), H_a)
    level, plain = cutoff(), 1 + (v - k * D) / KEPT
    # lambda below v, and congestion delay above or below lambda/k.
    cheap = {v: lam + _j}
    random_ratio = sp.simplify(shock["measured_in_H_r"] / shock["lost_in_H_r"])
    below_one = u._below_one

    return (
        Check(
            "D4-measure",
            EXTENSION,
            "proposition",
            "If a carrier can also lengthen the published flight time by p, at a cost "
            "kappa_p p^2/2 and a loss lambda p to the passenger (lambda < v), and an early flight "
            "is credited, route concentration raises measured delay 1 + k/kappa_p times as much as "
            "the time really lost: the published time is shorter on concentrated routes, and "
            "congestion moves both delays one for one",
            NOT_THERE,
            lambda: (
                _equal(ratio, 1 + k / kappa_p)
                and _equal(free["effort"].subs(in_h), pull / k)
                and _equal(free["buffer"].subs(in_h), (pull - lam) / kappa_p)
                and _positive(below_one(free["buffer"].subs(in_h).subs(cheap)))
                and _positive(-sp.diff(free["buffer"].subs(in_h), H_r))
                and sp.diff(free["effort"], D) == 0
                and sp.diff(free["buffer"], D) == 0
                and free["hessian"] == sp.diag(-k, -kappa_p)
                and sp.limit(ratio, kappa_p, sp.oo) == 1
            ),
            "the buffer moves no aircraft, so the two delays respond alike",
            lambda: _equal(ratio, 1),
        ),
        Check(
            "D4-airport",
            EXTENSION,
            "proposition",
            "With no credit beyond on time (e + p <= D) and congestion delay D between lambda/k "
            "and what the free choice of D4-measure absorbs, W/k + (W - lambda)/kappa_p with "
            "W = v + phi sigma omega (1 - H_r), measured delay is zero and airport concentration "
            "lowers the time really lost by k/(k + kappa_p) of its effect on D, all of it in the "
            "published time; below that range there is no buffer and no delay left, above it the "
            "whole effect is in both delays",
            NOT_THERE,
            lambda: (
                _equal(capped["effort"], (lam + kappa_p * D) / (k + kappa_p))
                and _equal(capped["buffer"], k * (D - lam / k) / (k + kappa_p))
                and _equal(capped["lost"], capped["buffer"])
                and _equal(capped["mu"].subs(in_h), k * kappa_p * (absorbed - D) / (k + kappa_p))
                and _equal(capped["nu_without_buffer"], lam - k * D)
                and _equal(capped["mu_without_buffer"].subs(in_h), pull - k * D)
                and _equal(sp.diff(capped["lost"], D), k / (k + kappa_p))
                and _equal(sp.diff(capped["buffer"], D), k / (k + kappa_p))
                and _equal(lost_in_h_a, -k * delta * u.traffic() / ((k + kappa_p) * (1 + H_a)))
                and sp.diff(free["lost"], D) == 1
                and sp.diff(free["measured"], D) == 1
            ),
            "measured delay is zero at any airport concentration, so the time lost does not move",
            lambda: _equal(lost_in_h_a, 0),
        ),
        Check(
            "D4-cutoff",
            EXTENSION,
            "proposition",
            "With no credit beyond on time and k D > lambda, route concentration moves no delay "
            "and no published time at or below "
            "H_r = 1 + (v - k (lambda + kappa_p D)/(k + kappa_p))/(phi sigma omega), a level that "
            "exceeds 1 as D falls to lambda/k and is negative for D above "
            "(k + kappa_p)(v + phi sigma omega)/(k kappa_p), and moves them at the rates of "
            "D4-measure above it; "
            "the buffer raises that level by k (k D - lambda)/((k + kappa_p) phi sigma omega), and "
            "with k D <= lambda no route shows the effect",
            NOT_THERE,
            lambda: (
                _equal(level, 1 + (v - k * (lam + kappa_p * D) / (k + kappa_p)) / KEPT)
                and _equal(level - plain, k * (k * D - lam) / ((k + kappa_p) * KEPT))
                and _positive((level - plain).subs(D, (lam + _j) / k))
                and _equal(sp.diff(level, lam), -k / ((k + kappa_p) * KEPT))
                and _positive((level - 1).subs({D: lam / k, v: lam + _j}))
                and _positive(-level.subs(D, (k + kappa_p) * (v + KEPT + _j) / (k * kappa_p)))
                and _positive(-sp.diff(absorbed, H_r))
                and sp.diff(capped["effort"], m) == 0
                and sp.diff(capped["buffer"], m) == 0
                and _equal(sp.limit(level, kappa_p, sp.oo), plain)
                and _positive(
                    below_one(capped["mu_without_buffer"].subs(in_h)).subs(
                        {v: lam + _j, D: lam / (k * (1 + _w))}
                    )
                )
            ),
            "the buffer leaves the level where the game's effort alone removes the delay",
            lambda: _equal(level, plain),
        ),
        Check(
            "D4-random",
            EXTENSION,
            "proposition",
            "If delay also has a random part with a positive density at the published time, an "
            "early flight earns no credit and the buffer is positive (k e > lambda), both delays "
            "rise with route concentration and with congestion, and the factor of D4-measure is "
            "multiplied by the probability that a flight is recorded late, k e/W: route "
            "concentration shows more in measured delay than in time lost only if that "
            "probability exceeds kappa_p/(k + kappa_p)",
            NOT_THERE,
            lambda: (
                _equal(shock["condition_effort"], pull * S_late - k * e)
                and _equal(shock["S_late"], k * e / pull)
                and _equal(shock["buffer"], (k * e - lam) / kappa_p)
                and _equal(random_ratio, (1 + k / kappa_p) * S_late)
                and _equal(random_ratio - 1, (S_late * (k + kappa_p) - kappa_p) / kappa_p)
                and _positive(below_one(shock["lost_in_H_r"]))
                and _positive(below_one(shock["measured_in_H_r"]))
                and _positive(below_one(shock["measured_in_D"]))
                and _positive(below_one(shock["lost_in_D"] - k / (k + kappa_p)))
                and _positive(below_one(1 - shock["lost_in_D"]))
                and _positive(below_one(shock["hessian"].det()))
                and _positive(below_one(-shock["hessian"][0, 0]))
                and _equal(random_ratio.subs(S_late, 1), 1 + k / kappa_p)
            ),
            "a random delay only smooths the limit: the factor of D4-measure is unchanged",
            lambda: _equal(random_ratio, 1 + k / kappa_p),
        ),
    )


def _d5() -> tuple[Check, ...]:
    air, route, entry = airport_again(), route_again(), entry_again()
    share = KEPT * (m - 1) / m
    slope = sp.simplify(sp.diff(-route["hold"].subs(m, 1 / H_r), H_r))
    extra = steeper_by()
    held = (1 + H_a) ** 2 - rho * (1 - H_a) ** 2
    change = delta * M / b * entry["traffic_gain"] - entry["effort_gain"]
    at_half = sp.factor(sp.simplify(entry["traffic_gain"].subs(rho, HALF)))
    low, high = 3 - 2 * sp.sqrt(2), 2 - sp.sqrt(3)

    return (
        Check(
            "D5-route",
            EXTENSION,
            "proposition",
            "If the route stage is repeated and carriers hold the lowest common effort that no "
            "one gains by leaving, with the one-period effort for ever after, that effort is "
            "(v + (1 - 2 rho) phi sigma omega (1 - H_r))/k for rho below 1/2 and v/k from 1/2 on: "
            "delay rises with H_r at 1 - 2 rho of the one-period rate, and the patience that "
            "removes the route effect is the same for any number of carriers",
            NOT_THERE,
            lambda: (
                route["reply_moves_with_rivals"] == 0
                and _equal(route["hold"], (v + (1 - 2 * rho) * share) / k)
                and _equal(route["leading"], -k / 2)
                and _equal(route["hold"] - route["joint"], (1 - 2 * rho) * share / k)
                and _equal(route["slack_at_joint"], (2 * rho - 1) * share**2 / (2 * k))
                and _equal(route["hold"].subs(rho, 0), route["nash"])
                and _equal(route["nash"], u.route_stage()["effort_m"])
                and _equal(route["joint"], v / k)
                and _equal(slope, KEPT * (1 - 2 * rho) / k)
            ),
            "patience scales the route effect by 1 - rho, so it lasts for any rho below one",
            lambda: _equal(slope, KEPT * (1 - rho) / k),
        ),
        Check(
            "D5-airport",
            EXTENSION,
            "proposition",
            "If the airport stage is repeated in the same way, the carriers hold the joint optimum "
            "from rho = (1 + H_a)^2/(1 + 6 H_a + H_a^2) on and the airport effect is gone; below "
            "it delay falls with H_a faster than in one period if and only if "
            "rho < (1 + H_a)^2 (1 - 4 H_a + H_a^2)/((1 - H_a)^2 (1 + H_a^2)): up to "
            "H_a = 3 - 2 sqrt(2) (six carriers or more) patience always steepens the effect, from "
            "there to 2 - sqrt(3) (four or five) it steepens and then weakens it, and beyond "
            "(two or three) any patience weakens it",
            NOT_THERE,
            lambda: (
                _equal(air["leading"], -b * ((n + 1) ** 2 - rho * (n - 1) ** 2) / 4)
                and _positive(-_patient(air["leading"]))
                and _equal(
                    air["unit"],
                    n
                    * ((1 - rho) * (n + 1) ** 2 + 4 * rho)
                    / ((n + 1) * ((n + 1) ** 2 - rho * (n - 1) ** 2)),
                )
                and _equal(air["hold"].subs(rho, 0), air["nash"])
                and _equal(n * air["nash"], u.airport_stage()["F_cournot"])
                and _equal(air["full"].subs(n, 1 / H_a), FULL)
                and _equal(air["hold"].subs(rho, air["full"]), air["joint"])
                and _equal(air["slack_at_joint"], air["temptation"] * (rho - air["full"]))
                and _positive(air["temptation"].subs(n, 1 + _j))
                and _positive(_patient((air["nash"] - air["hold"]).subs(n, 1 + _j)))
                and sp.simplify(sp.diff(n * air["joint"], n)) == 0
                and _equal(
                    extra,
                    4
                    * M
                    * delta
                    * rho
                    * (1 - H_a) ** 2
                    * (1 + H_a**2)
                    * (rho - SWITCH)
                    / (b * (1 + H_a) ** 2 * held**2),
                )
                and _equal(
                    SWITCH - FULL,
                    4
                    * H_a
                    * (1 + H_a) ** 2
                    * (1 - 6 * H_a + H_a**2)
                    / ((1 - H_a) ** 2 * (1 + H_a**2) * (1 + 6 * H_a + H_a**2)),
                )
                and _equal((1 - 6 * H_a + H_a**2).subs(H_a, low), 0)
                and _equal((1 - 4 * H_a + H_a**2).subs(H_a, high), 0)
                and bool(sp.Rational(1, 6) < low < sp.Rational(1, 5))
                and bool(sp.Rational(1, 4) < high < sp.Rational(1, 3))
            ),
            "patience steepens the airport effect at any concentration (two carriers, rho = 1/4)",
            lambda: _positive(-extra.subs({H_a: HALF, rho: sp.Rational(1, 4)})),
        ),
        Check(
            "D5-entry",
            EXTENSION,
            "proposition",
            "With one more symmetric carrier at the airport and on the route, both stages "
            "repeated and rho up to 1/2, delay changes by delta M/(beta + theta) times the gain in "
            "the traffic that just holds, less phi sigma omega (1 - 2 rho)/(k m (m + 1)); at "
            "rho = 1/2 the second term is zero and the first positive for any number of carriers: "
            "there entry raises delay, where in one period its sign is open",
            NOT_THERE,
            lambda: (
                _equal(entry["effort_gain"], KEPT * (1 - 2 * rho) / (k * m * (m + 1)))
                and _equal(
                    change.subs(rho, 0),
                    u.delay(1 / (n + 1), 1 / (m + 1)) - u.delay(1 / n, 1 / m),
                )
                and _equal(air["unit"].subs(n, 1), HALF)
                and _equal(route["hold"].subs(m, 1), v / k)
                and _equal(FULL.subs(H_a, 1 / n) - HALF, (n - 1) ** 2 / (2 * (n**2 + 6 * n + 1)))
                and _positive(at_half.subs(n, 1))
                and _positive(sp.factor(sp.expand(at_half.subs(n, 1 + _j))))
            ),
            "patience acts on traffic alone: the effort side of entry is the one-period one",
            lambda: _equal(entry["effort_gain"], KEPT / (k * m * (m + 1))),
        ),
    )


CHECKS: tuple[Check, ...] = (*_d1(), *_d2(), *_d3(), *_d4(), *_d5())

#: Where each check comes from in the archive ``discussions/2026-12-22``: the
#: session, and the statement of its final sheet (``stage2/sheets/s<n>_reviser.json``).
#: The label algebra gave that statement is in ``stage2/ledger_s<n>.json``.
SOURCES: dict[str, tuple[int, str]] = {
    "D1-route-index": (1, "F1"),
    "D1-airport-gap": (1, "F1"),
    "D1-carrier": (1, "F2"),
    "D1-inequality": (1, "F3"),
    "D1-exit": (1, "F4"),
    "D2-ratio": (2, "F1"),
    "D2-forms": (2, "F2"),
    "D2-peak": (2, "F3"),
    "D2-duopoly": (2, "F4"),
    "D3-margin": (3, "F1"),
    "D3-switch": (3, "F2"),
    "D3-short": (3, "F3"),
    "D3-mix": (3, "F4"),
    "D4-measure": (4, "F1"),
    "D4-airport": (4, "F2"),
    "D4-cutoff": (4, "F3"),
    "D4-random": (4, "F4"),
    "D5-route": (5, "F1"),
    "D5-airport": (5, "F2"),
    "D5-entry": (5, "F4"),
}


def verify() -> list[dict[str, Any]]:
    """Every check and its control, in the form of ``unified.verify``."""
    return u.verify(CHECKS)


def derived() -> dict[str, sp.Expr]:
    """The closed forms the appendix quotes, by name."""
    air, route, out = unequal_airport(), unequal_route(), exit_of_the_weaker()
    free, capped, shock = early_counts(), on_time_only(), random_delay()
    effort = route_again()
    in_h = {m: 1 / H_r}
    small, net = two_small_airports(), route_on_two_airports()
    return {
        "D1.traffic": air["F"],
        "D1.share": air["share"],
        "D1.HHI_a": air["HHI"],
        "D1.effort_of_a_carrier": route["effort"],
        "D1.mean_effort": route["mean_effort"],
        "D1.traffic_past_the_exit": out["F_alone"],
        "D2.margin_quantities": margins()["quantities"],
        "D2.margin_prices": margins()["prices"],
        "D2.effort_at_a_margin": effort_at(mu_m),
        "D2.critical_number_quantities": CRITICAL["quantities"],
        "D2.critical_number_prices": CRITICAL["prices"],
        "D2.ahead_of_two_carriers": sp.factor(ahead_of_two("quantities")),
        "D3.relative_effect": sp.simplify(
            sp.diff(small["delay"], H_A) / sp.diff(small["delay"], H_B)
        ),
        "D3.route_traffic": net["F_R"],
        "D3.switch": net["switch"],
        "D3.delay_by_other_flights": sp.simplify(sp.diff(net["delay"], L_A)),
        "D3.slope_on_the_larger_alone": short_on_the_larger(),
        "D4.effort": sp.simplify(free["effort"].subs(in_h)),
        "D4.buffer": sp.simplify(free["buffer"].subs(in_h)),
        "D4.effort_on_time_only": capped["effort"],
        "D4.buffer_on_time_only": capped["buffer"],
        "D4.cutoff": cutoff(),
        "D4.late_probability": shock["S_late"],
        "D4.lost_in_D_random": sp.factor(shock["lost_in_D"]),
        "D5.effort_that_holds": sp.simplify(effort["hold"].subs(in_h)),
        "D5.traffic_that_holds": sp.factor(held_traffic()),
        "D5.full_coordination": FULL,
        "D5.switch": SWITCH,
    }


def expressions() -> dict[str, str]:
    """:func:`derived`, as sympy prints it."""
    return {key: str(expr) for key, expr in derived().items()}


# --------------------------------------------------------------- assumptions
ASSUMPTIONS: tuple[Assumption, ...] = (
    Assumption(
        "D1.1",
        "At the airport carrier i is worth M + g_i a flight; the g_i add to zero, so the mean "
        "value M is held fixed, and beta and theta are common. Carriers choose flights at the "
        "same time and all fly, unless a check says otherwise.",
        "this extension; chapter 9 has the case of two carriers (X-unequal)",
    ),
    Assumption(
        "D1.2",
        "On the route passenger shares w_j are given and positive, v and k are common, and a "
        "passenger who meets a delay redistributes in proportion to the shares.",
        "this extension; with equal shares it is assumption G4 of chapter 9",
    ),
    Assumption(
        "D1.3",
        "D1-inequality takes the same carriers at both levels, with the same shares. No stage "
        "of the game chooses passenger shares.",
        "this extension",
    ),
    Assumption(
        "D2.1",
        "A retained passenger is worth the margin the carrier earns on a passenger, mu_m with "
        "m carriers, in the place of omega. A carrier takes the margin as given when it chooses "
        "effort, and the rest of the route stage is that of chapter 9. Airport traffic is held "
        "fixed.",
        "this extension; chapter 9 holds omega fixed and says so (its section 9)",
    ),
    Assumption(
        "D2.2",
        "For D2-forms, D2-peak and D2-duopoly the margin comes from linear symmetric demands "
        "p_j = c + S_0 - q_j - gamma Q_j with a common unit cost c. Carriers choose quantities, "
        "gamma in (0, 1], or fares, gamma in (0, 1), at the same time.",
        "this extension; the demand system of Singh and Vives (1984), with m carriers",
    ),
    Assumption(
        "D2.3",
        "The number of carriers is whole where a statement is about entry, and is treated as "
        "continuous only to locate where a sign turns.",
        "this extension",
    ),
    Assumption(
        "D3.1",
        "A flight on a route between airports A and B is delayed at both: "
        "d = delta_A F_A + delta_B F_B - e. Effort is that of chapter 9 and does not depend on "
        "the airports.",
        "this extension; the article takes the more concentrated endpoint (Section 3.3, p. 45)",
    ),
    Assumption(
        "D3.2",
        "D3-margin: each endpoint is the airport stage of chapter 9 with its own value and "
        "concentration and common beta and theta, and the route is a negligible part of both. "
        "Concentrations are treated as continuous and the changes are small.",
        "this extension",
    ),
    Assumption(
        "D3.3",
        "D3-switch and D3-mix: m symmetric carriers choose the flights of the route. Each also "
        "flies the share x_A of the other flights L_A at A and x_B of L_B at B, with m x_A <= 1 "
        "and m x_B <= 1. The other flights and their fares are given, each bears the congestion "
        "cost of its airport, and the route is flown (F_R > 0). A carrier's share of an "
        "endpoint's traffic stands for concentration there.",
        "this extension; Brueckner (2005) was read in abstract only, and nothing is compared with it",
    ),
    Assumption(
        "D3.4",
        "D3-short takes the linear form as given, with u uncorrelated with both concentrations. "
        "D3-mix is the reason the form is not assumed where the route weighs on its airports.",
        "this extension",
    ),
    Assumption(
        "D4.1",
        "A carrier chooses effort e and a buffer p, the time added to the published flight "
        "time. Delay is measured against the published time. The buffer costs kappa_p p^2/2 a "
        "passenger and the passenger gives up lambda p for the longer trip, with lambda < v. "
        "Passengers compare carriers by measured delay.",
        "this extension; the article names the limit of its measure (Section 3.3, p. 46)",
    ),
    Assumption(
        "D4.2",
        "Congestion delay D is given at the route stage and does not depend on H_r. Flights and "
        "fares do not respond to the published time.",
        "this extension",
    ),
    Assumption(
        "D4.3",
        "D4-random: realised delay is D plus a shock whose distribution does not depend on D, "
        "e, p or H_r; effort and buffer are chosen before the shock, and passengers respond to "
        "expected measured delay. The check is for a choice with a positive buffer.",
        "this extension; Brueckner, Czerny and Gaggero (2021) model buffers with a shock",
    ),
    Assumption(
        "D5.1",
        "A stage is repeated for ever, a carrier weighs the next period by rho in (0, 1), and "
        "the carriers of a stage hold one common action. A carrier that leaves it earns its "
        "best reply once and the one-period outcome ever after.",
        "this extension",
    ),
    Assumption(
        "D5.2",
        "Among the common actions that no one gains by leaving, the carriers hold the one "
        "they prefer: the fewest flights, the lowest effort. The airport and the route have "
        "separate agreements.",
        "this extension; a selection, not a result",
    ),
    Assumption(
        "D5.3",
        "H_a = 1/n and H_r = 1/m are treated as continuous, and an entrant is symmetric and "
        "joins both agreements at once.",
        "this extension",
    ),
)
