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


def test_the_page_names_the_horizons_for_what_they_know(tmp_path: Path) -> None:
    """ADR-0026: no page calls the second horizon by a clock, and the share is printed twice."""
    page = _rendered(tmp_path)
    opening = page.split("## Rolling origin")[0]
    assert "**Day ahead** (key `D-1`" in opening
    assert "**Inbound delay known** (key `H-1`)" in opening
    manifest = json.loads((REPORT_DIR / "dataset.json").read_text(encoding="utf-8"))
    for first_year in (0, prediction_run.RECORDED_ARRIVALS_FROM):
        shares = [
            row["prev_arr_known_h1_share"]
            for row in manifest["by_year"]
            if row["year"] >= first_year and row.get("prev_arr_known_h1_share") is not None
        ]
        assert f"{100 * min(shares):.1f}% to {100 * max(shares):.1f}%" in opening
    lowered = page.lower()
    assert "at the gate" not in lowered and "at-gate" not in lowered
    headers = [line for line in page.splitlines() if line.startswith("| ") and " AUC" in line]
    assert headers and not any("H-1" in line or "D-1" in line for line in headers)
