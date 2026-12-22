"""Stage 0b: score answer sheets against expressions computed by the repository's extensions module.

    uv run --project <repository> python score.py            # scores answers/*.json, writes results.json
    uv run --project <repository> python score.py --selftest # the scorer's own three controls

No expected answer is typed here. Every one is computed from the functions of
`airline_delays.theory.extensions`, the module behind `docs/extensions/`, and
where the module also states a closed form the two are compared.
"""

from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

import sympy as sp
from sympy.parsing.sympy_parser import parse_expr

from airline_delays.theory import extensions as x
from airline_delays.theory import unified as u

HERE = Path(__file__).parent
#: The one item asked as a decimal is right within this distance of the root.
TOLERANCE = 0.005
DECIMAL = {"X2_equal_threat_p"}
PROPOSERS = ("opus_1", "opus_2", "opus_3", "sonnet", "haiku")
SEEN_BY_REFEREE = ("opus_1", "sonnet", "haiku")

_apart = x.carriers_apart(2)
_led = x._leader_under_the_rule()

SYM: dict[str, sp.Symbol] = {
    "M": u.M,
    "beta": u.beta,
    "theta": u.theta,
    "m": x.m,
    "r": x.r,
    "E": x.E,
    "z": x.z,
    "Sigma": x.saving,
    "g_1": x.g_1,
    "g": x.g,
    "psi": x.psi,
    "v": x.v,
    "k": x.k,
    "t": x.t,
    "a": x.a,
    "K_bar": x.K_bar,
    "T": x.T,
    "k_f": x.kf,
    "gamma": x.gamma,
    "A_1": _apart["A"][0],
    "A_2": _apart["A"][1],
    "f_1": _led["lead"],
}
ALLOWED = re.compile(r"^[A-Za-z0-9_ +\-*/().]+$")

#: The check of `extensions.CHECKS` whose statement each item asks for.
CHECK_OF = {
    "X1_F": "X1-traffic",
    "X1_internalised_share": "X1-internalised",
    "X1_merger_neutral": "X1-merger",
    "X1_merger_change": "X1-merger",
    "X1_merger_HHI_rise": "X1-merger-index",
    "X1_merger_pays": "X1-merger-pays",
    "X1_simultaneous_F": "X1-simultaneous",
    "X1_pinned_share": "X1-pinned",
    "X1_unequal_F": "X1-unequal",
    "X2_tough_q": "X2-tough",
    "X2_tough_p": "X2-tough",
    "X2_entry_q": "X2-entry",
    "X2_entry_p": "X2-entry-prices",
    "X2_threat_q": "X2-threat",
    "X2_equal_threat_q": "X2-equal-threat",
    "X2_equal_threat_p": "X2-equal-threat",
    "X2_k_bound": "X2-direction",
    "X3_F": "X3-order-of-moves",
    "X3_toll_share": "X3-two-thirds",
    "X3_toll_share_untaxed": "X3-two-thirds-base",
    "X3_toll_general": "X3-sloping-demand",
    "X3_own_toll_1": "X3-by-carrier",
    "X3_single_toll": "X3-single-total",
    "X3_single_gap_1": "X3-single-split",
    "X3_single_loss": "X3-single-loss",
    "X3_slot_price": "X3-slots",
    "X3_equal_parts_loss": "X3-history",
    "X3_rule_leader_profit": "X3-rule-leader",
}


def _only(roots: list[sp.Expr], keep) -> sp.Expr:
    kept = [root for root in roots if keep(root)]
    assert len(kept) == 1, kept
    return sp.simplify(kept[0])


def _numerator(expr: sp.Expr) -> sp.Expr:
    return sp.numer(sp.together(sp.factor(expr)))


def _root_in_unit(expr: sp.Expr) -> sp.Expr:
    """The one value of ``g`` inside (0, 1) at which ``expr`` is zero."""
    found = []
    for factor, _ in sp.factor_list(_numerator(expr))[1]:
        if factor.free_symbols != {x.g}:
            continue
        poly = sp.Poly(factor, x.g)
        roots = sp.solve(factor, x.g) if poly.degree() <= 2 else poly.real_roots()
        found += [root for root in roots if root.is_real and 0 < float(root) < 1]
    assert len(found) == 1, found
    return found[0]


def truth() -> dict[str, object]:
    """Every expected answer, computed by the repository's functions."""
    held = {row["id"]: row["holds"] and row["control_rejected"] for row in x.verify()}
    assert all(held[check] for check in CHECK_OF.values())

    x1, nash, joined = x.fringe_stage(), x.simultaneous_fringe(), x.merger()
    neutral = joined["neutral_saving"]
    pays = _only(
        sp.solve(_numerator(joined["gain"]), x.saving),
        lambda root: u._positive(joined["merged_flights"].subs(x.saving, root)),
    )
    assert u._equal(pays, x.paying_saving())
    two = x._unequal([u.M + x.g_1, u.M - x.g_1])

    qty, prc = x.effort_response("quantities"), x.effort_response("prices")
    no_share = {x.psi: 0}
    entry_q = u._solve(_numerator(qty["entry"].subs(no_share)), x.t)
    entry_p = u._solve(_numerator(prc["entry"].subs(no_share)), x.t)
    assert u._equal(entry_q, x.entry_threshold()) and u._equal(entry_p, x.entry_threshold("prices"))
    threat_q = _only(
        sp.solve(_numerator(qty["threat"].subs(no_share)), x.t),
        lambda root: u._positive(x._in_unit(root - x.g / 2, x.g)),
    )
    assert u._equal(threat_q, x.threat_threshold())
    equal = {x.t: 1}
    market = x.route_market("quantities")
    curvature = sp.diff(market["incumbent"] - x.k * x.e**2 / 2, x.e, 2)

    rule = x.one_toll()
    pair = {key: x._duopoly(expr) for key, expr in rule.items()}
    untaxed = x._duopoly(rule["F"].subs(x.T, 0))
    case = _apart
    return {
        "X1_F": x1["F"],
        "X1_internalised_share": x1["internalised_share"],
        "X1_merger_neutral": neutral,
        "X1_merger_change": joined["change"],
        "X1_merger_HHI_rise": sp.simplify(joined["HHI_after"].subs(x.saving, neutral) - x1["HHI"]),
        "X1_merger_pays": pays,
        "X1_simultaneous_F": nash["F"],
        "X1_pinned_share": sp.limit(nash["share_gap"], x.E, sp.oo),
        "X1_unequal_F": two["F"],
        "X2_tough_q": u._solve(qty["tough"], x.psi),
        "X2_tough_p": u._solve(prc["tough"], x.psi),
        "X2_entry_q": entry_q,
        "X2_entry_p": entry_p,
        "X2_threat_q": threat_q,
        "X2_equal_threat_q": _root_in_unit(qty["threat"].subs(no_share).subs(equal)),
        "X2_equal_threat_p": _root_in_unit(prc["threat"].subs(no_share).subs(equal)).evalf(12),
        "X2_k_bound": u._solve(curvature, x.k),
        "X3_F": rule["F"],
        "X3_toll_share": sp.simplify(pair["toll"] / x._duopoly(u.theta * rule["F_efficient"])),
        "X3_toll_share_untaxed": sp.simplify(pair["toll"] / (u.theta * untaxed)),
        "X3_toll_general": rule["toll"],
        "X3_own_toll_1": case["own_tolls"][0],
        "X3_single_toll": case["single_toll"],
        "X3_single_gap_1": sp.simplify(case["single_flights"][0] - case["f_star"][0]),
        "X3_single_loss": x.split_loss(case, case["single_flights"]),
        "X3_slot_price": case["slot_price"],
        "X3_equal_parts_loss": x.split_loss(case, [case["F_star"] / 2] * 2),
        "X3_rule_leader_profit": _led["leader_profit"],
    }


def parse(text: object) -> object:
    """A sympy expression built only from the allowed names. None if unusable."""
    if text is None:
        return None
    s = str(text).strip().strip("`").replace("^", "**")
    if not s or not ALLOWED.match(s):
        return None
    names = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", s))
    if not names <= (set(SYM) | {"sqrt"}):
        return None
    try:
        return sp.sympify(parse_expr(s, local_dict={**SYM, "sqrt": sp.sqrt}, evaluate=True))
    except Exception:
        return None


def _common(expr: sp.Expr) -> sp.Expr:
    """One language for both sides: the refill written with the supply slope."""
    return sp.sympify(expr).subs(x.r, x.E / (1 + x.E))


RANGES = {
    "g": (0.05, 0.95),
    "psi": (0.05, 0.95),
    "E": (0.2, 3.0),
    "m": (2.5, 6.0),
    "k_f": (1.0, 4.0),
    "z": (0.01, 0.15),
    "g_1": (0.01, 0.1),
    "T": (-0.1, 0.1),
    "A_1": (2.0, 3.0),
    "A_2": (1.0, 2.0),
    "t": (0.6, 1.4),
}


def same(given: object, expected: object, decimal: bool = False) -> tuple[bool, str]:
    if given is None:
        return False, "no answer"
    if decimal:
        try:
            return abs(float(given) - float(expected)) <= TOLERANCE, "decimal"
        except Exception:
            return False, "not a number"
    g, t = _common(given), _common(expected)
    try:
        if sp.simplify(g - t) == 0:
            return True, "symbolic"
    except Exception:
        pass
    rng = random.Random(20261222)
    free = sorted((g.free_symbols | t.free_symbols), key=lambda s: s.name)
    for _ in range(8):
        point = {s: sp.Float(rng.uniform(*RANGES.get(s.name, (0.2, 2.0)))) for s in free}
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
        parsed = parse(raw)
        ok, how = same(parsed, t, key in DECIMAL)
        if raw is not None and parsed is None:
            how = "format"
        out[key] = {"given": raw, "ok": ok, "how": how}
    return out


def agree(raws: list[object], key: str) -> bool:
    """All the answers are usable and algebraically equal to the first."""
    parsed = [parse(r) for r in raws]
    if any(p is None for p in parsed):
        return False
    return all(same(p, parsed[0], key in DECIMAL)[0] for p in parsed[1:])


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
            count = sum(1 for q in parsed if q is not None and same(q, p, key in DECIMAL)[0])
            if count > best_n:
                best, best_n = i, count
        final[key] = raws[best]
    return {"answers": final}


def selftest() -> None:
    t = truth()
    text = {k: (f"{float(v):.2f}" if k in DECIMAL else sp.sstr(v)) for k, v in t.items()}
    rewritten = {
        k: (text[k] if k in DECIMAL else sp.sstr(sp.expand(sp.together(_common(v)))))
        for k, v in t.items()
    }
    planted = {
        k: (f"{float(v) + 0.02:.2f}" if k in DECIMAL else sp.sstr(v + 1)) for k, v in t.items()
    }
    for label, sheet in (
        ("expected answers", text),
        ("the same, rewritten", rewritten),
        ("planted wrong answers", planted),
    ):
        got = score({"answers": sheet}, t)
        print(f"selftest: {label} accepted {sum(r['ok'] for r in got.values())}/{len(t)}")
    print(f"items: {len(t)}; checks they ask for: {len(set(CHECK_OF.values()))} of {len(x.CHECKS)}")
    for k in t:
        print(f"  {k:24s} {CHECK_OF[k]:20s} {text[k]}")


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
        arms["B_vote_3x_opus"] = vote([sheets[k] for k in ("opus_1", "opus_2", "opus_3")], keys)
    if "referee" in sheets:
        arms["C_seminar_referee"] = sheets["referee"]
    if all(k in sheets for k in SEEN_BY_REFEREE):
        arms["D_vote_opus_sonnet_haiku"] = vote([sheets[k] for k in SEEN_BY_REFEREE], keys)
    table = {name: score(sheet, t) for name, sheet in {**sheets, **arms}.items()}
    present = [p for p in PROPOSERS if p in table]
    missed_by_all = [k for k in keys if present and all(not table[p][k]["ok"] for p in present)]
    kept = [k for k in keys if k not in missed_by_all]
    results: dict[str, object] = {
        "n_items": len(keys),
        "scores": {n: sum(r["ok"] for r in s.values()) for n, s in table.items()},
        "missed_by_all_proposers": missed_by_all,
        "scores_without_those": {n: sum(s[k]["ok"] for k in kept) for n, s in table.items()},
        "n_items_without_those": len(kept),
        "wrong": {n: [k for k, r in s.items() if not r["ok"]] for n, s in table.items()},
        "detail": table,
    }
    if "C_seminar_referee" in table and "D_vote_opus_sonnet_haiku" in table:
        ref, maj = table["C_seminar_referee"], table["D_vote_opus_sonnet_haiku"]
        disputed = [
            k
            for k in keys
            if not agree([sheets[s].get("answers", {}).get(k) for s in SEEN_BY_REFEREE], k)
        ]
        consensus_wrong = [
            k for k in keys if k not in disputed and not table[SEEN_BY_REFEREE[0]][k]["ok"]
        ]
        results["referee"] = {
            "disputed": disputed,
            "disputed_right": [k for k in disputed if ref[k]["ok"]],
            "repairs": [k for k in keys if ref[k]["ok"] and not maj[k]["ok"]],
            "damage": [k for k in keys if maj[k]["ok"] and not ref[k]["ok"]],
            "wrong_consensus": consensus_wrong,
            "wrong_consensus_caught": [k for k in consensus_wrong if ref[k]["ok"]],
        }
        a, b, c = (
            results["scores"][n] for n in ("A_single_opus", "B_vote_3x_opus", "C_seminar_referee")
        )
        results["criterion"] = {
            "ceiling": a == len(keys),
            "C_minus_A": c - a,
            "C_minus_B": c - b,
            "seminar_supported": (c - a >= 2) and (c >= b),
        }
    (HERE / "results.json").write_text(
        json.dumps(results, indent=1, ensure_ascii=False, default=str) + "\n"
    )
    width = max(len(n) for n in table)
    for name, s in table.items():
        wrong = [f"{k} ({r['how']})" for k, r in s.items() if not r["ok"]]
        print(
            f"{name:{width}s}  {results['scores'][name]:2d}/{len(keys)}  wrong: {', '.join(wrong) or '-'}"
        )
    for key in ("missed_by_all_proposers", "referee", "criterion"):
        if key in results:
            print(key, json.dumps(results[key]))


if __name__ == "__main__":
    main()
