"""Every number in the entry pages is a value of reports/summary.json (style guide, rule 4)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_every_number_in_the_entry_pages_is_printed_by_the_summary() -> None:
    module = _load("check_prose_numbers")
    accepted, allowed = module.accepted_values(), module.allowlist()
    problems = [
        problem
        for name in module.ENTRY_PAGES
        if (ROOT / name).exists()
        for problem in module.check_file(ROOT / name, accepted, allowed)
    ]
    assert problems == [], "\n".join(problems[:40])
