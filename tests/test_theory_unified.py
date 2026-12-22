"""The game behind chapter 9: every check holds and can fail, the signs are symbolic, the report is fresh."""

from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import pytest
import sympy as sp

from airline_delays.theory import run, unified, unified_report

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "theory"
CHAPTER = ROOT / "docs" / "study" / "09-one-game-for-two-literatures.md"
EXTENSIONS = sorted((ROOT / "docs" / "extensions").glob("[!R]*.md"))
# The extensions derived from the game of chapter 9; the others name no check of it.
GAME_EXTENSIONS = [
    ROOT / "docs" / "extensions" / "efficient-concentration-and-the-toll.md",
    ROOT / "docs" / "extensions" / "internalisation-and-the-level-of-congestion.md",
]


@pytest.fixture(scope="module")
def payload() -> dict[str, Any]:
    return unified_report.build(run.build())


# --------------------------------------------------------------- the checks
class TestChecks:
    @pytest.mark.parametrize("item", unified.CHECKS, ids=lambda item: item.id)
    def test_holds(self, item: unified.Check) -> None:
        assert item.check(), item.statement

    @pytest.mark.parametrize("item", unified.CHECKS, ids=lambda item: item.id)
    def test_rejects_its_control(self, item: unified.Check) -> None:
        assert not item.control(), f"the check cannot fail: it accepts '{item.control_statement}'"

    def test_marks_say_what_the_article_contains(self) -> None:
        assert len({item.id for item in unified.CHECKS}) == len(unified.CHECKS)
        for item in unified.CHECKS:
            if item.mark == unified.FORMALISATION:
                assert re.search(r"Section \d", item.article), item.id
            else:
                assert item.article in {unified.NOT_THERE} or "not adopted" in item.article


# ------------------------------------------- signs, from the symbols' domains
class TestComparativeStatics:
    """No number is substituted here: sympy reads the sign off positive symbols."""

    def test_delay_falls_in_airport_and_rises_in_route_concentration(self) -> None:
        assert sp.factor(sp.diff(unified.delay(), unified.H_a)).is_negative
        assert sp.simplify(sp.diff(unified.delay(), unified.H_r)).is_positive

    def test_the_route_relation_is_linear(self) -> None:
        assert sp.simplify(sp.diff(unified.delay(), unified.H_r, 2)) == 0

    def test_more_response_means_less_delay_on_every_route(self) -> None:
        slope = sp.diff(unified.delay_with_entrant(), unified.x)
        assert sp.factor(slope).is_negative
        assert sp.simplify(sp.diff(slope, unified.H_r)) == 0

    def test_h3_has_no_sign(self) -> None:
        assert unified.scheduling_response()["anticipation"].is_positive is None
        assert unified.route_response().is_positive is None

    def test_the_equilibrium_beats_every_deviation(self) -> None:
        """Against rivals at the equilibrium, profit falls by the square of any deviation."""
        u, step = unified, sp.Symbol("step", real=True)
        flights = u.airport_stage()["F_cournot"] / u.n

        def profit(own: sp.Expr) -> sp.Expr:
            return own * (u.M - (u.beta + u.theta) * (own + (u.n - 1) * flights))

        loss = sp.simplify(profit(flights) - profit(flights + step))
        assert sp.simplify(loss - (u.beta + u.theta) * step**2) == 0


# --------------------------------------------------------------- estimates
class TestEstimates:
    def test_the_published_values_are_the_committed_ones(self, payload: dict[str, Any]) -> None:
        results = json.loads(unified_report.RESULTS.read_text(encoding="utf-8"))
        published = json.loads(
            (ROOT / "src/airline_delays/estimation/published.json").read_text(encoding="utf-8")
        )
        for table, column, rows in (
            ("table3", "2", payload["estimates"]["table3_column_2"]),
            (
                "table4",
                "1",
                [
                    {"variable": name, **cell}
                    for name, cell in payload["estimates"]["table4"]["1"].items()
                ],
            ),
        ):
            for row in rows:
                for source in (results[table]["published"], published[table]):
                    assert row["published_b"] == source["columns"][column]["b"][row["variable"]]

    def test_the_two_signed_hypotheses_and_no_other(self, payload: dict[str, Any]) -> None:
        rows = {r["hypothesis"]: r for r in payload["estimates"]["table3_column_2"]}
        assert rows["H1"]["sign_in_the_game"] == "-" and rows["H1"]["agrees"]
        assert rows["H2"]["sign_in_the_game"] == "+" and rows["H2"]["agrees"]
        assert rows["H3a"]["sign_in_the_game"] is None and rows["H3a"]["agrees"] is None
        assert rows["H3b"]["sign_in_the_game"] is None and rows["H3b"]["agrees"] is None

    def test_table_4_is_asymmetric(self, payload: dict[str, Any]) -> None:
        changes = payload["estimates"]["table4_changes"]
        assert changes["maxcthhi"]["stars_alone"] == "**"
        assert changes["rthhi"]["stars_both"] == "**" and changes["rthhi"]["stars_alone"] == ""
        for row in changes.values():
            assert abs(row["change"]) < max(row["se_both"], row["se_alone"])


# --------------------------------------------------------------- the pages
class TestPages:
    def test_the_chapter_opens_with_its_status(self) -> None:
        opening = " ".join(CHAPTER.read_text(encoding="utf-8").split("\n\n")[1].split())
        for phrase in ("no formal model", "after the estimates", "not a test", "not identified"):
            assert phrase in opening

    @pytest.mark.parametrize("page", EXTENSIONS, ids=lambda page: page.stem)
    def test_an_extension_opens_by_saying_so(self, page: Path) -> None:
        paragraph = page.read_text(encoding="utf-8").split("\n\n")[1]
        assert paragraph.startswith("This page goes beyond the article.")

    def test_every_check_named_in_a_page_exists(self) -> None:
        known = {item.id for item in unified.CHECKS}
        for page in (CHAPTER, *GAME_EXTENSIONS):
            named = re.findall(
                r"`((?:H1|H2|H3a|H3b|S23|S5|X|E1|E2|V)-[a-zA-Z-]+)`",
                page.read_text(encoding="utf-8"),
            )
            assert named, page.name
            assert set(named) <= known, (page.name, set(named) - known)

    def test_the_chapter_quotes_the_json(self, payload: dict[str, Any]) -> None:
        text = CHAPTER.read_text(encoding="utf-8")
        for row in payload["estimates"]["table3_column_2"]:
            line = next(
                ln for ln in text.splitlines() if ln.startswith(f"| `{row['variable']}` | H")
            )
            assert f"{row['published_b']:.4f} [{row['published_se']:.3f}]" in line
            assert f"{row['reestimated_b']:.4f} [{row['reestimated_se']:.3f}]" in line
        for row in payload["estimates"]["table4_changes"].values():
            assert f"{row['alone']:.4f} [{row['se_alone']:.3f}]" in text
            assert f"{row['change']:+.4f}" in text
        shown = payload["illustration"]
        part = shown["extension_efficiency"]["internalisation_part_of_the_cut_two_carriers"]
        assert f"it is {part['added_last']:g} if" in " ".join(text.split())
        assert f"and {part['added_first']:g} if" in " ".join(text.split())
        assert f"{shown['entry']['full_offset_response']:.3f}" in text


# --------------------------------------------------------------- freshness
class TestTheCommittedReportIsNotStale:
    def test_json(self, payload: dict[str, Any]) -> None:
        committed = json.loads((REPORT / "unified.json").read_text(encoding="utf-8"))
        assert json.loads(json.dumps(payload)) == committed, "run `just theory`"

    def test_markdown(self, payload: dict[str, Any]) -> None:
        committed = (REPORT / "unified.md").read_text(encoding="utf-8")
        assert unified_report.write_markdown(payload) == committed, "run `just theory`"

    def test_figure(self, payload: dict[str, Any], tmp_path: Path) -> None:
        unified_report.draw(payload, tmp_path / "figure.svg")
        labels = {
            f"{cell['published_b']:+.4f}{cell['published_stars']}"
            for column in payload["estimates"]["table4"].values()
            for cell in column.values()
            if cell
        }
        for path in (tmp_path / "figure.svg", REPORT / unified_report.FIGURE):
            markup = path.read_text(encoding="utf-8")
            assert ET.fromstring(markup).tag.endswith("svg")
            assert all(label in markup for label in labels), path
