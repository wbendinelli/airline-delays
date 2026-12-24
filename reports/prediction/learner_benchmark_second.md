# Other learners under the same rolling origin: the readings of the second protocol

**[Extension]** A pilot on the flight-level predictor. The protocol is
`docs/notes/learners-second-protocol-2026-12-23.md`. This page is written by
`src/airline_delays/prediction/learner_benchmark.py` from the file that keeps each fit.

## Outcome

The grid is not complete. No candidate has passed so far, and no outcome is read.

## Gate 0: the stored run is reproduced

Gate 0 passes. The rule is exact equality with the stored run in
every value, to the last digit. The best round counts from zero.

| fold | horizon | value | here | stored | reading |
|---|---|---|---|---|---|
| `rolling_2006` | D-1 | AUC | 0.7292478836826837 | 0.7292478836826837 | equal |
| `rolling_2006` | D-1 | Brier | 0.1897585153902724 | 0.1897585153902724 | equal |
| `rolling_2006` | D-1 | best round | 63 | 63 | equal |
| `rolling_2006` | H-1 | AUC | 0.8238364616929549 | 0.8238364616929549 | equal |
| `rolling_2006` | H-1 | Brier | 0.14731717183420867 | 0.14731717183420867 | equal |
| `rolling_2006` | H-1 | best round | 62 | 62 | equal |
| `rolling_2013` | D-1 | AUC | 0.7175468216699793 | 0.7175468216699793 | equal |
| `rolling_2013` | D-1 | Brier | 0.12329555882575972 | 0.12329555882575972 | equal |
| `rolling_2013` | D-1 | best round | 313 | 313 | equal |
| `rolling_2013` | H-1 | AUC | 0.7577630758757992 | 0.7577630758757992 | equal |
| `rolling_2013` | H-1 | Brier | 0.11284977593342987 | 0.11284977593342987 | equal |
| `rolling_2013` | H-1 | best round | 364 | 364 | equal |

## Scores

Mean over the seeds, with the smallest and the largest. Trees for the three tree
learners, epochs for TabM.

| fold | horizon | learner | seeds | AUC | PR-AUC | Brier | seconds per fit | kept |
|---|---|---|---|---|---|---|---|---|
| `rolling_2006` | D-1 | XGBoost | 5 | 0.727281 (0.723035 to 0.730254) | 0.519549 (0.514921 to 0.525555) | 0.190673 (0.189410 to 0.191737) | 17.2 (12.6 to 20.4) | 72.4 (62.0 to 87.0) |
| `rolling_2006` | D-1 | LightGBM | 5 | 0.731912 (0.730169 to 0.733648) | 0.526016 (0.523271 to 0.528676) | 0.189877 (0.189026 to 0.191243) | 6.5 (6.3 to 6.8) | 52.4 (45.0 to 58.0) |
| `rolling_2006` | D-1 | CatBoost | 5 | 0.722349 (0.704907 to 0.736024) | 0.524295 (0.505949 to 0.537687) | 0.188149 (0.185405 to 0.193118) | 127.8 (83.7 to 201.0) | 155.0 (91.0 to 253.0) |
| `rolling_2006` | D-1 | TabM | 0 | n/a | n/a | n/a | n/a | n/a |
| `rolling_2006` | H-1 | XGBoost | 5 | 0.822396 (0.820854 to 0.823836) | 0.723708 (0.721350 to 0.725991) | 0.148265 (0.147317 to 0.149186) | 18.2 (12.4 to 21.1) | 69.0 (63.0 to 84.0) |
| `rolling_2006` | H-1 | LightGBM | 5 | 0.822397 (0.818835 to 0.825350) | 0.723709 (0.719750 to 0.727326) | 0.148986 (0.147686 to 0.150673) | 8.1 (6.9 to 9.9) | 77.4 (52.0 to 111.0) |
| `rolling_2006` | H-1 | CatBoost | 5 | 0.814139 (0.811635 to 0.817090) | 0.715751 (0.712466 to 0.718163) | 0.150153 (0.148970 to 0.152043) | 261.0 (218.9 to 303.7) | 343.4 (304.0 to 396.0) |
| `rolling_2006` | H-1 | TabM | 0 | n/a | n/a | n/a | n/a | n/a |
| `rolling_2013` | D-1 | XGBoost | 5 | 0.717846 (0.716866 to 0.718666) | 0.351794 (0.348897 to 0.353514) | 0.123203 (0.123080 to 0.123436) | 196.1 (110.7 to 422.2) | 285.8 (212.0 to 372.0) |
| `rolling_2013` | D-1 | LightGBM | 5 | 0.719458 (0.719019 to 0.719987) | 0.358958 (0.356972 to 0.360236) | 0.122673 (0.122572 to 0.122835) | 68.3 (53.6 to 81.4) | 319.2 (230.0 to 404.0) |
| `rolling_2013` | D-1 | CatBoost | 3 | 0.719590 (0.718341 to 0.720883) | 0.358691 (0.355296 to 0.360894) | 0.122760 (0.122507 to 0.122992) | 1676.0 (1373.6 to 1883.8) | 438.7 (411.0 to 465.0) |
| `rolling_2013` | D-1 | TabM | 0 | n/a | n/a | n/a | n/a | n/a |
| `rolling_2013` | H-1 | XGBoost | 5 | 0.758080 (0.757513 to 0.758569) | 0.466801 (0.465814 to 0.467455) | 0.112910 (0.112845 to 0.113025) | 216.4 (177.0 to 236.5) | 378.2 (353.0 to 397.0) |
| `rolling_2013` | H-1 | LightGBM | 5 | 0.759885 (0.758987 to 0.761285) | 0.472168 (0.470858 to 0.474498) | 0.112325 (0.112110 to 0.112464) | 94.6 (80.3 to 105.0) | 472.8 (386.0 to 527.0) |
| `rolling_2013` | H-1 | CatBoost | 0 | n/a | n/a | n/a | n/a | n/a |
| `rolling_2013` | H-1 | TabM | 0 | n/a | n/a | n/a | n/a | n/a |

## Gate 1: better than the reference by more than its own spread

A gain is positive when the candidate is better. A cell passes when both gains are
larger than XGBoost's spread over its five seeds.

| candidate | fold | horizon | seeds | AUC gain | AUC spread | Brier gain | Brier spread | reading |
|---|---|---|---|---|---|---|---|---|
| LightGBM | `rolling_2006` | D-1 | 5 | 0.004630 | 0.007219 | 0.000796 | 0.002327 | does not pass |
| LightGBM | `rolling_2006` | H-1 | 5 | 0.000001 | 0.002982 | -0.000721 | 0.001869 | does not pass |
| LightGBM | `rolling_2013` | D-1 | 5 | 0.001611 | 0.001800 | 0.000530 | 0.000355 | does not pass |
| LightGBM | `rolling_2013` | H-1 | 5 | 0.001806 | 0.001057 | 0.000585 | 0.000180 | passes |
| CatBoost | `rolling_2006` | D-1 | 5 | -0.004933 | 0.007219 | 0.002524 | 0.002327 | does not pass |
| CatBoost | `rolling_2006` | H-1 | 5 | -0.008257 | 0.002982 | -0.001888 | 0.001869 | does not pass |

- LightGBM does not pass.
- CatBoost: no reading of gate 1, 2 of 4 cells complete.
  - Missing, rolling_2013 D-1: 3 of 5 seeds.
  - Missing, rolling_2013 H-1: 0 of 5 seeds.
- TabM: not fitted.
  - Missing, rolling_2006 D-1: seed 0 was not completed.
  - Missing, rolling_2006 H-1: seed 0 was not completed.
  - Missing, rolling_2013 D-1: seed 0 was not completed.
  - Missing, rolling_2013 H-1: seed 0 was not completed.

## Settings

| control | XGBoost | LightGBM | CatBoost | note |
|---|---|---|---|---|
| loss and stopping metric | `objective=binary:logistic`, `eval_metric=logloss` | `objective=binary`, `metric=binary_logloss` | `loss_function=Logloss`, `eval_metric=Logloss` |  |
| trees, at most | `n_estimators=1200` | `num_iterations=1200` | `iterations=1200` |  |
| rounds without improvement | `early_stopping_rounds=40` | `early_stopping_round=40` | `early_stopping_rounds=40` |  |
| learning rate | `learning_rate=0.08` | `learning_rate=0.08` | `learning_rate=0.08` |  |
| depth | `max_depth=7` | `max_depth=7`, `num_leaves=127` | `depth=7` | XGBoost grows level by level, LightGBM leaf by leaf, CatBoost symmetric trees. |
| row sampling per tree | `subsample=0.8` | `bagging_fraction=0.8`, `bagging_freq=1` | `bootstrap_type=Bernoulli`, `subsample=0.8`, `sampling_frequency=PerTree` | LightGBM samples only if bagging_freq is above 0. CatBoost's default on a CPU is MVS at each level. |
| column sampling per tree | `colsample_bytree=0.8` | `feature_fraction=0.8` | `rsm=0.8` | CatBoost has no control per tree: rsm samples at each level. |
| L2 penalty | `reg_lambda=1.0` | `lambda_l2=1.0` | `l2_leaf_reg=1.0` | LightGBM adds cat_l2, default 10, on categorical splits. |
| minimum child weight | `min_child_weight=20.0` | `min_sum_hessian_in_leaf=20.0` | default | No counterpart in CatBoost: min_data_in_leaf counts rows, default 1, and applies to other growing policies only. LightGBM also keeps min_data_in_leaf, default 20. |
| bins | `max_bin=128` | `max_bin=128` | `border_count=127` | CatBoost counts borders, one fewer than bins. |
| categories | `enable_categorical=True`, `max_cat_to_onehot=4` | default | default | Each library's own handling at its defaults: LightGBM splits on sets of levels of the pandas category (max_cat_to_onehot 4, cat_smooth 10); CatBoost uses target statistics (one_hot_max_size 2). |
| tree builder | `tree_method=hist` | default | default | Both candidates build on binned features by default. |

TabM, as the documentation of version 0.0.3 gives it: `constructor=TabM.make(n_num_features, cat_cardinalities, d_out=1)`, `arch_type=tabm`, `k=32`, `n_blocks=3`, `d_block=512`, `dropout=0.1`, `activation=ReLU`, `start_scaling_init=random-signs`, `num_embeddings=None`, `categorical_features=one-hot, inside the model`; `class=torch.optim.AdamW`, `lr=0.002`, `weight_decay=0.0003`. The protocol sets `batch_size=4096`, `max_epochs=30`, `patience=3`, a cap of 75 minutes for one fit and of 4 hours for all.

## How the settings were read

- TabM, architecture. The README's section on the default model builds it without embeddings of the numeric features, and that is the model fitted. The same README says that embeddings usually do better.
- TabM, gradient clipping. The example notebook names a clipping norm of 1.0, but calls it before the backward pass, where there is no gradient to clip, and the README's default optimiser does not mention it. No clipping is applied.
- TabM, missing values. The library takes none. A missing numeric value becomes the mean of the training years, zero after standardising, with no indicator column, so the feature list stays that of the reference. A missing category is a level of its own.
- TabM, numeric features. Every feature that the predictor does not declare categorical is standardised, the 0/1 flags included.
- TabM, budget. A fit that starts before the four hours are used may run to its own cap of 75 minutes, so the total can pass four hours by at most one fit. The hours count reading, preparing, training and scoring. The cap of one fit counts training and the validation passes that choose the epoch. A capped fit that was scored counts as a completed seed.
- TabM, cap inside an epoch. The epoch under way is dropped, and the fit is scored at the best epoch that finished. A fit that reaches the cap before its first epoch ends has no epoch to score and does not count as completed.
- CatBoost, column sampling. The library samples columns at each level of a tree and has no control per tree; `rsm` is set to 0.8 as the nearest control.
- CatBoost, minimum child weight. The library has no control on the sum of the Hessian, and its minimum row count does not apply to symmetric trees. It stays at the default.
- CatBoost, bins. `border_count` counts borders, and 128 bins have 127 borders.
- Categorical handling. The protocol gives categories to each library's own handling, so the reference's one-hot threshold is not copied. LightGBM's default has the same value, 4; CatBoost's is 2.
- Threads. The stored run does not record its thread count. Eight is the default of the code that wrote it.
- Seconds. The time of a fit covers the learner's own data preparation (binning, target statistics, standardising) and training, as the predictor's own timer does. It excludes reading the table and scoring the test year. Each fit runs in a process of its own.

## Conditions

- `gate0`, started 2026-12-23T18:09:22+0100, commit `89742c2`: 10,177,300 rows, digest `270bb0bb2bff30f81f6011b61b57588b7d2a5d8bb5b7a89336480cf84177f0fb` (built 2026-12-23T16:58:57+00:00); 8 threads; load average 1.71 at the start; macOS-27.4-arm64-arm-64bit; python 3.12.13, xgboost 3.4.1, lightgbm 4.7.0, catboost 1.2.10, tabm 0.0.3, torch 2.16.0, numpy 2.5.2, pandas 2.3.3, scikit-learn 1.9.0, pyarrow 25.0.1.
- `grid`, started 2026-12-23T18:15:10+0100, commit `89742c2`: 10,177,300 rows, digest `270bb0bb2bff30f81f6011b61b57588b7d2a5d8bb5b7a89336480cf84177f0fb` (built 2026-12-23T16:58:57+00:00); 8 threads; load average 6.92 at the start; macOS-27.4-arm64-arm-64bit; python 3.12.13, xgboost 3.4.1, lightgbm 4.7.0, catboost 1.2.10, tabm 0.0.3, torch 2.16.0, numpy 2.5.2, pandas 2.3.3, scikit-learn 1.9.0, pyarrow 25.0.1.
