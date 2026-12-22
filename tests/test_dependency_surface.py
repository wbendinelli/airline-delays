"""What the repository's own code takes from a package that arrives only as a dependency."""

from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = [path for folder in ("src", "scripts", "tests") for path in (ROOT / folder).rglob("*.py")]
STYLE = "src/airline_delays/theory/sapians_style.py"


def _imported(path: Path) -> set[str]:
    """The top-level packages a file imports, wherever in the file the import is."""
    names: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module.split(".")[0])
    return names


def test_no_module_imports_pillow() -> None:
    """Pillow comes with matplotlib and nothing here calls it (`SECURITY.md`, Dependencies)."""
    assert len(FILES) > 100
    users = sorted(path.relative_to(ROOT).as_posix() for path in FILES if "PIL" in _imported(path))
    assert users == []


def test_every_figure_is_saved_by_one_function_and_as_svg() -> None:
    """A raster format would send the figure through Pillow; SVG does not."""
    call = "." + "savefig("
    savers = sorted(
        path.relative_to(ROOT).as_posix()
        for path in FILES
        if call in path.read_text(encoding="utf-8")
    )
    assert savers == [STYLE]
    assert 'format="svg"' in (ROOT / STYLE).read_text(encoding="utf-8")
