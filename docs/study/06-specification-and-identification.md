# Specification and identification: 2SGMM, instruments, HAC and Kleibergen-Paap

This chapter writes out the econometrics of Bendinelli, Bettini & Oliveira
(2016, *Transportation Research Part A* 85, 39-52, doi
10.1016/j.tra.2016.01.001) in full, with the definitions of this repository's
column registry. By the end of it, the reader knows what the six regressands
are and why the main one is a log-odds; what the estimated equation is,
regressor by regressor; how the route, time and seasonal dummies are rebuilt by
the code; which the seven instruments are and why there are two lists; what
2SGMM, LIML and OLS do differently and how the HAC standard errors are
computed; in what order the article's sample filters apply; what the
Kleibergen-Paap statistic tests and how it was written and validated here; and
how to read a column of Table 3. From here on, "the article". The economics
behind each regressor is chapter 4
([04-from-the-model-to-the-hypotheses.md](04-from-the-model-to-the-hypotheses.md));
the data are chapter 5 ([05-the-data.md](05-the-data.md)); the results, chapter
7 ([07-results-and-replication.md](07-results-and-replication.md)).

## 1. The regressands

The unit of observation is the route-month $`(r, t)`$: a directional pair of
nodes in a month, in the article's estimation panel. The delay measured is that
of the full-service carriers (TAM, the Varig group until 2007-03, Transbrasil
and Vasp), because the question is what market structure does to the delay of
the incumbents. Let $`p_{rt}`$ be the proportion of these carriers' arrivals in
the route-month that are more than 15 minutes late. The main regressand is its
log-odds:

```math
\mathrm{ODDS}_{rt} = \ln\frac{p_{rt}}{1 - p_{rt}} \tag{6.1}
```

The transformation takes the interval $`(0, 1)`$ to the whole real line, treats
being late and not being late symmetrically, and makes a coefficient an effect
on the logarithm of the odds, comparable across routes with different levels of
delay. It has a cost: it does not exist when $`p_{rt}`$ is 0 or 1. That is why
`fsc_oddsarr` has 3,934 nulls in the panel, and that is why the sample filter
of section 7 bites through it.

| Article's label | Column | Definition (`docs/dictionary.md`, layer `article_panel`) | Where it enters |
|---|---|---|---|
| ODDS | `fsc_oddsarr` | $`\ln[p/(1-p)]`$ of the proportion $`p`$ of arrivals of the full-service carriers more than 15 minutes late; null when $`p`$ is 0 or 1 | Tables 3, 5 and 6, columns (1) and (2); the whole of Table 4 |
| MINS | `fsc_minsarr` | mean arrival delay, in minutes, of these carriers' flights over the flights performed in the route-month; early arrivals keep their sign, and the mean can be negative | Tables 3, 5 and 6, columns (3) and (4) |
| MINS > 15 | `fsc_minsp15arr` | as MINS, counting only the minutes beyond 15 of each flight | Tables 3, 5 and 6, columns (5) and (6) |
| ODDSD | `fsc_oddsdep` | the departure counterpart of ODDS | Table 7, columns (1) and (2) |
| MINSD | `fsc_minsdep` | the departure counterpart of MINS | Table 7, columns (3) and (4) |
| MINSD > 15 | `fsc_minsp15dep` | the departure counterpart of MINS > 15 | Table 7, columns (5) and (6) |

The proportions behind the two ODDS, `fsc_prdelarr` and `fsc_prdeldep`, travel
in the panel next to the regressands.

## 2. The equation

There is a single specification, repeated with three regressands and with or
without the two low-cost dummies. In compact notation, with $`y_{rt}`$ one of
the regressands of section 1:

```math
y_{rt} = x_{rt}'\beta + \gamma_1\,\mathrm{rthhi}_{rt} + \gamma_2\,\mathrm{maxcthhi}_{rt} + \delta_1\,\mathrm{lcc}_{rt} + \delta_2\,\mathrm{maxalccfu}_{rt} + \alpha_r + \theta_t + \phi_{g(r),\,m(t)} + \varepsilon_{rt} \tag{6.2}
```

The terms, in the order in which the article prints them:

| Symbol | Column | Label printed by the article | Definition | Role |
|---|---|---|---|---|
| $`x_{rt}`$ | `dailyflcong` | Nr flights in congested hours | scheduled flights per day on the route in the hours the article classifies as congested at the endpoint airports, by declared capacity (ADR-0007) | exogenous |
| $`x_{rt}`$ | `dailyflncong` | Nr flights in uncongested hours | the complement of `dailyflcong` | exogenous |
| $`x_{rt}`$ | `prwheather` | Prop flights with bad weather | share of the route-month's flights with a justification code in the article's weather-and-restricted-airport set (ADR-0005) | exogenous |
| $`x_{rt}`$ | `princident` | Prop flights with incidents | share with code DF, DG, HB, MA or TD | exogenous |
| $`x_{rt}`$ | `pr_connc` | Prop flights held for late connections | share with code RA, aircraft rotation, which the article reads as waiting for connecting passengers | exogenous |
| $`x_{rt}`$ | `maxprdel` | Max prop city delayed flights | the larger of the proportions of delayed flights of the two endpoint cities in the month, all airlines | exogenous |
| $`x_{rt}`$ | `cshare` | Codeshare agreement | 1 while a codeshare agreement covered the route (TAM-Varig, 2003-2005) | exogenous |
| $`\gamma_1`$ | `rthhi` | HHI city-pair | Herfindahl index of the route over paying passengers by airline | endogenous |
| $`\gamma_2`$ | `maxcthhi` | HHI max endpoint cities | the larger passenger HHI of the two endpoint cities | endogenous |
| $`\delta_1`$ | `lcc` | LCC presence city-pair | 1 when Gol or Azul sold tickets on the route in the month; equal to max(`pres_glo`, `pres_azu`) | exogenous; only in columns (2), (4) and (6) and in Table 4 |
| $`\delta_2`$ | `maxalccfu` | LCC presence max endpoint cities | 1 when Gol or Azul was present in one of the endpoint cities; equal to max(`olccfu`, `dlccfu`) | exogenous; idem |

$`\alpha_r`$ is the route fixed effect, $`\theta_t`$ the calendar-month fixed
effect and $`\phi_{g(r),\,m(t)}`$ the region × month-of-year seasonality: one
dummy per IBGE region touched by the route and per month of the year. The first
seven rows are what chapter 4 calls "what does not belong to the game"; the two
concentrations are the objects of the game and the only instrumented variables.
The two low-cost dummies are exogenous by a decision of the authors' code. This
contradicts the article's introduction, which speaks of instrumenting *all of
the market structure variables*, but it is unequivocal in the code and it is
what reproduces the published degrees of freedom of the J test. The reference
exposition of this chapter's estimators is Wooldridge (2010).

## 3. The dummies rebuilt by the code

The published panel carries no dummy at all. The code rebuilds, from `ym`,
`o_region` and `d_region`, the 144 time dummies `t_1..t_144` (one per month
from 2002-01 to 2013-12) and the 60 seasonal dummies `sz_{region}_m_{month}`
(five regions times twelve months), by the rule: the dummy of region $`g`$ and
month $`m`$ is 1 when the month of the observation is $`m`$ and the route
touches region $`g`$ at one of its ends. Each row switches on one or two
seasonal dummies. The rebuilt dummies coincide with those recorded in the
authors' dataset in all 24,589 rows.

The route dummies are rebuilt after the sample cut of section 7, not before:
those recorded in the dataset covered 209 routes, and after the cut 190
survive; recreating them avoids identically null columns. Everything enters the
design matrix explicitly (the authors' code uses neither `partial()` nor
`xtivreg2`), one route dummy is omitted against the constant, and the exactly
collinear columns are dropped by a rank-revealing QR. The result, in columns
(1) and (2) of Table 3, is 396 and 398 parameters with the seasonal dummies and
341 and 343 without them.

## 4. The seven instruments, in two lists

The instruments are of the Hausman type: the concentration of other city pairs,
in neighbourhood bands, with and without a lag and in logarithm. They are
columns of the article's estimation panel, a spatial construction of the
authors (article, identification section), and they enter the estimation as
they are.

| Instrument | Definition (`docs/dictionary.md`) | ODDS block | MINS block |
|---|---|---|---|
| `h1_maxcthhi` | the city concentration of other pairs in neighbourhood band 1 | n/a | yes |
| `h2_maxcthhi` | idem, band 2 | n/a | yes |
| `h3_maxcthhi` | idem, band 3 | yes | yes |
| `lnh1_maxcthhi` | natural logarithm of `h1_maxcthhi` | yes | n/a |
| `l1h1_maxcthhi` | `h1_maxcthhi` in the previous month; null in the route's first month | yes | n/a |
| `l1h2_maxcthhi` | `h2_maxcthhi` in the previous month; null in the route's first month | yes | n/a |
| `h2_rthhi` | the route concentration of the neighbouring pairs, band 2 | yes | n/a |

Read as a diagram, the table shows what each list has to work with:

```mermaid
flowchart LR
  subgraph ODDS["ODDS columns: five instruments"]
    O1["City concentration of other pairs<br/>band 3; band 1 in logarithm;<br/>bands 1 and 2 one month earlier"]
    O2["Route concentration of neighbouring pairs<br/>band 2"]
  end
  subgraph MINS["MINS columns: three instruments"]
    M1["City concentration of other pairs<br/>bands 1, 2 and 3, same month"]
  end
  O1 --> E1["rthhi and maxcthhi<br/>two endogenous, 3 to spare"]
  O2 --> E1
  M1 --> E2["rthhi and maxcthhi<br/>two endogenous, 1 to spare"]
```

*What to see: only the ODDS list has an instrument built from route
concentration. In the MINS columns both concentrations, the one of the route
included, are identified from the city concentration of other pairs alone. The
arrows do not pair one instrument with one regressor: every instrument of a list
enters the first stage of both concentrations.*

There are two lists: five excluded instruments for the ODDS and ODDSD columns,
three for the columns in minutes. The article presents a single identification
strategy and does not explain the difference; it is not unified here. The
evidence that the two lists are the ones that generated the tables is in the
degrees of freedom: with two endogenous variables, Hansen's J has $`5 - 2 = 3`$
degrees of freedom in the ODDS block and $`3 - 2 = 1`$ in the MINS block, and
those are exactly the degrees of freedom that the published pairs (J, p-value)
imply when inverted. The exclusion hypothesis is that of chapter 4, section 3:
an airline's strategy and cost shocks are reflected in its concentration in
several cities at the same time, and the delay of a route-month does not change
the concentration of the neighbouring pairs.

## 5. The estimators

**2SGMM.** With $`z_{rt}`$ the vector of instruments (the included regressors,
the dummies and the excluded instruments), the moment condition is

```math
\mathrm{E}[\, z_{rt}\, \varepsilon_{rt} \,] = 0 \tag{6.3}
```

and the two-step GMM estimator is

```math
\hat\beta = (X'Z\,\hat W\,Z'X)^{-1}\, X'Z\,\hat W\, Z'y, \qquad \hat W = \hat S^{-1} \tag{6.4}
```

The first step is 2SLS, with $`\hat W = (Z'Z)^{-1}`$; its residuals estimate
the long-run covariance $`\hat S`$ of the moments, with the kernel of section
6, and the second step uses $`\hat W = \hat S^{-1}`$, the efficient weight
under heteroskedasticity and autocorrelation. This is what
`IVGMM(...).fit(iter_limit=2)` of `linearmodels` does. With more instruments
than endogenous variables the system is overidentified, and the Hansen J test
uses the slack:

```math
J = N\,\bar g'\,\hat S^{-1}\,\bar g \;\sim\; \chi^2_{L - k_2} \tag{6.5}
```

with $`\bar g`$ the sample mean of the moments, $`L`$ the number of excluded
instruments and $`k_2`$ the number of endogenous variables. Not rejecting is not
finding evidence against the joint orthogonality of the instruments.

**LIML.** The limited-information maximum likelihood estimator belongs to the
$`k`$-class, with $`k`$ the smallest eigenvalue of a generalised problem; it is
less biased than 2SLS and GMM when the instruments are many or weak, at the
price of a larger variance. Table 5 uses it as a robustness check, with the same
sample and the same regressors. The `IVLIML` of `linearmodels` exposes the
Sargan statistic, not the J; here the J of Table 5 comes from `hansen_j()`,
which evaluates the HAC weighting matrix at the LIML residuals. That is what
`ivreg2` prints for any robust estimator, and the reason why the published J of
Table 5 is almost equal to that of Table 3.

**OLS.** Table 6 estimates (6.2) by least squares, without instrumenting, with
the same HAC standard errors; column (4) of Table 4 does the same without the
two concentrations. It is the comparison that gives the article its identifying
argument (chapter 4, section 3; chapter 7).

## 6. The HAC standard errors

The standard errors and the matrix $`\hat S`$ use the Bartlett kernel with
$`b`$ lags:

```math
\hat S = \hat\Gamma_0 + \sum_{j=1}^{b} w_j\,(\hat\Gamma_j + \hat\Gamma_j'), \qquad \hat\Gamma_j = \frac{1}{N}\sum_{i} g_i\, g_{i-j}' \tag{6.6}
```

```math
w_j = 1 - \frac{j}{b + 1} \tag{6.7}
```

The bandwidth is $`b = 4`$ in the convention of `linearmodels`. It is the same
thing as `bw(5)` of Stata's `ivreg2`, which weights lag $`j`$ by $`1 - j/5`$
for $`j = 0, \dots, 4`$: four here is five there, and five is the $`T^{1/3}`$
with $`T = 144`$ months that the article declares: 5.24, which rounds to 5. A
test fixes the convention: `bartlett_weights(4)` returns
$`[0.8;\ 0.6;\ 0.4;\ 0.2]`$.

Two decisions go with the kernel. The lag is measured in the order of the rows,
the panel being sorted by route and month, which is what `linearmodels` does;
this repository's own function also offers the version that measures the lag
only within the same route, like a `tsset`, and the difference between the two
is a measured quantity, not a matter of taste. The finite-sample correction is
on (`debiased=True`): `ivreg2` without `small` divides by $`N`$, with `small`
it divides by $`N - K`$ and only then prints an F statistic, and the published
tables print one.

| Question | Decision | Basis |
|---|---|---|
| kernel | Bartlett, $`b = 4`$ (`linearmodels`) = `bw(5)` (Stata) | $`T^{1/3}`$ with $`T = 144`$, declared by the article |
| finite-sample correction | on | the published tables print the F statistic, which `ivreg2` prints only with `small` |
| seasonal dummies | included | the article speaks of *seasonality controls*; the decision is measured both ways (chapter 7, section 10) |
| fixed effects | explicit; one route dummy omitted; collinear columns removed by QR | the authors' code uses neither `partial()` nor `xtivreg2` |
| endogenous variables | only `rthhi` and `maxcthhi` | reproduces the published degrees of freedom of the J |
| instruments | two lists, not unified | the degrees of freedom implicit in the published pairs (J, p-value) |

## 7. The sample, in the order in which the article applies it

Each table opens with the same block of filters, reproduced here in the order
in which the authors' code runs it.

| Step | Rule | Route-months | Routes |
|---|---|---|---|
| the article's estimation panel | 2002-01 to 2013-12; no row outside the window (`n_outside_window`) | 24,589 | 209 |
| `drop if fsc_oddsarr==.` | removes the route-month without the ODDS regressand | 20,655 | n/a |
| `findsingletons k ; drop if _count_k<=5` | removes the route with five or fewer observations (`SINGLETON_CUTOFF`) | 20,630 | 190 |

Two details of the filter are not redundancy. First, it bites through the ODDS
regressand in every column of the table, including the columns in minutes,
whose regressand is never null: this is deliberate, so that the six columns of
a table run on the same sample. Table 7 replaces the filter with `fsc_oddsdep`,
and that is why its published N is 19,408 and 19,579, and not 19,419 and 19,590
(article, Tables 3 and 7). Second, columns (1) and (2) also lose the
route-months in which the lagged instruments do not exist (the first month of
each route in the panel), and so their re-estimated N is 20,450, against 20,630
in the columns in minutes. Column (4) of Table 4, OLS without concentrations,
does not need the instruments and is the only one in the table with the larger
sample.

## 8. Kleibergen-Paap, written from scratch

**What the statistic tests.** With two endogenous variables and $`L`$ excluded
instruments, the reduced form is $`\tilde Y = \tilde Z\,\Pi + V`$, with $`\Pi`$
an $`L \times k_2`$ matrix and the tilde marking what is left after partialling
out the included regressors and the dummies. The instruments identify the
coefficients of the endogenous variables if, and only if, $`\Pi`$ has full rank,
$`k_2`$. The $`\mathrm{rk}`$ statistic of Kleibergen and Paap (2006) tests the
null hypothesis that the rank is $`q`$; the "KP statistic" of the article's
tables is the underidentification test, $`q = k_2 - 1`$: to reject is to say
that the instruments identify. Unlike the Cragg-Donald test, it is robust to
heteroskedasticity and autocorrelation, and so it is the one that `ivreg2`
prints with HAC standard errors.

**Why it was written here.** No Python package implements it, and this was
checked in the installed code, not only in the documentation: `linearmodels`
gives the first-stage partial F and partial R², Hansen's J, Wu-Hausman and
Sargan; `pyfixest` has the effective F for a single endogenous variable;
`ivmodels` has a Cragg-Donald rank test and an LM test for $`\beta`$, which is
a parameter test, not a rank test. Outside Python, the reference
implementations are Stata's `ranktest` and R's `ivreg2r`. This repository
writes it from the original article, in four steps.

```math
\hat\Pi = (\tilde Z'\tilde Z)^{-1}\,\tilde Z'\tilde Y \tag{6.8}
```

```math
\hat\Theta = (\tilde Z'\tilde Z/N)^{1/2}\; \hat\Pi\; \hat\Sigma_{vv}^{-1/2} \tag{6.9}
```

```math
\hat\Theta = U\, S\, V' \tag{6.10}
```

```math
\mathrm{rk} = N\; \mathrm{vec}(A_\perp'\hat\Theta B_\perp)'\; \big[(B_\perp \otimes A_\perp)'\, \hat W_\Theta\, (B_\perp \otimes A_\perp)\big]^{-1}\; \mathrm{vec}(A_\perp'\hat\Theta B_\perp) \tag{6.11}
```

(6.8) is the reduced form by least squares. (6.9) normalises it in the metric of
the canonical correlations: $`\hat\Sigma_{vv}`$ is the covariance of the
reduced-form residuals, and the normalisation matters. The partition of the
singular value decomposition is not invariant to the metric, and feeding in the
raw $`\hat\Pi`$ gives another number. (6.10) is the singular value decomposition
of $`\hat\Theta`$; $`A_\perp`$ are the last $`L - q`$ columns of $`U`$ and
$`B_\perp`$ the last $`k_2 - q`$ of $`V`$, which span the complement of rank
$`q`$. (6.11) is the quadratic form over the part of $`\hat\Theta`$ that would
have to be zero under the null, with $`\hat W_\Theta`$ the covariance of
$`\sqrt N\,\mathrm{vec}(\hat\Theta)`$, HAC with the same kernel as section 6;
under the null, $`\mathrm{rk}`$ is $`\chi^2`$ with $`(L - q)(k_2 - q)`$ degrees
of freedom: 4 in the ODDS block and 2 in the MINS block. The article's tables
carry two versions of the same $`\mathrm{rk}`$: the **LM**, which builds the
covariance with the residuals of the reduced form restricted to rank $`q`$ and
is the "KP statistic"; and the **Wald**, with the unrestricted residuals, which
divided by $`L`$ and multiplied by the small-sample factor of `ivreg2`,
$`(N - K_1 - L)/N`$ with $`K_1`$ the number of included exogenous variables, is
the "Weak KP statistic". The "Weak CD statistic" is the Cragg-Donald Wald in the
same form, with the same factor.

**How it was validated.** The validation does not depend on another
implementation of the same thing. With the covariance of the reduced-form
coefficients in i.i.d. form, $`\hat W_\Theta`$ becomes the identity and, under
the underidentification null, the two versions have to collapse into quantities
with a closed form: the Wald into the Cragg-Donald statistic,
$`N\lambda/(1 - \lambda)`$, and the LM into Anderson's canonical correlation
statistic, $`N\lambda`$, with $`\lambda`$ the smallest squared canonical
correlation between the partialled-out endogenous variables and instruments.
The two identities hold to machine precision, in several problem shapes,
against a separate Cragg-Donald routine, which goes through a QR of each block
and a singular value decomposition of the projections and shares no code with
it. If the normalisation of (6.9) were wrong, neither of the two would close.
Five tests pin the algebra, and a sixth runs against the article's estimation
panel.

**Against the published values.** The table compares, in the four distinct
columns of Table 3, the published KP with the re-estimated one. Columns (5) and
(6) repeat the statistics of (3) and (4), because they have the same endogenous
variables, the same instruments and the same sample.

| Column | Block | KP (rk LM) published | re-estimated | relative difference | Weak KP (rk Wald F) published | re-estimated | relative difference |
|---|---|---|---|---|---|---|---|
| (1) | ODDS, 5 instruments | 154.2698 | 159.4329 | +3.3% | 34.0972 | 35.5827 | +4.4% |
| (2) | ODDS, 5 instruments | 139.2305 | 145.5067 | +4.5% | 30.5968 | 32.2364 | +5.4% |
| (3) and (5) | MINS, 3 instruments | 30.7876 | 40.2264 | +30.7% | 10.3854 | 13.7995 | +32.9% |
| (4) and (6) | MINS, 3 instruments | 29.8792 | 35.4730 | +18.7% | 10.0724 | 12.1357 | +20.5% |

In the ODDS columns the implementation gets the level and the internal structure
right: the ratio between the Wald and the LM implicit in the published values
reappears in the re-estimated ones. In the MINS columns the distance is larger
because, with three instruments and two endogenous variables, the system is
almost exactly identified and the statistic becomes very sensitive to the sample
size, and the samples differ (chapter 7, section 9). What closes to machine
precision is the algebra; what follows the sample is the level.

## 9. How to read a column of Table 3

A published column carries coefficients with the standard error in parentheses
and stars (\*\*\* at 1%, \*\* at 5%, \* at 10%), followed by the column's
statistics. Column (2), the baseline model with the low-cost dummies, reads as
follows (article, Table 3).

| Row of the column | Published value | What it says |
|---|---|---|
| `rthhi` | +0.8192 (0.410) \*\* | more concentration on the route, higher odds of delay: the competition-quality channel |
| `maxcthhi` | -1.5144 (0.527) \*\*\* | more concentration in the more concentrated endpoint city, lower odds of delay: internalisation |
| `lcc` | -0.0412 (0.072) | no star: presence on the route is not significant |
| `maxalccfu` | -0.4234 (0.179) \*\* | a low-cost carrier in an endpoint city reduces the odds of delay of the incumbents |
| Nr observations | 19,419 | the column's sample, after the filters of section 7 and the loss of the lagged instruments |
| Adj. R-squared; RMSE | 0.6800; 0.5890 | fit and error of the regression, in units of the log-odds |
| J statistic; p-value | 3.2199; 0.3589 | with 3 degrees of freedom, does not reject the orthogonality of the instruments |
| KP statistic (rk LM) | 139.2305 | with 4 degrees of freedom, rejects underidentification: the instruments identify |
| Weak KP statistic (rk Wald F) | 30.5968 | the Wald version divided by $`L = 5`$, with the small-sample factor: the HAC-robust yardstick for weak instruments |
| Weak CD statistic (Cragg-Donald F) | 83.4722 | the same yardstick under i.i.d. errors |
| F statistic | 76.576 | the joint Wald of `ivreg2` over all the regressors; not reproduced here (chapter 7, section 8) |

The practical rule is four questions, in this order. Do the instruments identify
(KP)? Are they strong (Weak KP, Weak CD)? Are they orthogonal to the error (J)?
Only then the coefficient and its stars. It is the order in which chapter 7
reads each published column and its re-estimation.

## Scope and next steps

This chapter fixes the specification and the identification; it re-estimates
nothing. Any route-month panel that carries the `REQUIRED_COLUMNS` contract
(the article's own variable names) goes into `airline-delays estimate --panel`;
one that lacks a column is refused with the name of what is missing, because a
column that measures something similar is not a substitute. The next step is
chapter 7: Tables 2-7 re-estimated on the article's estimation panel, cell by
cell against the published ones. For the Kleibergen-Paap statistic, the next
step is a synthetic panel with statistics known in closed form, which would
make the check against Table 3 independent of the article.

## Where to check

The key, file or decision behind each sentence, in order:

| Section | What it supports | Where |
|---|---|---|
| 1 | the full-service carriers of the regressand | `DECISIONS.md` ADR-0013 |
| 1 | 3,934 nulls in `fsc_oddsarr` | `nulls` of `data/analysis/article_panel_manifest.json` |
| 2 | the order and the labels of the regressors; their definitions | `COEF_ORDER`, `COEF_LABEL` in `src/airline_delays/estimation/specification.py`; `docs/dictionary.md` |
| 2 | the low-cost dummies are exogenous in the authors' code | `docs/notes/replication.md` |
| 3 | the dummies rebuilt, and their match with the authors' dataset in 24,589 rows | `add_dummies()` and its docstring in `src/airline_delays/estimation/loader.py` |
| 3 | the route dummies recreated after the cut; the QR | `route_dummies()`, `drop_collinear()` in `src/airline_delays/estimation/sample.py` |
| 3 | 396 and 398 parameters; 341 and 343 | `cells[].stats.n_params` of `reports/replication/sensitivity.json` |
| 4 | the two lists, and the degrees of freedom they imply | `INSTRUMENTS_ODDS`, `INSTRUMENTS_MINS` in `src/airline_delays/estimation/specification.py`; `docs/notes/replication.md` |
| 5 | the two-step estimator | `src/airline_delays/estimation/estimators.py` |
| 6 | the bandwidth of 4, from 5.24 | `estimation.bandwidth` of `reports/summary.json`; `HAC_BANDWIDTH` in `src/airline_delays/estimation/specification.py` |
| 6 | the Bartlett weights; the lag within the route | `tests/test_estimation_kp.py`; `hac_moment_cov()` in `src/airline_delays/estimation/kp.py` |
| 7 | the filters and the table of the sample | `build_sample()` in `src/airline_delays/estimation/sample.py`; `estimation.sample` of `reports/summary.json` |
| 7 | the re-estimated N, 20,450 and 20,630 | `table3.n_obs` of `reports/replication/summary.json` |
| 8 | the statistic and the Cragg-Donald check | `kp_rk()`, `cragg_donald()` in `src/airline_delays/estimation/kp.py` |
| 8 | the validation | `tests/test_estimation_kp.py`: `test_wald_collapses_to_cragg_donald_under_iid_errors`, `test_lm_collapses_to_anderson_under_iid_errors`, `test_collapse_holds_across_shapes`, `test_normalisation_matters`, `test_the_two_f_forms_carry_the_same_small_sample_factor`, `test_identification_statistics_against_the_published_table_3` |
| 8 | the published KP against the re-estimated one | `table3.comparison.<column>.stats`: `kp_lm`, `weak_kp_f`, `relative_difference`, in `reports/replication/results.json` |
| 9 | column (2) of Table 3 | `table3.columns.2` of `src/airline_delays/estimation/published.json` |
| Scope | the constants of sections 2 to 7; the synthetic panel as next step | `src/airline_delays/estimation/specification.py`; `ROADMAP.md` |

- `src/airline_delays/estimation/specification.py`: `EXOG_PARTIAL`,
  `LCC_TERMS`, `ENDOG`, `INSTRUMENTS_ODDS`, `INSTRUMENTS_MINS`,
  `HAC_BANDWIDTH`, `DEBIASED`, `WITH_SEASONALITY`, `SINGLETON_CUTOFF`,
  `COEF_ORDER`, `COEF_LABEL`.
- `src/airline_delays/estimation/loader.py`, `sample.py`, `estimators.py` and
  `kp.py`: the dummies, the sample, the estimators and the Kleibergen-Paap
  statistic; the columns of each table, from
  `src/airline_delays/estimation/table3.py` to `table7.py`.
- `tests/test_estimation_kp.py` and `tests/test_estimation.py`: the algebraic
  identities, and the filters and Table 2 on a synthetic panel and on the
  published panel.
- `reports/summary.json`: `estimation.sample`, `estimation.bandwidth`;
  `reports/replication/results.json`: the identification statistics of each
  column, with `relative_difference`;
  `reports/replication/sensitivity.json`: `n_params`.
- `docs/dictionary.md`, layer `article_panel`: the definition of each
  regressand, regressor and instrument.
- `docs/notes/replication.md`: the research note with the basis of each
  estimation decision.

Full references in [bibliography.md](bibliography.md).
