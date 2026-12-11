
"""Time-based splits and continuous walk-forward validation."""

import numpy as np
import pandas as pd

from portfolio_lab.backtest import run_backtest


def split_by_date(
    returns: pd.DataFrame,
    split_date,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split returns chronologically into training and testing periods."""
    split = pd.Timestamp(split_date)

    train = returns.loc[returns.index <= split]
    test = returns.loc[returns.index > split]

    if train.empty or test.empty:
        raise ValueError(
            f"Split date {split.date()} leaves an empty side. "
            "Choose a date inside the data range."
        )

    return train, test


def walk_forward_folds(
    n_rows: int,
    train_days: int,
    test_days: int,
) -> list[tuple[int, int, int]]:
    """Generate rolling folds as (train_start, test_start, test_end).

    Training rows are [train_start, test_start).
    Test rows are [test_start, test_end).
    Test blocks do not overlap.
    """
    if train_days < 1 or test_days < 1:
        raise ValueError("train_days and test_days must be at least 1.")

    folds = []
    start = 0

    while start + train_days + test_days <= n_rows:
        split = start + train_days
        end = split + test_days

        folds.append((start, split, end))
        start += test_days

    if not folds:
        raise ValueError(
            "Not enough rows for even one training and test block."
        )

    return folds


def walk_forward_backtest(
    log_rets: pd.DataFrame,
    weight_fn,
    train_days: int,
    test_days: int,
    cost_bps: float = 0.0,
):
    """Run rolling walk-forward folds as one continuous portfolio account.

    Each fold fits its strategy on its own trailing training window.
    Portfolio holdings and NAV carry across fold boundaries.
    """
    if not isinstance(log_rets, pd.DataFrame):
        raise TypeError("log_rets must be a pandas DataFrame.")

    if not isinstance(log_rets.index, pd.DatetimeIndex):
        raise TypeError("log_rets must have a DatetimeIndex.")

    if not log_rets.index.is_unique:
        raise ValueError("Return dates must be unique.")

    if not log_rets.index.is_monotonic_increasing:
        raise ValueError("Return dates must be sorted in increasing order.")

    if not callable(weight_fn):
        raise TypeError("weight_fn must be callable.")

    folds = walk_forward_folds(
        len(log_rets),
        train_days,
        test_days,
    )

    out_pieces = []
    weight_rows = []

    carried_weights = None
    carried_value = 1.0

    for start, split, end in folds:
        train = log_rets.iloc[start:split]

        # Include the training history so the backtest engine can calculate
        # its initial lookback without using future observations.
        block = log_rets.iloc[start:end]

        fold_result = run_backtest(
            block,
            weight_fn,
            lookback=train_days,
            rebalance_every=test_days,
            cost_bps=cost_bps,
            initial_weights=carried_weights,
            initial_value=carried_value,
        )

        out_pieces.append(fold_result)

        # Carry the ending portfolio state into the next fold.
        carried_weights = pd.Series(
            fold_result.attrs["ending_weights"],
            index=log_rets.columns,
        )
        carried_value = fold_result.attrs["ending_value"]

        # Remove attributes before concatenation; pandas may compare attrs.
        fold_result.attrs = {}

        # Record the weights fitted from this fold's training data.
        fitted = weight_fn(train)

        if isinstance(fitted, pd.Series):
            if not fitted.index.is_unique:
                raise ValueError("Weight labels must be unique.")

            if set(fitted.index) != set(log_rets.columns):
                raise ValueError(
                    "Fitted weights must match the return columns."
                )

            fitted = fitted.reindex(log_rets.columns).to_numpy(
                dtype=float
            )
        else:
            fitted = np.asarray(fitted, dtype=float)

        if fitted.ndim != 1 or len(fitted) != len(log_rets.columns):
            raise ValueError("Fitted weights have an invalid shape.")

        if not np.isfinite(fitted).all():
            raise ValueError("Fitted weights must be finite.")

        row = {
            "train_start": train.index[0],
            "train_end": train.index[-1],
            "test_start": log_rets.index[split],
            "test_end": log_rets.index[end - 1],
        }

        row.update(dict(zip(log_rets.columns, fitted)))
        weight_rows.append(row)

    out_of_sample = pd.concat(out_pieces)

    if not out_of_sample.index.is_unique:
        raise RuntimeError(
            "Walk-forward test blocks unexpectedly overlap."
        )

    return out_of_sample, pd.DataFrame(weight_rows)
