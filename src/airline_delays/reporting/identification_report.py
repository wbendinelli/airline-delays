"""[Extension] The figure of the Anderson-Rubin set of Table 3, column (2) (Appendix E, section 10)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
from matplotlib.colors import to_rgba

from airline_delays import paths
from airline_delays.theory import sapians_style as style

COLUMN = "2"
SHOWN = {
    "route": ("clustered by route", style.COLORS["terracotta"], 0.20),
    "hac_4": ("the article's errors", style.COLORS["blue"], 0.30),
}


def figure_path(outdir: Path | None = None) -> Path:
    base = outdir if outdir is not None else paths.REPLICATION_REPORTS
    return base / "figures" / "anderson_rubin_set.svg"


def title(d: dict[str, Any]) -> str:
    """Where the pair of zeros falls, under each choice drawn."""
    sets = d["anderson_rubin_sets"][COLUMN]["by_covariance"]
    where = {key: "inside" if sets[key]["contains_both_zero"] else "outside" for key in SHOWN}
    return (
        f"The pair of zeros is {where['hac_4']} the 95% set under the article's errors\n"
        f"and {where['route']} it when clustered by route"
    )


def draw(d: dict[str, Any], path: Path) -> None:
    style.apply()
    block = d["anderson_rubin_sets"][COLUMN]
    height = 5.4
    fig, ax = style.plt.subplots(figsize=(7.2, height))
    fig.subplots_adjust(left=0.1, right=0.97, top=0.815, bottom=0.14)
    for key, (label, color, alpha) in SHOWN.items():
        runs = np.array(block["drawn"][key])
        entry = block["by_covariance"][key]
        if len(np.unique(runs[:, 0])) != len(runs):
            raise ValueError("a set with a hole needs another drawing")
        ax.fill_between(
            runs[:, 0],
            runs[:, 1],
            runs[:, 2],
            facecolor=to_rgba(color, alpha),
            edgecolor=color,
            linewidth=1.0,
            zorder=2,
        )
        b = entry["nearest_to_the_estimate"]["at"]
        ax.plot(*b, "o", color=color, markersize=5.5, zorder=5)
        top = runs[int(np.argmin(runs[:, 1]))]
        ax.annotate(
            f"95% set, {label}",
            (top[0], top[1]),
            xytext=(6, -10),
            textcoords="offset points",
            fontsize=8.5,
            fontweight="bold",
            color=color,
        )
    ax.axhline(0, color=style.COLORS["dark"], linewidth=0.8, zorder=3)
    ax.axvline(0, color=style.COLORS["dark"], linewidth=0.8, zorder=3)
    ax.plot(0, 0, "D", color=style.COLORS["dark"], markersize=5.5, zorder=6)
    ax.annotate(
        "both coefficients zero",
        (0, 0),
        xytext=(-1.05, 1.25),
        ha="center",
        fontsize=8,
        arrowprops={"arrowstyle": "-", "color": style.COLORS["dark"], "linewidth": 0.6},
        color=style.COLORS["dark"],
    )
    ax.set_xlim(-2, 4)
    ax.set_ylim(-5.2, 1.8)
    ax.set_xlabel("Coefficient of route concentration (rthhi), log-odds")
    ax.set_ylabel("Coefficient of city concentration (maxcthhi), log-odds")
    fig.text(0.02, 0.98, title(d), fontsize=11, fontweight="bold", va="top", linespacing=1.3)
    fig.text(
        0.02,
        0.885,
        "Table 3, column (2), the odds of delay. Shaded: the pairs of coefficients the "
        "Anderson-Rubin test does not reject at 5%.\nDots: the 2SGMM estimates.",
        fontsize=7.8,
        linespacing=1.3,
        color=style.COLORS["muted"],
        va="top",
    )
    fig.text(
        0.02,
        0.015,
        "Extension, not in the article. Source: the article's estimation panel; "
        "reports/replication/identification.json.",
        fontsize=7,
        color=style.COLORS["muted"],
        va="bottom",
    )
    style.save(fig, path)
