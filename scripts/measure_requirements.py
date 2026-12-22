"""Measure what the offline recipes cost in time and memory, and name the software behind them.

Runs each recipe of ``RECIPES`` `--runs` times, one after the other, and writes
``reports/requirements.json``: wall time and peak resident memory per run, the
machine described generically (chip family, cores, memory, operating system)
the version of every direct dependency, read from the environment that `uv sync`
builds from ``uv.lock``, and the storage both take. Appendix B of the study quotes that file.

Peak memory is the largest resident set of any single process of the recipe,
as the operating system reports it at exit, not the sum over processes.
`just estimate`, `just robustness` and `just event-study` write to a temporary
directory, so the committed reports are not touched.

Usage: ``uv run python scripts/measure_requirements.py`` (about fifteen minutes), on a machine
that is doing nothing else. ``--environment-only`` rewrites the machine, the software and the
storage and keeps the stored timings: use it when a dependency changes and nothing else does.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import statistics
import subprocess
import tempfile
import time
import tomllib
from datetime import datetime
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "reports" / "requirements.json"
RECIPES = {
    "demo": ["just", "demo"],
    "estimate": ["just", "estimate", "--outdir", "{tmp}"],
    "robustness": ["just", "robustness", "--outdir", "{tmp}"],
    "event-study": ["just", "event-study", "--outdir", "{tmp}"],
    "theory": ["just", "theory"],
    "test": ["just", "test"],
}


# The test that holds Appendix B to the file this script writes cannot pass while the file is
# being rewritten, so the recipes run with this variable set and that test skips itself.
MEASURING = {**os.environ, "AIRLINE_DELAYS_MEASURING": "1"}


def first_line(*command: str) -> str:
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout.split("\n")[0]


def machine() -> dict[str, object]:
    """Chip family, cores, memory and system: nothing that names a person or a host."""
    chip, system = platform.machine(), f"{platform.system()} {platform.release()}"
    if platform.system() == "Darwin":
        chip = first_line("sysctl", "-n", "machdep.cpu.brand_string")
        system = f"macOS {platform.mac_ver()[0]}"
    memory = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
    return {
        "chip": chip,
        "architecture": platform.machine(),
        "cores": os.cpu_count(),
        "memory_gb": round(memory / 2**30),
        "system": system,
    }


def software() -> dict[str, str]:
    """Every direct dependency of ``pyproject.toml``, development group included."""
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    wanted = [*project["project"]["dependencies"], *project["dependency-groups"]["dev"]]
    names = sorted({re.split(r"[\[<>=~! ]", item, maxsplit=1)[0] for item in wanted})
    return {
        "python": platform.python_version(),
        "uv": first_line("uv", "--version").split()[1],
        "just": first_line("just", "--version").split()[1],
        **{name: version(name) for name in names},
    }


def storage() -> dict[str, int]:
    """Megabytes of the tracked files and of the environment `uv sync` creates."""
    listing = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout
    tracked = [ROOT / name for name in listing.split("\0") if name]
    environment = [path for path in (ROOT / ".venv").rglob("*") if not path.is_symlink()]
    return {
        "tracked_files_mb": round(sum(p.stat().st_size for p in tracked if p.is_file()) / 1e6),
        "environment_mb": round(sum(p.stat().st_size for p in environment if p.is_file()) / 1e6),
    }


def run_once(command: list[str]) -> dict[str, float]:
    """Wall seconds and peak resident memory of one run; a failing recipe is an error."""
    load = os.getloadavg()[0]
    with tempfile.TemporaryDirectory() as tmp:
        argv = [part.replace("{tmp}", tmp) for part in command]
        started = time.perf_counter()
        process = subprocess.Popen(argv, cwd=ROOT, stdout=subprocess.DEVNULL, env=MEASURING)
        _, status, usage = os.wait4(process.pid, 0)
        seconds = time.perf_counter() - started
        process.returncode = os.waitstatus_to_exitcode(status)
    if process.returncode:
        raise SystemExit(f"{' '.join(command)} failed with exit code {process.returncode}")
    unit = 1 if platform.system() == "Darwin" else 1024  # ru_maxrss: bytes there, KiB on Linux
    return {
        "seconds": round(seconds, 1),
        "peak_memory_mb": round(usage.ru_maxrss * unit / 2**20),
        "load_average_before": round(load, 1),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument(
        "--environment-only",
        action="store_true",
        help="rewrite the machine, the software and the storage; keep the stored timings",
    )
    args = parser.parse_args()
    if args.environment_only:
        stored = json.loads(OUTPUT.read_text(encoding="utf-8"))
        stored.update(machine=machine(), software=software(), storage=storage())
        OUTPUT.write_text(json.dumps(stored, indent=2) + "\n", encoding="utf-8")
        return
    recipes = {}
    for name, command in RECIPES.items():
        runs = [run_once(command) for _ in range(args.runs)]
        recipes[name] = {
            "command": f"just {name}",
            "median_seconds": statistics.median(run["seconds"] for run in runs),
            "max_peak_memory_mb": max(run["peak_memory_mb"] for run in runs),
            "runs": runs,
        }
        print(name, recipes[name]["median_seconds"], "s", recipes[name]["max_peak_memory_mb"], "MB")
    document = {
        "measured_on": datetime.now().astimezone().date().isoformat(),
        "machine": machine(),
        "software": software(),
        "storage": storage(),
        "recipes": recipes,
    }
    OUTPUT.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
