"""A search over the settings of the predictor's XGBoost, chosen on early years only.

**[Extension]** on the flight-level predictor, and a pilot. It estimates nothing of the article
and changes no setting of `prediction.train`. ADR-0035 adopted what it chose, later. "Stored" here
means the settings and the run before that decision: `train.settings_before_adr_0035` and the copy
`rolling_before_adr_0035.json`.

**What it follows.** The protocol is `docs/notes/xgboost-tuning-2026-12-24.md`, committed before
this module and before any fit. "Section" in the comments below is a heading of that note.

**What it does**, in three stages:

1. `search` fits 50 settings for each horizon inside 2002 to 2005, fits the best five and the
   stored setting again under five seeds, and writes the choice.
2. `final` fits the stored and the chosen setting on the eight test years, five seeds each. It
   refuses to start unless the file of the choice is committed and is what the trials give.
3. `report` reads the kept fits and writes the readings. `final` ends with it.

**What it reads.** The modelling table under `data/derived/ml/`, whose digest is checked before
any fit, and `rolling_before_adr_0035.json`, the stored run of the time, under
`reports/prediction/`.

**What it writes**, under `reports/prediction/`: `xgboost_tuning_trials.jsonl`, one line for each
fit, added as the fit ends, so that a second start makes only the missing ones;
`xgboost_tuning_choice.json`, the frozen choice; and the report, `xgboost_tuning` with the endings
`.json` and `.md`.

**How to run it.** `just xgboost-tuning search`, a commit, then `just xgboost-tuning final`. The
recipe is::

    uv run python -m airline_delays.prediction.xgboost_tuning <stage>
"""

from __future__ import annotations

import argparse
import json
import math
import multiprocessing
import os
import subprocess
import time
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from airline_delays import staging as staging_mod
from airline_delays.prediction import complexity_ladder as cl
from airline_delays.prediction import complexity_ladder_diagnostics as cd
from airline_delays.prediction import dataset as ds
from airline_delays.prediction import split as sp
from airline_delays.prediction import train as tx

if TYPE_CHECKING:  # pragma: no cover - typing only
    import numpy as np
    import pandas as pd

PROTOCOL = "docs/notes/xgboost-tuning-2026-12-24.md"
REPORT_NAME = "xgboost_tuning"

# Section "The search space".
TRIALS = 50
DRAW_SEED = 20261224
ONEHOT: tuple[int, int] = (4, 1000)
"""The two values of `max_cat_to_onehot`: the predictor's, and one-hot splits for every category."""

SPACE: dict[str, tuple[str, float, float]] = {
    "max_depth": ("whole", 3, 10),
    "min_child_weight": ("log", 20, 5000),
    "learning_rate": ("log", 0.03, 0.15),
    "subsample": ("uniform", 0.5, 1),
    "colsample_bytree": ("uniform", 0.3, 1),
    "reg_lambda": ("log", 0.1, 100),
    "gamma": ("uniform", 0, 10),
    "max_cat_to_onehot": ("either", *ONEHOT),
    "max_cat_threshold": ("whole", 16, 256),
}
"""How each setting is drawn, in the order it is drawn, and its two ends."""

# Section "How a fit stops".
MOST_TREES = 3000

# Section "Where the setting is chosen".
STEPS: tuple[sp.Fold, ...] = (
    sp.Fold("search_2004", "rolling", (2002,), 2003, (2004,)),
    sp.Fold("search_2005", "rolling", (2002, 2003), 2004, (2005,)),
)
BEST = 5
SEEDS: tuple[int, ...] = cd.SEEDS
STORED = "trial-00"
"""The name of the stored setting in the search."""

# Section "The final fits".
LONGEST_HOURS = 6.0
"""The estimate above which the final fits do not start.

The protocol says five. It was raised before any final fit: section "Departures" of the note.
"""

HORIZONS = cl.HORIZONS
SETTINGS: tuple[str, str] = ("stored", "chosen")
JUDGED: tuple[str, str] = ("auc", "brier")

PRINTED: tuple[tuple[str, str], ...] = (
    ("auc", "AUC"),
    ("pr_auc", "PR-AUC"),
    ("brier", "Brier"),
    ("log_loss", "log loss"),
)
"""The scores of the protocol as the page prints them. The criterion reads only `JUDGED`."""

Record = dict[str, Any]
"""A piece of a JSON file."""


# ----------------------------------------------------------------------- the draws


def draw_trials() -> dict[str, Record]:
    """The settings of every trial, by name. The first is the stored one and changes nothing.

    Every trial draws all nine values, so one that is not used does not move the others.
    """
    import numpy as np

    rng = np.random.default_rng(DRAW_SEED)
    trials: dict[str, Record] = {STORED: {}}
    for number in range(1, TRIALS):
        params: Record = {"n_estimators": MOST_TREES}
        for name, (kind, low, high) in SPACE.items():
            if kind == "whole":
                params[name] = int(rng.integers(int(low), int(high), endpoint=True))
            elif kind == "either":
                params[name] = int((low, high)[int(rng.integers(2))])
            elif kind == "log":
                value = math.exp(rng.uniform(math.log(low), math.log(high)))
                params[name] = float(f"{value:.4g}")
            else:
                params[name] = float(f"{rng.uniform(low, high):.4g}")
        if params["max_cat_to_onehot"] != ONEHOT[0]:
            del params["max_cat_threshold"]
        trials[f"trial-{number:02d}"] = params
    return trials


# ------------------------------------------------------------------------- one fit


def log_loss(y: np.ndarray, margin: np.ndarray) -> float:
    """The mean log loss of predictions held in log-odds."""
    import numpy as np

    return float(np.mean(np.logaddexp(0.0, margin) - y * margin))


def make_stopper(stop: pd.DataFrame, y: np.ndarray) -> Any:
    """The callback that ends a fit on the log loss of the model's own predictions.

    `stop` holds the features of the stop year and `y` its target. After each round the new tree
    alone is asked for its output on a plain matrix of that year, and the running sum of outputs
    gives the log loss. The callback keeps the loss of each round in `losses`, and the number of
    trees up to the best one in `trees`.
    """
    import numpy as np
    import xgboost as xgb

    class Stopper(xgb.callback.TrainingCallback):
        """Early stopping on a running sum of one-tree predictions."""

        def __init__(self) -> None:
            """Hold the stop year as a plain matrix, with nothing summed yet."""
            super().__init__()
            self.margin = np.zeros(len(stop))
            # A base margin of zero takes the base score out of each output, and with it a
            # rounding error that would add up over the rounds.
            self.matrix = xgb.DMatrix(stop, base_margin=self.margin, enable_categorical=True)
            self.losses: list[float] = []
            self.trees = 0

        def after_iteration(self, model: Any, epoch: int, evals_log: Any) -> bool:
            """Add the new tree, take the loss, and say whether the fit ends here."""
            if epoch == 0:
                self.margin = self.margin + base_margin(model)
            output = model.predict(
                self.matrix, iteration_range=(epoch, epoch + 1), output_margin=True
            )
            self.margin += output.astype("float64")
            self.losses.append(log_loss(y, self.margin))
            if self.losses[-1] < self.losses[self.trees - 1] or epoch == 0:
                self.trees = epoch + 1
            return epoch + 1 - self.trees >= tx.EARLY_STOPPING_ROUNDS

    return Stopper()


def base_margin(booster: Any) -> float:
    """The log-odds every prediction starts from, which the library takes from the training rows."""
    found = json.loads(cd._config_value(json.loads(booster.save_config()), "base_score"))
    value = float(found[0] if isinstance(found, list) else found)
    return math.log(value / (1.0 - value))


def fit_one(
    train: pd.DataFrame,
    stop: pd.DataFrame,
    scored: pd.DataFrame,
    horizon: str,
    params: Record,
    threads: int = cl.THREADS,
) -> Record:
    """Fit one setting, stop it on `stop` and score it on `scored`.

    `params` is what changes in the settings before ADR-0035, the seed included. The record keeps the
    trees kept and grown, the log loss on the stop year as the rule saw it, how far a plain
    prediction is from it at the kept round, the scores and the seconds of the fit.
    """
    import xgboost as xgb

    features = list(tx.HORIZONS[horizon])
    settings = {**tx.settings_before_adr_0035(params), "n_jobs": threads, "verbosity": 0}
    started = time.perf_counter()
    stopper = make_stopper(stop[features], cd._y(stop))
    model = xgb.XGBClassifier(**settings, callbacks=[stopper])
    model.fit(train[features], train[cl.TARGET].to_numpy("float32"), verbose=False)
    seconds = time.perf_counter() - started
    seen = stopper.losses[stopper.trees - 1]
    plain = cd.scores(cd._y(stop), cd._after(model, stop, horizon, stopper.trees))
    return {
        "n_train": len(train),
        "n_stop": len(stop),
        "trees": stopper.trees,
        "trees_grown": len(stopper.losses),
        "stop_log_loss": seen,
        "stop_log_loss_gap": plain["log_loss"] - seen,
        "scores": cd.scores(cd._y(scored), cd._after(model, scored, horizon, stopper.trees)),
        "seconds": round(seconds, 2),
    }


# ------------------------------------------------------------------------- the fits


@dataclass(frozen=True)
class Task:
    """One fit to make: its stage, horizon, fold, setting and seed."""

    stage: str
    horizon: str
    fold: sp.Fold
    setting: str
    seed: int
    params: tuple[tuple[str, Any], ...]

    @property
    def key(self) -> str:
        """The name of the fit in the file of fits."""
        year = self.fold.test_years[0]
        return f"{self.stage} {self.horizon} {year} {self.setting} seed-{self.seed}"


def _batch(
    tasks: Sequence[Task],
    root: Path,
    path: Path,
    start: Record,
    threads: int,
    fit: Callable[..., Record] = fit_one,
) -> None:
    """Read one fold once and make its fits, one line added to the file after each.

    `fit` is the function that makes one, called as `fit_one` is. Runs in a process of its own,
    which gives the memory back.
    """
    fold, horizon = tasks[0].fold, tasks[0].horizon
    train, stop, scored = cd._frames(
        root, horizon, fold.train_years, (fold.valid_year,), fold.test_years
    )
    for task in tasks:
        began = time.perf_counter()
        params = dict(task.params)
        record = fit(train, stop, scored, horizon, {**params, "random_state": task.seed}, threads)
        line = {
            "key": task.key,
            "stage": task.stage,
            "horizon": horizon,
            "year": fold.test_years[0],
            "setting": task.setting,
            "seed": task.seed,
            "params": params,
            **record,
            "seconds_total": round(time.perf_counter() - began, 2),
            "finished_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "start": start,
        }
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(line, ensure_ascii=False) + "\n")
        print(
            f"{task.key}: {record['trees']} trees, log loss {record['scores']['log_loss']:.5f}, "
            f"{line['seconds_total']:.0f}s",
            flush=True,
        )


def read_fits(path: Path) -> list[Record]:
    """The kept fits. Stops if one was made on another table or with other library versions."""
    if not path.exists():
        return []
    fits = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    here = {"table_sha256": cl.TABLE_SHA256, "versions": cl._versions()}
    for fit in fits:
        if {name: fit["start"][name] for name in here} != here:
            raise RuntimeError(f"{fit['key']} was made on another table or other versions")
    if len({fit["key"] for fit in fits}) != len(fits):
        raise RuntimeError(f"{path} holds a fit twice")
    return fits


def make(
    tasks: Sequence[Task],
    root: Path,
    path: Path,
    start: Record,
    fit: Callable[..., Record] = fit_one,
) -> list[Record]:
    """Make the tasks the file does not hold, one fold and horizon at a time, and read it back."""
    done = {fit["key"] for fit in read_fits(path)}
    groups: dict[tuple[str, str], list[Task]] = {}
    for task in tasks:
        if task.key not in done:
            groups.setdefault((task.fold.name, task.horizon), []).append(task)
    context = multiprocessing.get_context("spawn")
    for group in groups.values():
        with ProcessPoolExecutor(max_workers=1, mp_context=context) as pool:
            pool.submit(_batch, group, root, path, start, cl.THREADS, fit).result()
    return read_fits(path)


def new_start(root: Path) -> Record:
    """What a start of this module leaves on its fits. Stops if the table is not the protocol's."""
    if cl.table_on_disk(root) != cl.TABLE_SHA256:
        raise RuntimeError("the table on the disk is not the protocol's")
    return {
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "git_commit": staging_mod.git_commit(cl.REPO_ROOT, short=True),
        "load_average": round(os.getloadavg()[0], 2),
        "table_sha256": cl.TABLE_SHA256,
        "versions": cl._versions(),
    }


# ----------------------------------------------------------- the search and the choice


def search_tasks(
    trials: dict[str, Record], names: Mapping[str, Sequence[str]], seeds: Sequence[int]
) -> list[Task]:
    """The fits of the search for the named trials of each horizon, under each seed."""
    return [
        Task("search", horizon, fold, name, seed, tuple(trials[name].items()))
        for horizon in HORIZONS
        for fold in STEPS
        for name in names[horizon]
        for seed in seeds
    ]


def _mean(values: Sequence[float]) -> float:
    """The mean, summed without loss."""
    return math.fsum(values) / len(values)


def rank(fits: Sequence[Record], horizon: str) -> list[Record]:
    """The first pass: every trial by its mean log loss over the two scored years, seed 0."""
    rows: dict[str, Record] = {}
    for fit in fits:
        if (fit["stage"], fit["horizon"], fit["seed"]) == ("search", horizon, 0):
            row = rows.setdefault(fit["setting"], {"log_loss": {}, "auc": {}, "trees": {}})
            row["log_loss"][str(fit["year"])] = fit["scores"]["log_loss"]
            row["auc"][str(fit["year"])] = fit["scores"]["auc"]
            row["trees"][str(fit["year"])] = fit["trees"]
    ordered = sorted((_mean(list(row["log_loss"].values())), name) for name, row in rows.items())
    return [
        {"rank": place, "setting": name, "mean_log_loss": mean, **rows[name]}
        for place, (mean, name) in enumerate(ordered, start=1)
    ]


def finalists(ranking: Sequence[Record]) -> list[str]:
    """The best trials of the first pass, and the stored setting if it is not one of them."""
    names = [row["setting"] for row in ranking[:BEST]]
    return names if STORED in names else [*names, STORED]


def second_pass(fits: Sequence[Record], horizon: str, names: Sequence[str]) -> list[Record]:
    """The finalists by their mean log loss over the seeds and the two scored years."""
    rows = []
    for name in names:
        own = [
            f for f in fits if (f["stage"], f["horizon"], f["setting"]) == ("search", horizon, name)
        ]
        by_seed = {
            str(seed): _mean([f["scores"]["log_loss"] for f in own if f["seed"] == seed])
            for seed in SEEDS
        }
        rows.append(
            {
                "setting": name,
                "mean_log_loss": _mean(list(by_seed.values())),
                "by_seed": by_seed,
                "mean_auc": _mean([f["scores"]["auc"] for f in own]),
                "trees": sorted(f["trees"] for f in own),
                "fits": len(own),
            }
        )
    return sorted(rows, key=lambda row: (row["mean_log_loss"], row["setting"]))


def estimate(fits: Sequence[Record], horizon: str, chosen: str, stored: Record) -> float:
    """The hours the final fits of one horizon should take, from the search and the stored run.

    The chosen setting is given, in each test year, the trees of the stored run times the ratio of
    the two settings' trees in the search, and its own seconds for each tree and row there.
    """

    def of(name: str, field: str) -> float:
        """The sum of a field over the seeds of one setting on the second step."""
        year = STEPS[-1].test_years[0]
        return math.fsum(
            fit[field]
            for fit in fits
            if (fit["stage"], fit["horizon"], fit["setting"], fit["year"])
            == ("search", horizon, name, year)
        )

    ratio = of(chosen, "trees") / of(STORED, "trees")
    rows = next(f["n_train"] for f in reversed(fits) if f["year"] == STEPS[-1].test_years[0])
    pace = of(chosen, "seconds") / of(chosen, "trees_grown") / rows
    seconds = 0.0
    for fold in stored["folds"]:
        old = fold["models"][horizon]
        trees = min(ratio * (old["best_iteration"] + 1), MOST_TREES) + tx.EARLY_STOPPING_ROUNDS
        seconds += old["seconds"] + pace * trees * fold["n_train"]
    return len(SEEDS) * seconds / 3600


def choose(fits: Sequence[Record], stored: Record) -> Record:
    """The document of the choice: the trials, the ranking, the second pass and what is kept."""
    trials = draw_trials()
    document: Record = {
        "protocol": PROTOCOL,
        "target": cl.TARGET,
        "table_sha256": cl.TABLE_SHA256,
        "versions": cl._versions(),
        "stored_settings": tx.settings_before_adr_0035(),
        "space": SPACE,
        "draw_seed": DRAW_SEED,
        "steps": [
            {"train": fold.train_years, "stop": fold.valid_year, "score": fold.test_years[0]}
            for fold in STEPS
        ],
        "seeds": SEEDS,
        "trials": trials,
        "horizons": {},
    }
    for horizon in HORIZONS:
        ranking = rank(fits, horizon)
        again = second_pass(fits, horizon, finalists(ranking))
        first = [len(row["log_loss"]) for row in ranking]
        second = [row["fits"] for row in again]
        if first != [len(STEPS)] * TRIALS or set(second) != {len(SEEDS) * len(STEPS)}:
            raise RuntimeError(f"the search of {horizon} is not finished")
        kept = again[0]["setting"]
        document["horizons"][horizon] = {
            "chosen": kept,
            "changes": trials[kept],
            "second_pass": again,
            "ranking": ranking,
            "estimated_hours_of_final_fits": estimate(fits, horizon, kept, stored),
        }
    return json.loads(json.dumps(document))


def run_search(root: Path, out_dir: Path) -> Record:
    """Both passes of the search, then the file of the choice."""
    path = out_dir / f"{REPORT_NAME}_trials.jsonl"
    start, trials = new_start(root), draw_trials()
    fits = make(
        search_tasks(trials, {horizon: list(trials) for horizon in HORIZONS}, (0,)),
        root,
        path,
        start,
    )
    names = {horizon: finalists(rank(fits, horizon)) for horizon in HORIZONS}
    fits = make(search_tasks(trials, names, SEEDS), root, path, start)
    choice = choose(fits, _stored())
    cl._write(out_dir / f"{REPORT_NAME}_choice.json", choice)
    for horizon, entry in choice["horizons"].items():
        print(
            f"{horizon}: {entry['chosen']} {entry['changes']}, final fits estimated at "
            f"{entry['estimated_hours_of_final_fits']:.2f} h",
            flush=True,
        )
    return choice


# -------------------------------------------------------------------- the final fits


def _stored() -> Record:
    """The stored run of the time of the search, which ADR-0035 replaced."""
    return json.loads(cl.REFERENCE_PATH.read_text(encoding="utf-8"))


def frozen(path: Path, expected: Record) -> str:
    """The commit that froze the choice. Stops if the file is not committed or not `expected`."""

    def git(*args: str) -> str:
        """The output of a git command on the file."""
        command = ["git", "-C", str(path.parent), *args, "--", path.name]
        return subprocess.run(command, capture_output=True, text=True, check=True).stdout.strip()

    if not path.exists() or json.loads(path.read_text(encoding="utf-8")) != expected:
        raise RuntimeError(f"{path} is not what the trials give")
    commit = git("log", "-1", "--format=%h")
    if not commit or git("status", "--porcelain"):
        raise RuntimeError(f"{path} is not committed")
    return commit


def final_tasks(choice: Record) -> list[Task]:
    """The 160 fits on the test years."""
    return [
        Task("final", horizon, fold, setting, seed, tuple(params.items()))
        for fold in sp.rolling_origin()
        for horizon in HORIZONS
        for setting, params in (
            ("stored", {}),
            ("chosen", choice["horizons"][horizon]["changes"]),
        )
        for seed in SEEDS
    ]


def run_final(root: Path, out_dir: Path) -> Record:
    """Check the freeze and the estimate, make the final fits and write the report."""
    path = out_dir / f"{REPORT_NAME}_trials.jsonl"
    choice = choose(read_fits(path), _stored())
    commit = frozen(out_dir / f"{REPORT_NAME}_choice.json", choice)
    hours = math.fsum(h["estimated_hours_of_final_fits"] for h in choice["horizons"].values())
    if hours > LONGEST_HOURS:
        raise RuntimeError(f"the final fits are estimated at {hours:.1f} hours")
    print(f"choice frozen at {commit}, final fits estimated at {hours:.2f} h", flush=True)
    make(final_tasks(choice), root, path, new_start(root))
    return run_report(out_dir)


# ----------------------------------------------------------------------- the report


def verdict(difference: float, spread: float) -> str:
    """A gain or a loss where the difference is wider than the spread, else `within`."""
    if difference > spread:
        return "gain"
    return "loss" if difference < -spread else "within"


def compare(fits: Sequence[Record], horizon: str, year: int) -> Record:
    """One cell: each setting's mean over seeds, the spread, and the verdict in each score."""
    own = {
        setting: [
            f
            for f in fits
            if (f["stage"], f["horizon"], f["year"], f["setting"])
            == ("final", horizon, year, setting)
        ]
        for setting in SETTINGS
    }
    if any(len(group) != len(SEEDS) for group in own.values()):
        raise RuntimeError(f"the final fits of {horizon} {year} are not finished")
    cell: Record = {
        "horizon": horizon,
        "test_year": year,
        "trees": {s: sorted(f["trees"] for f in group) for s, group in own.items()},
        "seconds": {s: round(math.fsum(f["seconds"] for f in g), 2) for s, g in own.items()},
        "scores": {},
    }
    for score in (*cl.SCORES, "log_loss"):
        values = {s: [f["scores"][score] for f in group] for s, group in own.items()}
        means = {s: _mean(group) for s, group in values.items()}
        change = means["chosen"] - means["stored"]
        difference = -change if score in ("brier", "log_loss") else change
        spreads = {s: max(group) - min(group) for s, group in values.items()}
        cell["scores"][score] = {
            **means,
            "better_by": difference,
            "spread_stored": spreads["stored"],
            "spread_chosen": spreads["chosen"],
            "verdict": verdict(difference, spreads["stored"]),
        }
    return cell


def summarise(cells: Sequence[Record]) -> Record:
    """The counts of one horizon and whether the criterion of the protocol is met."""
    summary: Record = {"years": len(cells)}
    for score in (*cl.SCORES, "log_loss"):
        entries = [cell["scores"][score] for cell in cells]
        differences = [entry["better_by"] for entry in entries]
        summary[score] = {
            **{v: sum(e["verdict"] == v for e in entries) for v in ("gain", "within", "loss")},
            "above_zero": sum(value > 0 for value in differences),
            "smallest": min(differences),
            "mean": _mean(differences),
            "largest": max(differences),
        }
    summary["criterion_met"] = (
        2 * summary["auc"]["gain"] > len(cells) and summary["brier"]["loss"] == 0
    )
    return summary


def gate(fits: Sequence[Record], stored: Record) -> list[Record]:
    """Gate 0: seed 0 of the stored setting here against the stored run, cell by cell."""
    before = {
        (fold["test_years"][0], h): m for fold in stored["folds"] for h, m in fold["models"].items()
    }
    return [
        {
            "horizon": f["horizon"],
            "test_year": f["year"],
            "trees_stored": before[f["year"], f["horizon"]]["best_iteration"] + 1,
            "trees_here": f["trees"],
            **{
                f"{score}_difference": f["scores"][score] - before[f["year"], f["horizon"]][score]
                for score in JUDGED
            },
        }
        for f in sorted(fits, key=lambda f: (f["horizon"], f["year"]))
        if (f["stage"], f["setting"], f["seed"]) == ("final", "stored", 0)
    ]


def clock(fits: Sequence[Record], names: Sequence[str] = ("search", "final")) -> Record:
    """The time of each stage: the fits, the fits with scoring, and the clock from start to end."""
    stages: Record = {}
    for stage in names:
        own = [fit for fit in fits if fit["stage"] == stage]
        ends: dict[str, str] = {}
        for fit in own:
            began = fit["start"]["started_at"]
            ends[began] = max(ends.get(began, ""), fit["finished_at"])
        stages[stage] = {
            "fits": len(own),
            "minutes_fitting": math.fsum(f["seconds"] for f in own) / 60,
            "minutes_with_scoring": math.fsum(f["seconds_total"] for f in own) / 60,
            "minutes_on_the_clock": math.fsum(_seconds_between(*pair) for pair in ends.items())
            / 60,
        }
    return stages


def _seconds_between(first: str, last: str) -> float:
    """The seconds between two moments written as this module writes them."""
    moments = [time.mktime(time.strptime(text[:19], "%Y-%m-%dT%H:%M:%S")) for text in (first, last)]
    return moments[1] - moments[0]


def by_categories(ranking: Sequence[Record], trials: Mapping[str, Record]) -> list[Record]:
    """The first pass split by how a trial cuts the categories, the stored setting on its own.

    The two values of `max_cat_to_onehot` were drawn at random, so the two groups of trials differ
    by chance alone in everything else.
    """
    import statistics

    groups: dict[str, list[Record]] = {"stored": [], **{str(value): [] for value in ONEHOT}}
    for row in ranking:
        name = row["setting"]
        group = "stored" if name == STORED else str(trials[name]["max_cat_to_onehot"])
        groups[group].append(row)
    rows = []
    for group, own in groups.items():
        losses = [row["mean_log_loss"] for row in own]
        rows.append(
            {
                "group": group,
                "trials": len(own),
                "best_rank": min(row["rank"] for row in own),
                "worst_rank": max(row["rank"] for row in own),
                "best_log_loss": min(losses),
                "median_log_loss": statistics.median(losses),
                "worst_log_loss": max(losses),
            }
        )
    return rows


def build_report(fits: Sequence[Record], choice: Record, stored: Record) -> Record:
    """Everything the page says, from the kept fits, the choice and the stored run."""
    years = sorted({fit["year"] for fit in fits if fit["stage"] == "final"})
    cells = [compare(fits, horizon, year) for horizon in HORIZONS for year in years]
    starts = {fit["start"]["started_at"]: fit["start"] for fit in fits}
    return {
        "protocol": PROTOCOL,
        "target": cl.TARGET,
        "table_sha256": cl.TABLE_SHA256,
        "versions": choice["versions"],
        "starts": [starts[moment] for moment in sorted(starts)],
        "seconds": clock(fits),
        "largest_stopping_gap": max(abs(fit["stop_log_loss_gap"]) for fit in fits),
        "chosen": {
            horizon: {name: entry[name] for name in ("chosen", "changes", "second_pass")}
            for horizon, entry in choice["horizons"].items()
        },
        "first_pass_by_categories": {
            horizon: by_categories(entry["ranking"], choice["trials"])
            for horizon, entry in choice["horizons"].items()
        },
        "gate_0": gate(fits, stored),
        "cells": cells,
        "summary": {h: summarise([c for c in cells if c["horizon"] == h]) for h in HORIZONS},
    }


def run_report(out_dir: Path) -> Record:
    """Write the JSON report and its page from what is kept."""
    fits = read_fits(out_dir / f"{REPORT_NAME}_trials.jsonl")
    choice = json.loads((out_dir / f"{REPORT_NAME}_choice.json").read_text(encoding="utf-8"))
    report = build_report(fits, choice, _stored())
    path = out_dir / f"{REPORT_NAME}.json"
    cl._write(path, report)
    path.with_suffix(".md").write_text(render(report, choice), encoding="utf-8")
    return report


# ------------------------------------------------------------------------- the page


def _signed(value: float) -> str:
    """A difference with its sign, at four decimals."""
    return f"{value:+.4f}"


def _settings_table(choice: Record) -> list[str]:
    """The stored value and the chosen one of every searched setting, and the limit of trees."""
    stored = choice["stored_settings"]
    rows = []
    for name in (*SPACE, "n_estimators"):
        row = [f"`{name}`", stored.get(name, "library default")]
        for horizon in HORIZONS:
            changes = choice["horizons"][horizon]["changes"]
            unused = name == "max_cat_threshold" and changes.get("max_cat_to_onehot") == ONEHOT[1]
            row.append("not used" if unused else changes.get(name, row[1]))
        rows.append(row)
    return cd._table(("setting", "stored", *(f"chosen, {h}" for h in HORIZONS)), rows)


def _score_tables(report: Record) -> list[str]:
    """The cells of each score of the protocol."""
    lines: list[str] = []
    for score, name in PRINTED:
        lines += [f"## {name[0].upper()}{name[1:]}, cell by cell"]
        rows = []
        for cell in report["cells"]:
            entry = cell["scores"][score]
            rows.append(
                (
                    cell["horizon"],
                    cell["test_year"],
                    cd._f(entry["stored"]),
                    cd._f(entry["chosen"]),
                    _signed(entry["better_by"]),
                    cd._f(entry["spread_stored"]),
                    cd._f(entry["spread_chosen"]),
                    entry["verdict"],
                )
            )
        head = ("horizon", "test year", "stored", "chosen", "better by")
        lines += cd._table((*head, "spread, stored", "spread, chosen", "reading"), rows)
    return lines


def render(report: Record, choice: Record) -> str:
    """The page; every number in it comes from the report or the choice."""
    lines = [
        "# A search over the settings of XGBoost: the readings",
        "",
        "**[Extension]** A pilot on the flight-level predictor. The protocol is",
        f"`{PROTOCOL}`. This page is written by",
        "`src/airline_delays/prediction/xgboost_tuning.py`. It gives readings and no",
        "interpretation.",
        "",
        "## The counts",
        "",
        "Mean over five seeds of the chosen setting against that of the stored one, in each test",
        "year. A gain or a loss is wider than the spread of the stored setting's five seeds. Positive",
        "is better in every score.",
    ]
    lines += cd._table(
        ("horizon", "score", "gain", "within", "loss", "smallest", "mean", "largest"),
        [
            (
                horizon,
                name,
                *(f"{entry[score][v]} of {entry['years']}" for v in ("gain", "within", "loss")),
                *(_signed(entry[score][v]) for v in ("smallest", "mean", "largest")),
            )
            for horizon, entry in report["summary"].items()
            for score, name in PRINTED
        ],
    )
    lines += [
        "The criterion asks for a gain in AUC in more than half of the years and a loss in Brier in",
        "none. PR-AUC is a score of the protocol and is not part of the criterion.",
    ]
    lines += cd._table(
        ("horizon", "criterion"),
        [
            (horizon, "met" if entry["criterion_met"] else "not met")
            for horizon, entry in report["summary"].items()
        ],
    )
    lines += ["## The chosen settings", "", "Chosen on 2002 to 2005 only."]
    lines += _settings_table(choice)
    lines += [
        "## The second pass of the search",
        "",
        "The best five of the first pass and the stored setting, `trial-00`, under five seeds. The",
        "log loss is the mean over the seeds and the scored years 2004 and 2005. The first is kept.",
    ]
    lines += cd._table(
        ("horizon", "setting", "rank in the first pass", "log loss", "AUC", "trees kept"),
        [
            (
                horizon,
                f"`{row['setting']}`",
                next(r["rank"] for r in entry["ranking"] if r["setting"] == row["setting"]),
                cd._f(row["mean_log_loss"], 5),
                cd._f(row["mean_auc"]),
                f"{row['trees'][0]} to {row['trees'][-1]}",
            )
            for horizon, entry in choice["horizons"].items()
            for row in entry["second_pass"]
        ],
    )
    lines += [
        "## The first pass, by the handling of categories",
        "",
        "Every trial of the first pass under seed 0, split by `max_cat_to_onehot`: 1000 gives one-hot",
        "splits for every category and 4 is the predictor's value. The log loss is the mean over the",
        "scored years 2004 and 2005.",
    ]
    lines += cd._table(
        ("horizon", "group", "trials", "ranks", "best log loss", "median", "worst"),
        [
            (
                horizon,
                "stored setting" if row["group"] == "stored" else row["group"],
                row["trials"],
                f"{row['best_rank']} to {row['worst_rank']}",
                *(cd._f(row[f"{which}_log_loss"], 5) for which in ("best", "median", "worst")),
            )
            for horizon, rows in report["first_pass_by_categories"].items()
            for row in rows
        ],
    )
    lines += _score_tables(report)
    lines += [
        "## Trees kept and seconds",
        "",
        "The smallest and the largest number of trees over the five seeds, and the seconds of the",
        "five fits together.",
    ]
    lines += cd._table(
        (
            "horizon",
            "test year",
            *(f"{what}, {s}" for what in ("trees", "seconds") for s in SETTINGS),
        ),
        [
            (
                cell["horizon"],
                cell["test_year"],
                *(f"{cell['trees'][s][0]} to {cell['trees'][s][-1]}" for s in SETTINGS),
                *(cd._f(cell["seconds"][s], 1) for s in SETTINGS),
            )
            for cell in report["cells"]
        ],
    )
    lines += [
        "## Gate 0",
        "",
        "Seed 0 of the stored setting under this code against the stored run. The difference is",
        "this code minus the stored run.",
    ]
    lines += cd._table(
        ("horizon", "test year", "trees, stored run", "trees, here", "AUC", "Brier"),
        [
            (
                g["horizon"],
                g["test_year"],
                g["trees_stored"],
                g["trees_here"],
                f"{g['auc_difference']:+.6f}",
                f"{g['brier_difference']:+.6f}",
            )
            for g in report["gate_0"]
        ],
    )
    lines += ["## Conditions"]
    lines += cd._table(
        ("stage", "fits", "minutes fitting", "minutes with scoring", "minutes on the clock"),
        [
            (stage, t["fits"], *(cd._f(t[f"minutes_{k}"], 1) for k in _CLOCKS))
            for stage, t in report["seconds"].items()
        ],
    )
    lines += [
        f"- Table `{report['table_sha256']}`.",
        (
            "- The running log loss of the stopping rule and that of a plain prediction at the kept "
            f"round differ by at most {report['largest_stopping_gap']:.1e} over all fits."
        ),
        f"- {', '.join(f'{name} {value}' for name, value in report['versions'].items())}.",
        *(
            f"- Started {start['started_at']} at commit `{start['git_commit']}`, load average "
            f"{start['load_average']:g}."
            for start in report["starts"]
        ),
    ]
    return "\n".join(lines).replace("\n\n\n", "\n\n") + "\n"


_CLOCKS: tuple[str, ...] = ("fitting", "with_scoring", "on_the_clock")
"""The three times of a stage, in the order of the page."""


def main(argv: list[str] | None = None) -> int:
    """The command line: one stage at a time."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("stage", choices=("search", "final", "report"))
    parser.add_argument("--dataset-dir", type=Path, default=ds.DATASET_DIR)
    parser.add_argument("--out", type=Path, default=cl.REPORT_DIR)
    args = parser.parse_args(argv)
    if args.stage == "search":
        run_search(args.dataset_dir, args.out)
    elif args.stage == "final":
        run_final(args.dataset_dir, args.out)
    else:
        run_report(args.out)
    return 0


if __name__ == "__main__":  # pragma: no cover - entry point
    raise SystemExit(main())
