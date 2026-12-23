"""Carriers that learn: gate 0, the learner against a plain one, and the report against its JSON."""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from airline_delays.theory import learning, learning_report, unified

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "theory"
NOTE = ROOT / "docs" / "notes" / "learning-carriers-2026-12-22.md"
#: Cells of the committed grid that are run again, short enough for CI.
AGAIN = ((2, 0.0, 0.15, 4.0), (2, 0.95, 0.15, 4.0))


@pytest.fixture(scope="module")
def payload() -> dict[str, Any]:
    return json.loads((REPORT / "learning.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- the stage game
@pytest.mark.parametrize("carriers", learning.CARRIERS)
def test_gate_0_best_responses_reach_cournot(carriers: int) -> None:
    found = learning.best_responses(carriers)
    assert found["starts"] == 20
    assert found["largest_gap"] < 1e-8


@pytest.mark.parametrize("carriers", learning.CARRIERS)
def test_the_levels_are_those_of_the_game(carriers: int) -> None:
    level = learning.levels(carriers)
    assert level.joint < level.cournot
    assert level.index(level.cournot) == 0
    assert level.index(level.joint) == 1
    assert learning.held(carriers, 0.0) == pytest.approx(level.cournot)
    assert learning.held(carriers, level.joint_from) == level.joint
    assert unified.airport_stage()["F_cournot"].free_symbols >= {unified.n, unified.M}


@pytest.mark.parametrize("carriers", learning.CARRIERS)
def test_the_grid_holds_both_outcomes(carriers: int) -> None:
    game, level = learning.grid(carriers), learning.levels(carriers)
    assert len(game.flights) == learning.LEVELS
    assert game.flights[0] == pytest.approx(0.9 * level.joint / carriers)
    assert game.flights[-1] == pytest.approx(1.1 * level.cournot / carriers)


# ----------------------------------------------------------------- the learners
def _plain(cell: learning.Cell, seed: int, periods: int) -> tuple[float, list[dict[int, int]], int]:
    """The same learners, one run, in loops, with the maximum taken over every row.

    Returns the mean traffic, each learner's greedy action in the states where it is
    no longer the one of the first values, and the last state.
    """
    n, size, game = cell.carriers, learning.LEVELS, learning.grid(cell.carriers)
    first = [
        float(game.profits[0][game.actions[0] == x].mean()) / (1 - cell.patience)
        for x in range(size)
    ]
    values: list[dict[int, list[float]]] = [{} for _ in range(n)]
    greedy: list[dict[int, int]] = [{} for _ in range(n)]
    start = first.index(max(first))
    gen = np.random.default_rng([seed, n])
    state, total = int(gen.integers(size**n)), 0.0
    for t in range(periods):
        if t % learning.BLOCK == 0:
            draws = gen.random((learning.BLOCK, n)).tolist()
        draw, epsilon = draws[t % learning.BLOCK], math.exp(-cell.decay * t)
        chosen = [
            int(draw[i] / epsilon * size) if draw[i] < epsilon else greedy[i].get(state, start)
            for i in range(n)
        ]
        after = 0
        for action in chosen:
            after = after * size + action
        ahead = [values[i].get(after, first)[greedy[i].get(after, start)] for i in range(n)]
        for i in range(n):
            row = values[i].setdefault(state, list(first))
            target = float(game.profits[i][after]) + cell.patience * ahead[i]
            row[chosen[i]] += cell.rate * (target - row[chosen[i]])
            if row[greedy[i].get(state, start)] < max(row):
                greedy[i][state] = row.index(max(row))
        total += float(game.traffic[after])
        state = after
    return total / periods, greedy, state


@pytest.mark.parametrize("carriers", learning.CARRIERS)
def test_the_arrays_do_what_plain_loops_do(carriers: int) -> None:
    cell = learning.Cell(carriers, 0.75, 0.25, 0.1)
    out = learning.learn(cell, (7, 8), cap=20_000, keep_ends=True)
    assert out.ends is not None
    assert not out.converged.any()
    for place, seed in enumerate((7, 8)):
        traffic, greedy, state = _plain(cell, seed, 20_000)
        assert out.traffic[place] == pytest.approx(traffic, abs=1e-9)
        assert out.ends.state[place] == state
        for i in range(carriers):
            policy = np.full(learning.LEVELS**carriers, out.ends.first)
            policy[list(greedy[i])] = list(greedy[i].values())
            assert out.ends.greedy[place, i].tolist() == policy.tolist()


def test_a_seed_gives_one_result_whatever_its_company() -> None:
    cell = learning.Cell(2, 0.5, 0.15, 0.5)
    alone = learning.learn(cell, (3,), cap=20_000)
    again = learning.learn(cell, (3,), cap=20_000)
    among = learning.learn(cell, (1, 3, 5), cap=20_000)
    assert alone.traffic[0] == again.traffic[0] == among.traffic[1]
    assert among.traffic[0] != among.traffic[1]


# ------------------------------------------------------------------- the report
@pytest.mark.parametrize("item", AGAIN)
def test_a_slice_of_the_grid_gives_the_committed_runs(
    item: tuple[int, float, float, float], payload: dict[str, Any]
) -> None:
    cell = learning.Cell(*item)
    row = next(
        row
        for row in payload["cells"]
        if (row["carriers"], row["patience"], row["rate"], row["visits"]) == item
    )
    seeds = payload["design"]["seeds"][: learning.KEPT_RUNS]
    out = learning.learn(cell, seeds)
    assert out.traffic.tolist() == pytest.approx(row["first_runs_traffic"], abs=1e-5)


def test_the_committed_grid_is_the_design(payload: dict[str, Any]) -> None:
    ran = [
        (row["carriers"], row["patience"], row["rate"], row["visits"]) for row in payload["cells"]
    ]
    assert ran == [(c.carriers, c.patience, c.rate, c.visits) for c in learning.cells()]
    assert payload["design"]["seeds"] == list(learning.SEEDS)


def test_the_gates_are_read_from_the_cells(payload: dict[str, Any]) -> None:
    tested = [row for row in payload["cells"] if row["patience"] > 0]
    above = sum(row["delta_low"] > 0 for row in tested)
    below = sum(row["delta_high"] < 0 for row in tested)
    assert payload["gate_1"]["passes"] == (len(tested) in (above, below))
    assert payload["gate_0"]["passes"]


def test_the_title_of_the_figure_holds(payload: dict[str, Any]) -> None:
    assert "with patience and without it" in learning_report.TITLE
    assert all(row["low"] > 0 for row in payload["index"])


def test_the_markdown_is_the_one_the_json_renders(payload: dict[str, Any]) -> None:
    committed = (REPORT / "learning.md").read_text(encoding="utf-8")
    assert committed == learning_report.write_markdown(payload)


def test_the_note_carries_the_tables_of_the_report(payload: dict[str, Any]) -> None:
    page = NOTE.read_text(encoding="utf-8").splitlines()
    for key, table in learning_report.tables(payload).items():
        if key != "cells":
            missing = [line for line in table if line not in page]
            assert missing == [], f"`{key}`: the note lacks {missing[:1]}"


def test_the_pages_have_no_dash_as_punctuation() -> None:
    for path in (NOTE, REPORT / "learning.md"):
        assert re.search(r"[\u2013\u2014]| -- ", path.read_text(encoding="utf-8")) is None
