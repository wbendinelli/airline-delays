# Data dictionary

Generated from `src/airline_delays/schema/columns.py` by `airline-delays dictionary`. Do not edit by
hand: the registry is the source of truth, and this file is a rendering of it.
`aggregation` says what happens
to the column when rows are rolled up to a coarser grain (`sum` adds, `recompute`
must be rebuilt from the flights, `none` is a key or label).

## Staged flights (`data/staged/year=YYYY/part-0.parquet`)

32 columns.

| column | type | unit | aggregation | definition (en) |
|---|---|---|---|---|
| `flight_date` | date32 | date | none | Calendar date of the scheduled departure; falls back to the actual departure date when the schedule is missing. |
| `year` | int16 | year | none | Calendar year of flight_date. |
| `month` | int8 | month | none | Calendar month of flight_date, 1-12. |
| `ym` | int32 | YYYYMM | none | Year-month key as YYYYMM, computed in 32-bit arithmetic. |
| `airline` | string | ICAO designator | none | Three-letter ICAO designator of the operating airline. |
| `flight_number` | int32 | count | none | Flight number as an integer; leading zeros of the 2010-2013 layout are dropped. |
| `line_type` | string | code | none | IAC 1504 line type: I international, N national, R regional, E special, L, H, C, G. |
| `di` | int8 | code | none | IAC 1504 authorisation code (DI), 0-9; the letters A and B are mapped to 10 and 11. |
| `origin_icao` | string | ICAO code | none | ICAO code of the origin aerodrome, as published. |
| `dest_icao` | string | ICAO code | none | ICAO code of the destination aerodrome, as published. |
| `origin_node` | string | node code | none | Origin node (ADR-0001): MRSP for SBSP/SBGR/SBKP, MRRJ for SBGL/SBRJ, MRBH for SBBH/SBCF; every other airport keeps its ICAO code. |
| `dest_node` | string | node code | none | Destination node, under the same rule as origin_node. |
| `route` | string | node pair | none | Directional route key, origin_node-dest_node. |
| `status` | string | category | none | Normalised flight status: realized, cancelled or other. |
| `cause_code` | string | code | none | Two-letter IAC 1504 justification code; null when absent or N/A. For 2010-2013 the raw file carries the free text, which is mapped back to the code. |
| `sched_dep` | timestamp[s] | local time (Brasília) | none | Scheduled departure timestamp as published, in Brasília local time. |
| `actual_dep` | timestamp[s] | local time (Brasília) | none | Actual departure timestamp; null when the flight did not depart. |
| `sched_arr` | timestamp[s] | local time (Brasília) | none | Scheduled arrival timestamp as published. |
| `actual_arr` | timestamp[s] | local time (Brasília) | none | Actual arrival timestamp; null when the flight did not arrive. |
| `dep_delay_min` | float32 | minute | mean | Signed departure delay, actual_dep minus sched_dep; negative when early, null when either timestamp is missing (ADR-0008). |
| `arr_delay_min` | float32 | minute | mean | Signed arrival delay, actual_arr minus sched_arr; early arrivals stay negative (ADR-0008). |
| `sched_block_min` | int16 | minute | mean | Scheduled block time, sched_arr minus sched_dep. |
| `actual_block_min` | int16 | minute | mean | Actual block time, actual_arr minus actual_dep; null for flights that did not both depart and arrive. |
| `dep_hour` | int8 | hour | none | Hour of the scheduled departure, 0-23. |
| `arr_hour` | int8 | hour | none | Hour of the scheduled arrival, 0-23. |
| `dow` | int8 | weekday | none | Day of week of flight_date, 0 Monday to 6 Sunday. |
| `group` | string | group code | none | Airline economic group at the flight date, from data/external/groups.csv (ADR-0003); null when the table is absent at staging time. |
| `class` | string | class | none | Business-model class of the group at the flight date: FSC, LCC or regional (ADR-0003). |
| `universe_repl` | bool | flag | sum | Replication universe (ADR-0002): line_type in N, R, E and di equal to 0; realised and cancelled flights both included. |
| `universe_ml` | bool | flag | sum | Prediction universe (ADR-0002): universe_repl restricted to realised flights. |
| `is_realized` | bool | flag | sum | True when the published status is REALIZADO. |
| `actual_time_suspect` | bool | flag | sum | ADR-0015: the departure or arrival delay is a whole calendar day or more in absolute value (\|delay\| >= 1440 minutes), which in the raw files is a month typo rather than an operation. False when no actual time exists, because an absence is not a suspect timestamp. |

## Fact table, group x route x month (`data/analysis/fact_group_route_month.parquet`)

87 columns.

| column | type | unit | aggregation | definition (en) |
|---|---|---|---|---|
| `ym` | int32 | YYYYMM | none | Year-month key. |
| `year` | int16 | year | none | Calendar year. |
| `month` | int8 | month | none | Calendar month, 1-12. |
| `route` | string | node pair | none | Directional route, origin_node-dest_node (ADR-0001). |
| `origin_node` | string | node code | none | Origin node (ADR-0001). |
| `dest_node` | string | node code | none | Destination node (ADR-0001). |
| `group` | string | group code | none | Airline economic group at this month (ADR-0003); an unlabelled airline keeps its own ICAO code. |
| `class` | string | class | none | Business-model class: FSC, LCC, regional or other (ADR-0011). |
| `flights` | int32 | flights | sum | Flights of the replication universe scheduled in the cell: realised plus cancelled (ADR-0002). This is the article's `f`. |
| `realized` | int32 | flights | sum | Flights of the cell that operated. |
| `cancelled` | int32 | flights | sum | Flights of the cell published as cancelled. |
| `n_flight_numbers` | int32 | count | recompute | Distinct flight numbers in the cell; not additive, because two groups can reuse a number. |
| `dep_delay_obs` | int32 | flights | sum | Realised flights with an observed signed departure delay, both timestamps present. |
| `dep_missing_actual` | int32 | flights | sum | Realised flights with a scheduled departure but no actual one: the rows the 2019 vintage read as on time (ADR-0012). |
| `dep_delayed_gt0` | int32 | flights | sum | Realised flights whose departure was more than 0 minutes late. |
| `dep_delayed_gt15` | int32 | flights | sum | Realised flights whose departure was more than 15 minutes late. |
| `dep_delayed_gt30` | int32 | flights | sum | Realised flights whose departure was more than 30 minutes late. |
| `dep_delayed_gt60` | int32 | flights | sum | Realised flights whose departure was more than 60 minutes late. |
| `dep_early` | int32 | flights | sum | Realised flights that departed early, signed delay below zero (ADR-0008). |
| `dep_outliers` | int32 | flights | sum | Realised flights whose departure delay reaches the outlier threshold of 313.25 minutes (ADR-0008); excluded from every sum of minutes. |
| `sum_dep_delay_min` | float64 | minute | sum | Sum of the signed departure delays, outliers removed, early flights negative (ADR-0008). |
| `sum_dep_delay_pos_min` | float64 | minute | sum | Sum of the departure delays truncated at zero, outliers removed. |
| `sum_dep_delay_p15_min` | float64 | minute | sum | Sum of the departure delays counting only what exceeds 15 minutes, zero otherwise. |
| `arr_delay_obs` | int32 | flights | sum | Realised flights with an observed signed arrival delay, both timestamps present. |
| `arr_missing_actual` | int32 | flights | sum | Realised flights with a scheduled arrival but no actual one: the rows the 2019 vintage read as on time (ADR-0012). |
| `arr_delayed_gt0` | int32 | flights | sum | Realised flights whose arrival was more than 0 minutes late. |
| `arr_delayed_gt15` | int32 | flights | sum | Realised flights whose arrival was more than 15 minutes late. |
| `arr_delayed_gt30` | int32 | flights | sum | Realised flights whose arrival was more than 30 minutes late. |
| `arr_delayed_gt60` | int32 | flights | sum | Realised flights whose arrival was more than 60 minutes late. |
| `arr_early` | int32 | flights | sum | Realised flights that arrived early, signed delay below zero (ADR-0008). |
| `arr_outliers` | int32 | flights | sum | Realised flights whose arrival delay reaches the outlier threshold of 313.25 minutes (ADR-0008); excluded from every sum of minutes. |
| `sum_arr_delay_min` | float64 | minute | sum | Sum of the signed arrival delays, outliers removed, early flights negative (ADR-0008). |
| `sum_arr_delay_pos_min` | float64 | minute | sum | Sum of the arrival delays truncated at zero, outliers removed. |
| `sum_arr_delay_p15_min` | float64 | minute | sum | Sum of the arrival delays counting only what exceeds 15 minutes, zero otherwise. |
| `arr_delayed_1530` | int32 | flights | sum | Realised flights whose arrival was between 15 and 30 minutes late. |
| `recovery_obs` | int32 | flights | sum | Realised flights with both delays observed, the base of the recovery measures. |
| `sum_recovery_min` | float64 | minute | sum | Sum of arrival delay minus departure delay; negative means time was made up in the air. |
| `recovered_gt15` | int32 | flights | sum | Flights that left more than 15 minutes late and still arrived within 15. |
| `sched_block_obs` | int32 | flights | sum | Flights with a scheduled block time. |
| `sum_sched_block_min` | float64 | minute | sum | Sum of the scheduled block times. |
| `sum_sched_block_sq` | float64 | minute^2 | sum | Sum of the squared scheduled block times, so the standard deviation is exact at any grain. |
| `actual_block_obs` | int32 | flights | sum | Flights with an actual block time. |
| `sum_actual_block_min` | float64 | minute | sum | Sum of the actual block times. |
| `padding_obs` | int32 | flights | sum | Realised flights with both block times, the base of the padding measure. |
| `sum_padding_min` | float64 | minute | sum | Sum of scheduled minus actual block time: positive means the schedule held slack. |
| `weekend_flights` | int32 | flights | sum | Flights of the cell on a Saturday or Sunday. |
| `night_flights` | int32 | flights | sum | Flights scheduled to depart between 22:00 and 05:59. |
| `cause_none` | int32 | flights | sum | Flights with no justification code: no occurrence was reported. |
| `cause_weather` | int32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'weather'. |
| `cause_airport_restricted` | int32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'airport_restricted'. |
| `cause_rotation` | int32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'rotation'. |
| `cause_technical` | int32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'technical'. |
| `cause_operational` | int32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'operational'. |
| `cause_authorised` | int32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'authorised'. |
| `cause_other` | int32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'other'. |
| `cause_set_prwheather` | int32 | flights | sum | Flights whose justification code is in the article's 'prwheather' set (AI, AJ, AM, AR, RI, RM, WA, WO, WR, WT, XI, XJ, XM, XO, XS, XT). |
| `cause_set_princident` | int32 | flights | sum | Flights whose justification code is in the article's 'princident' set (DF, DG, HB, MA, TD). |
| `cause_set_pr_connc` | int32 | flights | sum | Flights whose justification code is in the article's 'pr_connc' set (RA). |
| `cancel_technical` | int32 | flights | sum | Cancelled flights with code XN. |
| `cancel_weather` | int32 | flights | sum | Cancelled flights with code XO, XT, XS, XI, XJ, XM. |
| `cancel_authorised` | int32 | flights | sum | Cancelled flights with code XA, XB. |
| `sched_dep_h00` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 00 local time. |
| `sched_dep_h01` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 01 local time. |
| `sched_dep_h02` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 02 local time. |
| `sched_dep_h03` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 03 local time. |
| `sched_dep_h04` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 04 local time. |
| `sched_dep_h05` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 05 local time. |
| `sched_dep_h06` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 06 local time. |
| `sched_dep_h07` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 07 local time. |
| `sched_dep_h08` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 08 local time. |
| `sched_dep_h09` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 09 local time. |
| `sched_dep_h10` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 10 local time. |
| `sched_dep_h11` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 11 local time. |
| `sched_dep_h12` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 12 local time. |
| `sched_dep_h13` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 13 local time. |
| `sched_dep_h14` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 14 local time. |
| `sched_dep_h15` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 15 local time. |
| `sched_dep_h16` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 16 local time. |
| `sched_dep_h17` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 17 local time. |
| `sched_dep_h18` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 18 local time. |
| `sched_dep_h19` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 19 local time. |
| `sched_dep_h20` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 20 local time. |
| `sched_dep_h21` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 21 local time. |
| `sched_dep_h22` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 22 local time. |
| `sched_dep_h23` | int32 | flights | sum | Flights of the cell whose scheduled departure falls in hour 23 local time. |
| `is_entry` | int8 | flag | sum | The group operated this route this month and not in the previous calendar month. |
| `is_exit` | int8 | flag | sum | The group operated this route this month and not in the next calendar month. |

## City-month (`data/analysis/city_month.parquet`)

91 columns.

| column | type | unit | aggregation | definition (en) |
|---|---|---|---|---|
| `ym` | int32 | YYYYMM | none | Year-month key. |
| `year` | int16 | year | none | Calendar year. |
| `month` | int8 | month | none | Calendar month, 1-12. |
| `node` | string | node code | none | City node the row describes (ADR-0001). |
| `dep_flights` | float32 | flights | sum | Flights of the universe scheduled to depart at this node. |
| `dep_realized` | float32 | flights | sum | Realised flights scheduled to depart at this node. |
| `dep_cancelled` | float32 | flights | sum | Cancelled flights scheduled to depart at this node. |
| `dep_delay_obs` | float32 | flights | sum | Realised flights with an observed signed departure delay, both timestamps present. |
| `dep_missing_actual` | float32 | flights | sum | Realised flights with a scheduled departure but no actual one: the rows the 2019 vintage read as on time (ADR-0012). |
| `dep_delayed_gt0` | float32 | flights | sum | Realised flights whose departure was more than 0 minutes late. |
| `dep_delayed_gt15` | float32 | flights | sum | Realised flights whose departure was more than 15 minutes late. |
| `dep_delayed_gt30` | float32 | flights | sum | Realised flights whose departure was more than 30 minutes late. |
| `dep_delayed_gt60` | float32 | flights | sum | Realised flights whose departure was more than 60 minutes late. |
| `dep_early` | float32 | flights | sum | Realised flights that departed early, signed delay below zero (ADR-0008). |
| `dep_outliers` | float32 | flights | sum | Realised flights whose departure delay reaches the outlier threshold of 313.25 minutes (ADR-0008); excluded from every sum of minutes. |
| `sum_dep_delay_min` | float32 | minute | sum | Sum of the signed departure delays, outliers removed, early flights negative (ADR-0008). |
| `sum_dep_delay_pos_min` | float32 | minute | sum | Sum of the departure delays truncated at zero, outliers removed. |
| `sum_dep_delay_p15_min` | float32 | minute | sum | Sum of the departure delays counting only what exceeds 15 minutes, zero otherwise. |
| `night_flights` | float32 | flights | sum | Flights scheduled to depart between 22:00 and 05:59. |
| `weekend_flights` | float32 | flights | sum | Flights of the cell on a Saturday or Sunday. |
| `cause_none` | float32 | flights | sum | Flights with no justification code: no occurrence was reported. |
| `cause_weather` | float32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'weather'. |
| `cause_airport_restricted` | float32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'airport_restricted'. |
| `cause_rotation` | float32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'rotation'. |
| `cause_technical` | float32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'technical'. |
| `cause_operational` | float32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'operational'. |
| `cause_authorised` | float32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'authorised'. |
| `cause_other` | float32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'other'. |
| `cause_set_prwheather` | float32 | flights | sum | Flights whose justification code is in the article's 'prwheather' set (AI, AJ, AM, AR, RI, RM, WA, WO, WR, WT, XI, XJ, XM, XO, XS, XT). |
| `cause_set_princident` | float32 | flights | sum | Flights whose justification code is in the article's 'princident' set (DF, DG, HB, MA, TD). |
| `cause_set_pr_connc` | float32 | flights | sum | Flights whose justification code is in the article's 'pr_connc' set (RA). |
| `cancel_technical` | float32 | flights | sum | Cancelled flights with code XN. |
| `cancel_weather` | float32 | flights | sum | Cancelled flights with code XO, XT, XS, XI, XJ, XM. |
| `cancel_authorised` | float32 | flights | sum | Cancelled flights with code XA, XB. |
| `arr_flights` | float32 | flights | sum | Flights of the universe scheduled to arrive at this node. |
| `arr_realized` | float32 | flights | sum | Realised flights scheduled to arrive at this node. |
| `arr_cancelled` | float32 | flights | sum | Cancelled flights scheduled to arrive at this node. |
| `arr_delay_obs` | float32 | flights | sum | Realised flights with an observed signed arrival delay, both timestamps present. |
| `arr_missing_actual` | float32 | flights | sum | Realised flights with a scheduled arrival but no actual one: the rows the 2019 vintage read as on time (ADR-0012). |
| `arr_delayed_gt0` | float32 | flights | sum | Realised flights whose arrival was more than 0 minutes late. |
| `arr_delayed_gt15` | float32 | flights | sum | Realised flights whose arrival was more than 15 minutes late. |
| `arr_delayed_1530` | float32 | flights | sum | Realised flights whose arrival was between 15 and 30 minutes late. |
| `arr_delayed_gt30` | float32 | flights | sum | Realised flights whose arrival was more than 30 minutes late. |
| `arr_delayed_gt60` | float32 | flights | sum | Realised flights whose arrival was more than 60 minutes late. |
| `arr_early` | float32 | flights | sum | Realised flights that arrived early, signed delay below zero (ADR-0008). |
| `arr_outliers` | float32 | flights | sum | Realised flights whose arrival delay reaches the outlier threshold of 313.25 minutes (ADR-0008); excluded from every sum of minutes. |
| `sum_arr_delay_min` | float32 | minute | sum | Sum of the signed arrival delays, outliers removed, early flights negative (ADR-0008). |
| `sum_arr_delay_pos_min` | float32 | minute | sum | Sum of the arrival delays truncated at zero, outliers removed. |
| `sum_arr_delay_p15_min` | float32 | minute | sum | Sum of the arrival delays counting only what exceeds 15 minutes, zero otherwise. |
| `movements` | float32 | movements | sum | Scheduled movements at the node: departures plus arrivals of the universe. |
| `movements_realized` | float32 | movements | sum | Movements that operated. |
| `movements_cancelled` | float32 | movements | sum | Movements cancelled. |
| `n_groups` | int64 | count | recompute | Airline groups with at least one flight in the cell. |
| `hhi_flights` | float32 | index 0-1 | recompute | Herfindahl index over the groups' shares of flights; not the article's passenger-based `rthhi` (ADR-0004). |
| `sh_leader` | float32 | share | recompute | Flight share of the largest group in the cell. |
| `sh_cancel` | float32 | share | recompute | Cancelled flights divided by the flights of the cell. |
| `dep_delay_denominator` | float32 | flights | recompute | Flights the departure-delay proportions of this row were divided by, under the convention in force (ADR-0012). |
| `sh_dep_gt0` | float32 | share | recompute | dep_delayed_gt0 divided by the departure-delay denominator. |
| `sh_dep_gt15` | float32 | share | recompute | dep_delayed_gt15 divided by the departure-delay denominator. |
| `sh_dep_gt30` | float32 | share | recompute | dep_delayed_gt30 divided by the departure-delay denominator. |
| `dep_delay_mean_min` | float32 | minute | recompute | Mean signed departure delay over the denominator, outliers removed; early flights count negative (ADR-0008). |
| `arr_delay_denominator` | float32 | flights | recompute | Flights the arrival-delay proportions of this row were divided by, under the convention in force (ADR-0012). |
| `sh_arr_gt0` | float32 | share | recompute | arr_delayed_gt0 divided by the arrival-delay denominator. |
| `sh_arr_gt15` | float32 | share | recompute | arr_delayed_gt15 divided by the arrival-delay denominator. |
| `sh_arr_gt30` | float32 | share | recompute | arr_delayed_gt30 divided by the arrival-delay denominator. |
| `arr_delay_mean_min` | float32 | minute | recompute | Mean signed arrival delay over the denominator, outliers removed; early flights count negative (ADR-0008). |
| `sh_cause_weather` | float32 | share | recompute | cause_weather divided by the flights of the cell. |
| `sh_cause_airport_restricted` | float32 | share | recompute | cause_airport_restricted divided by the flights of the cell. |
| `sh_cause_rotation` | float32 | share | recompute | cause_rotation divided by the flights of the cell. |
| `sh_cause_technical` | float32 | share | recompute | cause_technical divided by the flights of the cell. |
| `sh_cause_operational` | float32 | share | recompute | cause_operational divided by the flights of the cell. |
| `sh_cause_authorised` | float32 | share | recompute | cause_authorised divided by the flights of the cell. |
| `sh_cause_other` | float32 | share | recompute | cause_other divided by the flights of the cell. |
| `sh_cause_none` | float32 | share | recompute | cause_none divided by the flights of the cell. |
| `prwheather` | float32 | share | recompute | Article `prwheather` (the misspelling is the article's): flights coded AI, AJ, AM, AR, RI, RM, WA, WO, WR, WT, XI, XJ, XM, XO, XS, XT divided by f. Not only weather: its dominant code is AR, restricted airport (ADR-0005). Reproduces at 98.5%. |
| `princident` | float32 | share | recompute | Article `princident`: flights coded DF, DG, HB, MA, TD divided by f. Reproduces at 99.1%. |
| `pr_connc` | float32 | share | recompute | Article `pr_connc`: flights coded RA divided by f. RA is aircraft rotation, not passengers held for a connection as the article's label says. Reproduces at 99.2%. |
| `peak_hour_share` | float32 | share | recompute | Share of the cell's flights in its busiest scheduled departure hour. |
| `hhi_hours` | float32 | index 0-1 | recompute | Herfindahl index of the scheduled departure hours: how concentrated the timetable is in the day. |
| `sh_movements_fsc` | float32 | share | recompute | Share of the node's movements flown by carriers of class FSC (ADR-0011). |
| `sh_movements_lcc` | float32 | share | recompute | Share of the node's movements flown by carriers of class LCC (ADR-0011). |
| `sh_movements_regional` | float32 | share | recompute | Share of the node's movements flown by carriers of class REGIONAL (ADR-0011). |
| `sh_movements_other` | float32 | share | recompute | Share of the node's movements flown by carriers of class OTHER (ADR-0011). |
| `lccfu_present` | int8 | flag | recompute | Gol or Azul operated at least one route touching this node this month. |
| `n_hub_groups` | int8 | count | recompute | Groups for which this node is a hub this month (share, ratio and volume floors of airline_delays.definitions.hubs). |
| `hub_max_score` | float32 | ratio | recompute | Largest hub score at the node: the highest ratio of a group's city share to its system share. |
| `mov_hour_max` | int32 | movements | recompute | Busiest single day-hour of the month at this node. |
| `mov_hour_mean` | float32 | movements | recompute | Mean movements over the day-hours that had any movement. |
| `congested_hours` | int32 | count | recompute | Day-hours of the month at or above the node's own p90 for the year (ADR-0007). |
| `congested_movements` | int32 | movements | recompute | Movements inside those congested day-hours. |
| `sh_movements_congested` | float32 | share | recompute | Share of the node's monthly movements in congested day-hours; the ADR-0007 proxy for the article's `prcongested`. |

## Airline x city x month (`data/analysis/airline_city_month.parquet`)

81 columns.

| column | type | unit | aggregation | definition (en) |
|---|---|---|---|---|
| `ym` | int32 | YYYYMM | none | Year-month key. |
| `year` | int16 | year | none | Calendar year. |
| `month` | int8 | month | none | Calendar month, 1-12. |
| `node` | string | node code | none | City node the row describes (ADR-0001). |
| `group` | string | group code | none | Airline economic group at this month (ADR-0003); an unlabelled airline keeps its own ICAO code. |
| `class` | string | class | none | Business-model class: FSC, LCC, regional or other (ADR-0011). |
| `dep_flights` | float32 | flights | sum | Flights of the universe scheduled to depart at this node. |
| `dep_realized` | float32 | flights | sum | Realised flights scheduled to depart at this node. |
| `dep_cancelled` | float32 | flights | sum | Cancelled flights scheduled to depart at this node. |
| `dep_delay_obs` | float32 | flights | sum | Realised flights with an observed signed departure delay, both timestamps present. |
| `dep_missing_actual` | float32 | flights | sum | Realised flights with a scheduled departure but no actual one: the rows the 2019 vintage read as on time (ADR-0012). |
| `dep_delayed_gt0` | float32 | flights | sum | Realised flights whose departure was more than 0 minutes late. |
| `dep_delayed_gt15` | float32 | flights | sum | Realised flights whose departure was more than 15 minutes late. |
| `dep_delayed_gt30` | float32 | flights | sum | Realised flights whose departure was more than 30 minutes late. |
| `dep_delayed_gt60` | float32 | flights | sum | Realised flights whose departure was more than 60 minutes late. |
| `dep_early` | float32 | flights | sum | Realised flights that departed early, signed delay below zero (ADR-0008). |
| `dep_outliers` | float32 | flights | sum | Realised flights whose departure delay reaches the outlier threshold of 313.25 minutes (ADR-0008); excluded from every sum of minutes. |
| `sum_dep_delay_min` | float32 | minute | sum | Sum of the signed departure delays, outliers removed, early flights negative (ADR-0008). |
| `sum_dep_delay_pos_min` | float32 | minute | sum | Sum of the departure delays truncated at zero, outliers removed. |
| `sum_dep_delay_p15_min` | float32 | minute | sum | Sum of the departure delays counting only what exceeds 15 minutes, zero otherwise. |
| `night_flights` | float32 | flights | sum | Flights scheduled to depart between 22:00 and 05:59. |
| `weekend_flights` | float32 | flights | sum | Flights of the cell on a Saturday or Sunday. |
| `cause_none` | float32 | flights | sum | Flights with no justification code: no occurrence was reported. |
| `cause_weather` | float32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'weather'. |
| `cause_airport_restricted` | float32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'airport_restricted'. |
| `cause_rotation` | float32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'rotation'. |
| `cause_technical` | float32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'technical'. |
| `cause_operational` | float32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'operational'. |
| `cause_authorised` | float32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'authorised'. |
| `cause_other` | float32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'other'. |
| `cause_set_prwheather` | float32 | flights | sum | Flights whose justification code is in the article's 'prwheather' set (AI, AJ, AM, AR, RI, RM, WA, WO, WR, WT, XI, XJ, XM, XO, XS, XT). |
| `cause_set_princident` | float32 | flights | sum | Flights whose justification code is in the article's 'princident' set (DF, DG, HB, MA, TD). |
| `cause_set_pr_connc` | float32 | flights | sum | Flights whose justification code is in the article's 'pr_connc' set (RA). |
| `cancel_technical` | float32 | flights | sum | Cancelled flights with code XN. |
| `cancel_weather` | float32 | flights | sum | Cancelled flights with code XO, XT, XS, XI, XJ, XM. |
| `cancel_authorised` | float32 | flights | sum | Cancelled flights with code XA, XB. |
| `arr_flights` | float32 | flights | sum | Flights of the universe scheduled to arrive at this node. |
| `arr_realized` | float32 | flights | sum | Realised flights scheduled to arrive at this node. |
| `arr_cancelled` | float32 | flights | sum | Cancelled flights scheduled to arrive at this node. |
| `arr_delay_obs` | float32 | flights | sum | Realised flights with an observed signed arrival delay, both timestamps present. |
| `arr_missing_actual` | float32 | flights | sum | Realised flights with a scheduled arrival but no actual one: the rows the 2019 vintage read as on time (ADR-0012). |
| `arr_delayed_gt0` | float32 | flights | sum | Realised flights whose arrival was more than 0 minutes late. |
| `arr_delayed_gt15` | float32 | flights | sum | Realised flights whose arrival was more than 15 minutes late. |
| `arr_delayed_1530` | float32 | flights | sum | Realised flights whose arrival was between 15 and 30 minutes late. |
| `arr_delayed_gt30` | float32 | flights | sum | Realised flights whose arrival was more than 30 minutes late. |
| `arr_delayed_gt60` | float32 | flights | sum | Realised flights whose arrival was more than 60 minutes late. |
| `arr_early` | float32 | flights | sum | Realised flights that arrived early, signed delay below zero (ADR-0008). |
| `arr_outliers` | float32 | flights | sum | Realised flights whose arrival delay reaches the outlier threshold of 313.25 minutes (ADR-0008); excluded from every sum of minutes. |
| `sum_arr_delay_min` | float32 | minute | sum | Sum of the signed arrival delays, outliers removed, early flights negative (ADR-0008). |
| `sum_arr_delay_pos_min` | float32 | minute | sum | Sum of the arrival delays truncated at zero, outliers removed. |
| `sum_arr_delay_p15_min` | float32 | minute | sum | Sum of the arrival delays counting only what exceeds 15 minutes, zero otherwise. |
| `movements` | float32 | movements | sum | Scheduled movements at the node: departures plus arrivals of the universe. |
| `movements_realized` | float32 | movements | sum | Movements that operated. |
| `movements_cancelled` | float32 | movements | sum | Movements cancelled. |
| `sh_cancel` | float32 | share | recompute | Cancelled flights divided by the flights of the cell. |
| `dep_delay_denominator` | float32 | flights | recompute | Flights the departure-delay proportions of this row were divided by, under the convention in force (ADR-0012). |
| `sh_dep_gt0` | float32 | share | recompute | dep_delayed_gt0 divided by the departure-delay denominator. |
| `sh_dep_gt15` | float32 | share | recompute | dep_delayed_gt15 divided by the departure-delay denominator. |
| `sh_dep_gt30` | float32 | share | recompute | dep_delayed_gt30 divided by the departure-delay denominator. |
| `dep_delay_mean_min` | float32 | minute | recompute | Mean signed departure delay over the denominator, outliers removed; early flights count negative (ADR-0008). |
| `arr_delay_denominator` | float32 | flights | recompute | Flights the arrival-delay proportions of this row were divided by, under the convention in force (ADR-0012). |
| `sh_arr_gt0` | float32 | share | recompute | arr_delayed_gt0 divided by the arrival-delay denominator. |
| `sh_arr_gt15` | float32 | share | recompute | arr_delayed_gt15 divided by the arrival-delay denominator. |
| `sh_arr_gt30` | float32 | share | recompute | arr_delayed_gt30 divided by the arrival-delay denominator. |
| `arr_delay_mean_min` | float32 | minute | recompute | Mean signed arrival delay over the denominator, outliers removed; early flights count negative (ADR-0008). |
| `sh_cause_weather` | float32 | share | recompute | cause_weather divided by the flights of the cell. |
| `sh_cause_airport_restricted` | float32 | share | recompute | cause_airport_restricted divided by the flights of the cell. |
| `sh_cause_rotation` | float32 | share | recompute | cause_rotation divided by the flights of the cell. |
| `sh_cause_technical` | float32 | share | recompute | cause_technical divided by the flights of the cell. |
| `sh_cause_operational` | float32 | share | recompute | cause_operational divided by the flights of the cell. |
| `sh_cause_authorised` | float32 | share | recompute | cause_authorised divided by the flights of the cell. |
| `sh_cause_other` | float32 | share | recompute | cause_other divided by the flights of the cell. |
| `sh_cause_none` | float32 | share | recompute | cause_none divided by the flights of the cell. |
| `prwheather` | float32 | share | recompute | Article `prwheather` (the misspelling is the article's): flights coded AI, AJ, AM, AR, RI, RM, WA, WO, WR, WT, XI, XJ, XM, XO, XS, XT divided by f. Not only weather: its dominant code is AR, restricted airport (ADR-0005). Reproduces at 98.5%. |
| `princident` | float32 | share | recompute | Article `princident`: flights coded DF, DG, HB, MA, TD divided by f. Reproduces at 99.1%. |
| `pr_connc` | float32 | share | recompute | Article `pr_connc`: flights coded RA divided by f. RA is aircraft rotation, not passengers held for a connection as the article's label says. Reproduces at 99.2%. |
| `peak_hour_share` | float32 | share | recompute | Share of the cell's flights in its busiest scheduled departure hour. |
| `hhi_hours` | float32 | index 0-1 | recompute | Herfindahl index of the scheduled departure hours: how concentrated the timetable is in the day. |
| `city_share` | float32 | share | recompute | The group's share of this node's movements in the month. |
| `hub_score` | float32 | ratio | recompute | The group's city share divided by its share of all movements in the same month. |
| `is_hub` | int8 | flag | recompute | The node is a hub for this group: share at least 0.20, ratio at least 2, above both volume floors. |

## Reconstruction panel, route x month (`data/analysis/panel_route_month.parquet`)

228 columns.

| column | type | unit | aggregation | definition (en) |
|---|---|---|---|---|
| `route` | string | node pair | none | Directional route, origin_node-dest_node (ADR-0001). |
| `ym` | int32 | YYYYMM | none | Year-month key. |
| `year` | int16 | year | none | Calendar year. |
| `month` | int8 | month | none | Calendar month, 1-12. |
| `origin_node` | string | node code | none | Origin node (ADR-0001). |
| `dest_node` | string | node code | none | Destination node (ADR-0001). |
| `ndays` | int16 | days | none | Days in the calendar month. |
| `distance_km` | float32 | kilometre | none | Great-circle distance between the two nodes, from data/external/distances_km.csv. |
| `flights` | int32 | flights | sum | Flights of the replication universe scheduled in the cell: realised plus cancelled (ADR-0002). This is the article's `f`. |
| `realized` | int32 | flights | sum | Flights of the cell that operated. |
| `cancelled` | int32 | flights | sum | Flights of the cell published as cancelled. |
| `dep_delay_obs` | int32 | flights | sum | Realised flights with an observed signed departure delay, both timestamps present. |
| `dep_missing_actual` | int32 | flights | sum | Realised flights with a scheduled departure but no actual one: the rows the 2019 vintage read as on time (ADR-0012). |
| `dep_delayed_gt0` | int32 | flights | sum | Realised flights whose departure was more than 0 minutes late. |
| `dep_delayed_gt15` | int32 | flights | sum | Realised flights whose departure was more than 15 minutes late. |
| `dep_delayed_gt30` | int32 | flights | sum | Realised flights whose departure was more than 30 minutes late. |
| `dep_delayed_gt60` | int32 | flights | sum | Realised flights whose departure was more than 60 minutes late. |
| `dep_early` | int32 | flights | sum | Realised flights that departed early, signed delay below zero (ADR-0008). |
| `dep_outliers` | int32 | flights | sum | Realised flights whose departure delay reaches the outlier threshold of 313.25 minutes (ADR-0008); excluded from every sum of minutes. |
| `sum_dep_delay_min` | float32 | minute | sum | Sum of the signed departure delays, outliers removed, early flights negative (ADR-0008). |
| `arr_delay_obs` | int32 | flights | sum | Realised flights with an observed signed arrival delay, both timestamps present. |
| `arr_missing_actual` | int32 | flights | sum | Realised flights with a scheduled arrival but no actual one: the rows the 2019 vintage read as on time (ADR-0012). |
| `arr_delayed_gt0` | int32 | flights | sum | Realised flights whose arrival was more than 0 minutes late. |
| `arr_delayed_gt15` | int32 | flights | sum | Realised flights whose arrival was more than 15 minutes late. |
| `arr_delayed_gt30` | int32 | flights | sum | Realised flights whose arrival was more than 30 minutes late. |
| `arr_delayed_gt60` | int32 | flights | sum | Realised flights whose arrival was more than 60 minutes late. |
| `arr_early` | int32 | flights | sum | Realised flights that arrived early, signed delay below zero (ADR-0008). |
| `arr_outliers` | int32 | flights | sum | Realised flights whose arrival delay reaches the outlier threshold of 313.25 minutes (ADR-0008); excluded from every sum of minutes. |
| `sum_arr_delay_min` | float32 | minute | sum | Sum of the signed arrival delays, outliers removed, early flights negative (ADR-0008). |
| `arr_delayed_1530` | int32 | flights | sum | Realised flights whose arrival was between 15 and 30 minutes late. |
| `recovery_obs` | int32 | flights | sum | Realised flights with both delays observed, the base of the recovery measures. |
| `recovered_gt15` | int32 | flights | sum | Flights that left more than 15 minutes late and still arrived within 15. |
| `sched_block_obs` | int32 | flights | sum | Flights with a scheduled block time. |
| `actual_block_obs` | int32 | flights | sum | Flights with an actual block time. |
| `padding_obs` | int32 | flights | sum | Realised flights with both block times, the base of the padding measure. |
| `weekend_flights` | int32 | flights | sum | Flights of the cell on a Saturday or Sunday. |
| `night_flights` | int32 | flights | sum | Flights scheduled to depart between 22:00 and 05:59. |
| `cause_none` | int32 | flights | sum | Flights with no justification code: no occurrence was reported. |
| `cause_weather` | int32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'weather'. |
| `cause_airport_restricted` | int32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'airport_restricted'. |
| `cause_rotation` | int32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'rotation'. |
| `cause_technical` | int32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'technical'. |
| `cause_operational` | int32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'operational'. |
| `cause_authorised` | int32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'authorised'. |
| `cause_other` | int32 | flights | sum | Flights whose IAC 1504 justification code falls in the ADR-0005 category 'other'. |
| `cause_set_prwheather` | int32 | flights | sum | Flights whose justification code is in the article's 'prwheather' set (AI, AJ, AM, AR, RI, RM, WA, WO, WR, WT, XI, XJ, XM, XO, XS, XT). |
| `cause_set_princident` | int32 | flights | sum | Flights whose justification code is in the article's 'princident' set (DF, DG, HB, MA, TD). |
| `cause_set_pr_connc` | int32 | flights | sum | Flights whose justification code is in the article's 'pr_connc' set (RA). |
| `cancel_technical` | int32 | flights | sum | Cancelled flights with code XN. |
| `cancel_weather` | int32 | flights | sum | Cancelled flights with code XO, XT, XS, XI, XJ, XM. |
| `cancel_authorised` | int32 | flights | sum | Cancelled flights with code XA, XB. |
| `n_groups` | int64 | count | recompute | Airline groups with at least one flight in the cell. |
| `hhi_flights` | float32 | index 0-1 | recompute | Herfindahl index over the groups' shares of flights; not the article's passenger-based `rthhi` (ADR-0004). |
| `sh_leader` | float32 | share | recompute | Flight share of the largest group in the cell. |
| `n_entries` | int8 | count | sum | Groups operating the route this month that did not operate it in the previous calendar month. |
| `n_exits` | int8 | count | sum | Groups operating the route this month that do not operate it in the next calendar month. |
| `sh_flights_fsc` | float32 | share | recompute | Share of the cell's flights flown by carriers of class FSC (ADR-0011). |
| `sh_flights_lcc` | float32 | share | recompute | Share of the cell's flights flown by carriers of class LCC (ADR-0011). |
| `sh_flights_regional` | float32 | share | recompute | Share of the cell's flights flown by carriers of class REGIONAL (ADR-0011). |
| `sh_flights_other` | float32 | share | recompute | Share of the cell's flights flown by carriers of class OTHER (ADR-0011). |
| `entry_lcc` | int8 | flag | recompute | Gol or Azul entered this route this month. |
| `sh_cancel` | float32 | share | recompute | Cancelled flights divided by the flights of the cell. |
| `dep_delay_denominator` | float32 | flights | recompute | Flights the departure-delay proportions of this row were divided by, under the convention in force (ADR-0012). |
| `sh_dep_gt0` | float32 | share | recompute | dep_delayed_gt0 divided by the departure-delay denominator. |
| `sh_dep_gt15` | float32 | share | recompute | dep_delayed_gt15 divided by the departure-delay denominator. |
| `sh_dep_gt30` | float32 | share | recompute | dep_delayed_gt30 divided by the departure-delay denominator. |
| `sh_dep_gt60` | float32 | share | recompute | dep_delayed_gt60 divided by the departure-delay denominator. |
| `sh_dep_early` | float32 | share | recompute | dep_early divided by the departure-delay denominator. |
| `dep_delay_mean_min` | float32 | minute | recompute | Mean signed departure delay over the denominator, outliers removed; early flights count negative (ADR-0008). |
| `dep_delay_mean_pos_min` | float32 | minute | recompute | Mean departure delay truncated at zero, the article's convention (ADR-0008). |
| `arr_delay_denominator` | float32 | flights | recompute | Flights the arrival-delay proportions of this row were divided by, under the convention in force (ADR-0012). |
| `sh_arr_gt0` | float32 | share | recompute | arr_delayed_gt0 divided by the arrival-delay denominator. |
| `sh_arr_gt15` | float32 | share | recompute | arr_delayed_gt15 divided by the arrival-delay denominator. |
| `sh_arr_gt30` | float32 | share | recompute | arr_delayed_gt30 divided by the arrival-delay denominator. |
| `sh_arr_gt60` | float32 | share | recompute | arr_delayed_gt60 divided by the arrival-delay denominator. |
| `sh_arr_early` | float32 | share | recompute | arr_early divided by the arrival-delay denominator. |
| `arr_delay_mean_min` | float32 | minute | recompute | Mean signed arrival delay over the denominator, outliers removed; early flights count negative (ADR-0008). |
| `arr_delay_mean_pos_min` | float32 | minute | recompute | Mean arrival delay truncated at zero, the article's convention (ADR-0008). |
| `sh_arr_1530` | float32 | share | recompute | arr_delayed_1530 divided by the arrival-delay denominator. |
| `sched_block_mean_min` | float32 | minute | recompute | Mean scheduled block time of the cell. |
| `sched_block_sd_min` | float32 | minute | recompute | Sample standard deviation of the scheduled block time, from the two sums. |
| `padding_mean_min` | float32 | minute | recompute | Mean scheduled slack: scheduled minus actual block time. |
| `recovery_mean_min` | float32 | minute | recompute | Mean in-flight recovery: arrival delay minus departure delay. |
| `sh_recovered` | float32 | share | recompute | recovered_gt15 divided by recovery_obs. |
| `sh_night` | float32 | share | recompute | night_flights divided by the flights of the cell. |
| `sh_weekend` | float32 | share | recompute | weekend_flights divided by the flights of the cell. |
| `peak_hour_share` | float32 | share | recompute | Share of the cell's flights in its busiest scheduled departure hour. |
| `hhi_hours` | float32 | index 0-1 | recompute | Herfindahl index of the scheduled departure hours: how concentrated the timetable is in the day. |
| `sh_cause_weather` | float32 | share | recompute | cause_weather divided by the flights of the cell. |
| `sh_cause_airport_restricted` | float32 | share | recompute | cause_airport_restricted divided by the flights of the cell. |
| `sh_cause_rotation` | float32 | share | recompute | cause_rotation divided by the flights of the cell. |
| `sh_cause_technical` | float32 | share | recompute | cause_technical divided by the flights of the cell. |
| `sh_cause_operational` | float32 | share | recompute | cause_operational divided by the flights of the cell. |
| `sh_cause_authorised` | float32 | share | recompute | cause_authorised divided by the flights of the cell. |
| `sh_cause_other` | float32 | share | recompute | cause_other divided by the flights of the cell. |
| `sh_cause_none` | float32 | share | recompute | cause_none divided by the flights of the cell. |
| `prwheather` | float32 | share | recompute | Article `prwheather` (the misspelling is the article's): flights coded AI, AJ, AM, AR, RI, RM, WA, WO, WR, WT, XI, XJ, XM, XO, XS, XT divided by f. Not only weather: its dominant code is AR, restricted airport (ADR-0005). Reproduces at 98.5%. |
| `princident` | float32 | share | recompute | Article `princident`: flights coded DF, DG, HB, MA, TD divided by f. Reproduces at 99.1%. |
| `pr_connc` | float32 | share | recompute | Article `pr_connc`: flights coded RA divided by f. RA is aircraft rotation, not passengers held for a connection as the article's label says. Reproduces at 99.2%. |
| `sh_cancel_technical` | float32 | share | recompute | cancel_technical divided by the cancelled flights of the cell. |
| `sh_cancel_weather` | float32 | share | recompute | cancel_weather divided by the cancelled flights of the cell. |
| `sh_cancel_authorised` | float32 | share | recompute | cancel_authorised divided by the cancelled flights of the cell. |
| `fsc_dep_delay_obs` | float32 | flights | sum | Realised flights with an observed signed departure delay, both timestamps present. Restricted to the article's FSC group set (TAM, Varig, Transbrasil, Vasp), which excludes Avianca Brasil. |
| `fsc_dep_missing_actual` | float32 | flights | sum | Realised flights with a scheduled departure but no actual one: the rows the 2019 vintage read as on time (ADR-0012). Restricted to the article's FSC group set (TAM, Varig, Transbrasil, Vasp), which excludes Avianca Brasil. |
| `fsc_arr_delay_obs` | float32 | flights | sum | Realised flights with an observed signed arrival delay, both timestamps present. Restricted to the article's FSC group set (TAM, Varig, Transbrasil, Vasp), which excludes Avianca Brasil. |
| `fsc_arr_missing_actual` | float32 | flights | sum | Realised flights with a scheduled arrival but no actual one: the rows the 2019 vintage read as on time (ADR-0012). Restricted to the article's FSC group set (TAM, Varig, Transbrasil, Vasp), which excludes Avianca Brasil. |
| `lccclass_dep_delay_obs` | float32 | flights | sum | Realised flights with an observed signed departure delay, both timestamps present. Restricted to carriers of class LCC, Webjet included. |
| `lccclass_dep_missing_actual` | float32 | flights | sum | Realised flights with a scheduled departure but no actual one: the rows the 2019 vintage read as on time (ADR-0012). Restricted to carriers of class LCC, Webjet included. |
| `lccclass_arr_delay_obs` | float32 | flights | sum | Realised flights with an observed signed arrival delay, both timestamps present. Restricted to carriers of class LCC, Webjet included. |
| `lccclass_arr_missing_actual` | float32 | flights | sum | Realised flights with a scheduled arrival but no actual one: the rows the 2019 vintage read as on time (ADR-0012). Restricted to carriers of class LCC, Webjet included. |
| `fscc_dep_delay_obs` | float32 | flights | sum | Realised flights with an observed signed departure delay, both timestamps present. Restricted to carriers of class FSC (ADR-0003). |
| `fscc_dep_missing_actual` | float32 | flights | sum | Realised flights with a scheduled departure but no actual one: the rows the 2019 vintage read as on time (ADR-0012). Restricted to carriers of class FSC (ADR-0003). |
| `fscc_arr_delay_obs` | float32 | flights | sum | Realised flights with an observed signed arrival delay, both timestamps present. Restricted to carriers of class FSC (ADR-0003). |
| `fscc_arr_missing_actual` | float32 | flights | sum | Realised flights with a scheduled arrival but no actual one: the rows the 2019 vintage read as on time (ADR-0012). Restricted to carriers of class FSC (ADR-0003). |
| `lccfu_dep_delay_obs` | float32 | flights | sum | Realised flights with an observed signed departure delay, both timestamps present. Restricted to the Gol and Azul groups, the article's LCC set. |
| `lccfu_dep_missing_actual` | float32 | flights | sum | Realised flights with a scheduled departure but no actual one: the rows the 2019 vintage read as on time (ADR-0012). Restricted to the Gol and Azul groups, the article's LCC set. |
| `lccfu_arr_delay_obs` | float32 | flights | sum | Realised flights with an observed signed arrival delay, both timestamps present. Restricted to the Gol and Azul groups, the article's LCC set. |
| `lccfu_arr_missing_actual` | float32 | flights | sum | Realised flights with a scheduled arrival but no actual one: the rows the 2019 vintage read as on time (ADR-0012). Restricted to the Gol and Azul groups, the article's LCC set. |
| `f` | int32 | flights | sum | Article `f`: flights scheduled on the route-month, realised plus cancelled (ADR-0002). |
| `fl_real` | int32 | flights | sum | Flights of the route-month that operated. |
| `fl_can` | int32 | flights | sum | Article `fl_can`: flights of the route-month that did not operate. |
| `fl_odel` | int32 | flights | sum | Article `fl_odel`: realised flights that departed more than 0 minutes late: the article's cut is 0, not 15. |
| `fl_ddel` | int32 | flights | sum | Article `fl_ddel`: realised flights that arrived more than 0 minutes late. Reproduces at 59.8% under the same rule that gives 92.4% for departures; the asymmetry is declared, not resolved (ADR-0002). |
| `dailyfl` | float32 | flights/day | recompute | Article `dailyfl`: f divided by the days in the month. |
| `prcanc` | float32 | share | recompute | Article `prcanc`: fl_can divided by f. |
| `dailyfl00` | float32 | hundred flights/day | recompute | Article `dailyfl00`: dailyfl divided by 100. |
| `fsc_f` | float32 | flights | sum | Flights of the article's FSC group set (TAM, Varig, Transbrasil, Vasp), which excludes Avianca Brasil on the route-month, realised plus cancelled. |
| `fsc_n` | float32 | flights | sum | Realised flights of the article's FSC group set (TAM, Varig, Transbrasil, Vasp), which excludes Avianca Brasil on the route-month. |
| `fsc_prdelarr` | float32 | share | recompute | Flights of the article's FSC group set (TAM, Varig, Transbrasil, Vasp), which excludes Avianca Brasil arriving more than 15 minutes late, over their arrival denominator. The article's ODDS is built on this. |
| `fsc_prdelarr1530` | float32 | share | recompute | Flights of the article's FSC group set (TAM, Varig, Transbrasil, Vasp), which excludes Avianca Brasil arriving between 15 and 30 minutes late. |
| `fsc_prdelarr30m` | float32 | share | recompute | Flights of the article's FSC group set (TAM, Varig, Transbrasil, Vasp), which excludes Avianca Brasil arriving more than 30 minutes late. |
| `fsc_prdeldep` | float32 | share | recompute | Flights of the article's FSC group set (TAM, Varig, Transbrasil, Vasp), which excludes Avianca Brasil departing more than 15 minutes late. |
| `fsc_oddsarr` | float32 | log-odds | recompute | Log-odds of the arrival proportion of the article's FSC group set (TAM, Varig, Transbrasil, Vasp), which excludes Avianca Brasil; null at 0 and 1. |
| `fsc_oddsdep` | float32 | log-odds | recompute | Log-odds of the departure proportion of the article's FSC group set (TAM, Varig, Transbrasil, Vasp), which excludes Avianca Brasil. |
| `fsc_minsarr` | float32 | minute/flight | recompute | Sum of the signed arrival delays of the article's FSC group set (TAM, Varig, Transbrasil, Vasp), which excludes Avianca Brasil divided by the realised flights of ALL carriers on the route-month. The denominator is the article's, and it dilutes the mean by the other carriers' share. |
| `fsc_minsdep` | float32 | minute/flight | recompute | The departure counterpart of minsarr for the article's FSC group set (TAM, Varig, Transbrasil, Vasp), which excludes Avianca Brasil. |
| `fsc_minsp15arr` | float32 | minute/flight | recompute | Sum of the arrival delays of the article's FSC group set (TAM, Varig, Transbrasil, Vasp), which excludes Avianca Brasil counting only what exceeds 15 minutes, over the same denominator. |
| `fsc_minsp15dep` | float32 | minute/flight | recompute | The departure counterpart of minsp15arr for the article's FSC group set (TAM, Varig, Transbrasil, Vasp), which excludes Avianca Brasil. |
| `fsc_minsarr_trunc` | float32 | minute/flight | recompute | minsarr with early arrivals truncated at zero, the article's convention (ADR-0008); published next to the signed one, not instead of it. |
| `fsc_minsdep_trunc` | float32 | minute/flight | recompute | The departure counterpart of minsarr_trunc. |
| `lccclass_n` | float32 | flights | sum | Realised flights of carriers of class LCC, Webjet included on the route-month. |
| `lccclass_prdelarr` | float32 | share | recompute | Flights of carriers of class LCC, Webjet included arriving more than 15 minutes late, over their arrival denominator. The article's ODDS is built on this. |
| `lccclass_minsarr` | float32 | minute/flight | recompute | Sum of the signed arrival delays of carriers of class LCC, Webjet included divided by the realised flights of ALL carriers on the route-month. The denominator is the article's, and it dilutes the mean by the other carriers' share. |
| `fscc_n` | float32 | flights | sum | Realised flights of carriers of class FSC (ADR-0003) on the route-month. |
| `fscc_prdelarr` | float32 | share | recompute | Flights of carriers of class FSC (ADR-0003) arriving more than 15 minutes late, over their arrival denominator. The article's ODDS is built on this. |
| `fscc_prdeldep` | float32 | share | recompute | Flights of carriers of class FSC (ADR-0003) departing more than 15 minutes late. |
| `fscc_oddsarr` | float32 | log-odds | recompute | Log-odds of the arrival proportion of carriers of class FSC (ADR-0003); null at 0 and 1. |
| `fscc_minsarr` | float32 | minute/flight | recompute | Sum of the signed arrival delays of carriers of class FSC (ADR-0003) divided by the realised flights of ALL carriers on the route-month. The denominator is the article's, and it dilutes the mean by the other carriers' share. |
| `fscc_minsp15arr` | float32 | minute/flight | recompute | Sum of the arrival delays of carriers of class FSC (ADR-0003) counting only what exceeds 15 minutes, over the same denominator. |
| `lccfu_f` | float32 | flights | sum | Flights of the Gol and Azul groups, the article's LCC set on the route-month, realised plus cancelled. |
| `lccfu_n` | float32 | flights | sum | Realised flights of the Gol and Azul groups, the article's LCC set on the route-month. |
| `lccfu_prdelarr` | float32 | share | recompute | Flights of the Gol and Azul groups, the article's LCC set arriving more than 15 minutes late, over their arrival denominator. The article's ODDS is built on this. |
| `lccfu_prdeldep` | float32 | share | recompute | Flights of the Gol and Azul groups, the article's LCC set departing more than 15 minutes late. |
| `lccfu_oddsarr` | float32 | log-odds | recompute | Log-odds of the arrival proportion of the Gol and Azul groups, the article's LCC set; null at 0 and 1. |
| `lccfu_minsarr` | float32 | minute/flight | recompute | Sum of the signed arrival delays of the Gol and Azul groups, the article's LCC set divided by the realised flights of ALL carriers on the route-month. The denominator is the article's, and it dilutes the mean by the other carriers' share. |
| `all_prdelarr` | float32 | share | recompute | All carriers: realised flights arriving more than 15 minutes late, over the arrival denominator. |
| `all_prdeldep` | float32 | share | recompute | All carriers: realised flights departing more than 15 minutes late. |
| `all_minsarr` | float32 | minute/flight | recompute | Article `all_minsarr`: sum of every carrier's signed arrival delay divided by the realised flights of the route-month. |
| `all_minsdep` | float32 | minute/flight | recompute | The departure counterpart of all_minsarr. |
| `pres_glo` | int8 | flag | recompute | The Gol group operated the route this month (VRA operations). The article's `pres_glo` is read from ticket sales. |
| `pres_azu` | int8 | flag | recompute | The Azul group operated the route this month. |
| `pres_tam` | int8 | flag | recompute | The TAM group operated the route this month. |
| `lcc` | int8 | flag | recompute | Article `lcc`: Gol or Azul present on the route. Here from VRA operations; the article reads it from the tariff base (ticket sales). |
| `n_rows_all` | int64 | rows | sum | Every staged row of the route-month, any DI, line type or status: the universe is a filter, not a fact about the world. |
| `n_extra` | int64 | flights | sum | Extra flights, DI 1 and 2, outside the replication universe. |
| `n_return` | int64 | flights | sum | Return flights, DI 3. |
| `n_intl_leg` | int64 | flights | sum | Domestic legs of international lines, line type I. |
| `n_cargo` | int64 | flights | sum | Cargo flights, line types C and G. |
| `n_postal` | int64 | flights | sum | Postal network flights, line type L. |
| `n_off_universe` | int64 | rows | sum | Rows of the route-month outside the replication universe. |
| `dep_delay_median_min` | float32 | minute | recompute | Median departure delay, recomputed from the flights of this cell (ADR-0004). |
| `dep_delay_p90_min` | float32 | minute | recompute | 90th percentile of the departure delay, recomputed from the flights. |
| `arr_delay_median_min` | float32 | minute | recompute | Median arrival delay, recomputed from the flights of this cell (ADR-0004). |
| `arr_delay_p90_min` | float32 | minute | recompute | 90th percentile of the arrival delay, recomputed from the flights. |
| `sh_extra` | float32 | share | recompute | n_extra divided by n_rows_all. |
| `rthhi_flights` | float32 | index 0-1 | recompute | Route concentration over flights, the VRA-computable counterpart of rthhi. |
| `o_movements` | int32 | movements | recompute | Scheduled movements at the node: departures plus arrivals of the universe. Measured at the origin city of the route. |
| `o_movements_realized` | int32 | movements | recompute | Movements that operated. Measured at the origin city of the route. |
| `o_sh_cancel` | float32 | share | recompute | Cancelled flights divided by the flights of the cell. Measured at the origin city of the route. |
| `o_sh_dep_gt0` | float32 | share | recompute | dep_delayed_gt0 divided by the departure-delay denominator. Measured at the origin city of the route. |
| `o_sh_dep_gt15` | float32 | share | recompute | dep_delayed_gt15 divided by the departure-delay denominator. Measured at the origin city of the route. |
| `o_sh_arr_gt0` | float32 | share | recompute | arr_delayed_gt0 divided by the arrival-delay denominator. Measured at the origin city of the route. |
| `o_sh_arr_gt15` | float32 | share | recompute | arr_delayed_gt15 divided by the arrival-delay denominator. Measured at the origin city of the route. |
| `o_arr_delay_mean_min` | float32 | minute | recompute | Mean signed arrival delay over the denominator, outliers removed; early flights count negative (ADR-0008). Measured at the origin city of the route. |
| `o_pr_connc` | float32 | share | recompute | Article `pr_connc`: flights coded RA divided by f. RA is aircraft rotation, not passengers held for a connection as the article's label says. Reproduces at 99.2%. Measured at the origin city of the route. |
| `o_prwheather` | float32 | share | recompute | Article `prwheather` (the misspelling is the article's): flights coded AI, AJ, AM, AR, RI, RM, WA, WO, WR, WT, XI, XJ, XM, XO, XS, XT divided by f. Not only weather: its dominant code is AR, restricted airport (ADR-0005). Reproduces at 98.5%. Measured at the origin city of the route. |
| `o_n_groups` | int64 | count | recompute | Airline groups with at least one flight in the cell. Measured at the origin city of the route. |
| `o_hhi_flights` | float32 | index 0-1 | recompute | Herfindahl index over the groups' shares of flights; not the article's passenger-based `rthhi` (ADR-0004). Measured at the origin city of the route. |
| `o_sh_leader` | float32 | share | recompute | Flight share of the largest group in the cell. Measured at the origin city of the route. |
| `o_sh_movements_lcc` | float32 | share | recompute | Share of the node's movements flown by carriers of class LCC (ADR-0011). Measured at the origin city of the route. |
| `o_lccfu_present` | int8 | flag | recompute | Gol or Azul operated at least one route touching this node this month. Measured at the origin city of the route. |
| `o_mov_hour_max` | int32 | movements | recompute | Busiest single day-hour of the month at this node. Measured at the origin city of the route. |
| `o_congested_hours` | int32 | count | recompute | Day-hours of the month at or above the node's own p90 for the year (ADR-0007). Measured at the origin city of the route. |
| `o_sh_movements_congested` | float32 | share | recompute | Share of the node's monthly movements in congested day-hours; the ADR-0007 proxy for the article's `prcongested`. Measured at the origin city of the route. |
| `o_n_hub_groups` | int8 | count | recompute | Groups for which this node is a hub this month (share, ratio and volume floors of airline_delays.definitions.hubs). Measured at the origin city of the route. |
| `o_hub_max_score` | float32 | ratio | recompute | Largest hub score at the node: the highest ratio of a group's city share to its system share. Measured at the origin city of the route. |
| `d_movements` | int32 | movements | recompute | Scheduled movements at the node: departures plus arrivals of the universe. Measured at the destination city of the route. |
| `d_movements_realized` | int32 | movements | recompute | Movements that operated. Measured at the destination city of the route. |
| `d_sh_cancel` | float32 | share | recompute | Cancelled flights divided by the flights of the cell. Measured at the destination city of the route. |
| `d_sh_dep_gt0` | float32 | share | recompute | dep_delayed_gt0 divided by the departure-delay denominator. Measured at the destination city of the route. |
| `d_sh_dep_gt15` | float32 | share | recompute | dep_delayed_gt15 divided by the departure-delay denominator. Measured at the destination city of the route. |
| `d_sh_arr_gt0` | float32 | share | recompute | arr_delayed_gt0 divided by the arrival-delay denominator. Measured at the destination city of the route. |
| `d_sh_arr_gt15` | float32 | share | recompute | arr_delayed_gt15 divided by the arrival-delay denominator. Measured at the destination city of the route. |
| `d_arr_delay_mean_min` | float32 | minute | recompute | Mean signed arrival delay over the denominator, outliers removed; early flights count negative (ADR-0008). Measured at the destination city of the route. |
| `d_pr_connc` | float32 | share | recompute | Article `pr_connc`: flights coded RA divided by f. RA is aircraft rotation, not passengers held for a connection as the article's label says. Reproduces at 99.2%. Measured at the destination city of the route. |
| `d_prwheather` | float32 | share | recompute | Article `prwheather` (the misspelling is the article's): flights coded AI, AJ, AM, AR, RI, RM, WA, WO, WR, WT, XI, XJ, XM, XO, XS, XT divided by f. Not only weather: its dominant code is AR, restricted airport (ADR-0005). Reproduces at 98.5%. Measured at the destination city of the route. |
| `d_n_groups` | int64 | count | recompute | Airline groups with at least one flight in the cell. Measured at the destination city of the route. |
| `d_hhi_flights` | float32 | index 0-1 | recompute | Herfindahl index over the groups' shares of flights; not the article's passenger-based `rthhi` (ADR-0004). Measured at the destination city of the route. |
| `d_sh_leader` | float32 | share | recompute | Flight share of the largest group in the cell. Measured at the destination city of the route. |
| `d_sh_movements_lcc` | float32 | share | recompute | Share of the node's movements flown by carriers of class LCC (ADR-0011). Measured at the destination city of the route. |
| `d_lccfu_present` | int8 | flag | recompute | Gol or Azul operated at least one route touching this node this month. Measured at the destination city of the route. |
| `d_mov_hour_max` | int32 | movements | recompute | Busiest single day-hour of the month at this node. Measured at the destination city of the route. |
| `d_congested_hours` | int32 | count | recompute | Day-hours of the month at or above the node's own p90 for the year (ADR-0007). Measured at the destination city of the route. |
| `d_sh_movements_congested` | float32 | share | recompute | Share of the node's monthly movements in congested day-hours; the ADR-0007 proxy for the article's `prcongested`. Measured at the destination city of the route. |
| `d_n_hub_groups` | int8 | count | recompute | Groups for which this node is a hub this month (share, ratio and volume floors of airline_delays.definitions.hubs). Measured at the destination city of the route. |
| `d_hub_max_score` | float32 | ratio | recompute | Largest hub score at the node: the highest ratio of a group's city share to its system share. Measured at the destination city of the route. |
| `olccfu` | int8 | flag | recompute | Article `olccfu`: Gol or Azul operated some route touching the origin city this month. |
| `dlccfu` | int8 | flag | recompute | Article `dlccfu`: the same at the destination city. |
| `maxalccfu` | int8 | flag | recompute | Article `maxalccfu`: the larger of olccfu and dlccfu. |
| `maxcthhi_flights` | float32 | index 0-1 | recompute | The larger of the two endpoint cities' flight HHIs. |
| `gmchhi_flights` | float32 | index 0-1 | recompute | Geometric mean of the two endpoint cities' flight HHIs. |
| `maxcongested` | float32 | share | recompute | The larger of the two endpoint cities' congestion proxies (ADR-0007). |
| `maxprdel_proxy` | float32 | share | recompute | Proxy for the article's `maxprdel`: the larger of the two endpoint cities' arrival-delay rates. The article's own definition was not recovered (over 40 candidates tested) and is not claimed here. |
| `rthhi` | float32 | index 0-1 | recompute | Article `rthhi`: route concentration over paid passengers. Null throughout: the VRA has no traffic and ANAC's statistical data are not collected (ADR-0004). See rthhi_flights. |
| `maxcthhi` | float32 | index 0-1 | recompute | Article `maxcthhi`: the larger endpoint-city passenger HHI. Null for the same reason as rthhi. |
| `gmchhi` | float32 | index 0-1 | recompute | Article `gmchhi`: geometric mean of the two endpoint-city passenger HHIs. Null for the same reason. |
| `prcongested` | float32 | share | recompute | Article `prcongested`: share of flights in a clock hour above the airport's declared capacity. Null: capacity.csv holds one airport, and one row is not a panel (ADR-0007). The p90 proxy is o_/d_sh_movements_congested. |
| `empty_actual_means_on_time` | int8 | flag | none | The ADR-0012 convention this table was built under: 1 means a realised flight with no actual time counted as on schedule, the article's own convention. |

## The article's estimation panel, route x month (`data/analysis/article_panel_route_month.parquet`)

52 columns.

| column | type | unit | aggregation | definition (en) |
|---|---|---|---|---|
| `od` | string | node pair | none | Directional city-pair route `o-d` in the 27 node codes of ADR-0001 (MRSP, MRRJ, MRBH for the metropolitan areas, the ICAO code elsewhere); equals `route` in the reconstruction panel. |
| `ym` | int32 | YYYYMM | none | Year-month key, 200201-201312. |
| `year` | int16 | year | none | Calendar year. |
| `month` | int8 | month | none | Calendar month, 1-12. |
| `o` | string | node | none | Origin node (ADR-0001). |
| `d` | string | node | none | Destination node (ADR-0001). |
| `o_uf` | string | state | none | State (UF) of the origin node. |
| `d_uf` | string | state | none | State (UF) of the destination node. |
| `o_region` | string | region | none | IBGE macro-region of the origin node (Norte, Nordeste, Centro-Oeste, Sudeste, Sul); the 60 region x month seasonality dummies are rebuilt from `o_region` and `d_region`. |
| `d_region` | string | region | none | IBGE macro-region of the destination node. |
| `km` | int16 | km | none | Distance between the two nodes, in kilometres. |
| `ndays` | int8 | days | none | Days in the month. |
| `f` | int32 | flights | sum | Flights scheduled on the route-month, realised plus cancelled: the article's `f` (ADR-0002). |
| `fl_can` | int32 | flights | sum | Cancelled flights. |
| `fl_odel` | int32 | flights | sum | Realised flights that departed more than 0 minutes late. |
| `fl_ddel` | int32 | flights | sum | Realised flights that arrived more than 0 minutes late. |
| `prcanc` | float32 | share | recompute | Share of scheduled flights cancelled, `fl_can / f`. |
| `dailyfl` | float32 | flights/day | recompute | Scheduled flights per day, `f / ndays`. |
| `fsc_prdelarr` | float32 | share | recompute | Share of full-service carriers (TAM, the Varig group, Transbrasil, Vasp) arrivals more than 15 minutes late; the proportion behind `fsc_oddsarr`. |
| `fsc_prdeldep` | float32 | share | recompute | Share of full-service carriers (TAM, the Varig group, Transbrasil, Vasp) departures more than 15 minutes late; the proportion behind `fsc_oddsdep`. |
| `fsc_oddsarr` | float32 | log-odds | recompute | ODDS: log-odds ln(p/(1-p)) of the share p of full-service carriers (TAM, the Varig group, Transbrasil, Vasp) arrivals more than 15 minutes late; null where p is 0 or 1. Regressand of Tables 3-6 and the sample filter of every arrival table. |
| `fsc_minsarr` | float32 | minutes | recompute | MINS: mean arrival delay in minutes of full-service carriers (TAM, the Varig group, Transbrasil, Vasp) flights over the realised flights of the route-month; early arrivals keep their sign, so it may be negative. |
| `fsc_minsp15arr` | float32 | minutes | recompute | MINS > 15: as MINS, counting only the minutes beyond 15 of each flight. |
| `fsc_oddsdep` | float32 | log-odds | recompute | ODDSD: the departure counterpart of `fsc_oddsarr` (Table 7), and Table 7's sample filter. |
| `fsc_minsdep` | float32 | minutes | recompute | MINSD: the departure counterpart of `fsc_minsarr` (Table 7). |
| `fsc_minsp15dep` | float32 | minutes | recompute | MINSD > 15: the departure counterpart of `fsc_minsp15arr` (Table 7). |
| `maxprdel` | float32 | share | recompute | Max prop city delayed flights: the larger of the two endpoint cities' proportions of delayed flights in the month, all carriers. |
| `prwheather` | float32 | share | recompute | Prop flights with bad weather: share of the route-month's flights whose IAC 1504 justification code is in the article's weather-and-restricted-airport set (`cause_codes.ARTICLE_SETS`; the dominant code is AR, ADR-0005). The spelling is the article's. |
| `princident` | float32 | share | recompute | Prop flights with incidents: share of flights coded DF, DG, HB, MA or TD (ADR-0005). |
| `pr_connc` | float32 | share | recompute | Prop flights held for late connections: share of flights coded RA, aircraft rotation in IAC 1504, which the article reads as waiting for connecting passengers (ADR-0005). |
| `dailyflcong` | float32 | flights/day | recompute | Nr flights in congested hours: scheduled flights per day of the route in the hours the article classifies as congested at the endpoint airports (a declared-capacity rule, ADR-0007); the classification is the authors'. |
| `dailyflncong` | float32 | flights/day | recompute | Nr flights in uncongested hours: the complement of `dailyflcong`. |
| `cshare` | int8 | flag | recompute | Codeshare agreement: 1 while a codeshare agreement covered the route (TAM-Varig, 2003-2005), else 0. |
| `lcc` | int8 | flag | recompute | LCC presence city-pair: 1 when Gol or Azul sold tickets on the route in the month (ANAC tariff microdata); equals max(`pres_glo`, `pres_azu`) on every row. |
| `maxalccfu` | int8 | flag | recompute | LCC presence max endpoint cities: 1 when Gol or Azul was present at either endpoint city; equals max(`olccfu`, `dlccfu`). |
| `rthhi` | float32 | index 0-1 | recompute | HHI city-pair: Herfindahl index of the route over paid passengers by airline (ANAC statistical data). The reconstruction panel carries it as null (ADR-0007). |
| `maxcthhi` | float32 | index 0-1 | recompute | HHI max endpoint cities: the larger of the two endpoint cities' passenger HHIs. |
| `gmchhi` | float32 | index 0-1 | recompute | Geometric mean of the two endpoint cities' passenger HHIs, the article's alternative city concentration term. |
| `prcongested` | float32 | share | recompute | Share of the route-month's flights scheduled in congested hours under the authors' declared-capacity classification (ADR-0007). |
| `h1_maxcthhi` | float32 | index 0-1 | recompute | Hausman-type instrument for `maxcthhi`: the city concentration of other city-pairs in neighbourhood band 1, the authors' spatial construction (article, identification section). |
| `h2_maxcthhi` | float32 | index 0-1 | recompute | Hausman-type instrument for `maxcthhi`, neighbourhood band 2. |
| `h3_maxcthhi` | float32 | index 0-1 | recompute | Hausman-type instrument for `maxcthhi`, neighbourhood band 3. |
| `lnh1_maxcthhi` | float32 | log index | recompute | Natural log of `h1_maxcthhi`. |
| `l1h1_maxcthhi` | float32 | index 0-1 | recompute | First lag (previous month) of `h1_maxcthhi`; null where the route has no previous month in the panel. |
| `l1h2_maxcthhi` | float32 | index 0-1 | recompute | First lag (previous month) of `h2_maxcthhi`; null where the route has no previous month in the panel. |
| `h2_rthhi` | float32 | index 0-1 | recompute | Hausman-type instrument for `rthhi`: the route concentration of neighbouring city-pairs, band 2. |
| `pres_glo` | int8 | flag | recompute | Gol sold tickets on the route in the month (ANAC tariff microdata). |
| `pres_azu` | int8 | flag | recompute | Azul sold tickets on the route in the month. |
| `pres_tam` | int8 | flag | recompute | TAM sold tickets on the route in the month. |
| `pres_web` | int8 | flag | recompute | Webjet sold tickets on the route in the month; Webjet is not part of the article's `lcc`. |
| `olccfu` | int8 | flag | recompute | A low-cost carrier (Gol or Azul) was present at the origin city in the month. |
| `dlccfu` | int8 | flag | recompute | A low-cost carrier (Gol or Azul) was present at the destination city in the month. |

## Flight-level modelling table (`data/derived/ml/year=YYYY/part-0.parquet`)

65 columns.

| column | type | unit | aggregation | definition (en) |
|---|---|---|---|---|
| `flight_date` | date32 | date | none | Scheduled departure date. Rows without a scheduled departure are not in this table. |
| `year` | int16 | year | none | Calendar year of the scheduled departure. |
| `ym` | int32 | YYYYMM | none | Year-month key of the scheduled departure; the key every closed lag window is joined on. |
| `flight_number` | int32 | count | none | Flight number, carried as an identifier; the model sees its lagged delay rate, not the number itself. |
| `route` | string | node pair | none | Directional route key origin_node-dest_node; the unit the rolling-origin subsample is drawn on. |
| `month` | int8 | month | none | Calendar month of the scheduled departure, 1-12. |
| `dow` | int8 | day | none | Day of week of the scheduled departure, 0 = Monday. |
| `is_weekend` | int8 | flag | sum | 1 when the scheduled departure falls on a Saturday or Sunday. |
| `is_holiday` | int8 | flag | sum | 1 when the date is a national holiday by federal law (data/external/holidays.csv). |
| `is_observance` | int8 | flag | sum | 1 on Carnival Monday/Tuesday, Good Friday or Corpus Christi (data/external/observances.csv): days that move schedules without being holidays by law. |
| `is_holiday_window` | int8 | flag | sum | 1 on a holiday or observance and on the day before and after it. |
| `is_high_season` | int8 | flag | sum | 1 in January, July and December, the Brazilian school-holiday months. A declared convention, not a measurement. |
| `sched_dep_hour` | int8 | hour | none | Hour of the scheduled departure, 0-23, computed from sched_dep alone, unlike the staged dep_hour, which falls back to the actual departure. |
| `sched_arr_hour` | int8 | hour | none | Hour of the scheduled arrival, 0-23, computed from sched_arr alone. |
| `sched_block_min` | int16 | minutes | mean | Scheduled block time: minutes between the scheduled departure and the scheduled arrival. |
| `leg_index` | int8 | count | mean | Position of this leg in the day's chain for the same airline and flight number, by scheduled departure, 1 for the first. Legs scheduled to leave at the same minute share the position (ADR-0033). |
| `origin_icao` | string | ICAO code | none | ICAO code of the origin aerodrome. |
| `dest_icao` | string | ICAO code | none | ICAO code of the destination aerodrome. |
| `origin_node` | string | node code | none | Origin node (ADR-0001). |
| `dest_node` | string | node code | none | Destination node (ADR-0001). |
| `route_kind` | string | category | none | shuttle (MRSP-MRRJ either way), metro (both ends metropolitan nodes), capital (both ends in nodes.csv), mixed (one end), other. |
| `distance_km` | float32 | km | mean | Great-circle distance between the two nodes (data/external/distances_km.csv); null off the 27-node network. |
| `origin_metro` | int8 | flag | sum | 1 when the origin airport belongs to one of the three metropolitan nodes (ADR-0001). |
| `dest_metro` | int8 | flag | sum | 1 when the destination airport belongs to one of the three metropolitan nodes. |
| `origin_slot_coordinated` | int8 | flag | sum | 1 when the origin airport was slot-coordinated at this month (data/external/slots.csv: SBGR from 2009-01, SBRJ from 2009-03). Congonhas is absent because no act or date was found for it. |
| `dest_slot_coordinated` | int8 | flag | sum | 1 when the destination airport was slot-coordinated at this month. |
| `origin_movements_hour` | int16 | movements | recompute | Movements scheduled at the origin airport in the flight's own scheduled departure hour, counted over every staged row of the year, extras, international and cargo included, because they occupy the same runway. |
| `dest_movements_hour` | int16 | movements | recompute | Movements scheduled at the destination airport in the flight's scheduled arrival hour, on the same rule. |
| `origin_movements_day` | int16 | movements | recompute | Movements scheduled at the origin airport on the whole day. |
| `dest_movements_day` | int16 | movements | recompute | Movements scheduled at the destination airport on the arrival day. |
| `origin_p90_hour` | float32 | flag | recompute | 1 when origin_movements_hour reaches the airport's p90 of scheduled movements per day-hour in the PREVIOUS calendar year (ADR-0007 proxy with the window closed, ADR-0009); null in the first year of a build, which has no previous year. |
| `dest_p90_hour` | float32 | flag | recompute | The same busy-hour flag at the destination airport. |
| `airline` | string | ICAO designator | none | Three-letter ICAO designator of the operating airline. |
| `group` | string | group code | none | Airline economic group at this month (ADR-0003); an unlabelled airline keeps its own ICAO code. |
| `class` | string | class | none | Business-model class: FSC, LCC, regional or other (ADR-0011). |
| `airline_route_share_l1` | float32 | share | recompute | The group's share of the route's flights in the PREVIOUS month, from the fact table. |
| `airline_origin_share_l1` | float32 | share | recompute | The group's share of the departures from the origin node in the previous month. |
| `months_on_route` | float32 | months | recompute | Months the group had been continuously on the route as of the previous month, counted from the fact table's is_entry (a gap in the calendar restarts the count). Null when the group was not on the route last month. |
| `is_new_on_route` | int8 | flag | sum | 1 when months_on_route is null: the group did not fly this route in the previous month. |
| `route_late15_l1` | float32 | share | recompute | Share of the route's observed arrivals more than 15 minutes late in the PREVIOUS month. Denominator arr_delay_obs, so empty_actual_means_on_time = False (ADR-0012). |
| `route_obs_l1` | int32 | flights | recompute | Arrivals with an actual timestamp on the route in the previous month: the support behind route_late15_l1, so a rate over three flights is distinguishable from one over three hundred. |
| `route_late15_l12` | float32 | share | recompute | The same rate twelve months before, which carries the seasonality the one-month lag cannot. |
| `group_late15_l1` | float32 | share | recompute | Share of the airline group's observed arrivals more than 15 minutes late in the previous month, over its whole network. |
| `flight_no_late15_l3` | float32 | share | recompute | Share of arrivals more than 15 minutes late for this airline and flight number over the three previous months (t-3, t-2, t-1). |
| `flight_no_obs_l3` | int32 | flights | recompute | Observations behind flight_no_late15_l3. |
| `origin_late15_l1` | float32 | share | recompute | Share of departures from the origin node more than 15 minutes late in the previous month. |
| `dest_late15_l1` | float32 | share | recompute | Share of arrivals at the destination node more than 15 minutes late in the previous month. |
| `origin_weather_l1` | float32 | share | recompute | Share of departures from the origin node carrying a weather justification code (ADR-0005 category 'weather') in the previous month: the closed-window stand-in for a METAR the VRA does not have. |
| `dest_weather_l1` | float32 | share | recompute | The same weather-code share among arrivals at the destination node. |
| `prev_leg` | int8 | flag | sum | 1 when a previous leg of the same airline and flight number, on the same day, is scheduled to arrive at this flight's origin airport before it departs. Where several are, the inbound leg is the one scheduled to arrive last; ADR-0033 says which record is read when two share that minute. |
| `prev_turnaround_min` | float32 | minutes | mean | Scheduled turnaround: minutes between the inbound leg's scheduled arrival and this flight's scheduled departure. Null without a linked leg. |
| `prev_arr_delay_min` | float32 | minutes | mean | H-1 only. Signed arrival delay of the inbound leg, in minutes. Its actual outcome, whether or not it had landed an hour before departure; never known the day before. |
| `prev_late15` | float32 | flag | sum | H-1 only. 1 when the inbound leg arrived more than 15 minutes late. |
| `prev_cancelled` | float32 | flag | sum | H-1 only. 1 when the inbound leg was cancelled. |
| `is_realized` | bool | flag | sum | Whether the flight operated. A diagnostic, never a feature: it is known only after the fact. |
| `has_arr_actual` | bool | flag | sum | Whether an actual arrival timestamp exists. Diagnostic: it is what decides whether the arrival targets exist (ADR-0012). |
| `has_dep_actual` | bool | flag | sum | Whether an actual departure timestamp exists. |
| `actual_time_suspect` | bool | flag | sum | ADR-0015: an actual timestamp a whole day or more away from the schedule (\|delay\| >= 1440 minutes), which in the raw files is a month typo, not an operation. Excluded from every delay target, counted per year; kept as a row, because the flight was still scheduled and still occupied its slot. |
| `on_time_no_bav` | bool | flag | sum | ADR-0017 reading B: a realised flight of a pre-2010 year, operated by a carrier whose groups.csv class is FSC, LCC or regional, with an empty actual departure or arrival time. IAC 1504 issues the Boletim de Alteracao de Voo only when there is an alteration, so the empty field is the absence of a reported alteration and the delay is read as 0. Never a feature: it is a fact about the outcome. |
| `prev_arr_known_h1` | float32 | flag | recompute | Diagnostic: 1 when the inbound leg's ACTUAL arrival happened at least 60 minutes before this flight's scheduled departure, so prev_arr_delay_min would really be known at H-1. Reported per year rather than used to null the feature, because ADR-0009 defines the horizon. |
| `late15_arr` | float32 | flag | sum | TARGET. 1 when the arrival delay exceeds 15 minutes. Null on a cancelled flight, on a realised flight with no actual arrival time (ADR-0012) and on a flight whose timestamps are suspect (ADR-0015), never zero. |
| `late30_arr` | float32 | flag | sum | TARGET. 1 when the arrival delay exceeds 30 minutes, ANAC's own second band. |
| `arr_delay_min` | float32 | minutes | mean | TARGET, regression. Signed arrival delay in minutes, actual minus scheduled, early arrivals negative (ADR-0008). Suspect timestamps are already out (ADR-0015); the symmetric outlier threshold of ADR-0015 is not applied here, because trimming a regression target is the consumer's decision. |
| `late15_dep` | float32 | flag | sum | TARGET. 1 when the departure delay exceeds 15 minutes. |
| `cancelled` | int8 | flag | sum | TARGET. 1 when the flight was cancelled. Defined on every row, because the table is the SCHEDULED universe, not the realised one: this is the only target with no ADR-0012 exclusion. |
