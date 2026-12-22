"""Run again every step of this archive that needs no model and no network, and report what moved.

    uv run python discussions/2026-12-22/reproduce.py            # every step
    uv run python discussions/2026-12-22/reproduce.py --frozen   # only the steps that read this folder alone

Each step is one of the scripts kept here, run as it ran on the day. A step
rewrites files the folder already holds, so the archive reproduces when no file
changes: this script hashes the folder before and after, lists every file whose
hash moved, and exits with 1 if there is one, or if a step stopped.

Two kinds of step.

- Frozen: reads this folder and nothing else, with sympy and the standard
  library. The verifier of the five sessions, the inputs built from their parts,
  the corpus and the tables of the three results pages. These run with `airline_delays` made unimportable, so "reads this
  folder alone" is checked and not only said. `tests/test_discussions_archive.py`
  runs them on every push.
- Against the modules: also imports `airline_delays.theory`, because the job of
  the step is to compare a sheet with what a module proves. The two calibration
  scorers and their self-tests, the primitives, the ledger of the statements
  the calibration proposed and the audit of wording. They
  reproduced at the commit that brought the archive in. A later change to a
  module can move them, and that is then a fact about the module and not about
  the day.

Not run here, and why. `collect.py` (three copies) reads the harness transcripts,
which are not published. `refs/verify_refs.py` and the two `refs/fetch_abstracts*.py`
query Crossref and OpenAlex. `refs/index_abstracts.py` reads the abstracts, which
are not committed. `stage2/dump_statements.py` writes the statements as the
modules word them today, and the parts kept here are the statements as the
models read them on the day.
"""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent

#: Runs a script with `airline_delays` unimportable. The folder of the script is the
#: working directory, so its sibling modules import as they do when it is run by name.
ALONE = (
    "import os, runpy, sys; sys.modules['airline_delays'] = None; "
    "sys.argv = [os.path.abspath(sys.argv[1]), *sys.argv[2:]]; "
    "runpy.run_path(sys.argv[0], run_name='__main__')"
)

Step = tuple[str, list[str], bool]

#: (folder, script and arguments, reads the modules). A wave starts when the one before ended.
WAVES: list[list[Step]] = [
    [
        ("stage2", ["verify_s1.py"], False),
        ("stage2", ["verify_s2.py"], False),
        ("stage2", ["verify_s3.py"], False),
        ("stage2", ["verify_s4.py"], False),
        ("stage2", ["verify_s5.py"], False),
        ("stage2", ["games.py"], False),
        ("refs", ["build_corpus.py"], False),
        ("stage0", ["make_referee_input.py"], False),
        ("stage0b", ["make_referee_input.py"], False),
        ("stage0", ["score.py", "--selftest"], True),
        ("stage0", ["score.py"], True),
        ("stage0b", ["score.py", "--selftest"], True),
        ("stage0b", ["score.py"], True),
        ("stage0b", ["primitives.py"], True),
        ("stage0b", ["pinned_scope.py"], True),
        ("stage1", ["primitives.py"], True),
        ("stage2", ["audit_check.py"], True),
        ("stage2", ["audit_after_fix.py"], True),
    ],
    [("stage2", ["build_inputs.py", "opening"], False), ("stage1", ["checks.py"], True)],
    [("stage2", ["build_inputs.py", "review"], False)],
    [("stage2", ["build_inputs.py", "closing"], False)],
    [
        (".", ["make_results.py"], False),
        (".", ["make_results_0b.py"], False),
        (".", ["make_results_2.py"], False),
    ],
]


def hashes() -> dict[str, str]:
    found = {}
    for path in sorted(HERE.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts:
            found[path.relative_to(HERE).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return found


def run(step: Step) -> tuple[Step, int, float, str]:
    folder, call, reads_modules = step
    command = [sys.executable, *call] if reads_modules else [sys.executable, "-c", ALONE, *call]
    start = time.monotonic()
    done = subprocess.run(command, cwd=HERE / folder, capture_output=True, text=True, check=False)
    return step, done.returncode, time.monotonic() - start, done.stderr


def main() -> int:
    frozen_only = "--frozen" in sys.argv[1:]
    before = hashes()
    stopped = 0
    with ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
        for wave in WAVES:
            steps = [step for step in wave if not (frozen_only and step[2])]
            for (folder, call, reads_modules), code, seconds, errors in pool.map(run, steps):
                kind = "modules" if reads_modules else "frozen "
                name = (folder + "/" if folder != "." else "") + " ".join(call)
                print(f"{'ok  ' if code == 0 else 'STOP'}  {kind}  {seconds:5.1f}s  {name}")
                if code != 0:
                    stopped += 1
                    print("      " + "\n      ".join(errors.strip().splitlines()[-4:]))
    after = hashes()
    moved = sorted(name for name in before.keys() & after.keys() if before[name] != after[name])
    added = sorted(after.keys() - before.keys())
    gone = sorted(before.keys() - after.keys())
    for label, names in (("changed", moved), ("new", added), ("gone", gone)):
        for name in names:
            print(f"{label}: {name}")
    print(
        f"steps stopped: {stopped}; files: {len(after)}; "
        f"changed: {len(moved)}; new: {len(added)}; gone: {len(gone)}"
    )
    return 1 if stopped or moved or added or gone else 0


if __name__ == "__main__":
    sys.exit(main())
