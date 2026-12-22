"""`airline_delays`: Brazilian airline delays, from ANAC's raw VRA files to the estimates.

One subpackage per pipeline stage, in order: `ingest` downloads the raw monthly
CSVs, `staging` parses them into one canonical flight table, `fact` builds the
group x route x month fact table, `panel` the route-month panel, `estimation`
re-estimates Tables 2-7 of Bendinelli, Bettini & Oliveira (2016), `prediction`
fits the flight-level models, `theory` derives and checks the congestion model,
and `reporting` writes the numbers manifest and the reports. `definitions`
holds the scientific definitions every stage shares and `schema` the column
registry.
"""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("airline-delays")
except PackageNotFoundError:  # pragma: no cover - a source tree that was never installed
    __version__ = "0+unknown"

__all__ = ["__version__"]
