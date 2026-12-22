"""The command line: one command per stage, in pipeline order, and the docs checker sees them."""

from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner

from airline_delays.cli import app

ROOT = Path(__file__).resolve().parents[1]
PIPELINE_ORDER = [
    "fetch",
    "stage",
    "reference",
    "fact",
    "panel",
    "dictionary",
    "datapackage",
    "article-panel",
    "estimate",
    "robustness",
    "predict-dataset",
    "predict",
    "theory",
]


def _commands() -> list[str]:
    import typer.main

    return list(typer.main.get_command(app).commands)


def test_help_exits_cleanly() -> None:
    result = CliRunner().invoke(app, ["--help"])
    assert result.exit_code == 0, result.output
    for name in PIPELINE_ORDER:
        assert name in result.output


def test_commands_follow_the_pipeline_order() -> None:
    names = _commands()
    positions = [names.index(name) for name in PIPELINE_ORDER]
    assert positions == sorted(positions), names


@pytest.mark.parametrize("name", PIPELINE_ORDER)
def test_every_command_has_help(name: str) -> None:
    result = CliRunner().invoke(app, [name, "--help"])
    assert result.exit_code == 0, result.output


def test_the_docs_checker_sees_the_same_commands() -> None:
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "check_docs_paths", ROOT / "scripts" / "check_docs_paths.py"
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    assert module.cli_subcommands() == set(_commands())
    # The top-level directories the checker treats as paths must exist -- a stale
    # entry would silently stop checking a whole subtree.
    assert module.KNOWN_TOP <= {p.name for p in ROOT.iterdir() if p.is_dir()}
    recipes = module.justfile_recipes() if hasattr(module, "justfile_recipes") else None
    if recipes is not None:
        assert {"fetch", "stage", "fact", "panel", "estimate", "predict", "theory", "demo"} <= set(
            recipes
        )


def test_the_package_version_is_the_one_in_pyproject() -> None:
    import tomllib

    import airline_delays

    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert airline_delays.__version__ == project["version"]
    assert project["name"].replace("-", "_") in (airline_delays.__doc__ or "")


class TestTheYearWindow:
    """`--from` and `--to` each work alone, and a partial build never lands on the tracked tables."""

    def test_neither_side_leaves_the_choice_to_the_stage(self) -> None:
        from airline_delays.cli import _year_window

        assert _year_window(None, None) is None

    def test_one_side_is_completed_by_the_edge_of_the_sample(self) -> None:
        from airline_delays.cli import _year_window
        from airline_delays.ingest import YEARS

        assert _year_window(2010, None) == tuple(range(2010, YEARS[-1] + 1))
        assert _year_window(None, 2003) == tuple(range(YEARS[0], 2004))
        assert _year_window(YEARS[0], YEARS[-1]) == YEARS

    def test_a_partial_window_needs_a_destination_of_its_own(self, tmp_path: Path) -> None:
        import typer

        from airline_delays.cli import _fact_window
        from airline_delays.ingest import YEARS

        with pytest.raises(typer.BadParameter, match="--out-dir"):
            _fact_window(2010, None, None)
        assert _fact_window(2010, None, tmp_path) == tuple(range(2010, YEARS[-1] + 1))
        assert _fact_window(YEARS[0], YEARS[-1], None) == YEARS
        assert _fact_window(None, None, None) is None

    @pytest.mark.parametrize("window", [["--from", "2010"], ["--to", "2003"]])
    def test_the_command_refuses_it_as_a_usage_error(self, window: list[str]) -> None:
        # The exit code, not the rendered text: the error panel is coloured and
        # wrapped differently from one terminal to the next.
        assert CliRunner().invoke(app, ["fact", *window]).exit_code == 2
