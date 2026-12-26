"""The counts of later works in `reports/later_works.json` are those of the note's table."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "count_later_works", ROOT / "scripts" / "count_later_works.py"
)
later = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(later)


def test_the_report_is_current() -> None:
    """Nobody edits the table without running the script again."""
    assert json.loads(later.OUTPUT.read_text(encoding="utf-8")) == later.build()


def test_a_row_that_contradicts_itself_stops_the_count() -> None:
    """A work on the route alone cannot carry an airport variable."""
    row = "| A and B (2020), `10.1/x` | J | Q1 | route | hub | one idea | published | Table 1 |"
    with pytest.raises(ValueError, match="disagree"):
        later.read_works(f"\n## 2. The works\n\n{row}\n\n## 3. After")


def test_a_finding_without_a_known_citation_stops_the_count() -> None:
    """The column says yes, no or not known, and nothing else."""
    row = "| A and B (2020) | perhaps | Less delay. |"
    with pytest.raises(ValueError, match="citation"):
        later.read_findings(f"\n## 3. What each work finds\n\n{row}\n\n## 4. After")
