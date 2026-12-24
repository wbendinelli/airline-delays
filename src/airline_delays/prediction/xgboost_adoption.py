"""Two checks before the searched settings of XGBoost are adopted by the predictor.

**[Extension]** on the flight-level predictor, and a pilot. It estimates nothing of the article
and changes no setting of `prediction.train`. The adoption that followed is ADR-0035.

**What it follows.** The protocol is `docs/notes/xgboost-adoption-checks-2026-12-24.md`, committed
before this module and before any fit. "Section" in the comments below is a heading of that note.

**The three settings.** `stored` is the predictor's own before ADR-0035
(`train.settings_before_adr_0035`). `single` is the stored one with one-hot
splits for every category and nothing else changed. `chosen` is what the search of
`prediction.xgboost_tuning` froze for each horizon.

**What it does**, in four stages:

1. `single`, check 1: fits the single change on the two steps of the search, five seeds, with the
   search's own fit function.
2. `freeze` sets those fits beside the ones the search kept and writes the candidate of each
   horizon.
3. `path`, check 2: fits the three settings on the eight test years through the predictor's own
   `train`. It refuses to start unless the file of the candidates is committed and is what the fits
   give. It stops at gate 0 if the stored setting does not repeat the stored run, and after the
   first test year if the whole would take too long.
4. `report` reads the kept fits and writes the readings. `path` ends with it.

**What it reads.** The modelling table under `data/derived/ml/`, whose digest is checked before any
fit, and, under `reports/prediction/`, the stored run of the time, kept as
`rolling_before_adr_0035.json`, and the files of the search: its fits, its choice and its report.

**What it writes**, under `reports/prediction/`: `xgboost_adoption_fits.jsonl`, one line for each
fit, added as the fit ends, so that a second start makes only the missing ones;
`xgboost_adoption_candidates.json`, the frozen candidates; and the report, `xgboost_adoption` with
the endings `.json` and `.md`.

**How to run it.** `just xgboost-adoption single`, then `freeze`, a commit, then `path`. The recipe
is::

    uv run python -m airline_delays.prediction.xgboost_adoption <stage>
"""

from __future__ import annotations

import argparse
import json
import math
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Any

from airline_delays.prediction import complexity_ladder as cl
from airline_delays.prediction import complexity_ladder_diagnostics as cd
from airline_delays.prediction import dataset as ds
from airline_delays.prediction import split as sp
from airline_delays.prediction import train as tx
from airline_delays.prediction import xgboost_tuning as xt

if TYPE_CHECKING:  # pragma: no cover - typing only
    import numpy as np
    import pandas as pd

PROTOCOL = "docs/notes/xgboost-adoption-checks-2026-12-24.md"
REPORT_NAME = "xgboost_adoption"

# Section "The three settings".
SETTINGS: tuple[str, ...] = ("stored", "single", "chosen")
LABEL: dict[str, str] = {"stored": "stored", "single": "single change", "chosen": "chosen"}
"""The names of the settings as the page prints them."""

SINGLE: dict[str, Any] = {"max_cat_to_onehot": xt.ONEHOT[1]}
"""What the single change alters in the settings before ADR-0035."""

# Section "What is judged".
FEWEST_GAINS = 5
"""The years with a gain in AUC, of eight, that the criterion asks for."""

# Section "What is described, with no rule on it".
TOP: tuple[int, ...] = (5, 10, 20)
"""The parts of the ranking that are read, in percent of the flights of the test year."""

# Section "The time".
LONGEST_HOURS = 6.0
"""The estimate of check 2, in hours, above which it stops."""

HORIZONS = xt.HORIZONS
GATED: tuple[str, ...] = cl.SCORES
"""The scores that gate 0 compares: all that the stored run holds."""

Record = dict[str, Any]
"""A piece of a JSON file."""


# --------------------------------------------------- check 1: the rule and the candidates


def single_tasks() -> list[xt.Task]:
    """The 20 fits of check 1, built as the search builds its own."""
    names = {horizon: ("single",) for horizon in HORIZONS}
    return xt.search_tasks({"single": SINGLE}, names, xt.SEEDS)


def width(values: Sequence[float]) -> float:
    """The largest minus the smallest."""
    return max(values) - min(values)


def level(lead: float, spreads: Sequence[float]) -> bool:
    """Whether a lead is not wider than the larger of the spreads."""
    return lead <= max(spreads)


def candidate(
    searched: Sequence[Record], own: Sequence[Record], choice: Record, horizon: str
) -> Record:
    """The rule of check 1 at one horizon: its numbers and the setting it keeps.

    `searched` holds the fits of the search and `own` those of this module. Both kinds are read by
    the search's own second pass.
    """
    trials = {
        "stored": xt.STORED,
        "single": "single",
        "chosen": choice["horizons"][horizon]["chosen"],
    }
    fits = [fit for fit in (*searched, *own) if fit["stage"] == "search"]
    rows = {row["setting"]: row for row in xt.second_pass(fits, horizon, list(trials.values()))}
    settings: Record = {}
    for setting, trial in trials.items():
        row = rows[trial]
        if row["fits"] != len(xt.SEEDS) * len(xt.STEPS):
            raise RuntimeError(f"the search years of {setting} {horizon} are not finished")
        scores = [
            fit["scores"] for fit in fits if fit["horizon"] == horizon and fit["setting"] == trial
        ]
        settings[setting] = {
            "trial": trial,
            "mean_log_loss": row["mean_log_loss"],
            "by_seed": row["by_seed"],
            "spread": width(list(row["by_seed"].values())),
            **{f"mean_{name}": xt._mean([s[name] for s in scores]) for name in cl.SCORES},
            "trees": row["trees"],
        }
    lead = settings["single"]["mean_log_loss"] - settings["chosen"]["mean_log_loss"]
    is_level = level(lead, [settings[name]["spread"] for name in ("single", "chosen")])
    kept = "single" if is_level else "chosen"
    return {
        "settings": settings,
        "lead_of_chosen": lead,
        "single_is_level": is_level,
        "candidate": kept,
        "changes": changes(choice, horizon, kept),
    }


def changes(choice: Record, horizon: str, setting: str) -> Record:
    """What a setting alters, at one horizon, in the settings before ADR-0035."""
    if setting == "chosen":
        return dict(choice["horizons"][horizon]["changes"])
    return dict(SINGLE) if setting == "single" else {}


def candidates(searched: Sequence[Record], own: Sequence[Record], choice: Record) -> Record:
    """The document that is frozen: the rule at each horizon and the setting it keeps."""
    document = {
        "protocol": PROTOCOL,
        "target": cl.TARGET,
        "table_sha256": cl.TABLE_SHA256,
        "versions": cl._versions(),
        "seeds": xt.SEEDS,
        "horizons": {h: candidate(searched, own, choice, h) for h in HORIZONS},
    }
    return json.loads(json.dumps(document))


def _files(out_dir: Path) -> tuple[list[Record], list[Record], Record]:
    """The kept fits of the search, those of this module, and the frozen choice of the search."""
    return (
        xt.read_fits(cl.REPORT_DIR / f"{xt.REPORT_NAME}_trials.jsonl"),
        xt.read_fits(out_dir / f"{REPORT_NAME}_fits.jsonl"),
        json.loads((cl.REPORT_DIR / f"{xt.REPORT_NAME}_choice.json").read_text(encoding="utf-8")),
    )


def run_single(root: Path, out_dir: Path) -> list[Record]:
    """The fits of check 1."""
    path = out_dir / f"{REPORT_NAME}_fits.jsonl"
    return xt.make(single_tasks(), root, path, xt.new_start(root))


def run_freeze(out_dir: Path) -> Record:
    """Write the file of the candidates. It is then committed by hand."""
    document = candidates(*_files(out_dir))
    cl._write(out_dir / f"{REPORT_NAME}_candidates.json", document)
    for horizon, entry in document["horizons"].items():
        print(
            f"{horizon}: candidate {entry['candidate']}, lead of the chosen settings "
            f"{entry['lead_of_chosen']:.6f}, spreads {entry['settings']['single']['spread']:.6f} "
            f"and {entry['settings']['chosen']['spread']:.6f}",
            flush=True,
        )
    return document


# ------------------------------------------------------- check 2: one fit on the path


def top_of(y: np.ndarray, p: np.ndarray, percent: int) -> Record:
    """The flights with the highest predicted risk, as many as `percent` of all, rounded up.

    The sort is stable, so flights with one probability keep the order they come in, which is that
    of the modelling table. `tied` counts the flights that share the probability of the last one
    taken, and `tied_inside` those of them that are taken.
    """
    import numpy as np

    taken = -(-len(y) * percent // 100)
    order = np.argsort(-p, kind="stable")[:taken]
    last = p[order[-1]]
    return {
        "flights": int(taken),
        "late": int(y[order].sum()),
        "tied": int((p == last).sum()),
        "tied_inside": int((p[order] == last).sum()),
    }


def fit_path(
    train: pd.DataFrame,
    stop: pd.DataFrame,
    scored: pd.DataFrame,
    horizon: str,
    params: Record,
    threads: int = cl.THREADS,
) -> Record:
    """Fit one setting through the predictor's own `train` and score it on `scored`.

    Called as the search calls its `fit_one`. The stopping rule is the predictor's: the score that
    the library logs on `stop`. The record keeps the trees kept and grown, the limit, the scores,
    the top of the ranking and the seconds of the fit.
    """
    fitted = tx.train(
        train,
        stop,
        horizon=horizon,
        target=cl.TARGET,
        params=tx.settings_before_adr_0035(params),
        n_jobs=threads,
    )
    y, p = cd._y(scored), fitted.predict(scored)
    return {
        "n_train": fitted.n_train,
        "n_stop": fitted.n_valid,
        "trees": cd._trees(fitted),
        "trees_grown": int(fitted.model.get_booster().num_boosted_rounds()),
        "limit": int(fitted.params["n_estimators"]),
        "scores": cd.scores(y, p),
        "top": {str(percent): top_of(y, p, percent) for percent in TOP},
        "seconds": round(fitted.seconds, 2),
    }


def path_tasks(choice: Record, settings: Sequence[str], years: Sequence[int]) -> list[xt.Task]:
    """The fits of check 2 for these settings and test years, both horizons, seed 0."""
    return [
        xt.Task("path", horizon, fold, name, 0, tuple(changes(choice, horizon, name).items()))
        for fold in sp.rolling_origin(tuple(years))
        for horizon in HORIZONS
        for name in settings
    ]


# ------------------------------------------------------------- check 2: gate 0 and time


def gate(fits: Sequence[Record], stored: Record) -> list[Record]:
    """Gate 0: the stored setting here against the stored run, cell by cell, in every digit."""
    before = {
        (fold["test_years"][0], h): m for fold in stored["folds"] for h, m in fold["models"].items()
    }
    here = {
        (f["year"], f["horizon"]): f
        for f in fits
        if (f["stage"], f["setting"]) == ("path", "stored")
    }
    if set(here) != set(before):
        raise RuntimeError("the stored setting is not fitted in every cell of the stored run")
    rows = []
    for (year, horizon), old in sorted(before.items(), key=lambda item: (item[0][1], item[0][0])):
        new = here[year, horizon]
        differences = {name: new["scores"][name] - old[name] for name in GATED}
        rows.append(
            {
                "horizon": horizon,
                "test_year": year,
                "trees_stored": old["best_iteration"] + 1,
                "trees_here": new["trees"],
                "differences": differences,
                "equal": new["trees"] == old["best_iteration"] + 1
                and not any(differences.values()),
            }
        )
    return rows


def growths(finals: Sequence[Record], horizon: str) -> dict[str, float]:
    """For each setting, the seconds of all test years over those of the first.

    From the final fits of the search. The single change was not in them and takes the larger.
    """

    def seconds(setting: str, years: Sequence[int]) -> float:
        """The seconds of one setting in these years, over the seeds."""
        return math.fsum(
            fit["seconds"]
            for fit in finals
            if (fit["stage"], fit["horizon"], fit["setting"]) == ("final", horizon, setting)
            and fit["year"] in years
        )

    every = sp.ROLLING_TEST_YEARS
    found = {name: seconds(name, every) / seconds(name, every[:1]) for name in xt.SETTINGS}
    return {**found, "single": max(found.values())}


def estimate(fits: Sequence[Record], finals: Sequence[Record]) -> float:
    """The hours all 48 fits should take, from those of the first test year."""
    growth = {horizon: growths(finals, horizon) for horizon in HORIZONS}
    return (
        math.fsum(
            fit["seconds_total"] * growth[fit["horizon"]][fit["setting"]]
            for fit in fits
            if (fit["stage"], fit["year"]) == ("path", sp.ROLLING_TEST_YEARS[0])
        )
        / 3600
    )


def run_path(root: Path, out_dir: Path) -> Record:
    """Check the freeze, make the fits of check 2 in the protocol's order, write the report."""
    path = out_dir / f"{REPORT_NAME}_fits.jsonl"
    searched, own, choice = _files(out_dir)
    commit = xt.frozen(
        out_dir / f"{REPORT_NAME}_candidates.json", candidates(searched, own, choice)
    )
    print(f"candidates frozen at {commit}", flush=True)
    start = xt.new_start(root)
    every = sp.ROLLING_TEST_YEARS
    fits = xt.make(path_tasks(choice, ("stored",), every), root, path, start, fit_path)
    unequal = [row for row in gate(fits, xt._stored()) if not row["equal"]]
    if unequal:
        raise RuntimeError(f"gate 0: {len(unequal)} cells differ from the stored run: {unequal}")
    print("gate 0: every cell repeats the stored run", flush=True)
    fits = xt.make(path_tasks(choice, SETTINGS, every[:1]), root, path, start, fit_path)
    hours = estimate(fits, searched)
    print(f"check 2 estimated at {hours:.2f} h", flush=True)
    if hours > LONGEST_HOURS:
        raise RuntimeError(f"check 2 is estimated at {hours:.1f} hours")
    xt.make(path_tasks(choice, SETTINGS, every), root, path, start, fit_path)
    return run_report(out_dir)


# ----------------------------------------------------------------------- the report


def read_fit(fit: Record) -> Record:
    """The described readings of one fit of check 2, from what its line keeps."""
    scores = fit["scores"]
    late = scores["late"]
    return {
        **{name: scores[name] for name, _ in xt.PRINTED},
        "trees": fit["trees"],
        "trees_grown": fit["trees_grown"],
        "limit": fit["limit"],
        "near_limit": fit["limit"] - fit["trees_grown"] <= tx.EARLY_STOPPING_ROUNDS,
        "seconds": fit["seconds"],
        "late": late,
        "mean_predicted": scores["mean_predicted"],
        "level_difference": scores["mean_predicted"] - late,
        "brier_skill": 1.0 - scores["brier"] / (late * (1.0 - late)),
        "top": {
            percent: {
                **top,
                "late_share": top["late"] / top["flights"],
                "held": top["late"] / (late * scores["n"]),
                "times_the_year": top["late"] / top["flights"] / late,
            }
            for percent, top in fit["top"].items()
        },
    }


def compare(fits: Sequence[Record], tuning: Record, horizon: str, year: int) -> Record:
    """One cell: the readings of each setting, and each against the stored one.

    `tuning` is the report of the search, which holds the spreads. Only the judged scores have a
    verdict.
    """
    own = {
        fit["setting"]: read_fit(fit)
        for fit in fits
        if (fit["stage"], fit["horizon"], fit["year"]) == ("path", horizon, year)
    }
    if set(own) != set(SETTINGS):
        raise RuntimeError(f"the fits of {horizon} {year} are not finished")
    before = next(
        cell["scores"]
        for cell in tuning["cells"]
        if (cell["horizon"], cell["test_year"]) == (horizon, year)
    )
    against: Record = {}
    for setting in SETTINGS[1:]:
        against[setting] = {}
        for score, _ in xt.PRINTED:
            change = own[setting][score] - own["stored"][score]
            better = -change if score in ("brier", "log_loss") else change
            against[setting][score] = {"better_by": better}
            if score in xt.JUDGED:
                spread = before[score]["spread_stored"]
                against[setting][score] |= {
                    "spread": spread,
                    "verdict": xt.verdict(better, spread),
                }
    return {"horizon": horizon, "test_year": year, "settings": own, "against_stored": against}


def summarise(cells: Sequence[Record], setting: str) -> Record:
    """The counts of one setting at one horizon, and whether they meet the criterion."""
    summary: Record = {"years": len(cells)}
    for score, _ in xt.PRINTED:
        entries = [cell["against_stored"][setting][score] for cell in cells]
        differences = [entry["better_by"] for entry in entries]
        summary[score] = {
            "above_zero": sum(value > 0 for value in differences),
            "smallest": min(differences),
            "mean": xt._mean(differences),
            "largest": max(differences),
        }
        if score in xt.JUDGED:
            summary[score] |= {
                v: sum(entry["verdict"] == v for entry in entries)
                for v in ("gain", "within", "loss")
            }
    summary["meets_criterion"] = (
        summary["auc"]["gain"] >= FEWEST_GAINS and summary["brier"]["loss"] == 0
    )
    return summary


def build_report(
    fits: Sequence[Record], frozen: Record, choice: Record, tuning: Record, stored: Record
) -> Record:
    """Everything the page says, from the kept fits, the frozen files and the stored run."""
    cells = [
        compare(fits, tuning, horizon, year)
        for horizon in HORIZONS
        for year in sp.ROLLING_TEST_YEARS
    ]
    starts = {fit["start"]["started_at"]: fit["start"] for fit in fits}
    judged = {}
    for horizon in HORIZONS:
        own = [cell for cell in cells if cell["horizon"] == horizon]
        counts = {setting: summarise(own, setting) for setting in SETTINGS[1:]}
        kept = frozen["horizons"][horizon]["candidate"]
        judged[horizon] = {
            "candidate": kept,
            "criterion_met": counts[kept]["meets_criterion"],
            "counts": counts,
        }
    return {
        "protocol": PROTOCOL,
        "target": cl.TARGET,
        "table_sha256": cl.TABLE_SHA256,
        "versions": frozen["versions"],
        "starts": [starts[moment] for moment in sorted(starts)],
        "seconds": xt.clock(fits, ("search", "path")),
        "estimated_hours_of_check_2": None,
        "settings": {
            setting: {
                horizon: tx.settings_before_adr_0035(changes(choice, horizon, setting))
                for horizon in HORIZONS
            }
            for setting in SETTINGS
        },
        "check_1": frozen["horizons"],
        "gate_0": gate(fits, stored),
        "judged": judged,
        "cells": cells,
    }


def run_report(out_dir: Path) -> Record:
    """Write the JSON report and its page from what is kept."""
    searched, fits, choice = _files(out_dir)
    frozen = json.loads((out_dir / f"{REPORT_NAME}_candidates.json").read_text(encoding="utf-8"))
    tuning = json.loads((cl.REPORT_DIR / f"{xt.REPORT_NAME}.json").read_text(encoding="utf-8"))
    report = build_report(fits, frozen, choice, tuning, xt._stored())
    report["estimated_hours_of_check_2"] = estimate(fits, searched)
    path = out_dir / f"{REPORT_NAME}.json"
    cl._write(path, report)
    path.with_suffix(".md").write_text(render(report), encoding="utf-8")
    return report


# ------------------------------------------------------------------------- the page


def _by_setting(
    report: Record, names: Sequence[tuple[str, int]], signed: bool = False
) -> list[str]:
    """One row for each cell and, for each named reading and its digits, a column per setting."""
    head = ["horizon", "test year"]
    head += [f"{name.replace('_', ' ')}, {LABEL[s]}" for name, _ in names for s in SETTINGS]
    rows = []
    for cell in report["cells"]:
        row = [cell["horizon"], cell["test_year"]]
        for name, digits in names:
            values = [cell["settings"][setting][name] for setting in SETTINGS]
            row += [f"{v:+.{digits}f}" if signed else cd._f(v, digits) for v in values]
        rows.append(row)
    return cd._table(head, rows)


def _setting_lines(report: Record) -> list[str]:
    """The values in which the three settings differ."""
    columns: list[tuple[str, Mapping[str, Any]]] = [
        ("stored", report["settings"]["stored"]["D-1"]),
        ("single change", report["settings"]["single"]["D-1"]),
        *((f"chosen, {h}", report["settings"]["chosen"][h]) for h in HORIZONS),
    ]
    names = [*xt.SPACE, "n_estimators"]
    names = [name for name in names if any(name in values for _, values in columns)]
    rows = [
        [f"`{name}`", *(values.get(name, "library default") for _, values in columns)]
        for name in names
    ]
    return cd._table(("setting", *(name for name, _ in columns)), rows)


def _check_1_lines(report: Record) -> list[str]:
    """The table of the search years and the rule."""
    lines = cd._table(
        ("horizon", "setting", "log loss", "spread", "AUC", "PR-AUC", "Brier", "trees kept"),
        [
            (
                horizon,
                LABEL[setting] + (f", `{row['trial']}`" if setting != "single" else ""),
                cd._f(row["mean_log_loss"], 5),
                cd._f(row["spread"], 5),
                *(cd._f(row[f"mean_{name}"]) for name in cl.SCORES),
                f"{row['trees'][0]} to {row['trees'][-1]}",
            )
            for horizon, entry in report["check_1"].items()
            for setting, row in entry["settings"].items()
        ],
    )
    lines += [
        "The lead is the log loss of the single change minus that of the chosen settings. The single",
        "change is level if the lead is not wider than the larger of the two spreads.",
    ]
    lines += cd._table(
        ("horizon", "lead of the chosen", "larger spread", "single change is level", "candidate"),
        [
            (
                horizon,
                f"{entry['lead_of_chosen']:+.5f}",
                cd._f(max(entry["settings"][s]["spread"] for s in ("single", "chosen")), 5),
                "yes" if entry["single_is_level"] else "no",
                LABEL[entry["candidate"]],
            )
            for horizon, entry in report["check_1"].items()
        ],
    )
    return lines


def _count_lines(report: Record) -> list[str]:
    """The counts of the judged scores, the differences of all four, and the criterion."""
    pairs = [
        (horizon, setting, "candidate" if setting == entry["candidate"] else "beside it", counts)
        for horizon, entry in report["judged"].items()
        for setting, counts in entry["counts"].items()
    ]
    names = dict(xt.PRINTED)
    lines = cd._table(
        ("horizon", "setting", "role", "score", "gain", "within", "loss"),
        [
            (
                horizon,
                LABEL[setting],
                role,
                names[score],
                *(f"{counts[score][v]} of {counts['years']}" for v in ("gain", "within", "loss")),
            )
            for horizon, setting, role, counts in pairs
            for score in xt.JUDGED
        ],
    )
    lines += [
        f"The criterion asks for a gain in AUC in {FEWEST_GAINS} or more of the eight years and a loss in",
        "Brier in none. It is read for the candidate.",
    ]
    lines += cd._table(
        ("horizon", "candidate", "criterion"),
        [
            (horizon, LABEL[entry["candidate"]], "met" if entry["criterion_met"] else "not met")
            for horizon, entry in report["judged"].items()
        ],
    )
    lines += [
        "The differences to the stored setting over the eight years. Positive is better in every score.",
        "PR-AUC and log loss have no rule.",
    ]
    lines += cd._table(
        ("horizon", "setting", "score", "above zero", "smallest", "mean", "largest"),
        [
            (
                horizon,
                LABEL[setting],
                name,
                f"{counts[score]['above_zero']} of {counts['years']}",
                *(xt._signed(counts[score][v]) for v in ("smallest", "mean", "largest")),
            )
            for horizon, setting, _, counts in pairs
            for score, name in xt.PRINTED
        ],
    )
    return lines


def _score_lines(report: Record) -> list[str]:
    """The cells of each score, with the spread and the reading where the score is judged."""
    lines: list[str] = []
    for score, name in xt.PRINTED:
        judged = score in xt.JUDGED
        lines += [f"## {name[0].upper()}{name[1:]}, cell by cell"]
        head = ["horizon", "test year", *(LABEL[s] for s in SETTINGS)]
        head += [f"{LABEL[s]} better by" for s in SETTINGS[1:]]
        if judged:
            head += ["spread", *(f"reading, {LABEL[s]}" for s in SETTINGS[1:])]
        rows = []
        for cell in report["cells"]:
            against = [cell["against_stored"][s][score] for s in SETTINGS[1:]]
            row = [cell["horizon"], cell["test_year"]]
            row += [cd._f(cell["settings"][s][score]) for s in SETTINGS]
            row += [xt._signed(entry["better_by"]) for entry in against]
            if judged:
                row += [cd._f(against[0]["spread"]), *(entry["verdict"] for entry in against)]
            rows.append(row)
        lines += cd._table(head, rows)
    return lines


def _top_lines(report: Record) -> list[str]:
    """The top of the ranking, one table for each cut."""
    tops = [
        top
        for cell in report["cells"]
        for reading in cell["settings"].values()
        for top in reading["top"].values()
    ]
    split = [top for top in tops if top["tied"] > top["tied_inside"]]
    lines = [
        "## The top of the ranking",
        "",
        "The flights of the test year with the highest predicted risk. `late` is the share of them",
        "that were late, `held` the share of all late flights that they hold, and `times` the first",
        "divided by the year's share of late flights. Flights with one probability keep the order of",
        "the modelling table, and the number taken is rounded up.",
        "",
        f"In {len(split)} of the {len(tops)} cuts the last probability taken is shared by flights that",
        f"were left out. At most {max((t['tied'] for t in split), default=0)} flights share it.",
        "",
    ]
    for percent in TOP:
        lines += [f"### The first {percent}%"]
        head = ["horizon", "test year", "share late"]
        head += [f"{what}, {LABEL[s]}" for what in ("late", "held", "times") for s in SETTINGS]
        rows = []
        for cell in report["cells"]:
            own = [cell["settings"][s]["top"][str(percent)] for s in SETTINGS]
            rows.append(
                (
                    cell["horizon"],
                    cell["test_year"],
                    cd._f(cell["settings"]["stored"]["late"]),
                    *(cd._f(top["late_share"]) for top in own),
                    *(cd._f(top["held"]) for top in own),
                    *(cd._f(top["times_the_year"], 2) for top in own),
                )
            )
        lines += cd._table(head, rows)
    return lines


def _fit_lines(report: Record) -> list[str]:
    """The trees and the seconds of every fit of check 2, and those that ended near the limit."""
    lines = ["## Trees kept and seconds", "", "One fit in each cell, seed 0."]
    lines += _by_setting(report, (("trees", 0), ("seconds", 1)))
    near = [
        f"{cell['horizon']} {cell['test_year']} {LABEL[setting]}"
        for cell in report["cells"]
        for setting, reading in cell["settings"].items()
        if reading["near_limit"]
    ]
    lines += [
        (
            f"Fits that ended within {tx.EARLY_STOPPING_ROUNDS} rounds of their limit of trees: "
            f"{', '.join(near) or 'none'}."
        ),
        "",
    ]
    return lines


def _gate_lines(report: Record) -> list[str]:
    """Gate 0, cell by cell."""
    rows = report["gate_0"]
    lines = [
        "## Gate 0",
        "",
        "The stored setting fitted again against the stored run. The difference is this run minus the",
        f"stored one. {sum(row['equal'] for row in rows)} of {len(rows)} cells are equal in every digit.",
    ]
    lines += cd._table(
        ("horizon", "test year", "trees, stored run", "trees, here", "AUC", "PR-AUC", "Brier"),
        [
            (
                row["horizon"],
                row["test_year"],
                row["trees_stored"],
                row["trees_here"],
                *(f"{row['differences'][name]:+.6f}" for name in GATED),
            )
            for row in rows
        ],
    )
    return lines


def render(report: Record) -> str:
    """The page; every number in it comes from the report."""
    lines = [
        "# Two checks before the searched settings are adopted: the readings",
        "",
        "**[Extension]** A pilot on the flight-level predictor. The protocol is",
        f"`{PROTOCOL}`. This page is written by",
        "`src/airline_delays/prediction/xgboost_adoption.py`. It gives readings and no",
        "interpretation.",
        "",
        "## The three settings",
        "",
        "Every setting that is not in the table is the predictor's in all three.",
    ]
    lines += _setting_lines(report)
    lines += [
        "## Check 1: the single change on the search years",
        "",
        "Means over five seeds and the scored years 2004 and 2005. The spread is the largest minus the",
        "smallest, over the seeds, of the mean log loss of the two years.",
    ]
    lines += _check_1_lines(report)
    lines += _gate_lines(report)
    lines += [
        "## Check 2: the counts on the predictor's own path",
        "",
        "One seed, against the stored setting on the same path. A gain or a loss is wider than the",
        "spread of the stored setting's five seeds in the search.",
    ]
    lines += _count_lines(report)
    lines += _score_lines(report)
    lines += [
        "## The Brier score against the year's share",
        "",
        "One minus the ratio of the Brier score to that of always answering the test year's share of",
        "late flights.",
    ]
    lines += _by_setting(report, (("brier_skill", 4),), signed=True)
    lines += [
        "## The level of the predictions",
        "",
        "The mean predicted risk minus the test year's share of late flights.",
    ]
    lines += _by_setting(report, (("level_difference", 4),), signed=True)
    lines += _top_lines(report)
    lines += _fit_lines(report)
    lines += ["## Conditions"]
    lines += cd._table(
        ("check", "fits", "minutes fitting", "minutes with scoring", "minutes on the clock"),
        [
            (name, times["fits"], *(cd._f(times[f"minutes_{k}"], 1) for k in xt._CLOCKS))
            for name, times in zip(("1", "2"), report["seconds"].values(), strict=True)
        ],
    )
    lines += [
        (
            f"- Check 2 was estimated at {report['estimated_hours_of_check_2']:.2f} hours after its first test"
            " year."
        ),
        f"- Table `{report['table_sha256']}`.",
        f"- {', '.join(f'{name} {value}' for name, value in report['versions'].items())}.",
        *(
            f"- Started {start['started_at']} at commit `{start['git_commit']}`, load average "
            f"{start['load_average']:g}."
            for start in report["starts"]
        ),
    ]
    return "\n".join(lines).replace("\n\n\n", "\n\n") + "\n"


def main(argv: list[str] | None = None) -> int:
    """The command line: one stage at a time."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("stage", choices=("single", "freeze", "path", "report"))
    parser.add_argument("--dataset-dir", type=Path, default=ds.DATASET_DIR)
    parser.add_argument("--out", type=Path, default=cl.REPORT_DIR)
    args = parser.parse_args(argv)
    if args.stage == "single":
        run_single(args.dataset_dir, args.out)
    elif args.stage == "freeze":
        run_freeze(args.out)
    elif args.stage == "path":
        run_path(args.dataset_dir, args.out)
    else:
        run_report(args.out)
    return 0


if __name__ == "__main__":  # pragma: no cover - entry point
    raise SystemExit(main())
