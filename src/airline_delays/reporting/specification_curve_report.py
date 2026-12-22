"""[Extension] The command behind Appendix E, and the two figures of its specification curve.

The numbers come from :mod:`airline_delays.estimation.robustness`,
:mod:`airline_delays.estimation.exclusion`, :mod:`airline_delays.estimation.identification` and
:mod:`airline_delays.estimation.specification_curve`. The figures use the house style, which
lives above the estimation layer (`docs/architecture.md`), so the command that runs the four
and draws lives here. The figure of the confidence sets is in
:mod:`airline_delays.reporting.identification_report`.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import numpy as np

from airline_delays import paths
from airline_delays.estimation import exclusion, identification, robustness
from airline_delays.estimation import specification_curve as curve
from airline_delays.estimation.compare import VERDICT_STARS, stars_of
from airline_delays.reporting import identification_report
from airline_delays.theory import sapians_style as style

NAMES = {"rthhi": "Route concentration", "maxcthhi": "City concentration"}
UNITS = {"odds": "Odds of delay (log-odds)", "minutes": "Minutes of delay"}
ROWS = ("estimator", "variance", "sample", "low_cost", "maxprdel")
#: The class of a specification: the article's sign inside 5%, zero inside, the other sign.
SHADES = {
    1: style.COLORS["blue"],
    0: style.COLORS["muted_light"],
    -1: style.COLORS["terracotta"],
}


def figure_path(name: str, outdir: Path | None = None) -> Path:
    base = outdir if outdir is not None else paths.REPLICATION_REPORTS
    return base / "figures" / f"specification_curve_{name}.svg"


def title(d: dict[str, Any], name: str) -> str:
    """The finding in counts, instrumented and least squares apart."""
    own = "positive" if curve.ARTICLE_SIGN[name] > 0 else "negative"
    cells = d["tally"][name]["by_choice"]["estimator"]
    n, sign, inside = (
        cells["gmm2s"][key] + cells["liml"][key] for key in ("n", own, f"{own}_5pct")
    )
    ols = cells["ols"]
    return (
        f"{NAMES[name]}: {own} in {sign} of {n} instrumented specifications, "
        f"{inside} of them inside 5%.\nBy least squares, {own} in {ols[own]} of {ols['n']}."
    )


def draw(d: dict[str, Any], name: str, path: Path) -> None:
    """Coefficients sorted with their intervals, one panel per outcome, and the choices below."""
    style.apply()
    fig, axes = style.plt.subplots(
        2, 2, figsize=(9.6, 8.2), sharex="col", height_ratios=[1.0, 1.05], squeeze=True
    )
    fig.subplots_adjust(left=0.235, right=0.985, top=0.855, bottom=0.095, wspace=0.13, hspace=0.04)
    labels = [(choice, value) for choice in ROWS for value in d["meta"]["choices"][choice]]
    heights, y = {}, 0.0
    for index, (choice, value) in enumerate(labels):
        if index and choice != labels[index - 1][0]:
            y += 0.7
        heights[(choice, value)] = y
        y += 1.0
    for column, outcome in enumerate(d["meta"]["choices"]["outcome"]):
        top, below = axes[0][column], axes[1][column]
        specs = [
            s for s in d["specifications"] if s["outcome"] == outcome and s["estimates"] is not None
        ]
        specs.sort(key=lambda s: s["estimates"][name]["b"])
        b = np.array([s["estimates"][name]["b"] for s in specs])
        half = exclusion.Z95 * np.array([s["estimates"][name]["se"] for s in specs])
        inside = np.array([stars_of(m, h / exclusion.Z95) for m, h in zip(b, half, strict=True)])
        group = np.where(inside >= VERDICT_STARS, np.sign(b) * curve.ARTICLE_SIGN[name], 0).astype(
            int
        )
        place = np.arange(1, len(specs) + 1)
        for key, shade in SHADES.items():
            seen = group == key
            if not seen.any():
                continue
            # One broken line for all the intervals of a class keeps the file small.
            xs = np.column_stack([place[seen], place[seen], np.full(seen.sum(), np.nan)]).ravel()
            ys = np.column_stack(
                [(b - half)[seen], (b + half)[seen], np.full(seen.sum(), np.nan)]
            ).ravel()
            top.plot(xs, ys, color=shade, linewidth=0.8, alpha=0.45, zorder=2)
            top.plot(place[seen], b[seen], ".", color=shade, markersize=3.2, zorder=3)
            for (choice, value), height in heights.items():
                chosen = place[seen & np.array([s[choice] == value for s in specs])]
                line = np.column_stack([chosen, chosen, np.full(len(chosen), np.nan)]).ravel()
                tick = np.tile([height - 0.33, height + 0.33, np.nan], len(chosen))
                below.plot(line, tick, color=shade, linewidth=0.8, zorder=2)
        top.axhline(0, color=style.COLORS["dark"], linewidth=0.8, zorder=1)
        article = next(i for i, s in enumerate(specs) if curve.is_article(s))
        for ax in (top, below):
            ax.axvline(
                place[article], color=style.COLORS["dark"], linewidth=0.7, linestyle=":", zorder=1
            )
        top.plot(
            place[article],
            b[article],
            "D",
            color=style.COLORS["dark"],
            markersize=5,
            zorder=5,
        )
        top.set_title(UNITS[outcome], fontsize=9, pad=6)
        top.tick_params(axis="x", length=0)
        top.margins(x=0.015)
        below.set_ylim(y - 0.4, -0.7)
        below.grid(False)
        below.set_yticks(list(heights.values()))
        below.tick_params(axis="y", length=0)
        if column:
            below.set_yticklabels([])
        else:
            below.set_yticklabels(
                [d["meta"]["choices"][c][v].replace("`", "") for c, v in heights], fontsize=7.2
            )
        below.set_xlabel(f"Specification, sorted by coefficient (1 to {len(specs)})")
    axes[0][0].set_ylabel("Coefficient and 95% interval")
    fig.text(
        0.012, 0.985, title(d, name), fontsize=11, fontweight="bold", va="top", linespacing=1.3
    )
    other = "negative" if curve.ARTICLE_SIGN[name] > 0 else "positive"
    fig.text(
        0.012,
        0.915,
        "Blue: the article's sign, interval without zero. Grey: interval with zero. "
        + (
            "Terracotta: the other sign, interval without zero. "
            if d["tally"][name]["all"][f"{other}_5pct"]
            else "None has the other sign and an interval without zero. "
        )
        + "Diamond: the article's choice.",
        fontsize=7.8,
        color=style.COLORS["muted"],
        va="top",
    )
    fig.text(
        0.012,
        0.01,
        "Extension, not in the article. Source: the article's estimation panel; "
        "reports/replication/specification_curve.json.",
        fontsize=7,
        color=style.COLORS["muted"],
        va="bottom",
    )
    style.save(fig, path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="airline-delays robustness",
        description=(
            "Extension: the article's 2SGMM columns under other inference choices, with nearly "
            "excluded instruments, with weak-instrument sets, and the specification curve"
        ),
    )
    parser.add_argument("--panel", default=None, help="Defaults to the committed article panel")
    parser.add_argument("--outdir", default=None, help="Defaults to reports/replication/")
    args = parser.parse_args(argv)
    outdir = Path(args.outdir) if args.outdir else None
    options = [f"--{key}={value}" for key, value in vars(args).items() if value]
    robustness.main(options)
    nearly = exclusion.run(args.panel, outdir=outdir)
    for column, block in nearly["columns"].items():
        for name in robustness.HHI:
            least = block["by_covariance"][robustness.ARTICLE.key][name]["smallest_delta"]
            print(
                f"3({column}) {name}: interval includes zero from delta "
                f"{least['normal']:.4f} (normal), {least['bounded']:.4f} (bounded)"
            )
    left_open = identification.run(args.panel, outdir=outdir)
    identification_report.draw(left_open, identification_report.figure_path(outdir))
    print(identification_report.title(left_open).replace("\n", " "))
    d = curve.run(args.panel, outdir=outdir)
    for name in NAMES:
        draw(d, name, figure_path(name, outdir))
        print(title(d, name))
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI entry point
    raise SystemExit(main())
