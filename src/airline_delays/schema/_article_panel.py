"""The article's estimation panel (ADR-0020): an explicit list of columns and their definitions."""

from __future__ import annotations

from ._column import Column, _column, _Doc

_ARTICLE_PANEL_SRC = (
    "the article's estimation panel: curated from the authors' final base (Dec 2015) by "
    "airline_delays.estimation.article_panel; upstream ANAC VRA, ANAC tariff microdata, "
    "ANAC statistical data and the authors' construction (ADR-0020)"
)

_FSC_EN = "full-service carriers (TAM, the Varig group, Transbrasil, Vasp)"

_ARTICLE_PANEL_DOCS: dict[str, _Doc] = {
    # keys
    "od": _Doc(
        "string",
        "node pair",
        "Directional city-pair route `o-d` in the 27 node codes of ADR-0001 (MRSP, MRRJ, MRBH for the metropolitan areas, the ICAO code elsewhere); equals `route` in the reconstruction panel.",
        "none",
    ),
    "ym": _Doc("int32", "YYYYMM", "Year-month key, 200201-201312.", "none"),
    "year": _Doc("int16", "year", "Calendar year.", "none"),
    "month": _Doc("int8", "month", "Calendar month, 1-12.", "none"),
    # geography
    "o": _Doc("string", "node", "Origin node (ADR-0001).", "none"),
    "d": _Doc("string", "node", "Destination node (ADR-0001).", "none"),
    "o_uf": _Doc("string", "state", "State (UF) of the origin node.", "none"),
    "d_uf": _Doc(
        "string",
        "state",
        "State (UF) of the destination node.",
        "none",
    ),
    "o_region": _Doc(
        "string",
        "region",
        "IBGE macro-region of the origin node (Norte, Nordeste, Centro-Oeste, Sudeste, Sul); the 60 region x month seasonality dummies are rebuilt from `o_region` and `d_region`.",
        "none",
    ),
    "d_region": _Doc(
        "string",
        "region",
        "IBGE macro-region of the destination node.",
        "none",
    ),
    "km": _Doc(
        "int16",
        "km",
        "Distance between the two nodes, in kilometres.",
        "none",
    ),
    # calendar and volume
    "ndays": _Doc("int8", "days", "Days in the month.", "none"),
    "f": _Doc(
        "int32",
        "flights",
        "Flights scheduled on the route-month, realised plus cancelled -- the article's `f` (ADR-0002).",
        "sum",
    ),
    "fl_can": _Doc("int32", "flights", "Cancelled flights.", "sum"),
    "fl_odel": _Doc(
        "int32",
        "flights",
        "Realised flights that departed more than 0 minutes late.",
        "sum",
    ),
    "fl_ddel": _Doc(
        "int32",
        "flights",
        "Realised flights that arrived more than 0 minutes late.",
        "sum",
    ),
    "prcanc": _Doc(
        "float32",
        "share",
        "Share of scheduled flights cancelled, `fl_can / f`.",
        "recompute",
    ),
    "dailyfl": _Doc(
        "float32",
        "flights/day",
        "Scheduled flights per day, `f / ndays`.",
        "recompute",
    ),
    # delay proportions behind the odds
    "fsc_prdelarr": _Doc(
        "float32",
        "share",
        f"Share of {_FSC_EN} arrivals more than 15 minutes late; the proportion behind `fsc_oddsarr`.",
        "recompute",
    ),
    "fsc_prdeldep": _Doc(
        "float32",
        "share",
        f"Share of {_FSC_EN} departures more than 15 minutes late; the proportion behind `fsc_oddsdep`.",
        "recompute",
    ),
    # regressands
    "fsc_oddsarr": _Doc(
        "float32",
        "log-odds",
        f"ODDS: log-odds ln(p/(1-p)) of the share p of {_FSC_EN} arrivals more than 15 minutes late; null where p is 0 or 1. Regressand of Tables 3-6 and the sample filter of every arrival table.",
        "recompute",
    ),
    "fsc_minsarr": _Doc(
        "float32",
        "minutes",
        f"MINS: mean arrival delay in minutes of {_FSC_EN} flights over the realised flights of the route-month; early arrivals keep their sign, so it may be negative.",
        "recompute",
    ),
    "fsc_minsp15arr": _Doc(
        "float32",
        "minutes",
        "MINS > 15: as MINS, counting only the minutes beyond 15 of each flight.",
        "recompute",
    ),
    "fsc_oddsdep": _Doc(
        "float32",
        "log-odds",
        "ODDSD: the departure counterpart of `fsc_oddsarr` (Table 7), and Table 7's sample filter.",
        "recompute",
    ),
    "fsc_minsdep": _Doc(
        "float32",
        "minutes",
        "MINSD: the departure counterpart of `fsc_minsarr` (Table 7).",
        "recompute",
    ),
    "fsc_minsp15dep": _Doc(
        "float32",
        "minutes",
        "MINSD > 15: the departure counterpart of `fsc_minsp15arr` (Table 7).",
        "recompute",
    ),
    # exogenous regressors
    "maxprdel": _Doc(
        "float32",
        "share",
        "Max prop city delayed flights: the larger of the two endpoint cities' proportions of delayed flights in the month, all carriers.",
        "recompute",
    ),
    "prwheather": _Doc(
        "float32",
        "share",
        "Prop flights with bad weather: share of the route-month's flights whose IAC 1504 justification code is in the article's weather-and-restricted-airport set (`cause_codes.ARTICLE_SETS`; the dominant code is AR, ADR-0005). The spelling is the article's.",
        "recompute",
    ),
    "princident": _Doc(
        "float32",
        "share",
        "Prop flights with incidents: share of flights coded DF, DG, HB, MA or TD (ADR-0005).",
        "recompute",
    ),
    "pr_connc": _Doc(
        "float32",
        "share",
        "Prop flights held for late connections: share of flights coded RA -- aircraft rotation in IAC 1504, which the article reads as waiting for connecting passengers (ADR-0005).",
        "recompute",
    ),
    "dailyflcong": _Doc(
        "float32",
        "flights/day",
        "Nr flights in congested hours: scheduled flights per day of the route in the hours the article classifies as congested at the endpoint airports (a declared-capacity rule, ADR-0007); the classification is the authors'.",
        "recompute",
    ),
    "dailyflncong": _Doc(
        "float32",
        "flights/day",
        "Nr flights in uncongested hours: the complement of `dailyflcong`.",
        "recompute",
    ),
    "cshare": _Doc(
        "int8",
        "flag",
        "Codeshare agreement: 1 while a codeshare agreement covered the route (TAM-Varig, 2003-2005), else 0.",
        "recompute",
    ),
    "lcc": _Doc(
        "int8",
        "flag",
        "LCC presence city-pair: 1 when Gol or Azul sold tickets on the route in the month (ANAC tariff microdata); equals max(`pres_glo`, `pres_azu`) on every row.",
        "recompute",
    ),
    "maxalccfu": _Doc(
        "int8",
        "flag",
        "LCC presence max endpoint cities: 1 when Gol or Azul was present at either endpoint city; equals max(`olccfu`, `dlccfu`).",
        "recompute",
    ),
    # concentration
    "rthhi": _Doc(
        "float32",
        "index 0-1",
        "HHI city-pair: Herfindahl index of the route over paid passengers by airline (ANAC statistical data). The reconstruction panel carries it as null (ADR-0007).",
        "recompute",
    ),
    "maxcthhi": _Doc(
        "float32",
        "index 0-1",
        "HHI max endpoint cities: the larger of the two endpoint cities' passenger HHIs.",
        "recompute",
    ),
    "gmchhi": _Doc(
        "float32",
        "index 0-1",
        "Geometric mean of the two endpoint cities' passenger HHIs, the article's alternative city concentration term.",
        "recompute",
    ),
    "prcongested": _Doc(
        "float32",
        "share",
        "Share of the route-month's flights scheduled in congested hours under the authors' declared-capacity classification (ADR-0007).",
        "recompute",
    ),
    # instruments
    "h1_maxcthhi": _Doc(
        "float32",
        "index 0-1",
        "Hausman-type instrument for `maxcthhi`: the city concentration of other city-pairs in neighbourhood band 1, the authors' spatial construction (article, identification section).",
        "recompute",
    ),
    "h2_maxcthhi": _Doc(
        "float32",
        "index 0-1",
        "Hausman-type instrument for `maxcthhi`, neighbourhood band 2.",
        "recompute",
    ),
    "h3_maxcthhi": _Doc(
        "float32",
        "index 0-1",
        "Hausman-type instrument for `maxcthhi`, neighbourhood band 3.",
        "recompute",
    ),
    "lnh1_maxcthhi": _Doc(
        "float32",
        "log index",
        "Natural log of `h1_maxcthhi`.",
        "recompute",
    ),
    "l1h1_maxcthhi": _Doc(
        "float32",
        "index 0-1",
        "First lag (previous month) of `h1_maxcthhi`; null where the route has no previous month in the panel.",
        "recompute",
    ),
    "l1h2_maxcthhi": _Doc(
        "float32",
        "index 0-1",
        "First lag (previous month) of `h2_maxcthhi`; null where the route has no previous month in the panel.",
        "recompute",
    ),
    "h2_rthhi": _Doc(
        "float32",
        "index 0-1",
        "Hausman-type instrument for `rthhi`: the route concentration of neighbouring city-pairs, band 2.",
        "recompute",
    ),
    # components of the two low-cost dummies
    "pres_glo": _Doc(
        "int8",
        "flag",
        "Gol sold tickets on the route in the month (ANAC tariff microdata).",
        "recompute",
    ),
    "pres_azu": _Doc(
        "int8",
        "flag",
        "Azul sold tickets on the route in the month.",
        "recompute",
    ),
    "pres_tam": _Doc(
        "int8",
        "flag",
        "TAM sold tickets on the route in the month.",
        "recompute",
    ),
    "pres_web": _Doc(
        "int8",
        "flag",
        "Webjet sold tickets on the route in the month; Webjet is not part of the article's `lcc`.",
        "recompute",
    ),
    "olccfu": _Doc(
        "int8",
        "flag",
        "A low-cost carrier (Gol or Azul) was present at the origin city in the month.",
        "recompute",
    ),
    "dlccfu": _Doc(
        "int8",
        "flag",
        "A low-cost carrier (Gol or Azul) was present at the destination city in the month.",
        "recompute",
    ),
}


def _article_panel_doc(name: str) -> _Doc:
    try:
        return _ARTICLE_PANEL_DOCS[name]
    except KeyError:
        raise KeyError(
            f"{name!r} is not a column of the article panel; the layer is an explicit list of "
            f"{len(_ARTICLE_PANEL_DOCS)} columns in schema/_article_panel.py"
        ) from None


ARTICLE_PANEL: list[Column] = [
    _column(name, doc, "article_panel", _ARTICLE_PANEL_SRC)
    for name, doc in _ARTICLE_PANEL_DOCS.items()
]
