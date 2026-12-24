"""Run the whole prediction phase and write `reports/prediction/`.

Outputs, all under ``reports/prediction/``:

``rolling.json``
    The headline (ADR-0009): one entry per test year 2006-2013, both horizons,
    both naive baselines, on every test row and again on the subset with a
    linked inbound leg.
``fixed.json``
    The illustrative split 2002-2010 / 2011 / 2012-2013, for the four binary
    targets.
``calibration.json``
    The calibration table of every rolling fold and horizon.
``importance.json``
    Permutation importance and total gain on the last rolling fold.
``dataset.json``
    Per-year accounting: rows, the ADR-0017 reading-B counts (flights read as
    "no alteration reported" and flights left out of scope), the ADR-0015
    suspect exclusion, base rates, and the share of flights with a linked
    inbound leg whose arrival is readable.
``rolling_reading_A.json``
    The same headline run under the superseded reading A, kept so the
    sensitivity block in ``results.md`` can print both. Not regenerated.
``rolling_before_adr_0035.json``
    The same headline run with the settings before ADR-0035, on the same table.
    The pilots made before that decision read it as "the stored run", and the
    sensitivity block compares it with reading A, which has the same settings.
    ``dataset_before_adr_0035.json`` is the accounting written with it. Not
    regenerated.
``leakage.json``
    The leakage and integrity checks of `prediction.leakage`, run against the real
    dataset, not only the fixture.
``results.md``
    The same content as Markdown: every number in it is read from the JSON
    above, so none is typed by hand, and `--render` rebuilds it from the
    committed files alone.

Usage::

    uv run airline-delays predict                     # everything, about 1 h 50 min
    uv run airline-delays predict --rebuild           # rebuild the dataset first
    uv run airline-delays predict --test-years 2012,2013 --skip-fixed
    uv run airline-delays predict --render            # results.md from the JSON, no flight table
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any

from airline_delays import paths
from airline_delays.prediction import dataset as ds
from airline_delays.prediction import evaluate as ev
from airline_delays.prediction import leakage as lk
from airline_delays.prediction import split as sp
from airline_delays.prediction import train as tx

REPO_ROOT = paths.REPO_ROOT
REPORT_DIR = REPO_ROOT / "reports" / "prediction"

READING_A_NAME = "rolling_reading_A.json"
"""The rolling-origin run made before ADR-0017, kept for the sensitivity block.

Reading A treated an empty actual time as unknown, so a pre-2010 target existed
only for the flights that had an *occurrence* and 75-94% of them were late. The
file is a copy of that run's `rolling.json`, not a re-estimate: the models are
not retrained under a superseded reading, and the block says which numbers are
comparable (the 2010-2013 folds, where the two readings coincide) and which are
not (2006-2009, where the population itself changes).
"""

BEFORE_ADR_0035_NAME = "rolling_before_adr_0035.json"
"""The rolling-origin run that ADR-0035 replaced: a copy of its `rolling.json`, not a re-estimate.

The ladder of model complexity, its diagnostics, the comparison of libraries, the search and the
two checks before the adoption were read against that run. They read this copy, so that writing
one of their reports again cannot set the new run in the place of the old one.
"""

CALIBRATION_NAME = "calibration.json"
LEAKAGE_NAME = "leakage.json"

MAIN_TARGET = "late15_arr"
FIXED_TARGETS: tuple[str, ...] = ("late15_arr", "late30_arr", "late15_dep", "cancelled")
TARGET_LABEL: dict[str, str] = {
    "late15_arr": "arrival more than 15 minutes late",
    "late30_arr": "arrival more than 30 minutes late",
    "late15_dep": "departure more than 15 minutes late",
    "cancelled": "flight cancelled",
}
UNFILTERED_TARGETS: frozenset[str] = frozenset({"cancelled"})
"""Targets defined on every scheduled row, so no ADR-0012 exclusion applies."""

HORIZON_NAMES: dict[str, str] = {"D-1": "day ahead", "H-1": "inbound delay known"}
"""What a page calls each horizon (ADR-0026).

The keys are the strings stored under `reports/prediction/`; they do not change. The second
horizon is named for what the model knows, the realised delay of the inbound leg, and not for a
clock: that leg had rarely landed one hour before departure.
"""
DAY, KNOWN = HORIZON_NAMES["D-1"], HORIZON_NAMES["H-1"]

RECORDED_ARRIVALS_FROM = 2010
"""First year of the layout that records the actual arrival of every flight.

Before it, an actual time exists only where an alteration bulletin was filed (ADR-0017), so the
share of inbound legs landed one hour before departure is printed for these years apart.
"""


def dataset_beside(rolling: Path) -> Path:
    """The accounting written with a rolling run, kept under the same ending as the run."""
    return Path(rolling).with_name(Path(rolling).name.replace("rolling", "dataset", 1))


# --------------------------------------------------------------------- one fold


def run_fold(
    fold: sp.Fold,
    *,
    target: str,
    horizons: tuple[str, ...],
    dataset_dir: Path,
    learner: str,
    sample_rate: float,
    jobs: int,
    calibrate: bool,
    keep_models: bool = False,
) -> dict[str, Any]:
    """Train, score and describe one fold, for every horizon asked for."""
    started = time.time()
    require = target not in UNFILTERED_TARGETS
    frames = {
        part: sp.load_years(
            years,
            target,
            ds.FEATURES_H1,
            dataset_dir=dataset_dir,
            extra=("prev_leg",),
            sample_rate=sample_rate if part == "train" else 1.0,
            require_target=require,
        )
        for part, years in (
            ("train", fold.train_years),
            ("valid", (fold.valid_year,)),
            ("test", fold.test_years),
        )
    }
    train_frame, valid_frame, test_frame = ds.align_categories(
        [frames["train"], frames["valid"], frames["test"]]
    )
    y_test = test_frame[target].to_numpy(dtype="float64")
    linked = (test_frame["prev_leg"] == 1).to_numpy()
    base_rate_train = float(train_frame[target].mean())
    entry: dict[str, Any] = {
        **fold.as_dict(),
        "target": target,
        "n_train": len(train_frame),
        "n_valid": len(valid_frame),
        "n_test": len(test_frame),
        "base_rate_train": base_rate_train,
        "base_rate_test": float(y_test.mean()),
        "linked_share_test": float(linked.mean()),
        "sample_rate": sample_rate,
        "models": {},
        "linked_subset": {},
        "calibration": {},
        "params": {},
    }
    fitted: dict[str, tx.Fitted] = {}
    for horizon in horizons:
        model = tx.train(
            train_frame,
            valid_frame,
            horizon=horizon,
            target=target,
            learner=learner,
            params=tx.settings_for(target, horizon),
            n_jobs=jobs,
        )
        predicted = model.predict(test_frame)
        entry["models"][horizon] = {
            **model.as_dict(),
            **ev.binary_metrics(y_test, predicted),
        }
        entry["params"][horizon] = _reported(model.params)
        entry["linked_subset"][horizon] = ev.binary_metrics(y_test[linked], predicted[linked])
        if calibrate:
            entry["calibration"][horizon] = ev.calibration_table(y_test, predicted)
        fitted[horizon] = model
        print(
            f"  {fold.name} {target} {horizon}: "
            f"AUC {_show(entry['models'][horizon]['auc'])} "
            f"PR {_show(entry['models'][horizon]['pr_auc'])} "
            f"Brier {_show(entry['models'][horizon]['brier'])} "
            f"({model.seconds:.0f}s, {model.best_iteration} trees)",
            flush=True,
        )
    baselines = ev.naive_predictions(test_frame, base_rate_train)
    entry["baselines"] = {
        name: {
            **ev.binary_metrics(y_test, values),
            "linked_subset": ev.binary_metrics(y_test[linked], values[linked]),
        }
        for name, values in baselines.items()
    }
    entry["seconds"] = round(time.time() - started, 1)
    if keep_models:
        entry["_fitted"] = fitted
        entry["_test"] = test_frame
    return entry


def _show(value: float | None) -> str:
    return "   n/a" if value is None else f"{value:.4f}"


# ------------------------------------------------------------------------- run


def run(
    *,
    dataset_dir: Path = ds.DATASET_DIR,
    out_dir: Path = REPORT_DIR,
    test_years: tuple[int, ...] = sp.ROLLING_TEST_YEARS,
    horizons: tuple[str, ...] = ("D-1", "H-1"),
    learner: str = "xgboost",
    sample_rate: float = 1.0,
    jobs: int = 8,
    skip_fixed: bool = False,
    permutation: bool = True,
) -> dict[str, Any]:
    """The whole evaluation, written to `out_dir`."""
    started = time.time()
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = _dataset_manifest(dataset_dir)
    _write(out_dir / "dataset.json", manifest)
    _write(out_dir / LEAKAGE_NAME, _leakage(dataset_dir, manifest))

    folds = sp.rolling_origin(test_years=test_years)
    rolling: list[dict[str, Any]] = []
    last_models: dict[str, tx.Fitted] = {}
    last_test = None
    for position, fold in enumerate(folds):
        keep = permutation and position == len(folds) - 1
        entry = run_fold(
            fold,
            target=MAIN_TARGET,
            horizons=horizons,
            dataset_dir=dataset_dir,
            learner=learner,
            sample_rate=sample_rate,
            jobs=jobs,
            calibrate=True,
            keep_models=keep,
        )
        if keep:
            last_models = entry.pop("_fitted")
            last_test = entry.pop("_test")
        rolling.append(entry)
    calibration = {entry["name"]: entry.pop("calibration") for entry in rolling}
    params = [entry.pop("params") for entry in rolling]
    if any(other != params[0] for other in params):
        raise RuntimeError(f"the settings differ between folds: {params}")
    rolling_doc = {
        "meta": _meta(learner, sample_rate, horizons, params[0], started),
        "target": MAIN_TARGET,
        "target_label": TARGET_LABEL[MAIN_TARGET],
        "folds": rolling,
    }
    _write(out_dir / "rolling.json", rolling_doc)
    _write(out_dir / CALIBRATION_NAME, calibration)

    importance: dict[str, Any] = {}
    if permutation and last_models and last_test is not None:
        for horizon, model in last_models.items():
            importance[horizon] = ev.permutation_importance(model, last_test, MAIN_TARGET)
            print(f"  permutation importance {horizon}: {len(importance[horizon])} features")
        _write(
            out_dir / "importance.json",
            {
                "fold": folds[-1].name,
                "target": MAIN_TARGET,
                "repeats": ev.PERMUTATION_REPEATS,
                "sample": min(ev.PERMUTATION_SAMPLE, len(last_test)),
                "horizons": importance,
            },
        )

    fixed_doc: dict[str, Any] = {}
    if not skip_fixed:
        fold = sp.fixed_split()
        entries = [
            run_fold(
                fold,
                target=target,
                horizons=horizons,
                dataset_dir=dataset_dir,
                learner=learner,
                sample_rate=sample_rate,
                jobs=jobs,
                calibrate=False,
            )
            for target in FIXED_TARGETS
        ]
        for entry in entries:
            entry.pop("calibration", None)
        fixed_doc = {
            "meta": _meta(
                learner,
                sample_rate,
                horizons,
                {entry["target"]: entry.pop("params") for entry in entries},
                started,
            ),
            "labels": TARGET_LABEL,
            "folds": entries,
        }
        _write(out_dir / "fixed.json", fixed_doc)

    # dataset.json is written twice on purpose: once up front, so leakage.json
    # and an interrupted run still have the manifest, and once here with the
    # canonical accounting block and the measured total runtime (M-2/M-3/M-4).
    manifest = dict(manifest)
    manifest["accounting"] = accounting(dataset_dir, manifest)
    manifest["runtime"] = runtime(started, rolling_doc, fixed_doc, manifest)
    _write(out_dir / "dataset.json", manifest)

    markdown = write_markdown(rolling_doc, fixed_doc, importance, manifest, out_dir)
    print(f"\nprediction: {markdown} ({time.time() - started:.0f}s)")
    return {
        "rolling": rolling_doc,
        "fixed": fixed_doc,
        "importance": importance,
        "dataset": manifest,
    }


def report_only(dataset_dir: Path, out_dir: Path) -> dict[str, Any]:
    """Rebuild `dataset.json` and `results.md` from artefacts already on disk.

    Everything in those two files is a pure function of the flight table and of
    the committed `rolling.json` / `fixed.json` / `importance.json`, so the
    accounting block and the report can be regenerated without refitting 24
    models. The runtime is read back from the run that produced the artefacts,
    not re-measured: a rewrite of the report must not restate the wall time of
    the rewrite.
    """
    out_dir = Path(out_dir)
    manifest = _dataset_manifest(dataset_dir)
    rolling_doc = json.loads((out_dir / "rolling.json").read_text(encoding="utf-8"))
    fixed_doc = json.loads((out_dir / "fixed.json").read_text(encoding="utf-8"))
    importance_path = out_dir / "importance.json"
    importance = (
        json.loads(importance_path.read_text(encoding="utf-8")).get("horizons", {})
        if importance_path.exists()
        else {}
    )
    previous = json.loads((out_dir / "dataset.json").read_text(encoding="utf-8"))
    manifest["accounting"] = accounting(dataset_dir, manifest)
    elapsed = [
        float(doc["meta"]["seconds"])
        for doc in (rolling_doc, fixed_doc)
        if isinstance(doc.get("meta", {}).get("seconds"), int | float)
    ]
    manifest["runtime"] = {
        **runtime(time.time(), rolling_doc, fixed_doc, manifest),
        "total_seconds": max(elapsed)
        if elapsed
        else previous.get("runtime", {}).get("total_seconds"),
        "measured_by": (
            "the run that produced rolling.json and fixed.json, read back from the "
            "last `meta.seconds` those artefacts carry, not re-measured here"
        ),
    }
    _write(out_dir / "dataset.json", manifest)
    markdown = write_markdown(rolling_doc, fixed_doc, importance, manifest, out_dir)
    print(f"report-only: {markdown} (nothing refitted)")
    return {"dataset": manifest, "markdown": markdown}


def render(out_dir: Path = REPORT_DIR) -> Path:
    """Rebuild `results.md` from the JSON already in `out_dir`, and from nothing else.

    `results.md` is a pure function of `rolling.json`, `fixed.json`,
    `importance.json`, `dataset.json`, `calibration.json`, `leakage.json` and
    the preserved reading-A run. `report_only` also recounts the flight table,
    which lives in `data/derived/` and is not in git; this does not, so the
    page can be rebuilt, and tested for staleness, on a fresh clone.
    """
    out_dir = Path(out_dir)

    def load(name: str) -> dict[str, Any]:
        return json.loads((out_dir / name).read_text(encoding="utf-8"))

    importance_path = out_dir / "importance.json"
    importance = load("importance.json").get("horizons", {}) if importance_path.exists() else {}
    return write_markdown(
        load("rolling.json"), load("fixed.json"), importance, load("dataset.json"), out_dir
    )


def _reported(params: dict[str, Any]) -> dict[str, Any]:
    """The settings of a fit as `meta.params` keeps them."""
    left_out = {"objective", "eval_metric", "n_jobs"}
    return {key: value for key, value in params.items() if key not in left_out}


def _meta(
    learner: str,
    sample_rate: float,
    horizons: tuple[str, ...],
    params: dict[str, Any],
    started: float,
) -> dict[str, Any]:
    """The conditions of a run.

    `params` is what the fits really used: by horizon in the rolling origin, and by target and then
    by horizon in the fixed split.
    """
    from airline_delays import staging as staging_mod

    return {
        "learner": learner,
        "sample_rate": sample_rate,
        "horizons": list(horizons),
        "horizon_labels": tx.HORIZON_LABEL,
        "params": params,
        "early_stopping_rounds": tx.EARLY_STOPPING_ROUNDS,
        "git_commit": staging_mod.git_commit(REPO_ROOT, short=True),
        "tool_versions": staging_mod.tool_versions(),
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "seconds": round(time.time() - started, 1),
    }


def _dataset_manifest(dataset_dir: Path) -> dict[str, Any]:
    path = Path(dataset_dir) / "manifest.json"
    if not path.exists():
        raise FileNotFoundError(f"{path} is missing; run `just predict` or `--rebuild`")
    return json.loads(path.read_text(encoding="utf-8"))


ACCOUNTING_COLUMNS: tuple[str, ...] = (
    "year",
    "class",
    "is_realized",
    "has_arr_actual",
    "actual_time_suspect",
    "on_time_no_bav",
    "late15_arr",
)


def accounting(dataset_dir: Path, manifest: dict[str, Any]) -> dict[str, Any]:
    """The one place the ADR-0017 population is counted (audit 2026-09-05, M-2/M-3).

    Before this block the same 2000-2013 universe was counted in two artefacts
    that disagreed by 24 flights, and `results.md` printed a column headed
    "out of scope" that actually held *out-of-scope flights with no actual
    arrival time*, so a reader following the README's own citation found a
    53,180-flight contradiction that was really two different quantities with
    one label. Every count below comes from the dataset the models are fitted
    on, read here and nowhere else; `results.md` and `README.md` quote this
    block and nothing else.

    Nothing is redefined. `on_time_no_bav` is the flag the build writes
    (`src/airline_delays/prediction/dataset.py`, reading B: realised, pre-2010, carrier class in
    `BAV_CLASSES`, and **either** actual time absent); the null-arrival counts
    beside it are the narrower "no actual *arrival* time", which is why the two
    differ by the handful of flights that reported an arrival but no departure.
    Both are printed rather than reconciled into one number.
    """
    import pandas as pd

    scope_classes = list(ds.BAV_CLASSES)
    rows: list[dict[str, Any]] = []
    dropped = {
        int(entry["year"]): int(entry["dropped_no_schedule"]) for entry in manifest["by_year"]
    }
    universe = {int(entry["year"]): int(entry["universe_rows"]) for entry in manifest["by_year"]}
    for year in (int(entry["year"]) for entry in manifest["by_year"]):
        frame = pd.read_parquet(
            Path(dataset_dir) / f"year={year}" / "part-0.parquet",
            columns=list(ACCOUNTING_COLUMNS),
        )
        realised = frame["is_realized"]
        in_scope = (frame["year"] <= ds.BAV_LAST_LEGACY_YEAR) & frame["class"].isin(scope_classes)
        suspect = frame["actual_time_suspect"]
        target = frame["late15_arr"].notna()
        no_arr = ~frame["has_arr_actual"]
        applies = year <= ds.BAV_LAST_LEGACY_YEAR
        rows.append(
            {
                "year": year,
                "scheduled": len(frame),
                "scheduled_in_universe": universe[year],
                "dropped_no_schedule": dropped[year],
                "realised": int(realised.sum()),
                "bav_scope_applies": applies,
                "realised_in_scope": int((realised & in_scope).sum()) if applies else None,
                "realised_out_of_scope": int((realised & ~in_scope).sum()) if applies else None,
                "realised_no_arr_actual_in_scope": int((realised & in_scope & no_arr).sum())
                if applies
                else None,
                "realised_no_arr_actual_out_of_scope": int((realised & ~in_scope & no_arr).sum()),
                "on_time_no_bav": int(frame["on_time_no_bav"].sum()),
                "actual_time_suspect": int((realised & suspect).sum()),
                "targets_available": int(target.sum()),
                "excluded": {
                    "not_realised": int((~realised).sum()),
                    "suspect_actual_time": int((realised & suspect).sum()),
                    "no_readable_arrival": int((realised & ~target & ~suspect).sum()),
                },
            }
        )

    def total(key: str, years: range) -> int:
        return sum(int(row[key] or 0) for row in rows if row["year"] in years)

    legacy = range(2000, ds.BAV_LAST_LEGACY_YEAR + 1)
    in_scope_realised = total("realised_in_scope", legacy)
    out_scope_realised = total("realised_out_of_scope", legacy)
    in_scope_null = total("realised_no_arr_actual_in_scope", legacy)
    out_scope_null = total("realised_no_arr_actual_out_of_scope", legacy)
    return {
        "definition": (
            "Counted once, from the dataset the models are fitted on "
            "(data/derived/ml). Reading B (ADR-0017) applies to realised "
            f"flights before {ds.BAV_LAST_LEGACY_YEAR + 1} whose groups.csv class is "
            f"{', '.join(scope_classes)}; outside that scope an empty actual time "
            "stays unknown."
        ),
        "bav_last_legacy_year": ds.BAV_LAST_LEGACY_YEAR,
        "bav_classes": scope_classes,
        "by_year": rows,
        "legacy_window": {
            "years": [legacy.start, legacy.stop - 1],
            "scheduled": total("scheduled", legacy),
            "realised": in_scope_realised + out_scope_realised,
            "realised_in_scope": in_scope_realised,
            "realised_out_of_scope": out_scope_realised,
            "realised_no_arr_actual_in_scope": in_scope_null,
            "realised_no_arr_actual_out_of_scope": out_scope_null,
            "null_arrival_rate_in_scope": in_scope_null / in_scope_realised
            if in_scope_realised
            else None,
            "null_arrival_rate_out_of_scope": out_scope_null / out_scope_realised
            if out_scope_realised
            else None,
            "on_time_no_bav": total("on_time_no_bav", legacy),
            "actual_time_suspect": total("actual_time_suspect", legacy),
            "targets_available": total("targets_available", legacy),
        },
        "reconciliation": {
            "against": "reports/prediction/null_actual_by_carrier.csv",
            "dropped_no_schedule": total("dropped_no_schedule", legacy),
            "note": (
                "null_actual_by_carrier.csv counts the *staged* universe; this block "
                "counts the flight table built from it, which drops the flights whose "
                "schedule is unusable (a pre-departure feature set needs a scheduled "
                "departure and arrival). That is the whole difference: the CSV reports "
                "24 more realised flights over 2000-2009. `on_time_no_bav` is also "
                "wider than the null-arrival counts beside it (it flags a missing "
                "actual arrival *or* departure), so the two are printed separately "
                "rather than reconciled."
            ),
        },
    }


def runtime(
    started: float, rolling: dict[str, Any], fixed: dict[str, Any], manifest: dict[str, Any]
) -> dict[str, Any]:
    """Total wall time of the prediction phase, and what is inside it.

    The README used to cite a runtime that appeared in no artefact (audit
    2026-09-05, M-4). It exists now, and it says explicitly that the total is
    elapsed wall time, not the sum of the model fits: permutation importance,
    calibration and I/O sit inside it and are not separately instrumented.
    """

    def folds(doc: dict[str, Any]) -> float:
        return round(sum(float(f.get("seconds") or 0.0) for f in doc.get("folds", [])), 1)

    return {
        "total_seconds": round(time.time() - started, 1),
        "dataset_build_seconds": manifest.get("seconds"),
        "rolling_elapsed_seconds": (rolling.get("meta") or {}).get("seconds"),
        "rolling_fold_seconds": folds(rolling),
        "fixed_fold_seconds": folds(fixed),
        "note": (
            "total_seconds is elapsed wall time for `uv run airline-delays predict`, "
            "measured by src/airline_delays/prediction/run.py itself; it exceeds the sum of the fold fits "
            "because permutation importance, calibration and I/O are inside it "
            "and are not separately timed. dataset_build_seconds is the separate "
            "`--rebuild` step recorded in data/derived/ml/manifest.json."
        ),
    }


def _leakage(dataset_dir: Path, manifest: dict[str, Any]) -> dict[str, Any]:
    """Run the leakage and integrity checks against the real dataset, not only the fixture.

    Two years, the build's first and its last: the first because the busy-hour
    check asks that a window which has not opened yet be empty, the last because
    it is the year the headline fold predicts. Everything in between is the same
    code path over the same joins. The flight-number window of a January reaches
    into the year before, so the monthly counts cover that year too.
    """
    import pandas as pd

    from airline_delays import fact as fact_mod
    from airline_delays import staging as staging_mod

    years = (int(manifest["by_year"][0]["year"]), int(manifest["by_year"][-1]["year"]))
    frame = ds.read_dataset(dataset_dir, years=years)
    fact = pd.read_parquet(ds.FACT_PATH)
    # The staged rows of those *calendar years*, not of those directories
    # (ADR-0016): the movement recount has to see exactly the rows the dataset
    # saw, or a leg scheduled for 1 January and filed in the December file
    # shows up as a disagreement the pipeline does not have.
    con = staging_mod.connect()
    try:
        staged = pd.concat(
            [
                con.execute(
                    "SELECT origin_icao, dest_icao, sched_dep, sched_arr FROM "
                    + fact_mod.year_source_sql(ds.STAGED_DIR, year)
                ).df()
                for year in years
            ],
            ignore_index=True,
        )
        built = {int(entry["year"]) for entry in manifest["by_year"]}
        wanted = tuple(sorted(built & {year - back for year in years for back in (0, 1)}))
        flight_months = ds.flight_number_months(con, ds.STAGED_DIR, wanted)
    finally:
        con.close()
    checks = lk.run_all(frame, fact, staged, flight_months)
    lk.assert_all(checks)
    return {"years": list(years), "rows": len(frame), "checks": lk.as_records(checks)}


def _write(path: Path, payload: Any) -> Path:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


# -------------------------------------------------------------------- markdown


def write_markdown(
    rolling: dict[str, Any],
    fixed: dict[str, Any],
    importance: dict[str, Any],
    manifest: dict[str, Any],
    out_dir: Path,
) -> Path:
    """`results.md`: the same numbers as the JSON, in a table a human reads."""
    lines: list[str] = [
        "# Flight-level delay prediction - results",
        "",
        (
            f"Generated by `airline-delays predict` ({rolling['meta']['generated_at']}, "
            f"commit `{rolling['meta']['git_commit']}`). Target: "
            f"`{rolling['target']}` ({rolling['target_label']})."
        ),
        "",
        *_horizons_block(manifest),
        "",
        "## Rolling origin (headline, ADR-0009)",
        "",
        "Train up to `y-2`, early-stop on `y-1`, test on `y`. `base` is the share of",
        "test rows that are positive; the two baselines are the previous month's",
        "prevalence for the route and for the airline group (ADR-0009).",
        "",
        (
            f"| test year | n test | base | {DAY} AUC | {DAY} PR | {DAY} Brier | {KNOWN} AUC |"
            f" {KNOWN} PR | {KNOWN} Brier | route AUC | route Brier | group AUC | group Brier |"
        ),
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for entry in rolling["folds"]:
        d1 = entry["models"].get("D-1", {})
        h1 = entry["models"].get("H-1", {})
        route = entry["baselines"]["route_prevalence_l1"]
        group = entry["baselines"]["group_prevalence_l1"]
        lines.append(
            f"| {entry['test_years'][0]} | {entry['n_test']:,d} | "
            f"{_num(entry['base_rate_test'], 3)} | "
            f"{_num(d1.get('auc'))} | {_num(d1.get('pr_auc'))} | {_num(d1.get('brier'))} | "
            f"{_num(h1.get('auc'))} | {_num(h1.get('pr_auc'))} | {_num(h1.get('brier'))} | "
            f"{_num(route.get('auc'))} | {_num(route.get('brier'))} | "
            f"{_num(group.get('auc'))} | {_num(group.get('brier'))} |"
        )
    lines += [
        "",
        "### On the subset with a linked inbound leg",
        "",
        "The second horizon only says anything where the inbound leg exists. Both",
        "horizons are re-scored on exactly those rows, so the difference is the",
        "horizon and not the population.",
        "",
        (
            f"| test year | linked share | n linked | {DAY} AUC | {KNOWN} AUC |"
            f" {DAY} Brier | {KNOWN} Brier |"
        ),
        "|---|---|---|---|---|---|---|",
    ]
    for entry in rolling["folds"]:
        d1 = entry["linked_subset"].get("D-1", {})
        h1 = entry["linked_subset"].get("H-1", {})
        lines.append(
            f"| {entry['test_years'][0]} | {_num(entry['linked_share_test'], 3)} | "
            f"{d1.get('n', 0):,d} | {_num(d1.get('auc'))} | {_num(h1.get('auc'))} | "
            f"{_num(d1.get('brier'))} | {_num(h1.get('brier'))} |"
        )
    if fixed:
        lines += [
            "",
            "## Fixed split (illustrative)",
            "",
            "Train 2002-2010, validate 2011, test 2012-2013.",
            "",
            (
                f"| target | n test | base | {DAY} AUC | {DAY} PR | {DAY} Brier | {KNOWN} AUC |"
                f" {KNOWN} PR | {KNOWN} Brier |"
            ),
            "|---|---|---|---|---|---|---|---|---|",
        ]
        for entry in fixed["folds"]:
            d1 = entry["models"].get("D-1", {})
            h1 = entry["models"].get("H-1", {})
            lines.append(
                f"| `{entry['target']}` | {entry['n_test']:,d} | "
                f"{_num(entry['base_rate_test'], 3)} | "
                f"{_num(d1.get('auc'))} | {_num(d1.get('pr_auc'))} | {_num(d1.get('brier'))} | "
                f"{_num(h1.get('auc'))} | {_num(h1.get('pr_auc'))} | {_num(h1.get('brier'))} |"
            )
    repeats, sample = _importance_design(out_dir)
    for horizon, rows in importance.items():
        lines += [
            "",
            (
                f"## Permutation importance, {rolling['folds'][-1]['name']}, "
                f"{HORIZON_NAMES.get(horizon, horizon)} (`{horizon}`)"
            ),
            "",
            f"Drop in test AUC when the column is shuffled, mean of {repeats} repeats"
            + (f" on a sample of {sample:,d} test rows." if sample else "."),
            "`total gain` is the loss reduction of the splits that use the column. Gain",
            "rewards a column the trees use; permutation rewards a column the metric",
            "depends on, so the two rankings can differ.",
            "",
            "| feature | AUC drop | sd | total gain |",
            "|---|---|---|---|",
        ]
        for row in rows[:15]:
            lines.append(
                f"| `{row['feature']}` | {_num(row['auc_drop'], 4)} | "
                f"{_num(row['auc_drop_sd'], 4)} | {row['total_gain']:,.0f} |"
            )
    lines += _calibration_block(rolling, out_dir)
    lines += _reading_sensitivity(rolling, out_dir)
    lines += _leakage_block(rolling, out_dir)
    lines += _model_block(rolling, fixed)
    lines += _accounting_block(manifest)
    lines += [
        "",
        "## Base rates and linkage, by year",
        "",
        "`late15 rate` is the share of the year's *available targets* that arrive more",
        "than 15 minutes late; `cancelled rate` is over every scheduled flight.",
        "`linked` is the share of scheduled flights with an inbound leg, and",
        "`prev known` the share of those whose inbound arrival is readable: what the",
        "second horizon has to work with. `landed 1 h before` is the share of those",
        "readable arrivals that happened at least one hour before this flight's",
        "scheduled departure (`prev_arr_known_h1_share`). It is the share of cases in",
        "which the inbound delay could be known one hour ahead; in the others the",
        "inbound leg was still to land. The gain of the second horizon is therefore a",
        "bound on what this feature adds in this model, not the score of a forecast",
        "made one hour before departure (ADR-0026).",
        "",
        "| year | late15 rate | cancelled rate | linked | prev known | landed 1 h before |",
        "|---|---|---|---|---|---|",
    ]
    for row in manifest["by_year"]:
        lines.append(
            f"| {row['year']} | {_num(row['late15_arr_rate'], 3)} | "
            f"{_num(row['cancelled_rate'], 3)} | {_num(row['prev_leg_share'], 3)} | "
            f"{_num(row.get('prev_arr_known_share'), 3)} | "
            f"{_num(row.get('prev_arr_known_h1_share'), 3)} |"
        )
    lines.append("")
    path = Path(out_dir) / "results.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def _share_range(rows: list[dict[str, Any]], first_year: int) -> str:
    """Lowest and highest yearly share of inbound legs landed one hour before, as percentages."""
    shares = [
        row["prev_arr_known_h1_share"]
        for row in rows
        if row["year"] >= first_year and row.get("prev_arr_known_h1_share") is not None
    ]
    return f"{100 * min(shares):.1f}% to {100 * max(shares):.1f}%" if shares else "n/a"


def _horizons_block(manifest: dict[str, Any]) -> list[str]:
    """What the page calls each horizon, the stored key, and how often the second was in time.

    ADR-0026: the second horizon is named for what the model knows; the share of inbound legs
    that had landed one hour before departure is printed beside it, for the whole period and
    for 2010-2013 apart, because the readable arrivals of the earlier layout come from
    alteration bulletins.
    """
    rows = manifest.get("by_year", [])
    years = [row["year"] for row in rows]
    first, last = (min(years), max(years)) if years else ("n/a", "n/a")
    whole, recorded = _share_range(rows, 0), _share_range(rows, RECORDED_ARRIVALS_FROM)
    return [
        "## The two horizons",
        "",
        f"**{DAY.capitalize()}** (key `D-1` in the files of this directory): what is known on",
        "the day before the flight.",
        "",
        f"**{KNOWN.capitalize()}** (key `H-1`): the same, plus the realised delay of the",
        "inbound leg. The name says what the model knows, not when it knows it. Among the",
        "linked flights with a readable inbound arrival, that leg had landed one hour before",
        f"departure in {whole} of them, by year, over {first}-{last}, and in {recorded}",
        f"over {RECORDED_ARRIVALS_FROM}-{last}, the years in which the arrival is recorded for",
        "every flight and not only in alteration bulletins. The gain of this horizon is a",
        "bound on what the inbound delay adds in this model. It is not the score of a",
        "forecast made one hour before departure (ADR-0026).",
    ]


def _accounting_block(manifest: dict[str, Any]) -> list[str]:
    """Render `dataset.json`'s `accounting` block, and only it.

    Every population count in this report and in `README.md` comes from here,
    under the same headers, so the two cannot drift. If the block is missing
    the report says so instead of recomputing anything.
    """
    block = manifest.get("accounting")
    if not block:
        return [
            "",
            "## Dataset (ADR-0017 accounting)",
            "",
            "_Not available: rerun `uv run airline-delays predict --report-only` to write the",
            "`accounting` block into `reports/prediction/dataset.json`._",
        ]
    window = block["legacy_window"]
    lines = [
        "",
        "## Dataset (ADR-0017 accounting)",
        "",
        "The canonical population count. Everything here is read from the flight",
        "table the models are fitted on and written by `src/airline_delays/prediction/run.py` into",
        "`reports/prediction/dataset.json` (`accounting`); `README.md` quotes",
        "this block and computes nothing of its own.",
        "",
        "`targets available` are the realised flights whose arrival outcome is",
        "readable: an actual arrival time or (before 2010, for a carrier whose",
        "`groups.csv` class is FSC, LCC or regional) an empty one, which under IAC",
        "1504 means no alteration was reported. `realised out of scope` are *all*",
        "realised flights the rule does not cover (`other` and unlabelled carriers,",
        "mostly foreign operators and the non-operating side of a code-share),",
        "whether or not their actual time is empty: the column that used to be",
        "mislabelled. `no alteration` is the `on_time_no_bav` flag, which is wider",
        "than a missing *arrival*: it flags a missing actual arrival **or**",
        "departure. `suspect` is the ADR-0015 exclusion, an actual timestamp a whole",
        "day or more from the schedule.",
        "",
        (
            "| year | scheduled | realised | realised in scope | realised out of scope |"
            " no alteration | suspect | targets available | no readable arrival |"
        ),
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for row in block["by_year"]:
        in_scope = (
            f"{row['realised_in_scope']:,d}" if row["realised_in_scope"] is not None else "n/a"
        )
        out_scope = (
            f"{row['realised_out_of_scope']:,d}"
            if row["realised_out_of_scope"] is not None
            else "n/a"
        )
        lines.append(
            f"| {row['year']} | {row['scheduled']:,d} | {row['realised']:,d} | "
            f"{in_scope} | {out_scope} | {row['on_time_no_bav']:,d} | "
            f"{row['actual_time_suspect']:,d} | {row['targets_available']:,d} | "
            f"{row['excluded']['no_readable_arrival']:,d} |"
        )
    lines += [
        "",
        (
            f"**{window['years'][0]}-{window['years'][1]}, the legacy layout.** "
            f"{window['realised']:,d} realised flights: {window['realised_in_scope']:,d} in "
            f"scope and {window['realised_out_of_scope']:,d} out of it. The share with no "
            f"actual arrival time is "
            f"{_percent(window['null_arrival_rate_in_scope'])} in scope against "
            f"{_percent(window['null_arrival_rate_out_of_scope'])} out of it "
            f"({window['realised_no_arr_actual_in_scope']:,d} and "
            f"{window['realised_no_arr_actual_out_of_scope']:,d} flights), the asymmetry "
            "ADR-0017 rests on. Reading B reads that empty field as a reported zero on "
            f"{window['on_time_no_bav']:,d} in-scope flights (the `on_time_no_bav` flag, "
            "arrival **or** departure missing) and leaves the "
            f"{window['realised_no_arr_actual_out_of_scope']:,d} out-of-scope ones unknown."
        ),
        "",
        (f"Against `{block['reconciliation']['against']}`: {block['reconciliation']['note']}"),
    ]
    return lines


def _importance_design(out_dir: Path) -> tuple[int, int | None]:
    """Repeats and sample size of the permutation importance, as the run recorded them."""
    path = Path(out_dir) / "importance.json"
    doc = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    return int(doc.get("repeats", ev.PERMUTATION_REPEATS)), doc.get("sample")


def _model_block(rolling: dict[str, Any], fixed: dict[str, Any]) -> list[str]:
    """The learner and its settings: one column for each horizon, one for the other targets."""
    meta = rolling["meta"]
    columns = {HORIZON_NAMES[horizon]: params for horizon, params in meta["params"].items()}
    others = {
        json.dumps(params, sort_keys=True): params
        for target, by_horizon in ((fixed.get("meta") or {}).get("params") or {}).items()
        if target != MAIN_TARGET
        for params in by_horizon.values()
    }
    if len(others) > 1:
        raise ValueError("the other targets of the fixed split do not share one setting")
    if others:
        columns["the other targets"] = next(iter(others.values()))
    names = list(dict.fromkeys(name for params in columns.values() for name in params))
    lines = [
        "",
        "## Learner and hyperparameters",
        "",
        f"`{meta['learner']}`, the same values in every fold. For `{MAIN_TARGET}` there is one",
        "setting for each horizon, chosen by a search on the years 2002 to 2005 and adopted by",
        "ADR-0035. The other targets of the fixed split keep the settings before that decision,",
        "because the search did not read them. Training stops after",
        f"{meta['early_stopping_rounds']} rounds without improvement on the validation year.",
        "",
        f"| parameter | {' | '.join(columns)} |",
        "|---|" + "---|" * len(columns),
    ]
    for name in names:
        cells = (params.get(name, "library default") for params in columns.values())
        lines.append(f"| `{name}` | {' | '.join(str(cell) for cell in cells)} |")
    return lines


def _calibration_block(rolling: dict[str, Any], out_dir: Path) -> list[str]:
    """Predicted probability against observed frequency, in every rolling fold.

    Read from `calibration.json`: one line per fold and horizon first, then the ten
    bins of each fold, so no year stands for the others.
    """
    path = Path(out_dir) / CALIBRATION_NAME
    if not path.exists():
        return []
    stored = json.loads(path.read_text(encoding="utf-8"))
    folds = [entry for entry in rolling["folds"] if stored.get(entry["name"], {}).get("D-1")]
    if not folds:
        return []
    lines = [
        "",
        "## Calibration, every fold",
        "",
        "Mean predicted probability against the observed share of late flights, by test",
        "year. `gap` is observed minus predicted, in percentage points: positive where the",
        "model expected fewer late flights than there were. `bin gap` is the mean absolute",
        "gap over the ten bins of the predicted probability, weighted by their flights.",
        "`late in training` is the share of late flights in the years the trees were fitted on.",
        "",
        (
            f"| test year | late in training | observed | {DAY} predicted | {DAY} gap |"
            f" {DAY} bin gap | {KNOWN} predicted | {KNOWN} gap | {KNOWN} bin gap |"
        ),
        "|---|---|---|---|---|---|---|---|---|",
    ]
    day_ahead: dict[int, dict[str, Any]] = {}
    for entry in folds:
        year = entry["test_years"][0]
        cells = []
        for horizon in HORIZON_NAMES:
            rows = stored[entry["name"]].get(horizon)
            if not rows:
                cells.append("n/a | n/a | n/a")
                continue
            whole = ev.calibration_summary(rows)
            if horizon == "D-1":
                day_ahead[year] = whole
            cells.append(
                f"{_num(whole['mean_predicted'], 3)} | {100 * whole['gap']:+.1f} | "
                f"{100 * whole['mean_absolute_bin_gap']:.1f}"
            )
        lines.append(
            f"| {year} | {_num(entry['base_rate_train'], 3)} | "
            f"{_num(day_ahead[year]['observed'], 3)} | {' | '.join(cells)} |"
        )
    widest = max(day_ahead, key=lambda year: abs(day_ahead[year]["gap"]))
    closest = min(day_ahead, key=lambda year: abs(day_ahead[year]["gap"]))
    under = [str(year) for year, whole in day_ahead.items() if whole["gap"] > 0]
    over = [str(year) for year, whole in day_ahead.items() if whole["gap"] <= 0]
    lines += [
        "",
        (
            f"The {DAY} model expected too few late flights in {', '.join(under) or 'no year'} "
            f"and too many in {', '.join(over) or 'no year'}. The widest gap is in {widest}: "
            f"{_num(day_ahead[widest]['mean_predicted'], 3)} predicted, "
            f"{_num(day_ahead[widest]['observed'], 3)} observed. The narrowest is in {closest}: "
            f"{_num(day_ahead[closest]['mean_predicted'], 3)} predicted, "
            f"{_num(day_ahead[closest]['observed'], 3)} observed. The same bins are drawn in "
            "`reports/exhibits/figures/prediction_calibration.svg`."
        ),
        "",
        "In the tables below a calibrated model has `mean predicted` equal to `observed`;",
        "`share` is the bin's share of the test rows. Read `n` before reading a high bin.",
    ]
    for entry in folds:
        lines += _calibration_bins(entry["name"], stored[entry["name"]])
    return lines


def _calibration_bins(name: str, fold: dict[str, Any]) -> list[str]:
    """The bins of one fold, both horizons side by side; a bin with no flight prints `--`."""
    by_bin = {
        horizon: {round(row["bin_low"], 1): row for row in fold.get(horizon, [])}
        for horizon in HORIZON_NAMES
    }
    columns = ("n", "share", "mean predicted", "observed")
    heads = " | ".join(f"{label} {column}" for label in (DAY, KNOWN) for column in columns)
    lines = ["", f"### {name}", "", f"| predicted | {heads} |", "|---|" + "---|" * 8]
    for low in sorted(set().union(*by_bin.values())):
        cells = []
        for horizon in HORIZON_NAMES:
            row = by_bin[horizon].get(low, {})
            cells.append(
                f"{row.get('n', 0):,d} | {_num(row.get('share'), 3)} | "
                f"{_num(row.get('mean_predicted'), 3)} | {_num(row.get('observed'), 3)}"
            )
        lines.append(f"| {low:.1f}-{low + 0.1:.1f} | {' | '.join(cells)} |")
    return lines


def _leakage_block(rolling: dict[str, Any], out_dir: Path) -> list[str]:
    """The stored checks under two names, and the checks the stored run did not have yet."""
    path = Path(out_dir) / LEAKAGE_NAME
    if not path.exists():
        return []
    doc = json.loads(path.read_text(encoding="utf-8"))
    checks = doc.get("checks", [])
    if not checks:
        return []
    years = " and ".join(str(year) for year in doc.get("years", []))
    groups = {
        family: [check for check in checks if lk.FAMILY[check["name"]] == family]
        for family in ("leakage", "integrity")
    }
    lines = [
        "",
        "## Leakage and integrity checks (ADR-0009)",
        "",
        "The rule was written before the first feature: nothing of the flight itself",
        "after departure, no aggregate of the same month that contains the flight, and",
        "historical windows closed before the month of the flight. The checks of",
        "`src/airline_delays/prediction/leakage.py` below ran on the real flight table",
        (
            f"(years {years}, {doc.get('rows', 0):,d} rows): {len(groups['leakage'])} leakage "
            f"checks and {len(groups['integrity'])} integrity checks."
        ),
        "`tests/test_prediction_leakage.py` runs the same checks on the committed fixture.",
    ]
    missing = [name for name in lk.FAMILY if name not in {check["name"] for check in checks}]
    if missing:
        names = " and ".join(f"`{name}` ({lk.FAMILY[name]})" for name in missing)
        lines += [
            "",
            f"The stored run ({rolling['meta']['generated_at'][:10]}) predates {names}. Until the",
            "next full run stores a result, they have run on the fixture only.",
        ]
    lines += [
        "",
        "The monthly windows close by scheduled date. For a flight on the first day of a month",
        "they include the evening before, which a forecast issued the day before had not seen",
        "in full. No check here measures that case.",
    ]
    openings = {
        "leakage": "What a feature's values may use: only information available when the "
        "forecast is made.",
        "integrity": "Names, keys, targets and calendar: the table is what it says it is. "
        "Passing these does not rule out a leak.",
    }
    for family, members in groups.items():
        lines += [
            "",
            f"### {family.capitalize()} checks: {len(members)}",
            "",
            openings[family],
            "",
            "| check | result | what was measured |",
            "|---|---|---|",
        ]
        for check in members:
            detail = str(check["detail"]).replace("|", "\\|")
            result = "passed" if check["passed"] else "FAILED"
            lines.append(f"| `{check['name']}` | {result} | {detail} |")
    return lines


def _reading_sensitivity(rolling: dict[str, Any], out_dir: Path) -> list[str]:
    """The headline metrics under reading A next to reading B (ADR-0017).

    Reading A is read from the preserved `rolling_reading_A.json`; nothing is
    retrained. Reading B is read from the run before ADR-0035 where its copy
    exists, because that run has the settings of reading A's, and otherwise from
    `rolling`. The comparison is only *like for like* from 2010 on, where the
    layout writes an actual time on every realised flight and the two readings
    are the same data, which is exactly what makes the 2006-2009 rows worth
    printing: the base rate falls from 88-94% to 18-30% because the population
    changes, not because a model improved.
    """
    path = Path(out_dir) / READING_A_NAME
    if not path.exists():
        return []
    previous = json.loads(path.read_text(encoding="utf-8"))
    before = {entry["test_years"][0]: entry for entry in previous.get("folds", [])}
    if not before:
        return []
    same_settings = Path(out_dir) / BEFORE_ADR_0035_NAME
    if same_settings.exists():
        rolling = json.loads(same_settings.read_text(encoding="utf-8"))
    lines = [
        "",
        "## Sensitivity: reading A against reading B (ADR-0017)",
        "",
        "Reading A (superseded) treated an empty actual time on a realised flight as",
        "*unknown*, so before 2010 a target existed only for the flights that had an",
        "occurrence and 75-94% of them were late. Reading B reads the same empty field",
        "as *no alteration reported*. The A columns are the previous run, kept in",
        f"`reports/prediction/{READING_A_NAME}`; they are not re-estimated.",
        *(
            [
                "The B columns are the run before ADR-0035, kept in",
                f"`reports/prediction/{BEFORE_ADR_0035_NAME}`, which has the settings of the A run.",
            ]
            if same_settings.exists()
            else []
        ),
        "",
        "From 2010 the two readings see the same data, so those rows are a like-for-like",
        "comparison of the pipeline. Before 2010 they are not: the test population itself",
        "differs, and the base rate says so.",
        "",
        (
            f"| test year | n test A | n test B | base A | base B | {DAY} AUC A | {DAY} AUC B |"
            f" {KNOWN} AUC A | {KNOWN} AUC B | {DAY} Brier A | {DAY} Brier B |"
        ),
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for entry in rolling["folds"]:
        year = entry["test_years"][0]
        old = before.get(year)
        if old is None:
            continue
        new_d1, new_h1 = entry["models"].get("D-1", {}), entry["models"].get("H-1", {})
        old_d1, old_h1 = old["models"].get("D-1", {}), old["models"].get("H-1", {})
        lines.append(
            f"| {year} | {old['n_test']:,d} | {entry['n_test']:,d} | "
            f"{_num(old['base_rate_test'], 3)} | {_num(entry['base_rate_test'], 3)} | "
            f"{_num(old_d1.get('auc'))} | {_num(new_d1.get('auc'))} | "
            f"{_num(old_h1.get('auc'))} | {_num(new_h1.get('auc'))} | "
            f"{_num(old_d1.get('brier'))} | {_num(new_d1.get('brier'))} |"
        )
    return lines


def _num(value: Any, digits: int = 4) -> str:
    if value is None:
        return "--"
    return f"{float(value):.{digits}f}"


def _percent(share: float | None) -> str:
    """A share as a percentage; `n/a` where its population is empty."""
    return "n/a" if share is None else f"{share * 100:.1f}%"


# ------------------------------------------------------------------------ main


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("--rebuild", action="store_true", help="rebuild data/derived/ml first")
    parser.add_argument("--dataset-dir", type=Path, default=ds.DATASET_DIR)
    parser.add_argument("--out", type=Path, default=REPORT_DIR)
    parser.add_argument(
        "--test-years",
        default=",".join(str(year) for year in sp.ROLLING_TEST_YEARS),
        help="comma-separated rolling-origin test years",
    )
    parser.add_argument("--horizons", default="D-1,H-1")
    parser.add_argument("--learner", default="xgboost", choices=list(tx.LEARNERS))
    parser.add_argument(
        "--sample-rate",
        type=float,
        default=1.0,
        help="keep this share of route hash buckets in training (1.0 = everything)",
    )
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--skip-fixed", action="store_true")
    parser.add_argument("--no-permutation", action="store_true")
    parser.add_argument(
        "--report-only",
        action="store_true",
        help="rebuild dataset.json and results.md from the artefacts already in "
        "--out, without refitting any model",
    )
    parser.add_argument(
        "--render",
        action="store_true",
        help="rebuild results.md from the JSON already in --out and nothing else "
        "(no flight table needed)",
    )
    args = parser.parse_args(argv)

    if args.render:
        print(f"render: {render(args.out)} (nothing recounted, nothing refitted)")
        return 0
    if args.report_only:
        report_only(args.dataset_dir, args.out)
        return 0

    if args.rebuild:
        result = ds.build_dataset(out_dir=args.dataset_dir)
        print(f"dataset: {result.rows:,d} rows in {result.seconds:.0f}s -> {result.out_dir}")
    run(
        dataset_dir=args.dataset_dir,
        out_dir=args.out,
        test_years=tuple(int(year) for year in args.test_years.split(",")),
        horizons=tuple(part.strip() for part in args.horizons.split(",")),
        learner=args.learner,
        sample_rate=args.sample_rate,
        jobs=args.jobs,
        skip_fixed=args.skip_fixed,
        permutation=not args.no_permutation,
    )
    return 0


if __name__ == "__main__":  # pragma: no cover - entry point
    raise SystemExit(main())
