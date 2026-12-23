#!/usr/bin/env python
"""What moved between two stored runs of the predictor: before, after, difference.

A run replaces the files of the one before it. This script reads the earlier files from the
history, with `git show`, and the later ones from the working tree, and writes every score of
the 16 rolling cells and of the fixed split side by side, with every value of
`reports/summary.json` that comes from the predictor and moved. It fits nothing.

Outputs: ``reports/prediction/run_comparison.json`` and the same content as a page,
``reports/prediction/run_comparison.md``.

Usage::

    uv run python scripts/compare_prediction_runs.py --before 8df9bfb
    uv run python scripts/compare_prediction_runs.py --render    # the page, from the JSON alone
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "prediction" / "run_comparison.json"
METRICS = ("auc", "pr_auc", "brier", "best_iteration")
HORIZONS = {"D-1": "day ahead", "H-1": "inbound delay known"}


def load(name: str, revision: str | None) -> dict[str, Any]:
    """A JSON file of `reports/`, from a revision or, without one, from the working tree."""
    if revision is None:
        return json.loads((ROOT / "reports" / name).read_text(encoding="utf-8"))
    command = ["git", "-C", str(ROOT), "show", f"{revision}:reports/{name}"]
    return json.loads(subprocess.run(command, check=True, capture_output=True, text=True).stdout)


def leaves(node: Any, prefix: str) -> dict[str, Any]:
    """Every value under `node`, by its dotted key."""
    if isinstance(node, dict):
        return {k: v for key in node for k, v in leaves(node[key], f"{prefix}.{key}").items()}
    return {prefix: node}


def describe(revision: str | None) -> dict[str, Any]:
    meta = load("prediction/rolling.json", revision)["meta"]
    dataset = load("prediction/dataset.json", revision)
    return {
        "git_commit": meta["git_commit"],
        "generated_at": meta["generated_at"],
        "table_sha256": dataset.get("table_sha256"),
        "checks_stored": len(load("prediction/leakage.json", revision)["checks"]),
        "total_seconds": dataset["runtime"]["total_seconds"],
        "dataset_build_seconds": dataset["runtime"]["dataset_build_seconds"],
    }


def cells(name: str, revision: str) -> list[dict[str, Any]]:
    """One entry per fold, target and horizon, with each metric before and after."""
    settings = [
        {key: load(name, side)["meta"][key] for key in ("params", "early_stopping_rounds")}
        for side in (revision, None)
    ]
    if settings[0] != settings[1]:
        raise ValueError(f"the two runs do not use the same settings: {settings}")
    pairs = zip(load(name, revision)["folds"], load(name, None)["folds"], strict=True)
    out = []
    for before, after in pairs:
        same = [(fold["name"], fold["target"], fold["n_test"]) for fold in (before, after)]
        if same[0] != same[1]:
            raise ValueError(f"the two runs do not test the same flights: {same}")
        for horizon in HORIZONS:
            old, new = before["models"][horizon], after["models"][horizon]
            entry = {"fold": after["name"], "target": after["target"], "horizon": horizon}
            entry.update({key: {"before": old[key], "after": new[key]} for key in METRICS})
            out.append(entry)
    return out


def summary_changes(revision: str) -> dict[str, dict[str, Any]]:
    """The values of `reports/summary.json` that come from the predictor and differ."""
    sides = []
    for side in (load("summary.json", revision), load("summary.json", None)):
        found = leaves(side["prediction"], "prediction")
        gains = {k: v for k, v in side["exhibits"].items() if k.startswith("inbound_delay_known")}
        sides.append({**found, **leaves(gains, "exhibits")})
    before, after = sides
    return {
        key: {"before": before.get(key), "after": value}
        for key, value in after.items()
        if before.get(key) != value
    }


def largest_moves(rows: list[dict[str, Any]]) -> dict[str, float]:
    return {
        key: max(abs(row[key]["after"] - row[key]["before"]) for row in rows)
        for key in ("auc", "pr_auc", "brier")
    }


def compare(revision: str) -> dict[str, Any]:
    rolling = cells("prediction/rolling.json", revision)
    return {
        "written_by": "scripts/compare_prediction_runs.py",
        "before": describe(revision),
        "after": describe(None),
        "largest_move_rolling": largest_moves(rolling),
        "rolling": rolling,
        "fixed": cells("prediction/fixed.json", revision),
        "summary": summary_changes(revision),
    }


def table(rows: list[dict[str, Any]], first: str) -> list[str]:
    lines = [
        f"| {first} | horizon | AUC before | AUC after | change | PR-AUC before | PR-AUC after |"
        + " Brier before | Brier after | trees before | trees after |",
        "|" + "---|" * 11,
    ]
    for row in rows:
        name = (
            row["fold"].removeprefix("rolling_") if first == "test year" else f"`{row['target']}`"
        )
        auc, pr, brier, trees = (row[key] for key in METRICS)
        lines.append(
            f"| {name} | {HORIZONS[row['horizon']]} | {auc['before']:.4f} | {auc['after']:.4f} "
            f"| {auc['after'] - auc['before']:+.4f} | {pr['before']:.4f} | {pr['after']:.4f} "
            f"| {brier['before']:.4f} | {brier['after']:.4f} "
            f"| {trees['before']} | {trees['after']} |"
        )
    return lines


def render(document: dict[str, Any]) -> str:
    before, after, moves = (document[k] for k in ("before", "after", "largest_move_rolling"))
    lines = [
        "# Two stored runs of the predictor, side by side",
        "",
        "Generated by `scripts/compare_prediction_runs.py` from the files of the two runs. The",
        "folds, the test flights, the learner's settings and the seed are the same. `trees` is the",
        "round that early stopping kept.",
        "",
        "| | before | after |",
        "|---|---|---|",
    ]
    for key, label in {
        "generated_at": "written",
        "git_commit": "commit",
        "table_sha256": "digest of the modelling table",
        "checks_stored": "leakage and integrity checks stored",
        "total_seconds": "seconds, the whole run",
        "dataset_build_seconds": "seconds, the build of the table",
    }.items():
        cells_ = (
            f"{run[key]:,}" if isinstance(run[key], float) else run[key] for run in (before, after)
        )
        lines.append(f"| {label} | " + " | ".join(str(c or "not recorded") for c in cells_) + " |")
    lines += [
        "",
        "The seconds are what each run measured on one machine, not a promise.",
        "",
        "## Rolling origin",
        "",
        f"The largest change over the {len(document['rolling'])} cells is {moves['auc']:.4f} in AUC, "
        + f"{moves['pr_auc']:.4f} in PR-AUC and {moves['brier']:.4f} in Brier.",
        "",
        *table(document["rolling"], "test year"),
        "",
        "## Fixed split",
        "",
        *table(document["fixed"], "target"),
        "",
        "## Values of `reports/summary.json` that moved",
        "",
        "| key | before | after |",
        "|---|---|---|",
    ]
    for key, value in document["summary"].items():
        old, new = (
            v if not isinstance(v, float) else f"{v:.4f}" if v < 1 else f"{v:,}"
            for v in value.values()
        )
        lines.append(f"| `{key}` | {old} | {new} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--before", help="the revision that holds the earlier run")
    choice.add_argument("--render", action="store_true", help="only rewrite the page")
    args = parser.parse_args(argv)
    if args.before:
        OUT.write_text(json.dumps(compare(args.before), indent=2) + "\n", encoding="utf-8")
    document = json.loads(OUT.read_text(encoding="utf-8"))
    OUT.with_suffix(".md").write_text(render(document), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
