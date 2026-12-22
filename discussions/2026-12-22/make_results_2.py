"""Write the tables of RESULTS-2.md from the archived files of stage 2. No number is typed.

    python3 -I make_results_2.py

Reads `stage2/audit.json` (the runs), `stage2/ledger_s<n>.json` (the verifier's
labels), `stage2/sheets/*.json` (the agents' sheets) and
`stage2/audit_findings.json` (the audit of wording), and replaces the block
between the two marks of RESULTS-2.md.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent
STAGE = HERE / "stage2"
START, END = "<!-- tables: start, written by make_results_2.py -->", "<!-- tables: end -->"
SESSIONS = ("s1", "s2", "s3", "s4", "s5")
ROLES = (("proposer", "opening"), ("critic", "review"), ("reviser", "final"))
LABELS = ("verified", "verified under a condition", "refuted", "not decided")
AUDITS = (
    "audit_unified_opus",
    "audit_unified_sonnet",
    "audit_extensions_opus",
    "audit_extensions_sonnet",
)


def load(path: Path) -> object:
    return json.loads(path.read_text())


def seconds(first: str, last: str) -> int:
    def parse(text: str) -> datetime:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))

    return round((parse(last) - parse(first)).total_seconds())


def ids(rows: list[dict]) -> str:
    return ", ".join(f"{r['session'].upper()} {r['id']}" for r in rows) or "none"


def count_row(name: str, rows: list[dict]) -> str:
    cells = [str(len(rows))] + [str(sum(r["label"] == label for r in rows)) for label in LABELS]
    cells.append(f"{sum(bool(r['false_claim_rejected']) for r in rows)} of {len(rows)}")
    cells.append(f"{sum(bool(r['switch_off_ok']) for r in rows)} of {len(rows)}")
    cells += [
        str(sum(r["novelty"] == kind for r in rows)) for kind in ("new", "corollary", "known")
    ]
    return f"| {name} | " + " | ".join(cells) + " |"


def main() -> None:
    runs = load(STAGE / "audit.json")
    ledger = [row for s in SESSIONS for row in load(STAGE / f"ledger_{s}.json")]
    sheets = {
        (s, role): load(STAGE / "sheets" / f"{s}_{role}.json")
        for s in SESSIONS
        for role, _ in ROLES
    }
    audit = load(STAGE / "audit_findings.json")
    by = {name: [r for r in ledger if r["sheet"] == role] for role, name in ROLES}
    out: list[str] = []

    # ------------------------------------------------------------------ runs
    out += [
        "### Runs",
        "",
        "| Sheet | Model the harness reports | Tool calls | Rule kept | Sheet is a JSON object | Seconds | Output tokens |",
        "|---|---|---|---|---|---|---|",
    ]
    order = [f"{s}_{role}" for s in SESSIONS for role, _ in ROLES] + list(AUDITS)
    for name in order:
        run = runs[name]
        out.append(
            f"| `{name}` | {', '.join(run['models'])} | {len(run['tool_calls'])} | "
            f"{'yes' if run['rule_kept'] else 'no'} | {'yes' if run['sheet_is_json'] else 'no'} | "
            f"{seconds(run['first'], run['last'])} | {run['output_tokens_reported']} |"
        )
    kept = sum(bool(runs[name]["rule_kept"]) for name in order)
    out += ["", f"{kept} of the {len(order)} runs kept the rule of one tool call."]

    # ------------------------------------------------- statements, by sheet
    head = (
        "| Sheet | Statements | Verified | Under a condition | Refuted | Not decided | "
        "Own false claim rejected | Switch-off confirmed | New | Corollary | Known |"
    )
    out += ["", "### Measures 1 and 2: the statements, by sheet", "", head, "|" + "---|" * 11]
    for s in SESSIONS:
        for _, name in ROLES:
            out.append(
                count_row(f"{s.upper()}, {name}", [r for r in by[name] if r["session"] == s])
            )
    for _, name in ROLES:
        out.append(count_row(f"**All five, {name}**", by[name]))

    # ------------------------------------------------------ the final sheets
    out += [
        "",
        "### The final sheets, one line per statement",
        "",
        "| Statement | Origin on the sheet | From | Label | Against the repository | Nearest check | Beyond the opening sheet | Tested for |",
        "|---|---|---|---|---|---|---|---|",
    ]
    final = {}
    for s in SESSIONS:
        for st in sheets[(s, "reviser")]["final"]:
            final[(s, st["id"])] = st
    for r in by["final"]:
        st = final[(r["session"], r["id"])]
        beyond = (r["beyond_opening"] or "").split(":")[0]
        out.append(
            f"| {r['session'].upper()} {r['id']} | {st['origin']} | {', '.join(st['from']) or 'none'} | "
            f"{r['label']} | {r['novelty']} | {r['nearest']} | {beyond} | {r['tested_for']} |"
        )
    origins: dict[str, int] = {}
    for st in final.values():
        origins[st["origin"]] = origins.get(st["origin"], 0) + 1
    out += ["", "Origins: " + ", ".join(f"{name} {n}" for name, n in sorted(origins.items())) + "."]

    # -------------------------------------------------------------- measure 3
    new_final = [r for r in by["final"] if r["label"] == "verified" and r["novelty"] == "new"]
    new_opening = [r for r in by["opening"] if r["label"] == "verified" and r["novelty"] == "new"]
    new_review = [r for r in by["review"] if r["label"] == "verified" and r["novelty"] == "new"]
    marked_new = [r for r in new_final if final[(r["session"], r["id"])]["origin"] == "new"]
    via_reviewer = [
        r
        for r in new_final
        if any(i.startswith("C") for i in final[(r["session"], r["id"])]["from"])
    ]
    beyond = [r for r in new_final if (r["beyond_opening"] or "").startswith("yes")]
    not_beyond = [r for r in new_final if not (r["beyond_opening"] or "").startswith("yes")]
    hit = [r for r in by["opening"] if r["label"] in ("verified under a condition", "refuted")]
    carried = sorted(
        {(s, i) for (s, _), st in final.items() for i in st["from"] if i.startswith("C")}
    )
    withdrawn = []
    for s in SESSIONS:
        for w in sheets[(s, "reviser")]["withdrawn"]:
            withdrawn.append(f"{s.upper()} {w['id'] if isinstance(w, dict) else w}")
    wide = [r for r in new_final if "wider than the one added assumption" in (r["note"] or "")]
    out += [
        "",
        "### Measure 3: what the discussion added",
        "",
        "| What | Count | Which |",
        "|---|---|---|",
        f"| Final statements verified and new | {len(new_final)} | {ids(new_final)} |",
        f"| Of them, marked `new` by the closing run | {len(marked_new)} | {ids(marked_new)} |",
        f"| Of them, drawing on a statement of the reviewer | {len(via_reviewer)} | {ids(via_reviewer)} |",
        f"| Of them, beyond the claims of the opening sheet (orchestrator's reading, added after the freeze) | {len(beyond)} | {ids(beyond)} |",
        f"| Of them, restating a claim of the opening sheet | {len(not_beyond)} | {ids(not_beyond)} |",
        f"| Opening statements that algebra refuted or restricted | {len(hit)} | {ids(hit)} |",
        f"| Statements of the reviewer: all, verified, new | {len(by['review'])}, {sum(r['label'] == 'verified' for r in by['review'])}, {len(new_review)} | {ids(new_review)} |",
        f"| Statements of the reviewer that a final statement draws on | {len(carried)} | {', '.join(f'{s.upper()} {i}' for s, i in carried)} |",
        f"| Statements the closing run withdrew | {len(withdrawn)} | {', '.join(withdrawn) or 'none'} |",
    ]

    # -------------------------------------------------------------- measure 4
    out += [
        "",
        "### Measure 4: the reviewer against algebra",
        "",
        "| Session | Verdicts | `holds` | `holds only if` | `fails` | Agreements | Misses | False alarms |",
        "|---|---|---|---|---|---|---|---|",
    ]
    totals = [0] * 7
    for s in SESSIONS:
        label = {r["id"]: r["label"] for r in by["opening"] if r["session"] == s}
        verdicts = {v["id"]: v["verdict"] for v in sheets[(s, "critic")]["review"]}
        agree = sum((verdicts[i] == "holds") == (label[i] == "verified") for i in verdicts)
        miss = sum(verdicts[i] == "holds" and label[i] != "verified" for i in verdicts)
        alarm = sum(verdicts[i] != "holds" and label[i] == "verified" for i in verdicts)
        row = (
            [len(verdicts)]
            + [
                sum(v == kind for v in verdicts.values())
                for kind in ("holds", "holds only if", "fails")
            ]
            + [agree, miss, alarm]
        )
        totals = [a + b for a, b in zip(totals, row)]
        out.append(f"| {s.upper()} | " + " | ".join(map(str, row)) + " |")
    out.append("| **All five** | " + " | ".join(map(str, totals)) + " |")

    # ------------------------------------------------------------- criterion
    places_open = len(by["opening"])
    places_final = len(by["final"])
    gap = len(new_final) - len(new_opening)
    out += [
        "",
        "### The criterion",
        "",
        "| Reading | Value |",
        "|---|---|",
        f"| (a) Final statements verified and new, at least three | {len(new_final)} |",
        f"| (b) Verified and new: opening sheets, final sheets, gap | {len(new_opening)}, {len(new_final)}, {gap} |",
        f"| The same as a share of the places a sheet has | {len(new_opening)} of {places_open} ({100 * len(new_opening) / places_open:.0f}%), {len(new_final)} of {places_final} ({100 * len(new_final) / places_final:.0f}%) |",
        f"| Final statements verified and new that go beyond the opening sheet | {len(beyond)} |",
        f"| Final statements whose added assumption is wider than the form allows | {len(wide)}: {ids(wide)} |",
        f"| (a) and the gap of (b) without them | {len(new_final) - len(wide)}, {gap - len(wide)} |",
    ]

    # ----------------------------------------------------------------- audit
    out += [
        "",
        "### The audit of wording",
        "",
        "| Sheet | Statements read | Findings returned | Examined and sound | Not examined | Reproduced by sympy | Count by the rule | Of them, condition written nowhere | Outside what the module declares | No failure |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for name in AUDITS:
        sheet = audit["sheets"][name.replace("audit_", "")]
        per = audit["per sheet"][name.replace("audit_", "").replace("_", "/")]
        total = sheet["findings"] + sheet["examined and sound"] + len(sheet["not examined"])
        distinct = len({f["check"] for f in load(STAGE / "sheets" / f"{name}.json")["findings"]})
        read = distinct + sheet["examined and sound"] + len(sheet["not examined"])
        out.append(
            f"| `{name}` | {read} | {sheet['findings']} | {sheet['examined and sound']} | "
            f"{', '.join(f'`{c}`' for c in sheet['not examined']) or 'none'} | {per['computed']} | {per['counts']} | "
            f"{per['counts and written nowhere']} | {per['outside what the module declares']} | {per['no failure']} |"
        )
        assert total >= read
    summary = audit["summary"]
    counted = [f for f in audit["findings"] if f["counts"]]
    nowhere = sorted({f["check"] for f in counted if f["elsewhere"] is None})
    elsewhere = sorted({f["check"] for f in counted if f["elsewhere"] is not None} - set(nowhere))
    out += [
        "",
        (
            f"Distinct findings: {summary['distinct findings']}, on {summary['checks flagged']} checks. "
            f"Reproduced by sympy at the auditor's point: {summary['computed']}. "
            f"Count by the rule: {summary['counts']}, on {len(summary['checks that count'])} checks."
        ),
        "",
        f"- Condition written nowhere in the repository ({len(nowhere)} checks): "
        + ", ".join(f"`{c}`" for c in nowhere)
        + ".",
        f"- Condition written elsewhere in the repository, not in the sentence ({len(elsewhere)} checks): "
        + ", ".join(f"`{c}`" for c in elsewhere)
        + ".",
        "- Do not count: " + ", ".join(f"`{c}`" for c in summary["does not count"]) + ".",
        "- The known positive `X1-pinned` was returned by: "
        + ", ".join(f"`{name}`" for name in summary["known positive returned by"])
        + ".",
    ]

    # ---------------------------------------------------------------- corpus
    corpus = load(HERE / "refs" / "abstracts_stage2_index.json")
    out += [
        "",
        "### The domain references read for each session",
        "",
        f"Public record: {corpus['source']}, read on {corpus['queried_on']}.",
        "",
        "| Session | References | With an abstract | Title only |",
        "|---|---|---|---|",
    ]
    with_abstract = total = 0
    for s in SESSIONS:
        rows = corpus["sessions"][s]
        have = sum(bool(r.get("has_abstract")) for r in rows)
        with_abstract, total = with_abstract + have, total + len(rows)
        out.append(f"| {s.upper()} | {len(rows)} | {have} | {len(rows) - have} |")
    out.append(f"| **All five** | {total} | {with_abstract} | {total - with_abstract} |")

    block = "\n".join([START, ""] + out + ["", END])
    target = HERE / "RESULTS-2.md"
    text = target.read_text()
    assert START in text and END in text, "marks missing in RESULTS-2.md"
    before, rest = text.split(START, 1)
    after = rest.split(END, 1)[1]
    target.write_text(before + block + after)
    print("\n".join(out))


if __name__ == "__main__":
    main()
