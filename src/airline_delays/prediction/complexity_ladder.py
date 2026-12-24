"""A ladder of model complexity: the rule, a linear model, one tree, boosted trees.

**[Extension]** on the flight-level predictor, and a pilot: it is not part of the
article and reads none of its estimates. The predictor goes from a one-column rule
straight to boosted trees. This module fits the two steps between them and reads
how much of the distance each covers. Nothing passes or fails, and nothing is tuned.

The protocol is `docs/notes/complexity-ladder-2026-12-23.md`, written before this
module and before any fit. "Section" in the comments below is a heading of that note.

The steps, on the eight test years of the rolling origin and both horizons:

0. the simple rule, the route's late share of the month before (read, not fitted);
1. a logistic regression on every column the predictor reads (`LinearDesign`, `_linear`);
2. one tree of the predictor's own kind (`_tree`), with two variants beside it;
3. the boosted trees of the predictor (read, not fitted).

"The predictor" and "the stored run" are those of the time, before ADR-0035: the settings are
`train.settings_before_adr_0035` and the run is the copy kept as `rolling_before_adr_0035.json`.

Reads `data/derived/ml/` (the modelling table, whose digest is checked first), and
`rolling_before_adr_0035.json` and `dataset_before_adr_0035.json` under `reports/prediction/`.
Writes `complexity_ladder.json`, which keeps each fit as it ends, and
`complexity_ladder.md`, written from it, both under `reports/prediction/`.

Run it with `just complexity-ladder`, which is::

    uv run python -m airline_delays.prediction.complexity_ladder

A second start fits only what the JSON does not hold yet.
"""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import math
import multiprocessing
import os
import platform
import time
import warnings
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path
from typing import TYPE_CHECKING, Any

from airline_delays import paths
from airline_delays import staging as staging_mod
from airline_delays.ingest import sha256_file
from airline_delays.prediction import dataset as ds
from airline_delays.prediction import evaluate as ev
from airline_delays.prediction import split as sp
from airline_delays.prediction import train as tx
from airline_delays.prediction.run import BEFORE_ADR_0035_NAME, dataset_beside

if TYPE_CHECKING:  # pragma: no cover - typing only
    import numpy as np
    import pandas as pd

REPO_ROOT = paths.REPO_ROOT
REPORT_DIR = REPO_ROOT / "reports" / "prediction"
REFERENCE_PATH = REPORT_DIR / BEFORE_ADR_0035_NAME
"""The stored run of the time of the protocol: the one ADR-0035 replaced, kept as a copy."""
REPORT_NAME = "complexity_ladder"
PROTOCOL = "docs/notes/complexity-ladder-2026-12-23.md"

# Section "What every step shares": the table, the target, the horizons, the scores.
TABLE_SHA256 = "270bb0bb2bff30f81f6011b61b57588b7d2a5d8bb5b7a89336480cf84177f0fb"
"""The digest of the table the protocol is frozen on, that of the stored run at 22abdfd."""

TARGET = "late15_arr"
RULE = "route_prevalence_l1"  # section "The steps", step 0: its name in the stored run
HORIZONS: tuple[str, ...] = ("D-1", "H-1")
SCORES: tuple[str, ...] = ("auc", "pr_auc", "brier")
THREADS = 8  # threads of the single trees, the default of `airline-delays predict`

# Section "The steps", the table of step 1.
LINEAR_PARAMS: dict[str, Any] = {"C": 1.0, "solver": "lbfgs", "tol": 1e-5, "max_iter": 2000}
"""The logistic regression's settings. `C` is the library's default penalty."""

# Section "The steps", step 2 and the two variants reported beside it.
TREE_PARAMS: dict[str, dict[str, Any]] = {
    "one_tree": {"n_estimators": 1, "learning_rate": 1.0},
    "first_round": {"n_estimators": 1},
    "one_tree_all_data": {
        "n_estimators": 1,
        "learning_rate": 1.0,
        "subsample": 1.0,
        "colsample_bytree": 1.0,
    },
}
"""What each single tree changes in the predictor's settings (`prediction.train`).

`one_tree` is step 2. `first_round` keeps the predictor's rate of 0.08 and so is the first
tree of its model. `one_tree_all_data` draws no sample of rows or columns.
"""

# The ladder from below to above, what is reported beside it, and what this module fits.
STEPS: tuple[str, ...] = ("rule", "linear", "one_tree", "boosted_trees")
VARIANTS: tuple[str, ...] = ("first_round", "one_tree_all_data")
FITTED: tuple[str, ...] = ("linear", *TREE_PARAMS)
LABEL: dict[str, str] = {
    "rule": "0, the simple rule",
    "linear": "1, linear model",
    "one_tree": "2, one tree",
    "boosted_trees": "3, boosted trees",
    "first_round": "one tree at the predictor's rate (its first round)",
    "one_tree_all_data": "one tree on all rows and columns",
}

Record = dict[str, Any]


# --------------------------------------------------------------- the linear design


@dataclass
class LinearDesign:
    """The sparse matrix of the logistic regression; every statistic is of the training years.

    Each row stores the same number of values: the standardised numbers, the flags of the
    columns that have a missing value in training, and one entry for each category. A level not
    seen in training, or a missing one, is stored as a zero.
    """

    numeric: tuple[str, ...]
    flagged: tuple[int, ...]
    categorical: tuple[str, ...]
    mean: np.ndarray
    scale: np.ndarray
    columns: list[np.ndarray]
    n_columns: int

    @classmethod
    def fit(cls, train: pd.DataFrame, features: Sequence[str]) -> LinearDesign:
        """Learn the means, the deviations, the flags and the levels from the training years.

        A number is any feature the predictor does not declare categorical, the 0/1 columns
        included. A column with a missing value in training gets a flag. A category keeps the
        levels training has, none dropped. A column that never varies is divided by one.
        """
        import numpy as np

        numeric = tuple(name for name in features if name not in ds.CATEGORICAL)
        categorical = tuple(name for name in features if name in ds.CATEGORICAL)
        mean, scale, flagged = np.zeros(len(numeric)), np.ones(len(numeric)), []
        for slot, name in enumerate(numeric):
            values = train[name].to_numpy("float64")
            known = np.isfinite(values)
            if not known.all():
                flagged.append(slot)
                values = values[known]
            if values.size:
                mean[slot] = values.mean()
                spread = values.std()
                scale[slot] = spread if spread > 0 else 1.0
        position = len(numeric) + len(flagged)
        columns = []
        for name in categorical:
            # The column of each code of the shared dictionary, -1 if training never has it.
            codes = train[name].cat.codes.to_numpy("int64")
            seen = np.bincount(codes[codes >= 0], minlength=len(train[name].cat.categories)) > 0
            column = np.full(seen.size + 1, -1, dtype="int32")  # the last slot is a missing level
            column[:-1][seen] = position + np.arange(int(seen.sum()), dtype="int32")
            columns.append(column)
            position += int(seen.sum())
        return cls(numeric, tuple(flagged), categorical, mean, scale, columns, position)

    def transform(self, frame: pd.DataFrame) -> Any:
        """The rows of any frame in that design, as a compressed sparse row matrix.

        A missing number becomes zero, the training mean after standardising, and sets its
        flag if the column has one. Values and positions are written into two arrays of one
        width, so the matrix is built without a second copy of the data.
        """
        import numpy as np
        from scipy.sparse import csr_matrix

        n, p = len(frame), len(self.numeric)
        width = p + len(self.flagged) + len(self.categorical)
        data = np.zeros((n, width), dtype="float64")
        index = np.empty((n, width), dtype="int32")
        index[:, : p + len(self.flagged)] = np.arange(p + len(self.flagged), dtype="int32")
        flag_of = {slot: p + place for place, slot in enumerate(self.flagged)}
        for slot, name in enumerate(self.numeric):
            values = frame[name].to_numpy("float64")
            known = np.isfinite(values)
            data[:, slot] = np.where(known, (values - self.mean[slot]) / self.scale[slot], 0.0)
            if slot in flag_of:
                data[:, flag_of[slot]] = ~known
        for place, (name, column) in enumerate(
            zip(self.categorical, self.columns, strict=True), start=p + len(self.flagged)
        ):
            found = column[frame[name].cat.codes.to_numpy("int64")]  # code -1 reads the last slot
            data[:, place] = found >= 0
            index[:, place] = np.where(found >= 0, found, max(int(column.max()), 0))
        starts = np.arange(0, n * width + 1, width, dtype="int32")
        return csr_matrix(
            (data.ravel(), index.ravel(), starts), shape=(n, self.n_columns), copy=False
        )


# ------------------------------------------------------------------------- one fit


@dataclass(frozen=True)
class Job:
    """One fit: a step (`linear` or a key of `TREE_PARAMS`) in one cell, a fold and a horizon."""

    dataset_dir: Path
    step: str
    fold: sp.Fold
    horizon: str


def _read(job: Job, years: tuple[int, ...]) -> pd.DataFrame:
    """The flights of `years` with a known target, and the columns of the job's horizon."""
    return sp.load_years(years, TARGET, tx.HORIZONS[job.horizon], dataset_dir=Path(job.dataset_dir))


def _linear(job: Job, params: dict[str, Any]) -> tuple[Record, np.ndarray, np.ndarray]:
    """Step 1: the logistic regression, fitted on the training years.

    The validation year is not read. The design is learned from training alone and then
    applied to the test year. A fit that reaches the limit of iterations keeps its scores and is
    marked as not converged. Returns the record, the truth and the predicted probabilities.
    """
    from sklearn.exceptions import ConvergenceWarning
    from sklearn.linear_model import LogisticRegression

    train, test = ds.align_categories(
        [_read(job, job.fold.train_years), _read(job, job.fold.test_years)]
    )
    started = time.perf_counter()
    design = LinearDesign.fit(train, tx.HORIZONS[job.horizon])
    y_train, n_train = train[TARGET].to_numpy("float64"), len(train)
    x_train = design.transform(train)
    del train  # the largest fold and its matrix do not need to be in memory together
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        model = LogisticRegression(**params).fit(x_train, y_train)
    seconds = time.perf_counter() - started
    del x_train
    record = {
        "n_train": n_train,
        "seconds": round(seconds, 2),
        "iterations": int(model.n_iter_[0]),
        "converged": not any(issubclass(w.category, ConvergenceWarning) for w in caught),
        "warnings": sorted({str(w.message).splitlines()[0] for w in caught}),
        "design_columns": design.n_columns,
        "missing_flags": [design.numeric[slot] for slot in design.flagged],
    }
    predicted = model.predict_proba(design.transform(test))[:, 1]
    return record, test[TARGET].to_numpy("float64"), predicted


def _tree(job: Job, params: dict[str, Any], threads: int) -> tuple[Record, np.ndarray, np.ndarray]:
    """Step 2 and its variants: one tree, through the predictor's own `train`.

    `params` overrides the settings before ADR-0035 with one round, so early stopping has nothing
    to choose, though the predictor's code still asks for a validation frame. The tree starts
    from the late share of training, and each leaf takes one Newton step in log-odds times the
    learning rate. The record keeps the number of leaves, the first column cut and the columns
    used. Returns the record, the truth and the predicted probabilities.
    """
    years = (job.fold.train_years, (job.fold.valid_year,), job.fold.test_years)
    train, valid, test = ds.align_categories([_read(job, part) for part in years])
    fitted = tx.train(
        train,
        valid,
        horizon=job.horizon,
        target=TARGET,
        params=tx.settings_before_adr_0035(params),
        n_jobs=threads,
    )
    predicted = fitted.predict(test)
    trees = fitted.model.get_booster().trees_to_dataframe()
    record = {
        "n_train": len(train),
        "seconds": round(fitted.seconds, 2),
        "trees": int(trees["Tree"].nunique()),
        "leaves": int((trees["Feature"] == "Leaf").sum()),
        "root": str(trees["Feature"].iloc[0]),
        "columns_used": sorted(set(trees["Feature"]) - {"Leaf"}),
    }
    return record, test[TARGET].to_numpy("float64"), predicted


def _work(job: Job, settings: dict[str, Any]) -> tuple[Record, np.ndarray]:
    """Read, fit and score. Runs in a process of its own, which gives the memory back."""
    if job.step == "linear":
        record, y_test, predicted = _linear(job, settings["linear"])
    else:
        record, y_test, predicted = _tree(job, settings["trees"][job.step], settings["threads"])
    scores = ev.binary_metrics(y_test, predicted)
    if scores["n"] != len(y_test):
        raise ValueError(f"{job.step} left {len(y_test) - scores['n']} test rows with no score")
    return {"n_test": scores["n"], **{name: scores[name] for name in SCORES}, **record}, predicted


def fit_apart(job: Job) -> tuple[Record, np.ndarray]:
    """The fit in a fresh process, handed the settings so that both processes hold the same."""
    settings = {"linear": LINEAR_PARAMS, "trees": TREE_PARAMS, "threads": THREADS}
    context = multiprocessing.get_context("spawn")
    with ProcessPoolExecutor(max_workers=1, mp_context=context) as pool:
        return pool.submit(_work, job, settings).result()


def fit_cell(job: Job, *, repeat: bool) -> Record:
    """The record of one fit; with `repeat`, a second fit and how far the two are apart."""
    import numpy as np

    started = time.perf_counter()
    record, predicted = fit_apart(job)
    if repeat:
        again, second = fit_apart(job)
        record["repeat"] = {
            "scores_equal": all(record[name] == again[name] for name in SCORES),
            "iterations_equal": record["iterations"] == again["iterations"],
            "largest_probability_difference": float(np.abs(predicted - second).max()),
            "seconds": again["seconds"],
        }
    return {
        "step": job.step,
        "fold": job.fold.name,
        "test_year": job.fold.test_years[0],
        "horizon": job.horizon,
        **record,
        "seconds_total": round(time.perf_counter() - started, 2),
        "finished_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }


# ------------------------------------------------------------------------- the run


def table_on_disk(dataset_dir: Path) -> str:
    """The digest of the table's files as they are now, whatever the manifest beside them says."""
    files = sorted(Path(dataset_dir).glob("year=*/part-0.parquet"))
    return ds.table_digest(
        (int(path.parent.name.removeprefix("year=")), sha256_file(path)) for path in files
    )


def _versions() -> dict[str, str]:
    """The version of Python and of every library a score depends on."""
    names = ("scikit-learn", "xgboost", "scipy", "numpy", "pandas", "pyarrow")
    return {
        "python": platform.python_version(),
        **{name: importlib.metadata.version(name) for name in names},
    }


def _meta() -> dict[str, Any]:
    """What must be the same for two starts to share one report."""
    return {
        "protocol": PROTOCOL,
        "target": TARGET,
        "table_sha256": TABLE_SHA256,
        "linear": LINEAR_PARAMS,
        "trees": {
            name: tx.settings_before_adr_0035(changed) for name, changed in TREE_PARAMS.items()
        },
        "threads_of_the_trees": THREADS,
        "versions": _versions(),
    }


def run(
    dataset_dir: Path = ds.DATASET_DIR,
    out_dir: Path = REPORT_DIR,
    reference: Path = REFERENCE_PATH,
    folds: tuple[sp.Fold, ...] | None = None,
) -> dict[str, Any]:
    """Every fit the JSON does not keep yet, one at a time, then the report and its page.

    Stops before any fit if the table on the disk or that of the stored run is not the
    protocol's, or if the JSON holds fits made under other settings or library versions. Stops
    also if a fold has another number of flights than in the stored run. The linear fits of the
    first and the last fold are made twice (section "What is reported", item 5).
    """
    folds = sp.rolling_origin() if folds is None else folds
    stored = json.loads(Path(reference).read_text(encoding="utf-8"))
    described = json.loads(dataset_beside(reference).read_text(encoding="utf-8"))
    for name, found in (
        ("the table on the disk", table_on_disk(dataset_dir)),
        ("the table of the stored run", described["table_sha256"]),
    ):
        if found != TABLE_SHA256:
            raise RuntimeError(f"{name} has the digest {found[:12]}, not {TABLE_SHA256[:12]}")
    if stored["target"] != TARGET:
        raise RuntimeError(f"the stored run has the target {stored['target']}")

    path = Path(out_dir) / f"{REPORT_NAME}.json"
    meta, fits, starts = _meta(), [], []
    if path.exists():
        kept = json.loads(path.read_text(encoding="utf-8"))
        if kept["meta"] != json.loads(json.dumps(meta)):
            raise RuntimeError(f"{path} holds fits made under other settings or versions")
        fits, starts = kept["fits"], kept["starts"]
    starts.append(
        {
            "started_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "git_commit": staging_mod.git_commit(REPO_ROOT, short=True),
            "platform": platform.platform(),
            "cpu_count": os.cpu_count(),
            "load_average": [round(value, 2) for value in os.getloadavg()],
        }
    )
    done = {(fit["step"], fit["fold"], fit["horizon"]) for fit in fits}
    twice = {folds[0].name, folds[-1].name}
    entries = {entry["name"]: entry for entry in stored["folds"]}
    for step in FITTED:
        for fold in folds:
            for horizon in HORIZONS:
                if (step, fold.name, horizon) in done:
                    continue
                record = fit_cell(
                    Job(Path(dataset_dir), step, fold, horizon),
                    repeat=step == "linear" and fold.name in twice,
                )
                for size in ("n_train", "n_test"):
                    if record[size] != entries[fold.name][size]:
                        raise RuntimeError(f"{fold.name}: {size} is not that of the stored run")
                fits.append(record)
                _write(path, {"meta": meta, "starts": starts, "fits": fits})
                print(
                    f"{step} {fold.name} {horizon}: AUC {record['auc']:.4f} "
                    f"Brier {record['brier']:.4f} ({record['seconds']:.0f}s)",
                    flush=True,
                )
    report = {"meta": meta, "starts": starts, "fits": fits, **build_ladder(fits, stored, folds)}
    _write(path, report)
    path.with_suffix(".md").write_text(render(report), encoding="utf-8")
    return report


def _write(path: Path, document: dict[str, Any]) -> None:
    """Whole or not at all, so that a stop leaves the last good file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(".json.part")
    part.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    part.replace(path)


# ---------------------------------------------------------------------- the ladder


def gain(score: str, below: Record, above: Record) -> float:
    """How much better `above` is than `below`; positive is better in every score."""
    change = float(above[score]) - float(below[score])
    return -change if score == "brier" else change


def share(score: str, cells: Sequence[Record]) -> float | None:
    """The share of the distance from the rule to the boosted trees the linear model covers.

    Over several cells it is a ratio of sums, so a cell weighs by its distance.
    """
    covered = math.fsum(gain(score, c["steps"]["rule"], c["steps"]["linear"]) for c in cells)
    whole = math.fsum(gain(score, c["steps"]["rule"], c["steps"]["boosted_trees"]) for c in cells)
    return covered / whole if whole else None


def build_ladder(
    fits: Sequence[Record], stored: dict[str, Any], folds: Sequence[sp.Fold]
) -> dict[str, Any]:
    """The cells, the gains, the shares and the ranges, from the fits and the stored run."""
    kept = {(fit["step"], fit["fold"], fit["horizon"]): fit for fit in fits}
    entries = {entry["name"]: entry for entry in stored["folds"]}
    cells = []
    for horizon in HORIZONS:
        for fold in folds:
            entry = entries[fold.name]
            sources = {
                "rule": entry["baselines"][RULE],
                "boosted_trees": entry["models"][horizon],
                **{step: kept[(step, fold.name, horizon)] for step in FITTED},
            }
            scores = {
                step: {name: source[name] for name in SCORES} for step, source in sources.items()
            }
            cell: Record = {
                "horizon": horizon,
                "test_year": fold.test_years[0],
                "steps": {step: scores[step] for step in STEPS},
                "variants": {step: scores[step] for step in VARIANTS},
                "gains": {
                    above: {name: gain(name, scores[below], scores[above]) for name in SCORES}
                    for below, above in pairwise(STEPS)
                },
            }
            cell["share"] = {name: share(name, [cell]) for name in ("auc", "brier")}
            cells.append(cell)
    groups = {h: [c for c in cells if c["horizon"] == h] for h in HORIZONS} | {"all": cells}
    summary = {}
    for name, group in groups.items():
        summary[name] = {
            "cells": len(group),
            "share": {
                score: {"value": share(score, group), **_range([c["share"][score] for c in group])}
                for score in ("auc", "brier")
            },
            "steps": {
                step: {
                    score: _range([{**c["steps"], **c["variants"]}[step][score] for c in group])
                    for score in SCORES
                }
                for step in (*STEPS, *VARIANTS)
            },
            "gains": {
                step: {
                    score: {
                        **_range([c["gains"][step][score] for c in group]),
                        "cells_better": sum(c["gains"][step][score] > 0 for c in group),
                    }
                    for score in SCORES
                }
                for step in STEPS[1:]
            },
        }
    seconds = {
        step: _range([fit["seconds"] for fit in fits if fit["step"] == step])
        | {"sum": round(math.fsum(fit["seconds"] for fit in fits if fit["step"] == step), 2)}
        for step in FITTED
    }
    boosted = [entries[fold.name]["models"][h]["seconds"] for fold in folds for h in HORIZONS]
    seconds["boosted_trees"] = _range(boosted) | {"sum": round(math.fsum(boosted), 2)}
    return {"cells": cells, "summary": summary, "seconds": seconds}


def _range(values: Sequence[float | None]) -> dict[str, float | None]:
    """The smallest value, the median and the largest, without the undefined ones."""
    known = [float(value) for value in values if value is not None]
    if not known:
        return {"min": None, "median": None, "max": None}
    ordered, middle = sorted(known), len(known) // 2
    median = ordered[middle] if len(known) % 2 else (ordered[middle - 1] + ordered[middle]) / 2
    return {"min": ordered[0], "median": median, "max": ordered[-1]}


# ---------------------------------------------------------------------- the page


def _num(value: float | None, digits: int = 4) -> str:
    """A number at a fixed count of decimals, or `n/a`."""
    return "n/a" if value is None else f"{value:.{digits}f}"


def _span(entry: dict[str, Any], digits: int = 4) -> str:
    """The smallest and the largest value of a `_range`, as text."""
    return f"{_num(entry['min'], digits)} to {_num(entry['max'], digits)}"


def render(report: dict[str, Any]) -> str:
    """The page; every number in it comes from `report`."""
    title = {"D-1": "day before (D-1)", "H-1": "inbound delay known (H-1)", "all": "both"}
    summary = report["summary"]
    lines = [
        "# A ladder of model complexity: the readings",
        "",
        "**[Extension]** A pilot on the flight-level predictor. The protocol is",
        f"`{PROTOCOL}`. This page is written by",
        "`src/airline_delays/prediction/complexity_ladder.py`. Nothing here passes or fails.",
        "",
        "## The share the linear model covers",
        "",
        "The distance from the simple rule to the boosted trees, and the part of it the linear",
        "model covers: a ratio of sums over the cells, with the smallest and the largest cell.",
        "",
        "| horizon | cells | share, AUC | cells, AUC | share, Brier | cells, Brier |",
        "|---|---|---|---|---|---|",
    ]
    for name, entry in summary.items():
        auc, brier = entry["share"]["auc"], entry["share"]["brier"]
        lines.append(
            f"| {title[name]} | {entry['cells']} | {_num(auc['value'], 3)} | {_span(auc, 3)} | "
            f"{_num(brier['value'], 3)} | {_span(brier, 3)} |"
        )
    lines += [
        "",
        "## The ladder over the test years",
        "",
        "The smallest and the largest test year of each step. The last two rows of each horizon",
        "are variants of step 2 and not steps.",
        "",
        "| horizon | step | AUC | PR-AUC | Brier |",
        "|---|---|---|---|---|",
    ]
    for horizon in HORIZONS:
        for step, entry in summary[horizon]["steps"].items():
            spans = " | ".join(_span(entry[score]) for score in SCORES)
            lines.append(f"| {horizon} | {LABEL[step]} | {spans} |")
    lines += [
        "",
        "## The gain of each step over the one below",
        "",
        "Positive is better in every score. The count is of the test years in which the step is",
        "better than the one below.",
        "",
        "| horizon | step | AUC: median | AUC: range | better | Brier: median | Brier: range | better |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for horizon in HORIZONS:
        for step, entry in summary[horizon]["gains"].items():
            parts = [
                f"{_num(entry[s]['median'])} | {_span(entry[s])} | "
                f"{entry[s]['cells_better']} of {summary[horizon]['cells']}"
                for s in ("auc", "brier")
            ]
            lines.append(f"| {horizon} | {LABEL[step]} | {' | '.join(parts)} |")
    for score, name in (("auc", "AUC"), ("pr_auc", "PR-AUC"), ("brier", "Brier")):
        heads = [LABEL[step] for step in (*STEPS, *VARIANTS)]
        with_share = score != "pr_auc"
        lines += [
            "",
            f"## {name}, cell by cell",
            "",
            f"| horizon | test year | {' | '.join(heads)} |{' share |' if with_share else ''}",
            "|---" * (2 + len(heads) + with_share) + "|",
        ]
        for cell in report["cells"]:
            every = {**cell["steps"], **cell["variants"]}
            row = " | ".join(_num(every[step][score]) for step in (*STEPS, *VARIANTS))
            tail = f" {_num(cell['share'][score], 3)} |" if with_share else ""
            lines.append(f"| {cell['horizon']} | {cell['test_year']} | {row} |{tail}")
    lines += [
        "",
        "## Seconds",
        "",
        "Preparation of the design and fit, without reading the table. The boosted trees are the",
        "seconds the stored run kept, from its own day.",
        "",
        "| model | shortest fit | longest fit | all sixteen |"
        if len(report["cells"]) == 16
        else "| model | shortest fit | longest fit | all |",
        "|---|---|---|---|",
    ]
    lines += [
        f"| {LABEL[step]} | {_num(entry['min'], 1)} | {_num(entry['max'], 1)} | "
        f"{_num(entry['sum'], 1)} |"
        for step, entry in report["seconds"].items()
    ]
    lines += [
        "",
        "## The linear fits",
        "",
        "| horizon | test year | columns | iterations | converged | seconds | second fit |",
        "|---|---|---|---|---|---|---|",
    ]
    for fit in (fit for fit in report["fits"] if fit["step"] == "linear"):
        again = fit.get("repeat")
        text = "not made"
        if again:
            same = "scores equal" if again["scores_equal"] else "scores not equal"
            text = (
                f"{same}, largest difference in a probability "
                f"{again['largest_probability_difference']:.1e}"
            )
        lines.append(
            f"| {fit['horizon']} | {fit['test_year']} | {fit['design_columns']} | "
            f"{fit['iterations']} | {'yes' if fit['converged'] else 'no'} | "
            f"{_num(fit['seconds'], 1)} | {text} |"
        )
    lines += [
        "",
        "## The single trees",
        "",
        "| model | horizon | test year | leaves | first column cut | columns used |",
        "|---|---|---|---|---|---|",
    ]
    lines += [
        f"| {LABEL[fit['step']]} | {fit['horizon']} | {fit['test_year']} | {fit['leaves']} | "
        f"`{fit['root']}` | {len(fit['columns_used'])} |"
        for fit in report["fits"]
        if fit["step"] in ("one_tree", "one_tree_all_data")
    ]
    meta = report["meta"]
    versions = ", ".join(f"{name} {value}" for name, value in meta["versions"].items())
    lines += ["", "## Conditions", "", f"- Table `{meta['table_sha256']}`.", f"- {versions}."]
    lines += [
        f"- Started {start['started_at']} at commit `{start['git_commit']}`, {start['platform']}, "
        f"load average {start['load_average'][0]:g}."
        for start in report["starts"]
    ]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    """The command line: run what is missing, write both files, print the summary share."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("--dataset-dir", type=Path, default=ds.DATASET_DIR)
    parser.add_argument("--out", type=Path, default=REPORT_DIR)
    parser.add_argument("--reference", type=Path, default=REFERENCE_PATH)
    args = parser.parse_args(argv)
    report = run(args.dataset_dir, args.out, args.reference)
    whole = report["summary"]["all"]["share"]
    print(
        f"ladder finished: {len(report['fits'])} fits. The linear model covers "
        f"{_num(whole['auc']['value'], 3)} of the distance in AUC and "
        f"{_num(whole['brier']['value'], 3)} in Brier."
    )
    return 0


if __name__ == "__main__":  # pragma: no cover - entry point
    raise SystemExit(main())
