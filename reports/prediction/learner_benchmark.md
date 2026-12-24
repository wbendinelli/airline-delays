# Other learners under the same rolling origin: the readings

**[Extension]** A pilot on the flight-level predictor. The protocol is the note of
2026-12-23 under `docs/notes/`. This page is written by
`src/airline_delays/prediction/learner_benchmark.py` from the file that keeps each fit.

## Outcome

Gate 0 did not pass. Nothing else runs, and no comparison is read: the differences are reported as they are.

## Gate 0: the stored run is reproduced

Gate 0 does not pass. Tolerances: 0.002 in AUC and 0.001 in the Brier score.

| fold | horizon | AUC | stored | difference | Brier | stored | difference | reading |
|---|---|---|---|---|---|---|---|---|
| `rolling_2006` | D-1 | 0.730562 | 0.727586 | 0.002976 | 0.189600 | 0.190574 | -0.000974 | does not pass |
| `rolling_2006` | H-1 | 0.820415 | 0.820917 | -0.000502 | 0.149034 | 0.148331 | 0.000702 | passes |
| `rolling_2013` | D-1 | 0.714662 | 0.714927 | -0.000265 | 0.123524 | 0.123564 | -0.000040 | passes |
| `rolling_2013` | H-1 | 0.756330 | 0.756774 | -0.000445 | 0.113188 | 0.113164 | 0.000024 | passes |

## Scores

Mean over the seeds, with the smallest and the largest. Trees for the three tree
learners, epochs for TabM.

| fold | horizon | learner | seeds | AUC | PR-AUC | Brier | seconds per fit | kept |
|---|---|---|---|---|---|---|---|---|
| `rolling_2006` | D-1 | XGBoost | 1 | 0.730562 (0.730562 to 0.730562) | 0.522407 (0.522407 to 0.522407) | 0.189600 (0.189600 to 0.189600) | 11.7 (11.7 to 11.7) | 45.0 (45.0 to 45.0) |
| `rolling_2006` | D-1 | LightGBM | 0 | n/a | n/a | n/a | n/a | n/a |
| `rolling_2006` | D-1 | CatBoost | 0 | n/a | n/a | n/a | n/a | n/a |
| `rolling_2006` | D-1 | TabM | 0 | n/a | n/a | n/a | n/a | n/a |
| `rolling_2006` | H-1 | XGBoost | 1 | 0.820415 (0.820415 to 0.820415) | 0.721121 (0.721121 to 0.721121) | 0.149034 (0.149034 to 0.149034) | 14.7 (14.7 to 14.7) | 81.0 (81.0 to 81.0) |
| `rolling_2006` | H-1 | LightGBM | 0 | n/a | n/a | n/a | n/a | n/a |
| `rolling_2006` | H-1 | CatBoost | 0 | n/a | n/a | n/a | n/a | n/a |
| `rolling_2006` | H-1 | TabM | 0 | n/a | n/a | n/a | n/a | n/a |
| `rolling_2013` | D-1 | XGBoost | 1 | 0.714662 (0.714662 to 0.714662) | 0.349918 (0.349918 to 0.349918) | 0.123524 (0.123524 to 0.123524) | 113.1 (113.1 to 113.1) | 296.0 (296.0 to 296.0) |
| `rolling_2013` | D-1 | LightGBM | 0 | n/a | n/a | n/a | n/a | n/a |
| `rolling_2013` | D-1 | CatBoost | 0 | n/a | n/a | n/a | n/a | n/a |
| `rolling_2013` | D-1 | TabM | 0 | n/a | n/a | n/a | n/a | n/a |
| `rolling_2013` | H-1 | XGBoost | 1 | 0.756330 (0.756330 to 0.756330) | 0.464317 (0.464317 to 0.464317) | 0.113188 (0.113188 to 0.113188) | 174.7 (174.7 to 174.7) | 388.0 (388.0 to 388.0) |
| `rolling_2013` | H-1 | LightGBM | 0 | n/a | n/a | n/a | n/a | n/a |
| `rolling_2013` | H-1 | CatBoost | 0 | n/a | n/a | n/a | n/a | n/a |
| `rolling_2013` | H-1 | TabM | 0 | n/a | n/a | n/a | n/a | n/a |

## Gate 1: better than the reference by more than its own spread

Not read. Gate 0 did not pass, so no candidate is compared with the reference.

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

## Where the protocol needed a reading

- TabM, architecture. The README's section on the default model builds it without embeddings of the numeric features, and that is the model fitted. The same README says that embeddings usually do better.
- TabM, gradient clipping. The example notebook names a clipping norm of 1.0, but calls it before the backward pass, where there is no gradient to clip, and the README's default optimiser does not mention it. No clipping is applied.
- TabM, missing values. The library takes none and the protocol does not say. A missing numeric value becomes the mean of the training years, zero after standardising, with no indicator column, so the feature list stays that of the reference. A missing category is a level of its own.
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

- `gate0`, started 2026-12-23T05:53:39+0100, commit `4716598`: 10,200,560 rows in `../airline-delays/data/derived/ml` (built 2026-12-23T04:10:07+00:00); 8 threads; macOS-27.4-arm64-arm-64bit; python 3.12.13, xgboost 3.4.1, lightgbm 4.7.0, catboost 1.2.10, tabm 0.0.3, torch 2.16.0, numpy 2.5.2, pandas 2.3.3, scikit-learn 1.9.0, pyarrow 25.0.1.
