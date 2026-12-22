"""Repository paths, resolved once from this file's location.

The only place in the package that walks up the tree: every stage imports
these constants instead of counting `parents[N]` itself.

The pipeline reads and writes inside a checkout. A wheel carries the code and
none of the data, and there `parents[2]` is the interpreter's library folder:
importing this module then fails with a message instead of letting a stage
write its tables next to `site-packages`.
"""

from __future__ import annotations

from pathlib import Path


def checkout_root(module_file: Path) -> Path:
    """The checkout that holds `module_file`, or an error naming the way to get one."""
    root = module_file.resolve().parents[2]
    if not (root / "pyproject.toml").is_file():
        raise RuntimeError(
            f"airline_delays runs from a checkout of its repository, and {root} is not one. "
            "Clone https://github.com/wbendinelli/airline-delays and run `uv sync` there."
        )
    return root


REPO_ROOT: Path = checkout_root(Path(__file__))
DATA: Path = REPO_ROOT / "data"
RAW: Path = DATA / "raw"
STAGED: Path = DATA / "staged"
ANALYSIS: Path = DATA / "analysis"
EXTERNAL: Path = DATA / "external"
REPORTS: Path = REPO_ROOT / "reports"
REPLICATION_REPORTS: Path = REPORTS / "replication"
PREDICTION_REPORTS: Path = REPORTS / "prediction"
THEORY_REPORTS: Path = REPORTS / "theory"
EXTENSION_REPORTS: Path = REPORTS / "extensions"
FIXTURES: Path = REPO_ROOT / "tests" / "fixtures"
