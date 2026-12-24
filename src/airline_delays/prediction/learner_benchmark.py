r"""Other learners under the predictor's rolling origin: a comparison of libraries, closed.

**[Extension]** on the flight-level predictor, and a pilot: it is not part of the article and
reads none of its estimates.

**The question.** Does LightGBM, CatBoost or TabM predict late arrivals better than the
predictor's XGBoost, by more than that XGBoost differs from itself when only its random seed
changes?

**The two protocols.** `docs/notes/learners-first-protocol-2026-12-23.md` holds the first. It
stopped at its gate 0. Its outputs, the files named `learner_benchmark`, stay as they are, and the
code that wrote them is at commit fc89094. `docs/notes/learners-second-protocol-2026-12-23.md`
holds the second, written before this version of the module, and its results. The owner closed the
comparison with part of the grid fitted: XGBoost stays, TabM was never fitted, and no fit is added
to it.

**What it does.** Everything that is not a learner is the predictor's own: the table and its
category dictionaries (`prediction.dataset`), the folds and the row filter (`prediction.split`),
the feature lists and the XGBoost fit (`prediction.train`) and the scores (`prediction.evaluate`).
This module adds the three candidates, the order and the budget of the fits, the two gates and the
report.

**What it reads.** The modelling table under `data/derived/ml/`, whose digest is checked before
any fit, and `rolling_before_adr_0035.json` and `dataset_before_adr_0035.json` under
`reports/prediction/`: the stored run of the time, which ADR-0035 replaced.

**What it writes.** `learner_benchmark_second.jsonl`, one line for each fit as it is scored, and
from it `learner_benchmark_second.json` and `.md`, under `reports/prediction/`.

**The report, in the repository's own environment.** It reads the stored fits and fits
nothing. `just learners-report` is::

    uv run python -m airline_delays.prediction.learner_benchmark report

**The fits, in a separate environment.** The candidates are not dependencies of the repository and
are not in its lock file. They are imported only when a fit asks for them, so the module loads
without them. The versions are those the stored report records. `ENV` is a folder of your own::

    uv venv --python 3.12 ENV
    uv export --frozen --no-emit-project --no-hashes > requirements-pilot.txt
    uv pip install --python ENV/bin/python -r requirements-pilot.txt \
        lightgbm==4.7.0 catboost==1.2.10 tabm==0.0.3 torch==2.16.0
    PYTHONPATH=src ENV/bin/python -m airline_delays.prediction.learner_benchmark gate0 \
        --results OTHER.jsonl
    PYTHONPATH=src ENV/bin/python -m airline_delays.prediction.learner_benchmark grid \
        --results OTHER.jsonl

`--results` names a file of your own, because the stored one is closed. Both stages resume where
they stopped. Both hash the table on the disk first, and fit nothing unless it is the table of the
stored run.
"""

from __future__ import annotations

import argparse
import copy
import importlib
import importlib.metadata
import json
import math
import multiprocessing
import os
import platform
import time
from collections.abc import Callable, Iterable, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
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
PROTOCOL = "docs/notes/learners-second-protocol-2026-12-23.md"
RESULTS_NAME = "learner_benchmark_second.jsonl"
REPORT_NAME = "learner_benchmark_second"

TABLE_SHA256 = "270bb0bb2bff30f81f6011b61b57588b7d2a5d8bb5b7a89336480cf84177f0fb"
"""The digest of the table the protocol is frozen on: the stored run's, at commit 22abdfd."""

TARGET = "late15_arr"
TEST_YEARS: tuple[int, ...] = (2006, 2013)
HORIZONS: tuple[str, ...] = ("D-1", "H-1")
SEEDS: tuple[int, ...] = (0, 1, 2, 3, 4)
REFERENCE = "xgboost"
CANDIDATES: tuple[str, ...] = ("lightgbm", "catboost", "tabm")
LEARNERS: tuple[str, ...] = (REFERENCE, *CANDIDATES)
LABEL: dict[str, str] = {
    "xgboost": "XGBoost",
    "lightgbm": "LightGBM",
    "catboost": "CatBoost",
    "tabm": "TabM",
}

THREADS = 8
"""Threads of every learner.

The stored run does not record its thread count. Eight is the default of
`prediction.train.train` and of the `--jobs` option of the run that wrote it.
"""

GATE0_VALUES: tuple[str, ...] = ("auc", "brier", "best_iteration")
"""What gate 0 compares with the stored run, by exact equality. The last counts from zero."""

TABM_FIT_CAP_SECONDS = 75 * 60.0
TABM_TOTAL_CAP_SECONDS = 4 * 60 * 60.0

TABM_TRAINING: dict[str, Any] = {"batch_size": 4096, "max_epochs": 30, "patience": 3}
"""The protocol's own values for TabM, with the time cap above."""

TABM_OPTIMISER: dict[str, float] = {"lr": 0.002, "weight_decay": 0.0003}
"""AdamW as the README of tabm 0.0.3 gives it under "Default optimizer"."""

TABM_MODEL: dict[str, Any] = {}
"""Overrides of `TabM.make`: none. Only the tests put a smaller network here."""

TABM_DOCUMENTATION: dict[str, Any] = {
    "read_from": [
        (
            "https://github.com/yandex-research/tabm/blob/v0.0.3/README.md"
            " (sections Training, Inference, Default model, Default optimizer)"
        ),
        "https://github.com/yandex-research/tabm/blob/v0.0.3/example.ipynb",
        "the source of TabM.make in the installed package",
    ],
    "read_on": "2026-12-23",
    "version_read": "0.0.3",
    "default_model": {
        "constructor": "TabM.make(n_num_features, cat_cardinalities, d_out=1)",
        "arch_type": "tabm",
        "k": 32,
        "n_blocks": 3,
        "d_block": 512,
        "dropout": 0.1,
        "activation": "ReLU",
        "start_scaling_init": "random-signs",
        "num_embeddings": None,
        "categorical_features": "one-hot, inside the model",
    },
    "default_optimiser": {"class": "torch.optim.AdamW", **TABM_OPTIMISER},
    "training": "mean of the k losses, never the loss of the mean; the k members share batches",
    "inference": "mean of the k predicted probabilities",
}

READINGS: tuple[str, ...] = (
    (
        "TabM, architecture. The README's section on the default model builds it without "
        "embeddings of the numeric features, and that is the model fitted. The same README says "
        "that embeddings usually do better."
    ),
    (
        "TabM, gradient clipping. The example notebook names a clipping norm of 1.0, but calls it "
        "before the backward pass, where there is no gradient to clip, and the README's default "
        "optimiser does not mention it. No clipping is applied."
    ),
    (
        "TabM, missing values. The library takes none. A missing "
        "numeric value becomes the mean of the training years, zero after standardising, with no "
        "indicator column, so the feature list stays that of the reference. A missing category is a "
        "level of its own."
    ),
    (
        "TabM, numeric features. Every feature that the predictor does not declare categorical is "
        "standardised, the 0/1 flags included."
    ),
    (
        "TabM, budget. A fit that starts before the four hours are used may run to its own cap of "
        "75 minutes, so the total can pass four hours by at most one fit. The hours count reading, "
        "preparing, training and scoring. The cap of one fit counts training and the validation "
        "passes that choose the epoch. A capped fit that was scored counts as a completed seed."
    ),
    (
        "TabM, cap inside an epoch. The epoch under way is dropped, and the fit is scored at the "
        "best epoch that finished. A fit that reaches the cap before its first epoch ends has "
        "no epoch to score and does not count as completed."
    ),
    (
        "CatBoost, column sampling. The library samples columns at each level of a tree and has "
        "no control per tree; `rsm` is set to 0.8 as the nearest control."
    ),
    (
        "CatBoost, minimum child weight. The library has no control on the sum of the Hessian, and "
        "its minimum row count does not apply to symmetric trees. It stays at the default."
    ),
    "CatBoost, bins. `border_count` counts borders, and 128 bins have 127 borders.",
    (
        "Categorical handling. The protocol gives categories to each library's own handling, so the "
        "reference's one-hot threshold is not copied. LightGBM's default has the same value, 4; "
        "CatBoost's is 2."
    ),
    (
        "Threads. The stored run does not record its thread count. Eight is the default of the code "
        "that wrote it."
    ),
    (
        "Seconds. The time of a fit covers the learner's own data preparation (binning, target "
        "statistics, standardising) and training, as the predictor's own timer does. It excludes "
        "reading the table and scoring the test year. Each fit runs in a process of its own."
    ),
)
"""How the settings were read where a library leaves room. Part of the protocol."""


class Refused(RuntimeError):
    """A condition of the protocol does not hold, so nothing is fitted."""


# ------------------------------------------------------------------- the settings


@dataclass(frozen=True)
class Control:
    """One control of the reference and its counterpart in the other two tree learners."""

    name: str
    xgboost: dict[str, Any]
    lightgbm: dict[str, Any]
    catboost: dict[str, Any]
    note: str = ""

    def as_dict(self) -> dict[str, Any]:
        """The row as the report stores it."""
        return {
            "control": self.name,
            "xgboost": self.xgboost,
            "lightgbm": self.lightgbm,
            "catboost": self.catboost,
            "note": self.note,
        }


def controls() -> tuple[Control, ...]:
    """The mapping of the reference's controls: the predictor's settings before ADR-0035.

    This is the only place the candidates' values are written: the parameters
    handed to each library are assembled from these rows. An empty entry means
    that the library has no such control, or that it stays at its default; the
    note says which.
    """
    p = tx.settings_before_adr_0035()
    depth = int(p["max_depth"])
    rounds = tx.EARLY_STOPPING_ROUNDS

    def ref(*names: str) -> dict[str, Any]:
        """The named controls of the reference, with the predictor's own values."""
        return {name: p[name] for name in names}

    return (
        Control(
            "loss and stopping metric",
            ref("objective", "eval_metric"),
            {"objective": "binary", "metric": "binary_logloss"},
            {"loss_function": "Logloss", "eval_metric": "Logloss"},
        ),
        Control(
            "trees, at most",
            ref("n_estimators"),
            {"num_iterations": p["n_estimators"]},
            {"iterations": p["n_estimators"]},
        ),
        Control(
            "rounds without improvement",
            {"early_stopping_rounds": rounds},
            {"early_stopping_round": rounds},
            {"early_stopping_rounds": rounds},
        ),
        Control(
            "learning rate",
            ref("learning_rate"),
            {"learning_rate": p["learning_rate"]},
            {"learning_rate": p["learning_rate"]},
        ),
        Control(
            "depth",
            ref("max_depth"),
            {"max_depth": depth, "num_leaves": 2**depth - 1},
            {"depth": depth},
            "XGBoost grows level by level, LightGBM leaf by leaf, CatBoost symmetric trees.",
        ),
        Control(
            "row sampling per tree",
            ref("subsample"),
            {"bagging_fraction": p["subsample"], "bagging_freq": 1},
            {
                "bootstrap_type": "Bernoulli",
                "subsample": p["subsample"],
                "sampling_frequency": "PerTree",
            },
            "LightGBM samples only if bagging_freq is above 0. CatBoost's default on a CPU is "
            "MVS at each level.",
        ),
        Control(
            "column sampling per tree",
            ref("colsample_bytree"),
            {"feature_fraction": p["colsample_bytree"]},
            {"rsm": p["colsample_bytree"]},
            "CatBoost has no control per tree: rsm samples at each level.",
        ),
        Control(
            "L2 penalty",
            ref("reg_lambda"),
            {"lambda_l2": p["reg_lambda"]},
            {"l2_leaf_reg": p["reg_lambda"]},
            "LightGBM adds cat_l2, default 10, on categorical splits.",
        ),
        Control(
            "minimum child weight",
            ref("min_child_weight"),
            {"min_sum_hessian_in_leaf": p["min_child_weight"]},
            {},
            "No counterpart in CatBoost: min_data_in_leaf counts rows, default 1, and applies "
            "to other growing policies only. LightGBM also keeps min_data_in_leaf, default 20.",
        ),
        Control(
            "bins",
            ref("max_bin"),
            {"max_bin": p["max_bin"]},
            {"border_count": int(p["max_bin"]) - 1},
            "CatBoost counts borders, one fewer than bins.",
        ),
        Control(
            "categories",
            ref("enable_categorical", "max_cat_to_onehot"),
            {},
            {},
            "Each library's own handling at its defaults: LightGBM splits on sets of levels of "
            "the pandas category (max_cat_to_onehot 4, cat_smooth 10); CatBoost uses target "
            "statistics (one_hot_max_size 2).",
        ),
        Control(
            "tree builder",
            ref("tree_method"),
            {},
            {},
            "Both candidates build on binned features by default.",
        ),
    )


def candidate_params(learner: str, seed: int) -> dict[str, Any]:
    """The parameters of LightGBM or CatBoost: the table's rows, the seed and the threads."""
    if learner not in ("lightgbm", "catboost"):
        raise KeyError(f"no parameter table for {learner!r}")
    out: dict[str, Any] = {}
    for control in controls():
        out.update(getattr(control, learner))
    if learner == "lightgbm":
        # `seed` generates the seeds of the row, column and binning samples.
        return {**out, "seed": seed, "num_threads": THREADS, "verbosity": -1}
    return {
        **out,
        "random_seed": seed,
        "thread_count": THREADS,
        "verbose": False,
        "allow_writing_files": False,
    }


# -------------------------------------------------------------------- the learners


@dataclass
class Fit:
    """What the comparison needs from a trained learner, whichever it is."""

    predict: Callable[[pd.DataFrame], np.ndarray] | None
    kept: int | None
    seconds: float
    status: str = "ok"
    detail: dict[str, Any] = field(default_factory=dict)


def fit_xgboost(train: pd.DataFrame, valid: pd.DataFrame, horizon: str, seed: int) -> Fit:
    """The reference, through the predictor's own fit; only the seed changes."""
    started = time.perf_counter()
    fitted = tx.train(
        train,
        valid,
        horizon=horizon,
        target=TARGET,
        params=tx.settings_before_adr_0035({"random_state": seed}),
        n_jobs=THREADS,
    )
    seconds = time.perf_counter() - started
    best = fitted.best_iteration
    return Fit(
        predict=fitted.predict,
        kept=None if best is None else best + 1,
        seconds=seconds,
        detail={"best_iteration_from_zero": best},
    )


def fit_lightgbm(train: pd.DataFrame, valid: pd.DataFrame, horizon: str, seed: int) -> Fit:
    """LightGBM on the pandas categories, stopped on the validation year."""
    lgb: Any = importlib.import_module("lightgbm")
    features = list(tx.HORIZONS[horizon])
    params = candidate_params("lightgbm", seed)
    trees = params.pop("num_iterations")
    patience = params.pop("early_stopping_round")
    started = time.perf_counter()
    fitted_on = lgb.Dataset(train[features], label=train[TARGET].to_numpy("float32"))
    stopped_on = lgb.Dataset(
        valid[features], label=valid[TARGET].to_numpy("float32"), reference=fitted_on
    )
    booster = lgb.train(
        params,
        fitted_on,
        num_boost_round=trees,
        valid_sets=[stopped_on],
        callbacks=[lgb.early_stopping(patience, verbose=False)],
    )
    seconds = time.perf_counter() - started
    kept = int(booster.best_iteration)

    def predict(frame: pd.DataFrame) -> np.ndarray:
        """The probability of a late arrival, with the trees kept."""
        import numpy as np

        return np.asarray(booster.predict(frame[features], num_iteration=kept), dtype="float64")

    return Fit(predict=predict, kept=kept, seconds=seconds)


def _catboost_matrix(frame: pd.DataFrame, features: Sequence[str]) -> pd.DataFrame:
    """The features with each category as its integer code; a missing one is -1.

    CatBoost refuses a null in a categorical column and takes integers as
    labels. The dictionaries are shared by the three parts of a fold, so one
    code means one level in all of them.
    """
    out = frame[list(features)].copy()
    for name in features:
        if name in ds.CATEGORICAL:
            out[name] = frame[name].cat.codes.astype("int32")
    return out


def fit_catboost(train: pd.DataFrame, valid: pd.DataFrame, horizon: str, seed: int) -> Fit:
    """CatBoost with its own target statistics, stopped on the validation year."""
    cb: Any = importlib.import_module("catboost")
    features = tx.HORIZONS[horizon]
    categorical = [name for name in features if name in ds.CATEGORICAL]
    started = time.perf_counter()
    pools = [
        cb.Pool(
            _catboost_matrix(frame, features),
            label=frame[TARGET].to_numpy("float32"),
            cat_features=categorical,
            thread_count=THREADS,
        )
        for frame in (train, valid)
    ]
    model = cb.CatBoostClassifier(**candidate_params("catboost", seed))
    model.fit(pools[0], eval_set=pools[1], use_best_model=True)
    seconds = time.perf_counter() - started

    def predict(frame: pd.DataFrame) -> np.ndarray:
        """The probability of a late arrival, on the integer codes."""
        import numpy as np

        matrix = _catboost_matrix(frame, features)
        return np.asarray(model.predict_proba(matrix)[:, 1], dtype="float64")

    return Fit(predict=predict, kept=int(model.tree_count_), seconds=seconds)


@dataclass
class TabularEncoder:
    """The two arrays TabM reads, with every statistic taken from the training years."""

    numeric: tuple[str, ...]
    categorical: tuple[str, ...]
    mean: np.ndarray
    scale: np.ndarray
    cardinalities: list[int]

    @classmethod
    def fit(cls, train: pd.DataFrame, features: Sequence[str]) -> TabularEncoder:
        """The means, the spreads and the number of levels, from the training years."""
        import numpy as np

        numeric = tuple(name for name in features if name not in ds.CATEGORICAL)
        categorical = tuple(name for name in features if name in ds.CATEGORICAL)
        mean, scale = np.zeros(len(numeric)), np.ones(len(numeric))
        for slot, name in enumerate(numeric):
            values = train[name].to_numpy("float64")
            values = values[np.isfinite(values)]
            if values.size:
                mean[slot] = values.mean()
                spread = values.std()
                scale[slot] = spread if spread > 0 else 1.0
        # One level more than the shared dictionary has, for a missing category.
        cardinalities = [len(train[name].cat.categories) + 1 for name in categorical]
        return cls(numeric, categorical, mean, scale, cardinalities)

    def transform(self, frame: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
        """The standardised numbers and the integer codes of any part of the fold."""
        import numpy as np

        x_num = np.empty((len(frame), len(self.numeric)), dtype="float32")
        for slot, name in enumerate(self.numeric):
            values = (frame[name].to_numpy("float64") - self.mean[slot]) / self.scale[slot]
            x_num[:, slot] = np.where(np.isfinite(values), values, 0.0)
        x_cat = np.empty((len(frame), len(self.categorical)), dtype="int32")
        for slot, name in enumerate(self.categorical):
            codes = frame[name].cat.codes.to_numpy("int32")
            x_cat[:, slot] = np.where(codes < 0, self.cardinalities[slot] - 1, codes)
        return x_num, x_cat


def _tabm_model(encoder: TabularEncoder) -> Any:
    """The library's default model, sized to the columns of the encoder."""
    tabm: Any = importlib.import_module("tabm")
    return tabm.TabM.make(
        n_num_features=len(encoder.numeric),
        cat_cardinalities=encoder.cardinalities,
        d_out=1,
        **TABM_MODEL,
    )


def tabm_device() -> str:
    """`mps` if torch reports it and a small TabM trains one step on it, otherwise `cpu`."""
    torch: Any = importlib.import_module("torch")
    tabm: Any = importlib.import_module("tabm")
    if not torch.backends.mps.is_available():
        return "cpu"
    try:
        model = tabm.TabM.make(n_num_features=2, cat_cardinalities=[3], d_out=1).to("mps")
        optimiser = torch.optim.AdamW(model.parameters(), **TABM_OPTIMISER)
        x_num = torch.zeros((4, 2), device="mps")
        x_cat = torch.zeros((4, 1), dtype=torch.long, device="mps")
        loss = model(x_num, x_cat).square().mean()
        loss.backward()
        optimiser.step()
        return "mps" if math.isfinite(loss.item()) else "cpu"
    except (RuntimeError, NotImplementedError):
        return "cpu"


def fit_tabm(train: pd.DataFrame, valid: pd.DataFrame, horizon: str, seed: int) -> Fit:
    """TabM as its documentation gives it, under the protocol's batch, epochs and cap."""
    import numpy as np

    torch: Any = importlib.import_module("torch")
    functional = torch.nn.functional
    device = tabm_device()
    torch.set_num_threads(THREADS)
    torch.manual_seed(seed)
    if device == "mps":
        torch.mps.manual_seed(seed)
    order = torch.Generator().manual_seed(seed)

    started = time.perf_counter()
    encoder = TabularEncoder.fit(train, tx.HORIZONS[horizon])
    x_num, x_cat = (torch.from_numpy(part) for part in encoder.transform(train))
    y_train = torch.from_numpy(train[TARGET].to_numpy("float32").copy())
    valid_arrays = encoder.transform(valid)
    y_valid = valid[TARGET].to_numpy("float64")
    model = _tabm_model(encoder).to(device)
    optimiser = torch.optim.AdamW(model.parameters(), **TABM_OPTIMISER)
    batch = int(TABM_TRAINING["batch_size"])

    training_started = time.perf_counter()
    deadline = training_started + TABM_FIT_CAP_SECONDS

    def out_of_time() -> bool:
        """Whether the fit has reached its cap."""
        if device == "mps":
            torch.mps.synchronize()  # the queue runs ahead of the clock
        return time.perf_counter() >= deadline

    def probabilities(
        arrays: tuple[np.ndarray, np.ndarray], *, limited: bool = False
    ) -> np.ndarray | None:
        """The mean of the k probabilities, or None if the cap falls in the middle."""
        model.eval()
        parts = []
        numbers, codes = (torch.from_numpy(part) for part in arrays)
        with torch.inference_mode():
            for start in range(0, len(numbers), 2 * batch):
                if limited and out_of_time():
                    return None
                logits = model(
                    numbers[start : start + 2 * batch].to(device),
                    codes[start : start + 2 * batch].to(device).long(),
                )
                parts.append(torch.sigmoid(logits.squeeze(-1)).mean(1).cpu())
        return np.asarray(torch.cat(parts).numpy(), dtype="float64")

    def one_epoch() -> bool:
        """One pass over the training years; False if the cap falls in the middle."""
        model.train()
        rows = torch.randperm(len(y_train), generator=order)
        for step, index in enumerate(rows.split(batch)):
            if step % 20 == 0 and out_of_time():
                return False
            optimiser.zero_grad()
            logits = model(x_num[index].to(device), x_cat[index].to(device).long()).squeeze(-1)
            truth = y_train[index].to(device).unsqueeze(1).expand_as(logits)
            # The mean over rows and members is the mean of the k losses.
            functional.binary_cross_entropy_with_logits(logits, truth).backward()
            optimiser.step()
        return not out_of_time()

    history: list[float] = []
    epoch_seconds: list[float] = []
    epoch_train_seconds: list[float] = []
    best_epoch, best_loss, best_state = 0, math.inf, None
    capped = False
    for epoch in range(1, int(TABM_TRAINING["max_epochs"]) + 1):
        epoch_started = time.perf_counter()
        whole = one_epoch()
        train_only = time.perf_counter() - epoch_started
        predicted = probabilities(valid_arrays, limited=True) if whole else None
        if predicted is None:
            capped = True
            break
        loss = _log_loss(y_valid, predicted)
        history.append(loss)
        epoch_train_seconds.append(round(train_only, 2))
        epoch_seconds.append(round(time.perf_counter() - epoch_started, 2))
        if loss < best_loss:
            best_epoch, best_loss = epoch, loss
            best_state = copy.deepcopy(model.state_dict())
        elif epoch - best_epoch >= int(TABM_TRAINING["patience"]):
            break
    finished = time.perf_counter()

    detail = {
        "device": device,
        "train_seconds": round(finished - training_started, 2),
        "epochs_run": len(history),
        "epoch_seconds": epoch_seconds,
        "epoch_train_seconds": epoch_train_seconds,
        "valid_log_loss": history,
        "n_parameters": sum(int(p.numel()) for p in model.parameters()),
        "cardinalities": dict(zip(encoder.categorical, encoder.cardinalities, strict=True)),
    }
    if best_state is None:
        return Fit(None, None, finished - started, "no_scored_epoch", detail)
    model.load_state_dict(best_state)

    def predict(frame: pd.DataFrame) -> np.ndarray:
        """The mean of the k probabilities, at the best epoch."""
        out = probabilities(encoder.transform(frame))
        assert out is not None
        return out

    return Fit(predict, best_epoch, finished - started, "capped" if capped else "ok", detail)


def _log_loss(y_true: np.ndarray, y_prob: np.ndarray) -> float:
    """The mean log loss, with the probabilities kept away from 0 and 1."""
    import numpy as np

    y_prob = np.clip(y_prob, 1e-7, 1 - 1e-7)
    return float(-np.mean(y_true * np.log(y_prob) + (1 - y_true) * np.log1p(-y_prob)))


FITTERS: dict[str, Callable[[pd.DataFrame, pd.DataFrame, str, int], Fit]] = {
    "xgboost": fit_xgboost,
    "lightgbm": fit_lightgbm,
    "catboost": fit_catboost,
    "tabm": fit_tabm,
}


# --------------------------------------------------------------- the results file

Record = dict[str, Any]
Key = tuple[str, str, str, int]
SCORED = ("ok", "capped")


def read_records(path: Path) -> list[Record]:
    """Every record of the results file; a line cut by a stop is named and skipped."""
    path = Path(path)
    if not path.exists():
        return []
    records = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            print(f"warning: {path.name} line {number} is not whole and was skipped", flush=True)
    return records


def append_record(path: Path, record: Record) -> None:
    """One line, on the disk before the next fit starts."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(record, ensure_ascii=False) + "\n"
    if path.exists() and path.stat().st_size and not path.read_bytes().endswith(b"\n"):
        text = "\n" + text
    with path.open("a", encoding="utf-8") as handle:
        handle.write(text)
        handle.flush()
        os.fsync(handle.fileno())


def _key(record: Record) -> Key:
    """What identifies a fit: learner, fold, horizon and seed."""
    return record["learner"], record["fold"], record["horizon"], int(record["seed"])


def _fits(records: Iterable[Record]) -> dict[Key, Record]:
    """The fits among the records, by key."""
    return {_key(record): record for record in records if record["kind"] == "fit"}


def _last(records: Iterable[Record], kind: str) -> Record | None:
    """The latest record of one kind, or None."""
    found = [record for record in records if record["kind"] == kind]
    return found[-1] if found else None


# ------------------------------------------------------------------------ one fit


def comparison_folds() -> tuple[sp.Fold, ...]:
    """The two folds of the protocol, as the predictor defines them."""
    return sp.rolling_origin(test_years=TEST_YEARS)


Frames = tuple["pd.DataFrame", "pd.DataFrame", "pd.DataFrame"]


def read_fold(dataset_dir: Path, fold: sp.Fold) -> Frames:
    """The three parts of a fold, read as `prediction.run.run_fold` reads them."""
    parts = [
        sp.load_years(
            years, TARGET, ds.FEATURES_H1, dataset_dir=Path(dataset_dir), extra=("prev_leg",)
        )
        for years in (fold.train_years, (fold.valid_year,), fold.test_years)
    ]
    train, valid, test = ds.align_categories(parts)
    return train, valid, test


@dataclass(frozen=True)
class Job:
    """One fit: a learner in one cell with one seed."""

    dataset_dir: Path
    learner: str
    fold: sp.Fold
    horizon: str
    seed: int


@dataclass
class Outcome:
    """What a fit sends back: its record without the scores, and what the scores need."""

    record: Record
    y_test: np.ndarray
    predicted: np.ndarray | None


def _conditions() -> dict[str, Any]:
    """The values a fit runs under, handed to its process so that both hold the same."""
    names = ("THREADS", "TABM_MODEL", "TABM_TRAINING", "TABM_FIT_CAP_SECONDS")
    return {name: globals()[name] for name in names} | {"params": tx.settings_before_adr_0035()}


def _work(job: Job, conditions: dict[str, Any]) -> Outcome:
    """Read the fold, fit and predict the test year. Runs in a process of its own."""
    given = dict(conditions)
    tx.DEFAULT_PARAMS = given.pop("params")
    globals().update(given)
    train, valid, test = read_fold(job.dataset_dir, job.fold)
    fitted = FITTERS[job.learner](train, valid, job.horizon, job.seed)
    y_test = test[TARGET].to_numpy(dtype="float64")
    record: Record = {
        "kind": "fit",
        "learner": job.learner,
        "fold": job.fold.name,
        "horizon": job.horizon,
        "seed": job.seed,
        "status": fitted.status,
        "target": TARGET,
        "n_features": len(tx.HORIZONS[job.horizon]),
        "n_train": len(train),
        "n_valid": len(valid),
        "n_test": len(test),
        "base_rate_train": float(train[TARGET].mean()),
        "base_rate_valid": float(valid[TARGET].mean()),
        "base_rate_test": float(y_test.mean()),
        "kept": fitted.kept,
        "seconds": round(fitted.seconds, 2),
        "detail": fitted.detail,
    }
    return Outcome(record, y_test, None if fitted.predict is None else fitted.predict(test))


def fit_apart(job: Job) -> Outcome:
    """The fit in a fresh process, which ends with it.

    The wheels of torch, scikit-learn and the tree libraries each bring or find
    their own OpenMP runtime. On macOS two of them in one process can wait for
    each other for ever, and did in a trial of this module. One process for
    each fit keeps them apart and gives the memory back; the scores, which
    need scikit-learn, are computed by the parent.
    """
    context = multiprocessing.get_context("spawn")
    with ProcessPoolExecutor(max_workers=1, mp_context=context) as pool:
        return pool.submit(_work, job, _conditions()).result()


def fit_and_score(job: Job) -> Record:
    """One fit and its scores: the record the results file keeps."""
    started = time.perf_counter()
    outcome = fit_apart(job)
    record = {**outcome.record, "auc": None, "pr_auc": None, "brier": None}
    if outcome.predicted is not None:
        scores = ev.binary_metrics(outcome.y_test, outcome.predicted)
        unscored = len(outcome.y_test) - scores["n"]
        if unscored:
            raise ValueError(f"{job.learner} left {unscored} test rows with no score")
        record.update({name: scores[name] for name in ("auc", "pr_auc", "brier")})
    record["seconds_total"] = round(time.perf_counter() - started, 2)
    record["finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    return record


def _announce(record: Record) -> None:
    """One printed line for a fit that has just been recorded."""
    scores = " ".join(f"{name} {_num(record[name])}" for name in ("auc", "pr_auc", "brier"))
    print(
        f"  {record['learner']} {record['fold']} {record['horizon']} seed {record['seed']}: "
        f"{scores} ({record['seconds']:.0f}s, kept {record['kept']}, {record['status']})",
        flush=True,
    )


# ------------------------------------------------------------------------- gate 0


def gate0_cell(record: Record, stored: Record) -> dict[str, Any]:
    """One cell of gate 0: each value beside the stored one, and whether they are the same.

    The stored scores come from a JSON file, which writes a float as the shortest text
    that reads back as the same float. `==` therefore compares every digit.
    """
    here = {
        "auc": record["auc"],
        "brier": record["brier"],
        "best_iteration": record["detail"]["best_iteration_from_zero"],
    }
    out: dict[str, Any] = {
        name: {"here": here[name], "stored": stored[name], "equal": here[name] == stored[name]}
        for name in GATE0_VALUES
    }
    out["passed"] = all(out[name]["equal"] for name in GATE0_VALUES)
    return out


def _stored_folds(path: Path) -> dict[str, dict[str, Any]]:
    """The folds of the stored run by name, after checking that its target is this one."""
    document = json.loads(Path(path).read_text(encoding="utf-8"))
    if document["target"] != TARGET:
        raise ValueError(f"{path} holds the target {document['target']!r}, not {TARGET!r}")
    return {fold["name"]: fold for fold in document["folds"]}


def run_gate0(
    dataset_dir: Path,
    results: Path,
    reference: Path = REFERENCE_PATH,
    folds: tuple[sp.Fold, ...] | None = None,
) -> Record:
    """XGBoost with seed 0 in the four cells, against the stored run."""
    folds = comparison_folds() if folds is None else folds
    stored = _stored_folds(reference)
    described = dataset_beside(reference)
    fitted_on = json.loads(described.read_text(encoding="utf-8"))["table_sha256"]
    if fitted_on != TABLE_SHA256:
        raise Refused(
            f"the stored run was fitted on the table {fitted_on[:12]} and the protocol is frozen "
            f"on {TABLE_SHA256[:12]}: nothing runs"
        )
    check_conditions(dataset_dir, read_records(results))
    _start(dataset_dir, results, "gate0")
    cells = []
    for fold in folds:
        for horizon in HORIZONS:
            record = _run_once(results, Job(dataset_dir, REFERENCE, fold, horizon, 0))
            entry = stored[fold.name]
            reading = gate0_cell(record, entry["models"][horizon])
            sizes = {
                name: {"here": record[name], "stored": entry[name]}
                for name in ("n_train", "n_valid", "n_test")
            }
            cells.append({"fold": fold.name, "horizon": horizon, **reading, "rows": sizes})
    gate = {
        "kind": "gate0",
        "passed": all(cell["passed"] for cell in cells),
        "rule": "exact equality",
        "compared": list(GATE0_VALUES),
        "cells": cells,
    }
    append_record(results, gate)
    return gate


# --------------------------------------------------------------------------- grid


def grid_order(folds: Sequence[sp.Fold]) -> list[tuple[str, sp.Fold, str, int]]:
    """Every fit in the protocol's order.

    The tree learners finish one cell before the next. TabM runs one seed over
    the four cells before the next seed, so that a budget that runs out leaves
    whole seeds.
    """
    cells = [(fold, horizon) for fold in folds for horizon in HORIZONS]
    trees = [
        (learner, fold, horizon, seed)
        for learner in (REFERENCE, "lightgbm", "catboost")
        for fold, horizon in cells
        for seed in SEEDS
    ]
    return trees + [("tabm", fold, horizon, seed) for seed in SEEDS for fold, horizon in cells]


def run_grid(
    dataset_dir: Path, results: Path, folds: tuple[sp.Fold, ...] | None = None
) -> list[Record]:
    """Every fit not yet recorded, in order, after gate 0 has passed on the same table."""
    folds = comparison_folds() if folds is None else folds
    records = read_records(results)
    gate = _last(records, "gate0")
    if gate is None or not gate["passed"]:
        state = "is not recorded" if gate is None else "did not pass"
        raise Refused(f"gate 0 {state} in {results}: nothing else runs")
    check_conditions(dataset_dir, records)
    _start(dataset_dir, results, "grid")
    for learner, fold, horizon, seed in grid_order(folds):
        if learner == "tabm" and _tabm_seconds(results) >= TABM_TOTAL_CAP_SECONDS:
            key = (learner, fold.name, horizon, seed)
            if key not in _fits(read_records(results)):
                append_record(results, _not_run(*key))
                print(f"  tabm {fold.name} {horizon} seed {seed}: not run, budget used", flush=True)
            continue
        _run_once(results, Job(dataset_dir, learner, fold, horizon, seed))
    return read_records(results)


def _run_once(results: Path, job: Job) -> Record:
    """The recorded fit if there is one, otherwise the fit, recorded."""
    key = (job.learner, job.fold.name, job.horizon, job.seed)
    done = _fits(read_records(results)).get(key)
    if done is not None:
        return done
    record = fit_and_score(job)
    append_record(results, record)
    _announce(record)
    return record


def _tabm_seconds(results: Path) -> float:
    """The seconds TabM has used so far, which count against its total budget."""
    fits = _fits(read_records(results)).values()
    return sum(float(r["seconds_total"]) for r in fits if r["learner"] == "tabm")


def _not_run(learner: str, fold: str, horizon: str, seed: int) -> Record:
    """The record of a fit that the budget left out."""
    return {
        "kind": "fit",
        "learner": learner,
        "fold": fold,
        "horizon": horizon,
        "seed": seed,
        "status": "not_run",
        "seconds_total": 0.0,
    }


# ------------------------------------------------------------------- the metadata


def table_on_disk(dataset_dir: Path) -> str:
    """The digest of the table's files as they are now, whatever the manifest beside them says."""
    files = sorted(Path(dataset_dir).glob("year=*/part-0.parquet"))
    return ds.table_digest(
        (int(path.parent.name.removeprefix("year=")), sha256_file(path)) for path in files
    )


def check_conditions(dataset_dir: Path, records: Sequence[Record]) -> None:
    """Refuse unless the table is the protocol's and the file's fits share these conditions."""
    found = table_on_disk(dataset_dir)
    if found != TABLE_SHA256:
        raise Refused(
            f"the table in {dataset_dir} has the digest {found[:12]} and the protocol is frozen on "
            f"{TABLE_SHA256[:12]}: nothing runs"
        )
    for run in (record for record in records if record["kind"] == "run"):
        if run["dataset"].get("table_sha256") != found:
            raise Refused("the results file holds fits on another table: nothing runs")
        if run["versions"] != library_versions():
            raise Refused("the results file holds fits of other library versions: nothing runs")


def describe_dataset(dataset_dir: Path) -> dict[str, Any]:
    """What identifies the table: its digest, where it is from here, its rows and its build."""
    path = Path(dataset_dir) / "manifest.json"
    if not path.exists():
        raise FileNotFoundError(f"{path} is missing; run `airline-delays predict-dataset`")
    manifest = json.loads(path.read_text(encoding="utf-8"))
    return {
        "table_sha256": table_on_disk(dataset_dir),
        "path": os.path.relpath(Path(dataset_dir).resolve(), REPO_ROOT.resolve()),
        "rows": manifest["rows"],
        "generated_at": manifest["generated_at"],
        "git_commit": manifest["git_commit"],
    }


def library_versions() -> dict[str, str | None]:
    """The installed version of every library a score depends on."""
    versions: dict[str, str | None] = {"python": platform.python_version()}
    names = ("xgboost", "lightgbm", "catboost", "tabm", "torch")
    for name in (*names, "numpy", "pandas", "scikit-learn", "pyarrow"):
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            versions[name] = None
    return versions


def _start(dataset_dir: Path, results: Path, stage: str) -> None:
    """The conditions of a stage, written before its first fit."""
    append_record(
        results,
        {
            "kind": "run",
            "stage": stage,
            "protocol": PROTOCOL,
            "started_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "dataset": describe_dataset(dataset_dir),
            "versions": library_versions(),
            "platform": platform.platform(),
            "cpu_count": os.cpu_count(),
            "load_average": [round(value, 2) for value in os.getloadavg()],
            "threads": THREADS,
            "git_commit": staging_mod.git_commit(REPO_ROOT, short=True),
            "settings": [control.as_dict() for control in controls()],
            "tabm": {
                "documentation": TABM_DOCUMENTATION,
                "training": TABM_TRAINING,
                "fit_cap_seconds": TABM_FIT_CAP_SECONDS,
                "total_cap_seconds": TABM_TOTAL_CAP_SECONDS,
            },
        },
    )


# ------------------------------------------------------------------------- gate 1


def _spread(values: Sequence[float]) -> float:
    """The largest value minus the smallest: a range, not a standard deviation."""
    return max(values) - min(values)


def _mean(values: Sequence[float]) -> float:
    """The mean, summed without loss of digits."""
    return math.fsum(values) / len(values)


def gate1_cell(reference: Sequence[Record], candidate: Sequence[Record]) -> dict[str, Any]:
    """One candidate in one cell: does it win by more than the reference's own spread?

    Both inequalities are strict, and both must hold.
    """
    out: dict[str, Any] = {}
    for name, sign in (("auc", 1.0), ("brier", -1.0)):
        base = [float(record[name]) for record in reference]
        own = [float(record[name]) for record in candidate]
        gain = sign * (_mean(own) - _mean(base))
        out[name] = {"gain": gain, "spread": _spread(base), "passed": gain > _spread(base)}
    out["passed"] = out["auc"]["passed"] and out["brier"]["passed"]
    return out


def read_gate1(
    fits: dict[Key, Record], candidate: str, cells: Sequence[tuple[str, str]]
) -> dict[str, Any]:
    """Gate 1 for one candidate over every cell.

    The tree learners need their five seeds, as the reference does. TabM is
    read over the seeds it completed, and needs seed 0 in every cell.
    """

    def scored(learner: str, fold: str, horizon: str) -> list[Record]:
        """The seeds of a learner in a cell that have a score."""
        found = (fits.get((learner, fold, horizon, seed)) for seed in SEEDS)
        return [record for record in found if record and record["status"] in SCORED]

    readings, missing = [], []
    for fold, horizon in cells:
        base, own = scored(REFERENCE, fold, horizon), scored(candidate, fold, horizon)
        where = f"{fold} {horizon}"
        if len(base) < len(SEEDS):
            missing.append(f"{where}: {LABEL[REFERENCE]} has {len(base)} of {len(SEEDS)} seeds")
        if candidate == "tabm":
            if all(record["seed"] != 0 for record in own):
                missing.append(f"{where}: seed 0 was not completed")
        elif len(own) < len(SEEDS):
            missing.append(f"{where}: {len(own)} of {len(SEEDS)} seeds")
        enough = bool(own) if candidate == "tabm" else len(own) == len(SEEDS)
        if len(base) == len(SEEDS) and enough:
            reading = gate1_cell(base, own)
            readings.append({"fold": fold, "horizon": horizon, "seeds": len(own), **reading})
    return {
        "cells": readings,
        "missing": missing,
        "passed": not missing
        and len(readings) == len(cells)
        and all(reading["passed"] for reading in readings),
    }


def decide(gate0: Record | None, gate1: dict[str, dict[str, Any]]) -> str:
    """The protocol's decision rule, in one paragraph."""
    if gate0 is None:
        return "Gate 0 has not been read. There is no outcome yet."
    if not gate0["passed"]:
        return (
            "Gate 0 did not pass. Nothing else runs, and no comparison is read: the differences "
            "are reported as they are."
        )
    winners = [LABEL[name] for name in CANDIDATES if gate1[name]["passed"]]
    if winners:
        return (
            f"{' and '.join(winners)} passed gate 1. The next step is a second pilot on all "
            "eight folds under the same settings, with its own protocol, before any change of "
            "learner is proposed."
        )
    # TabM may end short of its seeds by its budget; the others may not.
    open_ = [name for name in ("lightgbm", "catboost") if gate1[name]["missing"]]
    if open_ or not gate1["tabm"]["attempted"]:
        return "The grid is not complete. No candidate has passed so far, and no outcome is read."
    return (
        "No candidate passed gate 1. The result is recorded as it is, XGBoost stays, and the "
        "work on other learners stops here."
    )


# ----------------------------------------------------------------------- the report


def build_report(records: Sequence[Record]) -> dict[str, Any]:
    """The whole report as a function of the results file and of nothing else."""
    fits = _fits(records)
    gate0 = _last(records, "gate0")
    runs = [record for record in records if record["kind"] == "run"]
    cells = list(dict.fromkeys((fold, horizon) for _, fold, horizon, _ in fits))
    cells.sort()
    summary = []
    for fold, horizon in cells:
        for learner in LEARNERS:
            entry = _summarise(
                [
                    fits[(learner, fold, horizon, seed)]
                    for seed in SEEDS
                    if (learner, fold, horizon, seed) in fits
                ]
            )
            summary.append({"fold": fold, "horizon": horizon, "learner": learner, **entry})
    gate1 = {name: read_gate1(fits, name, cells) for name in CANDIDATES}
    for name, reading in gate1.items():
        recorded = [key for key in fits if key[0] == name]
        reading["attempted"] = len(recorded) == len(cells) * len(SEEDS) > 0
        reading["passed"] = bool(reading["passed"] and gate0 and gate0["passed"])
    return {
        "meta": {
            "target": TARGET,
            "seeds": list(SEEDS),
            "runs": [
                {k: v for k, v in run.items() if k not in ("kind", "settings", "tabm")}
                for run in runs
            ],
            "settings": runs[-1]["settings"] if runs else [],
            "tabm": runs[-1]["tabm"] if runs else {},
            "readings_of_the_protocol": list(READINGS),
        },
        "gate0": None if gate0 is None else {k: v for k, v in gate0.items() if k != "kind"},
        "cells": summary,
        "gate1": gate1,
        "decision": decide(gate0, gate1),
        "fits": [fits[key] for key in sorted(fits)],
    }


def _summarise(fits: Sequence[Record]) -> dict[str, Any]:
    """Mean, smallest and largest of each score over the seeds that were scored."""
    scored = [record for record in fits if record["status"] in SCORED]
    out: dict[str, Any] = {
        "seeds": [record["seed"] for record in scored],
        "capped": [record["seed"] for record in fits if record["status"] == "capped"],
        "not_run": [record["seed"] for record in fits if record["status"] == "not_run"],
        "no_scored_epoch": [r["seed"] for r in fits if r["status"] == "no_scored_epoch"],
    }
    for name in ("auc", "pr_auc", "brier", "seconds", "kept"):
        values = [float(record[name]) for record in scored]
        out[name] = (
            {"mean": _mean(values), "min": min(values), "max": max(values)} if values else None
        )
    return out


def _num(value: Any, digits: int = 6) -> str:
    """A number for the page, or n/a."""
    return "n/a" if value is None else f"{float(value):.{digits}f}"


def _triple(entry: dict[str, float] | None, digits: int = 6) -> str:
    """A mean with the smallest and the largest value beside it, or n/a."""
    if entry is None:
        return "n/a"
    low, high = _num(entry["min"], digits), _num(entry["max"], digits)
    return f"{_num(entry['mean'], digits)} ({low} to {high})"


def _verdict(passed: bool) -> str:
    """The words of a gate."""
    return "passes" if passed else "does not pass"


def _standing(reading: dict[str, Any], cells: Sequence[dict[str, Any]]) -> str:
    """What gate 1 says of one candidate: a verdict only when no cell is missing."""
    if not any(cell["seeds"] or cell["no_scored_epoch"] for cell in cells):
        return ": not fitted"
    if reading["missing"]:
        short = {item.split(":")[0] for item in reading["missing"]}
        return f": no reading of gate 1, {len(cells) - len(short)} of {len(cells)} cells complete"
    return f" {_verdict(reading['passed'])}"


def _settings(entry: dict[str, Any]) -> str:
    """The parameters of one library as code, or the word default."""
    return ", ".join(f"`{name}={value}`" for name, value in entry.items()) or "default"


def render_report(report: dict[str, Any]) -> str:
    """The report as a page; every number in it comes from `report`."""
    meta = report["meta"]
    lines = [
        "# Other learners under the same rolling origin: the readings of the second protocol",
        "",
        "**[Extension]** A pilot on the flight-level predictor. The protocol is",
        f"`{PROTOCOL}`. This page is written by",
        "`src/airline_delays/prediction/learner_benchmark.py` from the file that keeps each fit.",
        "",
        "## Outcome",
        "",
        report["decision"],
        "",
        "## Gate 0: the stored run is reproduced",
        "",
    ]
    gate0 = report["gate0"]
    if gate0 is None:
        lines.append("Not read yet.")
    else:
        lines += [
            f"Gate 0 {_verdict(gate0['passed'])}. The rule is {gate0['rule']} with the stored run in",
            "every value, to the last digit. The best round counts from zero.",
            "",
            "| fold | horizon | value | here | stored | reading |",
            "|---|---|---|---|---|---|",
        ]
        titles = {"auc": "AUC", "brier": "Brier", "best_iteration": "best round"}
        lines += [
            f"| `{c['fold']}` | {c['horizon']} | {titles[name]} | {c[name]['here']!r} | "
            f"{c[name]['stored']!r} | {'equal' if c[name]['equal'] else 'not equal'} |"
            for c in gate0["cells"]
            for name in gate0["compared"]
        ]
    lines += [
        "",
        "## Scores",
        "",
        "Mean over the seeds, with the smallest and the largest. Trees for the three tree",
        "learners, epochs for TabM.",
        "",
        "| fold | horizon | learner | seeds | AUC | PR-AUC | Brier | seconds per fit | kept |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for cell in report["cells"]:
        seeds = str(len(cell["seeds"]))
        for name, label in (
            ("capped", "capped"),
            ("not_run", "not run"),
            ("no_scored_epoch", "no scored epoch"),
        ):
            if cell[name]:
                seeds += f"; {len(cell[name])} {label}"
        lines.append(
            f"| `{cell['fold']}` | {cell['horizon']} | {LABEL[cell['learner']]} | {seeds} | "
            f"{_triple(cell['auc'])} | {_triple(cell['pr_auc'])} | {_triple(cell['brier'])} | "
            f"{_triple(cell['seconds'], 1)} | {_triple(cell['kept'], 1)} |"
        )
    lines += ["", "## Gate 1: better than the reference by more than its own spread", ""]
    if gate0 is not None and not gate0["passed"]:
        lines.append(
            "Not read. Gate 0 did not pass, so no candidate is compared with the reference."
        )
    else:
        lines += [
            "A gain is positive when the candidate is better. A cell passes when both gains are",
            "larger than XGBoost's spread over its five seeds.",
            "",
            (
                "| candidate | fold | horizon | seeds | AUC gain | AUC spread | Brier gain "
                "| Brier spread | reading |"
            ),
            "|---|---|---|---|---|---|---|---|---|",
        ]
        for name in CANDIDATES:
            for c in report["gate1"][name]["cells"]:
                lines.append(
                    f"| {LABEL[name]} | `{c['fold']}` | {c['horizon']} | {c['seeds']} | "
                    f"{_num(c['auc']['gain'])} | {_num(c['auc']['spread'])} | "
                    f"{_num(c['brier']['gain'])} | {_num(c['brier']['spread'])} | "
                    f"{_verdict(c['passed'])} |"
                )
        lines.append("")
        for name in CANDIDATES:
            reading = report["gate1"][name]
            own = [cell for cell in report["cells"] if cell["learner"] == name]
            lines.append(f"- {LABEL[name]}{_standing(reading, own)}.")
            lines += [f"  - Missing, {item}." for item in reading["missing"]]
    lines += [
        "",
        "## Settings",
        "",
        "| control | XGBoost | LightGBM | CatBoost | note |",
        "|---|---|---|---|---|",
    ]
    lines += [
        f"| {row['control']} | {_settings(row['xgboost'])} | {_settings(row['lightgbm'])} | "
        f"{_settings(row['catboost'])} | {row['note']} |"
        for row in meta["settings"]
    ]
    if meta["tabm"]:
        documentation, training = meta["tabm"]["documentation"], meta["tabm"]["training"]
        lines += [
            "",
            (
                f"TabM, as the documentation of version {documentation['version_read']} gives it: "
                f"{_settings(documentation['default_model'])}; "
                f"{_settings(documentation['default_optimiser'])}. "
                f"The protocol sets {_settings(training)}, a cap of "
                f"{meta['tabm']['fit_cap_seconds'] / 60:g} minutes for one fit and of "
                f"{meta['tabm']['total_cap_seconds'] / 3600:g} hours for all."
            ),
        ]
    lines += ["", "## How the settings were read", ""]
    lines += [f"- {item}" for item in meta["readings_of_the_protocol"]]
    lines += ["", "## Conditions", ""]
    for run in meta["runs"]:
        versions = ", ".join(f"{k} {v}" for k, v in run["versions"].items() if v)
        lines.append(
            f"- `{run['stage']}`, started {run['started_at']}, commit `{run['git_commit']}`: "
            f"{run['dataset']['rows']:,d} rows, digest `{run['dataset']['table_sha256']}` (built "
            f"{run['dataset']['generated_at']}); {run['threads']} threads; load average "
            f"{run['load_average'][0]:g} at the start; {run['platform']}; "
            f"{versions}."
        )
    return "\n".join(lines) + "\n"


def write_report(results: Path, out_dir: Path) -> tuple[Path, Path]:
    """Both files of the report, from the results file."""
    records = read_records(results)
    if not records:
        raise FileNotFoundError(f"no results in {results}")
    report = build_report(records)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    data, page = out_dir / f"{REPORT_NAME}.json", out_dir / f"{REPORT_NAME}.md"
    data.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    page.write_text(render_report(report), encoding="utf-8")
    return data, page


# ---------------------------------------------------------------------------- main


def main(argv: list[str] | None = None) -> int:
    """The three stages. Exit code 0, 1 if gate 0 does not pass, 2 if a condition stops the run."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("stage", choices=("gate0", "grid", "report"))
    parser.add_argument(
        "--dataset-dir",
        type=Path,
        default=ds.DATASET_DIR,
        help="the directory `airline-delays predict-dataset` writes (data/derived/ml)",
    )
    parser.add_argument("--results", type=Path, default=REPORT_DIR / RESULTS_NAME)
    parser.add_argument("--reference", type=Path, default=REFERENCE_PATH)
    parser.add_argument("--out", type=Path, default=REPORT_DIR)
    args = parser.parse_args(argv)

    try:
        if args.stage == "gate0":
            gate = run_gate0(args.dataset_dir, args.results, args.reference)
            for cell in gate["cells"]:
                for name in GATE0_VALUES:
                    value = cell[name]
                    print(
                        f"gate 0 {cell['fold']} {cell['horizon']} {name}: {value['here']!r} here, "
                        f"{value['stored']!r} stored, {'equal' if value['equal'] else 'NOT EQUAL'}"
                    )
            print(f"gate 0 {_verdict(gate['passed'])}")
            return 0 if gate["passed"] else 1
        if args.stage == "grid":
            report = build_report(run_grid(args.dataset_dir, args.results))
            print(f"grid finished: {len(report['fits'])} fits recorded. {report['decision']}")
            return 0
    except Refused as error:
        print(f"refused: {error}")
        return 2
    data, page = write_report(args.results, args.out)
    print(f"report: {data} and {page}")
    return 0


if __name__ == "__main__":  # pragma: no cover - entry point
    raise SystemExit(main())
