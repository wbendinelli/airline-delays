"""`reports/summary.json`: every headline number the READMEs quote, read from the artefacts.

Nothing here is computed from raw data and nothing is typed: each value is read
from a committed manifest, report or table, so a number in the prose can always
be traced to the file that printed it. The file carries no timestamp; `meta`
records the inputs and the commit, and the freshness test compares everything
but `meta`.
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from itertools import pairwise
from pathlib import Path
from statistics import median
from typing import Any

from airline_delays import paths
from airline_delays.definitions import nodes as nodes_mod
from airline_delays.estimation import specification_curve
from airline_delays.estimation.specification import REQUIRED_COLUMNS
from airline_delays.staging import git_commit

SUMMARY_PATH: Path = paths.REPORTS / "summary.json"

FETCH_BREAK_S = 3600

"""A longer gap between two recorded files is the time between two runs of
`airline-delays fetch`: inside the committed run the longest is 19 seconds."""


def _json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _parquet_shape(path: Path) -> tuple[int, int]:
    import pyarrow.parquet as pq

    metadata = pq.read_metadata(path)
    return metadata.num_rows, metadata.num_columns


def _fetch_minutes(retrieved_at: list[str]) -> float | None:
    """The minutes of the `fetch` run that recorded the most files.

    A file recorded later, with `--update-manifest`, belongs to another run, and
    the months between the two are not download time.
    """
    if not retrieved_at:
        return None
    stamps = sorted(datetime.fromisoformat(stamp) for stamp in retrieved_at)
    runs = [[stamps[0]]]
    for before, after in pairwise(stamps):
        if (after - before).total_seconds() > FETCH_BREAK_S:
            runs.append([])
        runs[-1].append(after)
    run = max(runs, key=len)
    return round((run[-1] - run[0]).total_seconds() / 60, 1)


def _reconstruction(previous: dict[str, Any]) -> dict[str, Any]:
    import pandas as pd

    raw = _json(paths.RAW / "manifest.json")
    years = sorted({int(entry["year"]) for entry in raw["files"]})
    out: dict[str, Any] = {
        "raw": {
            "files": raw["n_files"],
            "bytes": raw["total_bytes"],
            "gigabytes": round(raw["total_bytes"] / 1e9, 2),
            "years": [years[0], years[-1]],
            "retrieved_on": raw["generated_at"][:10],
            "fetch_minutes": _fetch_minutes([entry["retrieved_at"] for entry in raw["files"]]),
        }
    }
    staged_manifest = paths.STAGED / "manifest.json"
    if staged_manifest.exists():
        staged = _json(staged_manifest)
        out["staged"] = {
            "rows": staged["total_rows"],
            "years": len(staged["years"]),
            "partitions": len(staged["years"]),
        }
    else:
        # The staged layer is regenerated, not committed: without its manifest the
        # committed block is carried forward unchanged (meta.inputs says so).
        out["staged"] = dict(previous.get("reconstruction", {}).get("staged", {}))
    fact_manifest = _json(paths.ANALYSIS / "manifest.json")
    fact_rows, fact_columns = _parquet_shape(paths.ANALYSIS / "fact_group_route_month.parquet")
    out["fact"] = {
        "rows": fact_rows,
        "columns": fact_columns,
        "route_months": fact_manifest["route_months"],
        "node_day_hours": fact_manifest["node_day_hours"],
        "outlier_threshold_min": fact_manifest["outlier_threshold_min"],
        "seconds": fact_manifest["seconds"],
    }
    panel_manifest = _json(paths.ANALYSIS / "panel_manifest.json")
    panel = pd.read_parquet(paths.ANALYSIS / "panel_route_month.parquet", columns=["route", "ym"])
    _, panel_columns = _parquet_shape(paths.ANALYSIS / "panel_route_month.parquet")
    out["panel"] = {
        "rows": len(panel),
        "columns": panel_columns,
        "routes": int(panel["route"].nunique()),
        "months": int(panel["ym"].nunique()),
        "ym_range": [int(panel["ym"].min()), int(panel["ym"].max())],
        "nodes": len(nodes_mod.PANEL_NODES),
        "parquet_bytes": panel_manifest["parquet_bytes"],
        "csv_bytes": panel_manifest["csv_bytes"],
        "seconds": panel_manifest["seconds"],
    }
    for name in ("city_month", "airline_city_month"):
        rows, columns = _parquet_shape(paths.ANALYSIS / f"{name}.parquet")
        out[name] = {"rows": rows, "columns": columns}
    fact = pd.read_parquet(
        paths.ANALYSIS / "fact_group_route_month.parquet", columns=["ym", "flights", "realized"]
    )
    by_year = fact.assign(year=fact["ym"] // 100).groupby("year")[["flights", "realized"]].sum()
    out["flights_by_year"] = {
        str(int(year)): {"scheduled": int(row["flights"]), "realised": int(row["realized"])}
        for year, row in by_year.iterrows()
    }
    first, last = int(by_year.index.min()), int(by_year.index.max())
    out["flights_scheduled_first_year"] = int(by_year.loc[first, "flights"])
    out["flights_scheduled_last_year"] = int(by_year.loc[last, "flights"])
    out["flights_growth_pct"] = round(
        100 * (by_year.loc[last, "flights"] / by_year.loc[first, "flights"] - 1), 1
    )
    columns_in_panel = set(_parquet_columns(paths.ANALYSIS / "panel_route_month.parquet"))
    aliases = {"od": "route"}
    missing = []
    for name in REQUIRED_COLUMNS:
        actual = aliases.get(name, name)
        if actual not in columns_in_panel:
            if name not in ("o_region", "d_region"):
                missing.append(name)
            continue
    all_null = [
        name
        for name in ("rthhi", "maxcthhi")
        if name in columns_in_panel
        and pd.read_parquet(paths.ANALYSIS / "panel_route_month.parquet", columns=[name])[name]
        .isna()
        .all()
    ]
    out["article_columns_missing"] = sorted(set(missing) | set(all_null))
    return out


def _parquet_columns(path: Path) -> list[str]:
    import pyarrow.parquet as pq

    return list(pq.read_schema(path).names)


def _article_panel() -> dict[str, Any]:
    manifest = _json(paths.ANALYSIS / "article_panel_manifest.json")
    files = manifest["files"]
    return {
        "rows": manifest["rows"],
        "columns": manifest["columns"],
        "routes": manifest["routes"],
        "months": manifest["months"],
        "ym_range": manifest["ym_range"],
        "source_header_timestamp": manifest["source"].get("stata_header_timestamp"),
        "variables_in_source": manifest["source"].get("variables_in_source"),
        "rows_in_source": manifest["source"].get("rows_in_source"),
        "parquet_bytes": files["article_panel_route_month.parquet"]["bytes"],
        "csv_bytes": files["article_panel_route_month.csv.gz"]["bytes"],
    }


def _published() -> dict[str, Any]:
    from airline_delays.estimation.published import load

    published = load()
    out: dict[str, Any] = {}
    for table in ("table3", "table6"):
        columns = published[table]["columns"]
        cells = {}
        for key in ("1", "2"):
            column = columns[key]
            cells[f"col{key}"] = {
                "regressand": column["regressand"],
                "n_obs": column["stats"].get("n_obs"),
                **{
                    name: {
                        "b": column["b"].get(name),
                        "se": column["se"].get(name),
                        "stars": column.get("stars", {}).get(name, ""),
                    }
                    for name in ("rthhi", "maxcthhi", "lcc", "maxalccfu")
                    if name in column["b"]
                },
            }
        out[table] = cells
    # What the article's guarded reading of H3 rests on: the two low-cost
    # variables in the columns in minutes of Table 3, and the published moments
    # of the potential-competition dummy in Table 2.
    low_cost = ("lcc", "maxalccfu")
    for key in ("4", "6"):
        column = published["table3"]["columns"][key]
        out["table3"][f"col{key}"] = {
            "regressand": column["regressand"],
            **{
                name: {
                    "b": column["b"].get(name),
                    "se": column["se"].get(name),
                    "stars": column.get("stars", {}).get(name, ""),
                }
                for name in low_cost
                if name in column["b"]
            },
        }
    univariate = published["table2"]["univariate"]
    out["table2"] = {
        "maxalccfu": {stat: univariate[stat]["maxalccfu"] for stat in ("mean", "sd", "min", "max")}
    }
    return out


def _estimation() -> dict[str, Any]:
    summary = _json(paths.REPLICATION_REPORTS / "summary.json")
    results = _json(paths.REPLICATION_REPORTS / "results.json")
    requirements = _json(paths.REPORTS / "requirements.json")
    tables = {}
    published_n, replicated_n = [], []
    for name in ("table3", "table4", "table5", "table6", "table7"):
        block = summary[name]
        tables[name] = {
            key: block[key]
            for key in (
                "n_coefficients",
                "sign_agreement",
                "within_half_se",
                "median_difference_in_se",
                "max_difference_in_se",
                "median_se_ratio",
            )
        }
        tables[name]["same_verdict_5pct"] = block["verdict_5pct"]["same_verdict_5pct"]
        for cell in block["n_obs"].values():
            if cell["published"] is not None:
                published_n.append(cell["published"])
            if cell["replicated"] is not None:
                replicated_n.append(cell["replicated"])
    totals = {
        "coefficients": sum(t["n_coefficients"] for t in tables.values()),
        "sign_agreement": sum(t["sign_agreement"] for t in tables.values()),
        "within_half_se": sum(t["within_half_se"] for t in tables.values()),
        "max_difference_in_se": max(t["max_difference_in_se"] for t in tables.values()),
    }
    totals["within_half_se_pct"] = round(100 * totals["within_half_se"] / totals["coefficients"], 1)
    # The same cells by the article's own ruler: the stars at 5%.
    verdict = [summary[name]["verdict_5pct"] for name in tables]
    totals["same_verdict_5pct"] = sum(block["same_verdict_5pct"] for block in verdict)
    totals["verdict_5pct_changes"] = totals["coefficients"] - totals["same_verdict_5pct"]
    totals["verdict_5pct_gains"] = sum(block["gains_5pct"] for block in verdict)
    totals["verdict_5pct_losses"] = sum(block["loses_5pct"] for block in verdict)
    totals["same_stars"] = sum(block["same_stars"] for block in verdict)
    hhi = summary["hhi_sign_inversions"]
    table2 = results["table2"]
    meta = results["meta"]
    return {
        "tables": tables,
        "totals": totals,
        "hhi": {
            key: hhi[key]
            for key in (
                "n_comparisons",
                "n_inverted_published",
                "n_inverted_replicated",
                "n_inversion_replicates",
                "n_pattern_agrees",
                "columns_with_inversion",
            )
        },
        "sample": {
            key: meta["sample"][key]
            for key in (
                "n_raw",
                "routes_raw",
                "n_after_missing_regressand",
                "n_after_singleton_cut",
                "routes",
                "months",
            )
        },
        "n_obs_published_range": [min(published_n), max(published_n)],
        "n_obs_replicated_range": [min(replicated_n), max(replicated_n)],
        "n_obs_excess_pct": round(100 * (sum(replicated_n) / sum(published_n) - 1), 1),
        "table2": {
            "n_variables": len(table2["replicated"]["variables"]),
            "n_correlations": table2["comparison"]["n_correlations"],
            "median_abs_correlation_difference": table2["comparison"][
                "median_abs_correlation_difference"
            ],
            "max_abs_correlation_difference": table2["comparison"][
                "max_abs_correlation_difference"
            ],
        },
        "bandwidth": meta["bandwidth"],
        "seconds": requirements["recipes"]["estimate"]["median_seconds"],
    }


def _robustness() -> dict[str, Any]:
    """Extension: the baseline columns under inference choices the article did not make."""
    data = _json(paths.REPLICATION_REPORTS / "robustness.json")

    def by_choice(column: str) -> dict[str, Any]:
        return {
            key: {
                **{
                    name: {
                        field: round(entry["coefficients"][name][field], 4)
                        for field in ("b", "se", "stars")
                    }
                    for name in ("rthhi", "maxcthhi", "maxalccfu")
                },
                "weak_kp_f": round(entry["weak_kp_f"], 2),
                "kp_p": round(entry["kp_p"], 4),
                "anderson_rubin_p": round(entry["anderson_rubin"]["joint"]["p"], 4),
            }
            for key, entry in data["inference"]["table3"][column]["by_covariance"].items()
        }

    counts = data["potential_competition"]["counts"]
    ruler = data["nested_samples"]["all"]
    return {
        "table3_col2": by_choice("2"),
        "table3_col4": by_choice("4"),
        "maxalccfu_zero_rows": {
            "panel": counts["panel"]["zeros"],
            "table3_col2": counts["table3_column_2"]["zeros"],
            "table3_col2_routes": counts["table3_column_2"]["routes_with_zeros"],
        },
        "nested_ruler": {
            "ruler": round(ruler["ruler_max"], 4),
            "beyond_twice": ruler["beyond_twice"],
            "beyond_twice_share": round(ruler["beyond_twice_share"], 4),
        },
        "exclusion_smallest_delta": _smallest_delta(),
        "specification_curve": _curve_counts(),
        "identification": _identification(),
    }


def _identification() -> dict[str, Any]:
    """The weak-instrument sets, the instruments left out one by one, and the dropped rows."""
    data = _json(paths.REPLICATION_REPORTS / "identification.json")

    def coefficients(entry: dict[str, Any]) -> dict[str, Any]:
        return {
            name: {key: round(entry["coefficients"][name][key], 4) for key in ("b", "se", "ratio")}
            for name in ("rthhi", "maxcthhi")
        }

    def test(cell: dict[str, Any]) -> dict[str, Any]:
        return {key: None if v is None else round(v, 4) for key, v in cell.items()}

    levels = data["in_levels"]
    return {
        "anderson_rubin_sets": {
            f"table3_col{column}": {
                key: {
                    **{
                        name: [
                            None if cell[k] is None else round(cell[k], 2) for k in ("low", "high")
                        ]
                        for name, cell in entry["projection"].items()
                    },
                    "contains_both_zero": entry["contains_both_zero"],
                    "bounded_in_grid": entry["bounded_in_grid"],
                    "unbounded": entry["unbounded"],
                }
                for key, entry in block["by_covariance"].items()
            }
            for column, block in data["anderson_rubin_sets"].items()
        },
        "instrument_left_out": {
            f"table3_col{column}": {
                key: {
                    "full_j": test(entry["full"]["j"]),
                    **{
                        name: {
                            "j": test(row["j_without"]),
                            "c": test(row["c_stat"]),
                            "weak_kp_f": round(row["weak_kp_f"], 2),
                            **coefficients(row),
                        }
                        for name, row in entry["without"].items()
                    },
                }
                for key, entry in block["by_covariance"].items()
            }
            for column, block in data["instrument_subsets"].items()
        },
        "instrument_with_its_lead": {
            key: round(value, 2)
            for key, value in data["placebo"]["instrument_with_its_lead"].items()
        },
        "dropped_route_months": {
            **{key: round(value, 1) for key, value in levels["counts"].items()},
            "share_is_0_or_1": levels["counts"]["share_is_0"] + levels["counts"]["share_is_1"],
        },
        "in_levels": {
            name: {
                "n_obs": block["n_obs"],
                "rows_at_0_or_1": block["rows_at_0_or_1"],
                **{key: coefficients(entry) for key, entry in block["by_covariance"].items()},
            }
            for name, block in levels["variants"].items()
        },
        **{
            name: {
                "n_columns": data[name]["n_columns"],
                "closer_with_the_factor": data[name]["closer_with_the_factor"],
                "median_gap": {k: round(v, 4) for k, v in data[name]["median_gap"].items()},
            }
            for name in ("weak_kp_factor", "weak_cd_factor")
        },
    }


def _smallest_delta() -> dict[str, Any]:
    """The direct effect of the instruments at which each 95% interval includes zero."""
    data = _json(paths.REPLICATION_REPORTS / "exclusion.json")
    return {
        f"table3_col{column}": {
            key: {
                name: {k: round(v, 4) for k, v in cell["smallest_delta"].items()}
                for name, cell in cells.items()
            }
            for key, cells in block["by_covariance"].items()
        }
        for column, block in data["columns"].items()
    }


def _curve_counts() -> dict[str, Any]:
    """How many specifications there are, by sign and level, overall and by variance choice."""
    data = _json(paths.REPLICATION_REPORTS / "specification_curve.json")

    def instrumented(name: str) -> dict[str, int]:
        """The two instrumented estimators together, counted by the article's sign."""
        own = "positive" if specification_curve.ARTICLE_SIGN[name] > 0 else "negative"
        cells = [data["tally"][name]["by_choice"]["estimator"][key] for key in ("gmm2s", "liml")]
        return {
            "n": sum(cell["n"] for cell in cells),
            "articles_sign": sum(cell[own] for cell in cells),
            "articles_sign_5pct": sum(cell[f"{own}_5pct"] for cell in cells),
        }

    return {
        "n_specifications": data["meta"]["n_specifications"],
        **{
            name: {
                "all": data["tally"][name]["all"],
                "by_estimator": data["tally"][name]["by_choice"]["estimator"],
                "by_variance": data["tally"][name]["by_choice"]["variance"],
                **(
                    {"instrumented": instrumented(name)}
                    if name in specification_curve.ARTICLE_SIGN
                    else {}
                ),
            }
            for name in ("rthhi", "maxcthhi", "lcc")
        },
    }


LADDER: dict[str, tuple[str, ...]] = {"complexity_ladder.json": ("linear", "one_tree")}
"""The steps the pages quote from each report under `reports/prediction/`.

The simple rule and the boosted trees are not here. The rule is under `rolling.baselines`, and the
boosted trees of the time are the run before ADR-0035, under `adoption.horizons.*.before`. The search over the settings of XGBoost has a report of
another shape, which `_tuning` reads.
"""


def _ladder() -> dict[str, Any]:
    """The AUC range of each fitted step of the ladder, and the share the linear model covers."""
    horizons: dict[str, Any] = {}
    for name, steps in LADDER.items():
        summary = _json(paths.PREDICTION_REPORTS / name)["summary"]
        for horizon in (key for key in summary if key != "all"):
            for step in steps:
                auc = summary[horizon]["steps"][step]["auc"]
                entry = {"auc_min": auc["min"], "auc_max": auc["max"]}
                horizons.setdefault(horizon, {})[step] = entry
    whole = _json(paths.PREDICTION_REPORTS / "complexity_ladder.json")["summary"]["all"]
    return {"horizons": horizons, "linear_share_of_auc_gain": whole["share"]["auc"]["value"]}


def _tuning() -> dict[str, Any]:
    """The readings of the search over the settings of XGBoost, from `xgboost_tuning.json`.

    `stored` is the predictor's setting fitted again by the search, five seeds for each test year
    under the search's own stopping rule. It is not the stored run of the time, whose scores are
    under `adoption.horizons.*.before` and come from one seed. `chosen` is the setting the search kept. Each AUC range is
    over the test years, of the mean of the five seeds. The counts say in how many test years the
    chosen setting is better or worse than the stored one by more than the spread of the stored
    one's seeds; the criterion reads AUC and Brier, not PR-AUC. `gate_0` compares seed 0 of `stored` with the stored run.
    """
    report = _json(paths.PREDICTION_REPORTS / "xgboost_tuning.json")
    horizons: dict[str, Any] = {}
    for horizon, reading in report["summary"].items():
        cells = [cell for cell in report["cells"] if cell["horizon"] == horizon]
        entry: dict[str, Any] = {}
        for setting in ("stored", "chosen"):
            aucs = [cell["scores"]["auc"][setting] for cell in cells]
            trees = [kept for cell in cells for kept in cell["trees"][setting]]
            entry[setting] = {
                "auc_min": min(aucs),
                "auc_max": max(aucs),
                "trees_min": min(trees),
                "trees_max": max(trees),
                "minutes_fitting": sum(cell["seconds"][setting] for cell in cells) / 60,
            }
        for score in ("auc", "pr_auc", "brier"):
            entry[score] = {key: reading[score][key] for key in ("gain", "within", "loss")}
        horizons[horizon] = entry | {"criterion_met": reading["criterion_met"]}
    gate = report["gate_0"]
    return {
        "horizons": horizons,
        "fits": {stage: clock["fits"] for stage, clock in report["seconds"].items()},
        "minutes_on_the_clock": {
            stage: clock["minutes_on_the_clock"] for stage, clock in report["seconds"].items()
        },
        "gate_0": {
            "cells": len(gate),
            "same_trees": sum(cell["trees_here"] == cell["trees_stored"] for cell in gate),
            "fewer_trees": sum(cell["trees_here"] < cell["trees_stored"] for cell in gate),
        },
    }


def _adoption(rolling: dict[str, Any]) -> dict[str, Any]:
    """ADR-0035: the two checks, and the range of AUC of the stored run before and after.

    `check_1` and `check_2` are read from `xgboost_adoption.json`. The counts say in how many test
    years the candidate is better or worse than the setting before it by more than the spread of
    that setting's seeds in the search. `before` is the run that ADR-0035 replaced and `after` is
    `rolling`, the run stored now; each is one seed. `linear_share_of_auc_gain` is that of
    `_ladder`, computed the same way with the boosted trees of `rolling` in the place of those of
    the ladder's time.
    """
    from airline_delays.prediction.complexity_ladder import share
    from airline_delays.prediction.run import BEFORE_ADR_0035_NAME

    report = _json(paths.PREDICTION_REPORTS / "xgboost_adoption.json")
    earlier = _json(paths.PREDICTION_REPORTS / BEFORE_ADR_0035_NAME)
    horizons: dict[str, Any] = {}
    for horizon, judged in report["judged"].items():
        first = report["check_1"][horizon]
        kept = judged["candidate"]
        counts = judged["counts"][kept]
        entry: dict[str, Any] = {
            "candidate": kept,
            "setting": first["settings"][kept]["trial"],
            "check_1": {
                "single_change_is_level": first["single_is_level"],
                "lead_of_chosen_log_loss": first["lead_of_chosen"],
                "larger_spread_log_loss": max(
                    first["settings"][name]["spread"] for name in ("single", "chosen")
                ),
            },
            "check_2": {
                "criterion_met": judged["criterion_met"],
                "mean_gain_auc": counts["auc"]["mean"],
                **{
                    score: {key: counts[score][key] for key in ("gain", "within", "loss")}
                    for score in ("auc", "brier")
                },
            },
        }
        for side, run in (("before", earlier), ("after", rolling)):
            aucs = [fold["models"][horizon]["auc"] for fold in run["folds"]]
            entry[side] = {"auc_min": min(aucs), "auc_max": max(aucs)}
        horizons[horizon] = entry
    models = {fold["test_years"][0]: fold["models"] for fold in rolling["folds"]}
    cells = [
        {"steps": {**cell["steps"], "boosted_trees": models[cell["test_year"]][cell["horizon"]]}}
        for cell in _json(paths.PREDICTION_REPORTS / "complexity_ladder.json")["cells"]
    ]
    return {
        "target": report["target"],
        "horizons": horizons,
        "fits": {
            "check_1": report["seconds"]["search"]["fits"],
            "check_2": report["seconds"]["path"]["fits"],
        },
        "linear_share_of_auc_gain": share("auc", cells),
    }


def _prediction() -> dict[str, Any]:
    from airline_delays.prediction.leakage import FAMILY

    dataset = _json(paths.PREDICTION_REPORTS / "dataset.json")
    rolling = _json(paths.PREDICTION_REPORTS / "rolling.json")
    fixed = _json(paths.PREDICTION_REPORTS / "fixed.json")
    leakage_path = paths.PREDICTION_REPORTS / "leakage.json"
    leakage = _json(leakage_path) if leakage_path.exists() else {}
    # Two names for two things: `prediction.leakage.FAMILY` says which check is which. The counts
    # are of the stored run; a check added after it is counted apart until a full run stores it.
    families = [FAMILY[check["name"]] for check in leakage.get("checks", [])]
    horizons: dict[str, Any] = {}
    for horizon in rolling["meta"]["horizons"]:
        aucs = [fold["models"][horizon]["auc"] for fold in rolling["folds"]]
        entry = {"auc_min": min(aucs), "auc_median": median(aucs), "auc_max": max(aucs)}
        for metric in ("pr_auc", "brier"):
            values = [fold["models"][horizon].get(metric) for fold in rolling["folds"]]
            if all(v is not None for v in values):
                entry[f"{metric}_median"] = median(values)
        linked = [fold["linked_subset"][horizon]["auc"] for fold in rolling["folds"]]
        entry["linked_subset_auc_min"] = min(linked)
        entry["linked_subset_auc_max"] = max(linked)
        horizons[horizon] = entry
    baselines = {}
    for name in rolling["folds"][0]["baselines"]:
        aucs = [fold["baselines"][name]["auc"] for fold in rolling["folds"]]
        baselines[name] = {"auc_min": min(aucs), "auc_max": max(aucs)}
    linked_share = [fold["linked_share_test"] for fold in rolling["folds"]]
    # How often the inbound delay was really observable: the share of linked
    # flights, with a recorded inbound arrival, whose inbound leg had landed at
    # least one hour before the scheduled departure (``prev_arr_known_h1``).
    known_h1 = {
        int(row["year"]): row["prev_arr_known_h1_share"]
        for row in dataset["by_year"]
        if row.get("prev_arr_known_h1_share") is not None
    }
    test_years = [int(fold["test_years"][0]) for fold in rolling["folds"]]
    known_h1_test = [known_h1[year] for year in test_years if year in known_h1]
    fixed_folds = {
        fold["target"]: {h: fold["models"][h]["auc"] for h in fold["models"]}
        for fold in fixed["folds"]
    }
    window = dataset["accounting"]["legacy_window"]
    return {
        "rows": dataset["rows"],
        "years": [min(dataset["years"]), max(dataset["years"])],
        "features_d1": len(dataset["features_d1"]),
        "features_h1_only": len(dataset["features_h1_only"]),
        "targets": len(dataset["targets"]),
        "leakage_checks": families.count("leakage"),
        "integrity_checks": families.count("integrity"),
        "checks_not_in_the_stored_run": len(FAMILY) - len(families),
        "rolling": {
            "target": rolling["target"],
            "test_years": [fold["test_years"][0] for fold in rolling["folds"]],
            "folds": len(rolling["folds"]),
            "horizons": horizons,
            "baselines": baselines,
            "linked_share_min": min(linked_share),
            "linked_share_max": max(linked_share),
            "inbound_landed_one_hour_before_share_min": min(known_h1_test),
            "inbound_landed_one_hour_before_share_max": max(known_h1_test),
            "learner": rolling["meta"]["learner"],
        },
        "ladder": _ladder(),
        "tuning": _tuning(),
        "adoption": _adoption(rolling),
        "fixed": fixed_folds,
        "inbound_landed_one_hour_before": {
            "years": [min(known_h1), max(known_h1)],
            "share_min": min(known_h1.values()),
            "share_max": max(known_h1.values()),
        },
        "legacy_window": {
            key: window[key]
            for key in (
                "years",
                "realised_in_scope",
                "realised_out_of_scope",
                "null_arrival_rate_in_scope",
                "null_arrival_rate_out_of_scope",
                "targets_available",
            )
        },
        "runtime_seconds": dataset["runtime"]["total_seconds"],
        "dataset_build_seconds": dataset["runtime"]["dataset_build_seconds"],
    }


def _theory() -> dict[str, Any]:
    model = _json(paths.THEORY_REPORTS / "model.json")
    figures = _json(paths.THEORY_REPORTS / "figures.json")
    unified = _json(paths.THEORY_REPORTS / "unified.json")
    extensions = _json(paths.THEORY_REPORTS / "extensions.json")
    discussions = _json(paths.THEORY_REPORTS / "discussions.json")

    def _checks(report: dict[str, Any]) -> dict[str, int]:
        """How many checks a report holds, and how many hold and reject their control."""
        checks = report["checks"]
        return {
            "n_checks": len(checks),
            "n_holding": sum(
                1 for check in checks if check.get("holds") and check.get("control_rejected")
            ),
        }

    return {
        "unified": _checks(unified),
        "extensions": _checks(extensions),
        "discussions": _checks(discussions),
        "n_identities": model["meta"]["n_identities"],
        "n_holding": sum(1 for identity in model["identities"] if identity.get("holds")),
        "n_figures": len(figures["figures"]),
        "leader_toll_share_linear": model["tolls"]["leader_over_MCD_linear"],
        "cournot_toll_share": model["tolls"]["cournot_over_MCD"],
        "atomistic_toll_share": model["tolls"]["atomistic_over_MCD"],
        "leader_follower": model["leader_follower"]["statement"],
    }


def _exhibits() -> dict[str, Any]:
    from airline_delays.reporting.exhibits import CHANGES, EXHIBITS_REPORTS

    years = _json(EXHIBITS_REPORTS / "delay_by_year.json")
    points = _json(EXHIBITS_REPORTS / "magnitudes.json")
    horizons = _json(EXHIBITS_REPORTS / "prediction_horizons.json")
    return {
        "share_late_by_year": {
            year: round(cell["share_late"], 4) for year, cell in years["years"].items()
        },
        "mean_share_late": round(points["mean_share_late"], 4),
        "concentration_pp": {
            name: {
                key: {
                    "change": round(block["effects"][key]["change"], 4),
                    **{
                        estimate: {
                            "points": round(block["effects"][key][estimate]["change_pp"], 2),
                            "ci95": [
                                round(end, 2) for end in block["effects"][key][estimate]["ci95_pp"]
                            ],
                        }
                        for estimate in ("re_estimated", "published")
                    },
                }
                for key in CHANGES
            }
            for name, block in points["regressors"].items()
        },
        "inbound_delay_known_gain_auc_min": round(horizons["gain_auc_min"], 3),
        "inbound_delay_known_gain_auc_max": round(horizons["gain_auc_max"], 3),
    }


def _entry_event_study() -> dict[str, Any]:
    """[Extension] The low-cost carrier's arrival as an event: headline cells only."""
    report = _json(paths.EXTENSION_REPORTS / "entry_event_study.json")
    out: dict[str, Any] = {"variation": report["variation"]}
    for event in ("threat", "entry"):
        block = report[event]
        out[event] = {
            "routes": block["sample"]["routes"],
            "treated_routes": block["sample"]["treated_routes_headline"],
            "b": block["headline"]["b"],
            "ci": block["headline"]["ci"],
            "ci_dyadic": block["headline_by_cluster"]["dyadic"]["ci"],
            "pre_trend_p": block["pre_trend"]["p"],
            "verdict": block["verdict"],
        }
    return out


def _registry() -> dict[str, Any]:
    from airline_delays.schema import built_layers

    layers = built_layers(paths.REPO_ROOT)
    return {
        "layers": len(layers),
        "columns_total": sum(len(columns) for columns in layers.values()),
        "columns_by_layer": {name: len(columns) for name, columns in layers.items()},
    }


def _external() -> dict[str, int]:
    out = {}
    for path in sorted(paths.EXTERNAL.glob("*.csv")):
        with path.open(encoding="utf-8") as handle:
            out[path.stem] = sum(1 for _ in handle) - 1
    return out


def _fixture() -> dict[str, Any]:
    import pandas as pd

    sample = pd.read_parquet(paths.FIXTURES / "vra_sample.parquet", columns=["route", "year"])
    return {
        "legs": len(sample),
        "routes": int(sample["route"].nunique()),
        "years": sorted(
            int(y) for y in sample["year"].dropna().unique() if y in {2004, 2009, 2012}
        ),
    }


def _decisions() -> dict[str, Any]:
    text = (paths.REPO_ROOT / "DECISIONS.md").read_text(encoding="utf-8")
    return {"n_adrs": len(re.findall(r"^## ADR-\d{4}", text, flags=re.MULTILINE))}


def build(previous: dict[str, Any] | None = None) -> dict[str, Any]:
    """Every headline number, read from the artefacts under `root`."""
    if previous is None and SUMMARY_PATH.exists():
        previous = _json(SUMMARY_PATH)
    previous = previous or {}
    summary = {
        "reconstruction": _reconstruction(previous),
        "article_panel": _article_panel(),
        "published": _published(),
        "estimation": _estimation(),
        "robustness": _robustness(),
        "prediction": _prediction(),
        "theory": _theory(),
        "exhibits": _exhibits(),
        "entry_event_study": _entry_event_study(),
        "registry": _registry(),
        "external": _external(),
        "fixture": _fixture(),
        "decisions": _decisions(),
    }
    summary["meta"] = {
        "generated_by": "airline-delays summary",
        "git_commit": git_commit(paths.REPO_ROOT, short=True),
        "inputs": [
            "data/raw/manifest.json",
            "data/staged/manifest.json (when present)",
            "data/analysis/manifest.json",
            "data/analysis/panel_manifest.json",
            "data/analysis/article_panel_manifest.json",
            "data/analysis/*.parquet",
            "src/airline_delays/estimation/published.json",
            "reports/requirements.json",
            "reports/replication/{summary,results,robustness,exclusion,identification,specification_curve}.json",
            "reports/prediction/{dataset,rolling,fixed,leakage,complexity_ladder,xgboost_tuning}.json",
            "reports/theory/{model,figures,unified,extensions,discussions}.json",
            "reports/exhibits/{delay_by_year,magnitudes,prediction_horizons}.json",
            "reports/extensions/entry_event_study.json",
            "data/external/*.csv",
            "tests/fixtures/vra_sample.parquet",
            "DECISIONS.md",
        ],
        "note": "No timestamp on purpose: a rerun on an unchanged tree changes nothing but meta.",
    }
    return summary


def write(path: Path = SUMMARY_PATH) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(build(), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def check(path: Path = SUMMARY_PATH) -> list[str]:
    """Differences between the committed summary and a rebuild, ignoring `meta`."""
    if not path.exists():
        return [f"{path} does not exist; run `airline-delays summary`"]
    committed = _json(path)
    fresh = build(previous=committed)
    committed.pop("meta", None)
    fresh.pop("meta", None)
    problems = []
    for key in sorted(set(committed) | set(fresh)):
        if committed.get(key) != fresh.get(key):
            problems.append(f"{key}: committed value differs from a rebuild")
    return problems
