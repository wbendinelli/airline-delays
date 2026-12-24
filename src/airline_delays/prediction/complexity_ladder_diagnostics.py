"""Why a plain linear model scores close to the predictor's boosted trees: diagnostics.

[Extension] on the flight-level predictor. It estimates nothing of the article.

**What it follows.** The section "Diagnostics after the ladder" of
`docs/notes/complexity-ladder-2026-12-23.md`, which names readings A to G and was committed
before any fit here. Readings H and I were added there after A to G were read, and
before their own fits. Both models keep the settings of the ladder, and "the predictor's settings"
are those before ADR-0035 (`train.settings_before_adr_0035`). What varies is the number of
trees, the rows, the seed, or one named setting. A test year is read to describe and never to
choose: trees are counted on a validation year or on days held out of the training years.

**What it reads.** The modelling table under `data/derived/ml/`, checked against the digest of
the protocol; `reports/prediction/rolling_before_adr_0035.json`, the stored boosted trees; and
`reports/prediction/complexity_ladder.json`, the linear fits of the ladder.

**What it writes.** `complexity_ladder_diagnostics.json` and `.md` under `reports/prediction/`.
Each task is kept in the JSON as it ends, so a second start runs only what is missing.

**How to run it.** `just ladder-diagnostics`, which is::

    uv run python -m airline_delays.prediction.complexity_ladder_diagnostics
"""

from __future__ import annotations

import json
import math
import multiprocessing
import os
import time
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import TYPE_CHECKING, Any

from airline_delays import staging as staging_mod
from airline_delays.prediction import complexity_ladder as cl
from airline_delays.prediction import dataset as ds
from airline_delays.prediction import evaluate as ev
from airline_delays.prediction import split as sp
from airline_delays.prediction import train as tx

if TYPE_CHECKING:  # pragma: no cover - typing only
    import numpy as np
    import pandas as pd

REPORT_NAME = "complexity_ladder_diagnostics"
TARGET = cl.TARGET
# Note, "Diagnostics after the ladder", reading B.
ROUNDS = 600
"""Trees fitted for the curves, with no early stopping."""

# Note, "Diagnostics after the ladder", reading H.
LOGGED_ROUNDS = 300
"""Trees fitted for reading H, more than the stored rule keeps in any of its cells."""

# Note, "Diagnostics after the ladder", reading B.
GRID: tuple[int, ...] = (10, 25, 50, 75, 100, 150, 200, 300, 400, 500, 600)
"""Numbers of trees at which the validation and the test year are scored."""

# Note, "Diagnostics after the ladder", reading F. The same five as the seed spread of 2006 and 2013.
SEEDS: tuple[int, ...] = (0, 1, 2, 3, 4)
# Note, "Diagnostics after the ladder", reading D.
HOLD_DAYS, STOP_DAYS, HOLD_ROWS = 0.10, 0.05, 0.05
"""Shares of the training years: whole days to score, whole days to stop on, rows to score."""

# Note, "Diagnostics after the ladder", reading I.
HOLD_MONTHS, STOP_MONTHS = 0.20, 0.10
"""Shares of the months of the training years: whole months to score and whole months to stop on."""

# Note, "Diagnostics after the ladder", reading G.
PROBES: dict[str, dict[str, Any]] = {
    "onehot": {"max_cat_to_onehot": 1000},
    "depth4": {"max_depth": 4},
    "slow": {"learning_rate": 0.03, "n_estimators": 3000},
}
"""The one thing each probe changes in the predictor's settings."""
# Note, "Diagnostics after the ladder", reading D.
STUMPS: dict[str, Any] = {"max_depth": 1, "learning_rate": 0.3}
"""Trees of one cut: curves and thresholds in every column, and no interaction."""

# Note, "Diagnostics after the ladder", the column "Where". A "cell" serves readings A, B and C.
TASKS: tuple[tuple[str, int, str], ...] = (
    ("cell", 2008, "D-1"),
    ("cell", 2008, "H-1"),
    ("cell", 2011, "D-1"),
    ("cell", 2011, "H-1"),
    ("curve", 2007, "D-1"),
    ("curve", 2013, "D-1"),
    ("seeds", 2007, "D-1"),
    ("seeds", 2008, "D-1"),
    ("seeds", 2008, "H-1"),
    ("hold_out", 2008, "D-1"),
    ("hold_out", 2011, "D-1"),
    ("window", 2011, "D-1"),
    ("probes", 2008, "D-1"),
    ("probes", 2011, "D-1"),
    ("hold_out_months", 2008, "D-1"),
    ("hold_out_months", 2011, "D-1"),
    ("logged", 2008, "D-1"),
    ("logged", 2011, "H-1"),
)
"""Kind of task, test year and horizon, in the order they run."""

Record = dict[str, Any]
"""A piece of the JSON report."""


# ------------------------------------------------------------------------ readings


def scores(y: np.ndarray, p: np.ndarray) -> Record:
    """The predictor's three scores, the log loss and the two levels."""
    import numpy as np

    entry = ev.binary_metrics(y, p)
    q = np.clip(p, 1e-15, 1 - 1e-15)
    return {
        "n": entry["n"],
        **{name: entry[name] for name in cl.SCORES},
        "log_loss": float(-np.mean(y * np.log(q) + (1 - y) * np.log(1 - q))),
        "late": float(y.mean()),
        "mean_predicted": float(p.mean()),
    }


def stop_at(values: Sequence[float], patience: int | None, *, larger: bool = False) -> int:
    """The trees kept by a rule: the best round so far once `patience` rounds bring none better.

    With no patience, the best round of all. Counts trees, one more than the round's index.
    """
    best, kept = -math.inf, 0
    for index, value in enumerate(values):
        signed = value if larger else -value
        if signed > best:
            best, kept = signed, index
        elif patience is not None and index - kept >= patience:
            break
    return kept + 1


def ranks(p: np.ndarray) -> np.ndarray:
    """The place of each flight in the model's order, from 0 to 1, ties at their mean."""
    from scipy.stats import rankdata

    return rankdata(p) / len(p)


def within(y: np.ndarray, p: np.ndarray, group: np.ndarray) -> float:
    """AUC inside each group, weighted by the pairs of one late and one punctual flight in it."""
    import numpy as np

    total = weight = 0.0
    for value in np.unique(group):
        mask = group == value
        late = float(y[mask].sum())
        pairs = late * (mask.sum() - late)
        if pairs:
            total += pairs * ev.binary_metrics(y[mask], p[mask])["auc"]
            weight += pairs
    return total / weight


def shifted_to(p: np.ndarray, level: float) -> np.ndarray:
    """The same order with one constant added in log-odds so that the mean is `level`."""
    import numpy as np
    from scipy.optimize import brentq
    from scipy.special import expit, logit

    z = logit(np.clip(p, 1e-9, 1 - 1e-9))
    return expit(z + brentq(lambda c: float(expit(z + c).mean()) - level, -10, 10))


def compare(
    y: np.ndarray,
    linear: np.ndarray,
    trees: np.ndarray,
    month: np.ndarray,
    linked: np.ndarray,
) -> Record:
    """How far the two orders agree, and what each is worth where they part."""
    import numpy as np
    from scipy.special import expit, logit

    a, b = ranks(linear), ranks(trees)
    gap = np.abs(a - b)
    apart = gap >= np.quantile(gap, 0.9)
    top_a, top_b = a >= 0.9, b >= 0.9
    middle = expit(
        (logit(np.clip(linear, 1e-9, 1 - 1e-9)) + logit(np.clip(trees, 1e-9, 1 - 1e-9))) / 2
    )

    def pair(mask: np.ndarray) -> Record:
        """Both models on one group of flights."""
        return {
            "n": int(mask.sum()),
            "late": float(y[mask].mean()),
            "rank_correlation": float(np.corrcoef(ranks(a[mask]), ranks(b[mask]))[0, 1]),
            "auc_linear": ev.binary_metrics(y[mask], linear[mask])["auc"],
            "auc_trees": ev.binary_metrics(y[mask], trees[mask])["auc"],
        }

    level = float(y.mean())
    return {
        "all": pair(np.ones(len(y), dtype=bool)),
        "with_inbound_leg": pair(linked),
        "without_inbound_leg": pair(~linked),
        "tenth_with_the_widest_gap": pair(apart),
        "the_other_nine_tenths": pair(~apart),
        "median_rank_gap": float(np.median(gap)),
        "top_tenth": {
            "shared": float((top_a & top_b).sum() / top_b.sum()),
            "late_linear": float(y[top_a].mean()),
            "late_trees": float(y[top_b].mean()),
        },
        "within_month": {
            "linear": within(y, linear, month),
            "trees": within(y, trees, month),
        },
        "mean_of_the_two": scores(y, middle),
        "at_the_observed_level": {
            "brier_linear": scores(y, shifted_to(linear, level))["brier"],
            "brier_trees": scores(y, shifted_to(trees, level))["brier"],
        },
        "by_month": [
            {
                "month": int(value),
                "late": float(y[month == value].mean()),
                "linear": float(linear[month == value].mean()),
                "trees": float(trees[month == value].mean()),
            }
            for value in np.unique(month)
        ],
    }


# ---------------------------------------------------------------------------- fits


def _fold(year: int) -> sp.Fold:
    """The predictor's own fold: train to `year` minus 2, validate on the year between."""
    return sp.rolling_origin((year,))[0]


def _frames(root: Path, horizon: str, *years: tuple[int, ...]) -> list[pd.DataFrame]:
    """One frame for each group of years, their categories in one shared dictionary."""
    features = tx.HORIZONS[horizon]
    return ds.align_categories(
        [sp.load_years(part, TARGET, features, dataset_dir=root) for part in years]
    )


def _y(frame: pd.DataFrame) -> np.ndarray:
    """The target as numbers."""
    return frame[TARGET].to_numpy("float64")


def _trees(fitted: tx.Fitted) -> int:
    """The number of trees kept: the best round counts from zero."""
    if fitted.best_iteration is None:
        raise ValueError("the fit reports no best round, so its trees cannot be counted")
    return fitted.best_iteration + 1


def fit_linear(
    train: pd.DataFrame, horizon: str, params: Record, tests: Sequence[pd.DataFrame]
) -> tuple[Record, list[np.ndarray]]:
    """The ladder's logistic regression on `train`, and its predictions on each frame."""
    from sklearn.linear_model import LogisticRegression

    started = time.perf_counter()
    design = cl.LinearDesign.fit(train, tx.HORIZONS[horizon])
    model = LogisticRegression(**params).fit(design.transform(train), _y(train))
    seconds = time.perf_counter() - started
    record = {
        "n_train": len(train),
        "seconds": round(seconds, 2),
        "iterations": int(model.n_iter_[0]),
        "converged": int(model.n_iter_[0]) < params["max_iter"],
    }
    return record, [model.predict_proba(design.transform(frame))[:, 1] for frame in tests]


def fit_rounds(
    train: pd.DataFrame,
    watched: Sequence[pd.DataFrame],
    horizon: str,
    params: Record,
    settings: Record,
) -> tuple[Any, list[Record], float]:
    """The predictor's trees for a fixed number of rounds, both metrics kept at each round."""
    import xgboost as xgb

    features = list(tx.HORIZONS[horizon])
    model = xgb.XGBClassifier(
        **{
            **tx.settings_before_adr_0035(),
            "n_estimators": settings["rounds"],
            **params,
            "eval_metric": ["auc", "logloss"],
            "n_jobs": settings["threads"],
            "verbosity": 0,
        }
    )
    started = time.perf_counter()
    model.fit(
        train[features],
        train[TARGET].to_numpy("float32"),
        eval_set=[(frame[features], frame[TARGET].to_numpy("float32")) for frame in watched],
        verbose=False,
    )
    seconds = time.perf_counter() - started
    history = model.evals_result()
    return model, [history[f"validation_{i}"] for i in range(len(watched))], seconds


def _after(model: Any, frame: pd.DataFrame, horizon: str, trees: int) -> np.ndarray:
    """The probabilities after the first `trees` rounds of a longer fit."""
    import numpy as np

    part = model.predict_proba(frame[list(tx.HORIZONS[horizon])], iteration_range=(0, trees))
    return np.asarray(part[:, 1], dtype="float64")


def _rules(history: Record) -> dict[str, int]:
    """The trees four stopping rules keep. The first is the predictor's own rule.

    The others change one thing at a time: the metric, log loss or AUC, and the patience, 40
    rounds or the whole curve.
    """
    return {
        "log_loss_patience_40": stop_at(history["logloss"], tx.EARLY_STOPPING_ROUNDS),
        "log_loss_best_of_all": stop_at(history["logloss"], None),
        "auc_patience_40": stop_at(history["auc"], tx.EARLY_STOPPING_ROUNDS, larger=True),
        "auc_best_of_all": stop_at(history["auc"], None, larger=True),
    }


def _config_value(document: Any, name: str) -> Any:
    """A setting the library filled in by itself, found anywhere in the saved configuration."""
    if isinstance(document, dict):
        if name in document and not isinstance(document[name], dict):
            return document[name]
        document = list(document.values())
    if isinstance(document, list):
        for item in document:
            found = _config_value(item, name)
            if found is not None:
                return found
    return None


# --------------------------------------------------------------------------- tasks


def curve(root: Path, year: int, horizon: str, settings: Record, *, linear: bool = False) -> Record:
    """Scores by number of trees; with `linear`, the linear model beside them and the agreement."""
    fold = _fold(year)
    train, valid, test = _frames(
        root, horizon, fold.train_years, (fold.valid_year,), fold.test_years
    )
    record: Record = {}
    if linear:
        fitted, (at_valid, at_test) = fit_linear(train, horizon, settings["linear"], [valid, test])
        record["linear"] = {
            **fitted,
            "validation": scores(_y(valid), at_valid),
            "test": scores(_y(test), at_test),
        }
    model, (history,), seconds = fit_rounds(train, [valid], horizon, {}, settings)
    rules = _rules(history)
    record |= {
        "late_train": float(_y(train).mean()),
        "late_validation": float(_y(valid).mean()),
        "late_test": float(_y(test).mean()),
        "seconds_trees": round(seconds, 2),
        "max_cat_threshold": _config_value(
            json.loads(model.get_booster().save_config()), "max_cat_threshold"
        ),
        "rules": {
            name: {
                "trees": trees,
                "validation": scores(_y(valid), _after(model, valid, horizon, trees)),
                "test": scores(_y(test), _after(model, test, horizon, trees)),
            }
            for name, trees in rules.items()
        },
        "grid": [
            {
                "trees": trees,
                "validation_auc": history["auc"][trees - 1],
                "validation_log_loss": history["logloss"][trees - 1],
                "test": scores(_y(test), _after(model, test, horizon, trees)),
            }
            for trees in GRID
            if trees <= settings["rounds"]
        ],
    }
    if linear:
        trees = _after(model, test, horizon, rules["log_loss_patience_40"])
        record["agreement"] = compare(
            _y(test),
            at_test,
            trees,
            test["ym"].to_numpy() % 100,
            (test["prev_leg"] == 1).to_numpy(),
        )
    return record


def seeds(root: Path, year: int, horizon: str, settings: Record) -> Record:
    """The stored settings under five seeds."""
    fold = _fold(year)
    train, valid, test = _frames(
        root, horizon, fold.train_years, (fold.valid_year,), fold.test_years
    )
    fits = []
    for seed in settings["seeds"]:
        fitted = tx.train(
            train,
            valid,
            horizon=horizon,
            params=tx.settings_before_adr_0035({"random_state": seed}),
            n_jobs=settings["threads"],
        )
        fits.append(
            {
                "seed": seed,
                "trees": _trees(fitted),
                "seconds": round(fitted.seconds, 2),
                "test": scores(_y(test), fitted.predict(test)),
            }
        )
    return {"fits": fits}


def hold_out(
    root: Path, year: int, horizon: str, settings: Record, *, months: bool = False
) -> Record:
    """Readings D and I: three models fitted once, scored inside the training years and after them.

    Days are held out whole, so that no flight of a scored day is in training. Rows are held out
    too, to show how much sharing a day flatters. A third set of days chooses the number of
    trees, the best of all rounds, so that the trees stop on years like those they learned from.

    With `months`, reading I, the whole months of the calendar take the place of the days. The
    lagged shares of a route or an airline have one value in a month, so a model can know a month
    by them. Days held out share their month with the training rows, and months held out do not.
    """
    import numpy as np
    import pandas as pd

    fold = _fold(year)
    whole, test = _frames(root, horizon, fold.train_years, fold.test_years)
    rng = np.random.default_rng(0)
    if months:
        unit = "months"
        code, blocks = pd.factorize(whole["ym"], sort=True)
        # A place in a random order, so that the number of months held out is exact.
        draw = (rng.permutation(len(blocks)) / len(blocks))[code]
        score, stop_on = HOLD_MONTHS, STOP_MONTHS
    else:
        unit = "days"
        code, blocks = pd.factorize(whole["flight_date"], sort=True)
        draw = rng.random(len(blocks))[code]
        score, stop_on = HOLD_DAYS, STOP_DAYS
    to_score = draw < score
    to_stop = (draw >= score) & (draw < score + stop_on)
    rest = ~to_score & ~to_stop
    row = rest & (rng.random(len(whole)) < HOLD_ROWS)
    kept = rest & ~row
    held, stop, rows, train = (
        whole[mask].reset_index(drop=True) for mask in (to_score, to_stop, row, kept)
    )
    del whole
    places = {f"held_out_{unit}": held, "held_out_rows": rows, "test_year": test}
    record: Record = {
        "n": {
            "train": len(train),
            f"stop_{unit}": len(stop),
            **{name: len(frame) for name, frame in places.items()},
        }
    }

    def read(frame: pd.DataFrame, p: np.ndarray) -> Record:
        """The scores of one place, with the AUC inside its months."""
        return scores(_y(frame), p) | {"within_month": within(_y(frame), p, frame["ym"].to_numpy())}

    fitted, predicted = fit_linear(train, horizon, settings["linear"], list(places.values()))
    record["linear"] = fitted | {
        name: read(frame, p) for (name, frame), p in zip(places.items(), predicted, strict=True)
    }
    for label, params in (("stumps", STUMPS), ("trees", {})):
        model, (history,), seconds = fit_rounds(train, [stop], horizon, params, settings)
        trees = _rules(history)["log_loss_best_of_all"]
        record[label] = {
            "trees": trees,
            "seconds": round(seconds, 2),
            **{name: read(f, _after(model, f, horizon, trees)) for name, f in places.items()},
        }
    return record


def window(root: Path, year: int, horizon: str, settings: Record) -> Record:
    """Both models on the last two training years, and on as many rows drawn from all of them."""
    import numpy as np

    fold = _fold(year)
    whole, valid, test = _frames(
        root, horizon, fold.train_years, (fold.valid_year,), fold.test_years
    )
    recent = np.isin(whole["year"].to_numpy(), fold.train_years[-2:])
    drawn = np.zeros(len(whole), dtype=bool)
    drawn[np.random.default_rng(0).choice(len(whole), int(recent.sum()), replace=False)] = True
    parts = {"last_two_years": recent, "same_size_all_years": drawn}
    frames = {name: whole[mask].reset_index(drop=True) for name, mask in parts.items()}
    del whole
    record: Record = {}
    for name, train in frames.items():
        fitted, (p,) = fit_linear(train, horizon, settings["linear"], [test])
        trees = tx.train(
            train,
            valid,
            horizon=horizon,
            params=tx.settings_before_adr_0035(),
            n_jobs=settings["threads"],
        )
        record[name] = {
            "linear": fitted | {"test": scores(_y(test), p)},
            "trees": {
                "trees": _trees(trees),
                "seconds": round(trees.seconds, 2),
                "test": scores(_y(test), trees.predict(test)),
            },
        }
    return record


def probes(root: Path, year: int, horizon: str, settings: Record) -> Record:
    """One setting changed at a time. Read on the validation year; the test year is described."""
    fold = _fold(year)
    train, valid, test = _frames(
        root, horizon, fold.train_years, (fold.valid_year,), fold.test_years
    )
    record = {}
    for name, changed in PROBES.items():
        fitted = tx.train(
            train,
            valid,
            horizon=horizon,
            params=tx.settings_before_adr_0035(changed),
            n_jobs=settings["threads"],
        )
        record[name] = {
            "changed": changed,
            "trees": _trees(fitted),
            "seconds": round(fitted.seconds, 2),
            "validation": scores(_y(valid), fitted.predict(valid)),
            "test": scores(_y(test), fitted.predict(test)),
        }
    return record


def logged(root: Path, year: int, horizon: str, settings: Record) -> Record:
    """Reading H: the validation score the stopping rule reads, against the model's own predictions.

    The library scores the validation year during the fit on a binned copy of it. The same trees
    are asked here for their predictions on the same flights, round by round, and once more on a
    binned copy made as the library makes it. A flight is `new` when one of its categories has a
    level that no training flight has.
    """
    import numpy as np
    import xgboost as xgb

    count = settings.get("logged_rounds", LOGGED_ROUNDS)
    fold = _fold(year)
    train, valid = _frames(root, horizon, fold.train_years, (fold.valid_year,))
    features = list(tx.HORIZONS[horizon])
    new = np.zeros(len(valid), dtype=bool)
    for name in ds.CATEGORICAL:
        seen = set(train[name].cat.codes.unique())
        new |= ~valid[name].cat.codes.isin(seen).to_numpy()
    model, (history,), seconds = fit_rounds(
        train, [valid], horizon, {}, {**settings, "rounds": count}
    )
    y = _y(valid)
    rounds = [
        model.predict_proba(valid[features], iteration_range=(0, trees))[:, 1].astype("float64")
        for trees in range(1, count + 1)
    ]
    own = [scores(y, p) for p in rounds]
    predicted = {
        "logloss": [entry["log_loss"] for entry in own],
        "auc": [entry["auc"] for entry in own],
    }
    kept = {"logged": _rules(history), "predicted": _rules(predicted)}
    trees = kept["logged"]["log_loss_patience_40"]
    options = {"enable_categorical": True, "max_bin": tx.settings_before_adr_0035()["max_bin"]}
    reference = xgb.QuantileDMatrix(train[features], _y(train), **options)
    binned = model.get_booster().predict(
        xgb.QuantileDMatrix(valid[features], y, ref=reference, **options),
        iteration_range=(0, trees),
    )
    differs = np.abs(binned - rounds[trees - 1]) > 1e-5
    return {
        "seconds": round(seconds, 2),
        "trees_kept": kept,
        "at_the_stored_rule": {
            "trees": trees,
            "log_loss_logged": history["logloss"][trees - 1],
            "log_loss_predicted": predicted["logloss"][trees - 1],
            "log_loss_binned_copy": scores(y, binned.astype("float64"))["log_loss"],
            "auc_logged": history["auc"][trees - 1],
            "auc_predicted": predicted["auc"][trees - 1],
        },
        "largest_gap_log_loss": max(
            abs(a - b) for a, b in zip(history["logloss"], predicted["logloss"], strict=True)
        ),
        "flights": {
            "all": len(valid),
            "new": int(new.sum()),
            "differ": int(differs.sum()),
            "differ_and_new": int((differs & new).sum()),
        },
    }


def _work(kind: str, year: int, horizon: str, root: Path, settings: Record) -> Record:
    """One task by its kind. Runs in a process of its own, which gives the memory back."""
    if kind in ("cell", "curve"):
        return curve(root, year, horizon, settings, linear=kind == "cell")
    if kind == "hold_out_months":
        return hold_out(root, year, horizon, settings, months=True)
    done = {
        "seeds": seeds,
        "hold_out": hold_out,
        "window": window,
        "probes": probes,
        "logged": logged,
    }[kind]
    return done(root, year, horizon, settings)


# ----------------------------------------------------------------------------- run


def _settings() -> Record:
    """What each process is handed, so that all of them hold the same."""
    return {
        "threads": cl.THREADS,
        "linear": cl.LINEAR_PARAMS,
        "rounds": ROUNDS,
        "seeds": list(SEEDS),
    }


def run(
    dataset_dir: Path = ds.DATASET_DIR,
    out_dir: Path = cl.REPORT_DIR,
    tasks: Sequence[tuple[str, int, str]] = TASKS,
) -> Record:
    """Every task not yet kept, each in its own process, then the page."""
    if cl.table_on_disk(dataset_dir) != cl.TABLE_SHA256:
        raise RuntimeError("the table on the disk is not the protocol's")
    path = Path(out_dir) / f"{REPORT_NAME}.json"
    meta = {
        "protocol": cl.PROTOCOL,
        "table_sha256": cl.TABLE_SHA256,
        "settings": _settings(),
        "stumps": STUMPS,
        "probes": PROBES,
        "versions": cl._versions(),
    }
    report: Record = {"meta": meta, "starts": [], "tasks": {}}
    if path.exists():
        report = json.loads(path.read_text(encoding="utf-8"))
        if report["meta"] != json.loads(json.dumps(meta)):
            raise RuntimeError(f"{path} was made under other settings or versions")
    report["starts"].append(
        {
            "started_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "git_commit": staging_mod.git_commit(cl.REPO_ROOT, short=True),
            "load_average": [round(value, 2) for value in os.getloadavg()],
        }
    )
    context = multiprocessing.get_context("spawn")
    for kind, year, horizon in tasks:
        key = f"{kind} {year} {horizon}"
        if key in report["tasks"]:
            continue
        started = time.perf_counter()
        with ProcessPoolExecutor(max_workers=1, mp_context=context) as pool:
            record = pool.submit(
                _work, kind, year, horizon, Path(dataset_dir), _settings()
            ).result()
        record["seconds_total"] = round(time.perf_counter() - started, 2)
        report["tasks"][key] = record
        cl._write(path, report)
        print(f"{key}: {record['seconds_total']:.0f}s", flush=True)
    stored = json.loads(cl.REFERENCE_PATH.read_text(encoding="utf-8"))
    ladder = json.loads((cl.REPORT_DIR / f"{cl.REPORT_NAME}.json").read_text(encoding="utf-8"))
    fitting = _seconds(report["tasks"])
    report["checks"] = checks(report, stored, ladder)
    report["lead_against_seeds"] = lead_against_seeds(report, ladder)
    report["seconds"] = {
        "fits": len(fitting),
        "fitting": round(math.fsum(fitting), 2),
        "total": round(math.fsum(t["seconds_total"] for t in report["tasks"].values()), 2),
    }
    cl._write(path, report)
    path.with_suffix(".md").write_text(render(report), encoding="utf-8")
    return report


# ------------------------------------------------------------------------ the page


def _f(value: float, digits: int = 4) -> str:
    """A number of the page."""
    return f"{value:.{digits}f}"


def _table(head: Sequence[str], rows: Sequence[Sequence[Any]]) -> list[str]:
    """A Markdown table with a blank line on each side."""
    lines = ["", f"| {' | '.join(head)} |", "|---" * len(head) + "|"]
    return [
        *lines,
        *(f"| {' | '.join(str(cell) for cell in row)} |" for row in rows),
        "",
    ]


def _of(report: Record, *kinds: str) -> list[tuple[str, Record]]:
    """The tasks of these kinds, each with its test year and horizon as its name."""
    parts = ((key.split(" ", 1), task) for key, task in report["tasks"].items())
    return [(name, task) for (kind, name), task in parts if kind in kinds]


def checks(report: Record, stored: Record, ladder: Record) -> list[Record]:
    """The refits against what the stored run and the ladder kept, cell by cell."""
    boosted = {
        (fold["test_years"][0], h): m for fold in stored["folds"] for h, m in fold["models"].items()
    }
    linear = {(f["test_year"], f["horizon"]): f for f in ladder["fits"] if f["step"] == "linear"}
    out = []
    for name, task in _of(report, "cell", "curve"):
        year, horizon = name.split()
        old, kept = boosted[int(year), horizon], task["rules"]["log_loss_patience_40"]
        entry: Record = {
            "cell": name,
            "trees_here": kept["trees"],
            "trees_stored": old["best_iteration"] + 1,
            "trees_auc_difference": kept["test"]["auc"] - old["auc"],
        }
        if "linear" in task:
            before = linear[int(year), horizon]["auc"]
            entry["linear_auc_difference"] = task["linear"]["test"]["auc"] - before
        out.append(entry)
    return out


def lead_against_seeds(report: Record, ladder: Record) -> list[Record]:
    """The linear model's lead in AUC over XGBoost's five seeds, beside their spread."""
    linear = {(f["test_year"], f["horizon"]): f for f in ladder["fits"] if f["step"] == "linear"}
    out = []
    for name, task in _of(report, "seeds"):
        year, horizon = name.split()
        line = linear[int(year), horizon]
        entry: Record = {"cell": name}
        for score in ("auc", "brier"):
            values = [fit["test"][score] for fit in task["fits"]]
            entry[score] = {
                "linear": line[score],
                "mean": math.fsum(values) / len(values),
                "min": min(values),
                "max": max(values),
                "spread": max(values) - min(values),
            }
        out.append(entry)
    return out


def _held_out(tasks: Sequence[tuple[str, Record]], block: str) -> list[str]:
    """The table of readings D and I: three models by where they are scored."""
    places = (block, "held_out_rows", "test_year")
    return _table(
        (
            "cell",
            "model",
            "trees",
            *(p.replace("_", " ") for p in places),
            *(f"Brier, {p.replace('_', ' ')}" for p in places),
        ),
        [
            (
                name,
                label,
                t[label].get("trees", "none"),
                *(_f(t[label][p]["auc"]) for p in places),
                *(_f(t[label][p]["brier"]) for p in places),
            )
            for name, t in tasks
            for label in ("linear", "stumps", "trees")
        ],
    )


def render(report: Record) -> str:
    """The page; every number in it comes from `report`."""
    lines = [
        "# Why the linear model scores close to the boosted trees: the readings",
        "",
        "**[Extension]** Diagnostics of the pilot on the flight-level predictor. What each reading",
        f"is for is in `{cl.PROTOCOL}`, under",
        '"Diagnostics after the ladder". This page is written by',
        "`src/airline_delays/prediction/complexity_ladder_diagnostics.py`. D-1 is the day before,",
        "H-1 is inbound delay known. A test year is read to describe and chose nothing.",
        "",
        "## A. The refits against the stored scores",
    ]
    lines += _table(
        (
            "cell",
            "trees here",
            "trees stored",
            "AUC of the trees, here minus stored",
            "AUC of the linear model, here minus the ladder",
        ),
        [
            (
                c["cell"],
                c["trees_here"],
                c["trees_stored"],
                f"{c['trees_auc_difference']:.1e}",
                f"{c['linear_auc_difference']:.1e}"
                if "linear_auc_difference" in c
                else "not fitted",
            )
            for c in report["checks"]
        ],
    )
    lines += [
        "## B. The number of trees",
        "",
        "The late share in training, validation and test, then what each stopping rule keeps. A",
        f"rule reads the validation year only. The best of all is over {ROUNDS} rounds.",
    ]
    lines += _table(
        (
            "cell",
            "late: training",
            "late: validation",
            "late: test",
            "rule",
            "trees",
            "validation AUC",
            "validation log loss",
            "test AUC",
            "test Brier",
        ),
        [
            (
                name,
                _f(task["late_train"], 3),
                _f(task["late_validation"], 3),
                _f(task["late_test"], 3),
                rule.replace("_", " "),
                r["trees"],
                _f(r["validation"]["auc"]),
                _f(r["validation"]["log_loss"]),
                _f(r["test"]["auc"]),
                _f(r["test"]["brier"]),
            )
            for name, task in _of(report, "cell", "curve")
            for rule, r in task["rules"].items()
        ],
    )
    lines += ["Validation AUC, and test AUC in brackets, by number of trees."]
    curves = _of(report, "cell", "curve")
    lines += _table(
        ("trees", *(name for name, _ in curves)),
        [
            (
                row["trees"],
                *(
                    f"{_f(t['grid'][i]['validation_auc'])} ({_f(t['grid'][i]['test']['auc'])})"
                    for _, t in curves
                ),
            )
            for i, row in enumerate(curves[0][1]["grid"])
        ],
    )
    cells = _of(report, "cell")
    lines += [
        "The linear model on the same two years, beside the trees kept by the stored rule.",
    ]
    lines += _table(
        (
            "cell",
            "linear, validation AUC",
            "trees, validation AUC",
            "linear, test AUC",
            "trees, test AUC",
        ),
        [
            (
                name,
                _f(t["linear"]["validation"]["auc"]),
                _f(t["rules"]["log_loss_patience_40"]["validation"]["auc"]),
                _f(t["linear"]["test"]["auc"]),
                _f(t["rules"]["log_loss_patience_40"]["test"]["auc"]),
            )
            for name, t in cells
        ],
    )
    lines += ["## C. Do the two order the flights alike", ""]
    lines += [
        "The trees are those of the stored rule. The widest gap is in the rank of the flight."
    ]
    groups = (
        "all",
        "with_inbound_leg",
        "without_inbound_leg",
        "tenth_with_the_widest_gap",
        "the_other_nine_tenths",
    )
    lines += _table(
        (
            "cell",
            "flights",
            "n",
            "late share",
            "rank correlation",
            "AUC linear",
            "AUC trees",
        ),
        [
            (
                name,
                group.replace("_", " "),
                f"{g['n']:,}",
                _f(g["late"], 3),
                _f(g["rank_correlation"], 3),
                _f(g["auc_linear"]),
                _f(g["auc_trees"]),
            )
            for name, t in cells
            for group in groups
            for g in (t["agreement"][group],)
        ],
    )
    lines += _table(
        (
            "cell",
            "top tenth shared",
            "late in it: linear",
            "late in it: trees",
            "inside months: linear",
            "inside months: trees",
            "AUC of the mean of the two",
            "Brier at the observed level: linear",
            "Brier at the observed level: trees",
        ),
        [
            (
                name,
                _f(a["top_tenth"]["shared"], 3),
                _f(a["top_tenth"]["late_linear"], 3),
                _f(a["top_tenth"]["late_trees"], 3),
                _f(a["within_month"]["linear"]),
                _f(a["within_month"]["trees"]),
                _f(a["mean_of_the_two"]["auc"]),
                _f(a["at_the_observed_level"]["brier_linear"]),
                _f(a["at_the_observed_level"]["brier_trees"]),
            )
            for name, t in cells
            for a in (t["agreement"],)
        ],
    )
    lines += ["Late share of each month of the test year, observed and as each model expects it."]
    lines += _table(
        ("month", *(f"{name}: observed, linear, trees" for name, _ in cells)),
        [
            (
                m + 1,
                *(
                    ", ".join(
                        _f(t["agreement"]["by_month"][m][k], 3) for k in ("late", "linear", "trees")
                    )
                    for _, t in cells
                ),
            )
            for m in range(min(len(t["agreement"]["by_month"]) for _, t in cells))
        ],
    )
    lines += [
        "## D. When time does not move",
        "",
        "AUC of three models fitted once each, on the same rows.",
    ]
    lines += _held_out(_of(report, "hold_out"), "held_out_days")
    lines += ["## E. The training window"]
    lines += _table(
        ("cell", "rows", "n", "linear AUC", "trees AUC", "trees minus linear"),
        [
            (
                name,
                part.replace("_", " "),
                f"{t[part]['linear']['n_train']:,}",
                _f(lin := t[part]["linear"]["test"]["auc"]),
                _f(tre := t[part]["trees"]["test"]["auc"]),
                _f(tre - lin),
            )
            for name, t in _of(report, "window")
            for part in ("last_two_years", "same_size_all_years")
        ]
        + [
            (
                name,
                "all, from A",
                f"{t['linear']['n_train']:,}",
                _f(lin := t["linear"]["test"]["auc"]),
                _f(tre := t["rules"]["log_loss_patience_40"]["test"]["auc"]),
                _f(tre - lin),
            )
            for name, t in cells
            if name in dict(_of(report, "window"))
        ],
    )
    lines += ["## F. The linear model against five seeds of XGBoost"]
    lines += _table(
        ("cell", "score", "linear", "XGBoost, mean", "smallest", "largest", "spread"),
        [
            (
                e["cell"],
                label,
                *(_f(e[s][k]) for k in ("linear", "mean", "min", "max", "spread")),
            )
            for e in report["lead_against_seeds"]
            for s, label in (("auc", "AUC"), ("brier", "Brier"))
        ],
    )
    lines += [
        "## G. One setting at a time",
        "",
        "The first row of each cell is the stored setting.",
    ]
    whole = dict(cells)
    rows = []
    for name, t in _of(report, "probes"):
        base = whole[name]["rules"]["log_loss_patience_40"]
        named = {"stored": {**base, "seconds": whole[name]["seconds_trees"]}}
        for label, r in {
            **named,
            **{k: v for k, v in t.items() if k in PROBES},
        }.items():
            rows.append(
                (
                    name,
                    label,
                    r["trees"],
                    _f(r["validation"]["auc"]),
                    _f(r["validation"]["log_loss"]),
                    _f(r["test"]["auc"]),
                    _f(r["test"]["brier"]),
                    f"{ROUNDS} rounds" if label == "stored" else _f(r["seconds"], 1),
                )
            )
    lines += _table(
        (
            "cell",
            "setting",
            "trees",
            "validation AUC",
            "validation log loss",
            "test AUC",
            "test Brier",
            "seconds",
        ),
        rows,
    )
    lines += [
        "## H. The validation score the stopping rule reads",
        "",
        "The library logs a validation score at each round, and the rule reads it. The same trees",
        "are then asked for their predictions on the same flights. A flight is new when one of its",
        "categories has a level that no training flight has.",
    ]
    record = _of(report, "logged")
    lines += _table(
        (
            "cell",
            "trees kept, logged",
            "trees kept, predictions",
            "log loss there: logged",
            "predictions",
            "binned copy",
            "AUC there: logged",
            "predictions",
            "flights",
            "new",
            "predicted apart",
            "apart and new",
        ),
        [
            (
                name,
                t["trees_kept"]["logged"]["log_loss_patience_40"],
                t["trees_kept"]["predicted"]["log_loss_patience_40"],
                *(_f(at[f"log_loss_{k}"]) for k in ("logged", "predicted", "binned_copy")),
                *(_f(at[f"auc_{k}"]) for k in ("logged", "predicted")),
                *(f"{t['flights'][k]:,}" for k in ("all", "new", "differ", "differ_and_new")),
            )
            for name, t in record
            for at in (t["at_the_stored_rule"],)
        ],
    )
    lines += [
        "## I. Whole months held out",
        "",
        "As D, with whole months held out in place of days. The second table is the AUC inside",
        "months, which leaves out the order between them.",
    ]
    held = _of(report, "hold_out_months")
    lines += _held_out(held, "held_out_months")
    lines += _table(
        ("cell", "model", "inside months, held out months", "inside months, test year"),
        [
            (
                name,
                label,
                _f(t[label]["held_out_months"]["within_month"]),
                _f(t[label]["test_year"]["within_month"]),
            )
            for name, t in held
            for label in ("linear", "stumps", "trees")
        ],
    )
    seconds = report["seconds"]
    lines += [
        "## Conditions",
        "",
        f"- Table `{report['meta']['table_sha256']}`.",
        (
            f"- {seconds['fits']} fits, {seconds['fitting'] / 60:.1f} minutes of fitting and "
            f"{seconds['total'] / 60:.1f} minutes with reading and scoring."
        ),
        (
            "- `max_cat_threshold`, not set by the predictor, is "
            f"{cells[0][1]['max_cat_threshold']} in the fitted model."
        ),
        f"- {', '.join(f'{k} {v}' for k, v in report['meta']['versions'].items())}.",
    ]
    lines += [
        f"- Started {s['started_at']} at commit `{s['git_commit']}`, load average {s['load_average'][0]:g}."
        for s in report["starts"]
    ]
    return "\n".join(lines).replace("\n\n\n", "\n\n") + "\n"


def _seconds(document: Any) -> list[float]:
    """The time of every fit, wherever the report keeps it."""
    if isinstance(document, dict):
        own = [float(v) for k, v in document.items() if k in ("seconds", "seconds_trees")]
        return own + [value for item in document.values() for value in _seconds(item)]
    if isinstance(document, list):
        return [value for item in document for value in _seconds(item)]
    return []


if __name__ == "__main__":  # pragma: no cover - entry point
    run()
