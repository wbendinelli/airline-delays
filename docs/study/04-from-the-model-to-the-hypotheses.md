# From the model to the hypotheses: what the 2016 article set out to test

This chapter makes the passage from theory to test. The reader leaves it
knowing how the three objects of the game of chapter 3 (the share of the
marginal damage that an airline internalises, market power on the route and at
the airport, and the low-cost entrant) become hypotheses with an expected sign;
in which regressor of Bendinelli, Bettini & Oliveira (2016, *Transportation Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001) each hypothesis ended up,
and with what sign and stars it was published; why concentration is endogenous
to delay and why the article's answer was to instrument it; and where each
variable of the model lives in this repository's column registry. From here on,
"the article". There is a single provenance rule: every published coefficient
comes from `src/airline_delays/estimation/published.json`, read through the
`bridge` of `reports/theory/model.json`, and is cited as "(article, Table N)";
every number of the model comes from the same `model.json`; nothing is
re-estimated here. The replication is chapter 7
([07-results-and-replication.md](07-results-and-replication.md)). The author's
undergraduate monograph (USP, 2013) enters as an outside document, the origin of
the theory that precedes the article, cited and not redistributed.

## 1. Three theoretical objects, three hypotheses

The game of chapter 3 ([03-the-congestion-game.md](03-the-congestion-game.md))
has two airlines, leader 1 and follower 2, which choose flights $`f_1`$ and
$`f_2`$ at an airport that is congested at the peak. Total traffic is
$`F = f_1 + f_2`$, the congestion cost per flight is $`c(F)`$, with
$`c' > 0`$, and the follower reacts to each extra flight of the leader by
cutting $`\lambda = -\partial f_2/\partial f_1`$ of its own, with $`\lambda`$
between 1/2 and 1 (`reaction_slope.lambda_lower`,
`reaction_slope.lambda_upper_exclusive`). Three pieces of this game have an
empirical counterpart. Each one becomes a hypothesis, and each hypothesis has a
regressor, an expected sign and a mechanism. The next three sections do this in
the same order: definition, intuition, hypothesis, regressor.

### 1.1 The internalised share of the marginal damage

The marginal congestion damage is the cost that one more flight imposes on all
the flights at the airport: $`\mathrm{MCD} = F\,c'(F)`$. An airline that
operates $`f_i`$ of the $`F`$ flights feels, of that damage, only the slice that
falls on its own flights, $`f_i\,c'`$. That slice is what it internalises: when
it schedules one more flight, it weighs the delay it causes to itself and
ignores the delay it causes to the others. Proposition 1 of chapter 3 measures
what remains to be charged to take the equilibrium to the optimum: at the
symmetric optimum, the leader's toll is $`(1 + \lambda)/2`$ of the marginal
damage and, under linear cost, exactly 3/4 (`tolls.leader_over_MCD_linear`
= 0.75). The reference cases give the scale: Cournot 1/2, atomistic behaviour 1,
monopoly 0 (`tolls.cournot_over_MCD`, `tolls.atomistic_over_MCD`,
`tolls.monopoly_over_MCD`).

The intuition is one of size. The larger an airline's share at the airport, the
larger the fraction of the damage it already pays on its own account and the
smaller the toll that is missing: the monopolist internalises everything, the
atomistic fringe nothing. The hypothesis follows directly. **Where one airline
dominates the airport, delays are lower than the volume of flights would
predict, all else equal.** The article's regressor is passenger concentration at
the more concentrated endpoint city of the route, `maxcthhi`, and the expected
sign is negative (`bridge.rows`, `maxcthhi`).

What this means for the article: a negative and significant `maxcthhi` is
Proposition 1 measured, with the own share of the damage in place of the toll
that nobody charges.

### 1.2 Market power on the route

Under perfectly elastic demand, the basic case of the game, the price is given
and the only distortion is congestion. Chapter 3 relaxes this: with inverse
demand $`d(sF)`$ and $`d' < 0`$, the leader's first-order condition, equation
(12), carries two terms of opposite signs: one of market power, which leads it
to fly too little in order to sustain the price, and one of non-internalised
congestion, which leads it to fly too much. The monograph's "Pressuposição 2"
(Assumption 2) describes the interval in which the two coexist (monograph,
section 4.4, outside document); chapter 3 shows that which of them wins depends
on the slope of demand.

For delay, market power on the **route** therefore has two channels. Through the
first, less competition on the route means fewer flights and less pressure on
the runway: less delay. Through the second, the competition-quality channel, an
airline with no rival on the route has less to lose from a poorly kept schedule:
more delay. The model does not choose between them, and the sign is left open.
The monograph expected "-, +" for the concentration indices and says why:
"espera-se que possa haver ou não internalização do congestionamento, uma vez
que não há consenso na literatura sobre o tema" (it is expected that there may
or may not be internalisation of congestion, since there is no consensus in the
literature on the subject) (monograph, section 5, outside document). The
regressor is passenger concentration on the route, `rthhi`; the expected sign is
ambiguous (`bridge.rows`, `rthhi`); the article reads the positive coefficient
it finds as the competition-quality channel.

What this means for the article: the separation between `rthhi` and `maxcthhi`
is the decision that makes it possible to test both things at the same time:
market power where the airline sells, internalisation where it congests.

### 1.3 The low-cost entrant

> "Pressuposição 3: A entrada de uma empresa aérea de baixo custo no mercado
> quebra a estrutura do jogo em Stackelberg. Devido à estrutura do modelo de
> negócios de uma empresa aérea de baixo custo, é coerente pressupor que tais
> empresas procurem internalizar os custos do congestionamento, uma vez que
> tais custos podem afetar o planejamento estratégico de longo prazo da empresa
> que busca o crescimento de sua participação de mercado."
>
> (Assumption 3: The entry of a low-cost airline into the market breaks the
> Stackelberg structure of the game. Owing to the structure of a low-cost
> airline's business model, it is coherent to assume that such airlines seek to
> internalise the costs of congestion, since those costs may affect the
> long-term strategic planning of an airline that seeks growth in its market
> share.)
>
> (monograph, section 4.5, outside document)

"Pressuposição 3" is verbal. Chapter 3 converts it into a printable example,
marked as an extension of this repository: in a Cournot triopoly with linear
cost and an entrant with a lower cost per seat, total traffic rises from 60 in
the Cournot duopoly to 75 (`extension_lcc.duopoly_cournot.F`,
`extension_lcc.triopoly.F`); the entrant flies 45 of those flights against 15
for each incumbent (`extension_lcc.triopoly.flights`) and internalises 0.6 of
the marginal damage against 0.2 for each of them
(`extension_lcc.triopoly.internalised_share`). The entrant internalises more
because it flies more, and it flies more because it costs less: it is an
argument of size, not of virtue.

The article's hypothesis is not about the entrant's delay but about that of the
incumbents. **The presence of a low-cost carrier reduces the delay of the
full-service carriers, on the route it enters and in the city where it
operates.** These are two binary regressors, `lcc` (Gol or Azul selling tickets
on the route in the month) and `maxalccfu` (Gol or Azul present in one of the
endpoint cities), both with a negative expected sign (`bridge.rows`, `lcc` and
`maxalccfu`). The second is the non-price *spillover* of the article's title: an
effect that the entrant exerts, through the city, on routes it does not even
fly.

What this means for the article: `lcc` tests the effect on the route;
`maxalccfu` tests the spillover through the city; the two have the same expected
sign and different mechanisms.

### 1.4 What does not belong to the game

The rest of the specification consists of controls. Flight volumes at the peak
(`dailyflcong`) and off it (`dailyflncong`) enter with a positive sign: more
flights, larger $`c(F)`$; the model predicts nothing for the off-peak period,
and the article finds the same sign in both. Three cause shares record
non-strategic delay and stay outside the game: weather and airport restriction
(`prwheather`), incidents (`princident`) and aircraft rotation (`pr_connc`). The
state of the airport (the larger share of delayed flights between the two
endpoint cities, all airlines) is `maxprdel`: $`c(F)`$ is a function of
everybody's traffic, not only of the route's. The codeshare agreement (`cshare`)
is cooperation outside the model and has no predicted sign. The table
summarises:

| Hypothesis | Theoretical object | Regressor | Expected sign | Mechanism |
|---|---|---|---|---|
| H1: internalisation at the airport | own share of the marginal damage, Proposition 1 | `maxcthhi` | - | whoever faces its own congestion restrains flights |
| H2: market power on the route | $`d' < 0`$ in equation (12) | `rthhi` | ambiguous | fewer flights (-) against less incentive to keep the schedule (+) |
| H3: low-cost entrant on the route | "Pressuposição 3" | `lcc` | - | the entrant internalises; the route with an LCC is delayed less |
| H3: low-cost entrant in the city | "Pressuposição 3", through the city | `maxalccfu` | - | the non-price spillover of the title |
| control | peak volumes, $`f_1 + f_2`$ with $`c' > 0`$ | `dailyflcong` | + | more flights in the busy hour, more delay |
| control | off-peak volumes | `dailyflncong` | + | no prediction from the model; the article finds the same sign |
| control | non-strategic delay | `prwheather`, `princident`, `pr_connc` | + | outside the game (ADR-0005) |
| control | state of the airport, everybody's $`c(F)`$ | `maxprdel` | + | the delay of all airlines at the busier endpoint |
| control | cooperation outside the model | `cshare` | no prediction | n/a |

The objects and the signs are the rows of `bridge.rows` in
`reports/theory/model.json`.

## 2. The bridge table: each hypothesis and what was published

![Figure 11: OLS against 2SGMM on the market-structure regressors](../../reports/theory/figures/fig11_sign_reversal.svg)

*Figure 11 sets side by side, for the four market-structure regressors, the OLS
coefficient of column (2) of Table 6 and the 2SGMM coefficient of column (2) of
Table 3, with the published stars; the finding in the title is that 2SGMM
reverses the sign of the two concentrations. The values are those of
`src/airline_delays/estimation/published.json`, listed in
`reports/theory/figures.json` (`fig11.quantities`); nothing is re-estimated.*

The table has one row per theoretical object, in the order of `bridge.rows`. The
two results columns are the published coefficient with its stars, read from
`bridge.tables.table3.variables.<var>.columns.2` and from
`bridge.tables.table6.variables.<var>.columns.2`: column (2) of Table 3 is the
2SGMM with the LCC dummies, the article's base model; column (2) of Table 6 is
the same specification by OLS, without instruments. Stars: \*\*\* 1%, \*\* 5%,
\* 10%.

| Theoretical object | Variable | Expected sign | Table 3, col. (2), 2SGMM (article, Table 3) | Table 6, col. (2), OLS (article, Table 6) | Reading |
|---|---|---|---|---|---|
| peak volumes: $`f_1 + f_2`$, with $`c' > 0`$ | `dailyflcong` | + | +0.0043 \* | +0.0016 | expected sign; positive in all six columns |
| off-peak volumes | `dailyflncong` | + | +0.0044 \*\* | +0.0014 | the model predicts nothing; the article finds the sign of the peak |
| non-strategic delay: weather and airport restrictions | `prwheather` | + | +4.7145 \*\*\* | +4.7385 \*\*\* | outside the game; the same magnitude in both estimators |
| non-strategic delay: incidents | `princident` | + | +6.1807 \*\*\* | +6.3062 \*\*\* | outside the game |
| non-strategic delay: aircraft rotation (code RA) | `pr_connc` | + | +2.4781 \*\*\* | +2.3032 \*\*\* | outside the game |
| the airport's congestion state | `maxprdel` | + | +1.5460 \*\*\* | +1.6945 \*\*\* | $`c(F)`$ belongs to everybody |
| cooperation outside the model | `cshare` | no prediction | +0.0081 | +0.0132 | no star in either |
| market power on the route: $`d' < 0`$ in equation (12) | `rthhi` | ambiguous | **+0.8192 \*\*** | **-0.3126 \*\*\*** | 2SGMM reads the competition-quality channel; OLS has the opposite sign |
| internalisation at the airport: the own share of the marginal damage, Proposition 1 | `maxcthhi` | - | **-1.5144 \*\*\*** | **+0.1057** | H1 confirmed in 2SGMM; OLS misses it |
| an LCC on the route: "Pressuposição 3" | `lcc` | - | -0.0412 | -0.1636 \*\*\* | the route effect does not survive instrumentation |
| an LCC in an endpoint city: the non-price *spillover* | `maxalccfu` | - | **-0.4234 \*\*** | -0.1793 | the city effect survives; it is the article's title |
| the follower's reaction, $`\partial f_2/\partial f_1 = -\lambda`$ | no variable: it is the endogeneity | n/a | $`N`$ = 19,419; KP LM 139.2305; $`J`$ = 3.2199 ($`p`$ = 0.3589) | $`N`$ = 19,590; no instrument | the reaction becomes identification design, not a regressor |

The statistics in the last row are `table3.columns.2.stats` and
`table6.columns.2.stats` of `src/airline_delays/estimation/published.json`;
column (1) of Table 3, without the LCC dummies, has the same $`N`$ = 19,419,
KP LM 154.2698 and $`J`$ = 3.1132 ($`p`$ = 0.3745) (article, Table 3).

Three readings.

**(a) The two concentrations tell two stories, and the OLS/2SGMM pair is the
demonstration.** In OLS, `rthhi` comes out negative at 1% and `maxcthhi`
positive with no star; in 2SGMM both reverse: `rthhi` +0.8192 at 5%, `maxcthhi`
-1.5144 at 1% (article, Tables 3 and 6). Concentration on the route associated
with more delay is the competition-quality channel; concentration at the airport
associated with less delay is internalisation. The reversal is not an anecdote
of one cell: it occurs in the two ODDS columns of each table and in no MINS
column, where OLS and 2SGMM already have the same sign and only the magnitude
changes. The full pattern, and its replication, are in chapter 7.

**(b) The LCC acts through the city, not through the route.** In column (2) of
Table 3, `lcc` is -0.0412 with no star and `maxalccfu` is -0.4234 at 5%. In OLS
the order is reversed: `lcc` -0.1636 at 1% and `maxalccfu` -0.1793 with no star
(article, Tables 3 and 6). Instrumenting the concentrations shifts the effect
from the route to the city, and it is the city effect, the spillover onto routes
that the entrant does not fly, that gives the article its title. In the columns
in minutes, `lcc` changes sign and comes out positive at 10% (+2.4889 and
+2.7123 in columns (4) and (6)), while `maxalccfu` remains negative and with no
star (article, Table 3); the pattern by column is in
`bridge.tables.table3.variables.lcc.pattern`.

**(c) The controls are stable.** Weather, incidents, rotation and the state of
the airport come out positive at 1% with almost equal magnitudes in the two
estimators; the volumes come out positive in both, with stars only in 2SGMM
(article, Tables 3 and 6). This is what one expects of variables that are not in
the game: the endogeneity of concentration does not contaminate them.

## 3. The logic of identification, in one page

**Why concentration is endogenous to delay.** In the game, each airline chooses
flights by looking at the congestion that the other flights cause: the follower
reacts to $`f_1`$ with $`\partial f_2/\partial f_1 = -\lambda`$. Flights
determine shares, and shares determine the HHI. So the HHI of a route-month and
the delay of that route-month are decided in the **same** equilibrium: a route
with heavy delays may lose its marginal rival and become more concentrated, and
a concentrated route may be more or less punctual through the two channels of
section 1.2. A route fixed effect does not solve this. It removes what is
constant on the route (distance, the size of the cities, the geography), not the
simultaneity within each month. An OLS coefficient of `rthhi` or `maxcthhi`
mixes the effect of concentration on delay with the effect of delay on
concentration, and Table 6 shows the result of that mixture.

**Why instruments, and which ones.** An instrument has to move the concentration
of this route-month without passing through the delay of this route-month. The
article's choice is of the Hausman type: the concentration of **other** cities
and routes, in neighbourhood bands and with lags. These are seven columns of the
article's estimation panel, `h1_maxcthhi`, `h2_maxcthhi`, `h3_maxcthhi`,
`lnh1_maxcthhi`, `l1h1_maxcthhi`, `l1h2_maxcthhi` and `h2_rthhi`, the authors'
spatial construction (article, identification section). The exclusion hypothesis
is that shocks to an airline's strategy and cost are reflected in its
concentration in several cities at the same time, while the delay of a specific
route-month does not change the concentration of its neighbours. The two
endogenous variables are only `rthhi` and `maxcthhi`; the LCC dummies enter as
exogenous. The instrument lists, the estimators and the statistic that tests the
strength of the instruments are chapter 6
([06-specification-and-identification.md](06-specification-and-identification.md)).

**Why the sign reversal is the article's argument.** Table 6 exists to be
compared with Table 3: it is the same specification without instrumenting. If
the endogeneity were innocuous, the two estimators would give the same sign;
they give opposite signs for the two concentrations, exactly in the columns in
which the regressand is the proportion of delays (Figure 11). The direction of
the bias is the one simultaneity predicts: in OLS, route concentration seems to
reduce delay and airport concentration seems to increase it. 2SGMM restores the
signs that the theory of section 1 expects, and the overidentification test does
not reject the instruments ($`J`$ = 3.2199, $`p`$ = 0.3589 in column (2);
article, Table 3). That is why the replication of chapter 7 treats the reversal
as the article's sharpest claim and the cheapest one to check.

## 4. From the model to the column registry

Each variable of the model has an address in the registry
`src/airline_delays/schema/columns.py`, rendered in `docs/dictionary.md`. The
`article_panel` layer is the article's estimation panel (52 columns, ADR-0020);
the `panel` layer is the reconstruction panel (228 columns), which carries the
same definitions where the VRA ("Voo Regular Ativo", ANAC's flight-leg record)
supports them and declares its own where it does not. The table says where each
object lives.

| Object of the model | Variable in the article (layer `article_panel`) | Definition in the registry | In the reconstruction panel (layer `panel`) |
|---|---|---|---|
| traffic $`F = f_1 + f_2`$ | `f`, `dailyfl` | scheduled flights in the route-month, realised plus cancelled (ADR-0002); `f` per day of the month | same names and definitions |
| traffic at the peak and off it | `dailyflcong`, `dailyflncong` | flights per day in the hours classified as congested by declared capacity, and the complement (ADR-0007) | not loaded; the internal p90 proxy has another name (`docs/notes/features.md`) |
| the incumbents' delay $`t(F)`$ | `fsc_oddsarr`, `fsc_minsarr`, `fsc_minsp15arr` and the three for departures | log-odds of the proportion of FSC arrivals more than 15 minutes late; mean minutes; minutes beyond 15; the article's FSC set (ADR-0013) | same names and definitions |
| the state of the airport, $`c(F)`$ | `maxprdel` | the larger proportion of delayed flights between the two endpoint cities, all airlines | `maxprdel_proxy`, under another name: the exact definition was not recovered |
| the own share of the marginal damage | `maxcthhi` (and `gmchhi`) | the larger passenger HHI between the two endpoint cities (statistical data of ANAC, Brazil's civil aviation agency); the geometric mean as an alternative | exists and is null; `maxcthhi_flights` is the version on flights (ADR-0007) |
| market power on the route, $`d' < 0`$ | `rthhi` | route HHI on paid passengers | exists and is null; `rthhi_flights` is the version on flights |
| the low-cost entrant | `lcc`, `maxalccfu`; components `pres_glo`, `pres_azu`, `olccfu`, `dlccfu` | Gol or Azul sold tickets on the route (fare microdata); present in an endpoint city | same names, read from the operation in the VRA and not from ticket sales |
| non-strategic delay | `prwheather`, `princident`, `pr_connc` | shares of flights by justification code of IAC 1504, the regulation that defines the delay and cancellation codes (ADR-0005) | same names and definitions |
| the follower's reaction, $`-\lambda`$ | `h1_maxcthhi`, `h2_maxcthhi`, `h3_maxcthhi`, `lnh1_maxcthhi`, `l1h1_maxcthhi`, `l1h2_maxcthhi`, `h2_rthhi` | concentration of other city pairs, by neighbourhood band and lag: the seven instruments | not loaded: they derive from the passenger HHIs |
| tolls $`T_1`$, $`T_2`$ and slots | no regressor | n/a | `data/external/slots.csv`, `data/external/capacity.csv` (ADR-0007) |

What the reconstruction panel does not carry with a value is the list
`reconstruction.article_columns_missing` of `reports/summary.json`, rendered in
chapter 5 ([05-the-data.md](05-the-data.md)); the reason is the source, not the
definition: the passenger HHIs and the instruments await ANAC's statistical
data, the peak counts await the capacity declarations
(`docs/data-availability.md`, sources 3 and 6).

## 5. The 2018 critique

Guo, Jiang and Wan (2018) build on the separation of section 1.2 (market
concentration linked to the quality channel, airport concentration linked to
internalisation) and point out that controlling for airport traffic removes,
together with the residual market effect, the part of internalisation that
operates through price. Their answer is to move the test elsewhere, from delay
to the fare. What they found, and what it changes in the reading of
"Pressuposição 3", is chapter 8 ([08-reception.md](08-reception.md)).

## Scope and next steps

This chapter translates the model into hypotheses and shows what was published;
it re-estimates nothing and does not compare the monograph with the article
coefficient by coefficient, because the unit of observation, the basis of the
HHI, the estimator, the regressand and the delay threshold differ between the
two studies. The next step is chapter 5, which describes the data from which the
variables of this table are built, and chapter 6, which closes the specification
and the identification.

## Where to check

- `reports/theory/model.json`: `bridge.rows` (objects, expected signs),
  `bridge.tables.table3` and `bridge.tables.table6` (published coefficients by
  column and sign pattern), `tolls`, `reaction_slope`, `extension_lcc`.
  Regenerated by `just theory`.
- `src/airline_delays/estimation/published.json`: Tables 2-7 transcribed from
  the article, including the `stats` of each column.
- `reports/theory/figures.json`, `fig11`: the values drawn in Figure 11.
- `docs/dictionary.md`, layers `article_panel` and `panel`: the definition of
  each column of section 4.

Full references in [bibliography.md](bibliography.md).
