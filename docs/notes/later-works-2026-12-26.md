# Later works: which levels their models carry

Research note. The article tests concentration at the airport and concentration
on the route in one equation, and reads each by its own idea: internalisation
at the airport, competition in quality on the route. This note records what
later work on market structure and delay does with the two levels, whether or
not it cites the article. Behind chapter 8, section 3.

The counts are those of `scripts/count_later_works.py`, which reads the table
below and writes `reports/later_works.json`. The works are outside documents:
they are cited here and not redistributed.

## 1. The rule, fixed before the reading

A work is in when it is a journal article from 2017 to 2026, estimates a model,
has delay, on-time performance, cancellation, schedule padding or excess travel
time as its outcome, and has market structure among its regressors of interest.
The candidates came from OpenAlex on 2026-12-26: the works that cite any of
eleven earlier works on the subject, the article among them, and a keyword
search. Of 1,567 candidates, 38 were read against the four conditions. Two works
signed by an author of the article are left out of the counts: Miranda and
Oliveira (2018), and Eufrásio, Eller and Oliveira (2021). Guo, Jiang and Wan
(2018) are out because their outcome is the fare.

Two things are recorded for each work.

- **Levels.** `airport`, `route` or `both`, by where the market-structure
  variables of the main equation are measured; `neither` when they are measured
  over the whole carrier; `not read` when the text read does not say.
- **Reading.** `by level` when the airport variable is read as internalisation
  and the route variable as competition in quality, as in the article; `same
  level` when both ideas are argued for one level; `one idea` when only one of
  them is argued; `other`; `not read`.

The column "At the airport" says what the airport variable is: a share or a
concentration, or only the carrier's hub.

## 2. The works

| Work | Journal | Quartile | Levels | At the airport | Reading | Text read | Where |
|---|---|---|---|---|---|---|---|
| Aydemir, Seymour, Buyukdagli and Guloglu (2017), `10.1016/j.jairtraman.2017.09.008` | Journal of Air Transport Management | Q1 | airport | share | one idea | abstract and publisher preview | abstract |
| Prince and Simon (2017), `10.1111/joie.12136` | Journal of Industrial Economics | Q1 | neither | none | same level | published | Table III, p. 349 |
| Aggarwal and Schenone (2019), `10.1093/rcfs/cfz002` | The Review of Corporate Finance Studies | Q1 | route | none | one idea | working paper | Table 9, p. 42 |
| Das (2019), `10.1007/s11151-019-09717-2` | Review of Industrial Organization | Q2 | route | none | same level | working paper | Tables 8 to 10 |
| Fan (2019), `10.1016/j.tra.2019.01.006` | Transportation Research Part A | Q1 | both | share | not read | abstract | abstract |
| Rupp and Tan (2019), `10.1111/coep.12419` | Contemporary Economic Policy | Q1 | both | hub | other | working paper | Tables 4 to 6, p. 14 to 17 |
| van Montfort and van den Berg (2019), `10.3828/jtep.2019.53.2.150` | Journal of Transport Economics and Policy | Q3 | both | share | same level | working paper | Table 3, p. 11 |
| Roucolle, Seregina and Urdanoz (2020), `10.1016/j.tranpol.2020.04.013` | Transport Policy | Q1 | both | share | by level | published | Table 2, p. 144 |
| Brueckner, Czerny and Gaggero (2021), `10.1016/j.tre.2021.102333` | Transportation Research Part E | Q1 | both | hub | one idea | published | Table 6, p. 19 |
| Bubalo and Gaggero (2021), `10.1016/j.rtbm.2021.100631` | Research in Transportation Business & Management | Q1 | both | share | same level | published | Table 3, p. 9 |
| Chen and Lin (2021), `10.1016/j.jairtraman.2021.102064` | Journal of Air Transport Management | Q1 | both | share | by level | published | Table 3, p. 6 |
| Gil and Kim (2021), `10.1016/j.ijindorg.2021.102742` | International Journal of Industrial Organization | Q1 | both | hub | one idea | published | Table 5, p. 12 |
| Yimga (2021), `10.1515/rne-2021-0016` | Review of Network Economics | Q4 | not read | not read | not read | abstract | abstract |
| Zhou, Albuquerque and Grewal (2021), `10.1177/0022243720973943` | Journal of Marketing Research | Q1 | both | hub | one idea | accepted manuscript | Table 4, p. 42 |
| Ren (2022), `10.1016/j.jairtraman.2022.102352` | Journal of Air Transport Management | Q1 | route | none | one idea | published | Table 2, p. 4 |
| Calzada and Fageda (2023), `10.1016/j.tre.2022.103000` | Transportation Research Part E | Q1 | both | share | same level | published | Table 4, p. 11 |
| Ma and Wang (2023), `10.1002/mde.3857` | Managerial and Decision Economics | Q2 | neither | none | one idea | published | Table 6, p. 12 |
| Prince and Simon (2024), `10.1016/j.jairtraman.2024.102618` | Journal of Air Transport Management | Q1 | route | none | one idea | published | Table 4, p. 8 |
| Seymour and Aydemir (2024), `10.3828/jtep.2024.58.2.150` | Journal of Transport Economics and Policy | Q3 | not read | not read | not read | abstract | abstract |
| Fang, Wang and Yang (2025), `10.1162/rest_a_01294` | The Review of Economics and Statistics | Q1 | route | none | one idea | working paper | Table 2, p. 43 |
| Zhou, Bian and Wu (2026), `10.1016/j.tra.2026.105329` | Transportation Research Part A | Q1 | airport | share | one idea | published | Table 2, p. 9 |

The quartile is the best one of the journal in SCImago. A work read as a
working paper is dated by its journal version.

## 3. What each work finds

In our words, from the text named in section 2, and at the place named there
unless the work reports it elsewhere. "Cites the article" is what the
reference list of the journal version says, at Crossref on 2026-12-26 and at
OpenAlex. Neither has a list for Seymour and Aydemir (2024).

| Work | Cites the article | What it finds |
|---|---|---|
| Aydemir, Seymour, Buyukdagli and Guloglu (2017) | yes | Less delay, in the network of Turkish Airlines, where the airline has a larger share of the airport. On concentration, the result fits internalisation on domestic routes and not on international ones. |
| Prince and Simon (2017) | no | No clear change in travel time in the first two years after a merger. Three to five years after it, travel time is mostly shorter. |
| Aggarwal and Schenone (2019) | no | Airlines that tie executive bonuses to punctuality are less late, and so are their rivals on the same route. The entry of Southwest on a route goes with shorter delays. |
| Das (2019) | no | The working paper finds no detectable change in delay after American and US Airways merged. The abstract of the published article reports longer delays. Both report fewer cancellations. |
| Fan (2019) | yes | Scheduled flight times have grown longer. They are shorter where the airline's share of the airports, or of the route, has grown. |
| Rupp and Tan (2019) | no | When an airline drops a hub after a merger, flights at that airport are mostly late less often, and fewer are cancelled. Competition on the route enters as a control. |
| van Montfort and van den Berg (2019) | no | Less delay with a larger share of the route, against what the authors expected. More delay with concentration at the airport of origin, a result that they do not hold as firm. |
| Roucolle, Seregina and Urdanoz (2020) | yes | Longer excess travel time where the airline has a larger share of the airports, read as no internalisation. Between two cities, it is shortest at a middle level of concentration. |
| Brueckner, Czerny and Gaggero (2021) | no | One more competitor on the route goes with more time added to the schedule. So does a hub of the airline at the destination. |
| Bubalo and Gaggero (2021) | no | For hub-and-spoke carriers in Europe, more delay with a larger share of the route and less with a larger share of the airport of origin: the two signs of the article. |
| Chen and Lin (2021) | yes | More delay, in East Asia, where the airport is more concentrated. On the route, the sign of the article appears outside China and on international routes, and not in the full sample. |
| Gil and Kim (2021) | yes | When a merger threatens a route with a new rival, the airlines already there cancel less and leave with less delay. When the rival enters, they also arrive with less delay. |
| Yimga (2021) | yes | More padding of the schedule in more concentrated markets, and less in more competitive ones. The abstract does not say where concentration is measured. |
| Zhou, Albuquerque and Grewal (2021) | no | A large rival on the route has no common sign: less delay for American and Southwest, more for Delta and United. |
| Ren (2022) | yes | When Southwest enters a route, the airlines already there are late less often if their finances are sound, and more often if they are in distress. |
| Calzada and Fageda (2023) | yes | Less delay for network airlines that dominate the airport of destination, and more for low-cost airlines that do. No detectable link with concentration on the route. |
| Ma and Wang (2023) | no | An airline with a larger share of the whole market has more delay of its own making, in some of the models and not in others. |
| Prince and Simon (2024) | no | An airline alone on a route schedules shorter flights. Where a low-cost carrier is present, it schedules longer ones. |
| Seymour and Aydemir (2024) | not known | In the models based on concentration, mergers raise delay, and most of it falls on flights of airlines outside the merger. |
| Fang, Wang and Yang (2025) | no | When high-speed rail opens on a route from Beijing, the flights on that route have less delay, and delay varies less. |
| Zhou, Bian and Wu (2026) | no | Shorter ground delay, in China, for an airline with a larger share of the airport. In the airports around Beijing and Tianjin the sign is the opposite. |

## 4. What the tables give

Of the 21 works, the model of 19 could be read. Ten carry a variable at each
level, five the route alone, two the airport alone, and two neither. Counting
only a share or a concentration at the airport, and not a hub, six of the 19
carry both. Of the 18 works whose reading is recorded, two keep one idea for
each level, as the article does: Roucolle, Seregina and Urdanoz (2020), and
Chen and Lin (2021). In journals of the first quartile, nine of 16 carry both
levels, and two of 15 keep one idea for each.

The joint design is in use. It is one way of working among others.

Both works that keep one idea for each level find more delay, or longer
travel, with a larger share or concentration at the airport, and read it
against internalisation (Roucolle, Seregina and Urdanoz, pages 144 and 147; Chen
and Lin, pages 6 and 8). Bubalo and Gaggero (2021) find the two signs of the
article for hub-and-spoke carriers: more delay with the carrier's share of the
route, less with its share of the airport of origin (Table 3, column 2, page 9).

Counted by level, the route is in 15 of the 19 models and the airport in 12,
in ten of them beside the route. Eight of the 21 works cite the article: five
of the ten that carry both levels, one of the five on the route alone, one of
the two on the airport alone, and one whose model was not read.

The five works on the route alone share a design. Each compares the same
route, or the same airline on the same route, across time, so what does not
change at an airport is already absorbed. Three of them start from an event
that is seen route by route: a merger (Das, 2019), the entry of Southwest
(Ren, 2022) and the opening of high-speed rail (Fang, Wang and Yang, 2025).
Four argue competition in quality and nothing else. The fifth, Das (2019),
also argues that a larger airline can internalise its congestion.

## 5. Limits

- Five works were read as working papers, and the published version may differ.
  Three were read by the abstract alone, and one by the abstract and the
  publisher's preview.
- The two works whose model was not read cannot move the count of both levels
  out of the range from ten to twelve of 21.
- For Calzada and Fageda (2023) and Bubalo and Gaggero (2021) the airport share
  is argued both as internalisation and as market power. Read as `by level`,
  they would make it four of 18.
- The works before the article are those it reviews, and the later ones come from
  a search. The number of works on each level before and after is therefore not
  a trend.
- The candidates come from the citing lists of eleven works and from a search,
  and a work that neither reaches is missing.
