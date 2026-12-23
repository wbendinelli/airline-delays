"""The flight-level modelling table, `data/derived/ml/`: column order and definitions."""

from __future__ import annotations

from ._column import Column, _column, _Doc

_ML_SRC = "derived in airline_delays.prediction.dataset from data/staged and the fact table"

ML_NAMES: tuple[str, ...] = (
    "flight_date",
    "year",
    "ym",
    "flight_number",
    "route",
    "month",
    "dow",
    "is_weekend",
    "is_holiday",
    "is_observance",
    "is_holiday_window",
    "is_high_season",
    "sched_dep_hour",
    "sched_arr_hour",
    "sched_block_min",
    "leg_index",
    "origin_icao",
    "dest_icao",
    "origin_node",
    "dest_node",
    "route_kind",
    "distance_km",
    "origin_metro",
    "dest_metro",
    "origin_slot_coordinated",
    "dest_slot_coordinated",
    "origin_movements_hour",
    "dest_movements_hour",
    "origin_movements_day",
    "dest_movements_day",
    "origin_p90_hour",
    "dest_p90_hour",
    "airline",
    "group",
    "class",
    "airline_route_share_l1",
    "airline_origin_share_l1",
    "months_on_route",
    "is_new_on_route",
    "route_late15_l1",
    "route_obs_l1",
    "route_late15_l12",
    "group_late15_l1",
    "flight_no_late15_l3",
    "flight_no_obs_l3",
    "origin_late15_l1",
    "dest_late15_l1",
    "origin_weather_l1",
    "dest_weather_l1",
    "prev_leg",
    "prev_turnaround_min",
    "prev_arr_delay_min",
    "prev_late15",
    "prev_cancelled",
    "is_realized",
    "has_arr_actual",
    "has_dep_actual",
    "actual_time_suspect",
    "on_time_no_bav",
    "prev_arr_known_h1",
    "late15_arr",
    "late30_arr",
    "arr_delay_min",
    "late15_dep",
    "cancelled",
)

"""Column order of `data/derived/ml/year=YYYY/part-0.parquet`.

Kept here rather than imported from `airline_delays.prediction.dataset` so that `airline_delays.schema`
never depends on the modelling package that depends on it;
`tests/test_prediction_leakage.py` asserts the two lists are identical, in
order, which is the same closed loop `tests/test_schema.py` runs for the fact
table.
"""

_ML_DOCS: dict[str, _Doc] = {
    "flight_date": _Doc(
        "date32",
        "date",
        "Scheduled departure date. Rows without a scheduled departure are not in this table.",
        "none",
    ),
    "year": _Doc(
        "int16",
        "year",
        "Calendar year of the scheduled departure.",
        "none",
    ),
    "ym": _Doc(
        "int32",
        "YYYYMM",
        "Year-month key of the scheduled departure; the key every closed lag window is joined on.",
        "none",
    ),
    "flight_number": _Doc(
        "int32",
        "count",
        "Flight number, carried as an identifier; the model sees its lagged delay rate, not the number itself.",
        "none",
    ),
    "route": _Doc(
        "string",
        "node pair",
        "Directional route key origin_node-dest_node; the unit the rolling-origin subsample is drawn on.",
        "none",
    ),
    "month": _Doc(
        "int8",
        "month",
        "Calendar month of the scheduled departure, 1-12.",
        "none",
    ),
    "dow": _Doc(
        "int8",
        "day",
        "Day of week of the scheduled departure, 0 = Monday.",
        "none",
    ),
    "is_weekend": _Doc(
        "int8",
        "flag",
        "1 when the scheduled departure falls on a Saturday or Sunday.",
        "sum",
    ),
    "is_holiday": _Doc(
        "int8",
        "flag",
        "1 when the date is a national holiday by federal law (data/external/holidays.csv).",
        "sum",
    ),
    "is_observance": _Doc(
        "int8",
        "flag",
        "1 on Carnival Monday/Tuesday, Good Friday or Corpus Christi (data/external/observances.csv): days that move schedules without being holidays by law.",
        "sum",
    ),
    "is_holiday_window": _Doc(
        "int8",
        "flag",
        "1 on a holiday or observance and on the day before and after it.",
        "sum",
    ),
    "is_high_season": _Doc(
        "int8",
        "flag",
        "1 in January, July and December, the Brazilian school-holiday months. A declared convention, not a measurement.",
        "sum",
    ),
    "sched_dep_hour": _Doc(
        "int8",
        "hour",
        "Hour of the scheduled departure, 0-23, computed from sched_dep alone, unlike the staged dep_hour, which falls back to the actual departure.",
        "none",
    ),
    "sched_arr_hour": _Doc(
        "int8",
        "hour",
        "Hour of the scheduled arrival, 0-23, computed from sched_arr alone.",
        "none",
    ),
    "sched_block_min": _Doc(
        "int16",
        "minutes",
        "Scheduled block time: minutes between the scheduled departure and the scheduled arrival.",
        "mean",
    ),
    "leg_index": _Doc(
        "int8",
        "count",
        "Position of this leg in the day's chain for the same airline and flight number, by scheduled departure, 1 for the first. Legs scheduled to leave at the same minute share the position (ADR-0033).",
        "mean",
    ),
    "origin_icao": _Doc(
        "string",
        "ICAO code",
        "ICAO code of the origin aerodrome.",
        "none",
    ),
    "dest_icao": _Doc(
        "string",
        "ICAO code",
        "ICAO code of the destination aerodrome.",
        "none",
    ),
    "origin_node": _Doc(
        "string",
        "node code",
        "Origin node (ADR-0001).",
        "none",
    ),
    "dest_node": _Doc(
        "string",
        "node code",
        "Destination node (ADR-0001).",
        "none",
    ),
    "route_kind": _Doc(
        "string",
        "category",
        "shuttle (MRSP-MRRJ either way), metro (both ends metropolitan nodes), capital (both ends in nodes.csv), mixed (one end), other.",
        "none",
    ),
    "distance_km": _Doc(
        "float32",
        "km",
        "Great-circle distance between the two nodes (data/external/distances_km.csv); null off the 27-node network.",
        "mean",
    ),
    "origin_metro": _Doc(
        "int8",
        "flag",
        "1 when the origin airport belongs to one of the three metropolitan nodes (ADR-0001).",
        "sum",
    ),
    "dest_metro": _Doc(
        "int8",
        "flag",
        "1 when the destination airport belongs to one of the three metropolitan nodes.",
        "sum",
    ),
    "origin_slot_coordinated": _Doc(
        "int8",
        "flag",
        "1 when the origin airport was slot-coordinated at this month (data/external/slots.csv: SBGR from 2009-01, SBRJ from 2009-03). Congonhas is absent because no act or date was found for it.",
        "sum",
    ),
    "dest_slot_coordinated": _Doc(
        "int8",
        "flag",
        "1 when the destination airport was slot-coordinated at this month.",
        "sum",
    ),
    "origin_movements_hour": _Doc(
        "int16",
        "movements",
        "Movements scheduled at the origin airport in the flight's own scheduled departure hour, counted over every staged row of the year, extras, international and cargo included, because they occupy the same runway.",
        "recompute",
    ),
    "dest_movements_hour": _Doc(
        "int16",
        "movements",
        "Movements scheduled at the destination airport in the flight's scheduled arrival hour, on the same rule.",
        "recompute",
    ),
    "origin_movements_day": _Doc(
        "int16",
        "movements",
        "Movements scheduled at the origin airport on the whole day.",
        "recompute",
    ),
    "dest_movements_day": _Doc(
        "int16",
        "movements",
        "Movements scheduled at the destination airport on the arrival day.",
        "recompute",
    ),
    "origin_p90_hour": _Doc(
        "float32",
        "flag",
        "1 when origin_movements_hour reaches the airport's p90 of scheduled movements per day-hour in the PREVIOUS calendar year (ADR-0007 proxy with the window closed, ADR-0009); null in the first year of a build, which has no previous year.",
        "recompute",
    ),
    "dest_p90_hour": _Doc(
        "float32",
        "flag",
        "The same busy-hour flag at the destination airport.",
        "recompute",
    ),
    "airline": _Doc(
        "string",
        "ICAO designator",
        "Three-letter ICAO designator of the operating airline.",
        "none",
    ),
    "group": _Doc(
        "string",
        "group code",
        "Airline economic group at this month (ADR-0003); an unlabelled airline keeps its own ICAO code.",
        "none",
    ),
    "class": _Doc(
        "string",
        "class",
        "Business-model class: FSC, LCC, regional or other (ADR-0011).",
        "none",
    ),
    "airline_route_share_l1": _Doc(
        "float32",
        "share",
        "The group's share of the route's flights in the PREVIOUS month, from the fact table.",
        "recompute",
    ),
    "airline_origin_share_l1": _Doc(
        "float32",
        "share",
        "The group's share of the departures from the origin node in the previous month.",
        "recompute",
    ),
    "months_on_route": _Doc(
        "float32",
        "months",
        "Months the group had been continuously on the route as of the previous month, counted from the fact table's is_entry (a gap in the calendar restarts the count). Null when the group was not on the route last month.",
        "recompute",
    ),
    "is_new_on_route": _Doc(
        "int8",
        "flag",
        "1 when months_on_route is null: the group did not fly this route in the previous month.",
        "sum",
    ),
    "route_late15_l1": _Doc(
        "float32",
        "share",
        "Share of the route's observed arrivals more than 15 minutes late in the PREVIOUS month. Denominator arr_delay_obs, so empty_actual_means_on_time = False (ADR-0012).",
        "recompute",
    ),
    "route_obs_l1": _Doc(
        "int32",
        "flights",
        "Arrivals with an actual timestamp on the route in the previous month: the support behind route_late15_l1, so a rate over three flights is distinguishable from one over three hundred.",
        "recompute",
    ),
    "route_late15_l12": _Doc(
        "float32",
        "share",
        "The same rate twelve months before, which carries the seasonality the one-month lag cannot.",
        "recompute",
    ),
    "group_late15_l1": _Doc(
        "float32",
        "share",
        "Share of the airline group's observed arrivals more than 15 minutes late in the previous month, over its whole network.",
        "recompute",
    ),
    "flight_no_late15_l3": _Doc(
        "float32",
        "share",
        "Share of arrivals more than 15 minutes late for this airline and flight number over the three previous months (t-3, t-2, t-1).",
        "recompute",
    ),
    "flight_no_obs_l3": _Doc(
        "int32",
        "flights",
        "Observations behind flight_no_late15_l3.",
        "recompute",
    ),
    "origin_late15_l1": _Doc(
        "float32",
        "share",
        "Share of departures from the origin node more than 15 minutes late in the previous month.",
        "recompute",
    ),
    "dest_late15_l1": _Doc(
        "float32",
        "share",
        "Share of arrivals at the destination node more than 15 minutes late in the previous month.",
        "recompute",
    ),
    "origin_weather_l1": _Doc(
        "float32",
        "share",
        "Share of departures from the origin node carrying a weather justification code (ADR-0005 category 'weather') in the previous month: the closed-window stand-in for a METAR the VRA does not have.",
        "recompute",
    ),
    "dest_weather_l1": _Doc(
        "float32",
        "share",
        "The same weather-code share among arrivals at the destination node.",
        "recompute",
    ),
    "prev_leg": _Doc(
        "int8",
        "flag",
        "1 when a previous leg of the same airline and flight number, on the same day, is scheduled to arrive at this flight's origin airport before it departs. Where several are, the inbound leg is the one scheduled to arrive last; ADR-0033 says which record is read when two share that minute.",
        "sum",
    ),
    "prev_turnaround_min": _Doc(
        "float32",
        "minutes",
        "Scheduled turnaround: minutes between the inbound leg's scheduled arrival and this flight's scheduled departure. Null without a linked leg.",
        "mean",
    ),
    "prev_arr_delay_min": _Doc(
        "float32",
        "minutes",
        "H-1 only. Signed arrival delay of the inbound leg, in minutes. Its actual outcome, whether or not it had landed an hour before departure; never known the day before.",
        "mean",
    ),
    "prev_late15": _Doc(
        "float32",
        "flag",
        "H-1 only. 1 when the inbound leg arrived more than 15 minutes late.",
        "sum",
    ),
    "prev_cancelled": _Doc(
        "float32",
        "flag",
        "H-1 only. 1 when the inbound leg was cancelled.",
        "sum",
    ),
    "is_realized": _Doc(
        "bool",
        "flag",
        "Whether the flight operated. A diagnostic, never a feature: it is known only after the fact.",
        "sum",
    ),
    "has_arr_actual": _Doc(
        "bool",
        "flag",
        "Whether an actual arrival timestamp exists. Diagnostic: it is what decides whether the arrival targets exist (ADR-0012).",
        "sum",
    ),
    "has_dep_actual": _Doc(
        "bool",
        "flag",
        "Whether an actual departure timestamp exists.",
        "sum",
    ),
    "actual_time_suspect": _Doc(
        "bool",
        "flag",
        "ADR-0015: an actual timestamp a whole day or more away from the schedule (|delay| >= 1440 minutes), which in the raw files is a month typo, not an operation. Excluded from every delay target, counted per year; kept as a row, because the flight was still scheduled and still occupied its slot.",
        "sum",
    ),
    "on_time_no_bav": _Doc(
        "bool",
        "flag",
        "ADR-0017 reading B: a realised flight of a pre-2010 year, operated by a carrier whose groups.csv class is FSC, LCC or regional, with an empty actual departure or arrival time. IAC 1504 issues the Boletim de Alteracao de Voo only when there is an alteration, so the empty field is the absence of a reported alteration and the delay is read as 0. Never a feature: it is a fact about the outcome.",
        "sum",
    ),
    "prev_arr_known_h1": _Doc(
        "float32",
        "flag",
        "Diagnostic: 1 when the inbound leg's ACTUAL arrival happened at least 60 minutes before this flight's scheduled departure, so prev_arr_delay_min would really be known at H-1. Reported per year rather than used to null the feature, because ADR-0009 defines the horizon.",
        "recompute",
    ),
    "late15_arr": _Doc(
        "float32",
        "flag",
        "TARGET. 1 when the arrival delay exceeds 15 minutes. Null on a cancelled flight, on a realised flight with no actual arrival time (ADR-0012) and on a flight whose timestamps are suspect (ADR-0015), never zero.",
        "sum",
    ),
    "late30_arr": _Doc(
        "float32",
        "flag",
        "TARGET. 1 when the arrival delay exceeds 30 minutes, ANAC's own second band.",
        "sum",
    ),
    "arr_delay_min": _Doc(
        "float32",
        "minutes",
        "TARGET, regression. Signed arrival delay in minutes, actual minus scheduled, early arrivals negative (ADR-0008). Suspect timestamps are already out (ADR-0015); the symmetric outlier threshold of ADR-0015 is not applied here, because trimming a regression target is the consumer's decision.",
        "mean",
    ),
    "late15_dep": _Doc(
        "float32",
        "flag",
        "TARGET. 1 when the departure delay exceeds 15 minutes.",
        "sum",
    ),
    "cancelled": _Doc(
        "int8",
        "flag",
        "TARGET. 1 when the flight was cancelled. Defined on every row, because the table is the SCHEDULED universe, not the realised one: this is the only target with no ADR-0012 exclusion.",
        "sum",
    ),
}


def _ml_doc(name: str) -> _Doc:
    """Definition of one column of the flight-level modelling table."""
    try:
        return _ML_DOCS[name]
    except KeyError as exc:
        raise KeyError(
            f"{name!r} is not a registered ml column; add it to airline_delays.schema._ml._ML_DOCS"
        ) from exc


def ml_columns() -> list[Column]:
    """Registry entries for the flight-level modelling table, in column order."""
    return [_column(name, _ml_doc(name), "ml", _ML_SRC) for name in ML_NAMES]


ML: list[Column] = ml_columns()
