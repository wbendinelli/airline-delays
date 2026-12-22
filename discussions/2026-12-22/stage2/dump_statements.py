"""Write the statements of the repository's checks, as the modules state them.

    uv run --project <repository> python stage2/dump_statements.py

Nothing is typed: the text of each statement is read from `verify()`.
"""

from __future__ import annotations

from pathlib import Path

from airline_delays.theory import extensions, unified

HERE = Path(__file__).parent

for name, module in (("unified", unified), ("extensions", extensions)):
    rows = module.verify()
    assert all(r["holds"] and r["control_rejected"] for r in rows)
    lines = [f"- `{r['id']}`: {r['statement']}" for r in rows]
    (HERE / "parts" / f"statements_{name}.md").write_text("\n".join(lines) + "\n")
    print(name, len(rows))
