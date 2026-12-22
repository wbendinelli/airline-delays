"""Every number in the entry pages is a value of reports/summary.json (style guide, rule 4)."""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MAPPED = (
    "README.md",
    "README.pt-BR.md",
    "docs/README.md",
    "data/README.md",
    "CONTRIBUTING.md",
    "docs/study/00-overview.md",
)


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def script():
    return _load("check_prose_numbers")


# A summary small enough to read: 27 is a number of nodes and nothing else.
LEAVES = {
    "estimation.totals.sign_agreement": {"302"},
    "estimation.totals.coefficients": {"306"},
    "estimations.other": {"411"},
    "reconstruction.panel.nodes": {"27"},
}


def _check(script, tmp_path: Path, body: str, keys: dict[str, list[str]]) -> list[str]:
    page = tmp_path / "page.md"
    page.write_text(f"# Page\n\n## Results\n\n{body}\n", encoding="utf-8")
    return script.check_file(page, LEAVES, {"16"}, keys)


def test_every_number_in_the_entry_pages_is_explained(script) -> None:
    leaves, allowed, keys = script.summary_leaves(), script.allowlist(), script.number_keys()
    problems = [
        problem
        for name in script.ENTRY_PAGES
        if (ROOT / name).exists()
        for problem in script.check_file(ROOT / name, leaves, allowed, keys.get(name))
    ]
    assert problems == [], "\n".join(problems[:40])


@pytest.mark.parametrize("name", MAPPED)
def test_every_section_of_the_mapped_pages_has_an_entry(script, name: str) -> None:
    headings = {head for _, head in script.sections((ROOT / name).read_text(encoding="utf-8"))}
    assert headings == set(script.number_keys()[name])


def test_a_number_of_another_key_passes_only_where_no_map_exists(script, tmp_path: Path) -> None:
    body = "The panel keeps 27 signs."
    assert _check(script, tmp_path, body, {}) == []
    (problem,) = _check(script, tmp_path, body, {"Results": ["estimation."]})
    for part in ("page.md:5", "'Results'", "'27'", "estimation.", "reconstruction.panel.nodes"):
        assert part in problem


def test_a_number_of_the_mapped_key_passes(script, tmp_path: Path) -> None:
    body = "302 of 306 coefficients keep the sign."
    assert _check(script, tmp_path, body, {"Results": ["estimation"]}) == []
    assert len(_check(script, tmp_path, body, {"Results": []})) == 2


def test_a_prefix_stops_at_the_end_of_a_key(script, tmp_path: Path) -> None:
    assert len(_check(script, tmp_path, "It counts 411.", {"Results": ["estimation"]})) == 1


def test_a_section_does_not_inherit_the_keys_of_another(script, tmp_path: Path) -> None:
    body = "302 here.\n\n### Detail\n\n27 there."
    assert _check(script, tmp_path, body, {"Results": ["estimation."]}) == []
    keys = {"Results": ["estimation."], "Detail": ["estimation."]}
    (problem,) = _check(script, tmp_path, body, keys)
    assert "'Detail'" in problem


@pytest.mark.parametrize(
    "line",
    [
        "The city term is -1.5144 (article, Table 3, column 2).",
        "The machine has 16 GB.",
        "See Table 4, Section 7 and ADR-0026, of 2016.",
        "Read chapters 4, 7 and 9, or chapters 1 to 4, and [5](05-the-data.md).",
        "3. The third item of a list.",
        r"\*\*\* 1%, \*\* 5%, \* 10%.",
        "`just demo 99` and https://example.org/99",
        "Estimated by 2SGMM, the article's estimator.",
    ],
)
def test_the_exemptions_hold_in_a_mapped_section(script, tmp_path: Path, line: str) -> None:
    assert _check(script, tmp_path, line, {"Results": []}) == []


def test_a_stale_entry_of_the_map_is_reported(script, tmp_path: Path) -> None:
    problems = _check(script, tmp_path, "Text.", {"Gone": [], "Results": ["estimation.gone"]})
    assert len(problems) == 2
    assert "'Gone'" in problems[0] and "'estimation.gone'" in problems[1]


def test_the_run_counts_the_unmapped_sections(script, capsys) -> None:
    assert script.main(list(MAPPED)) == 0
    assert re.search(r"\b0 of \d+ section\(s\) not in", capsys.readouterr().out)
    assert script.main(["docs/data-availability.md"]) in (0, 1)
    assert "(docs/data-availability.md " in capsys.readouterr().out
