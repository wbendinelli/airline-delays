"""Flight-level delay prediction with temporal validation (ADR-0009, ADR-0012).

Five modules, in the order they run:

`dataset`
    One DuckDB scan per staged year that writes `data/derived/ml/`: one row per
    scheduled flight of the replication universe, pre-departure features only.
`split`
    The rolling-origin folds 2006-2013 (the headline) and the fixed
    2002-2010 / 2011 / 2012-2013 split (illustrative).
`train`
    XGBoost `hist` with early stopping on each fold's validation year, for the
    two horizons, day ahead (key D-1) and inbound delay known (key H-1; ADR-0026).
`evaluate`
    AUC, PR-AUC, Brier, the calibration table, the two naive baselines and
    permutation importance.
`leakage`
    The leakage checks and the integrity checks of the table; `tests/test_prediction_leakage.py` runs it on
    the committed fixture.

`run` drives all five and writes `reports/prediction/`.

Three pilots stand beside them. Each is an **[Extension]** with a protocol under
`docs/notes/`, and `run` starts none of them:

`complexity_ladder`
    A simple rule, a linear model, one tree and the stored XGBoost, on the same folds.
`complexity_ladder_diagnostics`
    Why the linear model of that ladder scores close to the boosted trees.
`learner_benchmark`
    XGBoost against other boosting libraries, closed. The other libraries are not
    dependencies of the repository.
"""

from __future__ import annotations

__all__ = [
    "dataset",
    "evaluate",
    "leakage",
    "split",
    "train",
]
