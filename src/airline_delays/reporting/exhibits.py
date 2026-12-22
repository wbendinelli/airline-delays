"""The evidence exhibits: ``reports/exhibits/``, five figures and the numbers behind them.

``airline-delays exhibits`` reads committed files only (the fact table, the
article's estimation panel, ``results.json`` and ``robustness.json`` of ``reports/replication/``,
``reports/prediction/*.json`` and ``data/external/events.csv``) and writes one
JSON per exhibit, one SVG drawn from that JSON, and ``results.md``. It is
deterministic: no timestamp and no commit reaches the files.

1. **Late arrivals by year.** All carriers, every route of the replication
   universe (ADR-0002), under the article's reading of an empty actual time
   (ADR-0012), with events of ``events.csv`` under the series.
2. **Concentration in percentage points.** The article's regressand is
   ``ln[p / (1 - p)]``, so a change ``dx`` in a regressor moves the share from
   ``p`` to ``L(ln[p / (1 - p)] + b dx)``, with ``L`` the logistic function. The
   article reports ``b``. The percentage points are this repository's reading.
3. **What the predictor knows, and when.** The two horizons by test year, as
   stored by ``airline-delays predict``; nothing is refitted.
4. **Calibration by test year.** Predicted probability against the observed share of
   late flights in all eight folds, from the stored ``calibration.json``.
5. **The market-structure coefficients under each choice.** The four coefficients of Table 3,
   column (2), as published, as re-estimated with the article's errors and with errors clustered
   by route, and the least-squares ones of Table 6, column (2), each with ``b +- 1.96 se``.
   Clustering also sets the weight of the second step, so those coefficients move a little.
"""

from __future__ import annotations

import json
import math
import textwrap
from datetime import date
from html import escape
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import norm

from airline_delays import paths

EXHIBITS_REPORTS: Path = paths.REPORTS / "exhibits"
GENERATED_BY = "airline-delays exhibits"
CONFIDENCE_LEVEL = 0.95

#: The events drawn in exhibit 1: ``event`` in ``data/external/events.csv`` -> English label.
#: The rule: the first flight of each low-cost carrier the file records, and each merger
#: between domestic carriers once, at its announcement or signature.
EVENTS: dict[str, str] = {
    "Gol Linhas Aereas - primeiro voo comercial": "Low-cost carrier Gol starts flying",
    "Gol anuncia compra da Varig (Nova Varig/VRG)": "Gol announces it will buy Varig",
    "Azul Linhas Aereas - primeiro voo comercial": "Low-cost carrier Azul starts flying",
    "TAM compra 100% da Pantanal (versao 19/12)": "TAM buys Pantanal",
    "Acordo de fusao Gol-Webjet - assinado": "Gol signs to buy Webjet",
    "Acordo de fusao Azul-Trip - assinado": "Azul and Trip sign to merge",
}
CRISIS = (
    "Apagao aereo - periodo regulatorio (inicio)",
    "Apagao aereo - periodo regulatorio (fim)",
)
CRISIS_LABEL = "Air traffic crisis"

REGRESSORS: dict[str, str] = {
    "rthhi": "Concentration on the route",
    "maxcthhi": "Concentration at the endpoint city",
}
CHANGES: dict[str, str] = {
    "within_route_sd": "one standard deviation within a route",
    "interquartile_range": "the interquartile range",
}
#: From this year the files record almost every actual time (exhibit 1 measures it).
RECORDED_FROM = 2010
#: Column (2) of Table 3: 2SGMM, regressand ODDS, with the two low-cost dummies.
TABLE, COLUMN = "table3", "2"
ESTIMATES: dict[str, str] = {"re_estimated": "replicated", "published": "published"}


def _json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _round(value: Any) -> Any:
    """Eight decimals for floats, everything else unchanged."""
    if isinstance(value, float | np.floating):
        return round(float(value), 8)
    if isinstance(value, dict):
        return {key: _round(item) for key, item in value.items()}
    if isinstance(value, list | tuple):
        return [_round(item) for item in value]
    return value


# ------------------------------------------------------------- exhibit 1
def _event_row(events: pd.DataFrame, name: str, label: str) -> dict[str, Any]:
    row = events.loc[events["event"] == name]
    if len(row) != 1:
        raise ValueError(f"events.csv carries {len(row)} rows named {name!r}, expected 1")
    record = row.iloc[0]
    return {
        "label": label,
        "event": record["event"],
        "date": record["date"],
        "type": record["type"],
        "source": record["source"],
        "url": record["url"],
        "confidence": record["confidence"],
    }


def delay_by_year() -> dict[str, Any]:
    """Late arrivals and mean arrival delay by year, and the events recorded in the period."""
    from airline_delays import fact as fact_mod

    columns = [
        "year",
        "realized",
        "arr_delay_obs",
        "arr_missing_actual",
        "arr_delayed_gt15",
        "arr_outliers",
        "sum_arr_delay_min",
    ]
    fact = pd.read_parquet(paths.ANALYSIS / "fact_group_route_month.parquet", columns=columns)
    by_year = fact.astype("float64").groupby("year").sum()
    flights = fact_mod.delay_denominator(by_year, "arr", empty_actual_means_on_time=True)
    years = {
        str(int(year)): {
            "arrivals": int(flights.loc[year]),
            "late_arrivals": int(row["arr_delayed_gt15"]),
            "share_late": row["arr_delayed_gt15"] / flights.loc[year],
            "mean_delay_min": row["sum_arr_delay_min"] / (flights.loc[year] - row["arr_outliers"]),
            "share_without_actual_time": row["arr_missing_actual"] / flights.loc[year],
        }
        for year, row in by_year.iterrows()
    }
    events = pd.read_csv(paths.EXTERNAL / "events.csv", dtype=str, keep_default_na=False)
    peak = max(years, key=lambda year: years[year]["share_late"])
    empty = {year: cell["share_without_actual_time"] for year, cell in years.items()}
    return {
        "universe": (
            "realised scheduled flights of line types N, R and E with DI 0 (ADR-0002), all "
            "carriers, every route of the fact table, not only the 27 nodes of the panels"
        ),
        "late": "arrival more than 15 minutes after the scheduled time",
        "empty_actual_means_on_time": True,
        "years": years,
        "peak_year": int(peak),
        "peak_share_late": years[peak]["share_late"],
        "first_year": int(min(years)),
        "last_year": int(max(years)),
        "last_year_share_late": years[max(years)]["share_late"],
        "first_year_with_recorded_times": int(min(y for y, share in empty.items() if share < 0.01)),
        "crisis": {
            "label": CRISIS_LABEL,
            "start": _event_row(events, CRISIS[0], "start"),
            "end": _event_row(events, CRISIS[1], "end"),
        },
        "events": [_event_row(events, name, label) for name, label in EVENTS.items()],
        "event_rule": (
            "the first flight of each low-cost carrier the file records, and each merger between "
            "domestic carriers once, at its announcement or signature"
        ),
        "inputs": ["data/analysis/fact_group_route_month.parquet", "data/external/events.csv"],
    }


# ------------------------------------------------------------- exhibit 2
def share_after(share: float | np.ndarray, shift: float) -> Any:
    """The share of late flights after its log-odds move by ``shift`` (inverse of ODDS)."""
    odds = np.asarray(share) / (1 - np.asarray(share)) * math.exp(shift)
    return odds / (1 + odds)


def effect(share: float, b: float, se: float, change: float) -> dict[str, Any]:
    """Percentage points for a change in a regressor, with the delta-method interval.

    With ``p1 = L(ln[p / (1 - p)] + b dx)``, ``d p1 / d b = dx p1 (1 - p1)``. The
    share ``p`` and the change ``dx`` are held as given numbers, so the
    interval carries the uncertainty of the coefficient alone. It is symmetric
    on the share, so for a coefficient near the 5% line it can reach zero when
    the test on ``b`` does not; ``ci95_mapped_pp`` sends the two ends of the
    interval of ``b`` through the same function and always agrees with that test.
    """
    after = float(share_after(share, b * change))
    points = 100 * (after - share)
    se_points = 100 * abs(change) * after * (1 - after) * se
    quantile = float(norm.ppf(0.5 + CONFIDENCE_LEVEL / 2))
    half = quantile * se_points
    mapped = sorted(
        100 * (float(share_after(share, (b + side * quantile * se) * change)) - share)
        for side in (-1, 1)
    )
    return {
        "b": b,
        "se": se,
        "share_after": after,
        "change_pp": points,
        "se_pp": se_points,
        "ci95_pp": [points - half, points + half],
        "ci95_mapped_pp": mapped,
    }


def column_sample(stats: dict[str, Any]) -> pd.DataFrame:
    """The route-months column (2) of Table 3 was estimated on.

    The table's shared sample and the column's variables both come from the
    estimation layer; as in ``estimators.fit``, a row needs all of them, which
    drops the months without lagged instruments. The result is refused unless it
    has the observations and routes that ``results.json`` records for the column.
    """
    from airline_delays.estimation import table3
    from airline_delays.estimation.sample import build_sample

    spec = next(spec for spec in table3.SPECS if str(spec.column) == COLUMN)
    needed = [spec.regressand, *spec.exog, *spec.endog, *spec.instruments]
    sample = build_sample().dropna(subset=needed)
    found = (len(sample), sample["od"].nunique())
    if found != (stats["n_obs"], stats["n_routes"]):
        raise ValueError(f"column {COLUMN}: sample {found} is not the estimated one; {stats}")
    return sample


def magnitudes() -> dict[str, Any]:
    """What a realistic change in each concentration does to the share of late flights."""
    results = _json(paths.REPLICATION_REPORTS / "results.json")
    cells = results[TABLE]["comparison"][COLUMN]["coefficients"]
    sample = column_sample(results[TABLE]["replicated"]["columns"][COLUMN]["stats"])
    late = 1 / (1 + np.exp(-sample["fsc_oddsarr"].to_numpy(dtype=np.float64)))
    mean_share = float(late.mean())
    regressors: dict[str, Any] = {}
    for name, label in REGRESSORS.items():
        values = sample[name].astype("float64")
        within = values - values.groupby(sample["od"]).transform("mean")
        q25, q75 = (float(values.quantile(q)) for q in (0.25, 0.75))
        changes = {"within_route_sd": float(within.std()), "interquartile_range": q75 - q25}
        effects: dict[str, Any] = {}
        for key, change in changes.items():
            effects[key] = {"change": change}
            for estimate, prefix in ESTIMATES.items():
                b, se = cells[name][f"{prefix}_b"], cells[name][f"{prefix}_se"]
                effects[key][estimate] = effect(mean_share, b, se, change) | {
                    "average_over_route_months_pp": float(
                        100 * (share_after(late, b * change) - late).mean()
                    )
                }
        regressors[name] = {
            "label": label,
            "article_label": cells[name]["label"],
            "article_stars": results[TABLE]["published"]["columns"][COLUMN]["stars"][name],
            "mean": float(values.mean()),
            "p25": q25,
            "p75": q75,
            "effects": effects,
        }
    return {
        "status": (
            "[Extension] This repository's reading of the article's coefficients. The article "
            "reports coefficients on the log-odds, not these percentage points."
        ),
        "specification": "Table 3, column (2): 2SGMM, regressand ODDS, HAC standard errors",
        "functional_form": "ODDS = ln[p / (1 - p)]; p1 = L(ln[p / (1 - p)] + b * change)",
        "interval": "95%, delta method on b: se(p1) = |change| * p1 * (1 - p1) * se(b)",
        "interval_mapped": (
            "the two ends of the 95% interval of b sent through the same form; it excludes zero "
            "exactly when b differs from zero at 5%, the article's own test"
        ),
        "share": "arrivals of the full-service carriers more than 15 minutes late",
        "definitions": {
            "within_route_sd": (
                "standard deviation of the measure after subtracting each route's own mean, "
                "over the estimation sample of the column; calendar months are not subtracted"
            ),
            "interquartile_range": (
                "75th minus 25th percentile over all route-months of the column's estimation sample"
            ),
            "average_over_route_months_pp": (
                "the same change applied to each route-month's own share, then averaged"
            ),
        },
        "sample": {
            "n_obs": len(sample),
            "routes": int(sample["od"].nunique()),
            "note": (
                "the re-estimated column (2) of Table 3; the published coefficients are read on "
                "the same route-months, because the article's own sample is not recorded row by row"
            ),
        },
        "mean_share_late": mean_share,
        "regressors": regressors,
        "inputs": [
            "reports/replication/results.json",
            "data/analysis/article_panel_route_month.parquet",
        ],
    }


# ------------------------------------------------------------- exhibit 3
def prediction_horizons() -> dict[str, Any]:
    """AUC and PR-AUC by test year for the two horizons, with the base rate."""
    rolling = _json(paths.PREDICTION_REPORTS / "rolling.json")
    dataset = _json(paths.PREDICTION_REPORTS / "dataset.json")
    landed = {str(row["year"]): row.get("prev_arr_known_h1_share") for row in dataset["by_year"]}
    years: dict[str, Any] = {}
    for fold in rolling["folds"]:
        year = str(fold["test_years"][0])
        day, known = fold["models"]["D-1"], fold["models"]["H-1"]
        years[year] = {
            "flights": fold["n_test"],
            "base_rate": fold["base_rate_test"],
            "D-1": {"auc": day["auc"], "pr_auc": day["pr_auc"]},
            "H-1": {"auc": known["auc"], "pr_auc": known["pr_auc"]},
            "gain_auc": known["auc"] - day["auc"],
            "gain_pr_auc": known["pr_auc"] - day["pr_auc"],
            "linked_share": fold["linked_share_test"],
            "inbound_landed_one_hour_before_share": landed[year],
        }
    out: dict[str, Any] = {
        "target": rolling["target"],
        "caveat": (
            "The result with the inbound delay known is a bound on what this feature adds in this "
            "model, because it uses the inbound leg's delay even where that leg had not landed."
        ),
        "years": years,
    }
    for key in ("gain_auc", "gain_pr_auc", "inbound_landed_one_hour_before_share"):
        values = [cell[key] for cell in years.values()]
        out[f"{key}_min"], out[f"{key}_max"] = min(values), max(values)
    recent = [
        cell["inbound_landed_one_hour_before_share"]
        for year, cell in years.items()
        if int(year) >= RECORDED_FROM
    ]
    out["inbound_landed_one_hour_before_recorded_years"] = {
        "years": [RECORDED_FROM, max(int(year) for year in years)],
        "share_min": min(recent),
        "share_max": max(recent),
    }
    out["inputs"] = ["reports/prediction/rolling.json", "reports/prediction/dataset.json"]
    return out


# ------------------------------------------------------------- exhibit 4
def prediction_calibration() -> dict[str, Any]:
    """Every stored calibration table, with its overall predicted and observed shares."""
    from airline_delays.prediction.evaluate import calibration_summary

    rolling = _json(paths.PREDICTION_REPORTS / "rolling.json")
    stored = _json(paths.PREDICTION_REPORTS / "calibration.json")
    fields = ("bin_low", "n", "share", "mean_predicted", "observed")
    years = {
        str(fold["test_years"][0]): {
            "late_in_training": fold["base_rate_train"],
            **{
                horizon: calibration_summary(rows)
                | {"bins": [{key: row[key] for key in fields} for row in rows]}
                for horizon, rows in stored[fold["name"]].items()
            },
        }
        for fold in rolling["folds"]
    }
    return {
        "target": rolling["target"],
        "gap": "observed minus mean predicted, as a share of the test flights",
        "years": years,
        "widest_day_ahead_gap_year": int(max(years, key=lambda y: abs(years[y]["D-1"]["gap"]))),
        "inputs": ["reports/prediction/calibration.json", "reports/prediction/rolling.json"],
    }


# ------------------------------------------------------------- exhibit 5
#: The four regressors, with the label drawn beside each.
STRUCTURE: dict[str, str] = {
    "rthhi": "Concentration on the route",
    "maxcthhi": "Concentration at the endpoint city",
    "lcc": "Low-cost carrier on the route",
    "maxalccfu": "Low-cost carrier at an endpoint city",
}
#: The rows of each regressor, top to bottom.
CHOICES: dict[str, str] = {
    "published": "published, the article's errors",
    "re_estimated": "re-estimated, the article's errors",
    "clustered_by_route": "re-estimated, clustered by route",
    "least_squares": "least squares, re-estimated, the article's errors",
}


def market_structure() -> dict[str, Any]:
    """The four coefficients with their 95% intervals, under each choice of :data:`CHOICES`."""
    results = _json(paths.REPLICATION_REPORTS / "results.json")
    robust = _json(paths.REPLICATION_REPORTS / "robustness.json")
    instrumented = results[TABLE]["comparison"][COLUMN]["coefficients"]
    ols = results["table6"]["comparison"][COLUMN]["coefficients"]
    route = robust["inference"][TABLE][COLUMN]["by_covariance"]["route"]["coefficients"]
    z = norm.ppf(0.5 + CONFIDENCE_LEVEL / 2)

    def cell(b: float, se: float) -> dict[str, Any]:
        return {"b": b, "se": se, "ci95": [b - z * se, b + z * se]}

    regressors = {
        name: {
            "label": label,
            "published": cell(
                instrumented[name]["published_b"], instrumented[name]["published_se"]
            ),
            "re_estimated": cell(
                instrumented[name]["replicated_b"], instrumented[name]["replicated_se"]
            ),
            "clustered_by_route": cell(route[name]["b"], route[name]["se"]),
            "least_squares": cell(ols[name]["replicated_b"], ols[name]["replicated_se"]),
            "least_squares_published": cell(ols[name]["published_b"], ols[name]["published_se"]),
        }
        for name, label in STRUCTURE.items()
    }
    return {
        "status": (
            "[Extension] The published coefficients are the article's; the errors clustered by "
            "route are not in it."
        ),
        "specification": (
            "Table 3, column (2), 2SGMM, and Table 6, column (2), least squares; regressand ODDS"
        ),
        "interval": "95%: b +- 1.96 standard errors, normal",
        "zero_rows_of_maxalccfu": robust["inference"][TABLE][COLUMN]["zero_rows"],
        "n_obs": robust["inference"][TABLE][COLUMN]["n_obs"],
        "regressors": regressors,
        "inputs": [
            "reports/replication/results.json",
            "reports/replication/robustness.json",
        ],
    }


# ------------------------------------------------------------- drawing
WIDTH = 7.2
LEFT, RIGHT = 0.085, 0.97


def _frame(height: float, title: str, subtitle: str, note: str, source: str) -> tuple[Any, Any]:
    """A figure with its header and its footer; returns it with its single axes, unplaced."""
    from airline_delays.theory.sapians_style import COLORS, new_figure

    fig, ax = new_figure(WIDTH, height)
    fig.text(
        0.02,
        1 - 0.12 / height,
        "\n".join(textwrap.wrap(title, 78)),
        fontsize=11,
        fontweight="bold",
        va="top",
        linespacing=1.25,
    )
    n_title = len(textwrap.wrap(title, 78))
    fig.text(
        0.02,
        1 - (0.2 + 0.2 * n_title) / height,
        "\n".join(textwrap.wrap(subtitle, 118)),
        fontsize=8,
        color=COLORS["muted"],
        va="top",
        linespacing=1.3,
    )
    footer = [*textwrap.wrap(note, 132), *textwrap.wrap(source, 132)]
    fig.text(
        0.02,
        0.08 / height,
        "\n".join(footer),
        fontsize=7,
        color=COLORS["muted"],
        va="bottom",
        linespacing=1.35,
    )
    return fig, ax


def _source(name: str) -> str:
    return f"Source: reports/exhibits/{name}.json; regenerate with `{GENERATED_BY}`."


def _place(ax: Any, height: float, bottom: float, top: float, left: float, right: float) -> None:
    """Place axes with the vertical limits in inches from the bottom of the figure."""
    ax.set_position((left, bottom / height, right - left, (top - bottom) / height))


def _calendar(day: str) -> float:
    """A date on an axis where the integer ``y`` is the 1st of January of year ``y``."""
    parsed = date.fromisoformat(day)
    start = date(parsed.year, 1, 1)
    return parsed.year + (parsed - start).days / ((date(parsed.year + 1, 1, 1) - start).days)


def draw_delay_by_year(data: dict[str, Any]) -> tuple[Any, str]:
    from airline_delays.theory.sapians_style import COLORS

    height = 5.2
    years = [int(year) for year in data["years"]]
    share = [100 * cell["share_late"] for cell in data["years"].values()]
    peak, last = data["peak_year"], data["last_year"]
    title = (
        f"Late arrivals peaked at {100 * data['peak_share_late']:.0f}% of flights in {peak}, "
        f"during the air traffic crisis, and were down to "
        f"{100 * data['last_year_share_late']:.0f}% by {last}"
    )
    switch = data["first_year_with_recorded_times"]
    fig, ax = _frame(
        height,
        title,
        "Share of flights arriving more than 15 minutes late, by year. Brazil, scheduled domestic "
        "flights that operated, all airlines and all routes.",
        f"Before {switch} a flight with no reported alteration counts as on time, so those years "
        f"are a floor; from {switch} the files record almost every arrival time. The events are "
        "dates, not estimated causes.",
        _source("delay_by_year").replace(
            "; regenerate", " and data/external/events.csv; regenerate"
        ),
    )
    _place(ax, height, 2.25, 4.15, LEFT, RIGHT)
    strip = fig.add_axes((LEFT, 0.85 / height, RIGHT - LEFT, 1.2 / height), sharex=ax)
    start, end = (_calendar(data["crisis"][side]["date"]) for side in ("start", "end"))
    end += 1 / 12  # the end is recorded as a month: the band runs to its last day
    for axis in (ax, strip):
        axis.axvspan(start, end, color=COLORS["terracotta"], alpha=0.13, linewidth=0, zorder=0)
    middle = [year + 0.5 for year in years]
    ax.plot(middle, share, color=COLORS["muted"], marker="o", markersize=3.6, zorder=3)
    top = years.index(peak)
    ax.plot(
        [middle[top]],
        [share[top]],
        marker="o",
        markersize=6.5,
        color=COLORS["terracotta"],
        zorder=4,
    )
    for index, (x, y, year) in enumerate(zip(middle, share, years, strict=True)):
        chosen = year == peak
        # The label leans away from the line: left on a climb, right on a fall, under a trough.
        before = y - share[index - 1] if index else 0.0
        after = share[index + 1] - y if index + 1 < len(share) else 0.0
        trough = before < 0 < after
        lean = -9 if after > 5 and not trough else 9 if before < -5 and not trough else 0
        ax.annotate(
            f"{y:.0f}%",
            (x, y),
            xytext=(0 if chosen else lean, -13 if trough else 6),
            textcoords="offset points",
            ha="center",
            fontsize=9 if chosen else 7.5,
            fontweight="bold" if chosen else "normal",
            color=COLORS["terracotta"] if chosen else COLORS["muted"],
        )
    ax.axvline(switch, color=COLORS["muted_light"], linewidth=0.8, linestyle=":")
    ax.annotate(
        "arrival times recorded\nfor almost every flight",
        (switch, 44),
        xytext=(4, 0),
        textcoords="offset points",
        fontsize=7,
        color=COLORS["muted"],
        va="top",
    )
    ax.set_xlim(years[0], years[-1] + 1)
    ax.set_ylim(0, 47)
    ax.set_yticks([0, 10, 20, 30, 40], labels=["0", "10", "20", "30", "40%"])
    ax.set_ylabel("Flights arriving late")
    ax.set_xticks(middle, labels=[str(year) for year in years])
    ax.tick_params(axis="x", length=0)

    rows = [(start, data["crisis"]["label"], True)]
    rows += [(_calendar(event["date"]), event["label"], False) for event in data["events"]]
    rows.sort()
    strip.set_ylim(len(rows) - 0.4, -0.6)
    for index, (x, label, crisis) in enumerate(rows):
        color = COLORS["terracotta"] if crisis else COLORS["dark"]
        if crisis:
            strip.plot([x, end], [index, index], color=color, linewidth=3, solid_capstyle="butt")
        else:
            strip.plot([x], [index], marker="o", markersize=3.6, color=color)
        right = x > years[0] + 0.55 * (years[-1] + 1 - years[0])
        strip.annotate(
            label,
            (x if right or not crisis else end, index),
            xytext=(-6 if right else 6, 0),
            textcoords="offset points",
            ha="right" if right else "left",
            va="center",
            fontsize=7.5,
            color=color,
            fontweight="bold" if crisis else "normal",
        )
    strip.set_yticks([])
    strip.grid(False)
    strip.tick_params(axis="x", length=0, labelbottom=False)
    for side in ("left", "bottom"):
        strip.spines[side].set_visible(False)
    return fig, title


def draw_magnitudes(data: dict[str, Any]) -> tuple[Any, str]:
    from airline_delays.theory.sapians_style import COLORS

    height = 4.55
    typical = {
        name: abs(block["effects"]["within_route_sd"]["re_estimated"]["change_pp"])
        for name, block in data["regressors"].items()
    }
    title = (
        "A typical rise in concentration on the route comes with "
        f"{typical['rthhi']:.1f} points more late flights; at the endpoint city, with "
        f"{typical['maxcthhi']:.1f} fewer"
    )
    sample = data["sample"]
    starred = [len(block["article_stars"]) >= 2 for block in data["regressors"].values()]
    verdict = (
        "the article's test is on the coefficient, and "
        f"{'both are' if all(starred) else 'not both are'} significant at 5%"
    )
    fig, ax = _frame(
        height,
        title,
        "Change in the share of the full-service carriers' flights arriving more than 15 minutes "
        f"late, in percentage points, from a mean of {100 * data['mean_share_late']:.1f}%.",
        "This repository's reading of Table 3, column (2), of the article, which reports log-odds "
        "coefficients, not percentage points. Typical rise: one standard deviation within a route. "
        f"Bars: 95% intervals (delta method); {verdict}. Sample of the "
        f"re-estimated column: {sample['n_obs']:,} route-months, {sample['routes']} routes.",
        _source("magnitudes"),
    )
    _place(ax, height, 1.3, 3.4, 0.4, RIGHT)
    y, ticks, labels = 0.0, [], []
    for block in data["regressors"].values():
        for key, text in CHANGES.items():
            cell = block["effects"][key]
            ticks.append(y)
            labels.append(f"{block['label']}\nup {cell['change']:.2f}, {text}")
            for estimate, shift, color, size in (
                ("re_estimated", -0.14, COLORS["blue"], 6.0),
                ("published", 0.2, COLORS["muted_light"], 4.2),
            ):
                points, (low, high) = cell[estimate]["change_pp"], cell[estimate]["ci95_pp"]
                ax.plot([low, high], [y + shift] * 2, color=color, linewidth=size / 3.2)
                ax.plot([points], [y + shift], marker="o", markersize=size, color=color)
                if estimate == "re_estimated":
                    ax.annotate(
                        f"{points:+.1f}",
                        (points, y + shift),
                        xytext=(0, 6),
                        textcoords="offset points",
                        ha="center",
                        fontsize=8.5,
                        fontweight="bold",
                        color=color,
                    )
            y += 1
        y += 0.25
    ax.axvline(0, color=COLORS["dark"], linewidth=0.8)
    ax.set_ylim(y - 0.6, -0.65)
    ax.set_xlim(-5, 6)
    ax.set_yticks(ticks, labels=labels)
    ax.tick_params(axis="y", length=0, labelsize=7.8, labelcolor=COLORS["dark"])
    ax.grid(False, axis="y")
    ax.grid(True, axis="x")
    ax.spines["left"].set_visible(False)
    ax.set_xticks(range(-4, 7, 2), labels=[f"{x:+d}" if x else "0" for x in range(-4, 7, 2)])
    ax.set_xlabel("Change in the share of late flights, percentage points")
    key_y = 3.56 / height
    for x, color, text in (
        (0.4, COLORS["blue"], "re-estimated here"),
        (0.6, COLORS["muted_light"], "the article's published coefficient"),
    ):
        fig.add_artist(_dot(fig, x, key_y, color))
        fig.text(x + 0.014, key_y, text, fontsize=8, va="center", color=COLORS["muted"])
    return fig, title


def _dot(fig: Any, x: float, y: float, color: str) -> Any:
    from matplotlib.lines import Line2D

    return Line2D([x], [y], marker="o", markersize=5, color=color, transform=fig.transFigure)


def draw_prediction_horizons(data: dict[str, Any]) -> tuple[Any, str]:
    from airline_delays.theory.sapians_style import COLORS, label_series

    height = 4.5
    years = [int(year) for year in data["years"]]
    cells = list(data["years"].values())
    title = (
        "Knowing the inbound flight's delay adds at most "
        f"{data['gain_auc_min']:.2f} to {data['gain_auc_max']:.2f} to the accuracy (AUC) of the "
        "day-ahead forecast, depending on the year"
    )
    low, high = (
        100 * data[f"inbound_landed_one_hour_before_share_{side}"] for side in ("min", "max")
    )
    recent = data["inbound_landed_one_hour_before_recorded_years"]
    fig, ax = _frame(
        height,
        title,
        "Forecasts of whether a flight arrives more than 15 minutes late, scored on each year after "
        "training on earlier years.",
        "A bound on what this feature adds in this model: it uses the inbound leg's delay even where "
        f"that leg had not landed. Only {low:.1f}% to {high:.1f}% of inbound legs with a recorded "
        "arrival had landed one hour before the scheduled departure "
        f"({100 * recent['share_min']:.1f}% to {100 * recent['share_max']:.1f}% in "
        f"{recent['years'][0]}-{recent['years'][1]}).",
        _source("prediction_horizons"),
    )
    other = fig.add_axes((0, 0, 1, 1), sharex=ax)
    panels = (
        (ax, "auc", "Ranking late above on-time flights (AUC)", 0.075, 0.455, (0.45, 0.9)),
        (other, "pr_auc", "Precision in finding late flights (PR-AUC)", 0.565, 0.945, (0, 0.9)),
    )
    for axis, metric, heading, left, right, limits in panels:
        _place(axis, height, 1.25, 3.3, left, right)
        known = [cell["H-1"][metric] for cell in cells]
        day = [cell["D-1"][metric] for cell in cells]
        axis.fill_between(years, day, known, color=COLORS["terracotta"], alpha=0.10, linewidth=0)
        axis.plot(years, known, color=COLORS["terracotta"], marker="o", markersize=3.6)
        axis.plot(years, day, color=COLORS["muted"], marker="o", markersize=3.6)
        floor = [0.5] * len(years) if metric == "auc" else [cell["base_rate"] for cell in cells]
        axis.plot(years, floor, color=COLORS["muted_light"], linewidth=1.0, linestyle="--")
        label_series(
            axis, years[2], known[2], "Inbound delay known", COLORS["terracotta"], dx=4, dy=11
        )
        label_series(axis, years[4], day[4], "Day ahead", COLORS["muted"], dx=0, dy=-11)
        floor_label = "a coin toss" if metric == "auc" else "share of flights that are late"
        label_series(
            axis,
            years[3],
            floor[3],
            floor_label,
            COLORS["muted"],
            dx=-24,
            dy=7 if metric == "auc" else -15,
            weight="normal",
            size=7.5,
        )
        for values, color in ((known, COLORS["terracotta"]), (day, COLORS["muted"])):
            label_series(axis, years[-1], values[-1], f"{values[-1]:.2f}", color, dx=5, size=7.5)
        axis.set_ylim(*limits)
        axis.set_xlim(years[0] - 0.3, years[-1] + 0.3)
        axis.set_xticks(years, labels=[str(year) for year in years])
        axis.set_title(heading, fontsize=8.5, loc="left", pad=7)
        axis.set_xlabel("Test year")
    ax.set_yticks([0.5, 0.6, 0.7, 0.8, 0.9])
    return fig, title


def draw_prediction_calibration(data: dict[str, Any]) -> tuple[Any, str]:
    from airline_delays.theory.sapians_style import COLORS

    height = 5.6
    widest = data["widest_day_ahead_gap_year"]
    cell = data["years"][str(widest)]["D-1"]
    title = (
        f"In {widest} the day-ahead forecast expected {100 * cell['mean_predicted']:.0f}% of "
        f"flights to be late and {100 * cell['observed']:.0f}% were: how far a probability can be "
        "trusted depends on the year"
    )
    fig, ax = _frame(
        height,
        title,
        "Share of flights that arrived more than 15 minutes late, against the probability the model "
        "gave them, by test year. On the dashed line the two are equal.",
        "Above the line the model expected too few late flights; below it, too many. Each dot is a "
        "tenth of the probability scale; its area follows the share of the year's flights it holds, "
        "so the small dots on the right rest on few flights. The model with the inbound delay known "
        "is not a forecast made at a fixed time before departure.",
        _source("prediction_calibration"),
    )
    series = (("H-1", COLORS["terracotta"]), ("D-1", COLORS["muted"]))
    columns, gap = 4, 0.022
    width = (RIGHT - LEFT - gap * (columns - 1)) / columns
    for index, (year, block) in enumerate(data["years"].items()):
        row, column = divmod(index, columns)
        axis = ax if index == 0 else fig.add_axes((0, 0, 1, 1))
        left = LEFT + column * (width + gap)
        bottom = 2.95 - 1.75 * row
        _place(axis, height, bottom, bottom + 1.35, left, left + width)
        axis.plot([0, 1], [0, 1], color=COLORS["muted_light"], linewidth=0.9, linestyle="--")
        for horizon, color in series:
            bins = block[horizon]["bins"]
            predicted = [item["mean_predicted"] for item in bins]
            observed = [item["observed"] for item in bins]
            axis.plot(predicted, observed, color=color, linewidth=1.1)
            axis.scatter(
                predicted,
                observed,
                s=[3 + 90 * item["share"] for item in bins],
                color=color,
                zorder=3,
                linewidth=0,
            )
        axis.set_title(year, fontsize=8.5, loc="left", pad=4)
        axis.set_xlim(0, 1)
        axis.set_ylim(0, 1)
        ticks = [0, 0.5, 1]
        axis.set_xticks(ticks, labels=["0", "50", "100%"] if row else [])
        if row:  # the end labels lean inwards, clear of the next panel's
            for label, side in zip(
                axis.get_xticklabels(), ("left", "center", "right"), strict=True
            ):
                label.set_ha(side)
        axis.set_yticks(ticks, labels=["0", "50", "100%"] if column == 0 else [])
        axis.tick_params(labelsize=7.5)
    fig.text((LEFT + RIGHT) / 2, 0.83 / height, "Predicted probability", fontsize=8, ha="center")
    fig.text(0.012, 2.75 / height, "Arrived late", fontsize=8, rotation=90, va="center")
    key_y = 4.58 / height
    for x, color, text in (
        (LEFT + 0.005, COLORS["muted"], "day ahead"),
        (LEFT + 0.14, COLORS["terracotta"], "inbound delay known"),
    ):
        fig.add_artist(_dot(fig, x, key_y, color))
        fig.text(x + 0.014, key_y, text, fontsize=8, va="center", color=COLORS["muted"])
    return fig, title


def draw_market_structure(data: dict[str, Any]) -> tuple[Any, str]:
    from airline_delays.theory.sapians_style import COLORS

    height = 5.45
    blocks = data["regressors"]

    def excludes_zero(name: str, choice: str) -> bool:
        low, high = blocks[name][choice]["ci95"]
        return low * high > 0

    count = {key: sum(excludes_zero(name, key) for name in blocks) for key in CHOICES}
    words = ("none", "one", "two", "three", "four")
    title = (
        f"The 95% interval leaves out zero for {words[count['published']]} of the four published "
        "coefficients of market structure, and for "
        f"{words[count['clustered_by_route']]} with errors clustered by route"
    )
    fig, ax = _frame(
        height,
        title,
        "Coefficients on the log-odds of a late arrival, with 95% intervals. Table 3, column (2), "
        "of the article, and least squares, Table 6, column (2).",
        "Extension: the errors clustered by route are not in the article; they also set the weight "
        "of the second step, so the coefficients move a little. The endpoint low-cost term rests "
        f"on {data['zero_rows_of_maxalccfu']} of {data['n_obs']:,} route-months, too few for its "
        "clustered interval to be relied on.",
        _source("market_structure"),
    )
    _place(ax, height, 1.2, 4.0, 0.285, RIGHT)
    looks = {
        "published": (COLORS["muted_light"], "o"),
        "re_estimated": (COLORS["blue"], "o"),
        "clustered_by_route": (COLORS["terracotta"], "o"),
        "least_squares": (COLORS["dark"], "D"),
    }
    ticks = []
    for index, block in enumerate(blocks.values()):
        for row, (choice, (color, marker)) in enumerate(looks.items()):
            y = index * 1.15 + 0.22 * row
            cell = block[choice]
            ax.plot(cell["ci95"], [y, y], color=color, linewidth=1.6)
            ax.plot([cell["b"]], [y], marker=marker, markersize=4.8, color=color)
        ticks.append(index * 1.15 + 0.33)
    ax.axvline(0, color=COLORS["dark"], linewidth=0.8)
    ax.set_ylim(ticks[-1] + 0.6, -0.3)
    ax.set_yticks(ticks, labels=[f"{b['label']}\n{name}" for name, b in blocks.items()])
    ax.tick_params(axis="y", length=0, labelsize=7.8, labelcolor=COLORS["dark"])
    ax.grid(False, axis="y")
    ax.grid(True, axis="x")
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Coefficient, log-odds")
    for index, (choice, (color, marker)) in enumerate(looks.items()):
        x, y = 0.285 + 0.345 * (index % 2), (4.36 - 0.17 * (index // 2)) / height
        key = _dot(fig, x, y, color)
        key.set_marker(marker)
        fig.add_artist(key)
        text = CHOICES[choice].replace(", re-estimated, the article's errors", "")
        fig.text(x + 0.014, y, text, fontsize=7.8, va="center", color=COLORS["muted"])
    return fig, title


EXHIBITS: dict[str, tuple[Any, Any]] = {
    "delay_by_year": (delay_by_year, draw_delay_by_year),
    "magnitudes": (magnitudes, draw_magnitudes),
    "prediction_horizons": (prediction_horizons, draw_prediction_horizons),
    "prediction_calibration": (prediction_calibration, draw_prediction_calibration),
    "market_structure": (market_structure, draw_market_structure),
}


# ------------------------------------------------------------- the page
def render_page(data: dict[str, Any], titles: dict[str, str]) -> str:
    """``results.md``: the five exhibits and the tables behind them, for reading."""
    years, points, horizons, calibration, structure = (data[name] for name in EXHIBITS)
    lines = [
        "# The evidence exhibits",
        "",
        (
            f"Written by `{GENERATED_BY}`; never edited by hand. All five go beyond the article "
            "(Bendinelli, Bettini & Oliveira, 2016, *Transportation Research Part A* 85, 39-52, doi "
            "10.1016/j.tra.2016.01.001): they are this repository's **[Extension]**."
        ),
        "",
        "## 1. Late arrivals by year",
        "",
        f"![{titles['delay_by_year']}](figures/delay_by_year.svg)",
        "",
        (
            f"Universe: {years['universe']}. Late: {years['late']}. Mean delay: signed minutes, "
            "outliers removed (ADR-0008, ADR-0015)."
        ),
        "",
        "| Year | Arrivals | Late arrivals | Share late | Mean delay (min) | No recorded arrival time |",
        "|---|---|---|---|---|---|",
    ]
    lines += [
        f"| {year} | {cell['arrivals']:,} | {cell['late_arrivals']:,} | {cell['share_late']:.1%} "
        f"| {cell['mean_delay_min']:.1f} | {cell['share_without_actual_time']:.2%} |"
        for year, cell in years["years"].items()
    ]
    lines += [
        "",
        f"The events, from `data/external/events.csv` (rule: {years['event_rule']}):",
        "",
        "| Event | Date | Row in the file | Source recorded there | Confidence |",
        "|---|---|---|---|---|",
    ]
    crisis = years["crisis"]
    recorded = [
        crisis["start"] | {"label": f"{crisis['label']}, start"},
        crisis["end"] | {"label": f"{crisis['label']}, end"},
        *years["events"],
    ]
    lines += [
        f"| {row['label']} | {row['date']} | {row['event']} | {row['source']} "
        f"| {row['confidence']} |"
        for row in recorded
    ]
    lines += [
        "",
        "## 2. Concentration in percentage points",
        "",
        f"![{titles['magnitudes']}](figures/magnitudes.svg)",
        "",
        (
            f"{points['status']} Specification: {points['specification']}. Starting share: "
            f"{points['mean_share_late']:.2%}, the mean over {points['sample']['n_obs']:,} "
            f"route-months. Form: `{points['functional_form']}`. Interval: {points['interval']}. "
            f"Mapped interval: {points['interval_mapped']}."
        ),
        "",
        (
            "| Measure | Change | Size | Estimate | Coefficient [s.e.] | Points at the mean share | "
            "95% interval, delta method | 95% interval, mapped | Average over route-months |"
        ),
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for block in points["regressors"].values():
        for key, text in CHANGES.items():
            cell = block["effects"][key]
            for estimate in ESTIMATES:
                row = cell[estimate]
                lines.append(
                    f"| {block['label']} | {text} | {cell['change']:.4f} "
                    f"| {estimate.replace('_', '-')} | {row['b']:+.4f} [{row['se']:.4f}] "
                    f"| {row['change_pp']:+.2f} | {row['ci95_pp'][0]:+.2f} to "
                    f"{row['ci95_pp'][1]:+.2f} | {row['ci95_mapped_pp'][0]:+.2f} to "
                    f"{row['ci95_mapped_pp'][1]:+.2f} | {row['average_over_route_months_pp']:+.2f} |"
                )
    lines += [""]
    lines += [f"- `{key}`: {text}." for key, text in points["definitions"].items()]
    lines += [
        "",
        "## 3. What the predictor knows, and when",
        "",
        f"![{titles['prediction_horizons']}](figures/prediction_horizons.svg)",
        "",
        (
            f"{horizons['caveat']} The share late is the predictor's own base rate: it leaves out the "
            "flights whose empty arrival time stays unknown (ADR-0017), so it is not the series of "
            "exhibit 1."
        ),
        "",
        (
            "| Test year | Share late | AUC, day ahead | AUC, inbound delay known | PR-AUC, day ahead | "
            "PR-AUC, inbound delay known | Inbound landed one hour before |"
        ),
        "|---|---|---|---|---|---|---|",
    ]
    lines += [
        f"| {year} | {cell['base_rate']:.1%} | {cell['D-1']['auc']:.3f} "
        f"| {cell['H-1']['auc']:.3f} | {cell['D-1']['pr_auc']:.3f} "
        f"| {cell['H-1']['pr_auc']:.3f} | {cell['inbound_landed_one_hour_before_share']:.1%} |"
        for year, cell in horizons["years"].items()
    ]
    lines += [
        "",
        "## 4. Calibration by test year",
        "",
        f"![{titles['prediction_calibration']}](figures/prediction_calibration.svg)",
        "",
        (
            "Gap: observed minus predicted, in percentage points; positive where the model expected "
            "too few late flights. The bins of each year are in `prediction_calibration.json` and in "
            "`reports/prediction/results.md`."
        ),
        "",
        (
            "| Test year | Late in the training years | Observed | Predicted, day ahead | Gap | "
            "Predicted, inbound delay known | Gap |"
        ),
        "|---|---|---|---|---|---|---|",
    ]
    lines += [
        f"| {year} | {cell['late_in_training']:.1%} | {cell['D-1']['observed']:.1%} "
        f"| {cell['D-1']['mean_predicted']:.1%} | {100 * cell['D-1']['gap']:+.1f} "
        f"| {cell['H-1']['mean_predicted']:.1%} | {100 * cell['H-1']['gap']:+.1f} |"
        for year, cell in calibration["years"].items()
    ]
    lines += [
        "",
        "## 5. The market-structure coefficients under each choice",
        "",
        f"![{titles['market_structure']}](figures/market_structure.svg)",
        "",
        (
            f"{structure['status']} Specification: {structure['specification']}. "
            f"Interval: {structure['interval']}. The coefficient of `maxalccfu` rests on "
            f"{structure['zero_rows_of_maxalccfu']} of {structure['n_obs']:,} route-months, the only "
            "ones where it is 0."
        ),
        "",
        "| Regressor | Choice | Coefficient [s.e.] | 95% interval |",
        "|---|---|---|---|",
    ]
    choices = CHOICES | {"least_squares_published": "least squares, published"}
    lines += [
        f"| `{name}` | {text} | {block[key]['b']:+.4f} [{block[key]['se']:.4f}] "
        f"| {block[key]['ci95'][0]:+.2f} to {block[key]['ci95'][1]:+.2f} |"
        for name, block in structure["regressors"].items()
        for key, text in choices.items()
    ]
    return "\n".join(lines) + "\n"


def _name_svg(path: Path, title: str) -> None:
    """Give the SVG a ``<title>``, which screen readers announce and the tests read."""
    head, separator, tail = path.read_text(encoding="utf-8").partition("<metadata>")
    if not separator:
        raise ValueError(f"{path.name}: no <metadata> element to put the title before")
    path.write_text(f"{head}<title>{escape(title)}</title>\n {separator}{tail}", encoding="utf-8")


def write(out_dir: Path | None = None) -> list[Path]:
    """Compute, draw and write the five exhibits; returns the files written."""
    from airline_delays.theory.sapians_style import save

    target = Path(out_dir) if out_dir is not None else EXHIBITS_REPORTS
    target.mkdir(parents=True, exist_ok=True)
    data: dict[str, Any] = {}
    titles: dict[str, str] = {}
    written: list[Path] = []
    for name, (compute, draw) in EXHIBITS.items():
        data[name] = _round(compute() | {"generated_by": GENERATED_BY})
        path = target / f"{name}.json"
        path.write_text(
            json.dumps(data[name], indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        fig, titles[name] = draw(data[name])
        figure = target / "figures" / f"{name}.svg"
        save(fig, figure)
        _name_svg(figure, titles[name])
        written += [path, figure]
    page = target / "results.md"
    page.write_text(render_page(data, titles), encoding="utf-8")
    return [*written, page]
