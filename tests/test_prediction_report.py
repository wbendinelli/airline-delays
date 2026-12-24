"""`reports/prediction/results.md` is a rendering of the JSON committed next to it."""

from __future__ import annotations

import importlib.util
import json
import shutil
from pathlib import Path

from airline_delays.prediction import leakage as lk
from airline_delays.prediction import run as prediction_run

REPORT_DIR = Path(__file__).resolve().parents[1] / "reports" / "prediction"


def _rendered(tmp_path: Path) -> str:
    for source in REPORT_DIR.glob("*.json"):
        shutil.copy(source, tmp_path / source.name)
    return prediction_run.render(tmp_path).read_text(encoding="utf-8")


def test_the_committed_page_is_a_rebuild_of_the_committed_json(tmp_path: Path) -> None:
    """A stale page fails here; `airline-delays predict --render` rewrites it."""
    assert _rendered(tmp_path) == (REPORT_DIR / "results.md").read_text(encoding="utf-8")


def test_the_page_prints_the_calibration_of_every_fold(tmp_path: Path) -> None:
    """Every stored bin of every fold and horizon, and the year's own late share beside it."""
    page = _rendered(tmp_path)
    rolling = json.loads((REPORT_DIR / "rolling.json").read_text(encoding="utf-8"))
    calibration = json.loads((REPORT_DIR / "calibration.json").read_text(encoding="utf-8"))
    block = page.split("## Calibration, every fold")[1].split("\n## ")[0]
    assert len(rolling["folds"]) == len(calibration) == 8
    for fold in rolling["folds"]:
        summary = next(
            line for line in block.splitlines() if line.startswith(f"| {fold['test_years'][0]} |")
        )
        assert f"| {fold['base_rate_test']:.3f} |" in summary
        section = block.split(f"### {fold['name']}\n")[1].split("\n### ")[0]
        rows = [line for line in section.splitlines() if line.startswith("| 0.")]
        for bins in calibration[fold["name"]].values():
            for cell in bins:
                row = next(line for line in rows if line.startswith(f"| {cell['bin_low']:.1f}-"))
                assert f"| {cell['n']:,d} | {cell['share']:.3f} |" in row


def test_the_page_prints_every_check_under_its_family(tmp_path: Path) -> None:
    page = _rendered(tmp_path)
    leakage = json.loads((REPORT_DIR / "leakage.json").read_text(encoding="utf-8"))
    section = page.split("## Leakage and integrity checks (ADR-0009)")[1].split("\n## ")[0]
    tables = {
        "leakage": section.split("### Leakage checks")[1].split("### Integrity checks")[0],
        "integrity": section.split("### Integrity checks")[1],
    }
    for check in leakage["checks"]:
        rows = tables[lk.FAMILY[check["name"]]].splitlines()
        row = next(line for line in rows if line.startswith(f"| `{check['name']}`"))
        assert ("| passed |" in row) is bool(check["passed"])
    for name in set(lk.FAMILY) - {check["name"] for check in leakage["checks"]}:
        assert f"`{name}`" in section.split("predates")[1].split("\n\n")[0]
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


def test_the_two_readings_are_compared_under_the_same_settings(tmp_path: Path) -> None:
    """The run under reading A has the settings before ADR-0035, so its B side has them too."""
    page = _rendered(tmp_path)
    block = page.split("## Sensitivity: reading A against reading B (ADR-0017)")[1].split("\n## ")[
        0
    ]
    side_a, side_b = (
        json.loads((REPORT_DIR / name).read_text(encoding="utf-8"))
        for name in (prediction_run.READING_A_NAME, prediction_run.BEFORE_ADR_0035_NAME)
    )
    assert side_a["meta"]["params"] == side_b["meta"]["params"]
    for fold in side_b["folds"]:
        row = next(
            line for line in block.splitlines() if line.startswith(f"| {fold['test_years'][0]} |")
        )
        assert all(f"| {model['auc']:.4f} |" in row for model in fold["models"].values())


def test_the_comparison_of_two_runs_ends_at_the_committed_run() -> None:
    """The later side is the committed run, the page is its rendering, the pages quote its size."""
    script = REPORT_DIR.parents[1] / "scripts" / "compare_prediction_runs.py"
    spec = importlib.util.spec_from_file_location("compare_prediction_runs", script)
    assert spec is not None and spec.loader is not None
    compare = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(compare)
    document = json.loads((REPORT_DIR / "run_comparison.json").read_text(encoding="utf-8"))
    page = (REPORT_DIR / "run_comparison.md").read_text(encoding="utf-8")
    assert compare.render(document) == page
    current = document["corrections"][-1]
    for name in ("rolling", "fixed"):
        folds = json.loads((REPORT_DIR / f"{name}.json").read_text(encoding="utf-8"))["folds"]
        stored = [fold["models"][key] for fold in folds for key in compare.HORIZONS]
        assert len(stored) == len(current[name])
        for cell, model in zip(current[name], stored, strict=True):
            assert all(cell[key]["after"] == model[key] for key in compare.METRICS)
    quoted = [
        f"{correction['largest_move_rolling'][key]:.4f} in {label}"
        for correction in document["corrections"]
        for key, label in (("auc", "AUC"), ("brier", "Brier"))
    ]
    for path in ("notes/prediction.md", "study/appendix-a-delay-prediction.md"):
        text = " ".join((REPORT_DIR.parents[1] / "docs" / path).read_text("utf-8").split())
        assert all(words in text for words in quoted), path
