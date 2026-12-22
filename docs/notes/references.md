# Reference tables (`data/external/`): how they were built

This note describes how each table in `data/external/` was assembled, what is
verified first-hand (grade **A**), what depends on a search summary or on an
unverified convention (grade **B**), and what remains open. The design
decisions (which columns, which codes, which cut-off dates) come from
`DECISIONS.md` (ADR-0001, 0003, 0005, 0007) and from the task that gave rise to
this work. This note documents the evidence behind each row; it does not repeat
the decision itself.

Starting sources, all read in full before any table was written:
`DECISIONS.md`, `fontes-vra-anac.md` (the author's research note, outside
document), the text of IAC 1504 (`IAC1504.txt`, 30/Apr/2000), and the author's
research notes (outside document) for the list of airline codes. Grade
convention: **A** = primary source read directly in this session (law, text of
the IAC, PDF downloaded and converted, dataset downloaded); **B** = search
summary, page not opened, a source that converges but is not verified, or a
filling convention (unknown month, day set to the 1st). Every table has
`source`, `url`, `retrieved_at` and `confidence` on each row; `just reference`
(see `data/external/README.md`) validates the presence of
`source`/`url`/`confidence`.

## 1. Geography: `airports_br.csv`, `nodes.csv`, `distances_km.csv` (ADR-0001)

**How it was built.** `airports_br.csv` is the `airports.csv` of OurAirports
(`https://davidmegginson.github.io/ourairports-data/airports.csv`, downloaded
in this session, HTTP 200, 86,042 aerodromes worldwide) filtered to
`iso_country == BR` (8,035 rows) and with the columns renamed
(`icao, iata, name, municipality, region, lat, lon, type`). The ICAO code comes
from the `icao_code` field of OurAirports, with a fallback to `ident` when
`icao_code` is empty (this was not needed for any of the 31 airports of the
panel, all of which had `icao_code` filled in). Licence: OurAirports publishes
the data as public domain / equivalent to CC0 ("no rights reserved"). It is a
community mirror, not an official Brazilian source. It was the only one of the
three links tested in `fontes-vra-anac.md` that responded (the two "official"
ANAC links gave a 404 and a connection failure).

`nodes.csv` applies the node definition of ADR-0001 (MRSP = SBSP+SBGR+SBKP,
MRRJ = SBGL+SBRJ, MRBH = SBBH+SBCF, plus the 24 single capital airports)
to the coordinates of `airports_br.csv`. It has 31 rows (one per constituent
airport), grouped by `node` into 27 distinct nodes. For the 3 metropolitan
nodes, `lat`/`lon` is the **simple centroid** (arithmetic mean, not weighted by
passengers) of the airports that compose it. The task asked for the choice
between a simple and a passenger-weighted centroid to be made explicit: I used
the simple one because this table holds no data on passengers per airport to
weight by (that would exist in ANAC's "Dados Estatísticos do Transporte Aéreo"
(Air Transport Statistical Data), outside the scope of this task).
`distances_km.csv` is the *great-circle* distance (haversine, radius
6,371.0088 km) between all ordered pairs of the 27 nodes (27x26 = 702 rows;
pairs of a node with itself are omitted, they would be 0 by construction),
computed directly from the coordinates in `nodes.csv`.

**Verified (A).** The 8,035 rows of `airports_br.csv` come from a direct and
intact download; the 31 airports of the panel were checked one by one (none
missing). The distances were checked by sampling against common-sense values
(MRSP-MRRJ = 366.8 km; MRSP-SBBR = 841.4 km; SBBR-SBGO = 162.6 km;
MRSP-SBSV = 1,462.9 km, all plausible for those routes).

**Open.** (i) The passenger-weighted centroid was not computed (it would
require the Dados Estatísticos do Transporte Aéreo, not collected in this
task). If it is ever needed, the simple one can be replaced without changing
the format of the table. (ii) SBNT (Natal) appears in OurAirports as "Natal Air
Force Base", without an IATA code. It is the correct airport for the period of
the panel (Augusto Severo, replaced by São Gonçalo do Amarante/SBSG only in
2014, outside the 2000-2013 window), but it is worth checking whether the data
pipeline expects some other code for Natal. (iii) The coordinates were not
cross-checked row by row against a second source, only by sampling distances.
(iv) `monograph_airports.csv` transcribes the 38 airports of the Lista de
Siglas (List of Abbreviations) of the author's undergraduate monograph (2013);
31 of them are in `nodes.csv` and cover the 27 nodes of ADR-0001. The 7 that
are absent (Juiz de Fora, Joinville, Londrina, Porto Seguro, Ribeirão Preto,
São José dos Campos and Uberlândia) are not capitals, and that is why ADR-0001
does not have them. Three IATA codes printed in the monograph diverge from
OurAirports (`CPQ` against `VCP` at SBKP, `PWM` against `PMW` at SBPJ, and
`NAT` at SBNT, whose OurAirports record carries no IATA code at all, item (ii)
above): they are **annotated, not corrected**, because the table is a
transcription of a document, not an airport register. The script
`scripts/monograph_airports.py` prints the three counts, and
`docs/notes/monograph-2013.md` describes the document they came from.

## 2. Airlines: `groups.csv` (ADR-0003)

**How it was built.** The dates and groups of the 19 codes cited explicitly in
ADR-0003 (Varig group: VRG/VLO/VRN/NES/RSL; GLO; WEB; AZU; TIB; TTL; PTN;
TAM/BLC/SUL; TBA/ITB; VSP; ONE; PTB) follow the laboratory's rule, as recorded
in `fontes-vra-anac.md` and in the author's research notes (outside document),
which already test these group changes directly against the `airline` column of
the raw VRA. The transition TTL -> TRIP -> AZUL was resolved by transitivity,
because the same rule reassigns the group "TI2" (which already includes TTL
from 2007-11) to "AZ2" from 2012-05. In other words, TTL follows TIB into the
Azul group, even though the task statement does not say so explicitly for TTL.

The other 21 codes (`ABJ, ABZ, AMG, AVI, BRB, LEG, MEL, MSQ, NHG, NRA,
PAM, PEP, PLY, RIO, RLE, SBA, SLX, TIM, TSD, TVJ, VCR`) come from the author's
research notes (outside document): the intersection of two independently
derived lists, (i) a filter of airline codes written to test the flight
universe against the real `airline` column of a sample of 12 routes x 3 years
extracted from the VRA; (ii) the roughly 45 per-airline presence variables of
the final dataset of the article's authors. Of the roughly 45, I removed those
that are clearly not raw airline codes (`bdg, csrgta, duotagl,
maj, mglo, mtam, ogl, smareg, yazu, ygl, yglo, yone, yweb`, which are
derived/aggregated artefacts, such as the "young"/"mature" splits of Gol and
Azul) and kept those that also appear in the first list or are clearly
additional 3-letter codes (`AVI`, `LEG`, which the first list excludes because
they are not Brazilian airlines).

**Verified (A/B).** No row of `groups.csv` is pure grade A: even the most
concrete dates (Gol 2001-01, Azul 2008-12) come from events with grade B in
`fontes-vra-anac.md` (search summary, page not opened). The merger transitions
(2007-04, 2009-12, 2011-11, 2007-11, 2012-05) follow literally "the rule used
by the laboratory", as the task itself instructed for the case where the exact
month is not verified. All are grade B, with a note explaining that the nearest
legal date (ANAC authorisation, CADE approval) is in `events.csv` and does not
necessarily coincide with the month used in the group rule. The 21 "other"
codes are grade B: the code itself is well evidenced (it appears in direct
filters against the `airline` column of the real VRA, in two independent lists
of the author's research notes), but the identity of the airline behind each
code and the exact date of entry to/exit from the VRA were not verified in this
session. I deliberately did not invent airline names for codes I do not
recognise with confidence (e.g. `RLE`, `TVJ`, `SBA`, `MSQ`).

The author's undergraduate monograph (2013, section 5.2) states **the same six
groups**, with the same rules and the same dates that this table uses: Trip
with Total "a partir de novembro de 2007" (from November 2007), Pantanal inside
TAM "a partir de dezembro de 2009" (from December 2009), and Azul with Trip "a
partir de maio de 2012" (from May 2012). It is a converging and dated source,
written by the author himself, not the regulatory act that is missing. For that
reason **no grade changes**: 2007-11, 2009-12 and 2012-05 remain B, exactly as
they were. And the move of Varig into Gol in 2007-04, which `groups.csv`
records, **does not appear** in the monograph: there the Gol group is described
as "a agregação entre Gol e Varig" (the aggregation of Gol and Varig), with no
cut-off date. See `docs/notes/monograph-2013.md` section 2.

**Validation.** No code has two overlapping periods (checked programmatically
when the file is generated, not only by inspection). 50 rows for 40 distinct
codes.

**Open.** (i) The list of 21 "other" codes **is not** a complete scan of the
raw VRA 2000-2013: it is the union of two samples (12 routes/3 years and the
panel of 209 capital routes 2002-2013). Any code that appears in the VRA
outside those samples (non-capital routes, years 2000-2001 outside the panel of
209 routes) is not in this table and would fall into `other` only if the data
pipeline treats the absence of a match as default `other` (as the task's
`especificacao.md`/`especificação` already provides). I recommend reconciling
this list against the real output of `src/airline_delays/staging/build.py` and
`src/airline_delays/definitions/carriers.py` as soon as a complete scan exists.
(ii) The real identity of `ABJ, ABZ, AMG, AVI, BRB, LEG, MEL, MSQ,
NHG, NRA, PAM, PEP, PLY, RIO, RLE, SBA, SLX, TIM, TSD, TVJ, VCR` was not
researched (not even by WebSearch). They are probably small regional, air-taxi
or cargo companies, or codes of foreign airlines that operated some domestic
leg under an international line type; they remain classified `other` until
someone identifies and reclassifies them. One new lead: Tables 3 and 4 of the
2013 monograph name six carriers that `groups.csv` does not have by name
(Penta, Meta, Tavaj, Rico, Abaeté and Sete), candidates by code similarity for
`PEP`, `MSQ`, `TVJ`, `RLE`, `ABJ` and `SLX`, respectively. This is a grade B
hypothesis, not verified: no document read links a code to a company name, and
reclassifying any of them would change the scope of reading B of ADR-0017
(which depends on the airline having class FSC, LCC or regional), which is ADR
territory, not table editing. (iii) The date on which TIB (Trip), PTB
(Passaredo) and ONE (Oceanair) started operating was not verified. I used
2000-01 (the start of the VRA panel) as a placeholder, not as the real date of
foundation/start.

## 3. IAC 1504 codes: `cause_codes.csv`, `di_codes.csv`, `line_types.csv` (ADR-0005)

**How it was built.** Direct transcription of the text of IAC 1504 (Anexo 2
(Annex 2), "Códigos de Justificativas" (Justification Codes), and items 4.2-f
and 4.2-m of the body of the regulation). 49 cause codes (28 for delay, 11 for
cancellation, 5 for change of flight/stop, 5 for change of schedule), 12 DI
codes (0-9, A, B) and 8 line types (I, N, R, E, L, H, C, G). `category` follows
literally the second taxonomy of ADR-0005 (weather/airport_restricted/rotation/
technical/operational/authorised, with the codes not cited in the ADR falling
into `other`, 14 of the 49). `article_set` uses exactly the three sets given in
the task (`prwheather` with 16 codes, `princident` with 5, `pr_connc` with 1,
`RA`); the remaining 27 codes are `none`. The two sets are independent by
design. For example, `RI`/`RM` are `category=rotation` and at the same time
`article_set=prwheather`, because ADR-0005 already recorded that the
`prwheather` variable of the original article "mixes weather with
closed/restricted airport" (and, by extension in this task, with the codes for
connection due to closure/weather).

**Verified (A).** The three tables are grade A in full: the text of IAC 1504
was read line by line (`IAC1504.txt`, supplied for this task), and the count of
codes by section/category/article_set was checked programmatically against the
manual reading (49/12/8 matches; 28+11+5+5=49; 16+5+1+27=49;
10+6+3+5+6+5+14=49).

**Open.** ANAC's official page states that IAC 1504 was revoked in April 2020
and that the "Justificativa" (justification) field ceased to be required from
then on. `fontes-vra-anac.md` tried to find the revoking act and the
replacement table of codes and found neither (it tested Instrução Normativa
154/2020 (Normative Instruction), which is not the right instrument). This does
not affect the 2000-2013 panel (the IAC was in force for the whole period), but
it matters if the project ever extends the time window beyond 2020.

## 4. Calendar: `holidays.csv`, `observances.csv`

**How it was built.** `holidays.csv` applies literally the text of three laws
read in full in `fontes-vra-anac.md` (Lei 662/1949, Lei 10.607/2002, Lei
9.093/1995 (Lei = Law), all at `planalto.gov.br`): 5 fixed holidays per year
(1/1, 1/5, 7/9, 15/11, 25/12, day/month) for 2000-2002, and 7 from 2003 (adding
Tiradentes 21/4 and Finados (All Souls' Day) 2/11). Lei 10.607/2002 is dated
19/12/2002, too late in the year to apply to 21/4 and 2/11 of 2002 itself,
which is why 2002 has 5, not 7. `observances.csv` covers Carnival (Monday and
Tuesday), Good Friday and Corpus Christi 2000-2013, computed from Easter Sunday
(anonymous Gregorian algorithm / Meeus-Jones-Butcher, implemented in Python,
not looked up year by year in some ready-made table).

**Verified (A) vs. not (B).** `holidays.csv` is 100% grade A: the three laws
were read in full in this session (not this one, but the session that generated
`fontes-vra-anac.md`, with a literal quotation of Art. 1º reproduced there).
`observances.csv` is grade B: the date arithmetic itself is deterministic and
can be checked by anyone (2000-03-07, 2001-02-27, 2002-02-12 match common
knowledge about those Carnival dates), but the legal characterisation that
accompanies each row ("Carnival is not a national holiday under federal law, it
is an optional day off decreed by the Executive") is marked as not verified
with a primary source in this session. It is general knowledge, and
`fontes-vra-anac.md` itself already asked for it to be marked as such if it
were used in the pipeline.

**Open.** No critical item. A possible refinement would be to verify whether
any specific state/municipality of the panel (the 27 node cities) had a
municipal or state holiday relevant to air traffic. That is outside the scope
of this task, which asked only for national holidays.

## 5. Events: `events.csv`

**How it was built.** Transcription of the "Datas de eventos" (Event dates)
table of `fontes-vra-anac.md`, plus the regime treatments cited in
`avaliacao-vra-como-fonte.md` (window of the 2006-2007 air traffic crisis
("apagão aéreo") 2006-10 to 2007-12, financial crisis 2008-2009, TAM-Varig
codeshare 2003-2005) that did not have an exact day-by-day date in either of
the two sources. For these, I used the 1st day of the month/year as a precision
marker, made explicit in the note of each row. Where `fontes-vra-anac.md`
already recorded divergent dates for the same fact (the bankruptcy of Vasp:
2005, 2008 or 2013 depending on the source; the purchase of Pantanal by TAM: 19
or 21/12/2009), I kept each version as its own row with a note, exactly as the
task asked, instead of choosing one.

**Verified (A).** Only 4 of the 29 rows: the bankruptcy of Transbrasil decreed
in 2002 (year, Exame), the suspension of Vasp in 2005 (year, Exame), the
accident of flight TAM 3054 (Wikipedia), and the announcement of the purchase
of Varig by Gol on 28/03/2007 (Agência Brasil/EBC), all with the literal
excerpt already checked in `fontes-vra-anac.md`. The other 25 are grade B
(search summary, page not opened, or blocked access such as Conjur's 403 on the
CADE approval in 2008).

**Open.** The three divergent versions of the Vasp bankruptcy remain
unresolved: `fontes-vra-anac.md` already recommended checking the original
court case before fixing a single date, and that was not done in this task. The
window of the air traffic crisis and of the 2008-2009 crisis uses calendar
boundaries (start/end of month) as a placeholder. If the exact definition of
the laboratory's dummy is located in some unread `.do`, the two corresponding
rows must be corrected.

## 6. Capacity and slots: `capacity.csv`, `slots.csv` (ADR-0007)

**How it was built.** These two tables are the weakest of the set, and the task
already foresaw that possibility ("if nothing verifiable is found, write the
file with the header only and explain"). I ran a new round of
WebSearch/WebFetch beyond what `fontes-vra-anac.md` had already tried, and
found something in both cases, which is why the tables were not left with only
a header.

For `capacity.csv`: a search for "Congonhas restrição operacional 2007 acidente
TAM redução movimentos por hora" (Congonhas operational restriction 2007 TAM
accident reduction movements per hour) converged (Exame, CNN Brasil, Agência
Brasil, in anniversary reports on the accident) on the figure of 33
movements/hour for commercial aviation at Congonhas after the accident of
flight TAM 3054 (17/07/2007). Before the accident there was no formally defined
limit (empirical throughput cited of up to 38/hour). I did not open any
regulatory act directly; it is a converging search summary, grade B. I found
nothing equivalent (movements/hour, not passengers/year) for any other airport
of the panel. The BNDES/McKinsey study (2010) that ADR-0007 cites gives
passengers/year per airport in 2009 (VCP 3.5 million, CGH 12.0, SDU 8.5, GRU
20.5, GIG 18.0), a unit different from the one the table asks for, so I
deliberately did not include it in the numeric columns of `capacity.csv` (that
would be "adjusting the definition to fill the table", which the `CLAUDE.md` of
this repository explicitly forbids).

For `slots.csv`: the best lead came from opening and extracting text (via
`pdftotext -layout`, the same technique `fontes-vra-anac.md` used for the BNDES
PDF) from ANAC's own annual "Relatórios de Atividades" (Activity Reports),
primary documents that no earlier research in this project had consulted. The
2009 report (section 3.2 "Coordenação de slots" (Slot coordination)) describes
a working group (later the "Comitê de Facilitação" (Facilitation Committee),
with ANAC, INFRAERO and CGNA) created to coordinate schedules at Congonhas,
Santos Dumont and Guarulhos, but which "focou suas atividades no Aeroporto de
Guarulhos" (focused its activities on Guarulhos Airport) in 2009; the same
section 3.4 ("Liberação do Santos Dumont" (Opening up of Santos Dumont))
describes the revocation of Portaria DAC 187/DGAC (an ordinance, of 08/03/2005,
which restricted SBRJ to specific connections) and the publication of new
procedures for distributing schedules in March 2009. The 2010 report (section
2.5) confirms that, by 2010, Guarulhos already operated fully coordinated slot
allocation via IATA International Conferences (the 126th, for the IATA Winter
2010 season, allocated 112,685 slots in 147 days; the 127th, for Summer 2011,
allocated 166,915 in 217 days). The 2012 report confirms that, on 18/04/2012,
ANAC was already redistributing 119 of the 227 slots at Congonhas. In other
words, Congonhas was already under active coordination on that date, but the
exact act/date on which this began did not appear in any of the four reports
read (2009, 2010, 2012, 2013). The 2013 report shows that, in February 2013,
ANAC was still discussing in a public hearing the resolution that would unify
the concept of "aeroporto coordenado" (coordinated airport) and "aeroporto de
interesse" (airport of interest), which the context search already indicated
had become Resoluções 336/2014 and 338/2014 (Resolutions). In other words, the
single regulatory framework is only consolidated after the end of the panel
(2013).

**Verified (A) vs. not (B).** The two rows of `slots.csv` (Guarulhos, Santos
Dumont) are grade A: text read directly from ANAC's official PDF via
`pdftotext`. The row of `capacity.csv` (Congonhas, 33 mov/h) is grade B: a
converging search summary, no act opened directly.

**Open.** (i) Congonhas: no specific date/act for when it became "coordinated"
in the full sense, despite directly checking ANAC's activity reports for 2009,
2010, 2012 and 2013 and running targeted searches. All that is known is that it
was already under active slot management in April 2012 and that it was one of
the three airports of the original 2009 mandate. (ii) Recife: it did not appear
in any of the four annual reports checked; it is one of the 4 airports
currently coordinated by ANAC (together with Congonhas, Guarulhos and Santos
Dumont), but it may have entered that list after 2013, outside the window of
the panel. (iii) Brasília: ANAC's current slots page (read via WebFetch)
classifies Brasília as "facilitado" (facilitated: coordination by the airport
operator), not "coordenado pela ANAC" (coordinated by ANAC). I found no
historical source that says whether this was already so in 2000-2013 or whether
it changed. (iv) No act with a specific portaria/resolution number was found
for the start of coordination at Guarulhos, only the generic mention of a
"programa de coordenação de horários" (schedule coordination programme) under
CONAC guidelines. (v) I did not try the activity reports for 2011 or for years
before 2009. A 2007 or 2008 report, if one exists in the same format, could
have information about Congonhas right after the TAM 3054 accident.

## Open items, consolidated

For whoever reviews or extends this work, in order of impact:

1. `groups.csv`: the 21 "other" codes come from two samples of the laboratory,
   not from a complete scan of the VRA 2000-2013; reconcile against the real
   output of the data pipeline as soon as it exists.
2. `groups.csv`: real identity of the 21 "other" codes not researched.
3. `capacity.csv`/`slots.csv`: Congonhas without a coordination start date;
   Recife absent; Brasília with uncertain historical status; no specific
   portaria/resolution number found for Guarulhos.
4. `events.csv`: three divergent dates for the bankruptcy of Vasp, not
   resolved (original court case not consulted).
5. IAC 1504: revoking act (April/2020) and replacement table of codes not
   located (does not affect 2000-2013, but limits future extension).
6. `nodes.csv`: the centroid of the metropolitan nodes is simple, not weighted
   by passengers, for lack of data on passengers per airport in this task.

## Correction by the orchestrator (2026-09-05)

In `groups.csv`, the class of an absorbed airline now follows the group that absorbed it: Pantanal inside TAM (since 2009-12) is FSC; Trip and Total inside Azul (since 2012-05) are LCC. It is the laboratory's rule that reproduces the FSC proportions of the panel with a median difference of zero (`reconstrucao-vra.md`), and it is what ADR-0003 records. The list of 21 "other" codes must be reconciled with the complete scan of the VRA in the features phase.
