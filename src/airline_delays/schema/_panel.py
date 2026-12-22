"""Definitions of the reconstruction panel: the article's names, the carrier slices, the city sides."""

from __future__ import annotations

from ._column import Aggregation, _Doc
from ._measures import _measure_doc

_SLICES: dict[str, str] = {
    "fsc": "the article's FSC group set (TAM, Varig, Transbrasil, Vasp), which excludes Avianca Brasil",
    "lccclass": "carriers of class LCC, Webjet included",
    "fscc": "carriers of class FSC (ADR-0003)",
    "lccfu": "the Gol and Azul groups, the article's LCC set",
}

_ARTICLE_DOCS: dict[str, _Doc] = {
    "f": _Doc(
        "int32",
        "flights",
        "Article `f`: flights scheduled on the route-month, realised plus cancelled (ADR-0002).",
        "sum",
    ),
    "fl_real": _Doc(
        "int32",
        "flights",
        "Flights of the route-month that operated.",
        "sum",
    ),
    "fl_can": _Doc(
        "int32",
        "flights",
        "Article `fl_can`: flights of the route-month that did not operate.",
        "sum",
    ),
    "fl_odel": _Doc(
        "int32",
        "flights",
        "Article `fl_odel`: realised flights that departed more than 0 minutes late: the article's cut is 0, not 15.",
        "sum",
    ),
    "fl_ddel": _Doc(
        "int32",
        "flights",
        "Article `fl_ddel`: realised flights that arrived more than 0 minutes late. Reproduces at 59.8% under the same rule that gives 92.4% for departures; the asymmetry is declared, not resolved (ADR-0002).",
        "sum",
    ),
    "ndays": _Doc("int16", "days", "Days in the calendar month.", "none"),
    "dailyfl": _Doc(
        "float32",
        "flights/day",
        "Article `dailyfl`: f divided by the days in the month.",
        "recompute",
    ),
    "dailyfl00": _Doc(
        "float32",
        "hundred flights/day",
        "Article `dailyfl00`: dailyfl divided by 100.",
        "recompute",
    ),
    "prcanc": _Doc(
        "float32",
        "share",
        "Article `prcanc`: fl_can divided by f.",
        "recompute",
    ),
    "all_prdelarr": _Doc(
        "float32",
        "share",
        "All carriers: realised flights arriving more than 15 minutes late, over the arrival denominator.",
        "recompute",
    ),
    "all_prdeldep": _Doc(
        "float32",
        "share",
        "All carriers: realised flights departing more than 15 minutes late.",
        "recompute",
    ),
    "all_minsarr": _Doc(
        "float32",
        "minute/flight",
        "Article `all_minsarr`: sum of every carrier's signed arrival delay divided by the realised flights of the route-month.",
        "recompute",
    ),
    "all_minsdep": _Doc(
        "float32",
        "minute/flight",
        "The departure counterpart of all_minsarr.",
        "recompute",
    ),
    "pres_glo": _Doc(
        "int8",
        "flag",
        "The Gol group operated the route this month (VRA operations). The article's `pres_glo` is read from ticket sales.",
        "recompute",
    ),
    "pres_azu": _Doc(
        "int8",
        "flag",
        "The Azul group operated the route this month.",
        "recompute",
    ),
    "pres_tam": _Doc(
        "int8",
        "flag",
        "The TAM group operated the route this month.",
        "recompute",
    ),
    "lcc": _Doc(
        "int8",
        "flag",
        "Article `lcc`: Gol or Azul present on the route. Here from VRA operations; the article reads it from the tariff base (ticket sales).",
        "recompute",
    ),
    "olccfu": _Doc(
        "int8",
        "flag",
        "Article `olccfu`: Gol or Azul operated some route touching the origin city this month.",
        "recompute",
    ),
    "dlccfu": _Doc(
        "int8",
        "flag",
        "Article `dlccfu`: the same at the destination city.",
        "recompute",
    ),
    "maxalccfu": _Doc(
        "int8",
        "flag",
        "Article `maxalccfu`: the larger of olccfu and dlccfu.",
        "recompute",
    ),
    "prwheather": _Doc(
        "float32",
        "share",
        "Article `prwheather` (the misspelling is the article's): flights coded AI, AJ, AM, AR, RI, RM, WA, WO, WR, WT, XI, XJ, XM, XO, XS, XT divided by f. Not only weather: its dominant code is AR, restricted airport (ADR-0005). Reproduces at 98.5%.",
        "recompute",
    ),
    "princident": _Doc(
        "float32",
        "share",
        "Article `princident`: flights coded DF, DG, HB, MA, TD divided by f. Reproduces at 99.1%.",
        "recompute",
    ),
    "pr_connc": _Doc(
        "float32",
        "share",
        "Article `pr_connc`: flights coded RA divided by f. RA is aircraft rotation, not passengers held for a connection as the article's label says. Reproduces at 99.2%.",
        "recompute",
    ),
    "rthhi": _Doc(
        "float32",
        "index 0-1",
        "Article `rthhi`: route concentration over paid passengers. Null throughout: the VRA has no traffic and ANAC's statistical data are not collected (ADR-0004). See rthhi_flights.",
        "recompute",
    ),
    "maxcthhi": _Doc(
        "float32",
        "index 0-1",
        "Article `maxcthhi`: the larger endpoint-city passenger HHI. Null for the same reason as rthhi.",
        "recompute",
    ),
    "gmchhi": _Doc(
        "float32",
        "index 0-1",
        "Article `gmchhi`: geometric mean of the two endpoint-city passenger HHIs. Null for the same reason.",
        "recompute",
    ),
    "prcongested": _Doc(
        "float32",
        "share",
        "Article `prcongested`: share of flights in a clock hour above the airport's declared capacity. Null: capacity.csv holds one airport, and one row is not a panel (ADR-0007). The p90 proxy is o_/d_sh_movements_congested.",
        "recompute",
    ),
    "rthhi_flights": _Doc(
        "float32",
        "index 0-1",
        "Route concentration over flights, the VRA-computable counterpart of rthhi.",
        "recompute",
    ),
    "maxcthhi_flights": _Doc(
        "float32",
        "index 0-1",
        "The larger of the two endpoint cities' flight HHIs.",
        "recompute",
    ),
    "gmchhi_flights": _Doc(
        "float32",
        "index 0-1",
        "Geometric mean of the two endpoint cities' flight HHIs.",
        "recompute",
    ),
    "maxcongested": _Doc(
        "float32",
        "share",
        "The larger of the two endpoint cities' congestion proxies (ADR-0007).",
        "recompute",
    ),
    "maxprdel_proxy": _Doc(
        "float32",
        "share",
        "Proxy for the article's `maxprdel`: the larger of the two endpoint cities' arrival-delay rates. The article's own definition was not recovered (over 40 candidates tested) and is not claimed here.",
        "recompute",
    ),
    "distance_km": _Doc(
        "float32",
        "kilometre",
        "Great-circle distance between the two nodes, from data/external/distances_km.csv.",
        "none",
    ),
    "empty_actual_means_on_time": _Doc(
        "int8",
        "flag",
        "The ADR-0012 convention this table was built under: 1 means a realised flight with no actual time counted as on schedule, the article's own convention.",
        "none",
    ),
}

_SLICE_SUFFIX_DOCS: dict[str, tuple[str, str, str, Aggregation]] = {
    "f": (
        "int32",
        "flights",
        "Flights of {en} on the route-month, realised plus cancelled.",
        "sum",
    ),
    "n": (
        "int32",
        "flights",
        "Realised flights of {en} on the route-month.",
        "sum",
    ),
    "prdelarr": (
        "float32",
        "share",
        "Flights of {en} arriving more than 15 minutes late, over their arrival denominator. The article's ODDS is built on this.",
        "recompute",
    ),
    "prdelarr1530": (
        "float32",
        "share",
        "Flights of {en} arriving between 15 and 30 minutes late.",
        "recompute",
    ),
    "prdelarr30m": (
        "float32",
        "share",
        "Flights of {en} arriving more than 30 minutes late.",
        "recompute",
    ),
    "prdeldep": (
        "float32",
        "share",
        "Flights of {en} departing more than 15 minutes late.",
        "recompute",
    ),
    "oddsarr": (
        "float32",
        "log-odds",
        "Log-odds of the arrival proportion of {en}; null at 0 and 1.",
        "recompute",
    ),
    "oddsdep": (
        "float32",
        "log-odds",
        "Log-odds of the departure proportion of {en}.",
        "recompute",
    ),
    "minsarr": (
        "float32",
        "minute/flight",
        "Sum of the signed arrival delays of {en} divided by the realised flights of ALL carriers on the route-month. The denominator is the article's, and it dilutes the mean by the other carriers' share.",
        "recompute",
    ),
    "minsdep": (
        "float32",
        "minute/flight",
        "The departure counterpart of minsarr for {en}.",
        "recompute",
    ),
    "minsp15arr": (
        "float32",
        "minute/flight",
        "Sum of the arrival delays of {en} counting only what exceeds 15 minutes, over the same denominator.",
        "recompute",
    ),
    "minsp15dep": (
        "float32",
        "minute/flight",
        "The departure counterpart of minsp15arr for {en}.",
        "recompute",
    ),
    "minsarr_trunc": (
        "float32",
        "minute/flight",
        "minsarr with early arrivals truncated at zero, the article's convention (ADR-0008); published next to the signed one, not instead of it.",
        "recompute",
    ),
    "minsdep_trunc": (
        "float32",
        "minute/flight",
        "The departure counterpart of minsarr_trunc.",
        "recompute",
    ),
}


def _panel_doc(name: str) -> _Doc:
    """Definition of one panel column: article, slice, city side, or shared measure."""
    if name in _ARTICLE_DOCS:
        return _ARTICLE_DOCS[name]
    for stem, slice_en in _SLICES.items():
        if name.startswith(f"{stem}_"):
            suffix = name[len(stem) + 1 :]
            if suffix in _SLICE_SUFFIX_DOCS:
                dtype, unit, en, aggregation = _SLICE_SUFFIX_DOCS[suffix]
                return _Doc(dtype, unit, en.format(en=slice_en), aggregation)
            try:
                base = _measure_doc(suffix)
            except KeyError:
                # Not a slice at all: `lccfu_present` shares a prefix with the
                # `lccfu_` slice and is a city-level presence dummy of its own.
                break
            return _Doc(
                base.dtype,
                base.unit,
                f"{base.en} Restricted to {slice_en}.",
                base.aggregation,
            )
    for prefix, side_en in (
        ("o_", "origin"),
        ("d_", "destination"),
    ):
        if name.startswith(prefix):
            base = _panel_doc(name[len(prefix) :])
            return _Doc(
                base.dtype,
                base.unit,
                f"{base.en} Measured at the {side_en} city of the route.",
                "recompute",
            )
    return _measure_doc(name)
