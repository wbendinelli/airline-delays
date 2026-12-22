# The economics of airport congestion

This chapter opens Part I and builds, from zero, the microeconomics on which
the rest of the study depends. The reader comes away knowing why airport
congestion is a negative externality, why the efficient level of congestion is
not zero, how a toll per flight and a slot quota reach the same point and when
each one errs, what a new runway does and what it does not do, why the
*hub-and-spoke* network pulls in the opposite direction, and how the
literature arrived at the question that Bendinelli, Bettini & Oliveira (2016,
*Transportation Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001)
took to the data: whether the airline that dominates an airport already builds
into its own decisions the delay it causes. The text follows sections 2 and 3
of the author's undergraduate monograph (USP, 2013), cited as an outside
document. The five figures are parametric redrawings made by
`src/airline_delays/theory/figures.py`, adapted from Cohen and Coughlin (2003)
and from Cohen, Coughlin and Ott (2009), not copied: every number in the prose
is a coordinate of `reports/theory/figures.json`, with the key named, or a
transcription marked "(monograph, outside document)". Nothing here is
estimated.

## 1. Congestion as a negative externality

A negative externality is a cost that one agent's decision imposes on third
parties without passing through a price. At a full airport, the extra flight
that an airline schedules at the peak delays the flights of the others. Whoever
schedules it pays for fuel, crew and the landing charge, the private cost, and
does not pay for the delay of others, which stays with third parties:

> "os custos sociais (ou seja, os custos privados mais os custos forçados a
> terceiros) excedem os custos privados."
> (the social costs, that is, the private costs plus the costs forced on third
> parties, exceed the private costs.)
>
> (monograph, section 2.1, outside document)

Write $`Q`$ for the number of flights scheduled in the peak period,
$`\mathrm{PMC}(Q)`$ for the private marginal cost of a flight and
$`\mathrm{MEC}(Q)`$ for the marginal external cost, the delay that this flight
imposes on the others. The social marginal cost is the sum:

```math
\mathrm{SMC}(Q) = \mathrm{PMC}(Q) + \mathrm{MEC}(Q) \tag{1.1}
```

Everything that follows derives from $`\mathrm{MEC}(Q) > 0`$ above a certain
traffic. Below the capacity threshold one more flight delays nobody; above it,
each additional flight delays all those already competing for the runway, and
the delay grows with the queue. The threshold is a physical number: at
Congonhas, 33 movements per hour for commercial aviation after 2007
(`data/external/capacity.csv`). The monograph measures the scale of the problem
with two ANAC numbers: 33.6% of flights delayed in 2007 and 12.9% in 2012
(monograph, introduction, outside document), neither recomputed here.

**[here]** The same object reappears in Part II under another name. There the
traffic is $`F`$ flights and $`c(F)`$ is the congestion cost per flight; the
marginal external cost of a flight is what it adds to the cost of all the
flights at the airport, $`F\,c'(F)`$, which chapter 3 calls the marginal congestion damage,
$`\mathrm{MCD}`$. This chapter speaks of $`\mathrm{MEC}`$; the model, of
$`\mathrm{MCD}`$; it is the same quantity.

## 2. The efficient level of congestion and the Pigouvian toll (Figure 1)

![Figure 1. The efficient level of congestion](../../reports/theory/figures/fig1_efficient_level.svg)

*What to see: the market stops at A, where the marginal benefit crosses the
private cost; the optimum is at C, where it crosses the social cost; the
triangle ABC is the waste. Curves and coordinates in
`reports/theory/figures.json`, key `fig1`.*

The private marginal cost is flat while the airport has room and rises from the
congestion threshold $`Q_c`$ on. The social marginal cost coincides with it
below $`Q_c`$ and pulls away above, because it adds the delay imposed on the
others. The marginal benefit $`\mathrm{MB}`$ falls with volume. The airline
that decides alone schedules until the marginal benefit equals **its own**
cost, point A; the planner stops where the marginal benefit equals the
**social** cost, point C:

```math
\mathrm{MB}(Q_P) = \mathrm{PMC}(Q_P), \qquad \mathrm{MB}(Q_S) = \mathrm{SMC}(Q_S) \tag{1.2}
```

| quantity | value | key in `figures.fig1` |
|---|---|---|
| congestion threshold $`Q_c`$ | 40 | `quantities.Q_c` |
| slopes above $`Q_c`$: $`\mathrm{PMC}`$, $`\mathrm{SMC}`$, $`\mathrm{MB}`$ | 0.5; 1.5; -1 | `curves` |
| private equilibrium, point A: $`Q_P`$, $`P_P`$ | 60, 40 | `quantities.Q_P`, `quantities.P_P` |
| social optimum, point C: $`Q_S`$, $`P_S`$ | 52, 48 | `quantities.Q_S`, `quantities.P_S` |
| area of the triangle ABC | 80 | `quantities.triangle_ABC_area` |
| Pigouvian toll at $`Q_S`$ | 12 | `quantities.toll_pigou_at_QS` |
| segment AD, $`P_S - P_P`$ | 8 | `quantities.toll_AD_equals_PS_minus_PP` |

Note what the figure does **not** say:

> "o nível eficiente de congestionamento não é zero, mas sim uma certa
> quantidade positiva."
> (the efficient level of congestion is not zero, but a certain positive
> quantity.)
>
> (monograph, section 2.2, outside document)

Between $`Q_c`$ and $`Q_S`$ there is a queue, and it pays: each of those flights
is worth more than it costs society as a whole. The waste lies between $`Q_S`$
and $`Q_P`$, the flights whose social cost exceeds the benefit, and it measures
the area of the triangle ABC.

**The Pigouvian toll.** The classic remedy for an externality is to charge
whoever causes it exactly the cost it imposes on others. A toll per flight equal
to the marginal external cost at the optimum,

```math
t^{*} = \mathrm{SMC}(Q_S) - \mathrm{PMC}(Q_S) = \mathrm{MEC}(Q_S) \tag{1.3}
```

shifts the private cost up by $`t^{*}`$ and makes the airline stop at C of its
own accord. In the redrawing, $`t^{*}`$ is 12. **[here]** The text of the
monograph identifies the toll with the segment AD, "a diferença entre
$`P_S`$ e $`P_P`$" (the difference between the two), which measures 8. The two
quantities coincide only when the private cost is flat between $`Q_S`$ and
$`Q_P`$; with $`\mathrm{PMC}`$ already sloping in that stretch,
$`P_S - P_P`$ understates the toll required. It is the toll of (1.3) that Part
II generalises to airlines with market power.

**Price or quantity.** The toll is the price instrument. The quantity instrument
is to limit landings and take-offs per time window, the concept of the slot, and
to fix supply at $`Q_S`$. The two lead to the same point, but quantity brings a
question that price does not: who gets the slots. *Grandfathering* protects the
incumbent and may leave valuable times with those who value them least. The
auction, with secondary resale, induces bids that reveal the true value and
leaves the revenue with the public authority, the "value capture" of Cohen,
Coughlin and Ott (2009), which could finance less efficient airports. Brueckner
(2009) formalises the comparison with airlines that have market power and shows
that a slot auction can reproduce the result of the congestion toll. Oliveira
(2012) takes the discussion to the Brazilian case: grandfathering against the
reallocative regulation of a scarce infrastructure. The dates on which Guarulhos
and Santos Dumont came to have coordinated schedules, in 2009, are in
`data/external/slots.csv`.

## 3. Price or quantity under uncertainty (Figure 2)

The previous section assumes an omniscient regulator. Figure 2 keeps the costs
known and removes the knowledge of the benefits: the regulator acts on an
expected marginal benefit, $`\mathrm{MB}_E`$, and the world delivers a realised
one, $`\mathrm{MB}_R`$, which is higher.

![Figure 2. Marginal benefit under uncertainty](../../reports/theory/figures/fig2_uncertainty.svg)

*What to see: with the realised benefit above the expected one, the quota leaves
too few flights (triangle ABC) and the toll leaves too many (triangle CEF); the
smaller of the two triangles points to the instrument that errs less.
Coordinates in `reports/theory/figures.json`, key `fig2`.*

Calibrated on the expectation, the regulator chooses a toll per flight or a
quota of flights, and both are right for $`\mathrm{MB}_E`$. When the realised
benefit surprises upwards, each instrument errs in its own way: under the toll,
the airline sees the private cost shifted and schedules too many flights; under
the quota, it is held at the old volume, too few flights.

| quantity | value | key in `figures.fig2.quantities` |
|---|---|---|
| toll set on the expectation | 12 | `toll_set_on_expectations` |
| quota set on the expectation | 52 | `Q_Q_quota` |
| flights under the toll when the benefit surprises | 62 | `Q_T_under_the_toll` |
| efficient volume under $`\mathrm{MB}_R`$, point C: $`Q_S`$, $`P_S`$ | 58, 57 | `Q_S_efficient_under_MB_R`, `P_S` |
| loss from the quota, triangle ABC | 45 | `triangle_ABC_area_quantity_regulation` |
| loss from the toll, triangle CEF | 20 | `triangle_CEF_area_price_regulation` |
| slope of the marginal external cost, $`\mathrm{SMC} - \mathrm{PMC}`$ | 1 | `slope_marginal_external_cost` |
| slope of the net private marginal benefit, $`\mathrm{MB} - \mathrm{PMC}`$ | 1.5 | `slope_net_private_marginal_benefit` |

> "Conforme a Figura 2, a área do triângulo CEF é menor que a área do
> triângulo ABC. Portanto, a regulação via preços seria preferível à de
> quantidade."
> (According to Figure 2, the area of the triangle CEF is smaller than the area
> of the triangle ABC. Therefore, regulation through prices would be preferable
> to regulation through quantity.)
>
> (monograph, section 2.3, outside document)

**[here]** This is not an accident of the drawing, and the general rule has a
name: Weitzman (1974). Two slopes decide, and neither is a curve of the
figure. One is the marginal external cost, the gap between
$`\mathrm{SMC}`$ and $`\mathrm{PMC}`$, which rises by 1 per flight. The other
is the airline's net private marginal benefit, $`\mathrm{MB}`$ less
$`\mathrm{PMC}`$, which falls by 1.5 per flight. The toll leaves the volume to
the airline, and the airline answers the surprise along its net private
benefit; the quota holds the volume and ignores the surprise. While the
external cost is the flatter of the two, as here, the toll errs less. When it
is the steeper, the quota errs less, and at equal slopes the two tie. The
slope of $`\mathrm{SMC}`$ against that of $`\mathrm{MB}`$ does not decide:
with an $`\mathrm{SMC}`$ slope of 3 in place of 1.5, still steeper than the
benefit, the same surprise costs 28.125 under the quota and 78.125 under the
toll (`counter_example_loss_quota`, `counter_example_loss_toll`). The
monograph reaches its conclusion through the geometry of the figure, without
citing the rule.

Four developments complete section 2.3 of the monograph. **Cost uncertainty.** If
the doubt lies in the external cost, the part of $`\mathrm{SMC}`$ that the
airline does not pay, and not in $`\mathrm{MB}`$, price and quantity give the
same result: under the toll the airline's volume does not respond to a cost it
does not bear. **Tolls per airline.** The large airline already
suffers part of the queue it causes; with two airlines, the larger pays a
**lower** toll than the smaller, a result that chapter 3 derives as Proposition
1. **Quantity with trading.** Slots distributed free of charge and traded among
the airlines reach the efficient result if transaction costs are low, a Coasean
argument that defends grandfathering as regards efficiency, never as regards
entry. **Airports are not islands.** Neighbours are substitutes through
passengers and complements through the network, and Czerny (2006) shows that,
under a toll, demand uncertainty propagates between airports, while the slot
constraint interrupts it, the only argument of the section in favour of
quantity.

## 4. Expanding the airport (Figure 3)

Toll and slot move demand along the curves. Expanding the airport shifts
$`\mathrm{PMC}`$ and $`\mathrm{SMC}`$ to the right and pushes the congestion
threshold out.

![Figure 3. Social and private marginal cost before and after an expansion](../../reports/theory/figures/fig3_expansion.svg)

*What to see: the same cost curves before and after the threshold jumps. With
elastic demand the equilibrium follows the capacity and remains congested; with
inelastic demand it stays put and the queue disappears. Coordinates in
`reports/theory/figures.json`, key `fig3`.*

What decides the result is who responds to price. With elastic demand, volume
grows until it nearly fills the new capacity: the equilibrium migrates beyond the
new threshold and congestion survives the works. With inelastic demand, volume
does not change, the price falls and the queue ends. New capacity buys more
travel, not less queue, whenever demand responds.

| quantity | value | key in `figures.fig3.quantities` |
|---|---|---|
| threshold before and after the expansion, $`Q_T`$ and $`Q_{TX}`$ | 40, 64 | `Q_T`, `Q_TX` |
| equilibrium with elastic demand, before and after | 60, 68 | `Q_E_before`, `Q_E_after` |
| congested after the expansion, elastic demand | yes | `elastic_still_congested_after` |
| volume with inelastic demand | 50 | `Q_I` |
| price with inelastic demand, before and after | 35, 30 | `P_I_before`, `P_I_after` |
| congested after the expansion, inelastic demand | no | `inelastic_uncongested_after` |

There remains what the comparison hides: whether the expansion is worth what it
costs. Cohen and Coughlin (2003) weigh it against three benefits (congestion
avoided, new trips and operating savings) and none of the three is automatic. In
the repository, `data/external/capacity.csv` keeps the declared hourly capacity
of which there is a record, and `DECISIONS.md` ADR-0007 records that the
congestion measure by declared capacity awaits the collection of ANAC's seasonal
declarations; the article's estimation panel carries the counts of peak and
off-peak flights made by the authors themselves.

## 5. Network externalities (Figures 4 and 5)

So far, one airport alone. The system is a *hub-and-spoke* network: whoever
boards at a *spoke* benefits those who connect at the *hub*, and that benefit
does not enter the local planner's account. It is a **positive** externality, and
it calls for the remedy symmetrical to that of section 2.

![Figure 4. Airport expansion taking network externalities into account](../../reports/theory/figures/fig4_network_externality.svg)

*What to see: the local marginal benefit stops at $`Q_0`$; the social benefit,
which includes the network, justifies $`Q_1`$; the vertical distance between the
two curves at $`Q_1`$ is the subsidy. Coordinates in
`reports/theory/figures.json`, key `fig4`.*

The planner who equates the **local** marginal benefit to the marginal cost stops
at $`Q_0`$; the **social** marginal benefit, which includes the network, lies
above, and the efficient volume is $`Q_1`$. The difference between the curves at
$`Q_1`$ is the subsidy, or the intergovernmental transfer, that takes $`Q_0`$ to
$`Q_1`$: the toll of section 2 with the sign reversed.

Together, the two externalities point to opposite sides, and Figure 5 puts them
in the same graph.

![Figure 5. Congestion and network externalities](../../reports/theory/figures/fig5_congestion_and_network.svg)

*What to see: correcting only the congestion would reduce the volume; correcting
only the network would increase it; correcting both, the optimum falls on the
market volume, because the figure was calibrated for the effects to cancel out.
Coordinates in `reports/theory/figures.json`, key `fig5`.*

| quantity | value | key |
|---|---|---|
| market volume $`Q_0`$ (Figure 4) | 70 | `figures.fig4.quantities.Q_0` |
| efficient volume with the network $`Q_1`$ (Figure 4) | 85 | `figures.fig4.quantities.Q_1` |
| subsidy at $`Q_1`$ (Figure 4) | 15 | `figures.fig4.quantities.subsidy_at_Q_1` |
| market volume $`Q_0`$ (Figure 5) | 60 | `figures.fig5.quantities.Q_0` |
| correcting only the congestion (Figure 5) | 52 | `figures.fig5.quantities.Q_S_congestion_only` |
| correcting only the network (Figure 5) | 73.3333 | `figures.fig5.quantities.Q_N_network_only` |
| correcting both: $`Q^{*}`$, $`P^{*}`$ (Figure 5) | 60, 60 | `figures.fig5.quantities.Q_star`, `.P_star` |
| $`Q^{*} = Q_0`$ (Figure 5) | yes | `figures.fig5.quantities.Q_star_equals_Q_0` |

In Figure 5 the optimal policy is to do nothing, and the monograph does not sell
this as a general rule:

> "quando representados os dois tipos de externalidades, a prescrição
> política é ambígua, a menos que se saibam os tamanhos dos efeitos."
> (when the two types of externalities are represented, the policy prescription
> is ambiguous, unless the sizes of the effects are known.)
>
> (monograph, section 2.4, outside document)

If congestion weighs more, a toll is due; if the network weighs more, a subsidy;
if they tie, silence. Which is the case is an empirical question, and it is the
article's question.

## 6. The internalisation debate, in order

Demand grows faster than airport capacity (Czerny and Zhang 2011), and the
obvious answer, raising the toll to the efficient level of Figure 1, runs into
three features of the industry. The **vertical structure**: airports upstream,
airlines downstream, each with its own price. The **oligopoly**: few airlines,
each with a visible slice of the traffic. The **heterogeneity of passengers**:
those who travel on business value time more. The point of contention is
**internalisation**. The large airline suffers part of the queue it causes; if it
already builds that cost into its own decisions, the efficient toll falls below
the atomistic level, that of airlines without market power, which treat all delay
as external, and charging a dominant airline the atomistic toll would be charging
twice.

**Brueckner (2002)** opens the debate by bringing to air travel the model of
surface transport. The monopolist internalises in full, because every delayed
flight is its own; under Cournot, each airline internalises only the congestion
it imposes on its own flights, its share of the traffic; and the efficient toll
is the share **not** internalised, smaller the larger the airline. The article
also brings evidence: more concentrated airports have less delay. As Oliveira
(2012) observes, the result is illuminating about the role of the regulator.
**Mayer and Sinai (2003)** separate two effects that concentration mixes: the
*hub* increases delays, because the airline concentrates flights in the same
window to maximise connections, and concentration reduces them, because the
dominant airline internalises. Not every delay is an evil: the *hub*'s delay is
the price of a network. **Daniel (1995)**, with a bottleneck model and stochastic
queues for the Minneapolis *hub*, concludes in the negative: if the dominant
airline cuts flights, competitors without barriers fill the gap, and the
incentive evaporates; the dominant airline behaves as atomistic. **Daniel and
Harback (2008)** test the hypothesis at the large North American *hubs*, reject
it and propose treating all delays as external.

**Brueckner and Van Dender (2008)** tie the two views together and change the
question: what decides is not concentration, it is the **structure** of the game.
With a Stackelberg leader facing a competitive fringe, the leader foresees that
each flight cut will be taken up by the fringe, and the efficient toll returns to
the atomistic level, Daniel's world. With one leader and one follower, the leader
internalises part, the follower internalises as in Cournot, and the leader's toll
lies between the Cournot toll and the atomistic one: **[BVD]** Proposition 1,
which chapter 3 derives. **Rupp (2009)** takes the question to a direct test with
flight data from the United States, and the evidence it finds is mixed; the
monograph cites it among those that find internalisation (monograph, section 3,
outside document). **Ater (2012)** finds the channel: at concentrated airports,
the airline spaces its schedule more as its share grows, which reduces delays and
limits the effect of a toll. To internalise is to reschedule, not only to fly
less.

Around that axis, the literature adds pieces. **Pels and Verhoef (2004)** confirm
Cournot internalisation and add the market power distortion: the optimal toll
subtracts from the marginal damage both the share already internalised and the
correction for price above marginal cost. **Morrison and Winston (2007)** stand
in the middle: only part of the delays is internalised, and the efficient toll
lies between the atomistic one and zero. **Zhang and Zhang (2006)** link
internalisation to capacity: with internalisation, the toll that can be charged
is limited, and with it the resources to invest. **Basso and Zhang (2008)** show
that the private airport charges more and reduces welfare: less congestion is not,
in itself, better. **Czerny and Zhang (2011)** bring in the passenger: it may be
worth raising the charge to protect those with a high value of time, an effect
capable of dominating the market one.

| work | market structure | who internalises | efficient toll relative to the atomistic one |
|---|---|---|---|
| Brueckner (2002) | monopoly and Cournot oligopoly | in full under monopoly, its own share under Cournot | zero under monopoly, reduced under Cournot |
| Mayer and Sinai (2003) | network *hubs* | the dominant airline, while the network effect raises delays | small, with little effect on the flight schedule |
| Daniel (1995) | dominant airline facing a fringe with free entry | nobody, in practice | equal to the atomistic one |
| Daniel and Harback (2008) | dominant airline with a fringe, empirical test | hypothesis rejected in the data | equal to the atomistic one, with all delay treated as external |
| Brueckner and Van Dender (2008) | Stackelberg leader with a fringe, or with one follower | with a fringe, no; with one follower, in part | atomistic with a fringe; between Cournot and atomistic with one follower |
| Rupp (2009) | North American airports, empirical test | mixed evidence | no single prescription |
| Ater (2012) | concentrated airports | the dominant airlines, through the spacing of schedules | positive only at the peaks of queueing cost |
| Pels and Verhoef (2004) | Cournot oligopoly | its own share | reduced by the share and by the market power correction |
| Morrison and Winston (2007) | oligopoly with dominance | partially, the dominant airlines | below the atomistic one, without reaching zero |
| Zhang and Zhang (2006) | oligopoly with market power and an investing airport | the airline itself, which limits the toll that can be charged | reduced, at the cost of the financing of capacity |
| Basso and Zhang (2008) | public airport compared with the private one | the issue is the owner of the airport, not the airline | higher under a private airport, with a welfare loss |
| Czerny and Zhang (2011) | heterogeneous passengers, non-atomistic airlines | the airlines, but the passenger effect dominates | above what market power alone would justify |

## 7. The low-cost business model and the entrant

Section 4.5 of the monograph leaves regulation and enters the firm. The low-cost
model, "sem supérfluos" (no frills), because the airline offers only the basic
service, produced a vocabulary of its own. The **Southwest effect** is the fall
in fares when an airline of this type starts to serve an airport that had none
(Pitfield 2008). There is no single definition, but there is consensus on the
method: low fares through strategies that sometimes remove elements of the
production function and sometimes reduce those that remain, such as charging for
on-board services, shortening the turnaround time, cutting sales commissions and
negotiating hard the charges with airports and suppliers.

The lower price generates new traffic more than it transfers it: the volume of
the incumbents changes little, but the financial result worsens. Button (2012)
describes the structural change (fares falling, demand growing, traditional
carriers losing share) and asks whether the model is sustainable. Dresner, Lin
and Windle (1996) argue that the effect is larger than was estimated, because of
the spillovers of Southwest's service onto adjacent competing routes. Morrison
(2001) measures the actual, adjacent and potential competition brought by
Southwest on North American routes in 1998: Southwest's own passengers gained 3.4
billion dollars and those of the other operators, 9.5 billion (monograph, section
4.5, outside document). The model also affected the airports: to keep costs low,
these airlines use small, secondary or tertiary airports, or dedicated terminals
at the main ones. This is competition outside the regulated environment, and the
reason why Gudmundsson, Paleari and Redondi (2014) find the low-cost carriers
where the congestion is not. Francis, Fidato and Humphreys (2003) question the
sustainability of the arrangement: the success of many came from the fast growth
of passengers at the airports where they operate, but many failed, and contracts
that reflect the risk of failure become harder as entrants proliferate.

**Two strategies, two Brazilian cases.** An entrant can create a new market or
contest an existing one. **Azul** followed the first, with secondary or regional
airports as its target: Viracopos, in Campinas, is the concrete case, which the
monograph describes without naming (observation of this repository). **Gol**,
between 2001 and 2005, followed the second: large markets already contested, with
competitive prices. Oliveira (2009) divides its first years into two phases. In
the "baixo custo, tarifa baixa" (low cost, low fare) phase growth was
exponential, driven by lower prices, aggressive advertising, demand stimulation,
the exit of Transbrasil and access to Congonhas in the first year and to Santos
Dumont and the Rio de Janeiro-São Paulo air shuttle (Ponte Aérea) in the second.
In the following phase, only "baixo custo" (low cost), growth cooled but remained
constant, under the fall in competitors' prices, the currency devaluation of
2002, the Varig-TAM *code share* of 2003 and the re-regulation by the Departamento
de Aviação Civil (Department of Civil Aviation), with a supply freeze in 2003 and
restrictions on aggressive pricing in 2004. In the background is the deregulation
of the domestic air travel market from 2000 on, which allowed lower fares by
increasing competition. Whatever the strategy, the low fare is the competitive
advantage, and it weighs more where there are competitors.

**Why the entrant changes the incentives.** The literature of section 6 deals
with airlines whose position is given; the entrant changes the position of all.
In terms of the game, three things happen at the same time. First, the number of
players changes: with $`n`$ airlines in Cournot, each internalises its share
$`f_i/F`$ of the marginal damage, and the sum of the shares is always one; the
entrant takes share from the incumbents, which come to internalise less. Second,
who has size changes: the lower-cost airline flies more and, for that reason,
internalises more. Third, the structure changes: a leader that anticipated a
single follower loses the predictability on which the Stackelberg model depends.
This is the ground of the monograph's **Pressuposição 3** (Assumption 3):
**[monograph]** the hypothesis that the entry of a low-cost carrier breaks the
Stackelberg game and that such an airline has a reason of its own to internalise
congestion, stated and discussed in chapter 3. **[here]** This repository's
numerical extension gives a size to the first two effects, with an entrant of
lower cost per seat in a Cournot triopoly with linear cost (`extension_lcc` in
`reports/theory/model.json`):

| quantity | duopoly of incumbents | triopoly with the entrant | key in `extension_lcc` |
|---|---|---|---|
| cost per seat: entrant, incumbents | n/a, 200 | 170, 200 | `entrant_tau`, `incumbent_tau` |
| flights: entrant, incumbents | n/a, 30 and 30 | 45, 15 and 15 | `duopoly_cournot.flights`, `triopoly.flights` |
| internalised share of the marginal damage | 0.5 and 0.5 | 0.6, 0.2 and 0.2 | `duopoly_cournot.internalised_share`, `triopoly.internalised_share` |
| total traffic $`F`$ | 60 | 75 | `duopoly_cournot.F`, `triopoly.F` |

The entrant internalises the largest share because it flies more, and it flies
more because it costs less; the incumbents go from half to one fifth each, and
total traffic rises. The two movements are what the article looks for in the
data: a low-cost carrier on the route and at the airport, and what its presence
does to everyone's delay.

## 8. Scope and next steps

The figures are stylised: piecewise linear curves with parameters chosen in
`src/airline_delays/theory/figures.py`, not calibrated to Brazilian data; the
areas and tolls of sections 2 to 5 are properties of the drawing, not of the
world. The review in section 6 covers the literature up to 2012, which is the
monograph's; what came later, Guo, Jiang and Wan (2018) and the reception of the
article, is in chapter 3
([03-the-congestion-game.md](03-the-congestion-game.md)) and in chapter 8
([08-reception.md](08-reception.md)). The ANAC percentages of section 1 are
transcriptions from the monograph and are not to be compared with the numbers of
the replication without checking definition and universe. Five works in the
bibliography, Morrison (1987), Schank (2005), Czerny (2010), Santos and Robin
(2010) and de Neufville and Odoni (2013), are supporting reading for this
chapter, on runway pricing, congestion management, the determinants of delays and
airport planning, and are not discussed here.

The next step is formal. This chapter said **what** internalising is and **why**
market structure matters; it remains to say **how** an airline decides how many
flights to schedule when it knows that the rival will react. Chapter 2
([02-game-theory-fundamentals.md](02-game-theory-fundamentals.md)) teaches, with
airline examples, the tools this question needs (games, Nash equilibrium,
reaction functions, backward induction, the Pigouvian toll as a mechanism), and
chapter 3 ([03-the-congestion-game.md](03-the-congestion-game.md)) uses them to
derive the model of the Stackelberg leader and Proposition 1, turning the
$`\mathrm{MEC}`$ of this page into the $`\mathrm{MCD} = F\,c'(F)`$ that the
model's tolls divide up.

## Where to check

- `reports/theory/figures.json`: the curves, the points and the quantities of
  Figures 1 to 5, keys `fig1` to `fig5`; the SVGs are in
  `reports/theory/figures/`.
- `src/airline_delays/theory/figures.py`: the code that draws the five figures
  and prints those quantities; `tests/test_theory.py` checks that each labelled
  point lies on the curves that define it.
- `reports/theory/model.json`: the block `extension_lcc` of section 7.
- `data/external/capacity.csv` and `data/external/slots.csv`: the hourly capacity
  of Congonhas and the dates of schedule coordination.
- `uv run airline-delays theory` (or `just theory`) rewrites all of this in about
  one second, offline; a second run on the unchanged tree changes nothing.
- Full references in [bibliography.md](bibliography.md).
