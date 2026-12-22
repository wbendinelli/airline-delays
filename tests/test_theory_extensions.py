"""The three extensions of the game: checks hold and can fail, pages quote the JSON, the report is fresh."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest

from airline_delays.theory import extensions, extensions_report, unified

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "theory"
PAGES = {
    "X1": ROOT / "docs" / "extensions" / "carriers-and-a-fringe.md",
    "X2": ROOT / "docs" / "extensions" / "entry-in-two-stages.md",
    "X3": ROOT / "docs" / "extensions" / "one-toll-a-toll-per-carrier-or-slots.md",
}


@pytest.fixture(scope="module")
def payload() -> dict[str, Any]:
    return extensions_report.build()


def _text(part: str) -> str:
    return PAGES[part].read_text(encoding="utf-8")


def _row(part: str, *cells: str) -> str:
    return next(ln for ln in _text(part).splitlines() if ln.startswith("| " + " | ".join(cells)))


# --------------------------------------------------------------- the checks
class TestChecks:
    @pytest.mark.parametrize("item", extensions.CHECKS, ids=lambda item: item.id)
    def test_holds(self, item: unified.Check) -> None:
        assert item.check(), item.statement

    @pytest.mark.parametrize("item", extensions.CHECKS, ids=lambda item: item.id)
    def test_rejects_its_control(self, item: unified.Check) -> None:
        assert not item.control(), f"the check cannot fail: it accepts '{item.control_statement}'"

    def test_every_check_is_an_extension_with_its_own_name(self) -> None:
        names = [item.id for item in (*unified.CHECKS, *extensions.CHECKS)]
        assert len(set(names)) == len(names)
        assert {item.mark for item in extensions.CHECKS} == {unified.EXTENSION}
        assert {item.article for item in extensions.CHECKS} == {unified.NOT_THERE}


# --------------------------------------------------------------- the pages
class TestPages:
    @pytest.mark.parametrize("part", PAGES)
    def test_a_page_names_the_checks_of_its_part_and_no_other(self, part: str) -> None:
        known = {item.id for item in extensions.CHECKS if item.id.startswith(part)}
        named = set(re.findall(r"`(X\d-[a-z-]+)`", _text(part)))
        assert named == known

    def test_the_fringe_page_quotes_the_json(self, payload: dict[str, Any]) -> None:
        quoted = 0
        for a in (*payload["X1"]["airports"], *payload["X1"]["same_index"]):
            start = f"| {a['carriers']} | {a['refill']:g} | "
            for line in _text("X1").splitlines():
                if line.startswith(start):
                    cells = [float(cell) for cell in line.strip("| ").split("|")][2:]
                    values = [a["F"], a["HHI"], a["internalised_share"]]
                    assert cells == pytest.approx(values, abs=5e-4)
                    quoted += 1
        assert quoted >= 5
        for a in payload["X1"]["merger_of_two_out_of_three"]:
            if a["saving"] == 2:
                line = next(
                    ln
                    for ln in _text("X1").splitlines()
                    if ln.startswith(f"| {a['refill']:g} | {a['F_before']:g} |")
                )
                cells = [float(cell) for cell in line.strip("| ").split("|")][1:]
                keys = ("F_before", "F_after", "HHI_before", "HHI_after")
                assert cells == pytest.approx([a[key] for key in keys], abs=5e-3)

    def test_the_entry_page_quotes_the_json(self, payload: dict[str, Any]) -> None:
        for row in payload["X2"]["entrants"]:
            _row(
                "X2",
                f"{row['strength']:g}",
                f"{row['effort_under_threat']:.2f}",
                f"{row['effort_after_entry']:.2f} |",
            )
        lines = payload["X2"]["thresholds"]
        flat = " ".join(_text("X2").split())
        assert f"are at {lines['entry']:.3f} and {lines['threat']:.3f}" in flat
        assert f"{lines['equal_threat_g']:.2f} in quantities" in flat
        assert f"effort is {payload['X2']['entrants'][0]['effort_alone']:g}." in flat

    def test_the_instruments_page_quotes_the_json(self, payload: dict[str, Any]) -> None:
        shown = payload["X3"]
        for name, share in shown["single_toll_over_damage"].items():
            label = name.replace("two carriers", "two airlines")
            assert float(_row("X3", label).strip("| ").split("|")[1]) == pytest.approx(
                share, abs=5e-4
            )
        named = {
            "none": "untaxed",
            "toll per airline": "toll_by_carrier_or_traded_slots",
            "traded slots": "toll_by_carrier_or_traded_slots",
            "single toll": "single_toll",
            "slots by history, not traded": "slots_by_history_not_traded",
        }
        for label, key in named.items():
            line = next(
                ln
                for ln in _text("X3").splitlines()
                if ln.startswith(f"| {label} |") and ln.count("|") == 6
            )
            _, charge, flights, total, loss = (c.strip() for c in line.strip("| ").split("|"))
            outcome = shown["outcomes"][key]
            assert [float(f) for f in flights.split(",")] == pytest.approx(
                outcome["flights"], abs=5e-3
            )
            assert float(total) == outcome["total"]
            assert float(loss) == pytest.approx(outcome["loss"], abs=5e-3)
            charges = {
                "toll per airline": shown["charges"]["toll_by_carrier"],
                "traded slots": [shown["charges"]["slot_price"]],
                "single toll": [shown["charges"]["single_toll"]],
            }.get(label, [0.0])
            assert [float(c) for c in charge.split(",")] == charges
        assert f"does not: {shown['rent_of_the_slots']:g} in the example" in _text("X3")
        over = shown["leader_and_follower"]["traffic_over_efficient_at_one_half"]
        assert f"{over:g} times the efficient" in _text("X3")


class TestTheIllustrations:
    def test_the_same_rival_moves_punctuality_both_ways(self, payload: dict[str, Any]) -> None:
        signs = [
            (
                row["effort_under_threat"] > row["effort_alone"],
                row["effort_after_entry"] > row["effort_alone"],
            )
            for row in payload["X2"]["entrants"]
        ]
        assert signs == [(True, True), (True, False), (False, False)]

    def test_the_same_index_goes_with_different_traffic(self, payload: dict[str, Any]) -> None:
        one, other = payload["X1"]["same_index"]
        assert one["HHI"] == other["HHI"] and one["F"] < other["F"]


# --------------------------------------------------------------- freshness
class TestTheCommittedReportIsNotStale:
    def test_json(self, payload: dict[str, Any]) -> None:
        committed = json.loads((REPORT / "extensions.json").read_text(encoding="utf-8"))
        assert json.loads(json.dumps(payload)) == committed, "run `just theory`"

    def test_markdown(self, payload: dict[str, Any]) -> None:
        committed = (REPORT / "extensions.md").read_text(encoding="utf-8")
        assert extensions_report.write_markdown(payload) == committed, "run `just theory`"

    @pytest.mark.parametrize("part", PAGES)
    def test_figures(self, part: str, payload: dict[str, Any], tmp_path: Path) -> None:
        extensions_report.DRAW[part](payload, tmp_path / "figure.svg")
        fresh = (tmp_path / "figure.svg").read_text(encoding="utf-8")
        committed = (REPORT / extensions_report.FIGURES[part]).read_text(encoding="utf-8")
        assert set(re.findall(r"<text[^>]*>([^<]+)<", fresh)) == set(
            re.findall(r"<text[^>]*>([^<]+)<", committed)
        ), "run `just theory`"
