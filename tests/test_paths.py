"""`airline_delays.paths` resolves a checkout, and refuses to run from anywhere else."""

from __future__ import annotations

from pathlib import Path

import pytest

from airline_delays import paths


def test_the_root_is_this_checkout() -> None:
    assert Path(__file__).resolve().parents[1] == paths.REPO_ROOT


def test_an_installed_copy_is_refused(tmp_path: Path) -> None:
    """From a wheel, `parents[2]` is the interpreter's library folder, not a checkout."""
    module = tmp_path / "lib" / "site-packages" / "airline_delays" / "paths.py"
    with pytest.raises(RuntimeError, match="runs from a checkout"):
        paths.checkout_root(module)
