# A search over the settings of XGBoost: the readings

**[Extension]** A pilot on the flight-level predictor. The protocol is
`docs/notes/xgboost-tuning-2026-12-24.md`. This page is written by
`src/airline_delays/prediction/xgboost_tuning.py`. It gives readings and no
interpretation.

## The counts

Mean over five seeds of the chosen setting against that of the stored one, in each test
year. A gain or a loss is wider than the spread of the stored setting's five seeds. Positive
is better in every score.

| horizon | score | gain | within | loss | smallest | mean | largest |
|---|---|---|---|---|---|---|---|
| D-1 | AUC | 7 of 8 | 1 of 8 | 0 of 8 | +0.0036 | +0.0065 | +0.0121 |
| D-1 | PR-AUC | 7 of 8 | 1 of 8 | 0 of 8 | +0.0059 | +0.0141 | +0.0254 |
| D-1 | Brier | 7 of 8 | 1 of 8 | 0 of 8 | +0.0006 | +0.0022 | +0.0067 |
| D-1 | log loss | 7 of 8 | 1 of 8 | 0 of 8 | +0.0018 | +0.0057 | +0.0162 |
| H-1 | AUC | 6 of 8 | 2 of 8 | 0 of 8 | -0.0010 | +0.0042 | +0.0093 |
| H-1 | PR-AUC | 7 of 8 | 0 of 8 | 1 of 8 | -0.0038 | +0.0067 | +0.0174 |
| H-1 | Brier | 7 of 8 | 1 of 8 | 0 of 8 | -0.0013 | +0.0011 | +0.0027 |
| H-1 | log loss | 7 of 8 | 1 of 8 | 0 of 8 | -0.0033 | +0.0033 | +0.0076 |

The criterion asks for a gain in AUC in more than half of the years and a loss in Brier in
none. PR-AUC is a score of the protocol and is not part of the criterion.

| horizon | criterion |
|---|---|
| D-1 | met |
| H-1 | met |

## The chosen settings

Chosen on 2002 to 2005 only.

| setting | stored | chosen, D-1 | chosen, H-1 |
|---|---|---|---|
| `max_depth` | 7 | 8 | 9 |
| `min_child_weight` | 20.0 | 1241.0 | 56.45 |
| `learning_rate` | 0.08 | 0.04035 | 0.03024 |
| `subsample` | 0.8 | 0.7584 | 0.9155 |
| `colsample_bytree` | 0.8 | 0.3029 | 0.3377 |
| `reg_lambda` | 1.0 | 3.236 | 1.765 |
| `gamma` | library default | 5.414 | 5.549 |
| `max_cat_to_onehot` | 4 | 1000 | 1000 |
| `max_cat_threshold` | library default | not used | not used |
| `n_estimators` | 1200 | 3000 | 3000 |

## The second pass of the search

The best five of the first pass and the stored setting, `trial-00`, under five seeds. The
log loss is the mean over the seeds and the scored years 2004 and 2005. The first is kept.

| horizon | setting | rank in the first pass | log loss | AUC | trees kept |
|---|---|---|---|---|---|
| D-1 | `trial-18` | 2 | 0.46888 | 0.7407 | 207 to 777 |
| D-1 | `trial-11` | 1 | 0.46951 | 0.7414 | 265 to 543 |
| D-1 | `trial-23` | 3 | 0.46986 | 0.7400 | 84 to 321 |
| D-1 | `trial-25` | 4 | 0.47008 | 0.7403 | 64 to 263 |
| D-1 | `trial-20` | 5 | 0.47025 | 0.7388 | 133 to 385 |
| D-1 | `trial-00` | 49 | 0.47997 | 0.7274 | 58 to 102 |
| H-1 | `trial-11` | 1 | 0.39553 | 0.8207 | 377 to 827 |
| H-1 | `trial-23` | 5 | 0.39650 | 0.8194 | 222 to 539 |
| H-1 | `trial-35` | 4 | 0.39663 | 0.8195 | 158 to 375 |
| H-1 | `trial-25` | 2 | 0.39670 | 0.8194 | 120 to 325 |
| H-1 | `trial-32` | 3 | 0.39774 | 0.8180 | 92 to 248 |
| H-1 | `trial-00` | 50 | 0.40569 | 0.8102 | 63 to 141 |

## The first pass, by the handling of categories

Every trial of the first pass under seed 0, split by `max_cat_to_onehot`: 1000 gives one-hot
splits for every category and 4 is the predictor's value. The log loss is the mean over the
scored years 2004 and 2005.

| horizon | group | trials | ranks | best log loss | median | worst |
|---|---|---|---|---|---|---|
| D-1 | stored setting | 1 | 49 to 49 | 0.47922 | 0.47922 | 0.47922 |
| D-1 | 4 | 24 | 26 to 50 | 0.47273 | 0.47464 | 0.47965 |
| D-1 | 1000 | 25 | 1 to 25 | 0.46888 | 0.47041 | 0.47247 |
| H-1 | stored setting | 1 | 50 to 50 | 0.40638 | 0.40638 | 0.40638 |
| H-1 | 4 | 24 | 26 to 49 | 0.40193 | 0.40397 | 0.40595 |
| H-1 | 1000 | 25 | 1 to 25 | 0.39502 | 0.39838 | 0.40151 |

## AUC, cell by cell

| horizon | test year | stored | chosen | better by | spread, stored | spread, chosen | reading |
|---|---|---|---|---|---|---|---|
| D-1 | 2006 | 0.7279 | 0.7401 | +0.0121 | 0.0046 | 0.0045 | gain |
| D-1 | 2007 | 0.7400 | 0.7499 | +0.0099 | 0.0010 | 0.0030 | gain |
| D-1 | 2008 | 0.7284 | 0.7320 | +0.0036 | 0.0014 | 0.0015 | gain |
| D-1 | 2009 | 0.7322 | 0.7394 | +0.0071 | 0.0015 | 0.0030 | gain |
| D-1 | 2010 | 0.7255 | 0.7305 | +0.0050 | 0.0057 | 0.0007 | within |
| D-1 | 2011 | 0.7162 | 0.7199 | +0.0037 | 0.0017 | 0.0007 | gain |
| D-1 | 2012 | 0.7186 | 0.7223 | +0.0037 | 0.0017 | 0.0021 | gain |
| D-1 | 2013 | 0.7182 | 0.7248 | +0.0066 | 0.0007 | 0.0009 | gain |
| H-1 | 2006 | 0.8231 | 0.8221 | -0.0010 | 0.0016 | 0.0051 | within |
| H-1 | 2007 | 0.8248 | 0.8296 | +0.0048 | 0.0021 | 0.0013 | gain |
| H-1 | 2008 | 0.7934 | 0.7961 | +0.0027 | 0.0028 | 0.0020 | within |
| H-1 | 2009 | 0.7903 | 0.7996 | +0.0093 | 0.0026 | 0.0009 | gain |
| H-1 | 2010 | 0.7925 | 0.7966 | +0.0041 | 0.0019 | 0.0014 | gain |
| H-1 | 2011 | 0.7776 | 0.7811 | +0.0035 | 0.0011 | 0.0011 | gain |
| H-1 | 2012 | 0.7668 | 0.7713 | +0.0045 | 0.0008 | 0.0015 | gain |
| H-1 | 2013 | 0.7582 | 0.7636 | +0.0055 | 0.0011 | 0.0004 | gain |

## PR-AUC, cell by cell

| horizon | test year | stored | chosen | better by | spread, stored | spread, chosen | reading |
|---|---|---|---|---|---|---|---|
| D-1 | 2006 | 0.5205 | 0.5459 | +0.0254 | 0.0074 | 0.0063 | gain |
| D-1 | 2007 | 0.6431 | 0.6606 | +0.0175 | 0.0042 | 0.0046 | gain |
| D-1 | 2008 | 0.5179 | 0.5334 | +0.0155 | 0.0028 | 0.0021 | gain |
| D-1 | 2009 | 0.4581 | 0.4709 | +0.0128 | 0.0033 | 0.0045 | gain |
| D-1 | 2010 | 0.4532 | 0.4671 | +0.0139 | 0.0149 | 0.0026 | within |
| D-1 | 2011 | 0.4630 | 0.4711 | +0.0080 | 0.0039 | 0.0015 | gain |
| D-1 | 2012 | 0.4249 | 0.4308 | +0.0059 | 0.0022 | 0.0029 | gain |
| D-1 | 2013 | 0.3529 | 0.3663 | +0.0135 | 0.0013 | 0.0008 | gain |
| H-1 | 2006 | 0.7248 | 0.7210 | -0.0038 | 0.0024 | 0.0067 | loss |
| H-1 | 2007 | 0.7892 | 0.7941 | +0.0049 | 0.0031 | 0.0018 | gain |
| H-1 | 2008 | 0.6586 | 0.6660 | +0.0074 | 0.0039 | 0.0023 | gain |
| H-1 | 2009 | 0.5782 | 0.5955 | +0.0174 | 0.0058 | 0.0008 | gain |
| H-1 | 2010 | 0.6085 | 0.6155 | +0.0071 | 0.0034 | 0.0016 | gain |
| H-1 | 2011 | 0.5987 | 0.6036 | +0.0049 | 0.0023 | 0.0012 | gain |
| H-1 | 2012 | 0.5454 | 0.5526 | +0.0072 | 0.0017 | 0.0015 | gain |
| H-1 | 2013 | 0.4673 | 0.4763 | +0.0090 | 0.0030 | 0.0007 | gain |

## Brier, cell by cell

| horizon | test year | stored | chosen | better by | spread, stored | spread, chosen | reading |
|---|---|---|---|---|---|---|---|
| D-1 | 2006 | 0.1905 | 0.1838 | +0.0067 | 0.0021 | 0.0020 | gain |
| D-1 | 2007 | 0.2061 | 0.2023 | +0.0037 | 0.0020 | 0.0021 | gain |
| D-1 | 2008 | 0.1784 | 0.1765 | +0.0019 | 0.0013 | 0.0004 | gain |
| D-1 | 2009 | 0.1410 | 0.1391 | +0.0018 | 0.0004 | 0.0006 | gain |
| D-1 | 2010 | 0.1598 | 0.1586 | +0.0012 | 0.0022 | 0.0002 | within |
| D-1 | 2011 | 0.1632 | 0.1624 | +0.0008 | 0.0004 | 0.0001 | gain |
| D-1 | 2012 | 0.1499 | 0.1493 | +0.0006 | 0.0003 | 0.0004 | gain |
| D-1 | 2013 | 0.1231 | 0.1220 | +0.0011 | 0.0001 | 0.0001 | gain |
| H-1 | 2006 | 0.1478 | 0.1492 | -0.0013 | 0.0015 | 0.0030 | within |
| H-1 | 2007 | 0.1672 | 0.1657 | +0.0015 | 0.0011 | 0.0019 | gain |
| H-1 | 2008 | 0.1533 | 0.1518 | +0.0015 | 0.0010 | 0.0005 | gain |
| H-1 | 2009 | 0.1242 | 0.1216 | +0.0027 | 0.0010 | 0.0001 | gain |
| H-1 | 2010 | 0.1385 | 0.1375 | +0.0010 | 0.0007 | 0.0004 | gain |
| H-1 | 2011 | 0.1439 | 0.1429 | +0.0010 | 0.0004 | 0.0002 | gain |
| H-1 | 2012 | 0.1353 | 0.1341 | +0.0012 | 0.0003 | 0.0002 | gain |
| H-1 | 2013 | 0.1129 | 0.1118 | +0.0010 | 0.0003 | 0.0001 | gain |

## Log loss, cell by cell

| horizon | test year | stored | chosen | better by | spread, stored | spread, chosen | reading |
|---|---|---|---|---|---|---|---|
| D-1 | 2006 | 0.5627 | 0.5465 | +0.0162 | 0.0059 | 0.0058 | gain |
| D-1 | 2007 | 0.5959 | 0.5869 | +0.0089 | 0.0039 | 0.0045 | gain |
| D-1 | 2008 | 0.5321 | 0.5266 | +0.0055 | 0.0032 | 0.0011 | gain |
| D-1 | 2009 | 0.4453 | 0.4404 | +0.0049 | 0.0008 | 0.0017 | gain |
| D-1 | 2010 | 0.4910 | 0.4884 | +0.0026 | 0.0066 | 0.0006 | within |
| D-1 | 2011 | 0.4997 | 0.4976 | +0.0021 | 0.0010 | 0.0003 | gain |
| D-1 | 2012 | 0.4671 | 0.4653 | +0.0018 | 0.0008 | 0.0012 | gain |
| D-1 | 2013 | 0.4007 | 0.3974 | +0.0033 | 0.0005 | 0.0003 | gain |
| H-1 | 2006 | 0.4542 | 0.4575 | -0.0033 | 0.0035 | 0.0082 | within |
| H-1 | 2007 | 0.4978 | 0.4933 | +0.0046 | 0.0028 | 0.0038 | gain |
| H-1 | 2008 | 0.4684 | 0.4637 | +0.0048 | 0.0028 | 0.0012 | gain |
| H-1 | 2009 | 0.3999 | 0.3923 | +0.0076 | 0.0025 | 0.0005 | gain |
| H-1 | 2010 | 0.4349 | 0.4317 | +0.0033 | 0.0025 | 0.0011 | gain |
| H-1 | 2011 | 0.4495 | 0.4467 | +0.0029 | 0.0010 | 0.0005 | gain |
| H-1 | 2012 | 0.4293 | 0.4255 | +0.0038 | 0.0007 | 0.0006 | gain |
| H-1 | 2013 | 0.3727 | 0.3695 | +0.0032 | 0.0007 | 0.0001 | gain |

## Trees kept and seconds

The smallest and the largest number of trees over the five seeds, and the seconds of the
five fits together.

| horizon | test year | trees, stored | trees, chosen | seconds, stored | seconds, chosen |
|---|---|---|---|---|---|
| D-1 | 2006 | 62 to 75 | 192 to 277 | 39.8 | 86.5 |
| D-1 | 2007 | 45 to 56 | 152 to 205 | 66.7 | 109.3 |
| D-1 | 2008 | 76 to 103 | 571 to 679 | 101.1 | 342.0 |
| D-1 | 2009 | 86 to 138 | 316 to 719 | 144.7 | 341.3 |
| D-1 | 2010 | 70 to 224 | 561 to 1334 | 200.0 | 773.3 |
| D-1 | 2011 | 59 to 90 | 329 to 536 | 159.9 | 515.4 |
| D-1 | 2012 | 143 to 198 | 470 to 908 | 332.4 | 849.1 |
| D-1 | 2013 | 212 to 288 | 716 to 980 | 522.6 | 1271.5 |
| H-1 | 2006 | 58 to 67 | 238 to 367 | 57.3 | 157.6 |
| H-1 | 2007 | 50 to 70 | 239 to 362 | 70.8 | 207.9 |
| H-1 | 2008 | 108 to 136 | 343 to 567 | 119.1 | 353.4 |
| H-1 | 2009 | 142 to 204 | 614 to 1012 | 192.1 | 663.0 |
| H-1 | 2010 | 118 to 188 | 884 to 1249 | 217.1 | 1041.8 |
| H-1 | 2011 | 119 to 194 | 626 to 848 | 257.9 | 1026.3 |
| H-1 | 2012 | 247 to 296 | 960 to 1549 | 483.6 | 1803.3 |
| H-1 | 2013 | 258 to 397 | 991 to 1409 | 648.3 | 1966.8 |

## Gate 0

Seed 0 of the stored setting under this code against the stored run. The difference is
this code minus the stored run.

| horizon | test year | trees, stored run | trees, here | AUC | Brier |
|---|---|---|---|---|---|
| D-1 | 2006 | 64 | 64 | +0.000000 | +0.000000 |
| D-1 | 2007 | 51 | 51 | +0.000000 | +0.000000 |
| D-1 | 2008 | 78 | 78 | +0.000000 | +0.000000 |
| D-1 | 2009 | 94 | 94 | +0.000000 | +0.000000 |
| D-1 | 2010 | 121 | 121 | +0.000000 | +0.000000 |
| D-1 | 2011 | 103 | 81 | -0.000289 | +0.000015 |
| D-1 | 2012 | 258 | 143 | +0.001470 | -0.000434 |
| D-1 | 2013 | 314 | 269 | +0.000421 | -0.000082 |
| H-1 | 2006 | 63 | 62 | -0.000005 | -0.000066 |
| H-1 | 2007 | 50 | 50 | +0.000000 | +0.000000 |
| H-1 | 2008 | 108 | 108 | +0.000000 | +0.000000 |
| H-1 | 2009 | 204 | 204 | +0.000000 | +0.000000 |
| H-1 | 2010 | 150 | 150 | +0.000000 | +0.000000 |
| H-1 | 2011 | 153 | 153 | +0.000000 | +0.000000 |
| H-1 | 2012 | 257 | 257 | +0.000000 | +0.000000 |
| H-1 | 2013 | 365 | 258 | +0.000387 | -0.000134 |

## Conditions

| stage | fits | minutes fitting | minutes with scoring | minutes on the clock |
|---|---|---|---|---|
| search | 296 | 71.7 | 78.5 | 78.6 |
| final | 160 | 252.0 | 263.3 | 263.6 |

- Table `270bb0bb2bff30f81f6011b61b57588b7d2a5d8bb5b7a89336480cf84177f0fb`.
- The running log loss of the stopping rule and that of a plain prediction at the kept round differ by at most 1.8e-08 over all fits.
- python 3.12.13, scikit-learn 1.9.0, xgboost 3.4.1, scipy 1.18.1, numpy 2.5.2, pandas 2.3.3, pyarrow 25.0.1.
- Started 2026-12-24T01:24:51+0100 at commit `d76b392`, load average 2.15.
- Started 2026-12-24T02:46:32+0100 at commit `598bfe1`, load average 2.11.
