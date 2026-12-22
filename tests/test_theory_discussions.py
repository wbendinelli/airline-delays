"""The three discussions of the game: checks hold and can fail, the appendix quotes the JSON, the report is fresh."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest

from airline_delays.theory import discussions, discussions_report, extensions, unified

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "theory"
PAGE = ROOT / "docs" / "study" / "appendix-g-three-discussions.md"
NOTE = ROOT / "docs" / "notes" / "discussions-2026-12-22.md"
#: The tables of the report that the appendix carries, line for line.
QUOTED = {
    "D1": ("three_carriers_at_the_airport", "two_carriers_and_the_exit"),
    "D4": ("an_early_flight_is_credited", "no_credit_beyond_on_time"),
    "D5": ("route", "airport"),
}
NAME = re.compile(r"`(D\d-[a-z-]+)`")


@pytest.fixture(scope="module")
def payload() -> dict[str, Any]:
    return discussions_report.build()


# --------------------------------------------------------------- the checks
class TestChecks:
    @pytest.mark.parametrize("item", discussions.CHECKS, ids=lambda item: item.id)
    def test_holds(self, item: unified.Check) -> None:
        assert item.check(), item.statement

    @pytest.mark.parametrize("item", discussions.CHECKS, ids=lambda item: item.id)
    def test_rejects_its_control(self, item: unified.Check) -> None:
        assert not item.control(), f"the check cannot fail: it accepts '{item.control_statement}'"

    def test_every_check_is_an_extension_with_its_own_name(self) -> None:
        names = [item.id for item in (*unified.CHECKS, *extensions.CHECKS, *discussions.CHECKS)]
        assert len(set(names)) == len(names)
        assert {item.mark for item in discussions.CHECKS} == {unified.EXTENSION}
        assert {item.article for item in discussions.CHECKS} == {unified.NOT_THERE}

    def test_no_assumption_shares_a_name(self) -> None:
        modules = (unified, extensions, discussions)
        names = [item.id for module in modules for item in module.ASSUMPTIONS]
        assert len(set(names)) == len(names)

    def test_a_named_airport_agrees_with_the_one_solved_by_its_moments(self) -> None:
        general = discussions.unequal_airport()
        for count in (2, 3, 4):
            named = discussions.carriers_by_name(count)
            at = {unified.n: count, discussions.G_2: named["G_2"]}
            assert unified._equal(named["F"], general["F"].subs(at))
            assert unified._equal(named["HHI"], general["HHI"].subs(at))


# --------------------------------------------------------------- the pages
class TestPages:
    def test_the_appendix_names_every_check_and_no_other(self) -> None:
        known = {item.id for item in discussions.CHECKS}
        assert set(NAME.findall(PAGE.read_text(encoding="utf-8"))) == known

    def test_the_record_says_where_every_check_comes_from(self) -> None:
        known = {item.id for item in discussions.CHECKS}
        assert set(NAME.findall(NOTE.read_text(encoding="utf-8"))) == known

    @pytest.mark.parametrize(
        ("part", "key"), [(part, key) for part, keys in QUOTED.items() for key in keys]
    )
    def test_the_appendix_carries_the_tables_of_the_report(
        self, part: str, key: str, payload: dict[str, Any]
    ) -> None:
        page = PAGE.read_text(encoding="utf-8").splitlines()
        for line in discussions_report.tables(payload[part])[key]:
            assert line in page, f"`{part}.{key}`: the appendix lacks the row {line!r}"

    def test_the_appendix_embeds_the_three_figures(self) -> None:
        text = PAGE.read_text(encoding="utf-8")
        for figure in discussions_report.FIGURES.values():
            assert f"(../../reports/theory/{figure})" in text


class TestTheIllustrations:
    def test_the_index_rises_and_traffic_does_not_move(self, payload: dict[str, Any]) -> None:
        rows = payload["D1"]["three_carriers_at_the_airport"]
        assert len({row["congestion_delay"] for row in rows}) == 1
        for key in ("HHI", "understated_by"):
            assert [row[key] for row in rows] == sorted({row[key] for row in rows})

    def test_exit_by_inequality_never_lowers_traffic(self, payload: dict[str, Any]) -> None:
        traffic = [row["traffic"] for row in payload["D1"]["two_carriers_and_the_exit"]]
        assert traffic == sorted(traffic)
        assert min(traffic) > payload["D1"]["traffic_of_the_game_with_one_carrier"]

    def test_the_published_time_absorbs_the_middle_band(self, payload: dict[str, Any]) -> None:
        rows = payload["D4"]["no_credit_beyond_on_time"]
        assert [row["region"] for row in rows] == sorted(
            (row["region"] for row in rows),
            key=("effort alone", "published time", "both delays").index,
        )
        for row in rows:
            if row["region"] == "published time":
                assert row["measured_delay"] == 0
                assert row["time_lost"] == pytest.approx(row["buffer"], abs=1e-6)

    def test_patience_steepens_only_where_carriers_are_many(self, payload: dict[str, Any]) -> None:
        regions = {
            row["carriers"]: row["below_the_joint_optimum"] for row in payload["D5"]["airport"]
        }
        assert {regions[2], regions[3]} == {"flatter at any patience"}
        assert {regions[4], regions[5]} == {"steeper, then flatter"}
        assert {regions[6], regions[7], regions[8]} == {"steeper at any patience"}
        assert payload["D5"]["route"][-1]["share_of_the_one_period_slope"] == 0


# --------------------------------------------------------------- freshness
class TestTheCommittedReportIsNotStale:
    def test_json(self, payload: dict[str, Any]) -> None:
        committed = json.loads((REPORT / "discussions.json").read_text(encoding="utf-8"))
        assert json.loads(json.dumps(payload)) == committed, "run `just theory`"

    def test_markdown(self, payload: dict[str, Any]) -> None:
        committed = (REPORT / "discussions.md").read_text(encoding="utf-8")
        assert discussions_report.write_markdown(payload) == committed, "run `just theory`"

    @pytest.mark.parametrize("part", discussions_report.FIGURES)
    def test_figures(self, part: str, payload: dict[str, Any], tmp_path: Path) -> None:
        discussions_report.DRAW[part](payload, tmp_path / "figure.svg")
        fresh = (tmp_path / "figure.svg").read_text(encoding="utf-8")
        committed = (REPORT / discussions_report.FIGURES[part]).read_text(encoding="utf-8")
        assert set(re.findall(r"<text[^>]*>([^<]+)<", fresh)) == set(
            re.findall(r"<text[^>]*>([^<]+)<", committed)
        ), "run `just theory`"
