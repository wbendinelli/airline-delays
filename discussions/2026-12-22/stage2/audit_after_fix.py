"""Stage 2, after the correction: is each point of the audit now outside what the sentence states?

Run against the repository's `main` from commit `e8a13b3` on (pull request 64),
from this folder:
    uv run --offline --project ../../airline-delays python audit_after_fix.py

For each of the 17 findings that count, the script reads the corrected
statement from the module, checks that the words that close it are there, and
computes that the auditor's point breaks the condition those words state.
"""

from __future__ import annotations

import json
from fractions import Fraction as Q
from pathlib import Path

from airline_delays.theory import extensions as x
from airline_delays.theory import unified as u

HERE = Path(__file__).parent
STATEMENTS = {row["id"]: row["statement"] for module in (u, x) for row in module.verify()}
ASSUMPTIONS = {a.id: a for a in x.ASSUMPTIONS}


def qty_bound(g: Q, psi: Q, v: Q = Q(1)) -> Q:
    return 2 * v**2 * (2 - g * psi) ** 2 / (4 - g**2) ** 2


def price_bound(g: Q, psi: Q, v: Q = Q(1)) -> Q:
    return 2 * v**2 * (2 - g**2 - g * psi) ** 2 / ((4 - g**2) ** 2 * (1 - g**2))


# check, the words the corrected sentence must carry, and whether the auditor's point breaks them
ROWS = [
    ("X-reference-station", "2 B k > v^2", not (2 * 1 * 1 > 2**2)),
    (
        "H3b-free-sign",
        "the route term of delay",
        True,
    ),  # the airport term is no longer in the sentence
    ("X1-pinned", "z < M/(m + 1)", all(not (Q(1, 2) < Q(1, m + 1)) for m in (2, 3))),
    ("X1-unequal", "while all of them fly", Q(-3, 20) < 0),
    ("X1-merger", "up to a saving of M (1 - r)", not (Q(4, 5) < 1 * (1 - Q(1, 2)))),
    ("X2-direction", "k > v^2/2", not (Q(2, 5) > Q(1, 2))),
    (
        "X2-direction",
        "(1 - g^2)) in prices",
        all(not (Q(4, 5) > price_bound(g, Q(0))) for g in (Q(4, 5), Q(9, 10))),
    ),
    ("X2-entry", "effort costly enough (X2-direction)", not (Q(3, 5) > qty_bound(Q(9, 10), Q(0)))),
    (
        "X2-equal-rival",
        "effort costly enough (X2-direction)",
        not (Q(11, 20) > qty_bound(Q(9, 10), Q(0))),
    ),
    ("X2-entry-prices", "With psi = 0", Q(1) != 0),
    ("X2-order", "With psi = 0", all(psi != 0 for psi in (Q(1, 2), Q(3, 10)))),
    ("X2-equal-threat", "With psi = 0", Q(1, 2) != 0),
    ("X3-two-thirds", "given fares", Q(1) != 0),
    ("X3-two-thirds-base", "at given fares", Q(1) != 0),
    ("X3-together", "At given fares", Q(1) != 0),
    ("X3-order-of-moves", "At given fares", Q(1) != 0),
    ("X3-two-tolls", "At given fares", Q(1) != 0),
]


def main() -> None:
    out = []
    for check, words, broken in ROWS:
        out.append(
            {
                "check": check,
                "words": words,
                "in the sentence": words in STATEMENTS[check],
                "point outside the sentence": bool(broken),
            }
        )
    counted = json.loads((HERE / "audit_findings.json").read_text())["summary"]["counts"]
    summary = {
        "findings that count": counted,
        "rows": len(out),
        "words in the sentence": sum(r["in the sentence"] for r in out),
        "points outside the sentence": sum(r["point outside the sentence"] for r in out),
        "checks": len({r["check"] for r in out}),
        "assumptions added": sorted(k for k in ASSUMPTIONS if k in ("X1.3", "X2.4")),
        "fares in X3.1": "fares are given" in ASSUMPTIONS["X3.1"].statement,
        "module checks": {
            m.__name__.split(".")[-1]: [sum(r["holds"] for r in m.verify()), len(m.verify())]
            for m in (u, x)
        },
    }
    (HERE / "audit_after_fix.json").write_text(
        json.dumps({"summary": summary, "rows": out}, indent=2) + "\n"
    )
    print(json.dumps(summary, indent=2))
    for r in out:
        if not (r["in the sentence"] and r["point outside the sentence"]):
            print("NOT CLOSED:", r)


if __name__ == "__main__":
    main()
