# From the model to the hypotheses: what the 2016 article set out to test

This chapter states the hypotheses of Bendinelli, Bettini & Oliveira (2016, *Transportation Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001)
as the article states them, and then places the game of chapter 3 next to each
one. From here on, "the article". The article does not derive its hypotheses
from a formal model. It takes them from two literatures that had grown apart,
one about the airport and one about the route, and its contribution is to put
both in a single equation. Chapter 9
([09-one-game-for-two-literatures.md](09-one-game-for-two-literatures.md))
writes that equation as a game, after the fact. The reader leaves this chapter knowing what each
literature claimed and what it assumed away; the three hypotheses, two with a
direction and one without; in which regressor each hypothesis ended up, and
with what sign and stars it was published; why concentration is endogenous to
delay and why the article's answer was to instrument it; and where each
variable lives in this repository's column registry.

There are two provenance rules. What the article argues is paraphrased and
cited as "(article, Section N)". Every published coefficient is transcribed and
cited as "(article, Table N)"; every number of the model is printed by the code
of chapter 3; "Where to check" gives the key of each. Nothing is re-estimated
here. The replication is chapter 7
([07-results-and-replication.md](07-results-and-replication.md)). The author's
undergraduate monograph (USP, 2013) enters as an outside document, the origin
of the game of chapter 3, cited and not redistributed.

## 1. Two literatures, one equation

The question is what makes a full-service airline keep its schedule. Before
the article, two literatures answered it at two different levels, and each
left the other's variable out of its equation.

| | The airport literature | The route literature | The article |
|---|---|---|---|
| Mechanism | congestion internalisation | competition and service quality | both, in parallel |
| Level of the effect | the airport: a global effect | the route: a local effect | both |
| Concentration in the equation | at the airport | on the route | on the route (`rthhi`) and at the airport (`maxcthhi`) |
| What it assumes | routes out of an airport are alike | no effect comes from the airport | neither |
| Hypothesis | H1 | H2 | H1, H2 and H3 |

The same structure as a diagram:

```mermaid
flowchart TB
  subgraph AIR["The airport literature"]
    A1["Level: the airport<br/>a global effect"] --> A2["Concentration at the airport<br/>maxcthhi"]
    A2 --> H1["H1: more incentive<br/>to internalise congestion"]
  end
  subgraph ROU["The route literature"]
    R1["Level: the route<br/>a local effect"] --> R2["Concentration on the route<br/>rthhi"]
    R2 --> H2["H2: less incentive<br/>to be on time"]
  end
  LCC["Low-cost entry<br/>H3: no sign imposed"]
  H1 -->|"less delay"| EQ["One equation<br/>delay of the incumbents, by route and month"]
  H2 -->|"more delay"| EQ
  LCC -->|"H3a: through the airport<br/>maxalccfu"| EQ
  LCC -->|"H3b: through the route<br/>lcc"| EQ
  OUT["Outside the hypotheses<br/>traffic, weather, incidents"] --> EQ
```

*After Figure 1 of the article, redrawn from the table above and not copied.
Each literature works at one level, measures concentration there and gives one
hypothesis. The two concentrations meet only in the equation, where they pull
in opposite directions. Low-cost entry reaches it through both levels.*

The next sections take them in turn, and each one ends by saying where the
game of chapter 3 ([03-the-congestion-game.md](03-the-congestion-game.md))
stands.

### 1.1 The airport: congestion internalisation

Hub-and-spoke networks gave a few airlines a dominant position at some
airports. The literature that starts with Daniel (1995) and Brueckner (2002)
observes that the dominant airline bears a large part of the delay its own
flights cause, so it has a stronger reason than a small airline to manage
congestion, mainly through the way it spreads flights between peak and
off-peak hours. Where this happens, a congestion toll would be unnecessary, or
necessary only at the less dominated airports (article, Section 2.1).

> **H1 (airport congestion internalisation).** Concentration at the airport
> gives the major airlines a stronger incentive to internalise congestion.

The evidence the article reports is mostly favourable and not unanimous.
Brueckner (2002) finds it in a sample of 25 airports of the United States in
1999; Mayer and Sinai (2003) and Ater (2012) confirm it with panels of the
United States market, and Santos and Robin (2010) with European airports from
2000 to 2004. Daniel and Harback (2008), Rupp (2009) and, in part, Bilotkach
and Lakew (2014) find no internalisation, and so keep a role for congestion
pricing. Molnar (2013) finds that internalisation depends on how the airline
weighs the gains from connections and from the hours passengers prefer against
the cost of congestion, with entry deterrence prevailing at hubs (article,
Section 2.1). The regressor is passenger concentration at the more
concentrated endpoint city of the route, `maxcthhi`, and H1 expects a negative
sign.

**Where the game stands.** H1 is the one hypothesis the game of chapter 3
speaks to in closed form. That game is a standard model of this literature and
not the article's, which cites Daniel (1995) and Brueckner (2002) for the idea
and writes no model. The marginal congestion damage is the cost that one
more flight imposes on all the flights at the airport:
$`\mathrm{MCD} = F\,c'(F)`$. An airline that operates $`f_i`$ of the $`F`$
flights feels, of that damage, only the slice that falls on its own flights,
$`f_i\,c'`$. Proposition 1 of chapter 3 gives what remains to be charged to
take the equilibrium to the optimum. Welfare does not fix who flies the
efficient total, and the proposition selects the equal split; there the leader's
toll is $`(1 + \lambda)/2`$ of the marginal damage, with
$`\lambda = -\partial f_2/\partial f_1`$ between 1/2 and 1, and exactly 3/4
under linear cost (0.75). The reference cases give the scale: Cournot 1/2,
atomistic behaviour 1, monopoly 0. The larger the share, the larger the
fraction of the damage the airline already pays and the smaller the toll that
is missing. A negative `maxcthhi` has the sign this argument predicts; it does
not measure the proposition, which is about the share of the damage an airline
bears and not about the index. In the example of chapter 3 the two part: the
Stackelberg duopoly is more concentrated than the Cournot one, with an index of
0.556 against 0.50, and flies more, 67.5 against 60.

### 1.2 The route: competition and quality

The second literature works at the level of the market, which in air transport
is the origin and destination pair: the route. It treats on-time performance
as one of the main dimensions of service quality, and concentration as
something that weakens the incentive to deliver it. Suzuki (2000) opens the
line by showing that on-time performance moves market share on the route,
through the passengers' own experience of delay. The econometric papers that
follow turn the relation around and regress delay on route concentration:
Mazzeo (2003), Rupp, Owens and Plumly (2006) and Greenfield (2014) all find
that more competition goes with better on-time performance (article,
Section 2.2).

> **H2 (competition and quality).** Concentration on the route gives the major
> airlines a weaker incentive to deliver on-time performance.

The regressor is passenger concentration on the route, `rthhi`, and H2 expects
a positive sign. H2 has a direction, like H1, and the opposite one: the same
word, concentration, is expected to reduce delay at the airport and to
increase it on the route.

**Where the game stands.** The game does not deliver H2. Its airlines choose
flights and nothing else, so it has no decision about quality. The route
enters it through market power alone: with inverse demand $`d(sF)`$ and
$`d' < 0`$, the leader's first-order condition, equation (12) of chapter 3,
has a term that makes it fly too little, to sustain the price, next to the
term of non-internalised congestion that makes it fly too much. Fewer flights
mean less pressure on the runway, so the game by itself leaves the sign of
route concentration open. The monograph left it open too, expecting "-, +" for
its concentration indices, and gave its own reason: "espera-se que possa haver ou não
internalização do congestionamento, uma vez que não há consenso na literatura
sobre o tema" (it is expected that there may or may not be internalisation of
congestion, since there is no consensus in the literature on the subject)
(monograph, section 5, outside document). The article does not leave it open.
It takes the direction from the competition-quality literature, and it reads
the positive coefficient it finds as evidence for that hypothesis. The sign of
`rthhi` belongs to the article's second literature, not to the game.

### 1.3 What each literature assumed away

The two literatures did not answer each other. Each one could not see the
other's effect, because of an assumption that the article names (article,
Section 2.3).

**The airport literature assumes route symmetry.** Since Brueckner (2002),
the routes out of an airport are treated as alike, so that one representative
route stands for all of them. Under symmetry, every route has the same market
structure and the conditions of a route carry over to the airport: looking at
the route or at the airport gives the same answer. That is why these papers
measure dominance at the airport and carry no route concentration; the article
names Brueckner (2002), Mayer and Sinai (2003) and Santos and Robin (2010).

**The route literature sets the airport effect to zero.** It does not allow
for internalisation by the airline that dominates the airport, and it does not
use airport concentration to measure the incentive to manage delay; the
article names Mazzeo (2003), Rupp, Owens and Plumly (2006) and Greenfield
(2014). Delay driven by competition is produced on the route and nowhere
else. The article calls this a strong assumption, given what the first
literature had already found. Two papers, Mazzeo (2003) and Bubalo and Gaggero
(2015), do carry an airport variable next to the route one, but neither reads
it as a test of internalisation.

**[here]** One more work can be set beside those two, from the other side.
Rupp (2009), which the article cites for the airport (section 1.1), tests
internalisation and carries a route variable too. In its working-paper version
of November 2007, the delay equation has an indicator of monopoly routes among
the economic factors, next to airport concentration and the hub variables, and
the text reports what it finds for those routes. The question of the paper,
from its title on, is internalisation. Roucolle, Seregina and Urdanoz (2020)
later name Rupp (2009) and the article together as the works that treat delay
both as an externality and as an indicator of quality. So the two levels had
shared an equation before; what the article adds is to state the two
hypotheses, each with its own concentration and its own expected sign, and to
test them together. The published text of Rupp (2009) was not read here.

**The article drops both assumptions.** It does not impose symmetry, and it
allows internalisation to operate in parallel with the management of service
quality. The two concentrations then enter the same equation, each with the
reading its own literature gives it: `rthhi` measures the local effect and
`maxcthhi` the global one. This is the unifying framework of the title of the
article's Section 2.3, and it is what makes H1 and H2 testable at the same
time, on the same routes, with opposite expected signs.

### 1.4 The low-cost entrant

The article's main interest is what the entry of a low-cost carrier does to
the on-time performance of the full-service incumbents, on the route and at
the airport. The literature on entry it draws on is recent. Rupp and Sayanak
(2008) and Castillo-Manzano and Lopez-Valpuesta (2014) find that low-cost
carriers are more punctual than full-service ones. Bubalo and Gaggero (2015)
and Prince and Simon (2015) study how incumbents respond to entry, which is
the article's own question (article, Section 2.4). On the price side of the
same Brazilian entry, the article points to Huse and Oliveira (2012), who
study the effect of Gol's entry on the fares of the full-service carriers
(article, Section 1).

> **H3 (low-cost entry and the response in delays).** The entry of a low-cost
> carrier changes the incumbents' incentive to reduce flight delays.
>
> **H3a.** It changes their incentive to internalise congestion at the airport.
>
> **H3b.** It changes their incentive to improve service quality.

**H3 has no expected sign, and that is deliberate.** Unlike H1 and H2, the
article imposes no direction on the relation between entry and delay, because
the evidence conflicts. Prince and Simon (2015) find that entry raises the
incumbents' delays: price competition makes them cut costs, and keeping the
schedule is one of those costs. Bubalo and Gaggero (2015) find the opposite.
The internalisation literature, for its part, had not looked at entry at all
(article, Section 2.4). The two parts of H3 follow the two literatures: H3a
asks about the airport and is read on `maxalccfu` (Gol or Azul present in one
of the endpoint cities); H3b asks about the route and is read on `lcc` (Gol or
Azul selling tickets on the route in the month). The first is the non-price
*spillover* of the article's title: an effect that the entrant exerts, through
the city, on routes it does not fly.

**Where the game and the monograph stand.** The monograph has an assumption
about the entrant, and it has a direction:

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
the Cournot duopoly to 75; the entrant flies 45 of those flights against 15 for
each incumbent and internalises 0.6 of the marginal damage against 0.2 for each
of them. The entrant internalises more because it flies more, and it flies more
because it costs less: it is an argument of size, not of virtue.

The assumption and the hypothesis are two different statements. "Pressuposição
3" is about the entrant's own behaviour, and the monograph's Table 1 expected
its two low-cost dummies to reduce delay. H3 is about the response of the
incumbents, and the article gives it no sign. This repository keeps both and
does not use the first to sign the second: `lcc` and `maxalccfu` carry no
expected sign.

### 1.5 The conceptual model and the controls

The article draws its hypotheses in one figure (article, Fig. 1). Delay is
recorded against the airline, but it is produced by the interaction of the
airline, the airport and air traffic control, and by factors outside all
three: weather, strikes, incidents and accidents. Two interactions carry the
hypotheses. The vertical relation between airport and airline may produce
internalisation, and holds H1. The relation between market and airline, on the
route, may produce competition in quality, and holds H2. H3 enters through
both (article, Section 2.4).

The rest of the specification consists of controls. Flight volumes at the peak
(`dailyflcong`) and off it (`dailyflncong`) enter with a positive sign: more
flights, larger $`c(F)`$; the game predicts nothing for the off-peak period,
and the article finds the same sign in both. Three cause shares record
non-strategic delay and stay outside the game: weather and airport restriction
(`prwheather`), incidents (`princident`) and aircraft rotation (`pr_connc`). The
state of the airport is `maxprdel`, the larger share of delayed flights of the
two endpoint cities, all airlines: $`c(F)`$ is a function of everybody's
traffic, not only of the route's. The codeshare agreement (`cshare`) is
cooperation outside the game and has no expected sign. The table summarises:

| Hypothesis (article, Section 2) | Level | Regressor | Expected sign | Object of the game of chapter 3 |
|---|---|---|---|---|
| H1: airport congestion internalisation | airport, global | `maxcthhi` | - | own share of the marginal damage, Proposition 1 |
| H2: competition and quality | route, local | `rthhi` | + | market power, $`d' < 0`$ in equation (12); the game has no quality choice |
| H3a: low-cost entry and internalisation | airport, global | `maxalccfu` | none imposed | the entrant of "Pressuposição 3", through the city |
| H3b: low-cost entry and service quality | route, local | `lcc` | none imposed | the entrant of "Pressuposição 3", on the route |
| control | route | `dailyflcong` | + | peak volumes, $`f_1 + f_2`$ with $`c' > 0`$ |
| control | route | `dailyflncong` | + | off-peak volumes; no prediction from the game |
| control | route | `prwheather`, `princident`, `pr_connc` | + | non-strategic delay, outside the game |
| control | airport | `maxprdel` | + | the state of the airport, everybody's $`c(F)`$ |
| control | route | `cshare` | none | cooperation outside the game |

The hypotheses and the expected signs are the article's; the object of the game
is this repository's reading.

## 2. The bridge table: each hypothesis and what was published

![Figure 11: OLS against 2SGMM on the market-structure regressors](../../reports/theory/figures/fig11_sign_reversal.svg)

*Figure 11 sets side by side, for the four market-structure regressors, the OLS
coefficient of column (2) of Table 6 and the 2SGMM coefficient of column (2) of
Table 3, with the published stars. The bars are 95% intervals, computed here
from the published standard errors under the normal approximation. The point
estimates of both concentrations change sign. The reversal is firm for the
route: -0.446 to -0.179 by OLS, 0.016 to 1.623 by 2SGMM, the second barely above zero. For the city, the OLS interval, -0.278 to 0.490, contains zero,
so the figure shows a negative 2SGMM coefficient, -2.547 to -0.481, where OLS
finds nothing distinguishable from zero. Nothing is re-estimated.*

The table has one row per regressor. The expected sign is the article's
(section 1); the two results columns are the published coefficient with its
stars: column (2) of Table 3 is the 2SGMM with the LCC dummies, the article's
base model; column (2) of Table 6 is the same specification by OLS, without
instruments. Stars: \*\*\* 1%, \*\* 5%, \* 10%.

| Object of the game | Variable | Expected sign (article, Section 2) | Table 3, col. (2), 2SGMM (article, Table 3) | Table 6, col. (2), OLS (article, Table 6) | Reading |
|---|---|---|---|---|---|
| peak volumes: $`f_1 + f_2`$, with $`c' > 0`$ | `dailyflcong` | + | +0.0043 \* | +0.0016 | expected sign; positive in all six columns |
| off-peak volumes | `dailyflncong` | + | +0.0044 \*\* | +0.0014 | the game predicts nothing; the article finds the sign of the peak |
| non-strategic delay: weather and airport restrictions | `prwheather` | + | +4.7145 \*\*\* | +4.7385 \*\*\* | outside the game; the same magnitude in both estimators |
| non-strategic delay: incidents | `princident` | + | +6.1807 \*\*\* | +6.3062 \*\*\* | outside the game |
| non-strategic delay: aircraft rotation (code RA) | `pr_connc` | + | +2.4781 \*\*\* | +2.3032 \*\*\* | outside the game |
| the airport's congestion state: the larger delay share of the two endpoint cities | `maxprdel` | + | +1.5460 \*\*\* | +1.6945 \*\*\* | $`c(F)`$ belongs to everybody |
| cooperation outside the game | `cshare` | none | +0.0081 | +0.0132 | no star in either |
| market power on the route: $`d' < 0`$ in equation (12) | `rthhi` | +, H2 | **+0.8192 \*\*** | **-0.3126 \*\*\*** | the sign H2 expects in 2SGMM; OLS has the opposite sign |
| internalisation at the airport: the own share of the marginal damage, Proposition 1 | `maxcthhi` | -, H1 | **-1.5144 \*\*\*** | **+0.1057** | the sign H1 expects in 2SGMM; OLS misses it |
| an LCC on the route: "Pressuposição 3" | `lcc` | none imposed, H3b | -0.0412 | -0.1636 \*\*\* | no response on the route once concentration is instrumented |
| an LCC in an endpoint city: the non-price *spillover* | `maxalccfu` | none imposed, H3a | **-0.4234 \*\*** | -0.1793 | a response through the city, on the odds of delay; it is the article's title |
| the follower's reaction, $`\partial f_2/\partial f_1 = -\lambda`$ | no variable: it is the endogeneity | n/a | $`N`$ = 19,419; KP LM 139.2305; $`J`$ = 3.2199 ($`p`$ = 0.3589) | $`N`$ = 19,590; no instrument | the reaction becomes identification design, not a regressor |

Column (1) of Table 3, without the LCC dummies, has the same $`N`$ = 19,419, KP
LM 154.2698 and $`J`$ = 3.1132 ($`p`$ = 0.3745) (article, Table 3).

Three readings.

**(a) The two concentrations tell two stories, and the OLS/2SGMM pair is the
demonstration.** In OLS, `rthhi` comes out negative at 1% and `maxcthhi`
positive with no star; in 2SGMM both reverse: `rthhi` +0.8192 at 5%, `maxcthhi`
-1.5144 at 1% (article, Tables 3 and 6). Concentration on the route associated
with more delay is H2, the competition-quality relation; concentration at the
airport associated with less delay is H1, internalisation. In Table 3 the two
signs hold in all six columns, `rthhi` at 5% or better and `maxcthhi` at 1%,
which the article reads as clear evidence of internalisation and as evidence
for the competition-quality relation (article, Section 4). The reversal is not an anecdote of one cell: it occurs in the two
ODDS columns of each table and in no MINS column, where OLS and 2SGMM already
have the same sign and only the magnitude changes. The full pattern, and its
replication, are in chapter 7.

**(b) The low-cost entrant acts through the city, not through the route.** H3
had no sign to confirm; what the estimates give it is a direction and a level.
In column (2) of Table 3, `lcc` is -0.0412 with no star and `maxalccfu` is
-0.4234 at 5%. In OLS the order is reversed: `lcc` -0.1636 at 1% and
`maxalccfu` -0.1793 with no star (article, Tables 3 and 6). Instrumenting the
concentrations shifts the effect from the route to the city, and it is the city
effect, the spillover onto routes that the entrant does not fly, that gives the
article its title. In the columns in minutes, `lcc` changes sign and comes out
positive at 10% (+2.4889 and +2.7123 in columns (4) and (6)), while `maxalccfu`
remains negative and with no star (article, Table 3). The article's own reading
is measured: for H3a, some evidence that incumbents internalise more after
entry, in the odds of a delay and not in its length; for H3b, a response on the
route that is absent or significant only at 10%; and not enough evidence for
the cost-cutting response of Prince and Simon (2015) (article, Section 4).

**(c) The controls are stable.** In column (2) of each table, weather,
incidents, rotation and the state of the airport come out positive at 1% with
almost equal magnitudes in the two estimators; the volumes come out positive in
both, with stars only in 2SGMM (article, Tables 3 and 6). This is what one
expects of variables that are not in the game: the endogeneity of concentration
does not contaminate them.

## 3. The logic of identification, in one page

**Why concentration is endogenous to delay.** In the game, each airline chooses
flights by looking at the congestion that the other flights cause: the follower
reacts to $`f_1`$ with $`\partial f_2/\partial f_1 = -\lambda`$. Flights
determine shares, and shares determine the HHI. So the HHI of a route-month and
the delay of that route-month are decided in the **same** equilibrium: a route
with heavy delays may lose its marginal rival and become more concentrated, and
a concentrated route may be more or less punctual through the two channels of
section 1.2, fewer flights and less reason to keep the schedule. A route fixed effect does not solve this. It removes what is
constant on the route (distance, the size of the cities, the geography), not the
simultaneity within each month. An OLS coefficient of `rthhi` or `maxcthhi`
mixes the effect of concentration on delay with the effect of delay on
concentration, and Table 6 shows the result of that mixture.

**Why instruments, and which ones.** An instrument has to move the concentration
of this route-month without passing through the delay of this route-month. The
article's choice is of the Hausman type (Hausman, 1996), as in Piga and Bachis
(2006) and Mumbower, Garrow and Higgins (2014): the concentration of **other**
cities and routes, in neighbourhood bands and with lags (article,
Section 3.4). These are seven columns of the
article's estimation panel, `h1_maxcthhi`, `h2_maxcthhi`, `h3_maxcthhi`,
`lnh1_maxcthhi`, `l1h1_maxcthhi`, `l1h2_maxcthhi` and `h2_rthhi`, the authors'
spatial construction (article, Section 3.4). The exclusion hypothesis
is that shocks to an airline's strategy and cost are reflected in its
concentration in several cities at the same time, while the delay of a specific
route-month does not change the concentration of its neighbours. The two
endogenous variables are only `rthhi` and `maxcthhi`; the LCC dummies enter as
exogenous. The standard errors are robust to heteroscedasticity and
autocorrelation, with the kernel and the bandwidth the article takes from Baum,
Schaffer and Stillman (2007) (article, Section 3.4). The instrument lists, the
estimators, the kernel and the statistic that tests the strength of the
instruments are chapter 6
([06-specification-and-identification.md](06-specification-and-identification.md)).

**Why the sign reversal is the article's argument.** Table 6 exists to be
compared with Table 3: it is the same specification without instrumenting. If
the endogeneity were innocuous, the two estimators would give the same sign;
they give opposite signs for the two concentrations, exactly in the columns in
which the regressand is the proportion of delays (Figure 11). The direction of
the bias is the one simultaneity predicts: in OLS, route concentration seems to
reduce delay and airport concentration seems to increase it. 2SGMM gives the
signs that H2 and H1 state, and the overidentification test does
not reject the instruments ($`J`$ = 3.2199, $`p`$ = 0.3589 in column (2);
article, Table 3). That is why the replication of chapter 7 treats the reversal
as the article's sharpest claim and the cheapest one to check.

## 4. From the model to the column registry

Each variable of the model has an address in the registry
`src/airline_delays/schema/columns.py`, rendered in `docs/dictionary.md`. The
`article_panel` layer is the article's estimation panel (52 columns); the
`panel` layer is the reconstruction panel (228 columns), which carries the same
definitions where the VRA ("Voo Regular Ativo", ANAC's flight-leg record)
supports them and declares its own where it does not. Two choices of the
article shape the columns. The market is the city pair, not the airport pair,
the definition that Brueckner, Lee and Singer (2014) support for many analyses
of air transport. And city concentration takes the larger value of the two
endpoint cities, as in Boguslaski, Ito and Lee (2004), on the argument that one
concentrated endpoint is enough to produce the effect (article, Section 3.3).
The table says where each object lives.

| Object of the model | Variable in the article (layer `article_panel`) | Definition in the registry | In the reconstruction panel (layer `panel`) |
|---|---|---|---|
| traffic $`F = f_1 + f_2`$ | `f`, `dailyfl` | scheduled flights in the route-month, realised plus cancelled; `f` per day of the month | same names and definitions |
| traffic at the peak and off it | `dailyflcong`, `dailyflncong` | flights per day in the hours classified as congested by declared capacity, and the complement | not loaded; the internal p90 proxy has another name (`docs/notes/features.md`) |
| the incumbents' delay $`t(F)`$ | `fsc_oddsarr`, `fsc_minsarr`, `fsc_minsp15arr` and the three for departures | log-odds of the proportion of FSC arrivals more than 15 minutes late; mean minutes; minutes beyond 15; the article's FSC set | same names and definitions |
| the state of the airport, $`c(F)`$ | `maxprdel` | the larger proportion of delayed flights between the two endpoint cities, all airlines | `maxprdel_proxy`, under another name: the exact definition was not recovered |
| the own share of the marginal damage | `maxcthhi` (and `gmchhi`) | the larger passenger HHI between the two endpoint cities (statistical data of ANAC, Brazil's civil aviation agency); the geometric mean as an alternative | exists and is null; `maxcthhi_flights` is the version on flights |
| market power on the route, $`d' < 0`$ | `rthhi` | route HHI on paid passengers | exists and is null; `rthhi_flights` is the version on flights |
| the low-cost entrant | `lcc`, `maxalccfu`; components `pres_glo`, `pres_azu`, `olccfu`, `dlccfu` | Gol or Azul sold tickets on the route (fare microdata); present in an endpoint city | same names, read from the operation in the VRA and not from ticket sales |
| non-strategic delay | `prwheather`, `princident`, `pr_connc` | shares of flights by justification code of IAC 1504, the regulation that defines the delay and cancellation codes | same names and definitions |
| the follower's reaction, $`-\lambda`$ | `h1_maxcthhi`, `h2_maxcthhi`, `h3_maxcthhi`, `lnh1_maxcthhi`, `l1h1_maxcthhi`, `l1h2_maxcthhi`, `h2_rthhi` | concentration of other city pairs, by neighbourhood band and lag: the seven instruments | not loaded: they derive from the passenger HHIs |
| tolls $`T_1`$, $`T_2`$ and slots | no regressor | n/a | `data/external/slots.csv`, `data/external/capacity.csv` |

What the reconstruction panel does not carry with a value is listed in chapter
5 ([05-the-data.md](05-the-data.md)); the reason is the source, except for
`maxprdel`, whose exact definition was not recovered: the passenger HHIs and
the instruments await ANAC's statistical data, the peak counts await the
capacity declarations.

## 5. The 2018 critique

Guo, Jiang and Wan (2018) build on the separation of section 1.3 (route
concentration linked to quality, airport concentration linked to
internalisation) and point out that controlling for airport traffic removes,
together with the residual market effect, the part of internalisation that
operates through price. Their answer is to move the test elsewhere, from delay
to the fare. What they found, and what it changes in the reading of
"Pressuposição 3", is chapter 8 ([08-reception.md](08-reception.md)).

## 6. A limit the article states: the schedule itself

The article names a limit of its own measure. Delay is counted against the
published schedule, and an airline at a congested airport can lengthen the
schedule: a padded flight absorbs the congestion and arrives on time. The
article keeps the traditional measure, says that accounting for schedule
padding may be a necessary extension, and points to Villemeur et al. (2014) on
the issue (article, Section 3.3).

## Scope and next steps

This chapter states the article's hypotheses, places the game next to them and
shows what was published; it re-estimates nothing and does not compare the monograph with the article
coefficient by coefficient, because the unit of observation, the basis of the
HHI, the estimator, the regressand and the delay threshold differ between the
two studies. The next step is chapter 5, which describes the data from which the
variables of this table are built, and chapter 6, which closes the specification
and the identification.

## Where to check

The key of each number in the text, in order. All are in
`reports/theory/model.json` unless another file is named:

| Section | What it supports | Where |
|---|---|---|
| 1.1 | the bounds of $`\lambda`$ and the tolls: 3/4, 1/2, 1 and 0 | `reaction_slope`: `lambda_lower`, `lambda_upper_exclusive`; `tolls`: `leader_over_MCD_linear`, `cournot_over_MCD`, `atomistic_over_MCD`, `monopoly_over_MCD` |
| 1.1 | the efficient total can be split in many ways; the tolls at each split | `efficient_split`; `split_welfare_total_only` and `split_tolls` in `supplementary_checks` |
| 1.1 | the two duopolies: 0.556 against 0.50, 67.5 against 60 | `duopolies_of_chapter_3` of `reports/theory/unified.json` |
| 1.4 | the triopoly: 60 to 75 flights, 45 against 15, 0.6 against 0.2 | `extension_lcc.duopoly_cournot.F`; `extension_lcc.triopoly`: `F`, `flights`, `internalised_share` |
| 1.4, 1.5 | the hypotheses, the expected signs and the objects of the game | `bridge.rows`: `hypothesis`, `expected_sign`, `theory_object` |
| 1.5, 4 | the three cause shares, by justification code | `DECISIONS.md` ADR-0005 |
| 2 | Figure 11: coefficients, standard errors and intervals | `figures.fig11.quantities` of `reports/theory/figures.json`, from `src/airline_delays/estimation/published.json` |
| 2 | the two results columns of the table | `bridge.tables.table3.variables.<var>.columns.2`, `bridge.tables.table6.variables.<var>.columns.2`, in the order of `bridge.rows` |
| 2 | the statistics of the last row | `table3.columns.2.stats`, `table6.columns.2.stats` of `src/airline_delays/estimation/published.json` |
| 2, (a) | the signs of the two concentrations in all six columns | `bridge.tables.table3.variables` |
| 2, (b) | the pattern of `lcc` by column | `bridge.tables.table3.variables.lcc.pattern` |
| 4 | the flights counted in $`F`$ | `DECISIONS.md` ADR-0002 |
| 4 | congested hours, the concentration on flights, and the records of slots and capacity | `DECISIONS.md` ADR-0007 |
| 4 | the full-service set of the regressands | `DECISIONS.md` ADR-0013 |
| 4 | the publication of the article's estimation panel | `DECISIONS.md` ADR-0020 |
| 4 | the columns the reconstruction panel does not carry, and the sources they await | `reconstruction.article_columns_missing` of `reports/summary.json`; `docs/data-availability.md`, sources 3 and 6 |

- The article, Sections 1 and 2 (the two literatures, H1, H2, H3 and Fig. 1),
  3.3 and 3.4 (the variables and the instruments) and 4 (the reading of the
  results).
- Section 1.3, Rupp (2009): the working paper of 1 November 2007 (East Carolina
  University; the address is in the bibliography), read on 2026-12-26. The
  monopoly route indicator is in the text before equation (6), on page 16 of
  the file, and in Table 6; what the paper finds for those routes is on page
  24 of the file. The sentence of Roucolle, Seregina and Urdanoz (2020) is read
  in the citing sentences that the Semantic Scholar record of the article
  gives for that work, on the same date. Both are outside documents.
- `reports/theory/model.json`: `bridge.rows` (hypotheses, expected signs,
  objects of the game), `bridge.tables.table3` and `bridge.tables.table6`
  (published coefficients by column and sign pattern), `tolls`,
  `reaction_slope`, `extension_lcc`. Regenerated by `just theory`.
- `src/airline_delays/estimation/published.json`: Tables 2-7 transcribed from
  the article, including the `stats` of each column.
- `reports/theory/figures.json`, `fig11`: the values and intervals drawn in
  Figure 11.
- `docs/dictionary.md`, layers `article_panel` and `panel`: the definition of
  each column of section 4.

Full references in [bibliography.md](bibliography.md).
