# The 2013 monograph: what it documents and what it does not allow one to claim

Research note. It records what the author's undergraduate monograph, of 2013,
says about the data, the airline groups and the variables of the model, and
what in it is comparable, and what is not, with the reconstruction panel of
this repository. Every number here either comes from a versioned script
(`scripts/monograph_airports.py`), or from a versioned table
(`data/external/monograph_airports.csv`), or is marked as read from the
outside document, which is not redistributed.

The document itself stays outside the repository and is cited, never copied:
only the transcription of its "Lista de Siglas" (list of abbreviations) and
short passages enter here.

## 1. The document

*Efeitos da entrada de uma empresa aérea de baixo custo na internalização
das externalidades do congestionamento*, a monograph submitted for the degree
of Bachelor of Economics, USP, 2013: the undergraduate monograph of the
author, first author of the 2016 article that this repository replicates
(`CITATION.cff`, `preferred-citation`).

Nine sections, in the order of the table of contents: 1 Introduction; 2
Economic principles of airport delays; 3 Literature review; 4 Economic model
for a Stackelberg leader; 5 Analysis of the database; 6 Econometric modelling;
7 Estimation results; 8 Final remarks; 9 Bibliography.

The monograph is a document outside this repository: this repository cites it,
under the placeholder `[DOI-MONOGRAFIA]`, and does not redistribute it.

Zenodo deposit pending: `[DOI-MONOGRAFIA]`. Until it exists, the monograph is
**cited, not redistributed**: the only things this repository publishes from it
are the table derived from the Lista de Siglas and the passages quoted here and
in `docs/study/`.

## 2. The data

Section 5.1 describes four sources, and it is the most explicit description of
the VRA -> HOTRAN + BAV chain among the documents consulted for this
repository.

**(i) ANAC's delay and cancellation percentages.** Released and consolidated by
pair of origin and destination airports, under ANAC Resolution No. 218 and
following the templates of ANAC Portaria (ordinance) No. 464/SER. They are
computed over the **Voo Regular Ativo (VRA)** (active scheduled flight), which
the monograph describes as composed of information from the **HOTRAN**,
regulated by IAC 1223 and by DGAC Portaria No. 33/2000, and from the **Boletins
de Alteração de Voo (BAV)** (flight alteration bulletins), filed by the
airlines in compliance with IAC 1504. The cancellation percentage divides
cancelled legs by **scheduled** legs; the delay percentage divides delayed legs
by **realised** legs, already net of the cancelled ones. **Two cut-offs** are
published: 30 minutes or more, and 60 minutes or more (monograph, section 5.1,
outside document).

**(ii) HOTRAN.** A document approved and issued by the DAC, which formalises
the route concessions with times, flight numbers, frequencies, aircraft types
and seats offered. It gives the **planned supply**, not the boardings: the
monograph records explicitly that connections are not observable in the
HOTRAN.

**(iii) Infraero's operational movement.** Obtained from the RPE forms
("Relatório de Passageiros Embarcados", report of boarded passengers) filled in
by the airlines themselves. The monograph states the reliability caveat: **ANAC
Resolution No. 8, of 2007-03-13**, revoked the obligation to send the RPE to
the airports, which **Portaria 602-GC5, of 2000-09-22**, of the DAC,
established in its article 7. And, from 2013 on, airports under concession to
the private sector were no longer obliged to make their data available: it was
for this reason, and no other, that **the whole of 2013 was discarded** and the
series ended up as 2000-01 to 2012-12.

**(iv) Aeronautical meteorology from the DECEA.** Monthly averages by
aerodrome, attributed to the ICEA in Table 1: temperature, wind, precipitation,
visibility and ceiling, at the origin and at the destination.

**The three airport counts, declared and not reconciled.** The Lista de Siglas
has 38 airports; Tables 3 and 4 (2000 and 2012) have 37, SBPS, Porto Seguro,
being the one missing; and the text of section 5.2 says that "selecionaram-se
36 aeroportos" (36 airports were selected) for which there were meteorological
and operational movement data. The three coexist in the same document and this
note does not choose one: `uv run python scripts/monograph_airports.py` prints
all three from `data/external/monograph_airports.csv`, and also shows that 31
of the 38 are in the ADR-0001 map (`data/external/nodes.csv`), covering the 27
nodes.

**The six airline groups.** Section 5.2 forms six groups from the mergers:
**VR2** (Varig, Nordeste and Rio Sul); **TB2** (Transbrasil and Interstar
Brasil); **TI2** (Trip, with Total **from November 2007**, dominating the
regional routes); **TA2** (the TAM group, with Helisul and Brasil Central, and
Pantanal **from December 2009**); **GL2** (Gol and Varig); and **AZ2** (Azul
and Trip, **from May 2012**). These are the same rules and the same cut-off
dates that `data/external/groups.csv` already used: see
`docs/notes/references.md` section 2 for what this changes and what it does not
change in the confidence grade of each row.

**The variables of Table 1 and their expected signs.** Table 1 divides the
variables into three sets (operational, climatic controls, and competition and
barriers to entry) and has a column of expected signs: `prdeltot` is the
dependent variable; `prconex` (+), `amovtot` (+), `fltime` (-), `asize` (+);
`precip` (+), `wind` (- or +), `ceiling` (+); `hhi` (- or +), `cr2` (- or +);
`dummy_gol` (-) and `dummy_azul` (-). The two ambiguous signs are argued in the
text: wind can put a flight ahead of time or delay it, and the literature has
no consensus on internalisation (monograph, section 5.3, outside document).

**The regression base.** It holds 46
variables, described by family and not copied here one by one: planned,
cancelled and realised frequencies, and those delayed by 30 and by 60 minutes
(ANAC, at the route and airport levels, 2000-2012); HHI and CR1/CR2 on the
route, at the origin and at the destination (own calculations); temperature,
wind, precipitation, visibility and ceiling at the origin and at the
destination (ICEA, monthly averages); weekday, weekend and peak frequencies,
and average aircraft size (HOTRAN, 1990-2012); and domestic and international
passengers, local, boarded and connecting, at the origin and at the destination
(Infraero, 1990-2012).

**The final panel.** After the adjustments, "obteve-se um painel de dados
desbalanceado contendo uma amostra com 87.237 observações" (an unbalanced data
panel was obtained, containing a sample of 87,237 observations) (monograph,
section 5.2, outside document), at the airline x route x month grain.

## 3. The weighted geometric mean

This section exists because the repository has a column called `gmchhi` and the
monograph has a similar construction under another name, and the two **are not
the same thing**. Three layers, kept apart on purpose.

**Documented.** The monograph's only surviving do-file (outside document)
defines
`aplantot = ofplantot + dfplantot`, `sofplantot = ofplantot/aplantot` and
`sdfplantot = dfplantot/aplantot` and, on top of that, the **weighted geometric
mean** of the two endpoints of the route:

```
ahhi = ohhi^sofplantot * dhhi^sdfplantot
```

And the same form for `acrat1`, `acrat2` and the five climatic averages
(`temp`, `wind`, `precip`, `visib`, `ceiling`). Table 1 confirms it in prose:
`cr2`, `amovtot`, `prconex`, `precip` and `wind` are described as "média
geométrica … ponderada pela frequência total de voos planejados da empresa
aérea *j* no par origem e destino *h* no mês *t*" (geometric mean … weighted by
the total frequency of planned flights of airline *j* on the origin and
destination pair *h* in month *t*). On the other side,
`src/airline_delays/definitions/concentration.py` defines `gmchhi` as the
**unweighted** geometric mean, `sqrt(origem * destino)`, and `maxcthhi` as the
**maximum** of the two endpoints: this is what
`src/airline_delays/schema/columns.py` documents and what the tests enforce.

**Inference.** It is reasonable to read `gmchhi` as a descendant of `ahhi` with
the weights removed: the same operation on the same two endpoints, without the
exponents `sofplantot`/`sdfplantot`. It is inference, not citation: no document
read says so.

**Not comparable.** `ahhi` is computed over **planned flights**; `gmchhi`,
`maxcthhi` and `rthhi` are, in the 2016 article and in this repository, HHIs
over **revenue passengers**, and for that reason they are null throughout the
reconstruction panel until ANAC's statistical data are collected
(`docs/notes/features.md` section 5, `docs/data-availability.md` source 3).
Comparing the two numbers would be comparing different units.

**The near-identity that can be documented.** What *is* the same construction
is the monograph's route `hhi` (the sum of the squares of each airline's shares
of the planned flights of the origin-destination pair in the month) and the
column `rthhi_flights` of the reconstruction panel, which
`src/airline_delays/panel/build.py` defines as equal to `hhi_flights`, that is,
Σ (share)² over the **scheduled** legs (`src/airline_delays/schema/columns.py`).
The same operation, the same unit, different names because the article reserved
`rthhi` for the passenger version.

## 4. Text against code

Four points on which the text of the monograph and the surviving do-file say
different things. They are written as **questions for the author to confirm
against the document and the original folder**, not as verdicts: the material
read is not enough to close any of them.

1. **Weights.** Section 6.2 develops, in equations (17) to (21) and following
   Wooldridge (2010), an M-estimator **weighted by the inverse of the sampling
   probability** for a stratified sample. The do-file, however, runs
   `[aweight=fplan]`, an **analytic** weight by the frequency of planned
   flights. These are distinct things in Stata and answer distinct problems.
   The question: does the text describe the estimator that in fact generated
   Table 5, or does it describe the theoretical framework, with the
   implementation using the analytic weight as an approximation?

2. **Dependent variable.** Table 1 and equation (22) use `prdeltot`, described
   as "média geométrica ponderada dos atrasos totais" (weighted geometric mean
   of total delays). The do-file defines `prdel30 = fdel30/fplan`, delays of 30
   minutes over **planned** legs, whereas section 5.1 itself records that ANAC
   computes the delay percentage over **realised** legs. The question: is
   `prdeltot` built somewhere that was not read, and which of the two
   denominators holds for the published table?

3. **Regressors.** The active command of the do-file is

   ```
   reg prdel30 prdeltt_jt amovtot000 temp wind precip visib ceiling fltime asize acrat2 rhhi ahhi k_* j_* t_* [aweight= fplan]
   ```

   The fixed effects come from three expansions of dummies and from a declared
   panel:

   ```
   tab lab_k, gen(k_)   // route
   tab lab_j, gen(j_)   // airline
   tab lab_t, gen(t_)   // month
   tsset ind_kj ind_t
   ```

   The concentration regressors there are `rhhi` and `ahhi`, plus `acrat2` and
   the five climatic variables, **not** the pair `hhi` + `cr2` that Table 5
   publishes. The most economical reading is that this do-file is a
   **preliminary variant**, not the script of Table 5. The question: is there
   another do-file, and is this one earlier or later than it?

4. **Labels of Tables 5 and 6.** The row labels of the two tables were
   **recovered from the equation objects of the document itself**: "Constante"
   (constant); "Passageiros em conexão" (connecting passengers); "Movimento
   aeronaves" (aircraft movements); "Tempo de voo médio" (average flight time);
   "Tamanho médio da aeronave" (average aircraft size); "Velocidade do vento"
   (wind speed); "Precipitação" (precipitation); "Teto da nuvem" (cloud
   ceiling), only in specification 4; "Índice HHI" (HHI index); "Índice CR2"
   (CR2 index); "Dummy Gol"; "Dummy Azul"; "Efeitos fixos" (fixed effects); R².
   The label -> variable mapping is therefore **read**, not inferred, and it is
   the only point of this section that does not depend on any hypothesis.

None of this is a demonstrated error; it is what the material read allows and
does not allow one to claim, for the author to confirm against the document and
the original folder.

## 5. The bridge to the 2016 article

The conceptual continuity between the Stackelberg model of the monograph's
section 4 and the specification of the 2016 article is treated in the study:
the model, derived step by step, in `docs/study/03-the-congestion-game.md`; the
bridge from the model to the article's hypotheses in
`docs/study/04-from-the-model-to-the-hypotheses.md`. The table of
correspondence between the variables of the two pieces lives there, not here:
this note takes care of the documentary evidence, the study takes care of the
economic argument.

## 6. Not attempted

The monograph's Table 5, five weighted fixed-effects specifications, **was not
re-estimated**. Three reasons: (i) the monograph's regression base is an
external file that is not part of this repository; (ii) the dependent variable
`prdeltot` is not built anywhere in the material read, and the surviving
do-file is a preliminary variant (section 4 above), not the script of the
published table; (iii) the reference econometrics of this repository is that of
the 2016 article (Tables 2-7), and the monograph's estimator answers another
question in another unit: airline x route x month, N = 87,237, 2000-2012, a
30-minute cut-off.

What the reconstruction panel offers instead is in section 3: `rthhi_flights`
uses the same construction as the monograph's route `hhi` over planned flights,
and `fsc_prdelarr30m` carries the same 30-minute cut-off. If the script of
Table 5 is ever located, re-estimating it is a decision of its own, an ADR, not
an edit of this note.

## 7. How to check

```bash
uv run python scripts/monograph_airports.py
uv run airline-delays reference
```

The first command prints exactly three lines:

```
monograph (2013): 38 airports in the Lista de Siglas; 37 in Tables 3-4 (absent: SBPS); the text of section 5.2 says 36
ADR-0001 map (data/external/nodes.csv): 31 of 38 present -> 27 nodes (all 27 nodes covered)
absent from the map (7): SBJF SBJV SBLO SBPS SBRP SBSJ SBUL
```

The second validates that every row of `data/external/monograph_airports.csv`,
all 38, carries `source`, `url` and `confidence`, like every reference table of
this repository. All 38 are grade **A**: a direct transcription of the
document, with `url` blank because the source is a paper/file document, not a
web page.
