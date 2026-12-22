"""Write the tables of RESULTS.md from the archived files. No number is typed.

python3 -I make_results.py
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent
MARK = "<!-- tables: written by make_results.py -->"


def seconds(first: str, last: str) -> int:
    parse = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
    return round((parse(last) - parse(first)).total_seconds())


def main() -> None:
    audit = json.loads((HERE / "stage0/audit.json").read_text())
    scores = json.loads((HERE / "stage0/results.json").read_text())
    ledger = json.loads((HERE / "stage1/ledger.json").read_text())
    blind = json.loads((HERE / "stage0/blinding.json").read_text())
    out = [
        "### Runs",
        "",
        "| Sheet | Model the harness reports | Tool calls | Rule kept | Seconds | Output tokens | Items right |",
        "|---|---|---|---|---|---|---|",
    ]
    for name, a in audit.items():
        out.append(
            f"| `{name}` | {', '.join(a['models'])} | {len(a['tool_calls'])} | {'yes' if a['rule_kept'] else 'no'} | "
            f"{seconds(a['first'], a['last'])} | {a['output_tokens_reported']} | {scores['scores'][name]} of {scores['n_items']} |"
        )
    out += [
        "",
        f"The referee saw the sheets as A, B, C = {', '.join(blind['labels'][k] for k in 'ABC')} (seed {blind['seed']}).",
        "",
        "### Stage 0, by arm",
        "",
        "| Arm | Items right |",
        "|---|---|",
    ]
    for name, value in scores["scores"].items():
        if name[:2] in {"A_", "B_", "C_", "D_"}:
            out.append(f"| {name.replace('_', ' ')} | {value} of {scores['n_items']} |")
    out += [
        "",
        "### Stage 1, the ledger",
        "",
        "| Id | Statement | Proposed by | Referee | Label | Control rejected | Nearest in the repository | New, loose | New, strict |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for s in ledger["statements"]:
        out.append(
            f"| {s['id']} | {s['statement']} | {', '.join(s['proposed_by'])} | {s['referee']} | {s['label']} | "
            f"{'yes' if s['control_rejected'] else 'no'} | {s['nearest']} | {'yes' if s['new_loose'] else 'no'} | "
            f"{'yes' if s['new_strict'] else 'no'} |"
        )
    out += [
        "",
        "### Stage 1, by arm",
        "",
        "| Arm | Runs | Proposals | Distinct | Verified | Refuted | New, loose | New, strict |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for arm, t in ledger["arms"].items():
        out.append(
            f"| {arm} | {t['runs']} | {t['proposals']} | {t['distinct']} | {t['verified']} | {t['refuted']} | "
            f"{t['new_loose']} | {t['new_strict']} |"
        )
    path = HERE / "RESULTS.md"
    head, _, rest = path.read_text().partition(MARK)
    tail = rest.partition(MARK)[2]
    path.write_text(head + MARK + "\n\n" + "\n".join(out) + "\n\n" + MARK + tail)
    print("\n".join(out))


if __name__ == "__main__":
    main()
