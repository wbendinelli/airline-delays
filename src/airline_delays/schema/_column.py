"""One registry entry, and the definition record the table families are written in."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Literal

Aggregation = Literal["sum", "mean", "recompute", "none"]

Layer = Literal["staged", "fact", "city", "airline_city", "panel", "article_panel", "derived", "ml"]


@dataclass(frozen=True)
class Column:
    """One column of one layer, with everything needed to document and test it."""

    name: str
    dtype: str
    unit: str
    definition_en: str
    source: str
    layer: Layer
    aggregation: Aggregation
    public: bool

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class _Doc:
    dtype: str
    unit: str
    en: str
    aggregation: Aggregation


def _column(name: str, doc: _Doc, layer: Layer, source: str, public: bool = True) -> Column:
    return Column(
        name=name,
        dtype=doc.dtype,
        unit=doc.unit,
        definition_en=doc.en,
        source=source,
        layer=layer,
        aggregation=doc.aggregation,
        public=public,
    )
