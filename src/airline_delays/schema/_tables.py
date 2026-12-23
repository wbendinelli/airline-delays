"""The shape of each analysis table: its columns in order, its primary key, its stored widths.

`_measures` and `_panel` define a column by name, whatever table it appears in. This module says
which columns each table has, in which order, and where a table stores a column in a type other
than the one its definition gives. `writer.write_table` refuses a table that departs from it, and
`tests/test_table_contract.py` holds the committed tables to it.

The widths follow from how the tables are built. The projections pass through a join that leaves
gaps, so pandas carries the counts as floats, and the storage step keeps every float in 32 bits.
All the counts are below 2**24, up to which a 32-bit float holds every integer exactly.
"""

from __future__ import annotations

from ._column import Layer


def _names(text: str) -> tuple[str, ...]:
    """Column names from a block of text: one tuple literal per name would run to 400 lines."""
    return tuple(text.split())


#: The primary key of each layer, which is also its row order. The two flight-level layers have
#: none: the source numbers no record, and two that differ only in a field staging does not keep
#: are equal here (ADR-0034).
PRIMARY_KEYS: dict[Layer, tuple[str, ...]] = {
    "staged": (),
    "fact": ("ym", "route", "group"),
    "city": ("ym", "node"),
    "airline_city": ("ym", "node", "group"),
    "panel": ("route", "ym"),
    "article_panel": ("od", "ym"),
    "ml": (),
}

CITY_NAMES: tuple[str, ...] = _names(
    """
    ym year month node dep_flights dep_realized dep_cancelled dep_delay_obs dep_missing_actual
    dep_delayed_gt0 dep_delayed_gt15 dep_delayed_gt30 dep_delayed_gt60 dep_early dep_outliers
    sum_dep_delay_min sum_dep_delay_pos_min sum_dep_delay_p15_min night_flights weekend_flights
    cause_none cause_weather cause_airport_restricted cause_rotation cause_technical
    cause_operational cause_authorised cause_other cause_set_prwheather cause_set_princident
    cause_set_pr_connc cancel_technical cancel_weather cancel_authorised arr_flights
    arr_realized arr_cancelled arr_delay_obs arr_missing_actual arr_delayed_gt0 arr_delayed_gt15
    arr_delayed_1530 arr_delayed_gt30 arr_delayed_gt60 arr_early arr_outliers sum_arr_delay_min
    sum_arr_delay_pos_min sum_arr_delay_p15_min movements movements_realized movements_cancelled
    n_groups hhi_flights sh_leader sh_cancel dep_delay_denominator sh_dep_gt0 sh_dep_gt15
    sh_dep_gt30 dep_delay_mean_min arr_delay_denominator sh_arr_gt0 sh_arr_gt15 sh_arr_gt30
    arr_delay_mean_min sh_cause_weather sh_cause_airport_restricted sh_cause_rotation
    sh_cause_technical sh_cause_operational sh_cause_authorised sh_cause_other sh_cause_none
    prwheather princident pr_connc peak_hour_share hhi_hours sh_movements_fsc sh_movements_lcc
    sh_movements_regional sh_movements_other lccfu_present n_hub_groups hub_max_score
    mov_hour_max mov_hour_mean congested_hours congested_movements sh_movements_congested
    """
)

AIRLINE_CITY_NAMES: tuple[str, ...] = _names(
    """
    ym year month node group class dep_flights dep_realized dep_cancelled dep_delay_obs
    dep_missing_actual dep_delayed_gt0 dep_delayed_gt15 dep_delayed_gt30 dep_delayed_gt60
    dep_early dep_outliers sum_dep_delay_min sum_dep_delay_pos_min sum_dep_delay_p15_min
    night_flights weekend_flights cause_none cause_weather cause_airport_restricted
    cause_rotation cause_technical cause_operational cause_authorised cause_other
    cause_set_prwheather cause_set_princident cause_set_pr_connc cancel_technical cancel_weather
    cancel_authorised arr_flights arr_realized arr_cancelled arr_delay_obs arr_missing_actual
    arr_delayed_gt0 arr_delayed_gt15 arr_delayed_1530 arr_delayed_gt30 arr_delayed_gt60
    arr_early arr_outliers sum_arr_delay_min sum_arr_delay_pos_min sum_arr_delay_p15_min
    movements movements_realized movements_cancelled sh_cancel dep_delay_denominator sh_dep_gt0
    sh_dep_gt15 sh_dep_gt30 dep_delay_mean_min arr_delay_denominator sh_arr_gt0 sh_arr_gt15
    sh_arr_gt30 arr_delay_mean_min sh_cause_weather sh_cause_airport_restricted
    sh_cause_rotation sh_cause_technical sh_cause_operational sh_cause_authorised sh_cause_other
    sh_cause_none prwheather princident pr_connc peak_hour_share hhi_hours city_share hub_score
    is_hub
    """
)

PANEL_NAMES: tuple[str, ...] = _names(
    """
    route ym year month origin_node dest_node ndays distance_km flights realized cancelled
    dep_delay_obs dep_missing_actual dep_delayed_gt0 dep_delayed_gt15 dep_delayed_gt30
    dep_delayed_gt60 dep_early dep_outliers sum_dep_delay_min arr_delay_obs arr_missing_actual
    arr_delayed_gt0 arr_delayed_gt15 arr_delayed_gt30 arr_delayed_gt60 arr_early arr_outliers
    sum_arr_delay_min arr_delayed_1530 recovery_obs recovered_gt15 sched_block_obs
    actual_block_obs padding_obs weekend_flights night_flights cause_none cause_weather
    cause_airport_restricted cause_rotation cause_technical cause_operational cause_authorised
    cause_other cause_set_prwheather cause_set_princident cause_set_pr_connc cancel_technical
    cancel_weather cancel_authorised n_groups hhi_flights sh_leader n_entries n_exits
    sh_flights_fsc sh_flights_lcc sh_flights_regional sh_flights_other entry_lcc sh_cancel
    dep_delay_denominator sh_dep_gt0 sh_dep_gt15 sh_dep_gt30 sh_dep_gt60 sh_dep_early
    dep_delay_mean_min dep_delay_mean_pos_min arr_delay_denominator sh_arr_gt0 sh_arr_gt15
    sh_arr_gt30 sh_arr_gt60 sh_arr_early arr_delay_mean_min arr_delay_mean_pos_min sh_arr_1530
    sched_block_mean_min sched_block_sd_min padding_mean_min recovery_mean_min sh_recovered
    sh_night sh_weekend peak_hour_share hhi_hours sh_cause_weather sh_cause_airport_restricted
    sh_cause_rotation sh_cause_technical sh_cause_operational sh_cause_authorised sh_cause_other
    sh_cause_none prwheather princident pr_connc sh_cancel_technical sh_cancel_weather
    sh_cancel_authorised fsc_dep_delay_obs fsc_dep_missing_actual fsc_arr_delay_obs
    fsc_arr_missing_actual lccclass_dep_delay_obs lccclass_dep_missing_actual
    lccclass_arr_delay_obs lccclass_arr_missing_actual fscc_dep_delay_obs
    fscc_dep_missing_actual fscc_arr_delay_obs fscc_arr_missing_actual lccfu_dep_delay_obs
    lccfu_dep_missing_actual lccfu_arr_delay_obs lccfu_arr_missing_actual f fl_real fl_can
    fl_odel fl_ddel dailyfl prcanc dailyfl00 fsc_f fsc_n fsc_prdelarr fsc_prdelarr1530
    fsc_prdelarr30m fsc_prdeldep fsc_oddsarr fsc_oddsdep fsc_minsarr fsc_minsdep fsc_minsp15arr
    fsc_minsp15dep fsc_minsarr_trunc fsc_minsdep_trunc lccclass_n lccclass_prdelarr
    lccclass_minsarr fscc_n fscc_prdelarr fscc_prdeldep fscc_oddsarr fscc_minsarr
    fscc_minsp15arr lccfu_f lccfu_n lccfu_prdelarr lccfu_prdeldep lccfu_oddsarr lccfu_minsarr
    all_prdelarr all_prdeldep all_minsarr all_minsdep pres_glo pres_azu pres_tam lcc n_rows_all
    n_extra n_return n_intl_leg n_cargo n_postal n_off_universe dep_delay_median_min
    dep_delay_p90_min arr_delay_median_min arr_delay_p90_min sh_extra rthhi_flights o_movements
    o_movements_realized o_sh_cancel o_sh_dep_gt0 o_sh_dep_gt15 o_sh_arr_gt0 o_sh_arr_gt15
    o_arr_delay_mean_min o_pr_connc o_prwheather o_n_groups o_hhi_flights o_sh_leader
    o_sh_movements_lcc o_lccfu_present o_mov_hour_max o_congested_hours o_sh_movements_congested
    o_n_hub_groups o_hub_max_score d_movements d_movements_realized d_sh_cancel d_sh_dep_gt0
    d_sh_dep_gt15 d_sh_arr_gt0 d_sh_arr_gt15 d_arr_delay_mean_min d_pr_connc d_prwheather
    d_n_groups d_hhi_flights d_sh_leader d_sh_movements_lcc d_lccfu_present d_mov_hour_max
    d_congested_hours d_sh_movements_congested d_n_hub_groups d_hub_max_score olccfu dlccfu
    maxalccfu maxcthhi_flights gmchhi_flights maxcongested maxprdel_proxy rthhi maxcthhi gmchhi
    prcongested empty_actual_means_on_time
    """
)

_PROJECTED_SUMS: tuple[str, ...] = _names(
    """
    dep_flights dep_realized dep_cancelled dep_delay_obs dep_missing_actual dep_delayed_gt0
    dep_delayed_gt15 dep_delayed_gt30 dep_delayed_gt60 dep_early dep_outliers sum_dep_delay_min
    sum_dep_delay_pos_min sum_dep_delay_p15_min night_flights weekend_flights cause_none
    cause_weather cause_airport_restricted cause_rotation cause_technical cause_operational
    cause_authorised cause_other cause_set_prwheather cause_set_princident cause_set_pr_connc
    cancel_technical cancel_weather cancel_authorised arr_flights arr_realized arr_cancelled
    arr_delay_obs arr_missing_actual arr_delayed_gt0 arr_delayed_gt15 arr_delayed_1530
    arr_delayed_gt30 arr_delayed_gt60 arr_early arr_outliers sum_arr_delay_min
    sum_arr_delay_pos_min sum_arr_delay_p15_min movements movements_realized movements_cancelled
    """
)

#: Layer -> stored type -> the columns that layer stores in it, against their definition.
_STORED: dict[Layer, dict[str, tuple[str, ...]]] = {
    "city": {
        "float32": _PROJECTED_SUMS,
        "int64": _names(
            """
    n_groups
    """
        ),
        "int8": _names(
            """
    n_hub_groups
    """
        ),
        "int32": _names(
            """
    mov_hour_max
    """
        ),
    },
    "airline_city": {
        "float32": _PROJECTED_SUMS,
    },
    "panel": {
        "float32": _names(
            """
    sum_dep_delay_min sum_arr_delay_min fsc_dep_delay_obs fsc_dep_missing_actual
    fsc_arr_delay_obs fsc_arr_missing_actual lccclass_dep_delay_obs lccclass_dep_missing_actual
    lccclass_arr_delay_obs lccclass_arr_missing_actual fscc_dep_delay_obs
    fscc_dep_missing_actual fscc_arr_delay_obs fscc_arr_missing_actual lccfu_dep_delay_obs
    lccfu_dep_missing_actual lccfu_arr_delay_obs lccfu_arr_missing_actual fsc_f fsc_n lccclass_n
    fscc_n lccfu_f lccfu_n
    """
        ),
        "int64": _names(
            """
    n_groups n_rows_all n_extra n_return n_intl_leg n_cargo n_postal n_off_universe o_n_groups
    d_n_groups
    """
        ),
        "int8": _names(
            """
    n_entries n_exits o_n_hub_groups d_n_hub_groups
    """
        ),
        "int32": _names(
            """
    o_mov_hour_max d_mov_hour_max
    """
        ),
    },
}

STORED_DTYPES: dict[Layer, dict[str, str]] = {
    layer: {name: dtype for dtype, names in widths.items() for name in names}
    for layer, widths in _STORED.items()
}
