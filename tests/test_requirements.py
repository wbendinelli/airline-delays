"""Appendix B, section 10, quotes `reports/requirements.json` and nothing else.

`scripts/measure_requirements.py` writes the file; the section is prose. This test holds every
figure of the prose to the file, so a new measurement that is not carried to the page fails here.
"""

from __future__ import annotations

import ast
import json
import os
import tomllib
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(
    os.environ.get("AIRLINE_DELAYS_MEASURING") == "1",
    reason="scripts/measure_requirements.py is rewriting the file this module reads",
)

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "docs" / "study" / "appendix-b-how-to-reproduce.md"
DOCUMENT = json.loads((ROOT / "reports" / "requirements.json").read_text(encoding="utf-8"))


def section() -> str:
    text = PAGE.read_text(encoding="utf-8")
    start = text.index("## 10. Computational requirements")
    return text[start : text.index("## 11. Randomness")]


def flat() -> str:
    return " ".join(section().split())


@pytest.mark.parametrize("name", sorted(DOCUMENT["recipes"]))
def test_each_recipe_row_is_the_measurement(name: str) -> None:
    recipe = DOCUMENT["recipes"][name]
    seconds = [run["seconds"] for run in recipe["runs"]]
    row = next(line for line in section().splitlines() if line.startswith(f"| `just {name}` |"))
    assert row.endswith(
        f"| {recipe['median_seconds']:.1f} s | {min(seconds):.1f} to {max(seconds):.1f} s "
        f"| {recipe['max_peak_memory_mb']:,} MB |"
    )


def test_no_recipe_is_quoted_without_a_measurement() -> None:
    quoted = {
        line.split("`")[1].removeprefix("just ")
        for line in section().splitlines()
        if line.startswith("| `just ")
    }
    assert quoted == set(DOCUMENT["recipes"])


def test_the_file_measures_every_recipe_of_the_script() -> None:
    """A measurement of some recipes only is not the file the section quotes."""
    source = (ROOT / "scripts" / "measure_requirements.py").read_text(encoding="utf-8")
    assigned = next(
        node.value
        for node in ast.parse(source).body
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "RECIPES"
    )
    assert set(ast.literal_eval(assigned)) == set(DOCUMENT["recipes"])


def test_machine_storage_and_date() -> None:
    machine, storage = DOCUMENT["machine"], DOCUMENT["storage"]
    text = flat()
    assert (
        f"{machine['chip']} ({machine['architecture']}), {machine['cores']} cores, "
        f"{machine['memory_gb']} GB of memory, {machine['system']}"
    ) in text
    assert f"The tracked files take {storage['tracked_files_mb']} MB" in text
    assert f"environment {storage['environment_mb']} MB" in text
    assert f"on {DOCUMENT['measured_on']}" in text


def test_every_direct_dependency_is_listed_with_its_version() -> None:
    software = DOCUMENT["software"]
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    declared = [*project["project"]["dependencies"], *project["dependency-groups"]["dev"]]
    text = flat()
    assert f"Python {software['python']}, uv {software['uv']} and just {software['just']}" in text
    packages = {
        name: number for name, number in software.items() if name not in {"python", "uv", "just"}
    }
    assert len(packages) == len(declared)
    for name, number in packages.items():
        assert f"{name} {number}" in text, name
