"""Carriers that learn: is a carrier that leaves answered?

[Extension] None of this is in Bendinelli, Bettini & Oliveira (2016,
*Transportation Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001).
Nothing here is estimated and nothing is a test of the article. The runs are
simulated at round numbers, not calibrated.

The learners are those of :mod:`airline_delays.theory.learning`, run again from
the same seeds. Here their final policies are played without exploration, one
carrier leaves for one period to its one-period best reply, and two numbers are
read: the answer of its rivals, ``s``, and the net gain of leaving, ``r``. The
protocol, with the gates fixed before this code, is
``docs/notes/learning-punishment-2026-12-22.md``.

Learning and reading are apart: :func:`run_grid` learns, and everything after it
reads policies, whether they were learned or written by hand for gate 0.
"""

from __future__ import annotations

import multiprocessing
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np

from airline_delays.theory import learning as lab

# ------------------------------------------------------------------ the design
#: Periods played under the policies, with and without the deviation.
HORIZON = 200
#: The discount factors a gain is valued at: the patience of the cells above zero.
DISCOUNTS = tuple(rho for rho in lab.PATIENCE if rho > 0)
#: A cell in which fewer seeds than this give a number does not pass.
FEWEST_SEEDS = 20
#: Periods 0 to 10 are drawn.
SHOWN = 11
TOLERANCE_0 = 1e-12
TOLERANCE_R = 1e-9

NO_REASON, FEWER, READ = "no reason to leave", "fewer flights", "read"


# --------------------------------------------------------------- the deviations
@dataclass(frozen=True)
class Policies:
    """One greedy action per carrier and state, and the state play starts from."""

    carriers: int
    #: ``greedy[i, s]``: the level carrier ``i`` plays after the joint action ``s``.
    greedy: np.ndarray
    state: int
    #: The action of the first values. Hand-written policies have none.
    first: int | None = None


@dataclass(frozen=True)
class Deviation:
    """What one carrier's one-period deviation gives. Only a read one has numbers."""

    deviator: int
    kind: str
    s: float = np.nan
    r: tuple[float, ...] = ()
    #: Every rival, or at least one, plays in period 1 the action of the first values.
    all_first: bool = False
    any_first: bool = False
    #: The first period, from 1 on, whose joint action is on the undisturbed cycle.
    back: int | None = None
    #: Flights less the undisturbed path, in the periods drawn: deviator, mean rival.
    own: np.ndarray | None = None
    rivals: np.ndarray | None = None


def _follow(after: list[int], joint: int, periods: int) -> list[int]:
    """The joint actions of ``periods`` periods, the first of them given."""
    path = [joint]
    for _ in range(periods - 1):
        path.append(after[path[-1]])
    return path


def cycle(after: list[int], state: int) -> frozenset[int]:
    """The joint actions of the cycle that play reaches from a state."""
    seen: dict[int, int] = {}
    while state not in seen:
        seen[state] = len(seen)
        state = after[state]
    return frozenset(joint for joint, place in seen.items() if place >= seen[state])


def deviations(
    policies: Policies, discounts: Sequence[float] = DISCOUNTS, horizon: int = HORIZON
) -> list[Deviation]:
    """Each carrier in turn plays its one-period best reply in period 0, and no other period."""
    n, game = policies.carriers, lab.grid(policies.carriers)
    strides = [lab.LEVELS ** (n - 1 - i) for i in range(n)]
    after = np.tensordot(strides, policies.greedy.astype(np.int64), axes=1).tolist()
    usual = np.array(_follow(after, after[policies.state], horizon))
    settled = cycle(after, policies.state)
    weights = np.power.outer(np.array(discounts, dtype=float), np.arange(horizon))
    found = []
    for i in range(n):
        own = int(game.actions[i, usual[0]])
        options = usual[0] + (np.arange(lab.LEVELS) - own) * strides[i]
        best = int(game.profits[i, options].argmax())
        if game.profits[i, options[best]] <= game.profits[i, usual[0]]:
            found.append(Deviation(i, NO_REASON))
            continue
        if best < own:
            found.append(Deviation(i, FEWER))
            continue
        path = _follow(after, int(options[best]), horizon)
        moved = game.flights[game.actions[:, path]] - game.flights[game.actions[:, usual]]
        others = np.delete(moved, i, axis=0).mean(axis=0)
        gain = game.profits[i, path] - game.profits[i, usual]
        answers = np.delete(game.actions[:, path[1]], i) == policies.first
        found.append(
            Deviation(
                deviator=i,
                kind=READ,
                s=float(others[1] / moved[i, 0]),
                r=tuple((weights @ gain / gain[0]).tolist()),
                all_first=bool(answers.all()),
                any_first=bool(answers.any()),
                back=next((t for t in range(1, horizon) if path[t] in settled), None),
                own=moved[i, :SHOWN],
                rivals=others[:SHOWN],
            )
        )
    return found


# ----------------------------------------------------------------------- gate 0
def nearest(carriers: int, flights: float) -> int:
    """The level of the grid nearest to these flights of one carrier."""
    return int(np.abs(lab.grid(carriers).flights - flights).argmin())


def together(carriers: int, action: int) -> int:
    """The joint action in which every carrier plays ``action``."""
    return sum(action * lab.LEVELS**i for i in range(carriers))


def _constant(carriers: int, actions: Sequence[int], state: int) -> Policies:
    greedy = np.repeat(np.array(actions)[:, None], lab.LEVELS**carriers, axis=1)
    return Policies(carriers, greedy, state)


def answer_once(carriers: int) -> Policies:
    """L after all played L or all played H, and H after anything else."""
    level = lab.levels(carriers)
    low = nearest(carriers, level.joint / carriers)
    high = nearest(carriers, level.cournot / carriers)
    greedy = np.full((carriers, lab.LEVELS**carriers), high)
    greedy[:, [together(carriers, low), together(carriers, high)]] = low
    return Policies(carriers, greedy, together(carriers, low))


def never_answer(carriers: int) -> Policies:
    """L whatever happened."""
    low = nearest(carriers, lab.levels(carriers).joint / carriers)
    return _constant(carriers, [low] * carriers, together(carriers, low))


def nothing_to_leave(carriers: int) -> Policies:
    """The actions of the one-period equilibrium of the game on the grid, whatever happened."""
    game, shape = lab.grid(carriers), (lab.LEVELS,) * carriers
    stable = np.ones(shape, dtype=bool)
    for i in range(carriers):
        profit = game.profits[i].reshape(shape)
        stable &= profit >= profit.max(axis=i, keepdims=True)
    state = int(stable.ravel().argmax())
    if not stable.ravel()[state]:
        raise RuntimeError("the game on the grid has no one-period equilibrium")
    return _constant(carriers, game.actions[:, state].tolist(), state)


def gate_0(carriers: int) -> dict[str, Any]:
    """The three hand-written policies against their closed forms."""
    game, start = lab.grid(carriers), answer_once(carriers)
    low, high = (nearest(carriers, x / carriers) for x in _outcomes(carriers))
    all_low, all_high = together(carriers, low), together(carriers, high)
    gaps_s, gaps_r, back = [], [], []
    for item in deviations(start):
        i = item.deviator
        options = all_low + (np.arange(lab.LEVELS) - low) * lab.LEVELS ** (carriers - 1 - i)
        best = int(game.profits[i, options].argmax())
        pi_low, pi_high = game.profits[i, all_low], game.profits[i, all_high]
        cost = (pi_high - pi_low) / (game.profits[i, options[best]] - pi_low)
        flights = game.flights
        known = (flights[high] - flights[low]) / (flights[best] - flights[low])
        gaps_s.append(abs(item.s - known))
        gaps_r += [abs(r - (1 + x * cost)) for r, x in zip(item.r, DISCOUNTS, strict=True)]
        back.append(item.back)
    silent, still = deviations(never_answer(carriers)), deviations(nothing_to_leave(carriers))
    checks = {
        "answer_once": len(back) == carriers
        and max(gaps_s + gaps_r) <= TOLERANCE_0
        and set(back) == {2},
        "never_answer": all(
            x.kind == READ and x.s == 0 and set(x.r) == {1.0} and x.r for x in silent
        ),
        "nothing_to_leave": all(x.kind == NO_REASON for x in still),
    }
    return {
        "carriers": carriers,
        "largest_gap_in_s": float(max(gaps_s)),
        "largest_gap_in_r": float(max(gaps_r)),
        **{key: bool(value) for key, value in checks.items()},
        "passes": bool(all(checks.values())),
    }


def _outcomes(carriers: int) -> tuple[float, float]:
    level = lab.levels(carriers)
    return level.joint, level.cournot


# ----------------------------------------------------------------- the learning
@dataclass(frozen=True)
class Learned:
    """One cell of the first pilot, run again with its policies kept."""

    cell: lab.Cell
    seeds: tuple[int, ...]
    index: np.ndarray
    converged: np.ndarray
    ends: lab.Ends
    seconds: float


def learn_cell(cell: lab.Cell, seeds: Sequence[int], cap: int | None = None) -> Learned:
    started = time.process_time()
    out = lab.learn(cell, seeds, cap=cap, keep_ends=True)
    if out.ends is None:  # pragma: no cover - keep_ends asks for it
        raise RuntimeError("the policies were not kept")
    index = lab.levels(cell.carriers).index(out.traffic)
    seconds = time.process_time() - started
    return Learned(cell, tuple(seeds), index, out.converged, out.ends, seconds)


def _job(item: tuple[int, lab.Cell, tuple[int, ...]]) -> tuple[int, Learned]:
    place, cell, seeds = item
    return place, learn_cell(cell, seeds)


def run_grid(seeds: Sequence[int] = lab.SEEDS, workers: int | None = None) -> list[Learned]:
    """Every cell of the first pilot, the longest first, in the order of its cells."""
    jobs = [(place, cell, tuple(seeds)) for place, cell in enumerate(lab.cells())]
    jobs.sort(key=lambda job: job[1].cap * job[1].carriers, reverse=True)
    with multiprocessing.get_context("spawn").Pool(workers) as pool:
        done = dict(pool.imap_unordered(_job, jobs, chunksize=1))
    return [done[place] for place in range(len(jobs))]


# ----------------------------------------------------------------------- gate R
def gate_r(
    learned: Sequence[Learned], first_pilot: Sequence[dict[str, Any]], as_written: Callable
) -> dict[str, Any]:
    """The mean index and the share at the cap of each cell, against the first pilot's JSON.

    That JSON keeps six significant digits, so a mean is written the same way,
    by ``as_written``, before the two are compared.
    """
    known = {(c["carriers"], c["patience"], c["rate"], c["visits"]): c for c in first_pilot}
    rows = []
    for item in learned:
        c = item.cell
        row = known[c.carriers, c.patience, c.rate, c.visits]
        mean, share = float(item.index.mean()), float(1 - item.converged.mean())
        rows.append(
            (
                abs(as_written(mean) - row["delta_mean"]),
                abs(as_written(share) - row["share_at_the_cap"]),
                abs(mean - row["delta_mean"]),
            )
        )
    index, share, raw = (max(column) for column in zip(*rows, strict=True))
    same = sum(a <= TOLERANCE_R and b <= TOLERANCE_R for a, b, _ in rows)
    return {
        "passes": bool(same == len(rows) == len(known)),
        "tolerance": TOLERANCE_R,
        "cells": len(rows),
        "cells_that_match": same,
        "largest_gap_in_the_index": index,
        "largest_gap_in_the_share_at_the_cap": share,
        "largest_gap_before_rounding": raw,
    }


# ------------------------------------------------------------------- the reading
@dataclass(frozen=True)
class Reading:
    """The deviations of one cell: a number per run, or nan, and what is behind them."""

    cell: lab.Cell
    capped: np.ndarray
    s: np.ndarray
    #: ``r[k]`` is valued at ``DISCOUNTS[k]``.
    r: np.ndarray
    found: list[list[Deviation]]

    def valued_at(self, patience: float) -> np.ndarray:
        return self.r[DISCOUNTS.index(patience)]


def read(item: Learned) -> Reading:
    n, runs = item.cell.carriers, len(item.seeds)
    found = [
        deviations(Policies(n, item.ends.greedy[k], int(item.ends.state[k]), item.ends.first))
        for k in range(runs)
    ]
    s, r = np.full(runs, np.nan), np.full((len(DISCOUNTS), runs), np.nan)
    for k, items in enumerate(found):
        kept = [x for x in items if x.kind == READ]
        if kept:
            s[k] = np.mean([x.s for x in kept])
            r[:, k] = np.mean([x.r for x in kept], axis=0)
    return Reading(item.cell, ~item.converged, s, r, found)


def spread(values: np.ndarray) -> dict[str, Any]:
    """Seeds that give a number, their mean and the 95% interval."""
    given = values[~np.isnan(values)]
    if len(given) < 2:
        mean = float(given.mean()) if len(given) else None
        return {"seeds": len(given), "mean": mean, "low": None, "high": None}
    mean, low, high = lab.interval(given)
    return {"seeds": len(given), "mean": mean, "low": low, "high": high}


def line(values: np.ndarray, sign: int) -> dict[str, Any]:
    """One line of a gate in one cell: the sign of the mean, the interval and the seeds."""
    row = spread(values)
    if row["seeds"] < FEWEST_SEEDS:
        why = f"fewer than {FEWEST_SEEDS} seeds"
    elif row["low"] <= 0 <= row["high"]:
        why = "zero inside the interval"
    elif row["mean"] * sign < 0:
        why = "the other sign"
    else:
        why = ""
    return {**row, "passes": not why, "why_not": why}


def _used(values: np.ndarray, *capped: np.ndarray) -> np.ndarray:
    """The values with the runs at the cap set aside."""
    return np.where(np.logical_or.reduce(capped), np.nan, values)


def lines(cell: Reading, control: Reading, put_back: bool = False) -> dict[str, dict[str, Any]]:
    """The two lines of each gate, for a cell and the control it is set beside."""
    rho = cell.cell.patience
    mine, other = cell.valued_at(rho), control.valued_at(rho)
    own, both = [cell.capped], [cell.capped, control.capped]
    if put_back:
        own = both = [np.zeros_like(cell.capped)]
    return {
        "s": line(_used(cell.s, *own), 1),
        "s_less_control": line(_used(cell.s - control.s, *both), 1),
        "r": line(_used(mine, *own), -1),
        "r_less_control": line(_used(mine - other, *both), -1),
    }


def counts(readings: Sequence[Reading]) -> dict[str, Any]:
    """What is behind the numbers. Runs at the cap are counted and then set aside."""
    runs = [
        (items, capped)
        for reading in readings
        for items, capped in zip(reading.found, reading.capped, strict=True)
    ]
    tried = [x for items, capped in runs if not capped for x in items]
    kept = [x for x in tried if x.kind == READ]
    back = [x.back for x in kept if x.back is not None]

    def share(many: int) -> float | None:
        return many / len(kept) if kept else None

    return {
        "runs": len(runs),
        "runs_at_the_cap": int(sum(capped for _, capped in runs)),
        "runs_with_a_number": sum(
            not capped and any(x.kind == READ for x in items) for items, capped in runs
        ),
        "carriers_tried": len(tried),
        "no_reason_to_leave": sum(x.kind == NO_REASON for x in tried),
        "fewer_flights": sum(x.kind == FEWER for x in tried),
        "read": len(kept),
        "first_value_answers": sum(x.all_first for x in kept),
        "share_first_value_answers": share(sum(x.all_first for x in kept)),
        "share_with_one_such_rival": share(sum(x.any_first for x in kept)),
        "come_back": len(back),
        "share_that_come_back": share(len(back)),
        "median_period_of_return": float(np.median(back)) if back else None,
    }


def paths(reading: Reading) -> dict[str, list[float]] | None:
    """Mean flights less the undisturbed path, each run being first averaged over its deviations."""
    own, rivals = [], []
    for items, capped in zip(reading.found, reading.capped, strict=True):
        kept = [x for x in items if x.kind == READ]
        if kept and not capped:
            own.append(np.mean([x.own for x in kept if x.own is not None], axis=0))
            rivals.append(np.mean([x.rivals for x in kept if x.rivals is not None], axis=0))
    if not own:
        return None
    return {
        "deviator": np.mean(own, axis=0).tolist(),
        "rivals": np.mean(rivals, axis=0).tolist(),
    }


def control_of(cell: lab.Cell) -> lab.Cell:
    return lab.Cell(cell.carriers, 0.0, cell.rate, cell.visits)


def gate(rows: Sequence[dict[str, Any]], first: str, second: str) -> dict[str, Any]:
    """One gate over the cells: ``rows`` have the cell and its :func:`lines`."""
    out: dict[str, Any] = {
        "passes": all(row[key]["passes"] for row in rows for key in (first, second)),
        "cells_tested": len(rows),
        "cells_that_pass_both": sum(row[first]["passes"] and row[second]["passes"] for row in rows),
    }
    for name, key in (("line_1", first), ("line_2", second)):
        means = [row[key]["mean"] for row in rows if row[key]["mean"] is not None]
        reasons = [row[key]["why_not"] for row in rows]
        out[name] = {
            "reads": key,
            "cells_that_pass": sum(row[key]["passes"] for row in rows),
            "zero_inside_the_interval": reasons.count("zero inside the interval"),
            "the_other_sign": reasons.count("the other sign"),
            "too_few_seeds": reasons.count(f"fewer than {FEWEST_SEEDS} seeds"),
            "lowest_cell_mean": min(means, default=None),
            "highest_cell_mean": max(means, default=None),
        }
    return out


def pooled(group: Sequence[Reading], controls: Sequence[Reading], discount: float) -> dict:
    """One (n, rho) over its nine cells: each seed is averaged over the cells it has a number in."""

    def over(values: list[np.ndarray]) -> dict[str, Any]:
        stack = np.array(values)
        given = (~np.isnan(stack)).sum(axis=0)
        total = np.nansum(stack, axis=0)
        return spread(np.where(given > 0, total / np.maximum(given, 1), np.nan))

    out = {
        "s": over([_used(x.s, x.capped) for x in group]),
        "r": over([_used(x.valued_at(discount), x.capped) for x in group]),
    }
    if group[0].cell.patience > 0:
        pairs = list(zip(group, controls, strict=True))
        out["s_less_control"] = over([_used(x.s - y.s, x.capped, y.capped) for x, y in pairs])
        out["r_less_control"] = over(
            [
                _used(x.valued_at(discount) - y.valued_at(discount), x.capped, y.capped)
                for x, y in pairs
            ]
        )
    return out
