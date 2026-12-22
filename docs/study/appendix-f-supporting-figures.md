# Appendix F. Supporting figures

This appendix holds the five figures that illustrate a step already made in
words and numbers in chapters 1 and 3 of the study of Bendinelli, Bettini &
Oliveira (2016, *Transportation Research Part A* 85, 39-52, doi
10.1016/j.tra.2016.01.001). The reader gets each figure with what to look for
and the section it supports. The figures keep their numbers, 2, 3, 4, 5 and 8;
the other six stay in the chapters. All are stylised drawings of a model.
Nothing here is estimated, and none is a figure of the article.

Figures 2 to 5 are parametric redrawings after Cohen and Coughlin (2003) and
Cohen, Coughlin and Ott (2009), not copied. In them PMC is the private marginal
cost of a flight, SMC the social marginal cost and MB the marginal benefit.

## Figure 2: marginal benefit under uncertainty

This figure supports chapter 1, section 3
([01-the-economics-of-congestion.md](01-the-economics-of-congestion.md)), on
the choice between a toll and a quota when the regulator does not know the
benefit.

![Figure 2. Marginal benefit under uncertainty](../../reports/theory/figures/fig2_uncertainty.svg)

*What to see: with the realised benefit above the expected one, the quota
leaves too few flights (triangle ABC) and the toll leaves too many (triangle
CEF); the smaller of the two triangles points to the instrument that errs less.
Coordinates in `reports/theory/figures.json`, key `fig2`.*

## Figure 3: marginal costs before and after an expansion

This figure supports chapter 1, section 4
([01-the-economics-of-congestion.md](01-the-economics-of-congestion.md)), on
what a larger airport does to congestion.

![Figure 3. Social and private marginal cost before and after an expansion](../../reports/theory/figures/fig3_expansion.svg)

*What to see: the same cost curves before and after the threshold jumps. With
elastic demand the equilibrium follows the capacity and remains congested; with
inelastic demand it stays put and the queue disappears. Coordinates in
`reports/theory/figures.json`, key `fig3`.*

## Figure 4: expansion with network externalities

This figure supports chapter 1, section 5
([01-the-economics-of-congestion.md](01-the-economics-of-congestion.md)), on
the benefit that a spoke airport brings to the network and does not count.

![Figure 4. Airport expansion taking network externalities into account](../../reports/theory/figures/fig4_network_externality.svg)

*What to see: the local marginal benefit stops at $`Q_0`$; the social benefit,
which includes the network, justifies $`Q_1`$; the vertical distance between
the two curves at $`Q_1`$ is the subsidy. Coordinates in
`reports/theory/figures.json`, key `fig4`.*

## Figure 5: congestion and network externalities together

This figure supports chapter 1, section 5
([01-the-economics-of-congestion.md](01-the-economics-of-congestion.md)), on
the two externalities that point to opposite sides.

![Figure 5. Congestion and network externalities](../../reports/theory/figures/fig5_congestion_and_network.svg)

*What to see: correcting only the congestion would reduce the volume from 60 to
52 flights; correcting only the network would increase it to 73.3; correcting
both, the optimum is 60, the market volume. The figure is calibrated so that its
two effects cancel: the social marginal benefit is drawn as $`120 - Q`$ against
a local one of $`100 - Q`$, and that gap of 20 per flight equals the marginal
external cost at 60 flights, the distance between the social cost of 60 and the
private cost of 40. The coincidence is an assumption of the drawing, not a
result. Coordinates in `reports/theory/figures.json`, key `fig5`.*

## Figure 8: comparative statics in the curvature of the cost

This figure supports chapter 3, section 10
([03-the-congestion-game.md](03-the-congestion-game.md)), on what changes when
the marginal cost of congestion accelerates.

![Figure 8. Comparative statics in the curvature of the congestion cost](../../reports/theory/figures/fig8_cost_curvature.svg)

*What to see: $`\lambda^{*}`$ and $`T_1^{*}/\mathrm{MCD}^{*}`$ at the symmetric
optimum as $`q`$ goes from 0 to 4, from 0.5 to 0.5825 and from 0.75 to 0.7912.
The figure repeats its table: both series are columns of the table of chapter 3,
section 10, and it adds no number to it. Coordinates in
`reports/theory/figures.json`, key `fig8`.*

## Where to check

- `reports/theory/figures.json`: `figures.fig2` to `figures.fig5` and
  `figures.fig8`, each with its `quantities` and, for Figures 2 to 5, its
  `curves` and `points`. For Figure 5, `points.market` and `points.both` give
  the private cost of 40 and the social cost of 60 at 60 flights.
- `reports/theory/model.json`, `comparative_statics.cost_curvature`: the table
  that Figure 8 repeats.
- `src/airline_delays/theory/figures.py`: the code that draws the figures;
  `just theory` rewrites them, and `tests/test_theory.py` fails when the
  committed copies are stale.
- Full references in [bibliography.md](bibliography.md).
