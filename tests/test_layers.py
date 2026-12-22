"""The package is a stack: a subpackage imports only the ones below it (docs/architecture.md)."""

from __future__ import annotations

import ast
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1] / "src" / "airline_delays"

# Bottom to top: the shared definitions and the registry, then the stages of ADR-0021 in order.
LAYERS = (
    "definitions",
    "schema",
    "ingest",
    "staging",
    "reference",
    "fact",
    "panel",
    "estimation",
    "prediction",
    "theory",
    "reporting",
)
SHARED = {"paths", "__version__"}  # package-level names that belong to no layer
EXCEPTIONS = {
    # The registry takes the fact table's column names from the code that writes them, so the two
    # lists cannot drift. No cycle at load time: `fact` imports the writer of `schema` inside functions.
    ("schema", "fact"),
}


def _imports(path: Path) -> set[str]:
    """The first name under `airline_delays` of every absolute import, deferred ones included."""
    found: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            names = [f"{node.module}.{alias.name}" for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level > 1:
            names = [
                f"airline_delays.{node.module or node.names[0].name}"
            ]  # `from ..fact import x`
        else:
            continue
        found |= {name.split(".")[1] for name in names if name.startswith("airline_delays.")}
    return found


def _edges() -> set[tuple[str, str]]:
    """(importer, imported) for every import between two subpackages."""
    pairs = {
        (layer, name)
        for layer in LAYERS
        for path in (PACKAGE / layer).rglob("*.py")
        for name in _imports(path)
    }
    return {(layer, name) for layer, name in pairs if name != layer and name not in SHARED}


def test_every_subpackage_has_a_layer() -> None:
    assert {path.parent.name for path in PACKAGE.glob("*/__init__.py")} == set(LAYERS)


def test_imports_only_point_down() -> None:
    allowed = {(up, down) for i, up in enumerate(LAYERS) for down in LAYERS[:i]}
    upward = _edges() - allowed
    assert upward - EXCEPTIONS == set(), "import against the layer order (docs/architecture.md)"
    assert upward >= EXCEPTIONS, "an exception that no longer happens: remove it from EXCEPTIONS"
