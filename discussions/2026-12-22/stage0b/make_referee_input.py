"""Assemble the referee's input: the brief and three sheets, in an order the referee cannot map to models.

python3 -I make_referee_input.py
"""

from __future__ import annotations

import json
import random
from pathlib import Path

HERE = Path(__file__).parent
SEED = 2026122202


def main() -> None:
    names = ["opus_1", "sonnet", "haiku"]
    random.Random(SEED).shuffle(names)
    labels = dict(zip("ABC", names))
    text = (
        (HERE / "referee_prompt.md")
        .read_text()
        .replace("{BRIEF}", (HERE / "brief.md").read_text().strip())
    )
    for label, name in labels.items():
        sheet = json.loads((HERE / "answers" / f"{name}.json").read_text())
        text = text.replace(f"{{SHEET_{label}}}", json.dumps(sheet, indent=1, ensure_ascii=False))
    (HERE / "referee_input.md").write_text(text)
    (HERE / "blinding.json").write_text(
        json.dumps({"seed": SEED, "labels": labels}, indent=1) + "\n"
    )
    print("referee_input.md written;", labels)


if __name__ == "__main__":
    main()
