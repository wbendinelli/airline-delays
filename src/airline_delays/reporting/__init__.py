"""Stage 9 -- reporting: the numbers manifest.

``summary`` reads every committed manifest and report and writes
``reports/summary.json``: the only source of numbers the READMEs quote
(`airline-delays summary`).
"""

from __future__ import annotations

from .summary import SUMMARY_PATH, build, check, write

__all__ = ["SUMMARY_PATH", "build", "check", "write"]
