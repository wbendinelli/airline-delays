"""The column registry: the single source of truth for every published column.

Rule 5 of the build brief: every column that reaches a public table has an
entry here, and the data dictionary, ``datapackage.json`` and the schema tests
are generated from the registry rather than hand-written.

This module is the registry's one public face: import from here or from
`airline_delays.schema`. The entries are written by table family in the private
modules next to it: `_staged`, `_measures` (the fact table and the city
projections), `_panel` (the reconstruction panel), `_article_panel` and `_ml`.
`_tables` lists the columns of each analysis table, its key and its stored widths.
`_column` holds the record they all use. A new column goes in its family's module.

`aggregation` says what happens to a column when rows are rolled up to a
coarser grain:

``sum``
    Additive across rows (counts, minutes).
``mean``
    Averaged, weighted by the row count of the finer grain.
``recompute``
    Must be recomputed from the flights at the target grain: proportions,
    order statistics and concentration indices. Never averaged.
``none``
    A key or a label; not aggregated at all.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING, Any

from ._article_panel import _ARTICLE_PANEL_SRC, ARTICLE_PANEL, _article_panel_doc
from ._column import Aggregation, Column, Layer, _column
from ._measures import _measure_doc
from ._ml import _ML_SRC, ML, ML_NAMES, _ml_doc, ml_columns
from ._panel import _panel_doc
from ._staged import _DERIVED, STAGED, STAGED_NAMES
from ._tables import AIRLINE_CITY_NAMES, CITY_NAMES, PANEL_NAMES, PRIMARY_KEYS, STORED_DTYPES

if TYPE_CHECKING:  # pragma: no cover - typing only
    import pandas as pd

__all__ = [
    "ARTICLE_PANEL",
    "DTYPE_ALIASES",
    "FACT",
    "ML",
    "ML_NAMES",
    "PRIMARY_KEYS",
    "STAGED",
    "STAGED_NAMES",
    "Aggregation",
    "Column",
    "Layer",
    "build_layer",
    "describe",
    "describe_frame",
    "dtype_matches",
    "fact_columns",
    "get",
    "layer_columns",
    "ml_columns",
    "to_frame",
    "validate_schema",
]

_BY_NAME: dict[str, Column] = {column.name: column for column in STAGED}


def get(name: str) -> Column:
    """Look a staged column up by name."""
    try:
        return _BY_NAME[name]
    except KeyError as exc:  # pragma: no cover - defensive
        raise KeyError(f"{name!r} is not a registered staged column") from exc


def to_frame(columns: list[Column] | None = None) -> pd.DataFrame:
    """The registry as a data frame, one row per column, in declaration order."""
    import pandas as pd

    return pd.DataFrame([column.as_dict() for column in (columns or STAGED)])


DTYPE_ALIASES: dict[str, tuple[str, ...]] = {
    # pandas has no date dtype: a DATE column arrives there as a midnight
    # timestamp, in whichever unit the reader chose. Same logical type.
    "date32": ("date32[day]", "date32", "date", "datetime64"),
    "int8": ("int8", "int08", "tinyint"),
    "int16": ("int16", "smallint"),
    "int32": ("int32", "integer", "int"),
    "int64": ("int64", "bigint"),
    "float32": ("float", "float32", "real"),
    "float64": ("double", "float64"),
    # `category` and `dictionary<...>` are how a *string* column arrives once it
    # has been dictionary-encoded -- which is what the flight-level table does to
    # every label, because ten million repetitions of "MRSP-MRRJ" as Python
    # objects is a gigabyte and as codes is ten megabytes. Same logical type.
    "string": ("string", "large_string", "varchar", "object", "category", "dictionary"),
    "bool": ("bool", "boolean"),
    "timestamp[s]": (
        "timestamp[s]",
        "timestamp[us]",
        "timestamp",
        "datetime64[s]",
        "datetime64[us]",
        "datetime64[ns]",
    ),
}


def _normalise(dtype: str) -> str:
    return str(dtype).strip().lower()


def dtype_matches(declared: str, actual: str) -> bool:
    """True when an observed physical dtype is the declared one or an alias of it.

    An alias matches whole, or as the head of a parametrised type
    (``dictionary<values=string, ...>``, ``timestamp[us, tz=UTC]``). A bare
    prefix is not a match: ``float64`` is not ``float`` and ``int64`` is not
    ``int``, so a column declared 32-bit cannot pass as 64-bit.
    """
    actual_n = _normalise(actual)
    aliases = DTYPE_ALIASES.get(declared, (declared,))
    return any(
        actual_n == alias or actual_n.startswith((f"{alias}[", f"{alias}<")) for alias in aliases
    )


def validate_schema(
    table: Any, columns: list[Column] | None = None, *, strict_dtypes: bool = True
) -> None:
    """Check that `table` carries exactly the registered columns, in order.

    `table` may be a pandas DataFrame, a pyarrow Table or anything exposing a
    ``columns``/``column_names`` sequence and a way to read dtypes. Raises
    ``ValueError`` listing every problem found, so one run reports them all.
    """
    columns = columns or STAGED
    expected = [column.name for column in columns]
    names, dtypes = _schema_of(table)
    problems: list[str] = []
    missing = [name for name in expected if name not in names]
    extra = [name for name in names if name not in expected]
    if missing:
        problems.append(f"missing columns: {missing}")
    if extra:
        problems.append(f"unregistered columns: {extra}")
    if not missing and not extra and names != expected:
        problems.append(f"column order differs: expected {expected}, got {names}")
    if strict_dtypes:
        for column in columns:
            if column.name in dtypes and not dtype_matches(column.dtype, dtypes[column.name]):
                problems.append(
                    f"{column.name}: registry declares {column.dtype}, table has {dtypes[column.name]}"
                )
    if problems:
        raise ValueError("schema does not match the registry:\n  " + "\n  ".join(problems))


def _schema_of(table: Any) -> tuple[list[str], dict[str, str]]:
    """Names and dtypes of a pandas DataFrame or a pyarrow Table."""
    if hasattr(table, "column_names") and hasattr(table, "schema"):  # pyarrow.Table
        names = list(table.column_names)
        return names, {name: str(table.schema.field(name).type) for name in names}
    if hasattr(table, "dtypes") and hasattr(table, "columns"):  # pandas.DataFrame
        names = [str(name) for name in table.columns]
        return names, {name: str(table.dtypes[name]) for name in names}
    names = [str(name) for name in getattr(table, "columns", [])]
    return names, {}


_ANALYSIS = "derived in airline_delays.fact from data/staged"

_PANEL_SRC = "derived in airline_delays.panel from the fact table"

_EXTERNAL = "data/external"


def _resolver(layer: Layer):
    """The definition resolver of one layer."""
    if layer == "ml":
        return _ml_doc
    if layer == "article_panel":
        return _article_panel_doc
    if layer in {"panel", "city", "airline_city"}:
        return _panel_doc
    return _measure_doc


def build_layer(names: list[str], layer: Layer, source: str) -> list[Column]:
    """Registry entries for one table, in the table's own column order."""
    return [_entry(name, layer, source) for name in names]


def _entry(name: str, layer: Layer, source: str) -> Column:
    """One entry: the definition of the name, with the type this layer stores it in."""
    column = _column(name, _resolver(layer)(name), layer, source)
    stored = STORED_DTYPES.get(layer, {}).get(name)
    return replace(column, dtype=stored) if stored else column


def fact_columns() -> list[Column]:
    """Registry entries for `data/analysis/fact_group_route_month.parquet`."""

    from airline_delays import fact

    names = [*fact.FACT_KEYS, *fact.fact_measures(), "is_entry", "is_exit"]
    return build_layer(names, "fact", _ANALYSIS)


FACT: list[Column] = fact_columns()


def layer_columns(layer: Layer) -> list[Column]:
    """Every column of one table, in the order the table stores them."""
    declared: dict[Layer, list[Column]] = {
        "staged": STAGED,
        "fact": FACT,
        "article_panel": ARTICLE_PANEL,
        "ml": ML,
    }
    if layer in declared:
        return list(declared[layer])
    names: dict[Layer, tuple[str, ...]] = {
        "city": CITY_NAMES,
        "airline_city": AIRLINE_CITY_NAMES,
        "panel": PANEL_NAMES,
    }
    return build_layer(list(names[layer]), layer, _PANEL_SRC)


def describe(name: str, layer: Layer = "panel") -> Column:
    """The registry entry a table column would get, resolved by name and layer."""
    source = {
        "staged": _DERIVED,
        "fact": _ANALYSIS,
        "ml": _ML_SRC,
        "article_panel": _ARTICLE_PANEL_SRC,
    }.get(layer, _PANEL_SRC)
    if layer == "staged":
        return get(name)
    return _entry(name, layer, source)


def describe_frame(frame: Any, layer: Layer, source: str | None = None) -> list[Column]:
    """Registry entries for every column of a built table, in its own order.

    This is how the panel, the city tables and the dictionary stay in step with
    the code that builds them: the names come from the table, the definitions
    from this module, and `tests/test_schema.py` fails if any name has none.
    """
    names, _ = _schema_of(frame)
    chosen = source or {
        "fact": _ANALYSIS,
        "staged": _DERIVED,
        "ml": _ML_SRC,
        "article_panel": _ARTICLE_PANEL_SRC,
    }.get(layer, _PANEL_SRC)
    return [_entry(name, layer, chosen) for name in names]
