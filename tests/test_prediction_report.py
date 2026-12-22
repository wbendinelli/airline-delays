"""`reports/prediction/results.md` is a rendering of the JSON committed next to it."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from airline_delays.prediction import run as prediction_run

REPORT_DIR = Path(__file__).resolve().parents[1] / "reports" / "prediction"


def _rendered(tmp_path: Path) -> str:
    for source in REPORT_DIR.glob("*.json"):
        shutil.copy(source, tmp_path / source.name)
    return prediction_run.render(tmp_path).read_text(encoding="utf-8")


def test_the_committed_page_is_a_rebuild_of_the_committed_json(tmp_path: Path) -> None:
    """A stale page fails here; `airline-delays predict --render` rewrites it."""
    assert _rendered(tmp_path) == (REPORT_DIR / "results.md").read_text(encoding="utf-8")


def test_the_page_prints_the_calibration_of_the_last_fold(tmp_path: Path) -> None:
    page = _rendered(tmp_path)
    rolling = json.loads((REPORT_DIR / "rolling.json").read_text(encoding="utf-8"))
    calibration = json.loads((REPORT_DIR / "calibration.json").read_text(encoding="utf-8"))
    name = rolling["folds"][-1]["name"]
    section = page.split(f"## Calibration, {name}")[1].split("\n## ")[0]
    rows = [line for line in section.splitlines() if line.startswith("| 0.")]
    assert len(rows) == len(calibration[name]["D-1"])
    first = calibration[name]["H-1"][0]
    assert f"{first['n']:,d}" in rows[0]


def test_the_page_prints_every_leakage_check_with_its_result(tmp_path: Path) -> None:
    page = _rendered(tmp_path)
    leakage = json.loads((REPORT_DIR / "leakage.json").read_text(encoding="utf-8"))
    section = page.split("## Leakage checks (ADR-0009)")[1].split("\n## ")[0]
    for check in leakage["checks"]:
        row = next(line for line in section.splitlines() if f"`{check['name']}`" in line)
        assert ("| passed |" in row) is bool(check["passed"])
    assert f"{leakage['rows']:,d} rows" in section
