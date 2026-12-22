"""Definitions of the measures the fact table and the city projections share, resolved by name."""

from __future__ import annotations

from airline_delays.definitions import cause_codes

from ._column import _Doc

_SIDES: dict[str, str] = {"dep": "departure", "arr": "arrival"}
_VERBS: dict[str, tuple[str, str]] = {"dep": ("depart", "departed"), "arr": ("arrive", "arrived")}

_CUTS: dict[str, str] = {
    "gt0": "more than 0 minutes late",
    "gt15": "more than 15 minutes late",
    "gt30": "more than 30 minutes late",
    "gt60": "more than 60 minutes late",
    "1530": "between 15 and 30 minutes late",
}

_CLASSES: tuple[str, ...] = ("fsc", "lcc", "regional", "other")

_KEY_DOCS: dict[str, _Doc] = {
    "ym": _Doc("int32", "YYYYMM", "Year-month key.", "none"),
    "year": _Doc("int16", "year", "Calendar year.", "none"),
    "month": _Doc("int8", "month", "Calendar month, 1-12.", "none"),
    "route": _Doc(
        "string",
        "node pair",
        "Directional route, origin_node-dest_node (ADR-0001).",
        "none",
    ),
    "origin_node": _Doc("string", "node code", "Origin node (ADR-0001).", "none"),
    "dest_node": _Doc("string", "node code", "Destination node (ADR-0001).", "none"),
    "node": _Doc(
        "string",
        "node code",
        "City node the row describes (ADR-0001).",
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
}


def _measure_doc(name: str) -> _Doc:
    """Definition, unit and aggregation rule of one measure, by name.

    Deliberately a long, flat if-chain: each branch is one column family and
    reads as its own sentence. Raises for an unknown name, so a column added to
    the fact table without a definition here fails loudly instead of shipping
    undocumented.
    """
    if name in _KEY_DOCS:
        return _KEY_DOCS[name]
    if name.startswith("sched_dep_h"):
        hour = name[-2:]
        return _Doc(
            "int32",
            "flights",
            f"Flights of the cell whose scheduled departure falls in hour {hour} local time.",
            "sum",
        )
    for category in (
        "weather",
        "airport_restricted",
        "rotation",
        "technical",
        "operational",
        "authorised",
        "other",
    ):
        if name == f"cause_{category}":
            return _Doc(
                "int32",
                "flights",
                f"Flights whose IAC 1504 justification code falls in the ADR-0005 category '{category}'.",
                "sum",
            )
        if name == f"sh_cause_{category}":
            return _Doc(
                "float32",
                "share",
                f"cause_{category} divided by the flights of the cell.",
                "recompute",
            )
    for set_name, set_codes in cause_codes.ARTICLE_SETS.items():
        if name == set_name:
            joined = ", ".join(set_codes)
            return _Doc(
                "float32",
                "share",
                f"Flights coded {joined} divided by the flights (or movements) of the cell: the article's '{set_name}'.",
                "recompute",
            )
    for klass in _CLASSES:
        if name == f"sh_flights_{klass}":
            return _Doc(
                "float32",
                "share",
                f"Share of the cell's flights flown by carriers of class {klass.upper()} (ADR-0011).",
                "recompute",
            )
        if name == f"sh_movements_{klass}":
            return _Doc(
                "float32",
                "share",
                f"Share of the node's movements flown by carriers of class {klass.upper()} (ADR-0011).",
                "recompute",
            )
    if name == "cause_none":
        return _Doc(
            "int32",
            "flights",
            "Flights with no justification code: no occurrence was reported.",
            "sum",
        )
    if name == "sh_cause_none":
        return _Doc(
            "float32",
            "share",
            "cause_none divided by the flights of the cell.",
            "recompute",
        )
    if name.startswith("cause_set_"):
        set_name = name[len("cause_set_") :]
        codes = ", ".join(cause_codes.ARTICLE_SETS[set_name])
        return _Doc(
            "int32",
            "flights",
            f"Flights whose justification code is in the article's '{set_name}' set ({codes}).",
            "sum",
        )
    if name in ("cancel_technical", "cancel_weather", "cancel_authorised"):
        from airline_delays import fact

        codes = ", ".join(fact.CANCEL_CAUSES[name])
        return _Doc(
            "int32",
            "flights",
            f"Cancelled flights with code {codes}.",
            "sum",
        )
    if name.startswith("sh_cancel_"):
        stem = name[len("sh_") :]
        return _Doc(
            "float32",
            "share",
            f"{stem} divided by the cancelled flights of the cell.",
            "recompute",
        )
    doc = _side_doc(name)
    if doc is not None:
        return doc
    if name in _PLAIN_DOCS:
        return _PLAIN_DOCS[name]
    raise KeyError(f"no registry definition for measure {name!r}; add one in airline_delays.schema")


def _side_doc(name: str) -> _Doc | None:
    """Definitions of the two symmetric departure/arrival families."""
    for side, side_en in _SIDES.items():
        if name == f"{side}_delay_obs":
            return _Doc(
                "int32",
                "flights",
                f"Realised flights with an observed signed {side_en} delay, both timestamps present.",
                "sum",
            )
        if name == f"{side}_missing_actual":
            return _Doc(
                "int32",
                "flights",
                f"Realised flights with a scheduled {side_en} but no actual one: the rows the 2019 vintage read as on time (ADR-0012).",
                "sum",
            )
        if name == f"{side}_early":
            return _Doc(
                "int32",
                "flights",
                f"Realised flights that {_VERBS[side][1]} early, signed delay below zero (ADR-0008).",
                "sum",
            )
        if name == f"{side}_outliers":
            return _Doc(
                "int32",
                "flights",
                f"Realised flights whose {side_en} delay reaches the outlier threshold of 313.25 minutes (ADR-0008); excluded from every sum of minutes.",
                "sum",
            )
        if name == f"{side}_delay_denominator":
            return _Doc(
                "float32",
                "flights",
                f"Flights the {side_en}-delay proportions of this row were divided by, under the convention in force (ADR-0012).",
                "recompute",
            )
        if name == f"{side}_delay_mean_min":
            return _Doc(
                "float32",
                "minute",
                f"Mean signed {side_en} delay over the denominator, outliers removed; early flights count negative (ADR-0008).",
                "recompute",
            )
        if name == f"{side}_delay_mean_pos_min":
            return _Doc(
                "float32",
                "minute",
                f"Mean {side_en} delay truncated at zero, the article's convention (ADR-0008).",
                "recompute",
            )
        if name == f"{side}_delay_median_min":
            return _Doc(
                "float32",
                "minute",
                f"Median {side_en} delay, recomputed from the flights of this cell (ADR-0004).",
                "recompute",
            )
        if name == f"{side}_delay_p90_min":
            return _Doc(
                "float32",
                "minute",
                f"90th percentile of the {side_en} delay, recomputed from the flights.",
                "recompute",
            )
        if name == f"sum_{side}_delay_min":
            return _Doc(
                "float64",
                "minute",
                f"Sum of the signed {side_en} delays, outliers removed, early flights negative (ADR-0008).",
                "sum",
            )
        if name == f"sum_{side}_delay_pos_min":
            return _Doc(
                "float64",
                "minute",
                f"Sum of the {side_en} delays truncated at zero, outliers removed.",
                "sum",
            )
        if name == f"sum_{side}_delay_p15_min":
            return _Doc(
                "float64",
                "minute",
                f"Sum of the {side_en} delays counting only what exceeds 15 minutes, zero otherwise.",
                "sum",
            )
        for cut, cut_en in _CUTS.items():
            if name == f"{side}_delayed_{cut}":
                return _Doc(
                    "int32",
                    "flights",
                    f"Realised flights whose {side_en} was {cut_en}.",
                    "sum",
                )
            if name == f"sh_{side}_{cut}":
                return _Doc(
                    "float32",
                    "share",
                    f"{side}_delayed_{cut} divided by the {side_en}-delay denominator.",
                    "recompute",
                )
        if name == f"sh_{side}_early":
            return _Doc(
                "float32",
                "share",
                f"{side}_early divided by the {side_en}-delay denominator.",
                "recompute",
            )
        if name == f"{side}_flights":
            return _Doc(
                "int32",
                "flights",
                f"Flights of the universe scheduled to {_VERBS[side][0]} at this node.",
                "sum",
            )
        if name == f"{side}_realized":
            return _Doc(
                "int32",
                "flights",
                f"Realised flights scheduled to {_VERBS[side][0]} at this node.",
                "sum",
            )
        if name == f"{side}_cancelled":
            return _Doc(
                "int32",
                "flights",
                f"Cancelled flights scheduled to {_VERBS[side][0]} at this node.",
                "sum",
            )
    if name == "sh_arr_1530":
        return _Doc(
            "float32",
            "share",
            "arr_delayed_1530 divided by the arrival-delay denominator.",
            "recompute",
        )
    return None


_PLAIN_DOCS: dict[str, _Doc] = {
    "flights": _Doc(
        "int32",
        "flights",
        "Flights of the replication universe scheduled in the cell: realised plus cancelled (ADR-0002). This is the article's `f`.",
        "sum",
    ),
    "realized": _Doc(
        "int32",
        "flights",
        "Flights of the cell that operated.",
        "sum",
    ),
    "cancelled": _Doc(
        "int32",
        "flights",
        "Flights of the cell published as cancelled.",
        "sum",
    ),
    "n_flight_numbers": _Doc(
        "int32",
        "count",
        "Distinct flight numbers in the cell; not additive, because two groups can reuse a number.",
        "recompute",
    ),
    "recovery_obs": _Doc(
        "int32",
        "flights",
        "Realised flights with both delays observed, the base of the recovery measures.",
        "sum",
    ),
    "sum_recovery_min": _Doc(
        "float64",
        "minute",
        "Sum of arrival delay minus departure delay; negative means time was made up in the air.",
        "sum",
    ),
    "recovered_gt15": _Doc(
        "int32",
        "flights",
        "Flights that left more than 15 minutes late and still arrived within 15.",
        "sum",
    ),
    "sched_block_obs": _Doc(
        "int32",
        "flights",
        "Flights with a scheduled block time.",
        "sum",
    ),
    "sum_sched_block_min": _Doc(
        "float64",
        "minute",
        "Sum of the scheduled block times.",
        "sum",
    ),
    "sum_sched_block_sq": _Doc(
        "float64",
        "minute^2",
        "Sum of the squared scheduled block times, so the standard deviation is exact at any grain.",
        "sum",
    ),
    "actual_block_obs": _Doc(
        "int32",
        "flights",
        "Flights with an actual block time.",
        "sum",
    ),
    "sum_actual_block_min": _Doc(
        "float64",
        "minute",
        "Sum of the actual block times.",
        "sum",
    ),
    "padding_obs": _Doc(
        "int32",
        "flights",
        "Realised flights with both block times, the base of the padding measure.",
        "sum",
    ),
    "sum_padding_min": _Doc(
        "float64",
        "minute",
        "Sum of scheduled minus actual block time: positive means the schedule held slack.",
        "sum",
    ),
    "weekend_flights": _Doc(
        "int32",
        "flights",
        "Flights of the cell on a Saturday or Sunday.",
        "sum",
    ),
    "night_flights": _Doc(
        "int32",
        "flights",
        "Flights scheduled to depart between 22:00 and 05:59.",
        "sum",
    ),
    "is_entry": _Doc(
        "int8",
        "flag",
        "The group operated this route this month and not in the previous calendar month.",
        "sum",
    ),
    "is_exit": _Doc(
        "int8",
        "flag",
        "The group operated this route this month and not in the next calendar month.",
        "sum",
    ),
    "sched_block_mean_min": _Doc(
        "float32",
        "minute",
        "Mean scheduled block time of the cell.",
        "recompute",
    ),
    "sched_block_sd_min": _Doc(
        "float32",
        "minute",
        "Sample standard deviation of the scheduled block time, from the two sums.",
        "recompute",
    ),
    "padding_mean_min": _Doc(
        "float32",
        "minute",
        "Mean scheduled slack: scheduled minus actual block time.",
        "recompute",
    ),
    "recovery_mean_min": _Doc(
        "float32",
        "minute",
        "Mean in-flight recovery: arrival delay minus departure delay.",
        "recompute",
    ),
    "sh_recovered": _Doc(
        "float32",
        "share",
        "recovered_gt15 divided by recovery_obs.",
        "recompute",
    ),
    "sh_night": _Doc(
        "float32",
        "share",
        "night_flights divided by the flights of the cell.",
        "recompute",
    ),
    "sh_weekend": _Doc(
        "float32",
        "share",
        "weekend_flights divided by the flights of the cell.",
        "recompute",
    ),
    "sh_cancel": _Doc(
        "float32",
        "share",
        "Cancelled flights divided by the flights of the cell.",
        "recompute",
    ),
    "peak_hour_share": _Doc(
        "float32",
        "share",
        "Share of the cell's flights in its busiest scheduled departure hour.",
        "recompute",
    ),
    "hhi_hours": _Doc(
        "float32",
        "index 0-1",
        "Herfindahl index of the scheduled departure hours: how concentrated the timetable is in the day.",
        "recompute",
    ),
    "n_groups": _Doc(
        "int32",
        "count",
        "Airline groups with at least one flight in the cell.",
        "recompute",
    ),
    "hhi_flights": _Doc(
        "float32",
        "index 0-1",
        "Herfindahl index over the groups' shares of flights; not the article's passenger-based `rthhi` (ADR-0004).",
        "recompute",
    ),
    "sh_leader": _Doc(
        "float32",
        "share",
        "Flight share of the largest group in the cell.",
        "recompute",
    ),
    "n_entries": _Doc(
        "int32",
        "count",
        "Groups operating the route this month that did not operate it in the previous calendar month.",
        "sum",
    ),
    "n_exits": _Doc(
        "int32",
        "count",
        "Groups operating the route this month that do not operate it in the next calendar month.",
        "sum",
    ),
    "entry_lcc": _Doc(
        "int8",
        "flag",
        "Gol or Azul entered this route this month.",
        "recompute",
    ),
    "movements": _Doc(
        "int32",
        "movements",
        "Scheduled movements at the node: departures plus arrivals of the universe.",
        "sum",
    ),
    "movements_realized": _Doc("int32", "movements", "Movements that operated.", "sum"),
    "movements_cancelled": _Doc("int32", "movements", "Movements cancelled.", "sum"),
    "mov_hour_max": _Doc(
        "float32",
        "movements",
        "Busiest single day-hour of the month at this node.",
        "recompute",
    ),
    "mov_hour_mean": _Doc(
        "float32",
        "movements",
        "Mean movements over the day-hours that had any movement.",
        "recompute",
    ),
    "congested_hours": _Doc(
        "int32",
        "count",
        "Day-hours of the month at or above the node's own p90 for the year (ADR-0007).",
        "recompute",
    ),
    "congested_movements": _Doc(
        "int32",
        "movements",
        "Movements inside those congested day-hours.",
        "recompute",
    ),
    "sh_movements_congested": _Doc(
        "float32",
        "share",
        "Share of the node's monthly movements in congested day-hours; the ADR-0007 proxy for the article's `prcongested`.",
        "recompute",
    ),
    "lccfu_present": _Doc(
        "int8",
        "flag",
        "Gol or Azul operated at least one route touching this node this month.",
        "recompute",
    ),
    "n_hub_groups": _Doc(
        "int32",
        "count",
        "Groups for which this node is a hub this month (share, ratio and volume floors of airline_delays.definitions.hubs).",
        "recompute",
    ),
    "hub_max_score": _Doc(
        "float32",
        "ratio",
        "Largest hub score at the node: the highest ratio of a group's city share to its system share.",
        "recompute",
    ),
    "city_share": _Doc(
        "float32",
        "share",
        "The group's share of this node's movements in the month.",
        "recompute",
    ),
    "hub_score": _Doc(
        "float32",
        "ratio",
        "The group's city share divided by its share of all movements in the same month.",
        "recompute",
    ),
    "is_hub": _Doc(
        "int8",
        "flag",
        "The node is a hub for this group: share at least 0.20, ratio at least 2, above both volume floors.",
        "recompute",
    ),
    "n_rows_all": _Doc(
        "int32",
        "rows",
        "Every staged row of the route-month, any DI, line type or status: the universe is a filter, not a fact about the world.",
        "sum",
    ),
    "n_extra": _Doc(
        "int32",
        "flights",
        "Extra flights, DI 1 and 2, outside the replication universe.",
        "sum",
    ),
    "n_return": _Doc("int32", "flights", "Return flights, DI 3.", "sum"),
    "n_intl_leg": _Doc(
        "int32",
        "flights",
        "Domestic legs of international lines, line type I.",
        "sum",
    ),
    "n_cargo": _Doc(
        "int32",
        "flights",
        "Cargo flights, line types C and G.",
        "sum",
    ),
    "n_postal": _Doc(
        "int32",
        "flights",
        "Postal network flights, line type L.",
        "sum",
    ),
    "n_off_universe": _Doc(
        "int32",
        "rows",
        "Rows of the route-month outside the replication universe.",
        "sum",
    ),
    "sh_extra": _Doc(
        "float32",
        "share",
        "n_extra divided by n_rows_all.",
        "recompute",
    ),
}
