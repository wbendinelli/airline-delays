# A ladder of model complexity: the readings

**[Extension]** A pilot on the flight-level predictor. The protocol is
`docs/notes/complexity-ladder-2026-12-23.md`. This page is written by
`src/airline_delays/prediction/complexity_ladder.py`. Nothing here passes or fails.

## The share the linear model covers

The distance from the simple rule to the boosted trees, and the part of it the linear
model covers: a ratio of sums over the cells, with the smallest and the largest cell.

| horizon | cells | share, AUC | cells, AUC | share, Brier | cells, Brier |
|---|---|---|---|---|---|
| day before (D-1) | 8 | 0.933 | 0.840 to 1.121 | 1.025 | 0.808 to 1.797 |
| inbound delay known (H-1) | 8 | 0.924 | 0.862 to 1.010 | 0.882 | 0.814 to 0.977 |
| both | 16 | 0.927 | 0.840 to 1.121 | 0.922 | 0.808 to 1.797 |

## The ladder over the test years

The smallest and the largest test year of each step. The last two rows of each horizon
are variants of step 2 and not steps.

| horizon | step | AUC | PR-AUC | Brier |
|---|---|---|---|---|
| D-1 | 0, the simple rule | 0.6079 to 0.6728 | 0.2490 to 0.5465 | 0.1335 to 0.2273 |
| D-1 | 1, linear model | 0.7003 to 0.7455 | 0.3478 to 0.6590 | 0.1243 to 0.2008 |
| D-1 | 2, one tree | 0.6898 to 0.7266 | 0.3222 to 0.6090 | 0.1273 to 0.2092 |
| D-1 | 3, boosted trees | 0.7170 to 0.7400 | 0.3508 to 0.6428 | 0.1233 to 0.2064 |
| D-1 | one tree at the predictor's rate (its first round) | 0.6898 to 0.7266 | 0.3222 to 0.6090 | 0.1414 to 0.2703 |
| D-1 | one tree on all rows and columns | 0.6918 to 0.7254 | 0.3237 to 0.5934 | 0.1274 to 0.2138 |
| H-1 | 0, the simple rule | 0.6079 to 0.6728 | 0.2490 to 0.5465 | 0.1335 to 0.2273 |
| H-1 | 1, linear model | 0.7378 to 0.8188 | 0.4272 to 0.7726 | 0.1166 to 0.1692 |
| H-1 | 2, one tree | 0.7285 to 0.8142 | 0.4174 to 0.7487 | 0.1183 to 0.1740 |
| H-1 | 3, boosted trees | 0.7578 to 0.8238 | 0.4672 to 0.7874 | 0.1128 to 0.1679 |
| H-1 | one tree at the predictor's rate (its first round) | 0.7285 to 0.8142 | 0.4174 to 0.7487 | 0.1400 to 0.2637 |
| H-1 | one tree on all rows and columns | 0.7293 to 0.8139 | 0.4191 to 0.7547 | 0.1182 to 0.1728 |

## The gain of each step over the one below

Positive is better in every score. The count is of the test years in which the step is
better than the one below.

| horizon | step | AUC: median | AUC: range | better | Brier: median | Brier: range | better |
|---|---|---|---|---|---|---|---|
| D-1 | 1, linear model | 0.0896 | 0.0534 to 0.0988 | 8 of 8 | 0.0141 | 0.0092 to 0.0265 | 8 of 8 |
| D-1 | 2, one tree | -0.0117 | -0.0257 to 0.0037 | 3 of 8 | -0.0038 | -0.0105 to 0.0020 | 1 of 8 |
| D-1 | 3, boosted trees | 0.0166 | 0.0027 to 0.0277 | 8 of 8 | 0.0040 | -0.0062 to 0.0097 | 7 of 8 |
| H-1 | 1, linear model | 0.1441 | 0.1249 to 0.1721 | 8 of 8 | 0.0318 | 0.0169 to 0.0581 | 8 of 8 |
| H-1 | 2, one tree | -0.0058 | -0.0194 to 0.0064 | 2 of 8 | 0.0010 | -0.0082 to 0.0038 | 5 of 8 |
| H-1 | 3, boosted trees | 0.0171 | 0.0097 to 0.0292 | 8 of 8 | 0.0050 | 0.0020 to 0.0110 | 8 of 8 |

## AUC, cell by cell

| horizon | test year | 0, the simple rule | 1, linear model | 2, one tree | 3, boosted trees | one tree at the predictor's rate (its first round) | one tree on all rows and columns | share |
|---|---|---|---|---|---|---|---|---|
| D-1 | 2006 | 0.6728 | 0.7261 | 0.7266 | 0.7292 | 0.7266 | 0.7254 | 0.945 |
| D-1 | 2007 | 0.6467 | 0.7455 | 0.7211 | 0.7400 | 0.7211 | 0.7132 | 1.059 |
| D-1 | 2008 | 0.6479 | 0.7372 | 0.7116 | 0.7276 | 0.7116 | 0.7129 | 1.121 |
| D-1 | 2009 | 0.6401 | 0.7237 | 0.7090 | 0.7326 | 0.7090 | 0.7117 | 0.904 |
| D-1 | 2010 | 0.6292 | 0.7218 | 0.7108 | 0.7250 | 0.7108 | 0.7184 | 0.966 |
| D-1 | 2011 | 0.6107 | 0.7004 | 0.7041 | 0.7170 | 0.7041 | 0.7029 | 0.844 |
| D-1 | 2012 | 0.6079 | 0.7003 | 0.7008 | 0.7180 | 0.7008 | 0.7011 | 0.840 |
| D-1 | 2013 | 0.6129 | 0.7024 | 0.6898 | 0.7175 | 0.6898 | 0.6918 | 0.855 |
| H-1 | 2006 | 0.6728 | 0.8078 | 0.8142 | 0.8238 | 0.8142 | 0.8139 | 0.894 |
| H-1 | 2007 | 0.6467 | 0.8188 | 0.8061 | 0.8235 | 0.8061 | 0.8113 | 0.974 |
| H-1 | 2008 | 0.6479 | 0.7938 | 0.7744 | 0.7924 | 0.7744 | 0.7707 | 1.010 |
| H-1 | 2009 | 0.6401 | 0.7824 | 0.7744 | 0.7903 | 0.7744 | 0.7749 | 0.947 |
| H-1 | 2010 | 0.6292 | 0.7822 | 0.7787 | 0.7928 | 0.7787 | 0.7793 | 0.935 |
| H-1 | 2011 | 0.6107 | 0.7603 | 0.7594 | 0.7781 | 0.7594 | 0.7597 | 0.894 |
| H-1 | 2012 | 0.6079 | 0.7473 | 0.7504 | 0.7673 | 0.7504 | 0.7503 | 0.875 |
| H-1 | 2013 | 0.6129 | 0.7378 | 0.7285 | 0.7578 | 0.7285 | 0.7293 | 0.862 |

## PR-AUC, cell by cell

| horizon | test year | 0, the simple rule | 1, linear model | 2, one tree | 3, boosted trees | one tree at the predictor's rate (its first round) | one tree on all rows and columns |
|---|---|---|---|---|---|---|---|
| D-1 | 2006 | 0.4622 | 0.5380 | 0.5189 | 0.5216 | 0.5189 | 0.5169 |
| D-1 | 2007 | 0.5465 | 0.6590 | 0.6090 | 0.6428 | 0.6090 | 0.5934 |
| D-1 | 2008 | 0.4366 | 0.5395 | 0.4821 | 0.5175 | 0.4821 | 0.4792 |
| D-1 | 2009 | 0.3370 | 0.4583 | 0.4139 | 0.4595 | 0.4139 | 0.4141 |
| D-1 | 2010 | 0.3339 | 0.4631 | 0.4291 | 0.4524 | 0.4291 | 0.4445 |
| D-1 | 2011 | 0.3350 | 0.4497 | 0.4359 | 0.4633 | 0.4359 | 0.4359 |
| D-1 | 2012 | 0.3051 | 0.4098 | 0.3934 | 0.4227 | 0.3934 | 0.3940 |
| D-1 | 2013 | 0.2490 | 0.3478 | 0.3222 | 0.3508 | 0.3222 | 0.3237 |
| H-1 | 2006 | 0.4622 | 0.6932 | 0.6988 | 0.7260 | 0.6988 | 0.7003 |
| H-1 | 2007 | 0.5465 | 0.7726 | 0.7487 | 0.7874 | 0.7487 | 0.7547 |
| H-1 | 2008 | 0.4366 | 0.6437 | 0.6171 | 0.6584 | 0.6171 | 0.6122 |
| H-1 | 2009 | 0.3370 | 0.5444 | 0.5440 | 0.5776 | 0.5440 | 0.5454 |
| H-1 | 2010 | 0.3339 | 0.5650 | 0.5755 | 0.6094 | 0.5755 | 0.5768 |
| H-1 | 2011 | 0.3350 | 0.5517 | 0.5575 | 0.5999 | 0.5575 | 0.5588 |
| H-1 | 2012 | 0.3051 | 0.5012 | 0.5077 | 0.5459 | 0.5077 | 0.5050 |
| H-1 | 2013 | 0.2490 | 0.4272 | 0.4174 | 0.4672 | 0.4174 | 0.4191 |

## Brier, cell by cell

| horizon | test year | 0, the simple rule | 1, linear model | 2, one tree | 3, boosted trees | one tree at the predictor's rate (its first round) | one tree on all rows and columns | share |
|---|---|---|---|---|---|---|---|---|
| D-1 | 2006 | 0.1950 | 0.1856 | 0.1835 | 0.1898 | 0.2160 | 0.1846 | 1.797 |
| D-1 | 2007 | 0.2273 | 0.2008 | 0.2092 | 0.2064 | 0.2703 | 0.2138 | 1.270 |
| D-1 | 2008 | 0.1938 | 0.1782 | 0.1888 | 0.1791 | 0.2021 | 0.1889 | 1.056 |
| D-1 | 2009 | 0.1557 | 0.1437 | 0.1486 | 0.1408 | 0.1627 | 0.1475 | 0.808 |
| D-1 | 2010 | 0.1756 | 0.1587 | 0.1634 | 0.1599 | 0.1789 | 0.1607 | 1.074 |
| D-1 | 2011 | 0.1813 | 0.1661 | 0.1672 | 0.1631 | 0.1821 | 0.1672 | 0.836 |
| D-1 | 2012 | 0.1651 | 0.1522 | 0.1541 | 0.1501 | 0.1674 | 0.1539 | 0.862 |
| D-1 | 2013 | 0.1335 | 0.1243 | 0.1273 | 0.1233 | 0.1414 | 0.1274 | 0.898 |
| H-1 | 2006 | 0.1950 | 0.1530 | 0.1493 | 0.1473 | 0.2097 | 0.1484 | 0.880 |
| H-1 | 2007 | 0.2273 | 0.1692 | 0.1740 | 0.1679 | 0.2637 | 0.1728 | 0.977 |
| H-1 | 2008 | 0.1938 | 0.1564 | 0.1645 | 0.1536 | 0.1985 | 0.1646 | 0.931 |
| H-1 | 2009 | 0.1557 | 0.1297 | 0.1288 | 0.1243 | 0.1600 | 0.1286 | 0.828 |
| H-1 | 2010 | 0.1756 | 0.1428 | 0.1411 | 0.1384 | 0.1757 | 0.1411 | 0.883 |
| H-1 | 2011 | 0.1813 | 0.1504 | 0.1493 | 0.1437 | 0.1793 | 0.1489 | 0.820 |
| H-1 | 2012 | 0.1651 | 0.1408 | 0.1397 | 0.1353 | 0.1651 | 0.1396 | 0.814 |
| H-1 | 2013 | 0.1335 | 0.1166 | 0.1183 | 0.1128 | 0.1400 | 0.1182 | 0.817 |

## Seconds

Preparation of the design and fit, without reading the table. The boosted trees are the
seconds the stored run kept, from its own day.

| model | shortest fit | longest fit | all sixteen |
|---|---|---|---|
| 1, linear model | 64.8 | 946.6 | 4208.4 |
| 2, one tree | 4.7 | 11.7 | 112.0 |
| one tree at the predictor's rate (its first round) | 3.0 | 8.5 | 86.2 |
| one tree on all rows and columns | 3.5 | 10.2 | 92.5 |
| 3, boosted trees | 11.2 | 138.2 | 729.1 |

## The linear fits

| horizon | test year | columns | iterations | converged | seconds | second fit |
|---|---|---|---|---|---|---|
| D-1 | 2006 | 716 | 797 | yes | 64.8 | scores equal, largest difference in a probability 0.0e+00 |
| H-1 | 2006 | 722 | 705 | yes | 86.0 | scores equal, largest difference in a probability 0.0e+00 |
| D-1 | 2007 | 782 | 853 | yes | 119.4 | not made |
| H-1 | 2007 | 788 | 848 | yes | 127.2 | not made |
| D-1 | 2008 | 801 | 819 | yes | 152.5 | not made |
| H-1 | 2008 | 807 | 745 | yes | 152.9 | not made |
| D-1 | 2009 | 857 | 849 | yes | 188.6 | not made |
| H-1 | 2009 | 863 | 719 | yes | 162.6 | not made |
| D-1 | 2010 | 865 | 843 | yes | 230.8 | not made |
| H-1 | 2010 | 871 | 735 | yes | 203.3 | not made |
| D-1 | 2011 | 884 | 831 | yes | 235.5 | not made |
| H-1 | 2011 | 890 | 874 | yes | 284.9 | not made |
| D-1 | 2012 | 912 | 800 | yes | 281.8 | not made |
| H-1 | 2012 | 918 | 819 | yes | 500.0 | not made |
| D-1 | 2013 | 946 | 663 | yes | 471.5 | scores equal, largest difference in a probability 0.0e+00 |
| H-1 | 2013 | 952 | 832 | yes | 946.6 | scores equal, largest difference in a probability 0.0e+00 |

## The single trees

| model | horizon | test year | leaves | first column cut | columns used |
|---|---|---|---|---|---|
| 2, one tree | D-1 | 2006 | 121 | `flight_no_late15_l3` | 20 |
| 2, one tree | H-1 | 2006 | 115 | `prev_arr_delay_min` | 20 |
| 2, one tree | D-1 | 2007 | 125 | `flight_no_late15_l3` | 16 |
| 2, one tree | H-1 | 2007 | 117 | `prev_arr_delay_min` | 17 |
| 2, one tree | D-1 | 2008 | 124 | `flight_no_late15_l3` | 17 |
| 2, one tree | H-1 | 2008 | 124 | `prev_arr_delay_min` | 17 |
| 2, one tree | D-1 | 2009 | 126 | `flight_no_late15_l3` | 18 |
| 2, one tree | H-1 | 2009 | 124 | `prev_arr_delay_min` | 14 |
| 2, one tree | D-1 | 2010 | 127 | `flight_no_late15_l3` | 19 |
| 2, one tree | H-1 | 2010 | 126 | `prev_arr_delay_min` | 18 |
| 2, one tree | D-1 | 2011 | 127 | `flight_no_late15_l3` | 19 |
| 2, one tree | H-1 | 2011 | 126 | `prev_arr_delay_min` | 17 |
| 2, one tree | D-1 | 2012 | 128 | `flight_no_late15_l3` | 17 |
| 2, one tree | H-1 | 2012 | 127 | `prev_arr_delay_min` | 15 |
| 2, one tree | D-1 | 2013 | 127 | `flight_no_late15_l3` | 19 |
| 2, one tree | H-1 | 2013 | 127 | `prev_arr_delay_min` | 17 |
| one tree on all rows and columns | D-1 | 2006 | 118 | `flight_no_late15_l3` | 22 |
| one tree on all rows and columns | H-1 | 2006 | 116 | `prev_arr_delay_min` | 23 |
| one tree on all rows and columns | D-1 | 2007 | 124 | `flight_no_late15_l3` | 20 |
| one tree on all rows and columns | H-1 | 2007 | 121 | `prev_arr_delay_min` | 16 |
| one tree on all rows and columns | D-1 | 2008 | 123 | `flight_no_late15_l3` | 18 |
| one tree on all rows and columns | H-1 | 2008 | 125 | `prev_arr_delay_min` | 21 |
| one tree on all rows and columns | D-1 | 2009 | 127 | `flight_no_late15_l3` | 17 |
| one tree on all rows and columns | H-1 | 2009 | 124 | `prev_arr_delay_min` | 21 |
| one tree on all rows and columns | D-1 | 2010 | 127 | `flight_no_late15_l3` | 20 |
| one tree on all rows and columns | H-1 | 2010 | 126 | `prev_arr_delay_min` | 20 |
| one tree on all rows and columns | D-1 | 2011 | 126 | `flight_no_late15_l3` | 15 |
| one tree on all rows and columns | H-1 | 2011 | 127 | `prev_arr_delay_min` | 16 |
| one tree on all rows and columns | D-1 | 2012 | 128 | `flight_no_late15_l3` | 19 |
| one tree on all rows and columns | H-1 | 2012 | 124 | `prev_arr_delay_min` | 21 |
| one tree on all rows and columns | D-1 | 2013 | 127 | `flight_no_late15_l3` | 21 |
| one tree on all rows and columns | H-1 | 2013 | 127 | `prev_arr_delay_min` | 24 |

## Conditions

- Table `270bb0bb2bff30f81f6011b61b57588b7d2a5d8bb5b7a89336480cf84177f0fb`.
- python 3.12.13, scikit-learn 1.9.0, xgboost 3.4.1, scipy 1.18.1, numpy 2.5.2, pandas 2.3.3, pyarrow 25.0.1.
- Started 2026-12-23T21:13:03+0100 at commit `447c5fb`, macOS-27.4-arm64-arm-64bit, load average 2.53.
