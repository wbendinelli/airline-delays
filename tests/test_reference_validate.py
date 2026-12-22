"""`airline_delays.reference`: what the provenance check rejects, and what it lets through."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
from typer.testing import CliRunner

from airline_delays.cli import app
from airline_delays.reference import (
    check_primary_keys,
    check_provenance,
    check_reference_tables,
    reference_summary,
)
from airline_delays.schema.datapackage import EXTERNAL_TABLES

EXTERNAL = Path(__file__).resolve().parents[1] / "data" / "external"
CLEAN = "code,source,url,confidence\nX,an act,https://example.org/act,A\nY,a report,,B\n"


def _table(folder: Path, text: str) -> Path:
    path = folder / "table.csv"
    path.write_text(text, encoding="utf-8")
    return path


class TestProvenance:
    def test_a_clean_table_has_no_problem(self, tmp_path: Path) -> None:
        # The second row has a blank `url`, which is accepted.
        assert check_provenance(_table(tmp_path, CLEAN)) == []

    @pytest.mark.parametrize("column", ["source", "url", "confidence"])
    def test_a_missing_column_is_a_problem(self, tmp_path: Path, column: str) -> None:
        path = _table(tmp_path, CLEAN.replace(column, "renamed", 1))
        assert check_provenance(path) == [f"table.csv: no `{column}` column"]

    def test_a_row_without_a_source_is_a_problem(self, tmp_path: Path) -> None:
        path = _table(tmp_path, CLEAN.replace("an act", "  "))
        assert check_provenance(path) == ["table.csv: 1 rows without `source`"]

    def test_a_blank_confidence_grade_is_a_problem(self, tmp_path: Path) -> None:
        path = _table(tmp_path, CLEAN.replace(",A\n", ", \n").replace(",B\n", ",\n"))
        assert check_provenance(path) == ["table.csv: 2 rows without `confidence`"]

    def test_an_unknown_confidence_grade_is_a_problem(self, tmp_path: Path) -> None:
        path = _table(tmp_path, CLEAN.replace(",A\n", ",Z\n"))
        assert check_provenance(path) == [
            "table.csv: unknown `confidence` grades ['Z'], expected one of ['A', 'B']"
        ]


def test_the_summary_counts_the_rows_of_each_grade(tmp_path: Path) -> None:
    _table(tmp_path, CLEAN)
    assert reference_summary(tmp_path) == [f"{'table.csv':<20} {2:>6,d} rows  A=1 B=1"]


def test_the_committed_tables_agree_with_the_decisions() -> None:
    assert check_reference_tables(EXTERNAL) == []


def test_every_committed_table_declares_a_key_that_holds() -> None:
    assert [stem for stem, (_, key, _) in EXTERNAL_TABLES.items() if not key] == []
    assert check_primary_keys(EXTERNAL) == []


def test_a_repeated_and_a_blank_key_are_problems(tmp_path: Path) -> None:
    (tmp_path / "slots.csv").write_text("icao\nSBGR\nSBGR\n", encoding="utf-8")
    (tmp_path / "capacity.csv").write_text("icao,valid_from\nSBSP,\n", encoding="utf-8")
    problems = check_primary_keys(tmp_path)
    assert any(p.startswith("slots.csv: 1 rows repeat the key") for p in problems)
    assert any(p.startswith("capacity.csv: 1 rows with a blank") for p in problems)


class TestTheCommand:
    def test_it_passes_on_the_committed_tables(self) -> None:
        result = CliRunner().invoke(app, ["reference"])
        assert result.exit_code == 0, result.output
        assert result.output.splitlines()[-1].startswith("refs: every row carries")

    def test_it_exits_1_and_names_the_table_at_fault(self, tmp_path: Path) -> None:
        for path in EXTERNAL.glob("*.csv"):
            shutil.copy(path, tmp_path)
        _table(tmp_path, CLEAN.replace("an act", ""))
        result = CliRunner().invoke(app, ["reference", "--external-dir", str(tmp_path)])
        assert result.exit_code == 1
        assert "FAIL table.csv: 1 rows without `source`" in result.output
