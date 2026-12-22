"""Congestion games around the replicated article, derived and checked.

The 2016 article this repository replicates has no formal model. It takes its
first hypothesis, that concentration at the airport strengthens the incentive
to internalise congestion, from the airport literature of Daniel (1995) and
Brueckner (2002). The leader and follower model of this package is a standard
model of that literature, set out as background and as an extension of that
hypothesis: airlines with market power internalise part of the congestion they
cause, and a Stackelberg leader facing a follower internalises less of it than
a Cournot duopolist. It was worked out in the author's 2013
undergraduate monograph (USP), section 4, following Brueckner and Van
Dender (2008, *Journal of Urban Economics* 64, 288-295), which the article does
not cite, and Brueckner (2002,
*American Economic Review* 92, 1357-1375). This package re-derives it
symbolically, checks every identity, solves numeric examples, redraws the five
congestion-economics diagrams of the monograph's section 2, and joins the
model's objects to the published signs of the article's Table 3
(``DECISIONS.md`` ADR-0019).

Layout
------
``model``
    The symbolic model (sympy): equations (1)-(12) of the monograph, the
    reaction slope and its bounds, the tolls, the benchmarks, the inelastic
    demand case; :data:`~theory.model.IDENTITIES` and
    :data:`~theory.model.ASSUMPTIONS`.
``families``
    Concrete primitives for the numeric examples: linear and quadratic
    congestion cost, linear inverse demand.
``equilibrium``
    Numeric solutions: social optimum, Stackelberg, Cournot, atomistic,
    monopoly, and this repository's low-cost entrant extension.
``figures``
    The five diagrams as hand-written SVG from fixed geometry, plus the
    coordinates of every labelled point.
``bridge``
    Theory object -> article variable -> published sign, joined with
    ``src/airline_delays/estimation/published.json``.
``primer``
    The didactic games of the study's game-theory chapter (a 2 x 2
    peak-flight game with and without a toll, the reaction function and the
    leader's profit along it), cut out of the linear example.
``unified``
    One game for the article's two literatures: an airport stage (H1), a route
    stage (H2) and the entrant (H3), written from the article's words, each
    statement checked and marked as formalisation or extension.
``unified_report``
    Writes ``unified.json``, ``unified.md`` and the figure of the two
    concentrations, with the published coefficients read from
    ``reports/replication/results.json``.
``extensions``, ``extensions_report``
    Three extensions beyond the article: a fringe at the airport, entry in two
    stages, and tolls against slots. Written to ``extensions.json``,
    ``extensions.md`` and three figures.
``discussions``, ``discussions_report``
    Five things the game leaves out, added one at a time: airlines that are
    not alike, the value of a retained passenger, a route with two endpoints,
    a schedule that can be padded, the game played again. The statements were
    first written by a language model and are kept because their checks prove
    them (``DECISIONS.md`` ADR-0029 and ADR-0030). Written to
    ``discussions.json``, ``discussions.md`` and five figures.
``run``
    Writes ``reports/theory/`` (``model.json``, ``figures.json``, the SVG
    files and ``results.md``). Deterministic and offline: a second run on an
    unchanged tree changes nothing.

Every number the chapters under ``docs/study/`` quote about the
model comes from ``reports/theory/model.json``; every figure from
``reports/theory/figures/``. Nothing here is estimated on data.
"""

from __future__ import annotations

__all__ = ["bridge", "equilibrium", "families", "figures", "model", "primer", "run"]
