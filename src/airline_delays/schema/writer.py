"""The one way a stage writes a table of the registry: arranged, checked, then stored.

`write_table` takes a frame and `copy_query` a DuckDB query, for the staged layer, which is too
large to pass through pandas. Both compare names, order and physical types with the registry and
refuse to write on a difference. `write_intermediate` stores the working tables of `data/derived/`
that the registry does not describe, and refuses the name of one that it does.

`fact` imports this module inside its functions, never at the top: the registry reads the fact
table's column names from `fact` while it loads.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any

from ._column import Column, Layer
from ._tables import PRIMARY_KEYS
from .columns import layer_columns, validate_schema

if TYPE_CHECKING:  # pragma: no cover - typing only
    import pandas as pd
    import pyarrow as pa

#: File names of the registered analysis tables, which `write_intermediate` refuses.
REGISTERED_FILES = frozenset(
    {
        "fact_group_route_month.parquet",
        "city_month.parquet",
        "airline_city_month.parquet",
        "panel_route_month.parquet",
        "article_panel_route_month.parquet",
    }
)


def write_table(frame: pd.DataFrame, path: Path, layer: Layer) -> pd.DataFrame:
    """Write `frame` as the `layer` table at `path`, or raise ``ValueError`` and write nothing.

    The columns take the registered order and the rows the order of the primary key. Names, types
    and the key are then checked; no column is cast to make it fit, except that a midnight
    timestamp becomes the date the registry declares, because pandas has no date type. Returns the
    frame in the order written, so that a CSV of the same table prints the same rows.
    """
    import pyarrow as pa

    columns = layer_columns(layer)
    names, key = [column.name for column in columns], list(PRIMARY_KEYS[layer])
    if set(frame.columns) == set(names):
        frame = frame[names]
        if key:
            frame = frame.sort_values(key, ignore_index=True)
    table = _dates(pa.Table.from_pandas(frame, preserve_index=False), columns)
    _check(table, columns, path)
    if key:
        for name in key:
            if frame[name].isna().any():
                raise ValueError(f"{path.name}: null in the key column {name}")
        copies = int(frame.duplicated(key).sum())
        if copies:
            raise ValueError(f"{path.name}: {copies} rows repeat the primary key {key}")
    _store(table, path)
    return frame


def copy_query(con: Any, select_sql: str, path: Path, layer: Layer, *, row_group_size: int) -> None:
    """Write the result of a DuckDB query as the `layer` table at `path`, after the same check.

    The check reads the query's schema and no row. Only a layer without a primary key may come
    this way, because nothing here sorts.
    """
    if PRIMARY_KEYS[layer]:
        raise ValueError(f"{layer} has a primary key; write it with write_table")
    empty = con.execute(f"SELECT * FROM ({select_sql}) LIMIT 0").to_arrow_table()
    _check(empty, layer_columns(layer), path)
    path.parent.mkdir(parents=True, exist_ok=True)
    con.execute(
        f"COPY ({select_sql}) TO '{path}' "
        f"(FORMAT PARQUET, COMPRESSION zstd, COMPRESSION_LEVEL 9, ROW_GROUP_SIZE {row_group_size})"
    )


def write_intermediate(frame: pd.DataFrame, path: Path) -> None:
    """Store a working table that no registry layer describes (`data/derived/`)."""
    import pyarrow as pa

    if path.name in REGISTERED_FILES:
        raise ValueError(f"{path.name} is a table of the registry; write it with write_table")
    _store(pa.Table.from_pandas(frame, preserve_index=False), path)


def _check(table: pa.Table, columns: list[Column], path: Path) -> None:
    try:
        validate_schema(table, columns)
    except ValueError as exc:
        raise ValueError(f"{path.name} not written: {exc}") from exc


def _dates(table: pa.Table, columns: list[Column]) -> pa.Table:
    """Timestamps narrowed to dates where the registry declares a date; a time of day raises."""
    import pyarrow as pa

    for column in columns:
        index = table.schema.get_field_index(column.name)
        if column.dtype != "date32" or index < 0:
            continue
        if pa.types.is_timestamp(table.schema.field(index).type):
            narrowed = table.column(index).cast(pa.date32())
            table = table.set_column(index, pa.field(column.name, pa.date32()), narrowed)
    return table


def _store(table: pa.Table, path: Path) -> None:
    """Parquet, zstd 9: the storage rule of ADR-0004."""
    import pyarrow.parquet as pq

    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, path, compression="zstd", compression_level=9)
