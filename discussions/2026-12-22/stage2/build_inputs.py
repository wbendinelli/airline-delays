"""Assemble the file each agent reads. Deterministic: the same parts give the same file.

python3 -I stage2/build_inputs.py opening            # the five opening inputs and the two audit inputs
python3 -I stage2/build_inputs.py review s1 [s2 ...]  # needs sheets/<s>_proposer.json
python3 -I stage2/build_inputs.py closing s1 [...]    # needs the two sheets and reports/<s>_round1.md
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
PILOT = HERE.parent
SESSIONS = ("s1", "s2", "s3", "s4", "s5")


def part(name: str) -> str:
    return (HERE / "parts" / name).read_text().rstrip() + "\n"


def session(key: str) -> str:
    return (HERE / "sessions" / f"{key}.md").read_text().rstrip() + "\n"


def sheet(name: str) -> str:
    data = json.loads((HERE / "sheets" / f"{name}.json").read_text())
    return "    " + json.dumps(data, indent=1, ensure_ascii=False).replace("\n", "\n    ") + "\n"


def between(path: Path, start: str, stop: str) -> str:
    text = path.read_text()
    return text[text.index(start) : text.index(stop)].rstrip() + "\n"


def write(name: str, *pieces: str) -> None:
    target = HERE / "inputs" / f"{name}.md"
    target.write_text("\n".join(pieces))
    print(f"{target.relative_to(PILOT)}: {len(target.read_text().splitlines())} lines")


def opening() -> None:
    for key in SESSIONS:
        write(
            f"{key}_proposer",
            f"# Seminar on the game: session {key[1]}\n",
            part("game.md"),
            session(key),
            part("task_proposer.md"),
        )
    chapter9 = between(PILOT / "stage0" / "brief.md", "## Primitives", "## Items")
    extensions = between(PILOT / "stage0b" / "brief.md", "## Game 1", "## Items")
    write(
        "audit_unified",
        part("task_audit.md"),
        "## Primitives of the game of chapter 9\n\n" + chapter9.split("\n", 1)[1],
        "## The statements\n\n" + part("statements_unified.md"),
    )
    write(
        "audit_extensions",
        part("task_audit.md"),
        "## Primitives of the game of chapter 9\n\n" + chapter9.split("\n", 1)[1],
        "## Primitives of the three extension games\n\n"
        + ("\n" + extensions).replace("\n## ", "\n### ").lstrip("\n"),
        "## The statements\n\n" + part("statements_extensions.md"),
    )


def review(keys: list[str]) -> None:
    for key in keys:
        write(
            f"{key}_critic",
            f"# Seminar on the game: session {key[1]}\n",
            part("game.md"),
            session(key),
            part("task_critic.md"),
            sheet(f"{key}_proposer"),
        )


def closing(keys: list[str]) -> None:
    for key in keys:
        report = (HERE / "reports" / f"{key}_round1.md").read_text().rstrip() + "\n"
        write(
            f"{key}_reviser",
            f"# Seminar on the game: session {key[1]}\n",
            part("game.md"),
            session(key),
            part("task_reviser.md"),
            "## The opening sheet\n\n" + sheet(f"{key}_proposer"),
            "## The review\n\n" + sheet(f"{key}_critic"),
            "## The verifier's report\n\n" + report,
        )


if __name__ == "__main__":
    step, keys = sys.argv[1], sys.argv[2:] or list(SESSIONS)
    {"opening": opening, "review": lambda: review(keys), "closing": lambda: closing(keys)}[step]()
