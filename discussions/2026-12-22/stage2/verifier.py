"""Shared pieces of the session verifiers.

A verifier (`verify_s<n>.py`) holds one test per statement of the session's
sheets. A test derives the object from `games.py`, compares it with the claim,
tries the statement's own false claim, and returns a `Record`. This module
parses the agents' expressions, compares expressions, and writes the ledger and
the report the closing run reads.
"""

from __future__ import annotations

import json
import random
from dataclasses import asdict, dataclass
from pathlib import Path

import games as G
import sympy as sp

HERE = Path(__file__).parent
LABELS = ("verified", "verified under a condition", "refuted", "not decided")


@dataclass
class Record:
    session: str
    sheet: str  # proposer, critic or reviser
    id: str
    label: str
    derived: str  # what algebra gets for the object
    detail: str  # one or two sentences: how it was tested, and what the false claim did
    condition: str | None = (
        None  # the region on which the claim holds, when it is narrower than stated
    )
    fails_at: str | None = None  # a point outside that region, or the point that refutes
    false_claim_rejected: bool | None = None
    switch_off_ok: bool | None = None
    novelty: str | None = None  # new, corollary, known; only for verified statements
    nearest: str | None = None  # the nearest existing check
    tested_for: str | None = None  # "symbolic number of carriers" or "two to four carriers"
    # Final sheets only, added after the freeze: does the claim go past the claims of the opening
    # sheet ("yes: ..." or "no: ..."), by the rule the protocol uses against the repository.
    beyond_opening: str | None = None
    note: str | None = (
        None  # anything about the form of the statement that the label does not carry
    )

    def __post_init__(self) -> None:
        assert self.label in LABELS, self.label
        for name in ("false_claim_rejected", "switch_off_ok"):
            value = getattr(self, name)
            if value is not None:
                setattr(self, name, bool(value))


NAMES = {
    name: getattr(G, name)
    for name in [
        "M",
        "beta",
        "theta",
        "delta",
        "v",
        "k",
        "phi",
        "sigma",
        "omega",
        "n",
        "m",
        "H_a",
        "H_r",
        "g",
        "S",
        "M_A",
        "M_B",
        "H_A",
        "H_B",
        "delta_A",
        "delta_B",
        "theta_A",
        "theta_B",
        "L_A",
        "L_B",
        "x_A",
        "x_B",
        "D",
        "lam",
        "kappa",
        "rho",
    ]
}


def run(session: str, tests: dict) -> list[Record]:
    """Apply every test whose sheet exists; a statement without a test is listed as such."""
    records = []
    for role in ("proposer", "critic", "reviser"):
        if not (HERE / "sheets" / f"{session}_{role}.json").exists():
            continue
        for key, row in statements(session, role).items():
            test = tests.get((role, key))
            if test is None:
                records.append(
                    Record(
                        session,
                        role,
                        key,
                        "not decided",
                        "no test",
                        "No test has been written for this statement.",
                    )
                )
                continue
            records.append(test(row))
    save(session, records)
    report(session, records)
    return records


def sheet(name: str) -> dict:
    return json.loads((HERE / "sheets" / f"{name}.json").read_text())


def statements(session: str, role: str) -> dict[str, dict]:
    data = sheet(f"{session}_{role}")
    rows = {
        "proposer": data.get("statements", []),
        "critic": data.get("additions", []),
        "reviser": data.get("final", []),
    }[role]
    return {row["id"]: row for row in rows}


def expr(text: str, names: dict | None = None) -> sp.Expr:
    """An agent's expression, read with the symbols of the session and nothing else."""
    names = names or {}
    return sp.sympify(text.replace("^", "**"), locals={**NAMES, **names, "sqrt": sp.sqrt})


def equal(left: sp.Expr, right: sp.Expr, positive: bool = True, trials: int = 12) -> bool:
    """Algebraic equality; if sympy cannot close it, equality at random points."""
    gap = sp.simplify(left - right)
    if gap == 0:
        return True
    free = sorted(gap.free_symbols, key=str)
    if not free:
        return bool(sp.Abs(sp.N(gap)) < 1e-9)
    rng = random.Random(20261222)
    for _ in range(trials):
        point = {
            s: sp.Rational(rng.randint(2, 97), rng.randint(2, 97))
            if positive
            else sp.Rational(rng.randint(-97, 97), rng.randint(2, 97))
            for s in free
        }
        value = gap.subs(point)
        if value.has(sp.nan, sp.zoo) or sp.Abs(sp.N(value)) > 1e-9:
            return False
    return True


def sign_on(expression: sp.Expr, points: list[dict]) -> set[int]:
    """The signs an expression takes on a list of points."""
    seen = set()
    for point in points:
        value = sp.N(expression.subs(point))
        seen.add(0 if abs(value) < 1e-12 else (1 if value > 0 else -1))
    return seen


def save(session: str, records: list[Record]) -> None:
    path = HERE / f"ledger_{session}.json"
    path.write_text(json.dumps([asdict(r) for r in records], indent=1, ensure_ascii=False) + "\n")
    for r in records:
        extra = "".join(
            f" | {name}: {value}"
            for name, value in (
                ("holds if", r.condition),
                ("fails at", r.fails_at),
                ("new", r.novelty),
                ("beyond the opening", r.beyond_opening),
            )
            if value
        )
        print(f"{session} {r.sheet:8s} {r.id:3s} {r.label}{extra}")


def report(session: str, records: list[Record]) -> None:
    """The verifier's report on the opening sheet and on the reviewer's additions."""
    lines = [
        "Each line is one statement of the two sheets. The label is one of: verified,",
        "verified under a condition (the claim holds only on a region the statement did",
        "not state), refuted, not decided (too loose to test, or it needs a primitive",
        "the session does not have).",
        "",
    ]
    for r in records:
        if r.sheet == "reviser":
            continue
        lines.append(f"- **{r.id}: {r.label}.** Algebra gets: {r.derived}. {r.detail}")
        if r.condition:
            lines.append(f"  The claim holds if: {r.condition}.")
        if r.fails_at:
            lines.append(f"  It fails at: {r.fails_at}.")
        if r.false_claim_rejected is not None:
            lines.append(
                f"  The statement's own false claim was {'rejected' if r.false_claim_rejected else 'NOT rejected: the test cannot tell the two apart'}."
            )
        if r.switch_off_ok is not None:
            lines.append(
                f"  The stated switch-off {'is' if r.switch_off_ok else 'is NOT'} what algebra gets."
            )
    (HERE / "reports" / f"{session}_round1.md").write_text("\n".join(lines) + "\n")
    final = [r for r in records if r.sheet == "reviser"]
    if final:
        out = ["The verifier on the final sheet. Same labels as in the first report.", ""]
        for r in final:
            out.append(f"- **{r.id}: {r.label}.** Algebra gets: {r.derived}. {r.detail}")
            out.append(
                f"  False claim rejected: {r.false_claim_rejected}. Switch-off confirmed: {r.switch_off_ok}. Tested for: {r.tested_for}."
            )
            out.append(
                f"  Against the repository: {r.novelty} (nearest: {r.nearest}). Beyond the opening sheet: {r.beyond_opening}."
            )
            if r.note:
                out.append(f"  Note: {r.note}")
        (HERE / "reports" / f"{session}_final.md").write_text("\n".join(out) + "\n")
