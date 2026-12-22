"""Every table is written through the registry, and the committed ones are what it declares."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq
import pytest

from airline_delays import fact as fact_mod
from airline_delays import panel as panel_mod
from airline_delays import schema
from airline_delays.schema import writer
from airline_delays.staging import provenance

ROOT = Path(__file__).resolve().parents[1]
ANALYSIS = ROOT / "data" / "analysis"
TABLES = {
    layer: ROOT / entries[0][1]
    for layer, entries in schema.RESOURCES.items()
    if entries[0][1].endswith(".parquet")
}


class TestTheCommittedTables:
    def test_every_parquet_file_is_covered(self) -> None:
        assert set(TABLES.values()) == set(ANALYSIS.glob("*.parquet"))
        assert {path.name for path in TABLES.values()} == writer.REGISTERED_FILES

    @pytest.mark.parametrize("layer", sorted(TABLES))
    def test_names_order_and_types_are_the_registry(self, layer) -> None:
        schema.validate_schema(pq.read_table(TABLES[layer]), schema.layer_columns(layer))

    @pytest.mark.parametrize("layer", sorted(TABLES))
    def test_the_rows_are_unique_on_the_key_and_in_its_order(self, layer) -> None:
        key = list(schema.PRIMARY_KEYS[layer])
        rows = pq.read_table(TABLES[layer], columns=key).to_pandas()
        assert not rows.isna().any().any()
        assert not rows.duplicated().any()
        assert rows.equals(rows.sort_values(key, ignore_index=True))

    def test_the_csv_copies_have_the_same_columns_and_rows(self) -> None:
        for name in ("panel_route_month", "article_panel_route_month"):
            csv = ANALYSIS / f"{name}.csv.gz"
            table = pq.read_metadata(ANALYSIS / f"{name}.parquet")
            assert list(pd.read_csv(csv, nrows=0).columns) == table.schema.names
            assert provenance.count_rows(csv) == table.num_rows

    def test_the_airline_city_projection_is_a_rebuild_of_the_fact_table(self, tmp_path) -> None:
        """The one projection that needs no file of `data/derived/`, so CI can rebuild it."""
        fact = pd.read_parquet(TABLES["fact"])
        built = fact_mod.slim(fact_mod.add_hub(fact_mod.aggregate(fact, "airline_city_month")))
        written = writer.write_table(built, tmp_path / "t.parquet", "airline_city")
        committed = pd.read_parquet(TABLES["airline_city"])
        pd.testing.assert_frame_equal(written, committed, rtol=1e-6)


class TestTheWriter:
    @pytest.fixture
    def city(self) -> pd.DataFrame:
        return pd.read_parquet(TABLES["city"]).head(50)

    def test_it_restores_the_order_of_columns_and_rows(self, city, tmp_path) -> None:
        shuffled = city[city.columns[::-1]].sample(frac=1.0, random_state=3)
        path = tmp_path / "city.parquet"
        written = schema.write_table(shuffled, path, "city")
        pd.testing.assert_frame_equal(written, city)
        pd.testing.assert_frame_equal(pd.read_parquet(path), city)

    @pytest.mark.parametrize(
        ("change", "message"),
        [
            (lambda t: t.drop(columns="movements"), "missing columns: \\['movements'\\]"),
            (lambda t: t.assign(extra=1), "unregistered columns: \\['extra'\\]"),
            (lambda t: t.astype({"n_groups": "int32"}), "n_groups: registry declares int64"),
            (lambda t: pd.concat([t, t.head(1)]), "1 rows repeat the primary key"),
            (lambda t: t.assign(node=t["node"].where(t.index > 0)), "null in the key column node"),
        ],
    )
    def test_it_refuses_and_writes_nothing(self, city, tmp_path, change, message) -> None:
        path = tmp_path / "city.parquet"
        with pytest.raises(ValueError, match=message):
            schema.write_table(change(city), path, "city")
        assert not path.exists()

    def test_a_query_with_another_schema_is_refused(self, duck, tmp_path) -> None:
        path = tmp_path / "part-0.parquet"
        with pytest.raises(ValueError, match="flight_date"):
            writer.copy_query(duck, "SELECT 1 AS x", path, "staged", row_group_size=1000)
        assert not path.exists()

    def test_a_registered_file_is_not_an_intermediate(self, city, tmp_path) -> None:
        with pytest.raises(ValueError, match="table of the registry"):
            writer.write_intermediate(city, tmp_path / "city_month.parquet")

    def test_no_other_module_writes_parquet(self) -> None:
        pattern = re.compile(r"pq\.write_table|\.to_parquet\(|FORMAT PARQUET|ParquetWriter")
        found = {
            path.relative_to(ROOT).as_posix()
            for path in (ROOT / "src").rglob("*.py")
            if pattern.search(path.read_text(encoding="utf-8"))
        }
        assert found == {"src/airline_delays/schema/writer.py"}


@pytest.fixture(scope="module")
def run(tmp_path_factory, staged_tree, groups_csv, external_dir) -> dict[str, Path]:
    """The fact, projection and panel stages on the fixture, through their own writers."""
    root = tmp_path_factory.mktemp("manifests")
    analysis, derived = root / "analysis", root / "derived"
    fact_mod.build_fact(staged_tree, analysis, derived, groups_path=groups_csv, verbose=False)
    fact_mod.write_projections(analysis, derived)
    panel_mod.build_panel(analysis, derived, external_dir=external_dir)
    return {"analysis": analysis, "derived": derived, "staged": staged_tree}


class TestTheManifests:
    @pytest.mark.parametrize("name", ["manifest.json", "panel_manifest.json"])
    def test_every_file_is_named_hashed_and_counted(self, run, name) -> None:
        manifest = run["analysis"] / name
        document = json.loads(manifest.read_text(encoding="utf-8"))
        assert document["tree_dirty"] in (True, False, None)
        for entry in [*document["inputs"], *document["outputs"]]:
            assert set(entry) == {"path", "bytes", "sha256", "rows"}
            assert not Path(entry["path"]).is_absolute()
        assert provenance.verify_manifest(manifest, *run.values()) == ([], [])

    def test_the_fact_manifest_covers_every_table_of_the_stage(self, run) -> None:
        document = json.loads((run["analysis"] / "manifest.json").read_text(encoding="utf-8"))
        assert [entry["path"] for entry in document["outputs"]] == [
            "fact_group_route_month.parquet",
            "route_month_context.parquet",
            "node_day_hour.parquet",
            "city_month.parquet",
            "airline_city_month.parquet",
        ]
        inputs = {entry["path"] for entry in document["inputs"]}
        assert "data/external/groups.csv" in inputs
        assert len(inputs) == 1 + len(list(run["staged"].glob("year=*/*.parquet")))

    def test_a_changed_file_and_an_absent_one_are_told_apart(self, tmp_path) -> None:
        kept, lost = tmp_path / "kept.csv", tmp_path / "lost.csv"
        for path in (kept, lost):
            path.write_text("a\n1\n", encoding="utf-8")
        manifest = tmp_path / "m.json"
        entries = provenance.describe_files([kept, lost], tmp_path)
        manifest.write_text(json.dumps({"outputs": entries}), encoding="utf-8")
        kept.write_text("a\n1\n2\n", encoding="utf-8")
        lost.unlink()
        wrong, absent = provenance.verify_manifest(manifest, tmp_path)
        assert wrong == [
            "kept.csv: sha256 differs from the manifest",
            "kept.csv: row count differs from the manifest",
        ]
        assert absent == ["lost.csv"]

    def test_the_committed_manifests_agree_with_the_committed_tables(self) -> None:
        """They predate the hashes: rows and sizes are what they carry (the article panel's
        manifest has hashes, checked in `tests/test_article_panel.py`)."""
        fact = json.loads((ANALYSIS / "manifest.json").read_text(encoding="utf-8"))
        assert fact["fact_rows"] == provenance.count_rows(TABLES["fact"])
        panel = json.loads((ANALYSIS / "panel_manifest.json").read_text(encoding="utf-8"))
        shape = pq.read_metadata(TABLES["panel"])
        assert (panel["rows"], panel["columns"]) == (shape.num_rows, shape.num_columns)
        assert panel["parquet_bytes"] == TABLES["panel"].stat().st_size
        assert panel["csv_bytes"] == (ANALYSIS / "panel_route_month.csv.gz").stat().st_size


def test_the_estimate_reports_carry_no_time_of_the_run() -> None:
    folder = ROOT / "reports" / "replication"
    meta = json.loads((folder / "results.json").read_text(encoding="utf-8"))["meta"]
    assert not {"seconds", "generated_at", "date"} & set(meta)
    page = (folder / "tables.md").read_text(encoding="utf-8")
    assert "Generated by `airline-delays estimate` on the article's estimation panel" in page
