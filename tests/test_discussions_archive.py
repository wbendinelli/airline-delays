"""The archive of the sessions with language models: it reproduces, and it holds what it says it holds."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "discussions" / "2026-12-22"
SESSIONS = (1, 2, 3, 4, 5)
SHEETS = ("proposer", "critic", "reviser")
#: Statements a session leaves: three opening, two of the reviewer, four final.
STATEMENTS = ("P1", "P2", "P3", "C1", "C2", "F1", "F2", "F3", "F4")


def _json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def _has_key(value: object, key: str) -> bool:
    if isinstance(value, dict):
        return key in value or any(_has_key(item, key) for item in value.values())
    if isinstance(value, list):
        return any(_has_key(item, key) for item in value)
    return False


@pytest.fixture(scope="module")
def rerun(tmp_path_factory: pytest.TempPathFactory) -> subprocess.CompletedProcess[str]:
    """Every step that reads the archive alone, run on a copy of it."""
    copy = tmp_path_factory.mktemp("archive") / ARCHIVE.name
    shutil.copytree(ARCHIVE, copy, ignore=shutil.ignore_patterns("__pycache__"))
    return subprocess.run(
        [sys.executable, str(copy / "reproduce.py"), "--frozen"],
        capture_output=True,
        text=True,
        check=False,
        timeout=600,
    )


class TestTheArchiveReproduces:
    def test_no_step_stops_and_no_file_moves(self, rerun: subprocess.CompletedProcess[str]) -> None:
        assert rerun.returncode == 0, rerun.stdout[-3000:] + rerun.stderr[-3000:]
        closing = rerun.stdout.strip().splitlines()[-1]
        assert closing.startswith("steps stopped: 0;"), closing
        assert closing.endswith("changed: 0; new: 0; gone: 0"), closing

    @pytest.mark.parametrize("session", SESSIONS)
    def test_the_verifier_of_each_session_ran(
        self, session: int, rerun: subprocess.CompletedProcess[str]
    ) -> None:
        assert re.search(rf"^ok .*verify_s{session}\.py", rerun.stdout, flags=re.MULTILINE)

    def test_it_ran_without_the_package(self, rerun: subprocess.CompletedProcess[str]) -> None:
        ran = [line for line in rerun.stdout.splitlines() if line.startswith(("ok ", "STOP"))]
        assert ran
        assert all(" frozen " in line for line in ran), ran


class TestTheLedgers:
    @pytest.mark.parametrize("session", SESSIONS)
    def test_every_statement_has_a_label_and_a_false_neighbour(self, session: int) -> None:
        rows = _json(ARCHIVE / "stage2" / f"ledger_s{session}.json")
        assert isinstance(rows, list)
        assert tuple(row["id"] for row in rows) == STATEMENTS
        for row in rows:
            assert row["session"] == f"s{session}"
            assert row["sheet"] in SHEETS
            assert row["label"] in {"verified", "refuted", "undecided"}
            assert isinstance(row["false_claim_rejected"], bool)
            assert row["novelty"] in {"new", "corollary", "restatement"}

    @pytest.mark.parametrize("session", SESSIONS)
    @pytest.mark.parametrize("sheet", SHEETS)
    def test_the_sheet_of_each_run_is_kept(self, session: int, sheet: str) -> None:
        assert (ARCHIVE / "stage2" / "sheets" / f"s{session}_{sheet}.json").is_file()
        assert (ARCHIVE / "stage2" / "raw" / f"s{session}_{sheet}.txt").is_file()
        assert (ARCHIVE / "stage2" / "inputs" / f"s{session}_{sheet}.md").is_file()


class TestWhatIsNotPublished:
    def test_no_abstract_of_a_publisher(self) -> None:
        for path in sorted((ARCHIVE / "refs").glob("*.json")):
            assert not _has_key(_json(path), "abstract"), path.name
        assert not (ARCHIVE / "refs" / "abstracts.json").exists()
        assert not (ARCHIVE / "refs" / "abstracts_stage2.json").exists()

    def test_no_identifier_of_a_run(self) -> None:
        runs = sorted(ARCHIVE.glob("stage*/runs.json"))
        assert runs
        for path in runs:
            names = _json(path)
            assert isinstance(names, dict)
            assert set(names.values()) == {None}, path
        audits = sorted(ARCHIVE.glob("stage*/audit.json"))
        assert audits
        for path in audits:
            assert not _has_key(_json(path), "agent_id"), path
