"""Answers to a carrier that leaves: gate 0, the kept policies, and the report against its JSON."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from airline_delays.theory import learning, punishment, punishment_report
from airline_delays.theory.unified import f_i

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "theory"
APPENDIX = ROOT / "docs" / "study" / "appendix-g-discussions-of-the-game.md"
DECISIONS = ROOT / "DECISIONS.md"
NOTE = ROOT / punishment_report.NOTE
#: Cells whose first runs are made again, short enough for CI.
AGAIN = ((2, 0.0, 0.15, 4.0), (2, 0.5, 0.25, 4.0), (2, 0.95, 0.15, 4.0))
KEPT = 4


@pytest.fixture(scope="module")
def payload() -> dict[str, Any]:
    path = REPORT / "punishment.json"
    if not path.exists():
        pytest.skip("the grid has not run")
    return json.loads(path.read_text(encoding="utf-8"))


# ----------------------------------------------------------------------- gate 0
def _earns(own: float, rivals: float) -> float:
    """The profit from its formula, with none of the arrays of the module."""
    expr = learning.stage_profit().subs(learning.PARAMETERS)
    rival = next(iter(expr.free_symbols - {f_i}))
    return float(expr.subs({f_i: own, rival: rivals}))


@pytest.mark.parametrize("carriers", learning.CARRIERS)
def test_answer_once_and_come_back(carriers: int) -> None:
    flights = learning.grid(carriers).flights.tolist()
    level, others = learning.levels(carriers), carriers - 1
    low = min(flights, key=lambda x: abs(x - level.joint / carriers))
    high = min(flights, key=lambda x: abs(x - level.cournot / carriers))
    best = max(flights, key=lambda x: _earns(x, others * low))
    kept, fought = _earns(low, others * low), _earns(high, others * high)
    cost = (fought - kept) / (_earns(best, others * low) - kept)
    found = punishment.deviations(punishment.answer_once(carriers))
    assert len(found) == carriers
    for item in found:
        assert item.kind == punishment.READ
        assert item.back == 2
        assert item.s == pytest.approx((high - low) / (best - low), abs=1e-12)
        for value, discount in zip(item.r, punishment.DISCOUNTS, strict=True):
            assert value == pytest.approx(1 + discount * cost, abs=1e-12)


@pytest.mark.parametrize("carriers", learning.CARRIERS)
def test_never_answer(carriers: int) -> None:
    found = punishment.deviations(punishment.never_answer(carriers))
    assert [item.kind for item in found] == [punishment.READ] * carriers
    assert all(item.s == 0 and set(item.r) == {1.0} for item in found)


@pytest.mark.parametrize("carriers", learning.CARRIERS)
def test_nothing_to_leave(carriers: int) -> None:
    found = punishment.deviations(punishment.nothing_to_leave(carriers))
    assert [item.kind for item in found] == [punishment.NO_REASON] * carriers


@pytest.mark.parametrize("carriers", learning.CARRIERS)
def test_gate_0_passes(carriers: int) -> None:
    assert punishment.gate_0(carriers)["passes"]


# ------------------------------------------------------------------ the reading
@pytest.mark.parametrize("carriers", learning.CARRIERS)
def test_the_two_paths_are_those_of_plain_loops(carriers: int) -> None:
    """Random policies, read by the module and by loops over tuples of actions."""
    size, game, gen = learning.LEVELS, learning.grid(carriers), np.random.default_rng(5)
    flights, seen = game.flights.tolist(), set()

    def place(actions: list[int]) -> int:
        return int(np.ravel_multi_index(actions, (size,) * carriers))

    for _ in range(20):
        greedy = gen.integers(size, size=(carriers, size**carriers))
        start = int(gen.integers(size**carriers))
        found = punishment.deviations(punishment.Policies(carriers, greedy, start, first=3))
        for i, item in enumerate(found):
            usual = [[int(x) for x in greedy[:, start]]]
            rivals = sum(flights[x] for x in usual[0]) - flights[usual[0][i]]
            best = max(range(size), key=lambda x: _quick(flights[x], rivals))
            kind = punishment.READ if best > usual[0][i] else punishment.FEWER
            assert item.kind == (punishment.NO_REASON if best == usual[0][i] else kind)
            seen.add(item.kind)
            if item.kind != punishment.READ:
                continue
            moved = [[best if j == i else x for j, x in enumerate(usual[0])]]
            for path in (usual, moved):
                while len(path) < punishment.HORIZON:
                    path.append([int(x) for x in greedy[:, place(path[-1])]])
            others = [j for j in range(carriers) if j != i]
            added = [flights[moved[1][j]] - flights[usual[1][j]] for j in others]
            left = flights[best] - flights[usual[0][i]]
            assert item.s == pytest.approx(sum(added) / len(others) / left, abs=1e-12)
            gains = [
                _quick(flights[a[i]], sum(flights[a[j]] for j in others))
                - _quick(flights[b[i]], sum(flights[b[j]] for j in others))
                for a, b in zip(moved, usual, strict=True)
            ]
            for value, delta in zip(item.r, punishment.DISCOUNTS, strict=True):
                known = sum(delta**t * gain for t, gain in enumerate(gains)) / gains[0]
                assert value == pytest.approx(known, rel=1e-9, abs=1e-9)
            assert item.all_first == all(moved[1][j] == 3 for j in others)
            assert item.any_first == any(moved[1][j] == 3 for j in others)
    assert punishment.READ in seen


def _quick(own: float, rivals: float) -> float:
    given = {str(key): float(value) for key, value in learning.PARAMETERS.items()}
    return own * (given["M"] - (given["beta"] + given["theta"]) * (own + rivals))


def test_the_cycle_leaves_out_the_way_to_it() -> None:
    assert punishment.cycle([1, 2, 3, 2], 0) == {2, 3}
    assert punishment.cycle([0, 0], 1) == {0}


def test_a_best_reply_with_fewer_flights_is_set_aside() -> None:
    top = learning.LEVELS - 1
    policies = punishment._constant(2, [top, top], punishment.together(2, top))
    assert {item.kind for item in punishment.deviations(policies)} == {punishment.FEWER}


def test_a_line_needs_its_sign_its_interval_and_its_seeds() -> None:
    values = np.linspace(0.9, 1.1, 30)
    assert punishment.line(values, 1)["passes"]
    assert punishment.line(values, -1)["why_not"] == "the other sign"
    assert punishment.line(values - 1, 1)["why_not"] == "zero inside the interval"
    few = np.where(np.arange(30) < 19, values, np.nan)
    assert punishment.line(few, 1)["why_not"] == "fewer than 20 seeds"


# ----------------------------------------------------------------- the learners
@pytest.mark.parametrize("carriers", learning.CARRIERS)
def test_keeping_the_policies_changes_no_outcome(carriers: int) -> None:
    cell, seeds = learning.Cell(carriers, 0.75, 0.25, 0.1), (7, 8, 9)
    plain = learning.learn(cell, seeds, cap=20_000)
    kept = learning.learn(cell, seeds, cap=20_000, keep_ends=True)
    assert plain.ends is None
    assert kept.ends is not None
    for name in ("traffic", "index", "periods", "converged"):
        assert np.array_equal(getattr(plain, name), getattr(kept, name))
    states = learning.LEVELS**carriers
    assert kept.ends.greedy.shape == (len(seeds), carriers, states)
    assert ((kept.ends.state >= 0) & (kept.ends.state < states)).all()


@pytest.mark.parametrize("item", AGAIN)
def test_the_first_runs_of_a_cell_give_the_committed_numbers(
    item: tuple[int, float, float, float], payload: dict[str, Any]
) -> None:
    row = next(
        c for c in payload["cells"] if (c["carriers"], c["rho"], c["rate"], c["visits"]) == item
    )
    reading = punishment.read(punishment.learn_cell(learning.Cell(*item), range(KEPT)))
    pairs = [(reading.s, row["by_seed"]["s"])]
    for place, rho in enumerate(punishment.DISCOUNTS):
        if f"r at {rho:g}" in row["by_seed"]:
            pairs.append((reading.r[place], row["by_seed"][f"r at {rho:g}"]))
    assert len(pairs) > 1
    for again, committed in pairs:
        known = [np.nan if x is None else x for x in committed[:KEPT]]
        assert again.tolist() == pytest.approx(known, rel=1e-5, abs=1e-9, nan_ok=True)


# ------------------------------------------------------------------- the report
def test_the_gates_follow_from_the_numbers_of_each_seed(payload: dict[str, Any]) -> None:
    """Both lines of both gates, from ``by_seed`` alone."""
    seeds = payload["design"]["seeds"]
    find = {(c["carriers"], c["rho"], c["rate"], c["visits"]): c for c in payload["cells"]}

    def series(cell: dict[str, Any], key: str) -> np.ndarray:
        values = np.array([np.nan if x is None else x for x in cell["by_seed"][key]])
        return np.where(np.isin(seeds, cell["by_seed"]["seeds_at_the_cap"]), np.nan, values)

    passed = dict.fromkeys(punishment_report.LINES, 0)
    for cell in (c for c in payload["cells"] if c["rho"] > 0):
        control = find[cell["carriers"], 0.0, cell["rate"], cell["visits"]]
        for name, key, sign in (("s", "s", 1), ("r", f"r at {cell['rho']:g}", -1)):
            mine, other = series(cell, key), series(control, key)
            for label, values in ((name, mine), (f"{name}_less_control", mine - other)):
                again = punishment.line(values, sign)
                assert again["seeds"] == cell[label]["seeds"]
                assert again["mean"] == pytest.approx(cell[label]["mean"], rel=1e-3, abs=1e-5)
                assert again["passes"] == cell[label]["passes"]
                passed[label] += again["passes"]
    for number, name in ((1, "s"), (2, "r")):
        gate = payload[f"gate_{number}"]
        assert gate["line_1"]["cells_that_pass"] == passed[name]
        assert gate["line_2"]["cells_that_pass"] == passed[f"{name}_less_control"]
        whole = passed[name] == passed[f"{name}_less_control"] == gate["cells_tested"] == 54
        assert gate["passes"] == whole == payload["decision"][f"gate_{number}"]


def _paragraph(page: Path, opening: str) -> str:
    """The paragraph of ``page`` that starts with ``opening``, on one line."""
    text = page.read_text(encoding="utf-8")
    assert text.count(opening) == 1
    start = text.index(opening)
    return " ".join(text[start : text.index("\n\n", start)].split())


def test_section_7_of_appendix_g_quotes_the_two_reports(payload: dict[str, Any]) -> None:
    """Every count of the paragraph on carriers that learn, and of ADR-0032."""
    first = json.loads((REPORT / "learning.json").read_text(encoding="utf-8"))
    control = [c for c in first["cells"] if c["patience"] == 0]
    below = first["gate_1"]["cells_above_zero"]
    assert below == first["gate_1"]["cells_tested"]
    assert all(c["delta_low"] > 0 for c in control)
    answer, loss = payload["gate_1"], payload["gate_2"]
    tested = loss["cells_tested"]
    assert answer["cells_that_pass_both"] == answer["cells_tested"] == tested == below
    assert not loss["passes"]
    assert payload["decision"]["delivers"] == "one paragraph"
    shown, larger = loss["line_1"]["cells_that_pass"], loss["line_2"]["cells_that_pass"]

    said = _paragraph(APPENDIX, "**Carriers that learn, simulated.**")
    for words in (
        "A simulation at chapter 9's round numbers",
        f"on average over the runs, in all {below} combinations of learning rate",
        f"in all {len(control)} of theirs",
        f"in the next period in all {tested} combinations",
        f"is shown in {shown} of the {tested}",
        f"a loss larger than with no patience in {larger}",
        f"asked for all {tested}",
        "(ADR-0032)",
        "not a test of the article",
    ):
        assert words in said

    decided = _paragraph(DECISIONS, "**Context.** The plan that followed the edition")
    for words in (
        f"in all {below} combinations of learning rate",
        f"of all {tested} combinations",
        f"Gate 1 passed in all {tested}",
        f"holds in {shown} combinations and its second in {larger}",
    ):
        assert words in decided


def test_the_committed_grid_is_the_design(payload: dict[str, Any]) -> None:
    ran = [(c["carriers"], c["rho"], c["rate"], c["visits"]) for c in payload["cells"]]
    assert ran == [(c.carriers, c.patience, c.rate, c.visits) for c in learning.cells()]
    assert payload["design"]["seeds"] == list(learning.SEEDS)
    assert payload["gate_0"]["passes"]
    assert payload["gate_r"]["passes"]


def test_the_title_of_the_figure_holds(payload: dict[str, Any]) -> None:
    assert "but not in the control" in punishment_report.TITLE
    for row in payload["by_patience"]:
        assert (row["s"]["low"] > 0) == (row["rho"] > 0)


def test_the_markdown_is_the_one_the_json_renders(payload: dict[str, Any]) -> None:
    committed = (REPORT / "punishment.md").read_text(encoding="utf-8")
    assert committed == punishment_report.write_markdown(payload)


def test_the_tables_of_the_note_are_those_of_the_report(payload: dict[str, Any]) -> None:
    page = NOTE.read_text(encoding="utf-8")
    assert "<!-- table: gates -->" in page
    assert page == punishment_report.fill_note(page, payload)


def test_the_pages_have_no_dash_as_punctuation(payload: dict[str, Any]) -> None:
    for path in (NOTE, REPORT / "punishment.md"):
        text = re.sub(r"\| -- (?=\|)", "| ", path.read_text(encoding="utf-8"))
        text = text.replace("<!-- ", "").replace(" -->", "")
        assert re.search(r"[\u2013\u2014]| -- ", text) is None
