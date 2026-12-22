"""[Extension] Writes the report of the entry event study: JSON, Markdown and figure.

The numbers and the design are in :mod:`airline_delays.estimation.event_study`. The figure uses
the house style, which lives in the theory layer, above estimation in the import order
(`docs/architecture.md`). The drawing and the command that writes the three files therefore
live here, in the layer that may import both.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from airline_delays.estimation import event_study
from airline_delays.theory import sapians_style as style


def draw(results: dict[str, Any], path: Path) -> None:
    """Event-time coefficients of the two events, with 95% intervals clustered by route."""
    style.apply()
    fig, axes = style.plt.subplots(1, 2, figsize=(8.6, 4.4), sharey=True)
    fig.subplots_adjust(left=0.08, right=0.985, top=0.72, bottom=0.2, wspace=0.07)
    panels = {
        "threat": ("Threat: low-cost carrier at an endpoint city", style.COLORS["terracotta"]),
        "entry": ("Entry: low-cost carrier on the route", style.COLORS["blue"]),
    }
    for ax, (event, (label, colour)) in zip(axes, panels.items(), strict=True):
        block = results[event]
        series = (
            (block["pre_trend"]["leads"], style.COLORS["muted_light"]),
            (block["by_event_month"], colour),
        )
        for rows, shade in series:
            k = [row["k"] for row in rows]
            b = [100 * row["b"] for row in rows]
            low = [100 * (row["b"] - row["ci"][0]) for row in rows]
            high = [100 * (row["ci"][1] - row["b"]) for row in rows]
            ax.errorbar(
                k, b, yerr=[low, high], fmt="o", markersize=4, linewidth=1.2, color=shade, zorder=3
            )
        ax.axhline(0, color=style.COLORS["dark"], linewidth=0.8, zorder=2)
        ax.axvline(-0.5, color=style.COLORS["muted"], linewidth=0.8, linestyle=":", zorder=1)
        ax.set_title(label, fontsize=9, color=colour, pad=20)
        ax.text(
            0,
            1.03,
            f"Joint test of the leads: {event_study.p_text(block['pre_trend']['p'])}",
            transform=ax.transAxes,
            fontsize=7.5,
            color=style.COLORS["muted"],
        )
        ax.set_xticks([-6, -3, 0, 3, 6, 9, 12, 15])
        ax.set_xlabel("Months since the event")
    axes[0].set_ylabel("Percentage points of flights >15 min late")
    title = (
        f"Entry: {event_study.VERDICTS[results['entry']['verdict']]} in the incumbents' delays.\n"
        f"Threat: {event_study.VERDICTS[results['threat']['verdict']]}."
    )
    fig.text(0.08, 0.97, title, fontsize=11, fontweight="bold", va="top", linespacing=1.3)
    fig.text(
        0.08,
        0.02,
        "Grey: leads, against the earlier months. Colour: imputation estimates. Bars: 95% intervals "
        "clustered by route.\nSource: ANAC, Voo Regular Ativo (VRA), via dados.gov.br; "
        "reconstruction panel; reports/extensions/entry_event_study.json.",
        fontsize=7,
        color=style.COLORS["muted"],
        va="bottom",
        linespacing=1.35,
    )
    style.save(fig, path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="airline-delays event-study",
        description="[Extension] The low-cost carrier's arrival as a staggered event",
    )
    parser.add_argument("--outdir", default=None, help="Defaults to reports/extensions/")
    args = parser.parse_args(argv)
    outdir = Path(args.outdir) if args.outdir else event_study.REPORT_DIR
    results = event_study.build()
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "entry_event_study.json").write_text(
        json.dumps(results, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (outdir / "entry_event_study.md").write_text(
        event_study.write_markdown(results), encoding="utf-8"
    )
    draw(results, outdir / "figures" / "entry_event_study.svg")
    for event in ("threat", "entry"):
        print(event_study.headline_line(event, results[event]))
    print(f"wrote {outdir}")
    return 0
