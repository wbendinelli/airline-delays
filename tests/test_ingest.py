"""Layout description, discovery patterns, manifest bookkeeping and the fetch check.

Nothing here touches the network: `list_year` is exercised through its parser
and its fallback, not through a request, and `fetch` runs against a stubbed
listing and a stubbed download in a temporary folder.
"""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest
from typer.testing import CliRunner

from airline_delays import ingest
from airline_delays.cli import app
from airline_delays.ingest import download


class TestLayouts:
    def test_every_year_2000_2013_has_a_layout(self) -> None:
        for year in range(2000, 2014):
            assert ingest.layout_for(year).name in {"legacy_12col", "wide_20col"}

    def test_the_two_layouts_split_at_2010(self) -> None:
        assert ingest.layout_for(2009) is ingest.LAYOUT_LEGACY
        assert ingest.layout_for(2010) is ingest.LAYOUT_2010

    def test_unknown_year_raises(self) -> None:
        with pytest.raises(ValueError, match="no known raw layout"):
            ingest.layout_for(1999)

    def test_declared_column_counts_match_the_declared_columns(self) -> None:
        for layout in ingest.LAYOUTS:
            assert len(layout.columns) == layout.n_columns

    def test_legacy_keeps_the_source_typo(self) -> None:
        # "Aeródromoo" with two o's is what ANAC publishes; renaming it here
        # would hide the fact that the file is what it is.
        assert "ICAO Aeródromoo Destino" in ingest.LAYOUT_LEGACY.columns

    def test_only_the_legacy_layout_carries_the_cause_as_a_code(self) -> None:
        assert ingest.LAYOUT_LEGACY.cause_is_code
        assert not ingest.LAYOUT_2010.cause_is_code


class TestMeasuredAgainstDeclared:
    """The layout constants must describe the real fixture bytes."""

    @pytest.mark.parametrize("year", [2002, 2012])
    def test_measured_layout_matches_the_declaration(self, request, year: int) -> None:
        path: Path = request.getfixturevalue(f"raw_{year}")
        measured = ingest.inspect_file(path)
        declared = ingest.layout_for(year)
        assert measured["separator"] == declared.separator
        assert measured["encoding"] == declared.encoding
        assert measured["n_columns"] == declared.n_columns
        assert measured["line_ending"] == declared.line_ending
        assert not measured["has_quotes"]

    def test_the_two_layouts_differ_in_line_ending(self, raw_2002: Path, raw_2012: Path) -> None:
        # Measured on the bytes of the files this test reads, not assumed: the
        # legacy files are CRLF and the 2010-2013 files are LF. Declaring CRLF
        # for both was wrong.
        assert ingest.LAYOUT_LEGACY.line_ending == "crlf"
        assert ingest.LAYOUT_2010.line_ending == "lf"
        assert b"\r\n" in raw_2002.read_bytes()
        assert b"\r\n" not in raw_2012.read_bytes()


class TestFixtureBytes:
    """The fixtures must reach the test as bytes, not as git's idea of them.

    `tests/fixtures/vra_raw_sample_*.csv` are cut byte for byte from the
    published ANAC files precisely so that `src/airline_delays/ingest/layouts.py`'s declared layout is
    checked against a real file. A `text`/`eol` attribute in `.gitattributes`
    rewrites line endings on checkout, which silently turns the 2002 sample
    into an LF file in every fresh clone and makes
    `TestMeasuredAgainstDeclared` fail there while passing in the author's tree
    (audit 2026-09-05, B-1). These two tests exist to name that cause instead
    of letting the failure look like a bug in the layout constants.
    """

    NORMALISED = (
        "{path} arrived with {found} line endings but the layout declares "
        "{declared}: git normalised the fixture. `.gitattributes` must keep "
        "`tests/fixtures/vra_raw_sample_*.csv -text` so these bytes survive "
        "checkout."
    )

    @pytest.mark.parametrize("year", [2002, 2012])
    def test_the_fixture_is_not_eol_normalised(self, request, year: int) -> None:
        path: Path = request.getfixturevalue(f"raw_{year}")
        declared = ingest.layout_for(year).line_ending
        found = "crlf" if b"\r\n" in path.read_bytes() else "lf"
        assert found == declared, self.NORMALISED.format(
            path=path.name, found=found, declared=declared
        )

    def test_gitattributes_exempts_the_raw_fixtures_from_eol_normalisation(self) -> None:
        rule = "tests/fixtures/vra_raw_sample_*.csv -text"
        attributes = Path(__file__).resolve().parents[1] / ".gitattributes"
        assert rule in attributes.read_text(encoding="utf-8").splitlines(), (
            f"`.gitattributes` no longer carries `{rule}`; without it the "
            "`*.csv text eol=lf` rule above rewrites the 2002 sample's CRLF on "
            "checkout and every fresh clone fails TestMeasuredAgainstDeclared."
        )

    @pytest.mark.parametrize("year", [2002, 2012])
    def test_header_reads_back_as_the_declared_columns(self, request, year: int) -> None:
        path: Path = request.getfixturevalue(f"raw_{year}")
        assert (
            tuple(ingest.read_header(path, ingest.layout_for(year)))
            == ingest.layout_for(year).columns
        )

    def test_every_data_row_has_the_declared_field_count(
        self, raw_2002: Path, raw_2012: Path
    ) -> None:
        for path, year in ((raw_2002, 2002), (raw_2012, 2012)):
            measured = ingest.inspect_file(path)
            expected = ingest.layout_for(year).n_columns
            assert set(measured["field_count_histogram"]) == {expected}, measured[
                "field_count_histogram"
            ]


class TestNaming:
    def test_the_two_known_name_patterns(self) -> None:
        assert ingest.expected_names(2007)[0] == "VRA_20071.csv"
        assert ingest.expected_names(2007)[11] == "VRA_200712.csv"
        assert ingest.expected_names(2012)[0] == "VRA_2012_01.csv"
        assert ingest.expected_names(2012)[11] == "VRA_2012_12.csv"

    def test_the_month_pattern_reads_both_shapes(self) -> None:
        assert download._MONTH_RE.search("VRA_20071.csv").groups() == ("2007", "1")
        assert download._MONTH_RE.search("VRA_2012_01.csv").groups() == ("2012", "01")

    def test_the_listing_parser_finds_hrefs(self) -> None:
        html = (
            '<pre><A HREF="/siros/registros/diversos/vra/">[To Parent Directory]</A><br>'
            '<A HREF="/siros/registros/diversos/vra/2007/VRA_20071.csv">VRA_20071.csv</A><br>'
            '<A HREF="/siros/registros/diversos/vra/2007/VRA_200710.csv">VRA_200710.csv</A></pre>'
        )
        names = sorted(Path(href).name for href in download._HREF_RE.findall(html))
        assert names == ["VRA_20071.csv", "VRA_200710.csv"]
        # The parent-directory link must not be mistaken for a data file.
        assert all(name.endswith(".csv") for name in names)


class TestManifest:
    def test_round_trip(self, tmp_path: Path) -> None:
        path = tmp_path / "manifest.json"
        manifest = ingest.Manifest(path=path)
        manifest.entries["data/raw/vra/2002/VRA_20021.csv"] = ingest.ManifestEntry(
            url="https://example.invalid/VRA_20021.csv",
            file="data/raw/vra/2002/VRA_20021.csv",
            bytes=123,
            sha256="0" * 64,
            retrieved_at="2026-09-05T00:00:00+00:00",
            http_status=200,
            year=2002,
            month=1,
        )
        manifest.save()
        document = json.loads(path.read_text(encoding="utf-8"))
        assert document["n_files"] == 1
        assert document["total_bytes"] == 123
        assert set(document["files"][0]) >= {
            "url",
            "file",
            "bytes",
            "sha256",
            "retrieved_at",
            "http_status",
        }
        assert ingest.Manifest.load(path).entries.keys() == manifest.entries.keys()

    def test_sha256_of_a_known_string(self, tmp_path: Path) -> None:
        path = tmp_path / "x.txt"
        path.write_bytes(b"abc")
        assert ingest.sha256_file(path) == (
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        )


class TestFetchAgainstTheManifest:
    """`airline-delays fetch` checks a download against the manifest and does not rewrite it."""

    NAMES = ("VRA_20021.csv", "VRA_20022.csv", "VRA_20023.csv")

    @pytest.fixture
    def server(self, monkeypatch: pytest.MonkeyPatch) -> dict[str, bytes]:
        """What ANAC serves in the test: file name -> bytes, editable by each test."""
        served = {name: f"{name}\r\n".encode() for name in self.NAMES}

        def list_year(year: int, session: object = None) -> list[ingest.RemoteFile]:
            return [
                ingest.RemoteFile(year, month, name, f"https://example.invalid/{name}")
                for month, name in enumerate(served, start=1)
            ]

        def fake_download(url: str, target: Path, session: object) -> tuple[int, int]:
            target.parent.mkdir(parents=True, exist_ok=True)
            return 200, target.write_bytes(served[url.rsplit("/", 1)[1]])

        monkeypatch.setattr(download, "_session", lambda: None)
        monkeypatch.setattr(download, "list_year", list_year)
        monkeypatch.setattr(download, "_download", fake_download)
        monkeypatch.setattr(download.time, "sleep", lambda seconds: None)
        return served

    @staticmethod
    def run(raw_dir: Path, *options: str):
        window = ["--from", "2002", "--to", "2002", "--raw-dir", str(raw_dir)]
        return CliRunner().invoke(app, ["fetch", *window, *options])

    @pytest.fixture
    def clone(self, tmp_path: Path, server: dict[str, bytes]) -> Path:
        """A raw folder as a clean clone has it: the manifest and no CSV."""
        assert self.run(tmp_path).exit_code == 0
        for path in tmp_path.glob("vra/*/*"):
            path.unlink()
        # An old stamp, so that a rewrite within the same second still shows.
        manifest = tmp_path / "manifest.json"
        document = json.loads(manifest.read_text(encoding="utf-8"))
        document["generated_at"] = "2026-09-05T00:00:00+00:00"
        for entry in document["files"]:
            entry["retrieved_at"] = "2026-09-05T00:00:00+00:00"
        manifest.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
        return tmp_path

    @staticmethod
    def entries(raw_dir: Path) -> dict[str, dict]:
        document = json.loads((raw_dir / "manifest.json").read_text(encoding="utf-8"))
        return {Path(entry["file"]).name: entry for entry in document["files"]}

    def test_a_file_with_no_entry_is_recorded(
        self, tmp_path: Path, server: dict[str, bytes]
    ) -> None:
        assert self.run(tmp_path).exit_code == 0
        entries = self.entries(tmp_path)
        assert list(entries) == list(self.NAMES)
        for name, entry in entries.items():
            path = tmp_path / "vra" / "2002" / name
            assert path.read_bytes() == server[name]
            assert (entry["bytes"], entry["sha256"]) == (
                len(server[name]),
                ingest.sha256_file(path),
            )

    @pytest.mark.parametrize("options", [(), ("--force",), ("--force", "--update-manifest")])
    def test_a_match_leaves_the_manifest_byte_identical(
        self, clone: Path, options: tuple[str, ...]
    ) -> None:
        before = (clone / "manifest.json").read_bytes()
        result = self.run(clone, *options)
        assert result.exit_code == 0, result.output
        assert (clone / "manifest.json").read_bytes() == before
        assert sorted(p.name for p in clone.glob("vra/2002/*")) == list(self.NAMES)

    @pytest.mark.parametrize("changed", [b"VRA_20022.csV\r\n", b"longer than it was\r\n"])
    def test_a_mismatch_fails_keeps_the_entry_and_goes_on(
        self, clone: Path, server: dict[str, bytes], changed: bytes
    ) -> None:
        before = (clone / "manifest.json").read_bytes()
        expected = self.entries(clone)["VRA_20022.csv"]
        server["VRA_20022.csv"] = changed
        result = self.run(clone)
        assert result.exit_code == 1
        assert (clone / "manifest.json").read_bytes() == before
        year = clone / "vra" / "2002"
        assert sorted(p.name for p in year.iterdir()) == [
            "VRA_20021.csv",
            "VRA_20022.csv.new",
            "VRA_20023.csv",
        ]
        found = ingest.sha256_file(year / "VRA_20022.csv.new")
        assert "FAIL VRA_20022.csv" in result.output
        assert f"expected {expected['bytes']:,} B, sha256 {expected['sha256']}" in result.output
        assert f"found    {len(changed):,} B, sha256 {found}" in result.output

    def test_a_mismatch_does_not_replace_a_good_copy_on_disk(
        self, clone: Path, server: dict[str, bytes]
    ) -> None:
        assert self.run(clone).exit_code == 0
        good = clone / "vra" / "2002" / "VRA_20022.csv"
        before = good.read_bytes()
        server[good.name] = b"changed upstream\r\n"
        assert self.run(clone, "--force").exit_code == 1
        assert good.read_bytes() == before

    def test_the_flag_records_the_download_that_differs(
        self, clone: Path, server: dict[str, bytes]
    ) -> None:
        before = self.entries(clone)
        server["VRA_20022.csv"] = b"changed upstream\r\n"
        assert self.run(clone).exit_code == 1
        assert self.run(clone, "--update-manifest").exit_code == 0
        after = self.entries(clone)
        path = clone / "vra" / "2002" / "VRA_20022.csv"
        assert path.read_bytes() == server[path.name]
        assert after[path.name]["sha256"] == ingest.sha256_file(path)
        assert after[path.name]["bytes"] == len(server[path.name])
        assert not path.with_name("VRA_20022.csv.new").exists()
        # Only the file that differed is recorded again.
        assert {n: e for n, e in after.items() if n != path.name} == {
            n: e for n, e in before.items() if n != path.name
        }
        assert self.run(clone).exit_code == 0

    def test_the_library_raises_after_the_last_file(
        self, clone: Path, server: dict[str, bytes]
    ) -> None:
        server["VRA_20021.csv"] = b"changed upstream\r\n"
        lines: list[str] = []
        with pytest.raises(ingest.ManifestMismatchError) as caught:
            lines.extend(ingest.fetch(clone, years=(2002,)))
        assert caught.value.differing == ["data/raw/vra/2002/VRA_20021.csv"]
        assert caught.value.missing == []
        assert any(line.startswith("  ok   VRA_20023.csv") for line in lines)

    @pytest.mark.parametrize("options", [(), ("--update-manifest",)])
    def test_a_file_the_server_no_longer_lists_fails_and_keeps_its_entry(
        self, clone: Path, server: dict[str, bytes], options: tuple[str, ...]
    ) -> None:
        before = (clone / "manifest.json").read_bytes()
        del server["VRA_20022.csv"]
        result = self.run(clone, *options)
        assert result.exit_code == 1
        assert "FAIL VRA_20022.csv" in result.output
        assert (clone / "manifest.json").read_bytes() == before
        assert sorted(p.name for p in clone.glob("vra/2002/*")) == [
            "VRA_20021.csv",
            "VRA_20023.csv",
        ]

    def test_an_empty_listing_is_not_a_verified_download(
        self, clone: Path, server: dict[str, bytes]
    ) -> None:
        server.clear()
        with pytest.raises(ingest.ManifestMismatchError) as caught:
            list(ingest.fetch(clone, years=(2002,)))
        assert [Path(file).name for file in caught.value.missing] == list(self.NAMES)

    def test_a_good_copy_on_disk_stands_in_for_the_listing_unless_forced(
        self, clone: Path, server: dict[str, bytes]
    ) -> None:
        assert self.run(clone).exit_code == 0
        del server["VRA_20022.csv"]
        assert self.run(clone).exit_code == 0
        assert self.run(clone, "--force").exit_code == 1
        assert (clone / "vra" / "2002" / "VRA_20022.csv").exists()

    def test_a_year_outside_the_window_is_not_reported(
        self, clone: Path, server: dict[str, bytes]
    ) -> None:
        manifest = ingest.Manifest.load(clone / "manifest.json")
        entry = next(iter(manifest.entries.values()))
        other = "data/raw/vra/2003/VRA_20031.csv"
        manifest.entries[other] = replace(entry, file=other, year=2003)
        manifest.save()
        assert self.run(clone).exit_code == 0
