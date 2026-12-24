# Why the linear model scores close to the boosted trees: the readings

**[Extension]** Diagnostics of the pilot on the flight-level predictor. What each reading
is for is in `docs/notes/complexity-ladder-2026-12-23.md`, under
"Diagnostics after the ladder". This page is written by
`src/airline_delays/prediction/complexity_ladder_diagnostics.py`. D-1 is the day before,
H-1 is inbound delay known. A test year is read to describe and chose nothing.

## A. The refits against the stored scores

| cell | trees here | trees stored | AUC of the trees, here minus stored | AUC of the linear model, here minus the ladder |
|---|---|---|---|---|
| 2008 D-1 | 78 | 78 | 0.0e+00 | 0.0e+00 |
| 2008 H-1 | 108 | 108 | 0.0e+00 | 0.0e+00 |
| 2011 D-1 | 103 | 103 | 0.0e+00 | 0.0e+00 |
| 2011 H-1 | 153 | 153 | 0.0e+00 | 0.0e+00 |
| 2007 D-1 | 51 | 51 | 0.0e+00 | not fitted |
| 2013 D-1 | 314 | 314 | 0.0e+00 | not fitted |

## B. The number of trees

The late share in training, validation and test, then what each stopping rule keeps. A
rule reads the validation year only. The best of all is over 600 rounds.

| cell | late: training | late: validation | late: test | rule | trees | validation AUC | validation log loss | test AUC | test Brier |
|---|---|---|---|---|---|---|---|---|---|
| 2008 D-1 | 0.231 | 0.411 | 0.286 | log loss patience 40 | 78 | 0.7436 | 0.5817 | 0.7276 | 0.1791 |
| 2008 D-1 | 0.231 | 0.411 | 0.286 | log loss best of all | 78 | 0.7436 | 0.5817 | 0.7276 | 0.1791 |
| 2008 D-1 | 0.231 | 0.411 | 0.286 | auc patience 40 | 89 | 0.7438 | 0.5817 | 0.7278 | 0.1789 |
| 2008 D-1 | 0.231 | 0.411 | 0.286 | auc best of all | 89 | 0.7438 | 0.5817 | 0.7278 | 0.1789 |
| 2008 H-1 | 0.231 | 0.411 | 0.286 | log loss patience 40 | 108 | 0.8276 | 0.4878 | 0.7924 | 0.1536 |
| 2008 H-1 | 0.231 | 0.411 | 0.286 | log loss best of all | 108 | 0.8276 | 0.4878 | 0.7924 | 0.1536 |
| 2008 H-1 | 0.231 | 0.411 | 0.286 | auc patience 40 | 108 | 0.8276 | 0.4878 | 0.7924 | 0.1536 |
| 2008 H-1 | 0.231 | 0.411 | 0.286 | auc best of all | 108 | 0.8276 | 0.4878 | 0.7924 | 0.1536 |
| 2011 D-1 | 0.256 | 0.238 | 0.245 | log loss patience 40 | 103 | 0.7346 | 0.4839 | 0.7170 | 0.1631 |
| 2011 D-1 | 0.256 | 0.238 | 0.245 | log loss best of all | 103 | 0.7346 | 0.4839 | 0.7170 | 0.1631 |
| 2011 D-1 | 0.256 | 0.238 | 0.245 | auc patience 40 | 81 | 0.7349 | 0.4838 | 0.7167 | 0.1631 |
| 2011 D-1 | 0.256 | 0.238 | 0.245 | auc best of all | 81 | 0.7349 | 0.4838 | 0.7167 | 0.1631 |
| 2011 H-1 | 0.256 | 0.238 | 0.245 | log loss patience 40 | 153 | 0.7999 | 0.4262 | 0.7781 | 0.1437 |
| 2011 H-1 | 0.256 | 0.238 | 0.245 | log loss best of all | 245 | 0.7994 | 0.4267 | 0.7764 | 0.1443 |
| 2011 H-1 | 0.256 | 0.238 | 0.245 | auc patience 40 | 153 | 0.7999 | 0.4262 | 0.7781 | 0.1437 |
| 2011 H-1 | 0.256 | 0.238 | 0.245 | auc best of all | 153 | 0.7999 | 0.4262 | 0.7781 | 0.1437 |
| 2007 D-1 | 0.213 | 0.302 | 0.411 | log loss patience 40 | 51 | 0.7445 | 0.5358 | 0.7400 | 0.2064 |
| 2007 D-1 | 0.213 | 0.302 | 0.411 | log loss best of all | 51 | 0.7445 | 0.5358 | 0.7400 | 0.2064 |
| 2007 D-1 | 0.213 | 0.302 | 0.411 | auc patience 40 | 31 | 0.7452 | 0.5375 | 0.7382 | 0.2081 |
| 2007 D-1 | 0.213 | 0.302 | 0.411 | auc best of all | 31 | 0.7452 | 0.5375 | 0.7382 | 0.2081 |
| 2013 D-1 | 0.252 | 0.215 | 0.163 | log loss patience 40 | 314 | 0.7280 | 0.4615 | 0.7175 | 0.1233 |
| 2013 D-1 | 0.252 | 0.215 | 0.163 | log loss best of all | 438 | 0.7280 | 0.4617 | 0.7159 | 0.1237 |
| 2013 D-1 | 0.252 | 0.215 | 0.163 | auc patience 40 | 299 | 0.7281 | 0.4615 | 0.7177 | 0.1233 |
| 2013 D-1 | 0.252 | 0.215 | 0.163 | auc best of all | 377 | 0.7280 | 0.4616 | 0.7170 | 0.1235 |

Validation AUC, and test AUC in brackets, by number of trees.

| trees | 2008 D-1 | 2008 H-1 | 2011 D-1 | 2011 H-1 | 2007 D-1 | 2013 D-1 |
|---|---|---|---|---|---|---|
| 10 | 0.7251 (0.7211) | 0.8188 (0.7874) | 0.7291 (0.7069) | 0.7893 (0.7676) | 0.7425 (0.7328) | 0.7084 (0.6998) |
| 25 | 0.7302 (0.7239) | 0.8195 (0.7888) | 0.7328 (0.7129) | 0.7933 (0.7707) | 0.7442 (0.7367) | 0.7152 (0.7052) |
| 50 | 0.7356 (0.7274) | 0.8215 (0.7910) | 0.7342 (0.7151) | 0.7965 (0.7741) | 0.7442 (0.7395) | 0.7194 (0.7099) |
| 75 | 0.7392 (0.7278) | 0.8239 (0.7915) | 0.7349 (0.7161) | 0.7987 (0.7762) | 0.7416 (0.7414) | 0.7227 (0.7137) |
| 100 | 0.7382 (0.7280) | 0.8257 (0.7923) | 0.7353 (0.7169) | 0.7996 (0.7777) | 0.7388 (0.7388) | 0.7251 (0.7161) |
| 150 | 0.7374 (0.7292) | 0.8253 (0.7931) | 0.7346 (0.7164) | 0.8006 (0.7782) | 0.7340 (0.7313) | 0.7267 (0.7175) |
| 200 | 0.7362 (0.7288) | 0.8255 (0.7931) | 0.7339 (0.7144) | 0.8005 (0.7771) | 0.7316 (0.7272) | 0.7279 (0.7181) |
| 300 | 0.7346 (0.7267) | 0.8247 (0.7919) | 0.7330 (0.7113) | 0.8005 (0.7752) | 0.7284 (0.7222) | 0.7285 (0.7178) |
| 400 | 0.7334 (0.7254) | 0.8242 (0.7911) | 0.7316 (0.7083) | 0.7998 (0.7735) | 0.7272 (0.7187) | 0.7285 (0.7168) |
| 500 | 0.7328 (0.7247) | 0.8230 (0.7906) | 0.7313 (0.7065) | 0.7991 (0.7720) | 0.7256 (0.7161) | 0.7284 (0.7154) |
| 600 | 0.7316 (0.7240) | 0.8222 (0.7900) | 0.7305 (0.7045) | 0.7987 (0.7711) | 0.7241 (0.7138) | 0.7282 (0.7141) |

The linear model on the same two years, beside the trees kept by the stored rule.

| cell | linear, validation AUC | trees, validation AUC | linear, test AUC | trees, test AUC |
|---|---|---|---|---|
| 2008 D-1 | 0.7458 | 0.7436 | 0.7372 | 0.7276 |
| 2008 H-1 | 0.8191 | 0.8276 | 0.7938 | 0.7924 |
| 2011 D-1 | 0.7279 | 0.7346 | 0.7004 | 0.7170 |
| 2011 H-1 | 0.7860 | 0.7999 | 0.7603 | 0.7781 |

## C. Do the two order the flights alike

The trees are those of the stored rule. The widest gap is in the rank of the flight.

| cell | flights | n | late share | rank correlation | AUC linear | AUC trees |
|---|---|---|---|---|---|---|
| 2008 D-1 | all | 574,534 | 0.286 | 0.925 | 0.7372 | 0.7276 |
| 2008 D-1 | with inbound leg | 173,131 | 0.309 | 0.930 | 0.7584 | 0.7487 |
| 2008 D-1 | without inbound leg | 401,403 | 0.276 | 0.923 | 0.7258 | 0.7167 |
| 2008 D-1 | tenth with the widest gap | 57,454 | 0.308 | 0.286 | 0.6281 | 0.5698 |
| 2008 D-1 | the other nine tenths | 517,080 | 0.284 | 0.960 | 0.7479 | 0.7425 |
| 2008 H-1 | all | 574,534 | 0.286 | 0.924 | 0.7938 | 0.7924 |
| 2008 H-1 | with inbound leg | 173,131 | 0.309 | 0.918 | 0.8969 | 0.9097 |
| 2008 H-1 | without inbound leg | 401,403 | 0.276 | 0.912 | 0.7253 | 0.7188 |
| 2008 H-1 | tenth with the widest gap | 57,454 | 0.256 | 0.271 | 0.6382 | 0.6230 |
| 2008 H-1 | the other nine tenths | 517,080 | 0.290 | 0.965 | 0.8078 | 0.8068 |
| 2011 D-1 | all | 898,033 | 0.245 | 0.879 | 0.7004 | 0.7170 |
| 2011 D-1 | with inbound leg | 258,114 | 0.256 | 0.871 | 0.6909 | 0.7089 |
| 2011 D-1 | without inbound leg | 639,919 | 0.241 | 0.883 | 0.7040 | 0.7202 |
| 2011 D-1 | tenth with the widest gap | 89,804 | 0.204 | -0.082 | 0.5120 | 0.6337 |
| 2011 D-1 | the other nine tenths | 808,229 | 0.250 | 0.942 | 0.7146 | 0.7236 |
| 2011 H-1 | all | 898,033 | 0.245 | 0.900 | 0.7603 | 0.7781 |
| 2011 H-1 | with inbound leg | 258,114 | 0.256 | 0.901 | 0.8598 | 0.8810 |
| 2011 H-1 | without inbound leg | 639,919 | 0.241 | 0.876 | 0.7029 | 0.7218 |
| 2011 H-1 | tenth with the widest gap | 89,804 | 0.192 | 0.001 | 0.5334 | 0.6651 |
| 2011 H-1 | the other nine tenths | 808,229 | 0.251 | 0.954 | 0.7774 | 0.7868 |

| cell | top tenth shared | late in it: linear | late in it: trees | inside months: linear | inside months: trees | AUC of the mean of the two | Brier at the observed level: linear | Brier at the observed level: trees |
|---|---|---|---|---|---|---|---|---|
| 2008 D-1 | 0.698 | 0.651 | 0.624 | 0.7469 | 0.7418 | 0.7372 | 0.1746 | 0.1769 |
| 2008 H-1 | 0.763 | 0.811 | 0.824 | 0.7992 | 0.8010 | 0.7986 | 0.1544 | 0.1528 |
| 2011 D-1 | 0.748 | 0.563 | 0.574 | 0.6994 | 0.7152 | 0.7140 | 0.1661 | 0.1631 |
| 2011 H-1 | 0.759 | 0.696 | 0.733 | 0.7593 | 0.7759 | 0.7748 | 0.1505 | 0.1437 |

Late share of each month of the test year, observed and as each model expects it.

| month | 2008 D-1: observed, linear, trees | 2008 H-1: observed, linear, trees | 2011 D-1: observed, linear, trees | 2011 H-1: observed, linear, trees |
|---|---|---|---|---|
| 1 | 0.363, 0.455, 0.386 | 0.363, 0.429, 0.370 | 0.314, 0.301, 0.280 | 0.314, 0.300, 0.291 |
| 2 | 0.289, 0.373, 0.341 | 0.289, 0.351, 0.319 | 0.207, 0.260, 0.249 | 0.207, 0.248, 0.229 |
| 3 | 0.300, 0.344, 0.339 | 0.300, 0.330, 0.328 | 0.211, 0.231, 0.231 | 0.211, 0.224, 0.226 |
| 4 | 0.272, 0.329, 0.350 | 0.272, 0.308, 0.322 | 0.254, 0.208, 0.239 | 0.254, 0.213, 0.237 |
| 5 | 0.306, 0.297, 0.316 | 0.306, 0.296, 0.302 | 0.216, 0.209, 0.240 | 0.216, 0.207, 0.226 |
| 6 | 0.343, 0.332, 0.343 | 0.343, 0.329, 0.329 | 0.279, 0.211, 0.249 | 0.279, 0.220, 0.248 |
| 7 | 0.269, 0.393, 0.414 | 0.269, 0.367, 0.374 | 0.275, 0.266, 0.297 | 0.275, 0.263, 0.279 |
| 8 | 0.274, 0.326, 0.297 | 0.274, 0.310, 0.280 | 0.243, 0.253, 0.229 | 0.243, 0.250, 0.232 |
| 9 | 0.245, 0.320, 0.305 | 0.245, 0.302, 0.284 | 0.213, 0.254, 0.243 | 0.213, 0.247, 0.239 |
| 10 | 0.106, 0.304, 0.289 | 0.106, 0.266, 0.243 | 0.220, 0.245, 0.217 | 0.220, 0.241, 0.216 |
| 11 | 0.327, 0.233, 0.174 | 0.327, 0.247, 0.194 | 0.213, 0.229, 0.233 | 0.213, 0.225, 0.226 |
| 12 | 0.349, 0.358, 0.338 | 0.349, 0.354, 0.330 | 0.296, 0.273, 0.267 | 0.296, 0.273, 0.268 |

## D. When time does not move

AUC of three models fitted once each, on the same rows.

| cell | model | trees | held out days | held out rows | test year | Brier, held out days | Brier, held out rows | Brier, test year |
|---|---|---|---|---|---|---|---|---|
| 2008 D-1 | linear | none | 0.7535 | 0.7411 | 0.7368 | 0.1555 | 0.1518 | 0.1794 |
| 2008 D-1 | stumps | 600 | 0.7615 | 0.7506 | 0.7267 | 0.1532 | 0.1496 | 0.1827 |
| 2008 D-1 | trees | 600 | 0.8048 | 0.8067 | 0.7236 | 0.1391 | 0.1332 | 0.1819 |
| 2011 D-1 | linear | none | 0.7629 | 0.7544 | 0.6997 | 0.1636 | 0.1581 | 0.1662 |
| 2011 D-1 | stumps | 600 | 0.7689 | 0.7622 | 0.7103 | 0.1614 | 0.1559 | 0.1650 |
| 2011 D-1 | trees | 600 | 0.8104 | 0.8101 | 0.7031 | 0.1470 | 0.1406 | 0.1694 |

## E. The training window

| cell | rows | n | linear AUC | trees AUC | trees minus linear |
|---|---|---|---|---|---|
| 2011 D-1 | last two years | 1,227,747 | 0.6984 | 0.7079 | 0.0095 |
| 2011 D-1 | same size all years | 1,227,747 | 0.6986 | 0.7146 | 0.0160 |
| 2011 D-1 | all, from A | 4,008,859 | 0.7004 | 0.7170 | 0.0166 |

## F. The linear model against five seeds of XGBoost

| cell | score | linear | XGBoost, mean | smallest | largest | spread |
|---|---|---|---|---|---|---|
| 2007 D-1 | AUC | 0.7455 | 0.7400 | 0.7393 | 0.7404 | 0.0010 |
| 2007 D-1 | Brier | 0.2008 | 0.2061 | 0.2049 | 0.2070 | 0.0020 |
| 2008 D-1 | AUC | 0.7372 | 0.7281 | 0.7273 | 0.7288 | 0.0014 |
| 2008 D-1 | Brier | 0.1782 | 0.1785 | 0.1780 | 0.1791 | 0.0010 |
| 2008 H-1 | AUC | 0.7938 | 0.7933 | 0.7924 | 0.7944 | 0.0020 |
| 2008 H-1 | Brier | 0.1564 | 0.1533 | 0.1528 | 0.1536 | 0.0007 |

## G. One setting at a time

The first row of each cell is the stored setting.

| cell | setting | trees | validation AUC | validation log loss | test AUC | test Brier | seconds |
|---|---|---|---|---|---|---|---|
| 2008 D-1 | stored | 78 | 0.7436 | 0.5817 | 0.7276 | 0.1791 | 600 rounds |
| 2008 D-1 | onehot | 89 | 0.7517 | 0.5754 | 0.7296 | 0.1785 | 23.6 |
| 2008 D-1 | depth4 | 136 | 0.7445 | 0.5814 | 0.7308 | 0.1783 | 24.8 |
| 2008 D-1 | slow | 221 | 0.7468 | 0.5795 | 0.7291 | 0.1784 | 56.3 |
| 2011 D-1 | stored | 103 | 0.7346 | 0.4839 | 0.7170 | 0.1631 | 600 rounds |
| 2011 D-1 | onehot | 134 | 0.7358 | 0.4825 | 0.7208 | 0.1624 | 54.9 |
| 2011 D-1 | depth4 | 85 | 0.7344 | 0.4840 | 0.7155 | 0.1635 | 31.4 |
| 2011 D-1 | slow | 260 | 0.7354 | 0.4834 | 0.7173 | 0.1630 | 114.6 |

## H. The validation score the stopping rule reads

The library logs a validation score at each round, and the rule reads it. The same trees
are then asked for their predictions on the same flights. A flight is new when one of its
categories has a level that no training flight has.

| cell | trees kept, logged | trees kept, predictions | log loss there: logged | predictions | binned copy | AUC there: logged | predictions | flights | new | predicted apart | apart and new |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2008 D-1 | 78 | 78 | 0.5845 | 0.5817 | 0.5845 | 0.7395 | 0.7436 | 477,325 | 4,426 | 4,426 | 4,426 |
| 2011 H-1 | 153 | 153 | 0.4256 | 0.4262 | 0.4256 | 0.8006 | 0.7999 | 788,869 | 6,456 | 6,447 | 6,447 |

## I. Whole months held out

As D, with whole months held out in place of days. The second table is the AUC inside
months, which leaves out the order between them.

| cell | model | trees | held out months | held out rows | test year | Brier, held out months | Brier, held out rows | Brier, test year |
|---|---|---|---|---|---|---|---|---|
| 2008 D-1 | linear | none | 0.7285 | 0.7438 | 0.7357 | 0.1432 | 0.1545 | 0.1771 |
| 2008 D-1 | stumps | 83 | 0.7307 | 0.7464 | 0.7258 | 0.1438 | 0.1538 | 0.1792 |
| 2008 D-1 | trees | 33 | 0.7319 | 0.7724 | 0.7185 | 0.1434 | 0.1476 | 0.1798 |
| 2011 D-1 | linear | none | 0.7493 | 0.7531 | 0.6997 | 0.1517 | 0.1598 | 0.1663 |
| 2011 D-1 | stumps | 578 | 0.7506 | 0.7629 | 0.7094 | 0.1518 | 0.1572 | 0.1653 |
| 2011 D-1 | trees | 514 | 0.7675 | 0.8120 | 0.7042 | 0.1468 | 0.1414 | 0.1689 |

| cell | model | inside months, held out months | inside months, test year |
|---|---|---|---|
| 2008 D-1 | linear | 0.7323 | 0.7459 |
| 2008 D-1 | stumps | 0.7311 | 0.7398 |
| 2008 D-1 | trees | 0.7367 | 0.7393 |
| 2011 D-1 | linear | 0.7384 | 0.6990 |
| 2011 D-1 | stumps | 0.7400 | 0.7074 |
| 2011 D-1 | trees | 0.7566 | 0.7025 |

## Conditions

- Table `270bb0bb2bff30f81f6011b61b57588b7d2a5d8bb5b7a89336480cf84177f0fb`.
- 49 fits, 81.3 minutes of fitting and 113.8 minutes with reading and scoring.
- `max_cat_threshold`, not set by the predictor, is 64 in the fitted model.
- python 3.12.13, scikit-learn 1.9.0, xgboost 3.4.1, scipy 1.18.1, numpy 2.5.2, pandas 2.3.3, pyarrow 25.0.1.
- Started 2026-12-23T23:05:25+0100 at commit `b092c0f`, load average 4.38.
- Started 2026-12-24T00:16:20+0100 at commit `cb8d7e5`, load average 5.01.
