"""[Extension] The low-cost carrier's arrival as a staggered event (goes beyond the article).

Bendinelli, Bettini & Oliveira (2016) read H3a and H3b on two dummies, a low-cost carrier at an
endpoint city and on the route, and call the effect of low-cost pressure on delays an empirical
matter. This module asks the same question of the reconstruction panel with an event study:
do the incumbents' delays change on the threat or on the entry?

THE DESIGN, fixed on 2026-12-22 before any estimate was computed. Only the calendar of arrivals
and the number of routes with an outcome in each month were looked at first. Changes made after
the first estimate are listed under AMENDMENTS at the end of this docstring.

Unit and outcome
    Directional route x month. ``fsc_prdelarr``: the share of the realised flights of TAM, Varig,
    Transbrasil and Vasp (``ARTICLE_FSC_GROUPS``) that arrived more than 15 minutes late. Numerator
    and denominator are the incumbents' own flights, so the entrant's flights never enter it. Every
    route-month counts once.
    The panel's minutes columns (``fsc_minsarr`` and its family) are not used: they follow the
    article in dividing the incumbents' minutes by the realised flights of every carrier, so the
    entrant's own flights lower them on entry. Minutes are rebuilt from the fact table over the
    incumbents' own flights.
Events (low-cost = ``ARTICLE_LCC_GROUPS``, the Gol and Azul groups; scheduled flights in the VRA)
    threat, H3a: the first month with a low-cost carrier at either endpoint city. The route leaves
    the sample in the month a low-cost carrier starts to fly it, so no month of actual competition
    is counted as threat.
    entry, H3b: the first month with a low-cost carrier on the route itself.
    Both are absorbing: a later withdrawal does not undo the event (withdrawals are counted).
Study period
    January 2000 to March 2007. In April 2007 the Varig group is relabelled Gol (ADR-0003), which
    changes the incumbents and the entrants at once. The period also lies inside one layout of the
    raw files.
Control group
    Not-yet-treated routes, never-treated ones included. A route needs ``MIN_PRE_MONTHS`` untreated
    months with an outcome (routes without them are dropped and counted, the always-treated among
    them); a calendar month needs ``MIN_CONTROL_ROUTES`` untreated routes with an outcome.
Window
    Event months 0 to 17 are drawn. The headline is the mean effect over the treated route-months of
    event months 0 to 11.
Anticipation
    None assumed; a sensitivity drops the three months before the event from the untreated sample.
Estimator
    The imputation estimator of Borusyak, Jaravel and Spiess (2024): route and month effects are
    fitted on untreated route-months only, the untreated outcome of each treated route-month is
    imputed, and the differences are averaged. No other covariate.
Inference
    Their conservative clustered variance, with the average effect taken by event month. Clusters are
    routes. The same estimate is also given with city-pair clusters and with a dyadic-robust
    variance (Aronow, Samii and Assenova 2015) that lets any two routes sharing a city be
    correlated, because arrivals happen to cities. Intervals use the t distribution with the number
    of clusters minus one (cities minus one for the dyadic variance).
Pre-trends
    On untreated route-months only: six leads, event months -6 to -1, against the earlier months,
    tested jointly.
Sensitivities
    Those listed in ``sensitivities``, all reported.

AMENDMENTS
    None.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any

import numpy as np
import pandas as pd
from scipy import stats

from airline_delays import paths
from airline_delays.definitions.carriers import ARTICLE_FSC_GROUPS, ARTICLE_LCC_GROUPS

if TYPE_CHECKING:  # pragma: no cover - typing only
    from collections.abc import Iterable

REPORT_DIR: Path = paths.EXTENSION_REPORTS
STUDY_END_YM = 200703
MIN_PRE_MONTHS = 6
MIN_CONTROL_ROUTES = 10
HEADLINE_HORIZONS = tuple(range(12))
DRAWN_HORIZONS = tuple(range(18))
LEADS = tuple(range(-6, 0))
CRISIS_YM = (200610, 200712)
"""The crisis months of ``data/external/events.csv`` (start 2006-10-01, end 2007-12-01)."""
RELABELLED = (("VARIG", 200703), ("WEBJET", 201110), ("TRIP", 201204))
"""Groups absorbed by a low-cost group, with the last month under their own name (ADR-0003)."""


def month_index(ym: Any) -> Any:
    """``YYYYMM`` to a running month number, so that differences are months."""
    return (ym // 100) * 12 + ym % 100 - 1


def to_ym(index: Any) -> Any:
    return index // 12 * 100 + index % 12 + 1


# ------------------------------------------------------------------------------- estimator


@dataclass
class Estimate:
    """One weighted average of imputed effects, with each unit's contribution to its variance."""

    value: float
    n_obs: int
    influence: np.ndarray = field(repr=False)


class Imputation:
    """Borusyak, Jaravel and Spiess (2024) with unit and period effects.

    ``frame`` holds one row per unit and period: ``unit``, ``t`` (integer period), ``event`` (the
    period of treatment, NaN when never treated), ``y`` and, optionally, ``w`` (positive weights).
    Rows with ``event - anticipation <= t < event`` are left out of both sides.
    """

    def __init__(self, frame: pd.DataFrame, anticipation: int = 0) -> None:
        data = frame.reset_index(drop=True)
        if data.duplicated(["unit", "t"]).any():
            raise ValueError("one row per unit and period is required")
        k = data["t"] - data["event"]
        data = data.assign(k=k)[~((k >= -anticipation) & (k < 0))].reset_index(drop=True)
        if "w" not in data:
            data["w"] = 1.0
        self.data = data
        self.treated = (data["k"] >= 0).to_numpy()
        design = _two_way_dummies(data)
        y = data["y"].to_numpy(float)
        w = data["w"].to_numpy(float)
        z0 = design[~self.treated]
        w0 = w[~self.treated]
        gram = np.linalg.pinv(z0.T @ (z0 * w0[:, None]), hermitian=True)
        coef = gram @ (z0.T @ (w0 * y[~self.treated]))
        self.z1 = design[self.treated]
        # A treated row is imputable when its fixed effects are spanned by the untreated rows.
        projector = gram @ (z0.T @ (z0 * w0[:, None]))
        gap = np.abs(self.z1 @ projector - self.z1).max(initial=0.0)
        if gap > 1e-6:
            raise ValueError("some treated rows have no untreated row of their unit or period")
        self.residual0 = y[~self.treated] - z0 @ coef
        self.tau = y[self.treated] - self.z1 @ coef
        self.k1 = data["k"].to_numpy()[self.treated].astype(int)
        self.w1 = w[self.treated]
        self._spread = (z0 * w0[:, None]) @ gram
        self.units, codes = np.unique(data["unit"].to_numpy(), return_inverse=True)
        self._codes0, self._codes1 = codes[~self.treated], codes[self.treated]

    def average(self, horizons: Iterable[int]) -> Estimate:
        """The (weighted) mean effect over the treated rows of the given event periods."""
        chosen = np.isin(self.k1, list(horizons))
        if not chosen.any():
            raise ValueError("no treated row in these event periods")
        v1 = np.where(chosen, self.w1, 0.0)
        v1 = v1 / v1.sum()
        centred = np.zeros_like(self.tau)
        for horizon in np.unique(self.k1[chosen]):
            cell = self.k1 == horizon
            mean = np.average(self.tau[cell], weights=v1[cell] ** 2)
            centred[cell] = self.tau[cell] - mean
        v0 = -self._spread @ (self.z1.T @ v1)
        influence = np.bincount(self._codes1, v1 * centred, len(self.units))
        influence += np.bincount(self._codes0, v0 * self.residual0, len(self.units))
        return Estimate(float(v1 @ self.tau), int(chosen.sum()), influence)


def _two_way_dummies(data: pd.DataFrame) -> np.ndarray:
    """Dense unit and period dummies (one redundant column; every solver here is a pseudo-inverse)."""
    unit = pd.factorize(data["unit"], sort=True)[0]
    period = pd.factorize(data["t"], sort=True)[0]
    out = np.zeros((len(data), unit.max() + 1 + period.max() + 1))
    rows = np.arange(len(data))
    out[rows, unit] = 1.0
    out[rows, unit.max() + 1 + period] = 1.0
    return out


def _partial_out(data: pd.DataFrame, regressors: np.ndarray) -> tuple[np.ndarray, ...]:
    """Weighted least squares of ``y`` on the regressors and two-way effects: b, scores, bread."""
    z = _two_way_dummies(data)
    w = data["w"].to_numpy(float) if "w" in data else np.ones(len(data))
    y = data["y"].to_numpy(float)
    gram = np.linalg.pinv(z.T @ (z * w[:, None]), hermitian=True)
    x = regressors - z @ (gram @ (z.T @ (regressors * w[:, None])))
    y = y - z @ (gram @ (z.T @ (y * w)))
    bread = np.linalg.pinv(x.T @ (x * w[:, None]), hermitian=True)
    b = bread @ (x.T @ (w * y))
    return b, x * (w * (y - x @ b))[:, None], bread


def _cluster_covariance(scores: np.ndarray, bread: np.ndarray, clusters: np.ndarray) -> np.ndarray:
    codes, names = pd.factorize(clusters)
    sums = np.zeros((len(names), scores.shape[1]))
    np.add.at(sums, codes, scores)
    n = len(names)
    return n / (n - 1) * bread @ (sums.T @ sums) @ bread


def two_way_fixed_effects(
    data: pd.DataFrame, leads: Iterable[int] = (), lags: Iterable[int] | None = None
) -> pd.DataFrame:
    """The regression this module does not rely on, kept to show where it differs.

    With ``lags`` unset, one dummy for "after the event"; otherwise one dummy per lead and lag.
    """
    k = data["t"] - data["event"]
    if lags is None:
        columns = {"post": (k >= 0).to_numpy(float)}
    else:
        columns = {str(h): (k == h).to_numpy(float) for h in (*leads, *lags)}
    b, scores, bread = _partial_out(data, np.column_stack(list(columns.values())))
    covariance = _cluster_covariance(scores, bread, data["unit"].to_numpy())
    return pd.DataFrame({"b": b, "se": np.sqrt(np.diag(covariance))}, index=list(columns))


def pre_trend_test(
    data: pd.DataFrame, clusters: pd.Series, leads: tuple[int, ...] = LEADS
) -> dict[str, Any]:
    """Leads against the earlier months on untreated rows only, with a joint Wald test."""
    k = data["t"] - data["event"]
    untreated = (~(k >= 0)).to_numpy()
    sample = data[untreated]
    dummies = np.column_stack([(k[untreated] == h).to_numpy(float) for h in leads])
    b, scores, bread = _partial_out(sample, dummies)
    groups = clusters[untreated].to_numpy()
    covariance = _cluster_covariance(scores, bread, groups)
    n = len(np.unique(groups))
    statistic = float(b @ np.linalg.solve(covariance, b)) / len(leads)
    critical = stats.t.ppf(0.975, n - 1)
    se = np.sqrt(np.diag(covariance))
    return {
        "f": statistic,
        "df": [len(leads), n - 1],
        "p": float(stats.f.sf(statistic, len(leads), n - 1)),
        "n_obs": int(untreated.sum()),
        "leads": [
            {
                "k": h,
                "b": float(b[i]),
                "se": float(se[i]),
                "ci": [float(b[i] - critical * se[i]), float(b[i] + critical * se[i])],
                "n_obs": int(dummies[:, i].sum()),
            }
            for i, h in enumerate(leads)
        ],
    }


# ------------------------------------------------------------------------------- inference


def _interval(value: float, variance: float, df: int) -> dict[str, Any]:
    if variance <= 0:  # a dyadic variance is not positive by construction
        return {"se": None, "ci": None, "p": None, "df": df}
    se = float(np.sqrt(variance))
    critical = float(stats.t.ppf(0.975, df))
    return {
        "se": se,
        "ci": [value - critical * se, value + critical * se],
        "p": float(2 * stats.t.sf(abs(value) / se, df)),
        "df": df,
    }


def inference(estimate: Estimate, units: pd.DataFrame) -> dict[str, dict[str, Any]]:
    """Intervals by route, by city pair and dyadic; ``units`` is aligned with the influences."""
    out = {}
    for name in ("route", "city_pair"):
        sums = pd.Series(estimate.influence).groupby(units[name].to_numpy()).sum()
        out[name] = _interval(estimate.value, float((sums**2).sum()), len(sums) - 1)
    cities = sorted(set(units["origin_node"]) | set(units["dest_node"]))
    touches = np.column_stack(
        [((units["origin_node"] == c) | (units["dest_node"] == c)).to_numpy(float) for c in cities]
    )
    share_a_city = (touches @ touches.T) > 0
    variance = float(estimate.influence @ share_a_city @ estimate.influence)
    out["dyadic"] = _interval(estimate.value, variance, len(cities) - 1)
    return out


# ------------------------------------------------------------------------------------ data


def load(analysis_dir: Path | None = None) -> pd.DataFrame:
    """Route-months with the outcomes, the two event months and the relabelling guard."""
    folder = analysis_dir or paths.ANALYSIS
    keys = ["route", "ym", "origin_node", "dest_node"]
    panel = pd.read_parquet(
        folder / "panel_route_month.parquet",
        columns=[*keys, "fsc_n", "fsc_prdelarr", "fsc_prdelarr30m", "fsc_oddsarr"]
        + ["lcc", "olccfu", "dlccfu", "maxalccfu"],
    )
    fact = pd.read_parquet(
        folder / "fact_group_route_month.parquet",
        columns=["route", "ym", "group", "flights", "realized", "arr_delay_obs"]
        + ["arr_missing_actual", "arr_delayed_gt15", "sum_arr_delay_pos_min"],
    )
    own = fact[fact["group"].isin(ARTICLE_FSC_GROUPS)]
    own = own.groupby(["route", "ym"], as_index=False)[
        ["arr_delay_obs", "arr_missing_actual", "sum_arr_delay_pos_min"]
    ].sum()
    flights = own["arr_delay_obs"] + own["arr_missing_actual"]
    own["fsc_own_minutes"] = own["sum_arr_delay_pos_min"] / flights.where(flights > 0)
    panel = panel.merge(own[["route", "ym", "fsc_own_minutes"]], on=["route", "ym"], how="left")
    panel["t"] = month_index(panel["ym"])

    sides = [
        panel.loc[panel[flag] == 1, [node, "t"]].set_axis(["node", "t"], axis=1)
        for node, flag in (("origin_node", "olccfu"), ("dest_node", "dlccfu"))
    ]
    arrival = pd.concat(sides).groupby("node")["t"].min()
    panel["threat"] = np.fmin(
        panel["origin_node"].map(arrival).astype(float),
        panel["dest_node"].map(arrival).astype(float),
    )
    panel["entry"] = panel["route"].map(panel[panel["lcc"] == 1].groupby("route")["t"].min())
    panel["city_pair"] = [
        "-".join(sorted(pair))
        for pair in zip(panel["origin_node"], panel["dest_node"], strict=True)
    ]
    # A route not yet entered when a carrier on it is relabelled low-cost: stop there.
    stop = pd.Series(np.inf, index=panel["route"].unique())
    for group, last in RELABELLED:
        flown = fact[(fact["group"] == group) & (fact["ym"] == last) & (fact["flights"] > 0)]
        hit = stop.index.intersection(flown["route"].unique())
        stop[hit] = np.minimum(stop[hit], month_index(last) + 1)
    stop[stop > panel.groupby("route")["entry"].first().reindex(stop.index)] = np.inf
    panel["relabelled"] = panel["route"].map(stop)
    panel.attrs["fact"] = fact
    panel.attrs["arrival"] = arrival
    return panel.sort_values(["route", "t"], ignore_index=True)


@dataclass(frozen=True)
class Design:
    """One sample and one outcome; the defaults are the primary design."""

    event: str
    outcome: str = "fsc_prdelarr"
    end_ym: int = STUDY_END_YM
    weight: str | None = None
    min_flights: int = 0
    anticipation: int = 0
    drop_cohort_ym: int | None = None
    drop_crisis: bool = False
    stop_at_entry: bool = True
    threatened_only: bool = False
    by_carrier: bool = False


def sample(panel: pd.DataFrame, design: Design) -> tuple[pd.DataFrame, dict[str, Any]]:
    """The estimation sample of a design, and the count of what each rule removed."""
    data = panel[panel["t"] <= month_index(design.end_ym)]
    if design.event == "threat" and design.stop_at_entry:
        data = data[~(data["t"] >= data["entry"])]
    data = data[data["t"] < data["relabelled"]]
    data = data.assign(event=data[design.event].where(data[design.event] <= data["t"].max()))
    if design.drop_cohort_ym is not None:
        data = data[data["event"] != month_index(design.drop_cohort_ym)]
    if design.drop_crisis:
        data = data[~data["ym"].between(*CRISIS_YM)]
    if design.threatened_only:
        data = data[data["t"] >= data["threat"]]
    data = data[data["fsc_n"] >= max(design.min_flights, 1)]
    data = data.assign(unit=data["route"])
    if design.by_carrier:
        fact = panel.attrs["fact"]
        carrier = fact[fact["group"].isin(ARTICLE_FSC_GROUPS)]
        base = carrier["arr_delay_obs"] + carrier["arr_missing_actual"]
        carrier = carrier.assign(own=carrier["arr_delayed_gt15"] / base.where(base > 0))
        data = data.merge(carrier[["route", "ym", "group", "own"]], on=["route", "ym"])
        data = data.assign(unit=data["route"] + "|" + data["group"], y=data["own"])
    else:
        data = data.assign(y=data[design.outcome])
    data = data[data["y"].notna()]
    if design.weight:
        data = data.assign(w=data[design.weight].astype(float))
    counts: dict[str, Any] = {
        "routes_with_outcome": int(data["route"].nunique()),
        "route_months_with_outcome": len(data[["route", "t"]].drop_duplicates()),
    }
    first = data.groupby("unit")["t"].transform("min")
    counts["routes_treated_from_first_month"] = int(
        data.loc[data["event"] <= first, "route"].nunique()
    )
    while True:  # dropping a month can leave a route short, and the reverse
        before = len(data)
        clean = ~(data["t"] >= data["event"] - design.anticipation)
        months = clean.groupby(data["unit"]).transform("sum")
        data = data[months >= MIN_PRE_MONTHS]
        clean = ~(data["t"] >= data["event"] - design.anticipation)
        controls = data["route"].where(clean).groupby(data["t"]).transform("nunique")
        data = data[controls >= MIN_CONTROL_ROUTES]
        if len(data) == before:
            break
    data = data.reset_index(drop=True)
    k = data["t"] - data["event"]
    headline = k.isin(HEADLINE_HORIZONS)
    cohort = data[headline].groupby("event")["route"].nunique()
    treated_routes = set(data.loc[headline, "route"])
    counts |= {
        "routes": int(data["route"].nunique()),
        "routes_dropped": counts["routes_with_outcome"] - int(data["route"].nunique()),
        "city_pairs": int(data["city_pair"].nunique()),
        "route_months": len(data),
        "ym_range": [int(data["ym"].min()), int(data["ym"].max())],
        "untreated_route_months": int((~(k >= 0)).sum()),
        "treated_routes_headline": len(treated_routes),
        "treated_route_months_headline": int(headline.sum()),
        "cohorts": {str(int(to_ym(int(key)))): int(value) for key, value in cohort.items()},
        "control_only_routes": int(data["route"].nunique()) - len(treated_routes),
        "pre_event_mean": float(
            np.average(
                data.loc[k.isin(LEADS), "y"],
                weights=data.loc[k.isin(LEADS), "w"] if design.weight else None,
            )
        ),
    }
    return data, counts


def fit(panel: pd.DataFrame, design: Design, dynamic: bool = False) -> dict[str, Any]:
    """The headline estimate of a design, its intervals and its pre-trend test."""
    data, counts = sample(panel, design)
    model = Imputation(data, anticipation=design.anticipation)
    units = data.drop_duplicates("unit").set_index("unit").loc[model.units].reset_index()
    headline = model.average(HEADLINE_HORIZONS)
    intervals = inference(headline, units)
    out: dict[str, Any] = {
        "sample": counts,
        "headline": {"b": headline.value, "n_obs": headline.n_obs, **intervals["route"]},
        "headline_by_cluster": intervals,
        "pre_trend": pre_trend_test(data, data["route"]),
    }
    if not dynamic:
        return out
    power = stats.norm.ppf(0.8)
    out["minimum_detectable_effect"] = {
        name: float((stats.t.ppf(0.975, block["df"]) + power) * block["se"])
        for name, block in intervals.items()
        if block["se"] is not None
    }
    out["pre_trend_city_pair"] = {
        key: value
        for key, value in pre_trend_test(data, data["city_pair"]).items()
        if key != "leads"
    }
    out["by_event_month"] = []
    for horizon in DRAWN_HORIZONS:
        point = model.average([horizon])
        routes = data.loc[(data["t"] - data["event"]) == horizon, "route"].nunique()
        block = inference(point, units)["route"]
        out["by_event_month"].append({"k": horizon, "b": point.value, "routes": routes, **block})
    k = data["t"] - data["event"]
    same_rows = data[~(k > max(HEADLINE_HORIZONS))]
    static = two_way_fixed_effects(same_rows).loc["post"]
    out["two_way_fixed_effects"] = {"b": float(static["b"]), "se": float(static["se"])}
    return out


def sensitivities(event: str) -> dict[str, tuple[str, Design]]:
    """The fixed list, each with the sentence the report prints."""
    base = {
        "weighted": (
            "Weighted by the incumbents' realised flights",
            Design(event, weight="fsc_n"),
        ),
        "min_30_flights": (
            "Route-months with at least 30 incumbent flights",
            Design(event, min_flights=30),
        ),
        "by_carrier": ("Route x incumbent carrier as the unit", Design(event, by_carrier=True)),
        "anticipation_3": ("Three months of anticipation allowed", Design(event, anticipation=3)),
        "without_2001_01": (
            "Without the cohort of January 2001",
            Design(event, drop_cohort_ym=200101),
        ),
        "share_30_min": ("Share more than 30 minutes late", Design(event, "fsc_prdelarr30m")),
        "log_odds": ("Log odds of delay (the article's ODDS)", Design(event, "fsc_oddsarr")),
        "own_minutes": (
            "Mean positive delay in minutes, own flights",
            Design(event, "fsc_own_minutes"),
        ),
    }
    if event == "threat":
        base["not_stopped_at_entry"] = (
            "Routes kept after a low-cost carrier enters them",
            Design(event, stop_at_entry=False),
        )
    else:
        base["threatened_only"] = (
            "Only route-months already under threat",
            Design(event, threatened_only=True),
        )
        base["without_crisis"] = (
            "Without the crisis months from October 2006",
            Design(event, drop_crisis=True),
        )
        base["to_2013"] = ("Study period allowed to run to 2013", Design(event, end_ym=201312))
    return base


def variation(panel: pd.DataFrame, analysis_dir: Path | None = None) -> dict[str, Any]:
    """How much low-cost absence each panel holds: the count the design rests on."""
    article = pd.read_parquet(
        (analysis_dir or paths.ANALYSIS) / "article_panel_route_month.parquet",
        columns=["ym", "fsc_oddsarr", "fsc_prdelarr", "maxalccfu"],
    )
    absent = panel[panel["maxalccfu"] == 0]
    arrival = panel.attrs["arrival"]
    first = month_index(200101)
    seen = panel[panel["maxalccfu"] == 1].groupby("route")["t"].min()
    after = panel[(panel["t"] >= panel["entry"]) & (panel["fsc_n"] > 0)]
    return {
        "reconstruction_no_lcc_with_log_odds": int(absent["fsc_oddsarr"].notna().sum()),
        "reconstruction_no_lcc_with_share": int(absent["fsc_prdelarr"].notna().sum()),
        "article_no_lcc_with_share": int(
            article.loc[article["maxalccfu"] == 0, "fsc_prdelarr"].notna().sum()
        ),
        "article_no_lcc_with_log_odds": int(
            article.loc[article["maxalccfu"] == 0, "fsc_oddsarr"].notna().sum()
        ),
        "article_first_ym": int(article["ym"].min()),
        "routes_first_threatened_2001_01": int((seen == first).sum()),
        "cities": len(arrival),
        "cities_reached_2001_01": int((arrival == first).sum()),
        "last_city_reached_ym": int(to_ym(int(arrival.max()))),
        "route_months_after_entry": len(after),
        "route_months_after_entry_without_lcc": int((after["lcc"] == 0).sum()),
    }


# ---------------------------------------------------------------------------------- report


def _rounded(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: _rounded(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_rounded(item) for item in value]
    if isinstance(value, float | np.floating):
        return round(float(value), 5)
    if isinstance(value, np.integer):
        return int(value)
    return value


def build(analysis_dir: Path | None = None) -> dict[str, Any]:
    """Everything ``entry_event_study.json`` holds."""
    panel = load(analysis_dir)
    out: dict[str, Any] = {
        "meta": {
            "label": "[Extension]",
            "generated_by": "airline-delays event-study",
            "outcome": "fsc_prdelarr",
            "outcome_unit": "share of the incumbents' realised flights",
            "estimator": "imputation (Borusyak, Jaravel and Spiess 2024)",
            "study_period": [int(panel["ym"].min()), STUDY_END_YM],
            "min_pre_months": MIN_PRE_MONTHS,
            "min_control_routes": MIN_CONTROL_ROUTES,
            "headline_event_months": [HEADLINE_HORIZONS[0], HEADLINE_HORIZONS[-1]],
            "leads": list(LEADS),
            "incumbents": list(ARTICLE_FSC_GROUPS),
            "low_cost": list(ARTICLE_LCC_GROUPS),
        },
        "variation": variation(panel, analysis_dir),
    }
    for event in ("threat", "entry"):
        block = fit(panel, Design(event), dynamic=True)
        block["verdict"] = verdict(block)
        block["sensitivity"] = {}
        for key, (label, design) in sensitivities(event).items():
            result = fit(panel, design)
            block["sensitivity"][key] = {
                "label": label,
                "b": result["headline"]["b"],
                "se": result["headline"]["se"],
                "ci": result["headline"]["ci"],
                "ci_dyadic": result["headline_by_cluster"]["dyadic"]["ci"],
                "pre_trend_p": result["pre_trend"]["p"],
                "routes": result["sample"]["routes"],
                "treated_routes": result["sample"]["treated_routes_headline"],
                "last_ym": result["sample"]["ym_range"][1],
                "pre_event_mean": result["sample"]["pre_event_mean"],
            }
        out[event] = block
    return _rounded(out)


VERDICTS = {
    "pre_trend_fails": "the pre-trend test fails, so the estimate is not read as an effect",
    "no_detectable_change": "no detectable change",
    "increase": "delays rise",
    "decrease": "delays fall",
}


def verdict(block: dict[str, Any]) -> str:
    """The reading of one design, at 5%, on the widest of its three intervals."""
    if min(block["pre_trend"]["p"], block["pre_trend_city_pair"]["p"]) < 0.05:
        return "pre_trend_fails"
    known = [item["ci"] for item in block["headline_by_cluster"].values() if item["ci"]]
    low, high = min(ci[0] for ci in known), max(ci[1] for ci in known)
    if low <= 0 <= high:
        return "no_detectable_change"
    return "increase" if low > 0 else "decrease"


def _points(value: float) -> str:
    """A share as percentage points."""
    text = f"{100 * value:+.1f}"
    return "0.0" if text in ("+0.0", "-0.0") else text


def _p(value: float) -> str:
    return "p < 0.001" if value < 0.0005 else f"p = {value:.3f}"


def _span(ci: list[float] | None) -> str:
    return "not defined" if ci is None else f"[{_points(ci[0])}, {_points(ci[1])}]"


def _raw_span(ci: list[float]) -> str:
    return f"[{ci[0]:+.2f}, {ci[1]:+.2f}]"


EVENT_TITLES = {
    "threat": "The threat: a low-cost carrier arrives at an endpoint city (H3a)",
    "entry": "The entry: a low-cost carrier starts to fly the route (H3b)",
}
NOT_A_SHARE = {"log_odds": "log odds", "own_minutes": "minutes"}


def write_markdown(results: dict[str, Any]) -> str:
    """``entry_event_study.md``: a pure function of the JSON."""
    meta, counts = results["meta"], results["variation"]
    lines = [
        "# The low-cost carrier's arrival as a staggered event",
        "",
        (
            "**[Extension]** Generated by `airline-delays event-study` from "
            "`data/analysis/panel_route_month.parquet`; do not edit by hand. It goes beyond "
            "Bendinelli, Bettini & Oliveira (2016). The reading is in "
            "`docs/extensions/low-cost-entry-as-an-event.md`; the design is the docstring of "
            "`src/airline_delays/estimation/event_study.py`."
        ),
        "",
        (
            f"Threat: {VERDICTS[results['threat']['verdict']]}. "
            f"Entry: {VERDICTS[results['entry']['verdict']]}."
        ),
        "",
        "![Event-time coefficients](figures/entry_event_study.svg)",
        "",
        (
            "Estimates are in percentage points of the share of the incumbents' realised flights that "
            "arrive more than 15 minutes late, unless a row says otherwise. The headline is the mean "
            f"over event months {meta['headline_event_months'][0]} to "
            f"{meta['headline_event_months'][1]}. Intervals are 95%."
        ),
        "",
        "## The variation the panels hold",
        "",
        "| Count | Value |",
        "|---|---|",
    ]
    labels = {
        "reconstruction_no_lcc_with_log_odds": "Reconstruction panel: route-months with no "
        "low-cost carrier at either endpoint city, log odds defined",
        "reconstruction_no_lcc_with_share": "The same, share of delayed flights defined",
        "article_no_lcc_with_log_odds": "Article's estimation panel: the same, log odds defined",
        "article_no_lcc_with_share": "Article's estimation panel: the same, share defined",
        "routes_first_threatened_2001_01": "Routes first threatened in January 2001",
        "cities": "Cities",
        "cities_reached_2001_01": "Cities reached in January 2001",
        "last_city_reached_ym": "Month the last city was reached",
        "route_months_after_entry": "Route-months after entry on the route, incumbents flying",
        "route_months_after_entry_without_lcc": "Of these, without a low-cost carrier that month",
    }
    lines += [f"| {label} | {_count(key, counts[key])} |" for key, label in labels.items()]
    for event in ("threat", "entry"):
        lines += _event_section(event, results[event])
    return "\n".join(lines) + "\n"


def _count(key: str, value: int) -> str:
    return str(value) if key.endswith("ym") else f"{value:,d}"


def _event_section(event: str, block: dict[str, Any]) -> list[str]:
    counts, by_cluster = block["sample"], block["headline_by_cluster"]
    test, pair_test = block["pre_trend"], block["pre_trend_city_pair"]
    twfe = block["two_way_fixed_effects"]
    lines = [
        "",
        f"## {EVENT_TITLES[event]}",
        "",
        "| Sample | Value |",
        "|---|---|",
        f"| Routes with an outcome in the study period | {counts['routes_with_outcome']} |",
        f"| Of these, treated from their first month | {counts['routes_treated_from_first_month']} |",
        f"| Routes dropped by the support rules | {counts['routes_dropped']} |",
        f"| Routes used | {counts['routes']} |",
        f"| City pairs | {counts['city_pairs']} |",
        f"| Months | {counts['ym_range'][0]} to {counts['ym_range'][1]} |",
        f"| Route-months | {counts['route_months']:,d} |",
        f"| Untreated route-months | {counts['untreated_route_months']:,d} |",
        f"| Treated routes in the headline | {counts['treated_routes_headline']} |",
        f"| Treated route-months in the headline | {counts['treated_route_months_headline']:,d} |",
        f"| Routes used only as controls | {counts['control_only_routes']} |",
        f"| Arrival months (cohorts) | {len(counts['cohorts'])} |",
        f"| Largest cohort, routes | {max(counts['cohorts'].values())} |",
        f"| Mean outcome in the six months before, % | {100 * counts['pre_event_mean']:.1f} |",
        "",
        "| Headline estimate | Points | Standard error | 95% interval | p | Detectable at 80% power |",
        "|---|---|---|---|---|---|",
    ]
    names = {
        "route": "Clustered by route",
        "city_pair": "Clustered by city pair",
        "dyadic": "Dyadic: routes sharing a city",
    }
    for key, label in names.items():
        item = by_cluster[key]
        if item["se"] is None:
            lines.append(f"| {label} | {_points(block['headline']['b'])} | not defined | | | |")
            continue
        lines.append(
            f"| {label} | {_points(block['headline']['b'])} | {100 * item['se']:.1f} | "
            f"{_span(item['ci'])} | {item['p']:.2f} | "
            f"{100 * block['minimum_detectable_effect'][key]:.1f} |"
        )
    lines += [
        "",
        (
            "Plain two-way fixed effects on the same route-months, for comparison: "
            f"{_points(twfe['b'])} points (standard error {100 * twfe['se']:.1f})."
        ),
        "",
        (
            f"Joint test of the six leads: F({test['df'][0]}, {test['df'][1]}) = {test['f']:.2f}, "
            f"{_p(test['p'])} by route; F({pair_test['df'][0]}, {pair_test['df'][1]}) = "
            f"{pair_test['f']:.2f}, {_p(pair_test['p'])} by city pair."
        ),
        "",
        "| Event month | Points | 95% interval | Treated routes |",
        "|---|---|---|---|",
    ]
    lines += [
        f"| {row['k']} | {_points(row['b'])} | {_span(row['ci'])} | {row['n_obs']} |"
        for row in block["pre_trend"]["leads"]
    ]
    lines += [
        f"| {row['k']} | {_points(row['b'])} | {_span(row['ci'])} | {row['routes']} |"
        for row in block["by_event_month"]
    ]
    lines += [
        "",
        (
            "| Sensitivity | Estimate | 95% interval, by route | 95% interval, dyadic | "
            "Pre-trend p | Treated routes | Last month |"
        ),
        "|---|---|---|---|---|---|---|",
    ]
    for key, row in block["sensitivity"].items():
        unit = NOT_A_SHARE.get(key)
        span = _raw_span if unit else _span
        value = f"{row['b']:+.2f} {unit}" if unit else _points(row["b"])
        dyadic = span(row["ci_dyadic"]) if row["ci_dyadic"] else "not defined"
        lines.append(
            f"| {row['label']} | {value} | {span(row['ci'])} | {dyadic} | "
            f"{_p(row['pre_trend_p'])[2:].removeprefix('= ')} | {row['treated_routes']} | {row['last_ym']} |"
        )
    return lines


def p_text(value: float) -> str:
    """A p-value as the report and the figure print it."""
    return _p(value)


def headline_line(event: str, block: dict[str, Any]) -> str:
    """One line for the terminal: the headline of an event, its interval and its pre-trend test."""
    return (
        f"{event}: {_points(block['headline']['b'])} points "
        f"{_span(block['headline']['ci'])}, pre-trend {_p(block['pre_trend']['p'])}; "
        f"{VERDICTS[block['verdict']]}"
    )
