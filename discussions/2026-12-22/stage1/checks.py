"""Stage 1: one sympy check for every further result the sheets proposed.

    uv run --project <repository> python stage1/checks.py

Each check starts from the profit and welfare functions of the brief
(`primitives.py`). `check` must hold. `control` puts the statement's own
neighbouring false statement through the same machinery and must not hold.

Two readings of "new to the repository" are recorded, because the frozen rule
did not say what to do with a corollary:
- `loose`: the sentence is not an item of the brief and not the statement of an
  existing check;
- `strict`: and its claim is not obtained from an item or an existing check by
  writing n as 1/H, by multiplying by a constant of the game, or by reading off
  an inequality the check already states.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import primitives as p
import sympy as sp
from primitives import H, H_a, H_r, M, beta, delta, k, n, omega, phi, sigma, tau, theta

HERE = Path(__file__).parent
H_0, H_1, j = sp.symbols("H_0 H_1 j", positive=True)
g, f_1, f_2, rho = sp.symbols("g f_1 f_2 rho", positive=True)

RATIO = delta * M * k / ((beta + theta) * phi * sigma * omega)
F_EFFICIENT = p.one_root(sp.diff(p.welfare(), p.F), p.F)
N_STAR = 1 + beta / theta


def both_signs(expr: sp.Expr, points: list[dict[sp.Symbol, float]]) -> bool:
    """`expr` is positive at one of the points and negative at another."""
    values = [float(expr.subs(point)) for point in points]
    return min(values) < 0 < max(values)


# --------------------------------------------------------------- T1: entry on the route entered
def _entry_change() -> sp.Expr:
    return sp.simplify(p.delay(H_1, H_1) - p.delay(H_0, H_0))


def t1_check() -> bool:
    change = _entry_change()
    claim = (H_0 - H_1) * (
        delta * M / ((beta + theta) * (1 + H_0) * (1 + H_1)) - phi * sigma * omega / k
    )
    scaled = change * k * (1 + H_0) * (1 + H_1) / ((H_0 - H_1) * phi * sigma * omega)
    base = {M: 1, beta: 1, theta: 1, k: 1, phi: 1, sigma: 1, omega: 1, H_0: 0.5, H_1: 0.25}
    return (
        p.equal(change, claim)
        and p.equal(scaled, RATIO - (1 + H_0) * (1 + H_1))
        and both_signs(change, [{**base, delta: 1}, {**base, delta: 8}])
    )


def t1_control() -> bool:
    """'Entry on a route the entrant flies always lowers delay there.'"""
    return p.proves_negative(_entry_change().subs(H_0, H_1 + j))


# --------------------------------------------------------------- T2: a marginal toll and delay
def _toll_slope() -> sp.Expr:
    return sp.simplify(sp.diff(p.delay(toll=tau), tau))


def t2_check() -> bool:
    slope = _toll_slope()
    return (
        p.equal(slope, -delta / ((beta + theta) * (1 + H_a)))
        and p.equal(slope.subs(H_a, 1 / n), -delta * n / ((n + 1) * (beta + theta)))
        and sp.diff(p.effort(), tau) == 0
        and p.proves_negative(sp.diff(-slope, H_a))
    )


def t2_control() -> bool:
    """'A marginal toll lowers delay more at more concentrated airports.'"""
    return p.proves_positive(sp.diff(-_toll_slope(), H_a))


# --------------------------------------------------------------- T3: two unequal carriers
def _unequal() -> tuple[sp.Expr, sp.Expr]:
    conditions = [
        sp.diff(own * (net - (beta + theta) * (f_1 + f_2)), own)
        for own, net in ((f_1, M + g), (f_2, M - g))
    ]
    flights = sp.solve(conditions, [f_1, f_2], dict=True)[0]
    total = sp.simplify(flights[f_1] + flights[f_2])
    return total, sp.simplify((flights[f_1] ** 2 + flights[f_2] ** 2) / total**2)


def t3_check() -> bool:
    total, hhi = _unequal()
    return (
        sp.diff(total, g) == 0
        and p.proves_positive(sp.diff(hhi, g))
        and p.equal(delta * total, 2 * delta * M / (3 * (beta + theta)))
    )


def t3_control() -> bool:
    """'Any rise in the airport Herfindahl index lowers total flights and delay.'"""
    return p.proves_negative(sp.diff(_unequal()[0], g))


# --------------------------------------------------------------- T4: the efficient toll and delay
def _efficient_toll_change() -> sp.Expr:
    return sp.simplify(delta * (F_EFFICIENT - p.flights()))


def t4_check() -> bool:
    change = _efficient_toll_change()
    claim = delta * M * (1 / (beta + 2 * theta) - n / ((n + 1) * (beta + theta)))
    return (
        p.equal(change, claim)
        and p.proves_negative(change.subs(n, N_STAR + j))
        and p.proves_positive(change.subs(beta, theta * (n - 1 + j)))
    )


def t4_control() -> bool:
    """'The welfare-maximising toll lowers delay at any airport, whatever its concentration.'"""
    return p.proves_negative(_efficient_toll_change())


# --------------------------------------------------------------- T5: the efficient toll in H_a
def _efficient_toll() -> sp.Expr:
    return sp.simplify(p.one_root(p.flights(tau) - F_EFFICIENT, tau).subs(n, 1 / H_a))


def t5_check() -> bool:
    toll = _efficient_toll()
    return (
        p.equal(toll, M * (theta - H_a * (beta + theta)) / (beta + 2 * theta))
        and p.proves_negative(sp.diff(toll, H_a))
        and p.equal(toll.subs(H_a, theta / (beta + theta)), 0)
        and p.equal(
            toll.subs(H_a, 1 / n), M * (n * theta - beta - theta) / (n * (beta + 2 * theta))
        )
    )


def t5_control() -> bool:
    """'The optimal toll is theta*F*(1 - H_a) at the efficient F, so it is never negative.'"""
    return p.equal(_efficient_toll(), theta * F_EFFICIENT * (1 - H_a))


# --------------------------------------------------------------- T6: delay in a common concentration
def _common_delay() -> sp.Expr:
    return p.delay(H, H)


def t6_check() -> bool:
    slope = sp.diff(_common_delay(), H)
    threshold = sp.sqrt(RATIO) - 1
    inside = sp.reduce_inequalities([sp.sqrt(rho) - 1 > 0, sp.sqrt(rho) - 1 < 1], rho)
    return (
        p.proves_positive(sp.diff(_common_delay(), H, 2))
        and p.equal(slope.subs(H, threshold), 0)
        and inside == sp.And(sp.Lt(1, rho), sp.Lt(rho, 4))
    )


def t6_control() -> bool:
    """'Delay is an inverted U in common concentration, highest at the threshold.'"""
    return p.proves_negative(sp.diff(_common_delay(), H, 2))


# --------------------------------------------------------------- T7: flights against the efficient level
def _gap() -> sp.Expr:
    return sp.simplify(p.flights() - F_EFFICIENT)


def t7_check() -> bool:
    scaled = _gap() * (n + 1) * (beta + theta) * (beta + 2 * theta) / M
    return p.equal(scaled, n * theta - beta - theta)


def t7_control() -> bool:
    """'Nash flights always exceed welfare-maximising flights whatever n.'"""
    return p.proves_positive(_gap())


# --------------------------------------------------------------- T9: route concentration and delay
def t9_check() -> bool:
    slope = sp.diff(p.delay(), H_r)
    return p.equal(slope, phi * sigma * omega / k) and p.proves_positive(slope)


def t9_control() -> bool:
    """'More concentration on a route lowers delay: dd/dH_r = -phi*sigma*omega/k.'"""
    return p.equal(sp.diff(p.delay(), H_r), -phi * sigma * omega / k)


@dataclass(frozen=True)
class Statement:
    id: str
    title: str
    proposed_by: tuple[str, ...]
    referee: str  # kept | rejected | not shown
    check: Callable[[], bool]
    control: Callable[[], bool]
    nearest: str
    new_loose: bool
    new_strict: bool
    note: str


STATEMENTS = (
    Statement(
        "T1",
        "Entry that lowers both concentrations from H_0 to H_1 changes delay by "
        "(H_0 - H_1)(delta M/((beta + theta)(1 + H_0)(1 + H_1)) - phi sigma omega/k): either sign",
        ("opus_1#1", "opus_2#3", "opus_3#1"),
        "kept",
        t1_check,
        t1_control,
        "S23-symmetry and S23-either-sign (the slope); H3a-moderation (a route not entered)",
        True,
        True,
        "The finite change of which S23 gives the slope. Not found in the corpus at the level of title and abstract.",
    ),
    Statement(
        "T2",
        "A marginal per-flight toll lowers delay by delta/((beta + theta)(1 + H_a)), through flights only, "
        "and by less at a more concentrated airport",
        ("opus_1#2", "opus_2#1", "sonnet#1"),
        "kept",
        t2_check,
        t2_control,
        "E1-toll (the level of the efficient toll); no check has the effect of a marginal toll",
        True,
        True,
        "Not found in the corpus at the level of title and abstract; not searched beyond it.",
    ),
    Statement(
        "T3",
        "With two unequal carriers a wider gap raises HHI and leaves total flights, and congestion delay, unchanged",
        ("opus_1#3", "opus_2#2", "opus_3#3"),
        "kept",
        t3_check,
        t3_control,
        "X-unequal; items Q7_F_total and Q7_HHI",
        False,
        False,
        "Already in the repository.",
    ),
    Statement(
        "T4",
        "The efficient toll moves delay by delta M (1/(beta + 2 theta) - n/((n + 1)(beta + theta))): "
        "down above n* = 1 + beta/theta, up below it",
        ("opus_3#2",),
        "not shown",
        t4_check,
        t4_control,
        "E1-n-star and E1-toll-sign, multiplied by delta",
        True,
        False,
        "A subsidy below n* is E1-toll-sign; the delay it adds is that statement times delta.",
    ),
    Statement(
        "T5",
        "The efficient toll is M (theta - H_a (beta + theta))/(beta + 2 theta): it falls with H_a and is a "
        "subsidy above H_a = theta/(beta + theta)",
        ("sonnet#2", "haiku#2", "opus_1#2 (second sentence)"),
        "kept",
        t5_check,
        t5_control,
        "E1-toll, E1-toll-sign, E1-toll-slope, E1-H-star; item Q5_toll with n = 1/H_a",
        False,
        False,
        "Already in the repository.",
    ),
    Statement(
        "T6",
        "In a common concentration delay is strictly convex, and its turning point is inside (0, 1) "
        "only if 1 < delta M k/((beta + theta) phi sigma omega) < 4",
        ("sonnet#3",),
        "kept",
        t6_check,
        t6_control,
        "S23-either-sign, which says the change of sign can fall inside (0, 1)",
        True,
        False,
        "The range is the threshold of S23-either-sign solved for the interval.",
    ),
    Statement(
        "T7",
        "Equilibrium flights are below the efficient level when n < 1 + beta/theta and above it when n is higher",
        ("haiku#1",),
        "kept",
        t7_check,
        t7_control,
        "E1-n-star and E1-toll-sign",
        True,
        False,
        "The sign of the toll in E1-toll-sign is the sign of this gap.",
    ),
    Statement(
        "T9",
        "Delay rises with route concentration at the rate phi sigma omega/k",
        ("haiku#3",),
        "kept",
        t9_check,
        t9_control,
        "H2-sign; item Q2_dd_dHr",
        False,
        False,
        "An item of the brief. The referee said so.",
    ),
)

ARMS = {
    "S1 (one Opus sheet)": ("opus_1",),
    "S3 (three Opus sheets)": ("opus_1", "opus_2", "opus_3"),
    "M3 (Opus, Sonnet, Haiku)": ("opus_1", "sonnet", "haiku"),
}
RUNS = {
    "S1 (one Opus sheet)": 1,
    "S3 (three Opus sheets)": 3,
    "M3 (Opus, Sonnet, Haiku)": 3,
    "R (M3 after the referee)": 4,
}


def main() -> None:
    assert p.agrees_with_repository()
    ledger = []
    for s in STATEMENTS:
        holds, control = bool(s.check()), bool(s.control())
        label = (
            "verified"
            if holds and not control
            else ("refuted" if not holds else "check cannot fail")
        )
        ledger.append(
            {
                "id": s.id,
                "statement": s.title,
                "proposed_by": list(s.proposed_by),
                "referee": s.referee,
                "check_holds": holds,
                "control_rejected": not control,
                "label": label,
                "nearest": s.nearest,
                "new_loose": s.new_loose and label == "verified",
                "new_strict": s.new_strict and label == "verified",
                "note": s.note,
            }
        )
        print(
            f"{s.id}  {label:9s}  control rejected: {not control!s:5s}  new (loose/strict): "
            f"{s.new_loose!s:5s}/{s.new_strict!s:5s}  by {', '.join(s.proposed_by)}"
        )
    arms = {}
    for arm, sheets in ARMS.items():
        # a proposal counts once, under its claim: a second sentence that repeats another statement is noted, not counted
        rows = [
            r
            for r in ledger
            if any(b.split("#")[0] in sheets for b in r["proposed_by"] if "(" not in b)
        ]
        arms[arm] = rows
    arms["R (M3 after the referee)"] = [
        r for r in arms["M3 (Opus, Sonnet, Haiku)"] if r["referee"] == "kept"
    ]
    table = {}
    print()
    for arm, rows in arms.items():
        proposals = 3 * len(ARMS.get(arm, ("opus_1", "sonnet", "haiku")))
        table[arm] = {
            "runs": RUNS[arm],
            "proposals": proposals,
            "distinct": len(rows),
            "verified": sum(r["label"] == "verified" for r in rows),
            "refuted": sum(r["label"] == "refuted" for r in rows),
            "new_loose": sum(r["new_loose"] for r in rows),
            "new_strict": sum(r["new_strict"] for r in rows),
            "ids": [r["id"] for r in rows],
        }
        t = table[arm]
        print(
            f"{arm:26s} runs {t['runs']}  proposals {t['proposals']}  distinct {t['distinct']}  verified {t['verified']}"
            f"  refuted {t['refuted']}  new loose {t['new_loose']}  new strict {t['new_strict']}  {t['ids']}"
        )
    (HERE / "ledger.json").write_text(
        json.dumps({"statements": ledger, "arms": table}, indent=1, ensure_ascii=False) + "\n"
    )


if __name__ == "__main__":
    main()
