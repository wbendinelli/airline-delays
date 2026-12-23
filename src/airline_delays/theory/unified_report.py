"""Writes the game of :mod:`airline_delays.theory.unified`: ``unified.json``, ``unified.md``, one figure.

Three sources are kept apart. The checks and the expressions come from the
symbolic module. The illustration evaluates those expressions at one set of
round numbers, chosen to be readable and not calibrated. The coefficients of
the article, and this repository's re-estimates of them, are read from
``reports/replication/results.json``; none is typed here.
"""

from __future__ import annotations

import json
import textwrap
from dataclasses import asdict
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import sympy as sp

from airline_delays import paths
from airline_delays.theory import unified as u
from airline_delays.theory.sapians_style import COLORS, apply, save

RESULTS = paths.REPO_ROOT / "reports" / "replication" / "results.json"
FIGURE = "figures/unified_two_concentrations.svg"
#: Two-sided 95% normal interval, for the bars of the figure.
Z95 = 1.96

#: Round numbers for the illustration. ``theta = (v_a + kappa) delta`` = 1.
PARAMETERS: dict[sp.Symbol, sp.Rational] = {
    u.M: sp.Integer(12),
    u.beta: sp.Integer(1),
    u.theta: sp.Integer(1),
    u.delta: sp.Rational(1, 2),
    u.v: sp.Rational(1, 2),
    u.k: sp.Integer(2),
    u.phi: sp.Integer(1),
    u.sigma: sp.Integer(1),
    u.omega: sp.Rational(5, 2),
}
#: Regressor, hypothesis, term of the equation, sign in the game. ``None``: no sign imposed.
REGRESSORS: tuple[tuple[str, str, str, str | None], ...] = (
    ("maxcthhi", "H1", "delta F(H_a): congestion at the airport", "-"),
    ("rthhi", "H2", "e(H_r): on-time effort on the route", "+"),
    ("maxalccfu", "H3a", "delta (1 - x) F: the incumbents' scheduling response", None),
    ("lcc", "H3b", "a shift in e: the incumbents' response on the route", None),
)


def _num(expr: Any, **values: Any) -> float:
    names = {str(sym): sym for sym in getattr(expr, "free_symbols", set())}
    given = {names[key]: value for key, value in values.items() if key in names}
    value = sp.sympify(expr).subs(given).subs(PARAMETERS)
    return float(f"{float(value):.6g}")


# ------------------------------------------------------------- illustration
def illustration() -> dict[str, Any]:
    """The expressions at :data:`PARAMETERS`. Units are arbitrary."""
    air, toll = u.airport_stage(), u.toll_stage()
    shares = [sp.Rational(1, i) for i in (4, 3, 2, 1)]
    half, third = sp.Rational(1, 2), sp.Rational(1, 3)
    after = {"H_0": half, "gap": half - third}
    offset = u.full_offset_response().subs({u.H_0: half, u.gap: half - third})
    F_C, F_0 = air["F_cournot"], air["F_no_internalisation"]
    F_1, F_PT = air["F_internalisation_only"], air["F_price_taking"]
    slope = u.congestion_slope()
    unit_cost = {"v_a": 1, "kappa": 1, "H_a": half}
    return {
        "label": "round numbers, not calibrated; units are arbitrary",
        "parameters": {str(sym): float(value) for sym, value in PARAMETERS.items()},
        "airport": [
            {
                "H_a": float(h),
                "F": _num(u.traffic(), H_a=h),
                "delay": _num(u.delay(), H_a=h, H_r=half),
            }
            for h in shares
        ],
        "route": [
            {
                "H_r": float(h),
                "effort": _num(u.route_stage()["effort"], H_r=h),
                "delay": _num(u.delay(), H_a=half, H_r=h),
            }
            for h in shares
        ],
        "symmetry_threshold": _num(u.symmetric_threshold()),
        "entry": {
            "H_a_before": float(half),
            "H_a_after": _num(third),
            "F_before": _num(u.traffic(), H_a=half),
            "F_after": _num(u.traffic(), H_a=third),
            "full_offset_response": _num(offset),
            "delay_change": {
                "no response": _num(u.entry_effect(), x=0, **after),
                "full offset": _num(u.entry_effect(), x=offset, **after),
                "response of 0.2": _num(u.entry_effect(), x=sp.Rational(1, 5), **after),
            },
        },
        "extension_efficiency": {
            "n_star": _num(toll["n_star"]),
            "H_star": _num(toll["H_star"]),
            "F_efficient": _num(toll["F_efficient"]),
            "toll_by_carriers": {str(i): _num(toll["toll"], n=i) for i in (1, 2, 3, 4)},
            "internalisation_part_of_the_cut_two_carriers": {
                "added_last": _num((F_0 - F_C) / (F_PT - F_C), n=2),
                "added_first": _num((F_PT - F_1) / (F_PT - F_C), n=2),
            },
        },
        "extension_congestion": [
            {
                "delta": float(d),
                "slope_at_H_a_one_half": _num(slope.subs(u.delta, d), **unit_cost),
            }
            for d in (sp.Rational(1, 4), half, sp.Integer(1), sp.Integer(2))
        ],
    }


def duopolies_of_chapter_3(model: dict[str, Any]) -> dict[str, Any]:
    """HHI and traffic of the two linear duopolies of ``model.json``."""
    out = {}
    for name in ("cournot", "stackelberg"):
        case = model["examples"]["linear"][name]
        shares = (case["f1"] / case["F"], case["f2"] / case["F"])
        out[name] = {"HHI": float(f"{sum(a * a for a in shares):.6g}"), "F": case["F"]}
    return out


# ------------------------------------------------------------ the estimates
def _cell(table: dict[str, Any], column: str, variable: str) -> dict[str, Any] | None:
    published = table["published"]["columns"][column]
    if variable not in published["b"]:
        return None
    again = table["replicated"]["columns"][column]
    b = published["b"][variable]
    return {
        "published_b": b,
        "published_se": published["se"][variable],
        "published_stars": published["stars"][variable],
        "published_sign": "+" if b > 0 else "-",
        "reestimated_b": round(again["b"][variable], 4),
        "reestimated_se": round(again["se"][variable], 4),
    }


def estimates(results: dict[str, Any] | None = None) -> dict[str, Any]:
    """Table 3, column (2), beside the game's signs; Table 4, columns (1) to (3)."""
    results = json.loads(RESULTS.read_text(encoding="utf-8")) if results is None else results
    t3, t4 = results["table3"], results["table4"]
    regressors = []
    for variable, hypothesis, term, sign in REGRESSORS:
        cell = _cell(t3, "2", variable)
        assert cell is not None
        agrees = None if sign is None else cell["published_sign"] == sign
        regressors.append(
            {
                "variable": variable,
                "hypothesis": hypothesis,
                "term": term,
                "sign_in_the_game": sign,
                **cell,
                "agrees": agrees,
            }
        )
    omission = {
        column: {variable: _cell(t4, column, variable) for variable in ("maxcthhi", "rthhi")}
        for column in ("1", "2", "3")
    }
    changes = {}
    for variable, alone in (("maxcthhi", "2"), ("rthhi", "3")):
        both, one = omission["1"][variable], omission[alone][variable]
        assert both is not None and one is not None
        changes[variable] = {
            "column_alone": alone,
            "both": both["published_b"],
            "alone": one["published_b"],
            "change": round(one["published_b"] - both["published_b"], 4),
            "se_both": both["published_se"],
            "se_alone": one["published_se"],
            "stars_both": both["published_stars"],
            "stars_alone": one["published_stars"],
            "reestimated_change": round(one["reestimated_b"] - both["reestimated_b"], 4),
        }
    return {
        "source": "reports/replication/results.json: table3 and table4, published and replicated",
        "n_obs_published": t3["published"]["columns"]["2"]["stats"]["n_obs"],
        "n_obs_reestimated": t3["replicated"]["columns"]["2"]["stats"]["n_obs"],
        "correlation_published": results["table2"]["published"]["correlation"]["maxcthhi"]["rthhi"],
        "table3_column_2": regressors,
        "table4": omission,
        "table4_changes": changes,
        "note": "The change between columns is not tested, here or in the article.",
    }


# -------------------------------------------------------------------- build
def build(model: dict[str, Any], results: dict[str, Any] | None = None) -> dict[str, Any]:
    """The ``unified.json`` payload; raises if a check fails or a control passes."""
    checks = u.verify()
    failed = [c["id"] for c in checks if not (c["holds"] and c["control_rejected"])]
    if failed:
        raise RuntimeError(f"checks of theory.unified that fail or cannot fail: {failed}")
    marks = [c["mark"] for c in checks]
    return {
        "meta": {
            "generated_by": "airline-delays theory",
            "sympy": sp.__version__,
            "n_checks": len(checks),
            "n_by_mark": {mark: marks.count(mark) for mark in dict.fromkeys(marks)},
            "status": "Exposition, not a test: the article has no formal model, this game was "
            "written after its estimates were published, and nothing in it is estimated.",
        },
        "assumptions": [asdict(item) for item in u.ASSUMPTIONS],
        "expressions": u.expressions(),
        "checks": checks,
        "illustration": illustration(),
        "duopolies_of_chapter_3": duopolies_of_chapter_3(model),
        "estimates": estimates(results),
    }


# ------------------------------------------------------------------- figure
def draw(payload: dict[str, Any], path: Path) -> None:
    """Top: the two channels of the game. Bottom: Table 4, together and one at a time."""
    apply()
    fig, axes = plt.subplots(2, 2, figsize=(6.8, 6.8))
    fig.subplots_adjust(left=0.10, right=0.97, top=0.80, bottom=0.18, hspace=0.55, wspace=0.26)
    grid = [0.2 + 0.8 * i / 60 for i in range(61)]
    half = sp.Rational(1, 2)
    shown = payload["illustration"]
    panels = (
        (axes[0][0], "airport", "H_a", COLORS["terracotta"], "Airport concentration, $H_a$"),
        (axes[0][1], "route", "H_r", COLORS["blue"], "Route concentration, $H_r$"),
    )
    heads = (
        "Game, airport: less delay with concentration",
        "Game, route: more delay with concentration",
    )
    for (ax, block, name, color, label), head in zip(panels, heads, strict=True):
        other = "H_r" if name == "H_a" else "H_a"
        curve = [_num(u.delay(), **{name: h, other: half}) for h in grid]
        ax.plot(grid, curve, color=color)
        for row in shown[block]:
            ax.plot(row[name], row["delay"], marker="o", markersize=4.5, color=color)
        ax.set_xlabel(label)
        ax.set_xlim(0.15, 1.05)
        ax.set_ylim(0.4, 1.9)
        ax.set_title(head, loc="left", fontsize=8.5, pad=6)
    axes[0][0].set_ylabel("Delay (arbitrary units)")

    changes = payload["estimates"]["table4_changes"]
    table = payload["estimates"]["table4"]
    rows = (
        (
            axes[1][0],
            "maxcthhi",
            COLORS["terracotta"],
            "Estimate, airport HHI",
            "route HHI left out",
        ),
        (axes[1][1], "rthhi", COLORS["blue"], "Estimate, route HHI", "airport HHI left out"),
    )
    for ax, variable, color, head, left_out in rows:
        for y, column in ((1.0, "1"), (0.0, changes[variable]["column_alone"])):
            cell = table[column][variable]
            for kind, dy, face in (("published", 0.10, color), ("reestimated", -0.16, "none")):
                b, se = cell[f"{kind}_b"], cell[f"{kind}_se"]
                ax.plot([b - Z95 * se, b + Z95 * se], [y + dy] * 2, color=color, linewidth=1.1)
                ax.plot(
                    b, y + dy, marker="o", markersize=6, markeredgecolor=color, markerfacecolor=face
                )
            ax.annotate(
                f"{cell['published_b']:+.4f}{cell['published_stars']}",
                xy=(cell["published_b"], y + 0.10),
                xytext=(0, 7),
                textcoords="offset points",
                ha="center",
                fontsize=7.5,
                fontweight="bold",
                color=color,
            )
            text = "both in" if column == "1" else left_out
            ax.annotate(
                f"col. ({column}), {text}",
                xy=(0, y - 0.36),
                xycoords=("axes fraction", "data"),
                xytext=(2, 0),
                textcoords="offset points",
                fontsize=7,
                color=COLORS["muted"],
                va="center",
                bbox={"facecolor": COLORS["paper"], "edgecolor": "none", "pad": 1.0},
            )
        ax.axvline(0, color=COLORS["dark"], linewidth=0.9)
        ax.set_ylim(-0.55, 1.55)
        ax.set_yticks([])
        ax.grid(False)
        ax.set_title(head, loc="left", fontsize=8.5, pad=6)
        ax.set_xlabel("Coefficient on the ODDS of delay")
    axes[1][0].set_xlim(-2.8, 0.4)
    axes[1][1].set_xlim(-0.6, 1.9)
    fig.text(
        0.10,
        0.965,
        "The route coefficient is the one that needs\nthe airport term beside it",
        fontsize=11,
        fontweight="bold",
        color=COLORS["dark"],
        va="top",
    )
    fig.text(
        0.10,
        0.885,
        "Top: the game at round numbers, not calibrated. Bottom: the article's Table 4, 2SGMM.",
        fontsize=8,
        color=COLORS["muted"],
        va="top",
    )
    note = (
        "Filled: published. Hollow: re-estimated here. Bars: 95% interval from the standard error "
        "of each column. Stars: *** 1%, ** 5%, * 10%. The change between columns is not tested; it "
        "is of the size of the standard errors. The game predicts signs, not sizes."
    )
    fig.text(
        0.10,
        0.015,
        "\n".join(textwrap.wrap(note, 112)),
        fontsize=7,
        color=COLORS["muted"],
        va="bottom",
        linespacing=1.35,
    )
    save(fig, path)


# ----------------------------------------------------------------- markdown
def _tex(expr: Any) -> str:
    return sp.latex(expr, symbol_names={u.e_bar: r"\bar{e}", u.gap: r"(H_{0} - H_{1})"})


def _derivations() -> list[tuple[str, list[str | sp.Basic]]]:
    """Heading, then sentences and expressions in reading order; expressions are derived, not typed."""
    d = u.derived()
    air = u.airport_stage()
    own = u.f_i * (u.M - (u.beta + u.theta) * (u.f_i + u.R))
    channel = u.phi * u.sigma * u.omega * (u.m - 1) / u.m * u.q * (u.e - u.e_bar)
    contested = (1 - u.P_e) * (u.Pi_M + u.b_M * u.s) + u.P_e * (u.Pi_D + u.b_D * u.s)
    return [
        (
            "H1: the airport stage",
            [
                "A carrier with $`f_i`$ flights against $`R`$ rival flights earns",
                own,
                "Its first-order condition is this derivative, set to zero.",
                sp.expand(sp.diff(own, u.f_i)),
                (
                    "With symmetric carriers $`f_i = F/n`$ and $`R = F(n-1)/n`$. Solving for total "
                    "traffic, with $`H_a = 1/n`$:"
                ),
                sp.Eq(u.F, d["airport.F_of_H_a"]),
                (
                    "If the carrier held the delay of its own flights fixed, the condition would lose "
                    "$`\\theta f_i`$. Divided by the full damage $`\\theta F`$, that term is the "
                    "internalised share:"
                ),
                air["internalised_share"],
                "Delay falls with concentration because the derivative is negative term by term:",
                d["delay.d_H_a"],
            ],
        ),
        (
            "H2: the route stage",
            [
                "To the profit per passenger, the market-share channel adds",
                channel,
                (
                    "The condition for effort, divided by $`q`$, is linear in $`e`$ and does not "
                    "involve the rivals' effort, so each carrier has a dominant choice. With "
                    "$`H_r = 1/m`$:"
                ),
                sp.Eq(u.e, sp.collect(sp.expand(d["route.effort"] * u.k), u.phi) / u.k),
                "Delay is $`\\delta F - e`$, so its slope in route concentration is constant:",
                d["delay.d_H_r"],
            ],
        ),
        (
            "Section 2.3: one profit function",
            [
                (
                    "Let the value of effort also enter what a flight is worth, on a share $`w`$ of "
                    "each carrier's flights. Effort does not change. Traffic becomes"
                ),
                sp.Eq(u.F, d["joint.F"]),
                (
                    "It still falls in $`H_a`$, with slope $`-F/(1 + H_a)`$. In $`H_r`$ it rises, "
                    "because a concentrated route saves on effort that only moved passengers between "
                    "carriers. The slope of delay in $`H_r`$ is then the constant slope above plus a "
                    "positive term, and it is no longer constant."
                ),
            ],
        ),
        (
            "Section 2.3: route symmetry",
            [
                "With $`H_r = H_a = H`$ the slope of delay is",
                d["symmetry.slope"],
                "It increases in $`H`$ and is zero at",
                d["symmetry.threshold"],
            ],
        ),
        (
            "Section 5: one concentration left out",
            [
                (
                    "Let $`d = a H_a + b H_r + u`$ with $`a < 0 < b`$, variances $`V_a`$ and $`V_r`$ "
                    "and covariance $`C > 0`$. The projection on airport concentration alone has slope"
                ),
                d["short.airport_alone"],
                "and the projection on route concentration alone has slope",
                d["short.route_alone"],
                (
                    "Each moves against its own sign. For both to pass zero, $`bC > |a|V_a`$ and "
                    "$`|a|C > bV_r`$ would have to hold; multiplied, they need $`C^2 > V_a V_r`$, "
                    "which no covariance allows."
                ),
            ],
        ),
        (
            "H3a: entry and a route the entrant does not fly",
            [
                (
                    "Entry lowers airport concentration from $`H_0`$ to $`H_1`$ and the incumbents "
                    "move a share $`x`$ of the flights in the peak, the entrant's included. The "
                    "route term cancels. The change in delay is zero at"
                ),
                sp.Eq(u.x, d["entry.full_offset_response"]),
                (
                    "Below that response delay rises, above it delay falls. For any $`x > 0`$ it "
                    "rises less than with $`x = 0`$."
                ),
            ],
        ),
        (
            "H3: why no sign is imposed",
            [
                (
                    "The incumbent chooses its schedule $`s`$ at a cost $`k_s s^2/2`$ before it knows "
                    "whether the entrant, which arrives with probability $`P`$, will be on the route. "
                    "Net of that cost, it maximises"
                ),
                contested,
                "Against the schedule it keeps with no entrant in the city, the response is",
                d["entry.anticipation"],
                "It is positive if $`b_D > b_M`$ and negative if $`b_D < b_M`$.",
            ],
        ),
        (
            "Extension: if the schedule also deters",
            [
                (
                    "Let the probability of entry fall with $`s`$. The marginal value of moving away "
                    "from the schedule without the entrant is"
                ),
                u.scheduling_response()["deterrence_in_G"],
                (
                    "with $`G = \\Pi_M - \\Pi_D`$ at that schedule. The first term is deterrence. The "
                    "article does not state it."
                ),
            ],
        ),
    ]


def _yes(value: bool) -> str:
    return "yes" if value else "no"


def _g(value: float) -> str:
    return f"{value:g}"


def write_markdown(payload: dict[str, Any]) -> str:
    lines: list[str] = []
    add = lines.append

    def table(header: list[str], rows: list[list[str]]) -> None:
        add("| " + " | ".join(header) + " |")
        add("|" + "---|" * len(header))
        for row in rows:
            add("| " + " | ".join(row) + " |")
        add("")

    meta, shown, est = payload["meta"], payload["illustration"], payload["estimates"]
    add("# One game for two literatures: derivations and checks")
    add("")
    add(f"{meta['status']} Generated by `{meta['generated_by']}`; do not edit.")
    add("")
    add(
        "The chapter that explains the game is `docs/study/09-one-game-for-two-literatures.md`. "
        "**Formalisation**: the article says it in words. **Extension**: it does not. "
        "**Variant**: not adopted."
    )
    add("")
    add("## 1. Assumptions")
    add("")
    table(
        ["", "statement", "source"],
        [[a["id"], a["statement"], a["source"]] for a in payload["assumptions"]],
    )
    add("## 2. Derivations")
    add("")
    for heading, steps in _derivations():
        add(f"### {heading}")
        add("")
        for step in steps:
            if isinstance(step, str):
                add(step)
            else:
                add("```math")
                add(_tex(step))
                add("```")
            add("")
    add(f"## 3. The {meta['n_checks']} checks")
    add("")
    add(
        "The control is a neighbouring false statement put through the same test. A check counts "
        "only if it holds and its control is rejected."
    )
    add("")
    table(
        ["check", "mark", "kind", "statement", "article", "holds", "control, rejected"],
        [
            [
                f"`{c['id']}`",
                c["mark"],
                c["kind"],
                c["statement"].replace("|", "\\|"),
                c["article"],
                _yes(c["holds"]),
                f"{c['control']}: {_yes(c['control_rejected'])}",
            ]
            for c in payload["checks"]
        ],
    )
    add("## 4. Illustration")
    add("")
    given = ", ".join(f"{name} = {_g(value)}" for name, value in shown["parameters"].items())
    add(f"{shown['label'].capitalize()}: {given}.")
    add("")
    table(
        ["H", "traffic at H_a = H", "delay, H_r = 0.5", "effort at H_r = H", "delay, H_a = 0.5"],
        [
            [_g(a["H_a"]), _g(a["F"]), _g(a["delay"]), _g(r["effort"]), _g(r["delay"])]
            for a, r in zip(shown["airport"], shown["route"], strict=True)
        ],
    )
    entry = shown["entry"]
    add(
        f"Entry that takes H_a from {_g(entry['H_a_before'])} to {_g(entry['H_a_after'])} raises "
        f"traffic from {_g(entry['F_before'])} to {_g(entry['F_after'])}. On a route the entrant "
        "does not fly, delay changes by "
        + ", ".join(f"{_g(v)} ({key})" for key, v in entry["delay_change"].items())
        + f". The full offset is x = {_g(entry['full_offset_response'])}. Under route symmetry the "
        f"slope changes sign at H = {_g(shown['symmetry_threshold'])}."
    )
    add("")
    eff = shown["extension_efficiency"]
    part = eff["internalisation_part_of_the_cut_two_carriers"]
    add(
        f"Extension: traffic is efficient at n* = {_g(eff['n_star'])}, H_a* = {_g(eff['H_star'])}; "
        "the toll by number of carriers is "
        + ", ".join(f"{_g(v)} (n = {key})" for key, v in eff["toll_by_carriers"].items())
        + ". With two carriers, internalisation is "
        f"{_g(part['added_last'])} of the traffic cut if counted last and "
        f"{_g(part['added_first'])} if counted first."
    )
    add("")
    table(
        ["delta", "slope of delay in H_a, at H_a = 0.5"],
        [
            [_g(row["delta"]), _g(row["slope_at_H_a_one_half"])]
            for row in shown["extension_congestion"]
        ],
    )
    add("## 5. The signs beside the published estimates")
    add("")
    add(
        f"The article's Table 3, column (2), 2SGMM on the ODDS, {est['n_obs_published']:,} "
        f"observations; the re-estimate uses {est['n_obs_reestimated']:,}. Standard errors in "
        "brackets."
    )
    add("")
    table(
        ["regressor", "hypothesis", "term", "sign in the game", "published", "re-estimated"],
        [
            [
                f"`{r['variable']}`",
                r["hypothesis"],
                r["term"],
                r["sign_in_the_game"] or "none imposed",
                f"{r['published_b']:.4f} [{r['published_se']:.3f}] {r['published_stars']}".rstrip(),
                f"{r['reestimated_b']:.4f} [{r['reestimated_se']:.3f}]",
            ]
            for r in est["table3_column_2"]
        ],
    )
    add("## 6. Table 4: one concentration left out")
    add("")
    add(f"![The two concentrations, together and one at a time]({FIGURE})")
    add("")
    table(
        ["regressor", "both in, col. (1)", "alone", "change", "change, re-estimated"],
        [
            [
                f"`{name}`",
                f"{c['both']:.4f} [{c['se_both']:.3f}] {c['stars_both']}".rstrip(),
                f"{c['alone']:.4f} [{c['se_alone']:.3f}] {c['stars_alone']}".rstrip()
                + f", col. ({c['column_alone']})",
                f"{c['change']:+.4f}",
                f"{c['reestimated_change']:+.4f}",
            ]
            for name, c in est["table4_changes"].items()
        ],
    )
    add(est["note"])
    add("")
    add("## 7. The two duopolies of chapter 3")
    add("")
    table(
        ["case", "HHI", "traffic"],
        [[name, _g(c["HHI"]), _g(c["F"])] for name, c in payload["duopolies_of_chapter_3"].items()],
    )
    return "\n".join(lines).rstrip() + "\n"


def write(outdir: Path, model: dict[str, Any]) -> dict[str, Any]:
    """Write ``unified.json``, ``unified.md`` and the figure under ``outdir``."""
    payload = build(model)
    draw(payload, outdir / FIGURE)
    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    (outdir / "unified.json").write_text(text, encoding="utf-8")
    (outdir / "unified.md").write_text(write_markdown(payload), encoding="utf-8")
    return payload
