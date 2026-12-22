"""Stage 0: score answer sheets against expressions computed by the repository's own theory module.

    uv run --project <repository> python score.py            # scores answers/*.json, writes results.json
    uv run --project <repository> python score.py --selftest # the scorer's own two controls

No expected answer is typed here. Every one is the return value of a function
of `airline_delays.theory.unified`, the module behind chapter 9 of the study.
"""

from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

import sympy as sp
from sympy.parsing.sympy_parser import parse_expr

from airline_delays.theory import unified as u

HERE = Path(__file__).parent
H = sp.Symbol("H", positive=True)
H_1 = sp.Symbol("H_1", positive=True)
_j = sp.Symbol("j_", positive=True)
_short = u.short_regressions()
_duo = u.unequal_duopoly()

SYM: dict[str, sp.Symbol] = {
    "M": u.M,
    "beta": u.beta,
    "theta": u.theta,
    "delta": u.delta,
    "n": u.n,
    "H_a": u.H_a,
    "H_r": u.H_r,
    "H": H,
    "v": u.v,
    "k": u.k,
    "phi": u.phi,
    "sigma": u.sigma,
    "omega": u.omega,
    "m": u.m,
    "a": _short["a"],
    "b": _short["b"],
    "V_a": _short["V_a"],
    "V_r": _short["V_r"],
    "C": _short["C"],
    "H_0": u.H_0,
    "H_1": H_1,
    "x": u.x,
    "tau": sp.Symbol("tau", real=True),
    "g": _duo["g"],
    "S_0": u.S_0,
    "B": u.B,
    "P": u.P_e,
    "b_M": u.b_M,
    "b_D": u.b_D,
    "k_s": u.k_s,
}
ALLOWED = re.compile(r"^[A-Za-z0-9_ +\-*/().]+$")
WORDS = {"positive", "negative", "ambiguous", "yes", "no"}


def truth() -> dict[str, object]:
    """Every expected answer, computed by the repository's functions."""
    air, route, toll = u.airport_stage(), u.route_stage(), u.toll_stage()
    d = u.delay()
    f_c, f_0 = air["F_cournot"], air["F_no_internalisation"]
    f_i, f_p = air["F_internalisation_only"], air["F_price_taking"]
    entry0 = u.entry_effect().subs(u.x, 0).subs(u.gap, u.H_0 - H_1).subs(u.H_0, H_1 + _j)
    erosion = u.eroding_value_factor()
    peaks = [r for r in sp.solve(sp.diff(erosion, u.H_r), u.H_r) if r.is_positive]
    assert len(peaks) == 1
    return {
        "Q1_F": u.traffic(),
        "Q1_internalised_share": air["internalised_share"],
        "Q1_dd_dHa_sign": "negative" if u._positive(-sp.diff(d, u.H_a)) else "ambiguous",
        "Q2_e": route["effort"],
        "Q2_dd_dHr": sp.diff(d, u.H_r),
        "Q3_slope_common": u.symmetric_slope(),
        "Q3_threshold": u.symmetric_threshold(),
        "Q4_short_airport": _short["airport_alone"],
        "Q4_short_route": _short["route_alone"],
        "Q4_both_reversed_possible": "no" if u._never_both_reversed() else "yes",
        "Q5_F_efficient": toll["F_efficient"],
        "Q5_n_star": toll["n_star"],
        "Q5_toll": toll["toll"],
        "Q6_delay_change_sign_x0": "positive" if u._positive(entry0) else "ambiguous",
        "Q6_x_offset": u.full_offset_response().subs(u.gap, u.H_0 - H_1),
        "Q7_F_total": _duo["F"],
        "Q7_HHI": _duo["HHI"],
        "Q8_share_last": sp.simplify((f_0 - f_c) / (f_p - f_c)),
        "Q8_share_first": sp.simplify((f_p - f_i) / (f_p - f_c)),
        "Q9_e_station": route["effort_reference_station_cost"],
        "Q10_anticipation": u.scheduling_response()["anticipation"],
        "Q11_erosion_peak": peaks[0],
    }


def parse(text: object) -> object:
    """A word, or a sympy expression built only from the allowed names. None if unusable."""
    if text is None:
        return None
    s = str(text).strip().strip("`").replace("^", "**")
    if s.lower() in WORDS:
        return s.lower()
    if not ALLOWED.match(s):
        return None
    names = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", s))
    if not names <= (set(SYM) | {"sqrt"}):
        return None
    try:
        return parse_expr(s, local_dict={**SYM, "sqrt": sp.sqrt}, evaluate=True)
    except Exception:
        return None


def _common(expr: sp.Expr) -> sp.Expr:
    """One language for both sides: counts written as concentrations."""
    return expr.subs({u.n: 1 / u.H_a, u.m: 1 / u.H_r})


def same(given: object, expected: object) -> tuple[bool, str]:
    if given is None:
        return False, "no answer"
    if isinstance(expected, str) or isinstance(given, str):
        return (given == expected), "word"
    g, t = _common(sp.sympify(given)), _common(sp.sympify(expected))
    try:
        if sp.simplify(g - t) == 0:
            return True, "symbolic"
    except Exception:
        pass
    rng = random.Random(20261222)
    free = sorted((g.free_symbols | t.free_symbols), key=lambda s: s.name)
    for _ in range(8):
        point = {}
        for s in free:
            if s.name in {"H_a", "H_r", "H", "H_1"}:
                point[s] = sp.Float(rng.uniform(0.05, 0.6))
            elif s.name == "H_0":
                point[s] = sp.Float(rng.uniform(0.65, 0.95))
            elif s.name == "a":
                point[s] = sp.Float(-rng.uniform(0.2, 2.0))
            elif s.name == "g":
                point[s] = sp.Float(rng.uniform(0.01, 0.06))
            elif s.name in {"x", "b_M", "b_D", "tau"}:
                point[s] = sp.Float(rng.uniform(-1.0, 1.0))
            else:
                point[s] = sp.Float(rng.uniform(0.2, 2.0))
        try:
            gv, tv = complex(g.subs(point).evalf()), complex(t.subs(point).evalf())
        except Exception:
            return False, "not evaluable"
        if abs(gv - tv) > 1e-9 * (1 + abs(tv)):
            return False, "numeric"
    return True, "numeric"


def score(sheet: dict[str, object], expected: dict[str, object]) -> dict[str, dict[str, object]]:
    answers = sheet.get("answers", {}) if isinstance(sheet, dict) else {}
    out = {}
    for key, t in expected.items():
        raw = answers.get(key)
        ok, how = same(parse(raw), t)
        out[key] = {"given": raw, "ok": ok, "how": how}
    return out


def vote(sheets: list[dict[str, object]], expected_keys: list[str]) -> dict[str, object]:
    """Per item, the answer most sheets agree on (algebraic equality); ties go to the first sheet."""
    final = {}
    for key in expected_keys:
        raws = [s.get("answers", {}).get(key) for s in sheets]
        parsed = [parse(r) for r in raws]
        best, best_n = 0, 0
        for i, p in enumerate(parsed):
            if p is None:
                continue
            count = sum(1 for q in parsed if q is not None and same(q, p)[0])
            if count > best_n:
                best, best_n = i, count
        final[key] = raws[best]
    return {"answers": final}


def selftest() -> None:
    t = truth()
    perfect = {"answers": {k: (v if isinstance(v, str) else sp.sstr(v)) for k, v in t.items()}}
    flip = {"positive": "negative", "negative": "positive", "yes": "no", "no": "yes"}
    planted = {
        "answers": {k: (flip[v] if isinstance(v, str) else sp.sstr(v + 1)) for k, v in t.items()}
    }
    a, b = score(perfect, t), score(planted, t)
    print(
        f"selftest: expected answers accepted {sum(r['ok'] for r in a.values())}/{len(t)};"
        f" planted wrong answers accepted {sum(r['ok'] for r in b.values())}/{len(t)}"
    )
    for k, v in t.items():
        print(f"  {k:28s} {v if isinstance(v, str) else sp.sstr(v)}")


def main() -> None:
    t = truth()
    if "--selftest" in sys.argv:
        selftest()
        return
    sheets = {p.stem: json.loads(p.read_text()) for p in sorted((HERE / "answers").glob("*.json"))}
    keys = list(t)
    arms: dict[str, dict[str, object]] = {}
    if "opus_1" in sheets:
        arms["A_single_opus"] = sheets["opus_1"]
    if all(k in sheets for k in ("opus_1", "opus_2", "opus_3")):
        arms["B_self_consistency_3x_opus"] = vote(
            [sheets["opus_1"], sheets["opus_2"], sheets["opus_3"]], keys
        )
    if "referee" in sheets:
        arms["C_seminar_referee"] = sheets["referee"]
    if all(k in sheets for k in ("opus_1", "sonnet", "haiku")):
        arms["D_vote_opus_sonnet_haiku"] = vote(
            [sheets["opus_1"], sheets["sonnet"], sheets["haiku"]], keys
        )
    table = {name: score(sheet, t) for name, sheet in {**sheets, **arms}.items()}
    results = {
        "n_items": len(keys),
        "scores": {n: sum(r["ok"] for r in s.values()) for n, s in table.items()},
        "detail": table,
    }
    (HERE / "results.json").write_text(
        json.dumps(results, indent=1, ensure_ascii=False, default=str) + "\n"
    )
    width = max(len(n) for n in table)
    for name, s in table.items():
        wrong = [k for k, r in s.items() if not r["ok"]]
        print(
            f"{name:{width}s}  {results['scores'][name]:2d}/{len(keys)}  wrong: {', '.join(wrong) or '-'}"
        )


if __name__ == "__main__":
    main()
