"""What a manifest says about files, and the check a reader runs on it offline.

A commit stamp alone cannot be checked once the commit is rewritten or lost. The sha256 and the
row count of every file read and written can, on any copy of the files.
"""

from __future__ import annotations

import csv
import gzip
import json
import subprocess
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from airline_delays import paths
from airline_delays.ingest import sha256_file


def tree_is_dirty(root: Path) -> bool | None:
    """Whether a tracked file differs from the commit; None where git cannot say.

    Call it before the stage writes: its own outputs are tracked files.
    """
    command = ["git", "-C", str(root), "status", "--porcelain", "--untracked-files=no"]
    try:
        out = subprocess.run(command, capture_output=True, text=True, timeout=30, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    return bool(out.stdout.strip()) if out.returncode == 0 else None


def count_rows(path: Path) -> int | None:
    """Rows of a Parquet or CSV file, the header excluded; None for any other format."""
    if path.suffix == ".parquet":
        import pyarrow.parquet as pq

        return int(pq.read_metadata(path).num_rows)
    if path.name.endswith((".csv", ".csv.gz")):
        opener: Any = gzip.open if path.suffix == ".gz" else open
        with opener(path, "rt", encoding="utf-8", newline="") as handle:
            return sum(1 for _ in csv.reader(handle)) - 1
    return None


def describe_files(
    files: Iterable[Path], base: Path, *, with_rows: bool = True
) -> list[dict[str, Any]]:
    """Path, bytes, sha256 and rows of each file, for the `inputs` or `outputs` of a manifest.

    A path is relative to the repository, or to `base` outside it, so no local path is recorded.
    """
    entries = []
    for path in files:
        entry: dict[str, Any] = {
            "path": _relative(path, base),
            "bytes": path.stat().st_size,
            "sha256": sha256_file(path),
        }
        rows = count_rows(path) if with_rows else None
        if rows is not None:
            entry["rows"] = rows
        entries.append(entry)
    return entries


def _relative(path: Path, base: Path) -> str:
    for folder in (paths.REPO_ROOT, base):
        if path.resolve().is_relative_to(folder.resolve()):
            return path.resolve().relative_to(folder.resolve()).as_posix()
    return path.name


def verify_manifest(manifest: Path, *folders: Path) -> tuple[list[str], list[str]]:
    """(files that contradict the manifest, files it names that are not on disk).

    Each path is looked up in the repository and then in `folders`. An absent file is not an
    error: the flight-level inputs of a committed manifest are not in the repository.
    """
    document = json.loads(manifest.read_text(encoding="utf-8"))
    wrong, absent = [], []
    for entry in [*document.get("inputs", []), *document.get("outputs", [])]:
        candidates = [folder / entry["path"] for folder in (paths.REPO_ROOT, *folders)]
        path = next((candidate for candidate in candidates if candidate.exists()), None)
        if path is None:
            absent.append(entry["path"])
            continue
        if sha256_file(path) != entry["sha256"]:
            wrong.append(f"{entry['path']}: sha256 differs from the manifest")
        if "rows" in entry and count_rows(path) != entry["rows"]:
            wrong.append(f"{entry['path']}: row count differs from the manifest")
    return wrong, absent
