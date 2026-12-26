#!/usr/bin/env python
"""Count the levels that later works on market structure and delay carry in their models.

Reads the two tables of ``docs/notes/later-works-2026-12-26.md``: section 2, where each work is
coded by hand from its text, and section 3, which says what it finds and whether it cites the
article. Writes the works and the counts to ``reports/later_works.json``, which chapter 8 of the
study and the note quote. It fetches nothing and estimates nothing.

Usage::

    uv run python scripts/count_later_works.py
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTE = ROOT / "docs" / "notes" / "later-works-2026-12-26.md"
OUTPUT = ROOT / "reports" / "later_works.json"

#: The columns of the table, in order, and the values the coded ones may take.
FIELDS = ("work", "journal", "quartile", "levels", "at_the_airport", "reading", "text", "where")
ALLOWED = {
    "levels": {"airport", "route", "both", "neither", "not read"},
    "at_the_airport": {"share", "hub", "none", "not read"},
    "reading": {"by level", "same level", "one idea", "other", "not read"},
}
CITES = {"yes", "no", "not known"}
WORK_RE = re.compile(r"(?P<authors>.+) \((?P<year>\d{4})\), `(?P<doi>10\.[^`]+)`")


def read_findings(text: str) -> dict[str, dict]:
    """The rows of the second table by work, as "authors (year)"; stops on a row it cannot place."""
    found = {}
    for line in text.split("\n## 3. ")[1].split("\n## 4. ")[0].splitlines():
        if not line.startswith("| ") or line.startswith("| Work |"):
            continue
        work, cites, finds = (cell.strip() for cell in line.strip("|").split("|"))
        if cites not in CITES or not finds or work in found:
            raise ValueError(f"no single finding, or an unknown citation, in: {line}")
        found[work] = {"cites_the_article": cites, "finds": finds}
    return found


def read_works(text: str) -> list[dict]:
    """The rows of the table, one dictionary for each work; stops on a row it cannot place."""
    works = []
    for line in text.split("\n## 2. ")[1].split("\n## 3. ")[0].splitlines():
        if not line.startswith("| ") or line.startswith("| Work |"):
            continue
        row = dict(zip(FIELDS, (cell.strip() for cell in line.strip("|").split("|")), strict=True))
        named = WORK_RE.fullmatch(row.pop("work"))
        if named is None:
            raise ValueError(f"no authors, year and DOI in: {line}")
        for field, values in ALLOWED.items():
            if row[field] not in values:
                raise ValueError(f"{field} is {row[field]!r} in: {line}")
        if (row["levels"] in {"airport", "both"}) != (row["at_the_airport"] in {"share", "hub"}):
            raise ValueError(f"the levels and the airport variable disagree in: {line}")
        works.append(
            {"authors": named["authors"], "year": int(named["year"]), "doi": named["doi"], **row}
        )
    return works


def count(works: list[dict]) -> dict:
    """The counts over one group of works."""
    model = [w for w in works if w["levels"] != "not read"]
    citing = [w for w in works if w["cites_the_article"] == "yes"]
    reading = [w for w in works if w["reading"] != "not read"]
    return {
        "works": len(works),
        "model_read": len(model),
        "levels": dict(sorted(Counter(w["levels"] for w in model).items())),
        "with_the_airport": sum(w["levels"] in {"airport", "both"} for w in model),
        "with_the_route": sum(w["levels"] in {"route", "both"} for w in model),
        "both_with_a_share_at_the_airport": sum(
            w["levels"] == "both" and w["at_the_airport"] == "share" for w in model
        ),
        "reading_recorded": len(reading),
        "reading": dict(sorted(Counter(w["reading"] for w in reading).items())),
        "cite_the_article": len(citing),
        "levels_of_those_that_cite": dict(sorted(Counter(w["levels"] for w in citing).items())),
    }


def build() -> dict:
    """The whole report: the counts, the same counts in Q1 journals, and the works."""
    text = NOTE.read_text(encoding="utf-8")
    works, findings = read_works(text), read_findings(text)
    if [f"{w['authors']} ({w['year']})" for w in works] != list(findings):
        raise ValueError("the two tables do not list the same works in the same order")
    works = [w | findings[f"{w['authors']} ({w['year']})"] for w in works]
    return {
        "source": NOTE.relative_to(ROOT).as_posix(),
        "all": count(works),
        "first_quartile": count([w for w in works if w["quartile"] == "Q1"]),
        "text": dict(sorted(Counter(w["text"] for w in works).items())),
        "works": works,
    }


def main() -> None:
    """Write the report and print the counts."""
    report = build()
    OUTPUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        json.dumps({k: v for k, v in report.items() if k != "works"}, indent=2, ensure_ascii=False)
    )


if __name__ == "__main__":
    main()
