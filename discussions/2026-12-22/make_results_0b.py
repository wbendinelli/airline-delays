"""Write the tables of RESULTS-0b.md from the archived files of stage 0b. No number is typed.

python3 -I make_results_0b.py
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent
MARK = "<!-- tables: written by make_results_0b.py -->"
SHEETS = ("opus_1", "opus_2", "opus_3", "sonnet", "haiku", "referee")
ARMS = {
    "A_single_opus": "A, one Opus",
    "B_vote_3x_opus": "B, vote of three Opus",
    "C_seminar_referee": "C, referee on three models",
    "D_vote_opus_sonnet_haiku": "D, vote of three models",
}


def seconds(first: str, last: str) -> int:
    parse = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
    return round((parse(last) - parse(first)).total_seconds())


def names(keys: list[str]) -> str:
    return ", ".join(f"`{k}`" for k in keys) or "none"


def main() -> None:
    audit = json.loads((HERE / "stage0b/audit.json").read_text())
    res = json.loads((HERE / "stage0b/results.json").read_text())
    blind = json.loads((HERE / "stage0b/blinding.json").read_text())
    n, kept = res["n_items"], res["n_items_without_those"]
    out = [
        "### Runs",
        "",
        "| Sheet | Model the harness reports | Tool calls | Rule kept | Seconds | Output tokens | Items right |",
        "|---|---|---|---|---|---|---|",
    ]
    for name in SHEETS:
        a = audit[name]
        out.append(
            f"| `{name}` | {', '.join(a['models'])} | {len(a['tool_calls'])} | {'yes' if a['rule_kept'] else 'no'} | "
            f"{seconds(a['first'], a['last'])} | {a['output_tokens_reported']} | {res['scores'][name]} of {n} |"
        )
    out += [
        "",
        f"The referee saw the sheets as A, B, C = {', '.join(blind['labels'][k] for k in 'ABC')} (seed {blind['seed']}).",
        "",
        "### By arm",
        "",
        f"| Arm | Runs | Items right, of {n} | Without the items every proposer missed, of {kept} |",
        "|---|---|---|---|",
    ]
    runs = {
        "A_single_opus": 1,
        "B_vote_3x_opus": 3,
        "C_seminar_referee": 4,
        "D_vote_opus_sonnet_haiku": 3,
    }
    for key, label in ARMS.items():
        out.append(
            f"| {label} | {runs[key]} | {res['scores'][key]} | {res['scores_without_those'][key]} |"
        )
    missed = [
        k for k in res["detail"]["opus_1"] if any(not res["detail"][s][k]["ok"] for s in SHEETS)
    ]
    out += [
        "",
        "### Items at least one sheet missed",
        "",
        f"{n - len(missed)} of the {n} items were right on all six sheets.",
    ]
    if missed:
        out += [
            "",
            "| Item | " + " | ".join(f"`{s}`" for s in SHEETS) + " |",
            "|---|" + "---|" * len(SHEETS),
        ]
    word = {"no answer": "no answer", "format": "format"}
    for k in missed:
        cells = [
            "right" if res["detail"][s][k]["ok"] else word.get(res["detail"][s][k]["how"], "wrong")
            for s in SHEETS
        ]
        out.append(f"| `{k}` | " + " | ".join(cells) + " |")
    out += ["", f"Items every proposer missed: {names(res['missed_by_all_proposers'])}."]
    ref, crit = res["referee"], res["criterion"]
    out += [
        "",
        "### The referee on the three sheets it saw",
        "",
        "| Count | Items |",
        "|---|---|",
        f"| Disputed: {len(ref['disputed'])} | {names(ref['disputed'])} |",
        f"| Of those, the referee right: {len(ref['disputed_right'])} | {names(ref['disputed_right'])} |",
        f"| Repairs (vote wrong, referee right): {len(ref['repairs'])} | {names(ref['repairs'])} |",
        f"| Damage (vote right, referee wrong): {len(ref['damage'])} | {names(ref['damage'])} |",
        f"| Wrong consensus: {len(ref['wrong_consensus'])} | {names(ref['wrong_consensus'])} |",
        f"| Of those, caught by the referee: {len(ref['wrong_consensus_caught'])} | {names(ref['wrong_consensus_caught'])} |",
        "",
        "### The criterion",
        "",
        "| Reading | Value |",
        "|---|---|",
        f"| Ceiling (arm A reaches {n}) | {'yes' if crit['ceiling'] else 'no'} |",
        f"| C less A | {crit['C_minus_A']} |",
        f"| C less B | {crit['C_minus_B']} |",
        f"| Seminar supported (C at least two above A, and not below B) | {'yes' if crit['seminar_supported'] else 'no'} |",
    ]
    path = HERE / "RESULTS-0b.md"
    head, _, rest = path.read_text().partition(MARK)
    tail = rest.partition(MARK)[2]
    path.write_text(head + MARK + "\n\n" + "\n".join(out) + "\n\n" + MARK + tail)
    print("\n".join(out))


if __name__ == "__main__":
    main()
