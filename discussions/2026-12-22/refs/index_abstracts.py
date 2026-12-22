"""Write the public index of the abstracts read: each record without the abstract's text.

    python3 -I refs/index_abstracts.py [folder holding abstracts.json and abstracts_stage2.json]

The two fetch scripts write `abstracts.json` and `abstracts_stage2.json` beside
themselves. Those files hold the publishers' abstracts and are not committed
(the repository's `.gitignore` names them). What is committed is this index: the
same records with the text replaced by `has_abstract` and `abstract_words`, which
is all that `build_corpus.py` and `make_results_2.py` read.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent


def public(record: dict) -> dict:
    text = record.get("abstract") or ""
    kept = {key: value for key, value in record.items() if key != "abstract"}
    return {**kept, "has_abstract": bool(text), "abstract_words": len(text.split())}


def write(name: str, payload: dict) -> None:
    (HERE / name).write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n")


def main() -> None:
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
    first = json.loads((source / "abstracts.json").read_text())
    first["works"] = [public(work) for work in first["works"]]
    write("abstracts_index.json", first)
    second = json.loads((source / "abstracts_stage2.json").read_text())
    second["sessions"] = {
        session: [public(row) for row in rows] for session, rows in second["sessions"].items()
    }
    write("abstracts_stage2_index.json", second)
    for session, rows in second["sessions"].items():
        print(
            session, sum(row["has_abstract"] for row in rows), "of", len(rows), "with an abstract"
        )


if __name__ == "__main__":
    main()
