"""Carriers that learn: the airport stage of chapter 9 played by independent Q-learners.

[Extension] None of this is in Bendinelli, Bettini & Oliveira (2016,
*Transportation Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001).
Nothing here is estimated and nothing is a test of the article. The runs are
simulated at the round numbers of chapter 9's illustration, not calibrated.

The question: do carriers that learn by repeated play, with no merger and no
communication, end with fewer flights than the one-period Cournot outcome?

The stage game is the airport stage of :mod:`airline_delays.theory.unified`.
What repeated play can hold comes from check ``D5-airport`` of
:mod:`airline_delays.theory.discussions`. The protocol, with the gates fixed
before the grid ran, is ``docs/notes/learning-carriers-2026-12-22.md``.

A run is deterministic given its seed and does not depend on the other runs of
its batch: every seed owns its generator. The arrays run over seeds, and
:func:`run_grid` runs over cells with ``multiprocessing``.
"""

from __future__ import annotations

import math
import multiprocessing
import time
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from functools import cache, lru_cache
from itertools import product
from typing import Any

import numpy as np
import sympy as sp
from scipy import stats

from airline_delays.theory import discussions as d
from airline_delays.theory import unified as u
from airline_delays.theory.unified_report import PARAMETERS

# ------------------------------------------------------------------ the design
CARRIERS = (2, 3)
LEVELS = 15
#: The grid of flights goes from 10% below the joint optimum to 10% above Cournot.
MARGIN = 0.10
RATES = (0.05, 0.15, 0.25)
PATIENCE = (0.0, 0.5, 0.75, 0.95)
#: Exploratory choices of one carrier per state-action cell over a whole run. They set ``b``.
VISITS = (4.0, 9.0, 20.0)
SEEDS = tuple(range(100))
#: Periods without a change of any greedy action, and the periods the outcome is averaged over.
WINDOW = 100_000
#: The cap of a run: ``CAP_DECAYS / b`` periods plus two windows.
CAP_DECAYS = 18.0
#: Convergence is looked at every ``BLOCK`` periods; ``WINDOW`` is a multiple of it.
BLOCK = 1_000
#: Gate 0.
STARTS = 20
TOLERANCE = 1e-8
#: How many runs of each cell the report keeps one by one, for the tests to run again.
KEPT_RUNS = 4


# -------------------------------------------------------------- the stage game
@lru_cache(maxsize=1)
def stage_profit() -> sp.Expr:
    """What a carrier with ``f_i`` flights earns against ``R`` rival flights.

    ``unified.airport_stage`` keeps its profit function to itself, so it is
    written here with the module's own symbols and refused unless it returns the
    module's Cournot traffic and the module's second-order condition.
    """
    profit = u.f_i * (u.M - (u.beta + u.theta) * (u.f_i + u.R))
    condition = sp.diff(profit, u.f_i).subs({u.f_i: u.F / u.n, u.R: u.F * (u.n - 1) / u.n})
    stage = u.airport_stage()
    same = (
        sp.simplify(sp.solve(condition, u.F)[0] - stage["F_cournot"]) == 0
        and sp.simplify(sp.diff(profit, u.f_i, 2) - stage["second_order"]) == 0
    )
    if not same:
        raise RuntimeError("the profit is not the one of unified.airport_stage")
    return profit


def _at(expr: Any, carriers: int, patience: float = 0.0) -> float:
    given = {u.n: carriers, u.H_a: sp.Rational(1, carriers), d.rho: sp.Rational(str(patience))}
    return float(sp.sympify(expr).subs(given).subs(PARAMETERS))


@dataclass(frozen=True)
class Levels:
    """Total traffic the learned one is compared with, for a number of carriers."""

    carriers: int
    cournot: float
    joint: float
    #: Patience from which the joint optimum is held (``D5-airport``).
    joint_from: float

    def index(self, traffic: Any) -> Any:
        """The coordination index: 0 at Cournot, 1 at the joint optimum."""
        return (self.cournot - traffic) / (self.cournot - self.joint)


@cache
def levels(carriers: int) -> Levels:
    return Levels(
        carriers=carriers,
        cournot=_at(u.airport_stage()["F_cournot"], carriers),
        joint=_at(u.traffic(1), carriers),
        joint_from=_at(d.FULL, carriers),
    )


def held(carriers: int, patience: float) -> float:
    """The fewest flights that can be held at this patience, by ``D5-airport``."""
    level = levels(carriers)
    if patience >= level.joint_from:
        return level.joint
    return _at(d.held_traffic(), carriers, patience)


def delay_of(traffic: float) -> float:
    """Congestion delay ``delta F``."""
    return float(PARAMETERS[u.delta]) * traffic


# ----------------------------------------------------------------------- gate 0
def best_responses(carriers: int, starts: int = STARTS, seed: int = 0) -> dict[str, Any]:
    """Best-response dynamics from random points, one carrier moving at a time.

    Carriers move in turn. When all move at once and there are three of them the
    linear game cycles for ever, whatever its numbers, so that order is not a test.
    """
    profit = stage_profit()
    reply_of = sp.solve(sp.diff(profit, u.f_i), u.f_i)[0].subs(PARAMETERS)
    reply = sp.lambdify(u.R, reply_of, "math")
    target = levels(carriers).cournot / carriers
    choke = float((u.M / (u.beta + u.theta)).subs(PARAMETERS))
    gen = np.random.default_rng([seed, carriers])
    gaps, rounds = [], []
    for _ in range(starts):
        flights = list(gen.uniform(0.0, choke, carriers))
        for step in range(1, 1_001):
            before = list(flights)
            for i in range(carriers):
                flights[i] = max(reply(sum(flights) - flights[i]), 0.0)
            if max(abs(x - y) for x, y in zip(flights, before, strict=True)) < TOLERANCE / 1e3:
                break
        gaps.append(max(abs(x - target) for x in flights))
        rounds.append(step)
    return {
        "carriers": carriers,
        "starts": starts,
        "cournot_flights_per_carrier": target,
        "largest_gap": float(max(gaps)),
        "most_rounds": max(rounds),
        "passes": bool(max(gaps) < TOLERANCE),
    }


# ----------------------------------------------------------- the game on a grid
@dataclass(frozen=True)
class Grid:
    """The stage game on ``LEVELS`` levels of flights, joint actions in base ``LEVELS``."""

    flights: np.ndarray
    #: Total flights and airport concentration of a joint action.
    traffic: np.ndarray
    index: np.ndarray
    #: ``profits[i, s]``: what carrier ``i`` earns at the joint action ``s``.
    profits: np.ndarray
    actions: np.ndarray


@cache
def grid(carriers: int) -> Grid:
    level = levels(carriers)
    flights = np.linspace(
        (1 - MARGIN) * level.joint / carriers, (1 + MARGIN) * level.cournot / carriers, LEVELS
    )
    actions = np.stack(np.unravel_index(np.arange(LEVELS**carriers), (LEVELS,) * carriers))
    chosen = flights[actions]
    total = chosen.sum(axis=0)
    earn = sp.lambdify((u.f_i, u.R), stage_profit().subs(PARAMETERS), "numpy")
    return Grid(
        flights=flights,
        traffic=total,
        index=((chosen / total) ** 2).sum(axis=0),
        profits=np.stack([earn(own, total - own) for own in chosen]),
        actions=actions,
    )


def equilibria_on_the_grid(carriers: int) -> dict[str, Any]:
    """The one-period equilibria of the game on the grid, in the units of the index."""
    game = grid(carriers)
    shape = (LEVELS,) * carriers
    stable = np.ones(shape, dtype=bool)
    for i in range(carriers):
        profit = game.profits[i].reshape(shape)
        stable &= profit >= profit.max(axis=i, keepdims=True) - 1e-12
    found = levels(carriers).index(game.traffic[stable.ravel()])
    return {
        "carriers": carriers,
        "equilibria": int(stable.sum()),
        "lowest_index": float(found.min()),
        "highest_index": float(found.max()),
        "step_of_one_carrier_in_the_index": float(
            (game.flights[1] - game.flights[0])
            / (levels(carriers).cournot - levels(carriers).joint)
        ),
    }


# ----------------------------------------------------------------- the learners
@dataclass(frozen=True)
class Cell:
    """One cell of the grid of parameters."""

    carriers: int
    patience: float
    rate: float
    visits: float

    @property
    def decay(self) -> float:
        """``b`` in ``epsilon_t = exp(-b t)``.

        A carrier explores ``1/b`` times in expectation over a run, and it has
        ``LEVELS ** (n + 1)`` state-action cells.
        """
        return 1.0 / (self.visits * LEVELS ** (self.carriers + 1))

    @property
    def cap(self) -> int:
        periods = CAP_DECAYS / self.decay + 2 * WINDOW
        return BLOCK * math.ceil(periods / BLOCK)


@dataclass(frozen=True)
class Ends:
    """What the learners of a cell end with."""

    #: ``greedy[r, i, s]``: the greedy action of learner ``i`` of run ``r`` in the state ``s``.
    greedy: np.ndarray
    #: The state of the last period of each run: the joint action played in it.
    state: np.ndarray
    #: The action the first values prefer, the same for every learner and state.
    first: int


@dataclass(frozen=True)
class Outcome:
    """What a cell ends with, one entry per seed."""

    traffic: np.ndarray
    index: np.ndarray
    periods: np.ndarray
    converged: np.ndarray
    #: Kept on request only.
    ends: Ends | None = None


def learn(
    cell: Cell, seeds: Sequence[int], cap: int | None = None, keep_ends: bool = False
) -> Outcome:
    """Independent Q-learning with memory one, one learner per carrier, a batch of seeds.

    A learner starts from what each action earns for ever when its rivals pick at
    random. All learners of a period choose, then all update:

        Q(s, x) <- (1 - a) Q(s, x) + a (profit + rho max Q(s', .))

    ``table`` has one row per learner and state: the ``LEVELS`` values of Q and,
    in the last column, a number no value outside the greedy action exceeds. A
    greedy action can change only in the state just visited, and only when its
    value falls below that number or when an explored value rises above it, so
    the maximum of a row is taken again in those rows alone.

    With ``keep_ends`` the outcome also carries the policies and the last states.
    They are copied out as each run stops and change nothing in the learning.
    """
    n, runs, width = cell.carriers, len(seeds), LEVELS + 1
    game, states, limit = grid(n), LEVELS**n, cap or cell.cap
    a, rho, b = cell.rate, cell.patience, cell.decay
    alone = np.array([game.profits[0][game.actions[0] == x].mean() for x in range(LEVELS)])
    first = np.append(alone, np.sort(alone)[-2]) / (1 - rho)
    table = np.tile(first, (n * runs * states, 1))
    flat = table.ravel()
    greedy = np.full(n * runs * states, int(alone.argmax()), dtype=np.int64)
    gens = [np.random.default_rng([int(seed), n]) for seed in seeds]
    begin = np.array([gen.integers(states) for gen in gens])
    pay = a * game.profits.ravel()

    active = np.arange(runs)
    changed = np.zeros(runs, dtype=np.int64)
    blocks = WINDOW // BLOCK
    seen_traffic, seen_index = np.zeros((blocks, runs)), np.zeros((blocks, runs))
    ends = None
    if keep_ends:
        kept = np.zeros((runs, n, states), dtype=np.int8)
        ends = Ends(kept, np.zeros(runs, dtype=np.int64), int(alone.argmax()))
    out = Outcome(
        np.zeros(runs), np.zeros(runs), np.full(runs, limit), np.zeros(runs, dtype=bool), ends
    )

    def offsets() -> tuple[int, np.ndarray, np.ndarray]:
        owner = (np.arange(n)[:, None] * runs + active).ravel() * states
        return len(active), owner, np.repeat(np.arange(n) * states, len(active))

    m, base, side = offsets()
    row = base + np.tile(begin, n)
    play = greedy[row]
    t = 0
    while t < limit and m:
        draws = np.stack([gens[r].random((BLOCK, n)) for r in active], axis=2).reshape(BLOCK, -1)
        epsilon = np.exp(-b * np.arange(t, t + BLOCK))
        when, who = np.nonzero(draws < epsilon[:, None])
        # Given that a draw is below epsilon it is uniform there, so it also picks the action.
        picks = (draws[when, who] / epsilon[when] * LEVELS).astype(np.int64)
        np.minimum(picks, LEVELS - 1, out=picks)
        cut = np.searchsorted(when, np.arange(BLOCK + 1)).tolist()
        sum_traffic, sum_index, last = np.zeros(m), np.zeros(m), changed[active]
        for j in range(BLOCK):
            lo, hi = cut[j], cut[j + 1]
            if hi > lo:
                explorers = who[lo:hi]
                play[explorers] = picks[lo:hi]
            joint = play[:m]
            for i in range(1, n):
                joint = joint * LEVELS + play[i * m : (i + 1) * m]
            sum_traffic += game.traffic[joint]
            sum_index += game.index[joint]
            after = np.concatenate((joint,) * n)
            next_row = base + after
            start = row * width
            spot = start + play
            value = flat[spot]
            value *= 1 - a
            value += pay[side + after]
            value += (a * rho) * flat[next_row * width + greedy[next_row]]
            flat[spot] = value
            check = value < flat[start + LEVELS]
            if hi > lo:
                origin, got = start[explorers], value[explorers]
                usual = greedy[row[explorers]]
                other = usual != picks[lo:hi]
                bound = flat[origin + LEVELS]
                flat[origin + LEVELS] = np.where(other, np.maximum(bound, got), bound)
                check[explorers] = np.where(other, got > flat[origin + usual], got < bound)
            look = check.nonzero()[0]
            if look.size:
                rows = row[look]
                values = table[rows]
                values[:, LEVELS] = -np.inf
                best = values.argmax(axis=1)
                moved = best != greedy[rows]
                values[np.arange(look.size), best] = -np.inf
                flat[start[look] + LEVELS] = values.max(axis=1)
                if moved.any():
                    greedy[rows] = best
                    last[look[moved] % m] = t + j
            row = next_row
            play = greedy[row]
        slot = (t // BLOCK) % blocks
        seen_traffic[slot, active], seen_index[slot, active] = (
            sum_traffic / BLOCK,
            sum_index / BLOCK,
        )
        changed[active] = last
        t += BLOCK
        settled = t - 1 - last >= WINDOW
        if settled.any() or t >= limit:
            stop = settled if t < limit else np.ones(m, dtype=bool)
            ids, filled = active[stop], min(t // BLOCK, blocks)
            out.traffic[ids] = seen_traffic[:, ids].sum(axis=0) / filled
            out.index[ids] = seen_index[:, ids].sum(axis=0) / filled
            out.periods[ids] = t
            out.converged[ids] = settled[stop]
            if ends is not None:
                ends.greedy[ids] = greedy.reshape(n, runs, states)[:, ids].swapaxes(0, 1)
                ends.state[ids] = (row - base)[:m][stop]
            keep = np.tile(~stop, n)
            active, row, play = active[~stop], row[keep], play[keep]
            m, base, side = offsets()
    return out


# --------------------------------------------------------------------- the grid
def cells() -> list[Cell]:
    return [Cell(*item) for item in product(CARRIERS, PATIENCE, RATES, VISITS)]


def interval(values: np.ndarray) -> tuple[float, float, float]:
    """Mean and 95% Student interval over the seeds."""
    mean = float(values.mean())
    half = float(stats.t.ppf(0.975, len(values) - 1) * values.std(ddof=1) / math.sqrt(len(values)))
    return mean, mean - half, mean + half


def _summary(cell: Cell, seeds: Sequence[int]) -> dict[str, Any]:
    started = time.process_time()
    out = learn(cell, seeds)
    seconds = time.process_time() - started
    delta = levels(cell.carriers).index(out.traffic)
    mean, low, high = interval(delta)
    return {
        **asdict(cell),
        "b": cell.decay,
        "cap": cell.cap,
        "delta_mean": mean,
        "delta_low": low,
        "delta_high": high,
        "delta_sd": float(delta.std(ddof=1)),
        "traffic_mean": float(out.traffic.mean()),
        "concentration_mean": float(out.index.mean()),
        "share_at_the_cap": float(1 - out.converged.mean()),
        "median_periods": float(np.median(out.periods)),
        "delta_by_seed": delta.tolist(),
        "traffic_by_seed": out.traffic.tolist(),
        "cpu_seconds": seconds,
    }


def _job(item: tuple[int, Cell, tuple[int, ...]]) -> tuple[int, dict[str, Any]]:
    place, cell, seeds = item
    return place, _summary(cell, seeds)


def run_grid(seeds: Sequence[int] = SEEDS, workers: int | None = None) -> list[dict[str, Any]]:
    """Every cell, the longest first, in the order of :func:`cells`."""
    jobs = [(place, cell, tuple(seeds)) for place, cell in enumerate(cells())]
    jobs.sort(key=lambda job: job[1].cap * job[1].carriers, reverse=True)
    with multiprocessing.get_context("spawn").Pool(workers) as pool:
        done = dict(pool.imap_unordered(_job, jobs, chunksize=1))
    return [done[place] for place in range(len(jobs))]
