# The README outline

`README.md`, the main page, follows this skeleton: these H2s in this order,
these tables, these numbers, each number a value of `reports/summary.json`,
named below by its key. `README.pt-BR.md` does not follow it: it is a short
Portuguese summary that points to the English pages (ADR-0024). The skeleton
is led by the unification of the two literatures (ADR-0028). The H2s Overview,
Quickstart, Reproducing, Citation and License are the ones the `research`
profile of the docs lint requires.

## Header

- `# airline-delays`
- Badges (first 40 lines): CI, License MIT, Data CC BY 4.0, DOI (the article's
  `doi.org/10.1016/j.tra.2016.01.001` until Zenodo mints the software DOI).
- The identity line `> **Tier:** \`C\` · **Class:** \`Research\`` (required by
  the docs lint; keep verbatim).
- The language switch: `[English](README.md) · [Português](README.pt-BR.md)`.
- One bold tagline: two literatures on airline delays, one equation, one game;
  the same sentence as the `description` of `.sapians-repo.yml` and of
  `pyproject.toml`.
- One line with the address of the study page, studies.sapians.com.br/airline-delays.

## Overview

Three paragraphs: the two literatures and why their predictions have opposite
signs; the article that puts both concentrations in one equation, cited in full;
what the repository gathers around it, with the two labels, **[Extension]** and
**[Formalisation]** (ADR-0027), and who publishes it.

### The finding: concentration cuts both ways
The figure `reports/exhibits/figures/magnitudes.svg`, labelled as an extension
(the article reports log-odds, not points). The mean share of late flights
(`exhibits.mean_share_late`) and the points that a typical rise in each
concentration goes with, on the re-estimated coefficients that the figure draws
and then on the published ones
(`exhibits.concentration_pp.{rthhi,maxcthhi}.within_route_sd.{re_estimated,published}.points`). The
two-row table, Table 3 column (2) (2SGMM) against Table 6 column (2) (OLS):
`published.table3.col2.{rthhi,maxcthhi,lcc,maxalccfu}.{b,se,stars}` and
`published.table6.col2.*`, with `n_obs`. How the article reads the two
coefficients, in its own terms and with its section. The low-cost carrier, as
guarded as the article is.

### Two literatures, one equation
The table of chapter 4, section 1: mechanism, concentration in the equation,
what each literature assumes, hypothesis, and the sign in the baseline. No
number.

### One game for both
The figure `reports/theory/figures/unified_two_concentrations.svg`. Chapter 9
as exposition after the fact, not a test (ADR-0027): `theory.unified.n_checks`.
The foundations (`theory.n_identities`) and the three extensions of the game
(`theory.extensions.n_checks`), none of them tested on data.

### Beyond the article: the two signs under other choices
Labelled **[Extension]**. The article's own choice of errors first, with its
section. Three rows of the baseline re-estimated here
(`robustness.table3_col2.{hac_4,route,city_pair}.{rthhi,maxcthhi}.{b,se}` and
`weak_kp_f`). The signs under all seven choices; the specification curve
(`robustness.specification_curve.n_specifications`,
`robustness.specification_curve.{rthhi,maxcthhi}.instrumented.{n,articles_sign,articles_sign_5pct}`).
Then one paragraph on the instruments: the Anderson-Rubin sets, the instrument
the minutes column rests on, and the route-months the log-odds drops
(`robustness.identification.dropped_route_months.share_is_0_or_1`). No verdict
word (ADR-0027, item 2).

## How the work evolved

First the two tracks, said once and before any score: the article's two-step GMM,
on route-months, explains and is never given a prediction score; the model of
single flights predicts and says nothing about the article's coefficients. Then one
table, a row for each step, in reading order and not by date (`CHANGELOG.md` has
the dates): the step, the question it asks, what it gave (one value or range of the
summary, or none), where to read it. No column compares the two tracks.

To explain:

1. the article's estimator and the replication
   (`estimation.totals.{sign_agreement,coefficients}`);
2. the record rebuilt in the open, a recorded rule for each data problem
   (`reconstruction.panel.rows`, `reconstruction.staged.rows`);
3. the two signs under other choices, **[Extension]**
   (`robustness.specification_curve.{rthhi,maxcthhi}.instrumented.n`);
4. the controls entered flexibly, **[Extension]**: no number, no coefficient was
   estimated (ADR-0031);
5. one game for the two literatures, **[Formalisation]** (`theory.unified.n_checks`);
6. its three extensions, **[Extension]** (`theory.extensions.n_checks`);
7. the five discussions first written by language models, **[Extension]**
   (`theory.discussions.n_checks`, ADR-0029 and ADR-0030);
8. the carriers that learn, **[Extension]**: no number, the protocol closed it
   (ADR-0032).

To predict, **[Extension]**, the ladder, each with its AUC range of the day ahead:

1. the simple rule (`prediction.rolling.baselines.route_prevalence_l1.*`);
2. the linear model (`prediction.ladder.horizons.D-1.linear.*`);
3. one tree (`prediction.ladder.horizons.D-1.one_tree.*`);
4. boosted trees, the stored run (`prediction.rolling.horizons.D-1.*`);
5. boosted trees with settings from a search, each year the mean of five seeds
   (`prediction.tuning.horizons.D-1.chosen.auc_{min,max}`).

## What is here

A table from what the reader wants to the page to start at, then the four
products, one line each, with the path: the article's estimation panel and the
replication of Tables 2-7 (`article_panel.rows/columns`); the open
reconstruction panel (`reconstruction.panel.rows/columns/routes/months/nodes`,
from `reconstruction.staged.rows` legs in `reconstruction.raw.files` files);
the theory; the delay predictor (`prediction.rows`, `prediction.features_d1`).
One sentence: the two panels share one set of definitions recorded in
`DECISIONS.md`.

## Quickstart

`git clone`, `uv sync`, `just demo` (offline, the fixture of `fixture.legs`
legs, seconds); `just estimate` re-estimates Tables 2-7 on the committed
article panel; `just theory` derives and checks the model, the game and its
extensions; Python 3.12 via `uv`.

## Reproducing

The pipeline table: stage · `just` recipe · reads -> writes · wall time
(`reconstruction.raw.fetch_minutes`, `reconstruction.fact.seconds`,
`reconstruction.panel.seconds`, `prediction.runtime_seconds`). Stages: fetch,
stage, reference, fact, panel, article-panel, estimate, robustness,
event-study, predict-dataset / predict, theory, exhibits / summary, and one row
for the pilots that are run by hand. The times
of the offline recipes are not on this page: they are measured in
`reports/requirements.json` and shown in Appendix B. Machine line (16 GB, 10
cores, year by year). `uv run airline-delays --help`.

## Results at a glance

(a) Replication scorecard, five rows (`estimation.tables.table3..table7.*`) and
the totals sentence (`estimation.totals.*`, `estimation.hhi.*`). (b) Theory:
the three layers and their checks (`theory.n_identities`, `theory.n_figures`,
`theory.unified.n_checks`, `theory.extensions.n_checks`), the leader flies at
least twice the follower's flights, the leader's toll
(`theory.leader_toll_share_linear`) and the single toll of two thirds; then,
labelled **[Extension]**, the five discussions of Appendix G
(`theory.discussions.n_checks`, ADR-0029 and ADR-0030) and the archive of
their sessions under `discussions/`.
(c) Prediction, labelled **[Extension]**: the ladder as a table, model · AUC range
over the rolling folds at each horizon
(`prediction.rolling.baselines.route_prevalence_l1.*`,
`prediction.ladder.horizons.{D-1,H-1}.{linear,one_tree}.*`,
`prediction.rolling.horizons.{D-1,H-1}.auc_{min,max}`); that the linear model is
not the article's estimator; why it scores close to the trees
(`prediction.ladder.linear_share_of_auc_gain`), with Appendix A, section 9; the two
rows of the search over the settings, the stored ones fitted again and the chosen
ones (`prediction.tuning.horizons.{D-1,H-1}.{stored,chosen}.auc_{min,max}`), kept
apart in words from the stored run; where the settings were chosen, the counts
(`prediction.tuning.horizons.{D-1,H-1}.{auc,brier,pr_auc}.{gain,loss}`), the criterion, and
that the predictor's settings do not change, with Appendix A, section 10; then at
most three sentences, with no number, on the reviewer's discussion, with the note; the
linked
inbound-leg subset (`prediction.rolling.horizons.H-1.linked_subset_auc_*`,
`prediction.rolling.linked_share_min/max`); the horizon named for what it
knows (ADR-0026).

## Data availability

What is in git (both panels, the fact table, the two projections, the 13
curated external tables, the manifests: `registry.columns_total` columns
across `registry.layers` layers in `docs/dictionary.md`; `datapackage.json`),
what is regenerated (`data/raw`, `data/staged`, `data/derived`) and what goes
to Zenodo; the "Which panel?" box. The sources are not listed on this page:
one sentence points to `docs/data-availability.md`. Licence per layer with the
ANAC attribution string; TIER Protocol in four lines.

## Learn more

`docs/study/` (the study: an overview, nine chapters in four parts, seven
appendices), `docs/extensions/`, `docs/notes/`, `DECISIONS.md`, `reports/` (the
generated results of each stage). The study page comes first in the list. The
sibling repository `citation-audit`.

## Citation

The fenced BibTeX block with the article and the software entries; one line on
`CITATION.cff`; the dataset citation of the estimation panel: Bendinelli,
W. E.; Bettini, H. F. A. J.; Oliveira, A. V. M. (2016 data; 2026 release).
*Estimation panel of "Airline delays, congestion internalization and non-price
spillover effects of low cost carrier entry"*, route x month, 2002-2013.
Curated and published by W. E. Bendinelli. CC BY 4.0. DOI to follow the Zenodo
deposit.

## License

MIT for code; CC BY 4.0 for text and curated data (both panels, the external
tables); the raw VRA records are ANAC's, redistributed as "ANAC, Voo Regular
Ativo (VRA), via dados.gov.br".

## Use and limits

Scope, in plain terms: a research dataset for 2000-2013; not a live predictor;
the IAC 1504 taxonomy retired around 2020; the reconstruction panel does not
carry the article's passenger-weighted concentration terms, the codeshare
dummy, the declared-capacity congestion counts or the instruments
(`reconstruction.article_columns_missing`, rendered as a list); the game and
its extensions are exposition and derivation, not estimates; every number on
the page is printed by `airline-delays summary`. A closing paragraph, with no
number, names what the predictor leaves for later: the decision on the settings the
search chose, with the two checks that come before it, a neural network, boosting
libraries beyond the closed comparison, calibrated probabilities, drift between
years, and a second implementation of the pipeline in another language.
