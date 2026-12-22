# Replication of Tables 2-7

This note describes **how** each published table of Bendinelli, Bettini &
Oliveira (2016, *Transportation Research Part A* 85, 39-52,
[`10.1016/j.tra.2016.01.001`](https://doi.org/10.1016/j.tra.2016.01.001)) is
assembled here, **what matches** and **what is recorded alongside**.

No number in this note is typed by hand: they all come from
`reports/replication/{results,summary,sensitivity}.json` and from
`reports/replication/tables.md`, written by `airline-delays estimate`, or from
`reports/summary.json`.

## 1. One source, one code path

The input to the estimation is the article's estimation panel: the panel on
which the authors estimated Tables 2-7, published in this repository at
`data/analysis/article_panel_route_month.parquet` (ADR-0020). It has 24,589
route-months × 52 columns, 209 routes, 144 months from 2002-01 to 2013-12,
curated once from the authors' final dataset (December 2015) by
`airline-delays article-panel`. The manifest
`data/analysis/article_panel_manifest.json` records the sha256 of the source
dataset and of the two published files, and the count of nulls per column.

On top of it, `airline-delays estimate` applies the filters of the do-files in
the order in which they appear (`reports/summary.json`, block
`estimation.sample`):

| Step | What it does | Observations | Routes |
|---|---|---|---|
| published panel | 2002-01 to 2013-12, all routes | 24,589 | 209 |
| `drop if fsc_oddsarr==.` | removes the route-month without the regressand of columns (1) and (2) | 20,655 | n/a |
| `findsingletons k ; drop if _count_k<=5` | removes the route with five or fewer observations | 20,630 | 190 |

The contract of the panel is `REQUIRED_COLUMNS`, in
`src/airline_delays/estimation/specification.py`: the article's own variable
names, because this layer is a port of a Stata specification and those are the
names that identify each regressor in the published tables. The `--panel` option
accepts another route-month panel that carries this contract; a panel that lacks
a column is refused by `PanelIncomplete`
(`src/airline_delays/estimation/loader.py`), which names what is missing. A
column that measures something *similar* to a published variable is not a
substitute: no alias is mapped. `tests/test_estimation.py` runs the filters,
Table 2 and column (1) of Table 3 on a synthetic panel built for this contract,
and checks, on the published panel, that the filters return the estimation
sample.

## 2. The sample, in the exact order of the do-files

The opening block of every table do-file is the same:

```stata
projbase 18 ; drop fe_* ; drop sz_* ; drop if fsc_oddsarr==. ;
findsingletons k ; drop if _count_k<=5 ; panelset ; effects k ; dummymonthreg
```

It is reproduced in `build_sample()` (`src/airline_delays/estimation/sample.py`).
Two details that look like redundancy and are not:

1. **The filter bites through the regressand of columns 1-2, not through that of
   the column.** `fsc_minsarr` and `fsc_minsp15arr` are never *missing*; what
   cuts is `drop if fsc_oddsarr==.`, imposed on purpose so that the six columns
   of a table run on exactly the same sample. Table 7 replaces the filter with
   `fsc_oddsdep`, and that is why its published N is 19,408/19,579 and not
   19,419/19,590.
2. **`drop fe_*` / `drop sz_*` followed by `effects k` / `dummymonthreg`
   exist because of the *singletons* cut.** The dummies stored in the dataset
   cover 209 routes; after the cut, 190 survive. Recreating them avoids columns
   that are identically zero.

The time dummies (`t_1..t_144`) and the 60 region×month seasonal dummies
(`sz_*`) are **rebuilt** from `ym`, `o_region` and `d_region` in `add_dummies()`
(`src/airline_delays/estimation/loader.py`), instead of being read from the
panel. The rule is `sz_{region}_m_{month} = 1` if the month is `mes` **and** the
route touches the region; each row switches on one or two dummies. The authors'
dataset carried the 1,052 generated dummies; the curation did not publish them
because the code reproduces them row by row
(`data/analysis/article_panel_manifest.json`, `columns_excluded`).

## 3. The estimation decisions, and the evidence for each

| Question | Decision | Basis |
|---|---|---|
| Kernel | Bartlett, `bandwidth=4` | `linearmodels` weights lag *j* by `1 − j/(bw+1)`; `ivreg2` with `bw(5)` weights by `1 − j/5`, j = 0..4. **4 here is 5 there.** And `bw(5)` is the `T^(1/3)` with `T = 144` that the article states. |
| Finite-sample correction | `debiased=True` | `ivreg2` without `small` divides by N; with `small`, by N-K, and only then prints an *F statistic*, which appears in the published tables. |
| Seasonal dummies | **included** | `dummymonthreg` creates them and `gregcontrols` does not mention them (§4.6 of the specification); the `.ado` that would decide was not delivered. The article speaks of *seasonality controls*; including them brings `maxcthhi` closer to the published coefficients and takes `rthhi` further from them. The choice is declared and measured in both directions (§7). |
| Fixed effects | explicit | The do-file uses neither `partial()` nor `xtivreg2`. 189 route dummies enter (one omitted against the constant) and `t_2..t_144`; exact collinearity is dropped by rank-revealing QR. |
| Endogenous variables | only `rthhi` and `maxcthhi` | The LCC dummies are **exogenous**. This contradicts the introduction of the article, which speaks of instrumenting *"all of the market structure variables"*, but the code is unequivocal, and it is what reproduces the published degrees of freedom of the J. |
| Instruments | two lists | 5 instruments in the ODDS block (J with 3 d.f.), 3 in the MINS block (J with 1 d.f.). **Do not unify.** Inverting the published (J, p-value) pairs, the implied degrees of freedom match exactly the lists of the do-files. This is the strongest evidence that the do-files delivered are the ones that generated the tables. |

The constants live in `src/airline_delays/estimation/specification.py`:
`INSTRUMENTS_ODDS`, `INSTRUMENTS_MINS`, `ENDOG`, `HAC_BANDWIDTH`, `DEBIASED`,
`WITH_SEASONALITY`, `SINGLETON_CUTOFF`.

## 4. Table by table

* **Table 2 (descriptives).** `corr` + `summ` of 13 variables on the filtered
  sample. At the two decimal places the article prints, the 13 minima and 11 of
  the 13 maxima re-estimated are equal to the published ones (`dailyflcong` max.
  78.8387 against 78.84; `fsc_minsarr` min./max. -9.8000/131.9118 against
  -9.80/131.91). The two maxima that differ are that of `dailyflncong`, 115.8108
  against 115.80, and that of `princident`, 0.2667 against 0.30. **This is what
  identifies each variable of the code with the column of the article**, instead
  of assuming it, and `princident` is the one that remains to be examined. The
  correlation triangle closes with a median absolute difference of 0.002 and a
  maximum of 0.012 over 91 cells (`reports/replication/tables.md`).
* **Table 3 (2SGMM, 6 columns).** The base model: three regressands (ODDS,
  MINS, MINS > 15) × two specifications (without and with the LCC dummies).
* **Table 4 (robustness, 7 columns, all ODDS).** The map of omissions comes from
  `_tab3.do` and matches the published one cell by cell: (2) drops `rthhi`; (3)
  drops `maxcthhi`; (4) drops both **and** switches to OLS: it is the only
  column without identification statistics, and the only one with the larger
  sample, because it does not need the lagged instruments; (5) drops weather,
  incidents, connections and the city's maximum delay; (6) drops `dailyflncong`;
  (7) drops the two flight counts.
* **Table 5 (LIML).** Same sample, same regressors, different estimator.
  `linearmodels.iv.IVLIML` exposes Sargan, not Hansen's J; here the J comes from
  `hansen_j()` (`src/airline_delays/estimation/estimators.py`), which evaluates
  the optimal HAC weighting matrix at the LIML residuals. That is what `ivreg2`
  prints for any robust estimator, and it is why the published J of Table 5 is
  almost equal to that of Table 3.
* **Table 6 (OLS).** The article's own demonstration that ignoring endogeneity
  **reverses the sign of the two HHIs** in columns (1) and (2), regressand
  `ODDS`. The 4 published reversals all replicate
  (`hhi.n_inversion_replicates`): `rthhi` comes out negative in OLS and positive
  in 2SGMM, and `maxcthhi` goes the opposite way. The central argument of the
  article holds.
* **Table 7 (departures).** Table 3 with the departure regressands and the
  corresponding sample filter.

## 5. Kleibergen-Paap: why it had to be written from scratch

**No Python package implements the `rk` statistic** of Kleibergen and Paap
(2006, *Journal of Econometrics* 133, 97-126). Verified by inspecting the
installed code, not only the documentation: `linearmodels` 7.0 gives the
first-stage partial F and partial R², Hansen's J, Wu-Hausman and Sargan, and no
occurrence of *kleibergen*, *ranktest* or *cragg*; `pyfixest` has the
Olea-Pflueger effective F for **one** endogenous variable; `ivmodels` has a
Cragg-Donald rank test and the Kleibergen (2002) LM **for β**, which is a
parameter test, not a rank test. Outside Python: `ranktest` (Stata) and
`ivreg2r` (R).

`src/airline_delays/estimation/kp.py` writes it from the article. With `Ỹ` and
`Z̃` the endogenous variables and the excluded instruments after partialling out
the included regressors:

```
Π̂    = (Z̃′Z̃)⁻¹ Z̃′Ỹ
Θ̂    = (Z̃′Z̃/N)^{1/2} · Π̂ · Σ̂_vv^{-1/2}
W_Θ  = (Σ̂_vv^{-1/2} ⊗ (Z̃′Z̃/N)^{1/2}) · W_Π · (·)′
SVD    Θ̂ = U S V′ ;  A⊥ = U[:, q:] ,  B⊥ = V[:, q:]
rk     = N · vec(A⊥′Θ̂B⊥)′ [ (B⊥ ⊗ A⊥)′ W_Θ (B⊥ ⊗ A⊥) ]⁻¹ vec(A⊥′Θ̂B⊥)
```

Three traps:

1. **The normalisation matters.** The partitioning of the SVD is not invariant
   to the metric: using raw `Π̂` gives another number.
2. **`q = k₂−1`** is the *under*identification test (the *KP statistic* of the
   tables); the degrees of freedom `(L−q)(k₂−q)` give 4 in the ODDS columns and
   2 in the MINS ones.
3. **LM and Wald are two versions of the same `rk`.** The LM uses the residuals
   of the reduced form **restricted to rank q** in the covariance matrix; the
   Wald uses the unrestricted ones and, divided by L and multiplied by
   `(N−K₁−L)/N`, becomes the *Weak KP statistic*. That factor is the one
   `ivreg2` applies, with `K₁` the included exogenous variables; the *Weak CD
   statistic*, the Cragg-Donald Wald over L, carries it too. `ivreg2` reports one of each.

### The validation does not depend on another implementation of the same thing

With the covariance of `√N vec(Π̂)` in i.i.d. form, `W_Θ` becomes the identity
and, under the hypothesis `q = k₂−1`, the two versions have to collapse into
quantities with a closed formula:

* the **Wald** into the Cragg-Donald statistic, `N·λ/(1−λ)`;
* the **LM** into Anderson's canonical correlation statistic, `N·λ`,

with λ the smallest squared canonical correlation. The two identities hold **to
machine precision**, for several problem shapes, against `cragg_donald()` in the
same file, which goes through a QR of each block and an SVD of the projections
and **shares no code** with `kp_rk()` (symmetric square root, Kronecker product,
pseudo-inverse). If the normalisation of `Θ̂` were wrong, neither of the two
would close. It is in `tests/test_estimation_kp.py`.

Against the published values (`reports/replication/tables.md`, row "KP
statistic (rk LM)"): in the ODDS columns the implementation gets the level right
(+3.3% to +6.4%) and the internal structure: the Wald/LM ratio implicit in the
published values reappears in the replica. In the MINS columns the distance is
larger (+18.7% to +31.0%), because with 3 instruments and 2 endogenous variables
the system is almost exactly identified and the statistic becomes very sensitive
to N.

## 6. What matches

The scoreboard of `reports/summary.json` (block `estimation`), computed by
`airline-delays estimate` from `reports/replication/results.json`:

| Measure | Value | Key |
|---|---|---|
| coefficients compared in the five regression tables | 306 | `totals.coefficients` |
| with the same sign as the published one | 302 | `totals.sign_agreement` |
| with the same verdict at 5% as the published one | 296 | `totals.same_verdict_5pct` |
| within half a published standard error | 259 (84.6%) | `totals.within_half_se`, `totals.within_half_se_pct` |
| largest single deviation, in published standard errors | 0.94 | `totals.max_difference_in_se` |
| comparisons of the sign reversal of the HHIs (OLS × 2SGMM) | 12 | `hhi.n_comparisons` |
| reversals published; reproduced | 4; 4 | `hhi.n_inverted_published`, `hhi.n_inversion_replicates` |
| agreement on whether or not there is a reversal | 12 of 12 | `hhi.n_pattern_agrees` |
| median ratio of the standard errors, Table 3 | 0.946 | `tables.table3.median_se_ratio` |

The sign reversal of the HHIs between OLS and 2SGMM, the central argument of the
article, occurs in columns (1) and (2), regressand `ODDS`, and all 4 replicate.
In the other 8 (`MINS`, `MINS > 15`) OLS and 2SGMM already come out with the
**same** sign in the published table, and only the magnitude changes
(`reports/replication/tables.md`, "HHI sign inversion"). In the 24 columns that
report Hansen's J, none changes verdict at 5%: the same 22 do not reject
orthogonality and the same 2 reject it (`reports/replication/results.json`,
field `j_p` of each column). The re-estimated standard errors come out
systematically below the published ones: in Table 3, 51 of the 60
(`results.json`, `replicated_se` against `published_se`).

**Note on the sample.** The published tables report N between 19,408 and 19,590
(`estimation.n_obs_published_range`); the re-estimation on the published panel,
with the filters of section 2, gives N between 20,447 and 20,630
(`estimation.n_obs_replicated_range`), 5.3% more
(`estimation.n_obs_excess_pct`). The two values are recorded side by side in
each column of `reports/replication/tables.md` and in
`reports/replication/summary.json` (`n_obs`); no filter is reconstructed to
bring them closer (ADR-0020).

**Statistics that are not comparable.** The *F statistic* of the published
tables is the joint Wald of `ivreg2` over about 340 regressors, under a
convention of its own; the `linearmodels` analogue does not measure the same
thing, and the cell is left empty on purpose. Hansen's J, the adjusted R² and
the RMSE of each column are in `reports/replication/tables.md`, published and
re-estimated side by side.

## 7. Sensitivity

One axis: the 60 region×month seasonal dummies, a pure specification switch
(`reports/replication/sensitivity.json`). In columns (1) and (2) of Table 3,
`rthhi` goes from 0.8843 to 0.8661 and from 0.9028 to 0.8876 without them;
`maxcthhi`, from -1.4551 to -1.4078 and from -1.4839 to -1.4371. No sign
changes.

The delay *outlier* threshold (ADR-0008) does not vary here: it acts at flight
level, before aggregation, and the article's estimation panel arrives
aggregated. That parameter belongs to the reconstruction pipeline
(`docs/notes/features.md`).

## 8. Scope

* **The instruments are columns of the published panel.** The seven
  Hausman-type instruments (`h1_maxcthhi`, `h2_maxcthhi`, `h3_maxcthhi`,
  `lnh1_maxcthhi`, `l1h1_maxcthhi`, `l1h2_maxcthhi`, `h2_rthhi`) are the
  authors' spatial construction and enter the estimation as they are;
  `src/airline_delays/schema/columns.py` documents each one in the
  `article_panel` layer.
* **`_tab7.do`.** It replaces `maxcthhi` with a passenger-weighted city HHI and
  does not correspond to any published table; it is not re-estimated.
* **Equation (22) of the 2013 monograph** answers another question, in another
  unit, and is not re-estimated (`docs/notes/monograph-2013.md`).

## How to run

```bash
# everything: the six tables, the scoreboard and the sensitivity grid (less than a minute)
uv run airline-delays estimate

# a single table
uv run airline-delays estimate --tables table2,table3

# another panel that carries the REQUIRED_COLUMNS contract, writing outside reports/
uv run airline-delays estimate --panel /path/to/other_panel.parquet --outdir /tmp/output

# rebuild summary.json and tables.md from results.json, without re-estimating
uv run airline-delays estimate --rescore

```

`just estimate` is the same thing as the first command. The published numbers
are re-extracted from the text of the article by
`src/airline_delays/estimation/published.py` (`--source-text`), which writes
`src/airline_delays/estimation/published.json`.
