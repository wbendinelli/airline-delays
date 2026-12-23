# The evidence exhibits

Written by `airline-delays exhibits`; never edited by hand. All five go beyond the article (Bendinelli, Bettini & Oliveira, 2016, *Transportation Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001): they are this repository's **[Extension]**.

## 1. Late arrivals by year

![Late arrivals peaked at 38% of flights in 2007, during the air traffic crisis, and were down to 16% by 2013](figures/delay_by_year.svg)

Universe: realised scheduled flights of line types N, R and E with DI 0 (ADR-0002), all carriers, every route of the fact table, not only the 27 nodes of the panels. Late: arrival more than 15 minutes after the scheduled time. Mean delay: signed minutes, outliers removed (ADR-0008, ADR-0015).

| Year | Arrivals | Late arrivals | Share late | Mean delay (min) | No recorded arrival time |
|---|---|---|---|---|---|
| 2000 | 587,005 | 105,867 | 18.0% | 8.8 | 80.11% |
| 2001 | 610,672 | 127,472 | 20.9% | 9.6 | 75.80% |
| 2002 | 564,375 | 114,245 | 20.2% | 9.3 | 76.89% |
| 2003 | 431,633 | 74,013 | 17.1% | 8.0 | 77.01% |
| 2004 | 456,323 | 87,435 | 19.2% | 8.4 | 75.81% |
| 2005 | 476,191 | 117,016 | 24.6% | 10.8 | 70.97% |
| 2006 | 493,853 | 140,399 | 28.4% | 16.3 | 68.78% |
| 2007 | 513,080 | 196,184 | 38.2% | 25.1 | 59.15% |
| 2008 | 600,121 | 164,477 | 27.4% | 13.3 | 70.14% |
| 2009 | 686,216 | 134,789 | 19.6% | 8.4 | 77.73% |
| 2010 | 796,922 | 193,834 | 24.3% | 10.6 | 0.02% |
| 2011 | 898,904 | 220,795 | 24.6% | 10.1 | 0.02% |
| 2012 | 942,587 | 202,435 | 21.5% | 8.0 | 0.01% |
| 2013 | 894,671 | 145,722 | 16.3% | 5.9 | 0.00% |

The events, from `data/external/events.csv` (rule: the first flight of each low-cost carrier the file records, and each merger between domestic carriers once, at its announcement or signature):

| Event | Date | Row in the file | Source recorded there | Confidence |
|---|---|---|---|---|
| Air traffic crisis, start | 2006-10-01 | Apagao aereo - periodo regulatorio (inicio) | author's research notes (private, not redistributed) | B |
| Air traffic crisis, end | 2007-12-01 | Apagao aereo - periodo regulatorio (fim) | author's research notes (private, not redistributed) | B |
| Low-cost carrier Gol starts flying | 2001-01-15 | Gol Linhas Aereas - primeiro voo comercial | mercadoeeventos.com.br (e outras fontes convergentes) | B |
| Gol announces it will buy Varig | 2007-03-28 | Gol anuncia compra da Varig (Nova Varig/VRG) | Agencia Brasil / EBC | A |
| Low-cost carrier Azul starts flying | 2008-12-15 | Azul Linhas Aereas - primeiro voo comercial | busca (fontes convergentes, nao aberta diretamente) | B |
| TAM buys Pantanal | 2009-12-19 | TAM compra 100% da Pantanal (versao 19/12) | busca (otempo.com.br, correiobraziliense.com.br, SEC filings da TAM S.A.) | B |
| Gol signs to buy Webjet | 2011-08-02 | Acordo de fusao Gol-Webjet - assinado | busca | B |
| Azul and Trip sign to merge | 2012-05-25 | Acordo de fusao Azul-Trip - assinado | busca | B |

## 2. Concentration in percentage points

![A typical rise in concentration on the route comes with 1.9 points more late flights; at the endpoint city, with 1.6 fewer](figures/magnitudes.svg)

[Extension] This repository's reading of the article's coefficients. The article reports coefficients on the log-odds, not these percentage points. Specification: Table 3, column (2): 2SGMM, regressand ODDS, HAC standard errors. Starting share: 23.83%, the mean over 20,450 route-months. Form: `ODDS = ln[p / (1 - p)]; p1 = L(ln[p / (1 - p)] + b * change)`. Interval: 95%, delta method on b: se(p1) = |change| * p1 * (1 - p1) * se(b). Mapped interval: the two ends of the 95% interval of b sent through the same form; it excludes zero exactly when b differs from zero at 5%, the article's own test.

| Measure | Change | Size | Estimate | Coefficient [s.e.] | Points at the mean share | 95% interval, delta method | 95% interval, mapped | Average over route-months |
|---|---|---|---|---|---|---|---|---|
| Concentration on the route | one standard deviation within a route | 0.1158 | re-estimated | +0.9028 [0.3993] | +1.95 | +0.21 to +3.68 | +0.25 to +3.72 | +1.64 |
| Concentration on the route | one standard deviation within a route | 0.1158 | published | +0.8192 [0.4100] | +1.76 | -0.01 to +3.54 | +0.03 to +3.58 | +1.48 |
| Concentration on the route | the interquartile range | 0.1580 | re-estimated | +0.9028 [0.3993] | +2.68 | +0.28 to +5.09 | +0.35 to +5.16 | +2.25 |
| Concentration on the route | the interquartile range | 0.1580 | published | +0.8192 [0.4100] | +2.43 | -0.03 to +4.89 | +0.04 to +4.96 | +2.04 |
| Concentration at the endpoint city | one standard deviation within a route | 0.0607 | re-estimated | -1.4839 [0.5212] | -1.60 | -2.67 to -0.52 | -2.65 to -0.51 | -1.36 |
| Concentration at the endpoint city | one standard deviation within a route | 0.0607 | published | -1.5144 [0.5270] | -1.63 | -2.71 to -0.55 | -2.69 to -0.53 | -1.38 |
| Concentration at the endpoint city | the interquartile range | 0.0918 | re-estimated | -1.4839 [0.5212] | -2.38 | -3.96 to -0.80 | -3.92 to -0.76 | -2.03 |
| Concentration at the endpoint city | the interquartile range | 0.0918 | published | -1.5144 [0.5270] | -2.43 | -4.03 to -0.84 | -3.98 to -0.79 | -2.07 |

- `within_route_sd`: standard deviation of the measure after subtracting each route's own mean, over the estimation sample of the column; calendar months are not subtracted.
- `interquartile_range`: 75th minus 25th percentile over all route-months of the column's estimation sample.
- `average_over_route_months_pp`: the same change applied to each route-month's own share, then averaged.

## 3. What the predictor knows, and when

![Knowing the inbound flight's delay adds at most 0.04 to 0.09 to the accuracy (AUC) of the day-ahead forecast, depending on the year](figures/prediction_horizons.svg)

The result with the inbound delay known is a bound on what this feature adds in this model, because it uses the inbound leg's delay even where that leg had not landed. The share late is the predictor's own base rate: it leaves out the flights whose empty arrival time stays unknown (ADR-0017), so it is not the series of exhibit 1.

| Test year | Share late | AUC, day ahead | AUC, inbound delay known | PR-AUC, day ahead | PR-AUC, inbound delay known | Inbound landed one hour before |
|---|---|---|---|---|---|---|
| 2006 | 30.2% | 0.729 | 0.822 | 0.522 | 0.723 | 2.8% |
| 2007 | 41.1% | 0.742 | 0.826 | 0.645 | 0.791 | 2.9% |
| 2008 | 28.6% | 0.728 | 0.794 | 0.514 | 0.658 | 2.8% |
| 2009 | 20.2% | 0.727 | 0.785 | 0.450 | 0.567 | 5.6% |
| 2010 | 24.3% | 0.724 | 0.791 | 0.460 | 0.614 | 3.0% |
| 2011 | 24.5% | 0.716 | 0.775 | 0.464 | 0.594 | 3.2% |
| 2012 | 21.5% | 0.717 | 0.767 | 0.425 | 0.547 | 3.9% |
| 2013 | 16.3% | 0.715 | 0.755 | 0.351 | 0.464 | 5.5% |

## 4. Calibration by test year

![In 2006 the day-ahead forecast expected 22% of flights to be late and 30% were: how far a probability can be trusted depends on the year](figures/prediction_calibration.svg)

Gap: observed minus predicted, in percentage points; positive where the model expected too few late flights. The bins of each year are in `prediction_calibration.json` and in `reports/prediction/results.md`.

| Test year | Late in the training years | Observed | Predicted, day ahead | Gap | Predicted, inbound delay known | Gap |
|---|---|---|---|---|---|---|
| 2006 | 19.9% | 30.2% | 22.1% | +8.0 | 24.9% | +5.3 |
| 2007 | 21.3% | 41.1% | 34.6% | +6.4 | 36.9% | +4.1 |
| 2008 | 23.1% | 28.6% | 32.4% | -3.8 | 30.3% | -1.7 |
| 2009 | 26.2% | 20.2% | 21.6% | -1.4 | 21.4% | -1.1 |
| 2010 | 26.6% | 24.3% | 22.2% | +2.1 | 22.1% | +2.2 |
| 2011 | 25.6% | 24.5% | 24.3% | +0.3 | 24.0% | +0.5 |
| 2012 | 25.4% | 21.5% | 22.8% | -1.4 | 22.3% | -0.8 |
| 2013 | 25.2% | 16.3% | 17.5% | -1.3 | 17.0% | -0.7 |

## 5. The market-structure coefficients under each choice

![The 95% interval leaves out zero for three of the four published coefficients of market structure, and for one with errors clustered by route](figures/market_structure.svg)

[Extension] The published coefficients are the article's; the errors clustered by route are not in it. Specification: Table 3, column (2), 2SGMM, and Table 6, column (2), least squares; regressand ODDS. Interval: 95%: b +- 1.96 standard errors, normal. The coefficient of `maxalccfu` rests on 18 of 20,450 route-months, the only ones where it is 0.

| Regressor | Choice | Coefficient [s.e.] | 95% interval |
|---|---|---|---|
| `rthhi` | published, the article's errors | +0.8192 [0.4100] | +0.02 to +1.62 |
| `rthhi` | re-estimated, the article's errors | +0.9028 [0.3993] | +0.12 to +1.69 |
| `rthhi` | re-estimated, clustered by route | +0.8146 [0.5602] | -0.28 to +1.91 |
| `rthhi` | least squares, re-estimated, the article's errors | -0.2914 [0.0669] | -0.42 to -0.16 |
| `rthhi` | least squares, published | -0.3126 [0.0680] | -0.45 to -0.18 |
| `maxcthhi` | published, the article's errors | -1.5144 [0.5270] | -2.55 to -0.48 |
| `maxcthhi` | re-estimated, the article's errors | -1.4839 [0.5212] | -2.51 to -0.46 |
| `maxcthhi` | re-estimated, clustered by route | -1.4518 [0.7868] | -2.99 to +0.09 |
| `maxcthhi` | least squares, re-estimated, the article's errors | +0.0938 [0.1911] | -0.28 to +0.47 |
| `maxcthhi` | least squares, published | +0.1057 [0.1960] | -0.28 to +0.49 |
| `lcc` | published, the article's errors | -0.0412 [0.0720] | -0.18 to +0.10 |
| `lcc` | re-estimated, the article's errors | -0.0013 [0.0704] | -0.14 to +0.14 |
| `lcc` | re-estimated, clustered by route | -0.0185 [0.1003] | -0.22 to +0.18 |
| `lcc` | least squares, re-estimated, the article's errors | -0.1325 [0.0327] | -0.20 to -0.07 |
| `lcc` | least squares, published | -0.1636 [0.0330] | -0.23 to -0.10 |
| `maxalccfu` | published, the article's errors | -0.4234 [0.1790] | -0.77 to -0.07 |
| `maxalccfu` | re-estimated, the article's errors | -0.4417 [0.1869] | -0.81 to -0.08 |
| `maxalccfu` | re-estimated, clustered by route | -0.4590 [0.1938] | -0.84 to -0.08 |
| `maxalccfu` | least squares, re-estimated, the article's errors | -0.2117 [0.1424] | -0.49 to +0.07 |
| `maxalccfu` | least squares, published | -0.1793 [0.1370] | -0.45 to +0.09 |
