"""The figures of the theory layer, drawn with matplotlib in the SAPIANS style.

Figures 1-5 are the congestion-economics diagrams of the monograph's section
2, after Cohen and Coughlin (2003, *Federal Reserve Bank of St. Louis Review*
85, 9-25) and Cohen, Coughlin and Ott (2009, same journal, 91, 569-587).
Nothing is copied from either: each diagram is rebuilt from a few
piecewise-linear curves, so every labelled point, every welfare-loss triangle
and every toll is a number computed from the curve formulas and written to
``figures.json``. The curves are stylised, not calibrated.

Figures 6-11 show the model of section 4 and the bridge to the 2016 article:
the follower's reaction function, the tolls by market structure, the
comparative statics in cost curvature and demand slope, the low-cost entrant,
and the published OLS and 2SGMM coefficients with their 95% intervals. Their
numbers come from :mod:`theory.equilibrium` and :mod:`theory.bridge`, the
same functions that write ``model.json``.

Every figure carries an active title stating its finding and a subtitle with
the parameters (the SAPIANS convention, see :mod:`theory.sapians_style`).
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np

from airline_delays.theory import bridge as bridge_module
from airline_delays.theory import equilibrium
from airline_delays.theory.families import LinearCost, LinearDemand, Primitives, QuadraticCost
from airline_delays.theory.sapians_style import (
    COLORS,
    footnote,
    guide,
    insight_title,
    label_series,
    mark_point,
    new_figure,
    save,
)

Curve = Callable[[float], float]


def num(x: float, d: int = 1, sign: bool = False) -> str:
    """A number with a decimal point, comma thousands and an optional explicit sign."""
    return f"{x:{'+' if sign else ''},.{d}f}"


def short_num(x: float) -> str:
    """A short number without trailing zeros (0.005, 0.03, 0)."""
    return format(x, "g")


XLABEL = "Flights in the peak period (Q)"
YLABEL = "Price of a flight (P)"


# ------------------------------------------------------------------ curves
def cmgp(qc: float = 40.0, base: float = 30.0, slope: float = 0.5) -> Curve:
    """Private marginal cost: flat up to ``qc``, then rising."""
    return lambda q: base if q <= qc else base + slope * (q - qc)


def cmgs(qc: float = 40.0, base: float = 30.0, slope: float = 1.5) -> Curve:
    """Social marginal cost: coincides with the private one up to ``qc``, then rises faster."""
    return lambda q: base if q <= qc else base + slope * (q - qc)


def bmg(intercept: float = 100.0, slope: float = 1.0) -> Curve:
    """Marginal benefit (demand): ``intercept - slope Q``."""
    return lambda q: intercept - slope * q


def intersect(f: Curve, g: Curve, lo: float, hi: float) -> float:
    """``Q`` with ``f(Q) = g(Q)`` for two curves linear on ``[lo, hi]``."""
    a, b = f(lo) - g(lo), f(hi) - g(hi)
    if a == b:
        raise ValueError("parallel on the bracket")
    return lo + (hi - lo) * a / (a - b)


def _tri_area(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> float:
    return abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) / 2.0


def _pl(
    ax: Any,
    fn: Curve,
    qs: list[float],
    color: str,
    label: str,
    dy: float = 0.0,
    dashed: bool = False,
    dx: float = 4.0,
    ha: str = "left",
) -> None:
    ax.plot(
        qs,
        [fn(q) for q in qs],
        color=color,
        linestyle="--" if dashed else "-",
        linewidth=1.6 if not dashed else 1.3,
    )
    label_series(ax, qs[-1], fn(qs[-1]), label, color, dx=dx, dy=dy, ha=ha)


def _economics_axes(ax: Any, qmax: float = 100.0, pmax: float = 120.0) -> None:
    ax.set_xlim(0, qmax + 14)
    ax.set_ylim(0, pmax)
    ax.set_xlabel(XLABEL)
    ax.set_ylabel(YLABEL)
    ax.grid(False)


def _ticks(ax: Any, xt: dict[float, str] | None = None, yt: dict[float, str] | None = None) -> None:
    if xt:
        ax.set_xticks(list(xt.keys()), labels=list(xt.values()))
    if yt:
        ax.set_yticks(list(yt.keys()), labels=list(yt.values()))


# ----------------------------------------------------- figures 1-5, economics
def fig1() -> tuple[Any, dict[str, Any]]:
    qc = 40.0
    P, S, B = cmgp(qc), cmgs(qc), bmg()
    q_p, q_s = intersect(P, B, qc, 100.0), intersect(S, B, qc, 100.0)
    A, C, Bp, D = (q_p, P(q_p)), (q_s, S(q_s)), (q_p, S(q_p)), (q_p, S(q_s))
    pigou = S(q_s) - P(q_s)
    area = _tri_area(A, Bp, C)
    fig, ax = new_figure()
    _economics_axes(ax)
    _pl(ax, P, [0, qc, 100], COLORS["blue"], "PMC")
    _pl(ax, S, [qc, 92], COLORS["terracotta"], "SMC")
    _pl(ax, B, [0, 100], COLORS["sage"], "MB", dy=-8)
    ax.fill(
        [A[0], Bp[0], C[0]],
        [A[1], Bp[1], C[1]],
        color=COLORS["terracotta"],
        alpha=0.22,
        linewidth=0,
    )
    ax.annotate(
        f"loss ABC = {num(area, 0)}",
        xy=((A[0] + C[0]) / 2 + 2, (A[1] + Bp[1]) / 2),
        xytext=(28, 6),
        textcoords="offset points",
        fontsize=7.5,
        color=COLORS["terracotta"],
        arrowprops={"arrowstyle": "-", "color": COLORS["muted_light"], "lw": 0.7},
    )
    ax.plot(
        [q_s, q_s],
        [P(q_s), S(q_s)],
        color=COLORS["terracotta"],
        linewidth=2.4,
        solid_capstyle="butt",
        zorder=5,
    )
    ax.annotate(
        f"Pigouvian toll t* = {num(pigou, 0)}",
        xy=(q_s, (P(q_s) + S(q_s)) / 2),
        xytext=(-121, -31),
        textcoords="offset points",
        fontsize=7.5,
        color=COLORS["terracotta"],
        arrowprops={"arrowstyle": "-", "color": COLORS["muted_light"], "lw": 0.7},
    )
    for q, p in ((qc, P(qc)), (q_s, C[1]), (q_p, A[1])):
        guide(ax, q, p, to_x=True, to_y=q != qc)
    mark_point(ax, *A, "A", dx=5, dy=-11)
    mark_point(ax, *Bp, "B", dx=-3, dy=7)
    mark_point(ax, *C, "C", dx=-12, dy=4)
    mark_point(ax, *D, "D", dx=5, dy=-4)
    _ticks(ax, {qc: "$Q_c$", q_s: "$Q_S$", q_p: "$Q_P$"}, {A[1]: "$P_P$", C[1]: "$P_S$"})
    insight_title(
        ax,
        f"Without a toll, the market flies {num(q_p - q_s, 0)} flights beyond the optimum",
        f"Private marginal cost (PMC) flat up to $Q_c$ = {num(qc, 0)}, then with slope 0.5; social marginal cost (SMC) with slope 1.5; marginal benefit (MB) = 100 − Q. Stylised curves, not calibrated.",
    )
    footnote(
        fig,
        f"A = private equilibrium ({num(q_p, 0)}, {num(A[1], 0)}); C = social optimum ({num(q_s, 0)}, {num(C[1], 0)}). Segment AD in the text measures P_S − P_P = {num(C[1] - A[1], 0)}; the Pigouvian toll at Q_S measures {num(pigou, 0)}.",
    )
    payload = {
        "file": "figures/fig1_efficient_level.svg",
        "title": "Figure 1. The efficient level of congestion",
        "insight": f"Without a toll, the market flies {num(q_p - q_s, 0)} flights beyond the optimum",
        "curves": {
            "PMC": "30 for Q <= 40, 30 + 0.5 (Q - 40) beyond",
            "SMC": "30 + 1.5 (Q - 40) for Q >= 40",
            "MB": "100 - Q",
        },
        "points": {"A": A, "B": Bp, "C": C, "D": D},
        "quantities": {
            "Q_c": qc,
            "Q_P": q_p,
            "P_P": A[1],
            "Q_S": q_s,
            "P_S": C[1],
            "triangle_ABC_area": area,
            "toll_AD_equals_PS_minus_PP": C[1] - A[1],
            "toll_pigou_at_QS": pigou,
        },
        "note": "AD = P_S - P_P is what the monograph's text says; the Pigouvian toll t* = SMC(Q_S) - PMC(Q_S) coincides with it only when PMC is flat between Q_S and Q_P.",
    }
    return fig, payload


def _instrument_losses(smc_slope: float, qc: float = 40.0) -> tuple[float, float]:
    """Loss of the quota and of the toll, both set on MB = 100 - Q, when MB comes out at 115 - Q."""
    P, S = cmgp(qc), cmgs(qc, slope=smc_slope)
    E, R = bmg(100.0), bmg(115.0)
    q_q = intersect(S, E, qc, 100.0)
    t_e = S(q_q) - P(q_q)
    q_s = intersect(S, R, qc, 100.0)
    q_t = intersect(lambda q: P(q) + t_e, R, qc, 100.0)
    C = (q_s, S(q_s))
    quota = _tri_area((q_q, R(q_q)), (q_q, S(q_q)), C)
    toll = _tri_area(C, (q_t, S(q_t)), (q_t, R(q_t)))
    return quota, toll


def fig2() -> tuple[Any, dict[str, Any]]:
    qc = 40.0
    P, S = cmgp(qc), cmgs(qc)
    E, R = bmg(100.0), bmg(115.0)
    # What decides between the instruments is not SMC against MB. It is the
    # marginal external cost, SMC - PMC, against the net private marginal
    # benefit, MB - PMC: the toll loses less while the first is the flatter.
    slope_external = (S(qc + 1.0) - P(qc + 1.0)) - (S(qc) - P(qc))
    slope_net_private = (E(qc) - P(qc)) - (E(qc + 1.0) - P(qc + 1.0))
    counter_slope = 3.0
    counter_quota, counter_toll = _instrument_losses(counter_slope)
    q_q = intersect(S, E, qc, 100.0)
    t_e = S(q_q) - P(q_q)
    Pt: Curve = lambda q: P(q) + t_e
    q_s, q_t = intersect(S, R, qc, 100.0), intersect(Pt, R, qc, 100.0)
    C = (q_s, S(q_s))
    A_, B_ = (q_q, R(q_q)), (q_q, S(q_q))
    E_, F_ = (q_t, S(q_t)), (q_t, R(q_t))
    area_abc, area_cef = _tri_area(A_, B_, C), _tri_area(C, E_, F_)
    fig, ax = new_figure()
    _economics_axes(ax)
    _pl(ax, P, [0, qc, 100], COLORS["blue"], "PMC")
    _pl(ax, Pt, [qc, 100], COLORS["blue"], "PMC + t", dashed=True, dy=6)
    _pl(ax, S, [qc, 92], COLORS["terracotta"], "SMC")
    _pl(ax, E, [0, 100], COLORS["sage"], "expected MB", dy=-8)
    _pl(ax, R, [0, 100], COLORS["sage"], "realised MB", dashed=True, dy=6)
    ax.fill(
        [A_[0], B_[0], C[0]],
        [A_[1], B_[1], C[1]],
        color=COLORS["terracotta"],
        alpha=0.25,
        linewidth=0,
    )
    ax.fill(
        [C[0], E_[0], F_[0]], [C[1], E_[1], F_[1]], color=COLORS["blue"], alpha=0.25, linewidth=0
    )
    ax.annotate(
        f"quota: loss ABC = {num(area_abc, 0)}",
        xy=(q_q + 1.5, (A_[1] + B_[1]) / 2),
        xytext=(-31, 42),
        textcoords="offset points",
        fontsize=7.5,
        color=COLORS["terracotta"],
        arrowprops={"arrowstyle": "-", "color": COLORS["muted_light"], "lw": 0.7},
    )
    ax.annotate(
        f"toll: loss CEF = {num(area_cef, 0)}",
        xy=(q_t - 1.5, (E_[1] + F_[1]) / 2),
        xytext=(43, 20),
        textcoords="offset points",
        fontsize=7.5,
        color=COLORS["blue"],
        arrowprops={"arrowstyle": "-", "color": COLORS["muted_light"], "lw": 0.7},
    )
    for q, p in ((q_q, B_[1]), (q_s, C[1]), (q_t, F_[1])):
        guide(ax, q, p, to_x=True)
    mark_point(ax, *A_, "A", dx=-3, dy=7)
    mark_point(ax, *B_, "B", dx=4, dy=-12.5)
    mark_point(ax, *C, "C", dx=-3, dy=8)
    mark_point(ax, *E_, "E", dx=-3, dy=7)
    mark_point(ax, *F_, "F", dx=3, dy=-14)
    _ticks(ax, {q_q: "$Q_Q$", q_s: "$Q_S$", q_t: "$Q_T$"})
    insight_title(
        ax,
        f"When the benefit surprises, the toll loses less than the quota ({num(area_cef, 0)}\u00a0against\u00a0{num(area_abc, 0)})",
        f"The regulator sets the toll t = {num(t_e, 0)} or the quota $Q_Q$ = {num(q_q, 0)} on the expected marginal benefit (MB, 100\u00a0−\u00a0Q); the realised one is 115 − Q. Slopes: external cost {short_num(slope_external)}, net private benefit {short_num(slope_net_private)}.",
    )
    footnote(
        fig,
        f"C = optimum under the realised benefit ({num(q_s, 0)}, {num(C[1], 0)}). Toll: Q_T = {num(q_t, 0)}; quota: Q_Q\u00a0=\u00a0{num(q_q, 0)}. The toll wins while the external cost (SMC − PMC) is flatter than the net private benefit (MB − PMC).",
    )
    payload = {
        "file": "figures/fig2_uncertainty.svg",
        "title": "Figure 2. Marginal benefit under uncertainty",
        "insight": f"When the benefit surprises, the toll loses less than the quota ({num(area_cef, 0)} against {num(area_abc, 0)})",
        "curves": {
            "PMC": "as Figure 1",
            "SMC": "as Figure 1",
            "MB_E": "100 - Q (expected)",
            "MB_R": "115 - Q (realised)",
            "PMC + t": "PMC shifted up by the toll set on MB_E",
        },
        "points": {"A": A_, "B": B_, "C": C, "E": E_, "F": F_},
        "quantities": {
            "toll_set_on_expectations": t_e,
            "Q_Q_quota": q_q,
            "Q_S_efficient_under_MB_R": q_s,
            "P_S": C[1],
            "Q_T_under_the_toll": q_t,
            "triangle_ABC_area_quantity_regulation": area_abc,
            "triangle_CEF_area_price_regulation": area_cef,
            "slope_marginal_external_cost": slope_external,
            "slope_net_private_marginal_benefit": slope_net_private,
            "counter_example_SMC_slope": counter_slope,
            "counter_example_loss_quota": counter_quota,
            "counter_example_loss_toll": counter_toll,
        },
        "note": "The price instrument loses less, CEF < ABC, the case the monograph's text concludes with, because the marginal external cost (SMC - PMC) is flatter than the net private marginal benefit (MB - PMC). The slope of SMC against that of MB does not decide: the counter-example keeps |SMC'| > |MB'| and the quota wins.",
    }
    return fig, payload


def fig3() -> tuple[Any, dict[str, Any]]:
    qt, qtx = 40.0, 64.0
    P0, S0, P1, S1 = cmgp(qt), cmgs(qt), cmgp(qtx), cmgs(qtx)
    B = bmg()
    q_e0, q_e1, q_i = intersect(P0, B, qt, 100.0), intersect(P1, B, qtx, 100.0), 50.0
    fig, ax = new_figure()
    _economics_axes(ax)
    fig.subplots_adjust(bottom=0.25)
    _pl(ax, P0, [0, qt, 100], COLORS["blue"], "PMC before", dy=8)
    _pl(ax, S0, [qt, 80], COLORS["terracotta"], "SMC before")
    _pl(ax, P1, [0, qtx, 100], COLORS["blue"], "PMC after", dashed=True, dy=-8)
    _pl(ax, S1, [qtx, 100], COLORS["terracotta"], "SMC after", dashed=True)
    _pl(ax, B, [0, 100], COLORS["sage"], "elastic MB", dy=-8)
    ax.plot([q_i, q_i], [0, 100], color=COLORS["sage"], linestyle=":", linewidth=1.4)
    label_series(ax, q_i, 100, "inelastic demand", COLORS["sage"], dx=4, dy=0, va="bottom")
    for q, p in ((qt, P0(qt)), (qtx, P1(qtx)), (q_e0, B(q_e0)), (q_e1, B(q_e1))):
        guide(ax, q, p, to_x=True)
    mark_point(ax, q_e0, B(q_e0), "E", dx=2, dy=7)
    mark_point(ax, q_e1, B(q_e1), "E′", dx=-10, dy=-12)
    mark_point(ax, q_i, P0(q_i), "I", dx=5, dy=3)
    mark_point(ax, q_i, P1(q_i), "I′", dx=5, dy=-11)
    _ticks(ax, {qt: "$Q_T$", q_i: "$Q_I$", q_e0: "$Q_E$", qtx: "\n$Q_{TX}$", q_e1: "$Q_{E'}$"})
    insight_title(
        ax,
        "Expanding the airport only relieves congestion when demand does not respond to price",
        f"Curves shifted by {num(qtx - qt, 0)} flights: the threshold moves from $Q_T$ = {num(qt, 0)} to $Q_{{TX}}$ = {num(qtx, 0)}. Elastic demand MB = 100 − Q; inelastic demand fixed at $Q_I$ = {num(q_i, 0)}.",
    )
    footnote(
        fig,
        f"Elastic: the equilibrium moves from Q_E = {num(q_e0, 0)} to Q_E′ = {num(q_e1, 0)}, still beyond the new threshold. Inelastic: Q_I = {num(q_i, 0)} stays below Q_TX and the price falls from {num(P0(q_i), 0)} to {num(P1(q_i), 0)}.",
    )
    payload = {
        "file": "figures/fig3_expansion.svg",
        "title": "Figure 3. Social and private marginal cost before and after an expansion",
        "insight": "Expanding the airport only relieves congestion when demand does not respond to price",
        "curves": {
            "before": "PMC/SMC as Figure 1 with the congestion threshold at Q_T = 40",
            "after": "the same curves shifted right by 24 (threshold Q_TX = 64)",
            "MB": "100 - Q (elastic demand)",
            "inelastic demand": "vertical at Q_I = 50",
        },
        "points": {
            "E": (q_e0, B(q_e0)),
            "E'": (q_e1, B(q_e1)),
            "I": (q_i, P0(q_i)),
            "I'": (q_i, P1(q_i)),
        },
        "quantities": {
            "Q_T": qt,
            "Q_TX": qtx,
            "Q_E_before": q_e0,
            "Q_E_after": q_e1,
            "elastic_still_congested_after": q_e1 > qtx,
            "Q_I": q_i,
            "P_I_before": P0(q_i),
            "P_I_after": P1(q_i),
            "inelastic_uncongested_after": q_i < qtx,
        },
        "note": "Elastic demand: the equilibrium moves from Q_E to Q_E' and stays beyond the new threshold, so congestion persists. Inelastic demand: Q_I is below the new threshold, so the expansion removes congestion.",
    }
    return fig, payload


def fig4() -> tuple[Any, dict[str, Any]]:
    cmg = 30.0
    L, Sb = bmg(100.0), bmg(115.0)
    q0, q1 = intersect(L, lambda q: cmg, 0.0, 100.0), intersect(Sb, lambda q: cmg, 0.0, 100.0)
    subsidy = Sb(q1) - L(q1)
    fig, ax = new_figure()
    _economics_axes(ax)
    _pl(ax, lambda q: cmg, [0, 100], COLORS["blue"], "MC")
    _pl(ax, L, [0, 100], COLORS["sage"], "local MB", dy=-8)
    _pl(ax, Sb, [0, 100], COLORS["sage"], "social MB", dashed=True, dy=6)
    ax.plot(
        [q1, q1],
        [L(q1), Sb(q1)],
        color=COLORS["terracotta"],
        linewidth=2.4,
        solid_capstyle="butt",
        zorder=5,
    )
    ax.annotate(
        f"subsidy = {num(subsidy, 0)}",
        xy=(q1, (L(q1) + Sb(q1)) / 2),
        xytext=(-48, -23),
        textcoords="offset points",
        fontsize=7.5,
        color=COLORS["terracotta"],
        arrowprops={"arrowstyle": "-", "color": COLORS["muted_light"], "lw": 0.7},
    )
    for q in (q0, q1):
        guide(ax, q, cmg, to_x=True)
    mark_point(ax, q0, cmg, "", dx=0, dy=0)
    mark_point(ax, q1, cmg, "", dx=0, dy=0)
    _ticks(ax, {q0: "$Q_0$", q1: "$Q_1$"})
    insight_title(
        ax,
        f"The spoke airport stops at {num(q0, 0)} flights; the network justifies {num(q1, 0)}",
        "Marginal cost (MC) constant at 30; local marginal benefit (MB) = 100 − Q; social MB = 115 − Q (the network adds 15 per flight). A subsidy equal to the gap takes the airport from Q₀ to Q₁.",
    )
    footnote(
        fig,
        "The benefit of one more flight at the spoke includes the connections it feeds at the hub; an airport that sees only the local benefit underinvests.",
    )
    payload = {
        "file": "figures/fig4_network_externality.svg",
        "title": "Figure 4. Airport expansion taking network externalities into account",
        "insight": f"The spoke airport stops at {num(q0, 0)} flights; the network justifies {num(q1, 0)}",
        "curves": {"MC": "30 (flat)", "MB local": "100 - Q", "MB social": "115 - Q"},
        "points": {"Q_0": (q0, cmg), "Q_1": (q1, cmg)},
        "quantities": {"Q_0": q0, "Q_1": q1, "subsidy_at_Q_1": subsidy},
        "note": "The spoke airport that sets flights where its local marginal benefit meets marginal cost stops at Q_0; the network-wide benefit justifies Q_1, reached with a subsidy equal to the gap between the two benefit curves.",
    }
    return fig, payload


def fig5() -> tuple[Any, dict[str, Any]]:
    qc = 40.0
    P, S = cmgp(qc), cmgs(qc)
    L, Sb = bmg(100.0), bmg(120.0)
    q0, q_s, q_n, q_star = (
        intersect(P, L, qc, 100.0),
        intersect(S, L, qc, 100.0),
        intersect(P, Sb, qc, 100.0),
        intersect(S, Sb, qc, 100.0),
    )
    fig, ax = new_figure()
    _economics_axes(ax)
    _pl(ax, P, [0, qc, 100], COLORS["blue"], "PMC")
    _pl(ax, S, [qc, 92], COLORS["terracotta"], "SMC")
    _pl(ax, L, [0, 100], COLORS["sage"], "local MB", dy=-8)
    _pl(ax, Sb, [0, 100], COLORS["sage"], "social MB", dashed=True, dy=6)
    for q, p in ((q_s, S(q_s)), (q_star, S(q_star))):
        guide(ax, q, p, to_x=True, to_y=q == q_star)
    mark_point(ax, q0, P(q0), "market", dx=32, dy=-5)
    mark_point(ax, q_star, S(q_star), "optimum with both\nexternalities", dx=27, dy=-3)
    mark_point(ax, q_s, S(q_s), "congestion only", dx=-86, dy=-4, color=COLORS["terracotta"])
    _ticks(ax, {q_s: "$Q_S$", q_star: "$Q_0 = Q^*$"}, {S(q_star): "$P^*$"})
    insight_title(
        ax,
        "When congestion and network effects offset each other, the market is already at the optimum",
        "Social MB = 120 − Q, drawn so that SMC crosses the social MB exactly at the quantity where PMC crosses the local MB, as the monograph describes its Figure 5.",
    )
    footnote(
        fig,
        f"Congestion only: Q_S = {num(q_s, 0)}. Network only: {num(q_n, 1)}. Both together: Q* = {num(q_star, 0)} = Q₀. Outside this special case, the prescription depends on which effect is larger.",
    )
    payload = {
        "file": "figures/fig5_congestion_and_network.svg",
        "title": "Figure 5. Congestion and network externalities",
        "insight": "When congestion and network effects offset each other, the market is already at the optimum",
        "curves": {
            "PMC": "as Figure 1",
            "SMC": "as Figure 1",
            "MB local": "100 - Q",
            "MB social": "120 - Q",
        },
        "points": {
            "market": (q0, P(q0)),
            "congestion_only": (q_s, S(q_s)),
            "network_only": (q_n, P(q_n)),
            "both": (q_star, S(q_star)),
        },
        "quantities": {
            "Q_0": q0,
            "Q_S_congestion_only": q_s,
            "Q_N_network_only": q_n,
            "Q_star": q_star,
            "P_star": S(q_star),
            "Q_star_equals_Q_0": abs(q_star - q0) < 1e-9,
        },
        "note": "Drawn as the monograph describes its Figure 5: the two externalities offset each other exactly, so the market quantity Q_0 is already the efficient Q* and no intervention is needed.",
    }
    return fig, payload


# ------------------------------------------------------- figures 6-11, the game
def fig6() -> tuple[Any, dict[str, Any]]:
    """The follower's reaction function in the linear example, with the four equilibria on it."""
    prim, cost = Primitives(), LinearCost()
    D, b = prim.A - cost.a, cost.b
    st = equilibrium.stackelberg(prim, cost)
    co = equilibrium.cournot(prim, cost)
    opt = equilibrium.social_optimum(prim, cost)
    atom = equilibrium.atomistic(prim, cost)
    f1s = np.linspace(0.0, D / b, 200)
    r2 = np.maximum((D - b * f1s) / (2 * b), 0.0)  # follower's reaction f2(f1)
    r1 = np.maximum(
        (D - b * f1s) / (2 * b), 0.0
    )  # firm 1's reaction, as a function of f2 (symmetric)
    fig, ax = new_figure()
    ax.plot(f1s, r2, color=COLORS["blue"], linewidth=1.8)
    label_series(
        ax,
        f1s[150],
        r2[150],
        "follower's reaction $f_2(f_1)$",
        COLORS["blue"],
        dx=-19,
        dy=0,
        ha="right",
    )
    ax.plot(r1, f1s, color=COLORS["amber"], linewidth=1.3, linestyle="--")
    label_series(
        ax,
        r1[95],
        f1s[95],
        "airline 1's reaction\n(simultaneous game)",
        COLORS["amber"],
        dx=12,
        dy=0,
    )
    ax.plot(
        [0, atom["F"]], [atom["F"], 0], color=COLORS["muted_light"], linewidth=0.9, linestyle=":"
    )
    label_series(
        ax,
        atom["F"] * 0.62,
        atom["F"] * 0.38,
        f"atomistic total $F$ = {num(atom['F'], 0)}",
        COLORS["muted"],
        dx=4,
        dy=4,
        weight="normal",
        size=7.5,
    )
    mark_point(ax, st.f1, st.f2, f"Stackelberg\n({num(st.f1, 0)}, {num(st.f2, 1)})", dx=6, dy=6)
    mark_point(
        ax,
        co.f1,
        co.f2,
        f"Cournot ({num(co.f1, 0)}, {num(co.f2, 0)})",
        dx=6,
        dy=6,
        color=COLORS["amber"],
    )
    mark_point(
        ax,
        opt["f_star"],
        opt["f_star"],
        f"symmetric optimum\n({num(opt['f_star'], 1)}, {num(opt['f_star'], 1)})",
        dx=-39,
        dy=-24,
        color=COLORS["sage"],
    )
    ax.set_xlim(0, D / b * 1.02)
    ax.set_ylim(0, D / (2 * b) * 1.15)
    ax.set_xlabel("Flights of airline 1, $f_1$")
    ax.set_ylabel("Flights of airline 2, $f_2$")
    insight_title(
        ax,
        "The follower cuts half a flight for each extra flight of the leader",
        f"Linear cost c = {num(cost.a, 0)} + {num(cost.b, 0)}F; p = {num(prim.p, 0)}, τ = {num(prim.tau, 0)}, s = {num(prim.s, 0)}. Reaction: $f_2 = (D − b f_1)/2b$, slope\u00a0−½\u00a0=\u00a0−λ.",
    )
    footnote(
        fig,
        f"The leader picks f₁ along the follower's reaction: f₁ = {num(st.f1, 0)}, f₂ = {num(st.f2, 1)}, total {num(st.F, 1)}; Cournot gives {num(co.F, 0)}, the optimum {num(opt['F_star'], 0)}, the atomistic case {num(atom['F'], 0)}.",
    )
    payload = {
        "file": "figures/fig6_reaction_function.svg",
        "title": "Figure 6. The follower's reaction function and the equilibria (linear example)",
        "insight": "The follower cuts half a flight for each extra flight of the leader",
        "points": {
            "stackelberg": (st.f1, st.f2),
            "cournot": (co.f1, co.f2),
            "social_symmetric": (opt["f_star"], opt["f_star"]),
        },
        "quantities": {
            "reaction_slope": -0.5,
            "F_stackelberg": st.F,
            "F_cournot": co.F,
            "F_star": opt["F_star"],
            "F_atomistic": atom["F"],
        },
        "note": "Linear example of model.json; the follower's reaction is f2 = (D - b f1)/(2b).",
    }
    return fig, payload


def fig7() -> tuple[Any, dict[str, Any]]:
    """Tolls at the symmetric optimum, as shares of MCD*, by market structure."""
    prim = Primitives()
    lin = equilibrium.tolls_at_symmetric_optimum(prim, LinearCost())
    quad = equilibrium.tolls_at_symmetric_optimum(prim, QuadraticCost())
    labels = [
        "monopoly",
        "Cournot\n(and follower)",
        "Stackelberg leader\nlinear cost",
        "Stackelberg leader\nquadratic cost",
        "atomistic",
    ]
    values = [
        0.0,
        lin["T2_star"] / lin["MCD_star"],
        lin["T1_star_over_MCD"],
        quad["T1_star_over_MCD"],
        1.0,
    ]
    colors = [
        COLORS["muted_light"],
        COLORS["blue"],
        COLORS["terracotta"],
        COLORS["terracotta"],
        COLORS["dark"],
    ]
    fig, ax = new_figure(6.4, 4.2)
    bars = ax.bar(labels, values, color=colors, width=0.62)
    for bar, v in zip(bars, values, strict=True):
        ax.annotate(
            f"{num(v, 2)}",
            xy=(bar.get_x() + bar.get_width() / 2, v),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            fontsize=8.5,
            fontweight="bold",
            color=bar.get_facecolor(),
        )
    ax.set_ylim(0, 1.15)
    ax.set_ylabel("Toll per flight ÷ marginal damage MCD*")
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0], labels=["0", "0.25", "0.50", "0.75", "1.00"])
    ax.tick_params(axis="x", labelsize=7.5)
    insight_title(
        ax,
        "The Stackelberg leader pays three quarters of the marginal damage under linear cost",
        f"Toll that restores the optimum, evaluated at f₁ = f₂ = f*, as a share of MCD* = F* c′. Quadratic: c\u00a0=\u00a01,000 + 50F + F² (λ* = {num(quad['lambda_star'], 4)}).",
    )
    footnote(
        fig,
        "An airline that internalises everything (monopoly) needs no toll; one that internalises only its own share (Cournot) pays half; one that internalises nothing (atomistic) pays the whole damage.",
    )
    payload = {
        "file": "figures/fig7_tolls_by_market_structure.svg",
        "title": "Figure 7. Tolls at the symmetric optimum by market structure",
        "insight": "The Stackelberg leader pays three quarters of the marginal damage under linear cost",
        "quantities": {
            "monopoly": 0.0,
            "cournot_and_follower": values[1],
            "stackelberg_leader_linear": values[2],
            "stackelberg_leader_quadratic": values[3],
            "atomistic": 1.0,
            "lambda_star_quadratic": quad["lambda_star"],
        },
        "note": "Proposition 1 of Brueckner and Van Dender (2008) as numbers; the quadratic bar is where lambda* > 1/2 lifts the leader's toll above three quarters. The equal split f1 = f2 is a selection: welfare fixes F* and not who flies it, and another split has another pair of tolls.",
    }
    return fig, payload


def fig8() -> tuple[Any, dict[str, Any]]:
    """Comparative statics in cost curvature: lambda* and the leader's toll share."""
    rows = equilibrium.comparative_statics()["cost_curvature"]
    q = [r["q"] for r in rows]
    lam = [r["lambda_star"] for r in rows]
    toll = [r["T1_star_over_MCD"] for r in rows]
    ratio = [r["f1_over_f2"] for r in rows]
    fig, ax = new_figure()
    ax.plot(q, lam, marker="o", color=COLORS["blue"])
    label_series(ax, q[-1], lam[-1], "λ*: follower's reaction", COLORS["blue"], dx=6)
    ax.plot(q, toll, marker="o", color=COLORS["terracotta"])
    label_series(ax, q[-1], toll[-1], "T₁*/MCD*: leader's toll", COLORS["terracotta"], dx=6)
    ax.axhline(0.5, color=COLORS["muted_light"], linewidth=0.8, linestyle=":")
    ax.axhline(0.75, color=COLORS["muted_light"], linewidth=0.8, linestyle=":")
    ax.text(
        0.3,
        0.425,
        "dotted lines: 0.50 (Cournot) and 0.75 (leader under linear cost)",
        fontsize=7.5,
        color=COLORS["muted"],
    )
    ax.set_xlim(-0.2, 5.6)
    ax.set_ylim(0.4, 0.9)
    ax.set_xlabel("Curvature q in c(F) = 1,000 + 50F + qF²")
    ax.set_ylabel("Share")
    insight_title(
        ax,
        "A more curved marginal cost: the follower reacts more and the leader pays more",
        f"Symmetric optimum for q from {num(q[0], 0)} to {num(q[-1], 0)}; λ* rises from {num(lam[0], 2)} to {num(lam[-1], 2)} and the leader's toll from {num(toll[0], 2)} to {num(toll[-1], 2)} of the marginal damage.",
    )
    footnote(
        fig,
        f"At the Stackelberg equilibrium the ratio f₁/f₂ = 1/(1 − λ) goes from {num(ratio[0], 2)} to {num(ratio[-1], 2)}: the leader flies more and more relative to the follower.",
    )
    payload = {
        "file": "figures/fig8_cost_curvature.svg",
        "title": "Figure 8. Comparative statics in the curvature of the congestion cost",
        "insight": "A more curved marginal cost: the follower reacts more and the leader pays more",
        "quantities": {"q": q, "lambda_star": lam, "T1_star_over_MCD": toll, "f1_over_f2": ratio},
        "note": "From model.json comparative_statics.cost_curvature.",
    }
    return fig, payload


def fig9() -> tuple[Any, dict[str, Any]]:
    """Sloping demand: Stackelberg total against the optimum as one demand line turns."""
    statics = equilibrium.comparative_statics()
    rows, pivot = statics["demand_slope"], statics["demand_slope_pivot"]
    dd = [r["dd"] for r in rows]
    F = [r["F"] for r in rows]
    Fs = [r["F_star"] for r in rows]
    mp = [r["market_power_term"] for r in rows]
    un = [r["uninternalised_term"] for r in rows]
    fig, ax = new_figure()
    grid = [dd[-1] * i / 60 for i in range(1, 61)]
    curve = [
        equilibrium.stackelberg(
            Primitives(), LinearCost(), LinearDemand.through(pivot["Q"], pivot["price"], x)
        ).F
        for x in grid
    ]
    ax.plot([dd[0], *grid], [F[0], *curve], color=COLORS["blue"])
    ax.plot(dd, F, marker="o", color=COLORS["blue"], linestyle="none")
    label_series(ax, dd[-1], F[-1], "Stackelberg F", COLORS["blue"], dx=6, dy=0)
    ax.plot(dd, Fs, marker="o", color=COLORS["sage"], linestyle="--")
    label_series(ax, dd[-1], Fs[-1], "efficient F*", COLORS["sage"], dx=6, dy=0)
    for x, a, b_ in zip(dd, F, Fs, strict=True):
        ax.plot([x, x], [a, b_], color=COLORS["muted_light"], linewidth=0.8, linestyle=":")
    ax.annotate(
        "above the optimum:\nfailure to internalise dominates",
        xy=(dd[1], F[1]),
        xytext=(14, 12),
        textcoords="offset points",
        fontsize=7.5,
        color=COLORS["muted"],
    )
    ax.annotate(
        "below the optimum:\nmarket power dominates",
        xy=(dd[3], F[3]),
        xytext=(-104, -22),
        textcoords="offset points",
        fontsize=7.5,
        color=COLORS["muted"],
    )
    ax.set_xlim(-0.002, 0.036)
    ax.set_ylim(35, 71)
    ax.set_xticks(dd, labels=[short_num(x) for x in dd])
    ax.set_xlabel(
        f"Demand slope dd in d(Q) = {num(pivot['price'], 0)} − dd·(Q − {num(pivot['Q'], 0)}), Q in seats"
    )
    ax.set_ylabel("Total flights, F")
    insight_title(
        ax,
        "As demand steepens, Stackelberg traffic goes from above the optimum to below it",
        f"One market at four slopes: every demand line passes through the efficient point, {num(pivot['F'], 0)} flights at a price of {num(pivot['price'], 0)}. Linear cost c = 1,000 + 100F. The two totals are equal at dd = {short_num(pivot['crossing_dd'])}.",
    )
    footnote(
        fig,
        "The two distortions in (12) pull in opposite directions: one holds traffic back (market power), the other pushes it too far (the uninternalised damage). The sign of the sum is the sign of F − F*.",
    )
    payload = {
        "file": "figures/fig9_inelastic_demand.svg",
        "title": "Figure 9. Inelastic demand: the Stackelberg total against the optimum",
        "insight": "As demand steepens, Stackelberg traffic goes from above the optimum to below it",
        "quantities": {
            "dd": dd,
            "d0": [r["d0"] for r in rows],
            "F_stackelberg": F,
            "F_star": Fs,
            "market_power_term": mp,
            "internalised_term": [r["internalised_term"] for r in rows],
            "uninternalised_term": un,
            "crossing_dd": pivot["crossing_dd"],
        },
        "note": "From model.json comparative_statics.demand_slope. Every line passes through the efficient point of the elastic case, so the points are one market at four slopes and the efficient total does not move.",
    }
    return fig, payload


def fig10() -> tuple[Any, dict[str, Any]]:
    """The low-cost entrant: internalised shares of the marginal damage."""
    ext = equilibrium.lcc_extension()
    tri = ext["triopoly"]
    duo = ext["duopoly_cournot"]
    labels = [
        "duopoly\nincumbent 1",
        "duopoly\nincumbent 2",
        "triopoly\nLCC entrant",
        "triopoly\nincumbent 1",
        "triopoly\nincumbent 2",
    ]
    values = [*duo["internalised_share"], *tri["internalised_share"]]
    colors = [
        COLORS["muted_light"],
        COLORS["muted_light"],
        COLORS["terracotta"],
        COLORS["blue"],
        COLORS["blue"],
    ]
    fig, ax = new_figure(6.4, 4.2)
    bars = ax.bar(labels, values, color=colors, width=0.62)
    for bar, v in zip(bars, values, strict=True):
        ax.annotate(
            f"{num(v, 2)}",
            xy=(bar.get_x() + bar.get_width() / 2, v),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            fontsize=8.5,
            fontweight="bold",
            color=bar.get_facecolor(),
        )
    ax.set_ylim(0, 0.75)
    ax.set_ylabel("Marginal damage internalised, $f_i / F$")
    ax.tick_params(axis="x", labelsize=7)
    insight_title(
        ax,
        f"The low-cost entrant internalises {tri['internalised_share'][0]:.0%} of the marginal damage; each incumbent, {tri['internalised_share'][1]:.0%}",
        f"Cournot with linear cost c = 1,000 + 100F; τ = {num(ext['entrant_tau'], 0)} for the entrant, {num(ext['incumbent_tau'], 0)} for the incumbents. Total F: {num(duo['F'], 0)} in the duopoly, {num(tri['F'], 0)} in the triopoly.",
    )
    footnote(
        fig,
        "This repository's extension, not the monograph's: the entrant flies more because it costs less, and internalises more because it flies more. No time, no airport choice, no prices.",
    )
    payload = {
        "file": "figures/fig10_low_cost_entrant.svg",
        "title": "Figure 10. The low-cost entrant and the internalised share",
        "insight": "The low-cost entrant internalises the largest share of the marginal damage",
        "quantities": {
            "duopoly_shares": duo["internalised_share"],
            "triopoly_shares": tri["internalised_share"],
            "F_duopoly": duo["F"],
            "F_triopoly": tri["F"],
        },
        "note": "From model.json extension_lcc; labelled as this repository's extension.",
    }
    return fig, payload


Z95 = NormalDist().inv_cdf(0.975)


def _interval(b: float, se: float) -> tuple[float, float]:
    """The 95% interval of a published coefficient, from its published standard error."""
    return b - Z95 * se, b + Z95 * se


def fig11() -> tuple[Any, dict[str, Any]]:
    """The published coefficients with 95% intervals: OLS against 2SGMM, market-structure regressors."""
    tables = bridge_module.bridge()["tables"]
    names = {
        "rthhi": "Route HHI (rthhi)",
        "maxcthhi": "Max. city HHI (maxcthhi)",
        "lcc": "LCC on the route (lcc)",
        "maxalccfu": "LCC in the cities (maxalccfu)",
    }
    variables = list(names)
    ols = [tables["table6"]["variables"][v]["columns"]["2"] for v in variables]
    gmm = [tables["table3"]["variables"][v]["columns"]["2"] for v in variables]
    ols_ci = [_interval(c["b"], c["se"]) for c in ols]
    gmm_ci = [_interval(c["b"], c["se"]) for c in gmm]
    # A reversal is claimed only where both intervals leave zero out, on opposite sides.
    reverses = [
        max(o[1], g[1]) > 0 > min(o[0], g[0]) and o[0] * o[1] > 0 and g[0] * g[1] > 0
        for o, g in zip(ols_ci, gmm_ci, strict=True)
    ]
    if reverses != [True, False, False, False]:
        raise ValueError("the title of Figure 11 no longer describes the published cells")
    y = np.arange(len(variables))[::-1]
    fig, ax = new_figure(6.4, 4.6)
    fig.subplots_adjust(left=0.30, top=0.72, bottom=0.20)
    ax.axvline(0, color=COLORS["dark"], linewidth=0.9)
    series = (("", gmm, gmm_ci, 0.15, 7.5), ("OLS ", ols, ols_ci, -0.23, 7.0))
    for prefix, cells, intervals, offset, size in series:
        for yi, cell, (lo, hi) in zip(y, cells, intervals, strict=True):
            b = cell["b"]
            sign_color = COLORS["terracotta"] if b < 0 else COLORS["blue"]
            color = COLORS["muted"] if prefix else sign_color
            ax.plot([lo, hi], [yi + offset] * 2, color=color, linewidth=1.5, zorder=2)
            ax.plot([b], [yi + offset], marker="o", color=color, markersize=6, zorder=3)
            left = hi < 0  # the label stays off the zero line
            ax.annotate(
                f"{prefix}{num(b, 3, sign=True)}{cell['stars'] or ''}",
                xy=(lo if left else hi, yi + offset),
                xytext=(-6 if left else 6, 0),
                textcoords="offset points",
                ha="right" if left else "left",
                va="center",
                fontsize=size,
                fontweight="normal" if prefix else "bold",
                color=color,
            )
    ax.set_yticks(y, labels=[names[v] for v in variables])
    ax.set_xlabel("Published coefficient on the ODDS of FSC arrival delays, with 95% interval")
    ax.grid(False)
    ax.set_xlim(-3.5, 2.5)
    ax.set_ylim(-0.6, len(variables) - 0.45)
    ticks = [-3.0, -2.0, -1.0, 0.0, 1.0, 2.0]
    ax.set_xticks(ticks, labels=[num(t, 1) for t in ticks])
    insight = "2SGMM reverses the sign of the route HHI; the OLS city HHI is not distinguishable from zero"
    insight_title(
        ax,
        insight,
        "2SGMM, Table 3 col. (2), in colour; OLS, Table 6 col. (2), in grey. Coefficients and standard errors published in the article; 95% intervals computed here, normal approximation.",
    )
    footnote(
        fig,
        "Blue: positive 2SGMM coefficient. Terracotta: negative. Stars are the article's: *** 1%, ** 5%, * 10%.",
    )
    payload = {
        "file": "figures/fig11_sign_reversal.svg",
        "title": "Figure 11. OLS against 2SGMM on the market-structure regressors",
        "insight": insight,
        "quantities": {
            "variables": variables,
            "ols_table6_col2": [c["b"] for c in ols],
            "ols_se": [c["se"] for c in ols],
            "ols_ci95": ols_ci,
            "stars_table6_col2": [c["stars"] or "" for c in ols],
            "gmm_table3_col2": [c["b"] for c in gmm],
            "gmm_se": [c["se"] for c in gmm],
            "gmm_ci95": gmm_ci,
            "stars_table3_col2": [c["stars"] or "" for c in gmm],
            "reversal_with_both_intervals_off_zero": reverses,
        },
        "note": "Published coefficients and standard errors only (src/airline_delays/estimation/published.json); nothing re-estimated. The 95% intervals are b -/+ 1.96 s.e. under the normal approximation. Both HHI point estimates change sign; only for the route HHI do both intervals exclude zero.",
    }
    return fig, payload


FIGURES: dict[str, Callable[[], tuple[Any, dict[str, Any]]]] = {
    "fig1": fig1,
    "fig2": fig2,
    "fig3": fig3,
    "fig4": fig4,
    "fig5": fig5,
    "fig6": fig6,
    "fig7": fig7,
    "fig8": fig8,
    "fig9": fig9,
    "fig10": fig10,
    "fig11": fig11,
}


def _round(value: Any) -> Any:
    if isinstance(value, bool):
        return value
    if isinstance(value, float):
        return float(f"{value:.6g}")
    if isinstance(value, tuple | list):
        return [_round(v) for v in value]
    if isinstance(value, dict):
        return {k: _round(v) for k, v in value.items()}
    return value


def draw_all(outdir: Path) -> dict[str, Any]:
    """Write the SVG files under ``outdir/figures`` and return the ``figures.json`` payload."""
    outdir = Path(outdir)
    (outdir / "figures").mkdir(parents=True, exist_ok=True)
    payload: dict[str, Any] = {
        "style": "SAPIANS scientific figure style (sapians-design, MIT), see src/airline_delays/theory/sapians_style.py",
        "source": "Figures 1-5 redrawn from piecewise-linear curves after Cohen and Coughlin (2003) and Cohen, Coughlin and Ott (2009); nothing copied. Figures 6-11 from theory/equilibrium.py and theory/bridge.py. Stylised, not calibrated.",
        "figures": {},
    }
    for key, fn in FIGURES.items():
        fig, info = fn()
        save(fig, outdir / info["file"])
        payload["figures"][key] = _round(info)
    return payload
