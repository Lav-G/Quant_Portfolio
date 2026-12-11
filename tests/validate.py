"""Validation tools: time-based splits and walk-forward tests."""

import numpy as np
import pandas as pd

from portfolio_lab.backtest import run_backtest


def split_by_date(returns: pd.DataFrame, split_date) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split returns into training (up to and including split_date) and test (after it).

    Dates are split by time only. Random splits are never used, because they would
    let future data shape the training set.
    """
    split = pd.Timestamp(split_date)
    train = returns.loc[returns.index <= split]
    test = returns.loc[returns.index > split]

    if train.empty or test.empty:
        raise ValueError(
            f"Split date {split.date()} leaves an empty side. "
            "Choose a date inside the data range."
        )

    return train, test


def walk_forward_folds(n_rows: int, train_days: int, test_days: int) -> list[tuple[int, int, int]]:
    """Positions of each fold as (train_start, test_start, test_end).

    Training rows are [train_start, test_start). Test rows are [test_start, test_end).
    The window moves forward by test_days, so test blocks never overlap.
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
        raise ValueError("Not enough rows for even one training and test block.")

    return folds


def walk_forward_backtest(log_rets, weight_fn, train_days, test_days, cost_bps=0.0):
    """Rolling walk-forward test.

    For each fold, fit the weights on the training window only, trade the next
    test block with them, then move forward by test_days.

    Returns two tables, kept separate:
        out_of_sample: one row per test day, joined across all folds.
        fitted_weights: one row per fold, with the in-sample weights and fold dates.
    """
    out_pieces = []
    weight_rows = []

    for start, split, end in walk_forward_folds(len(log_rets), train_days, test_days):
        train = log_rets.iloc[start:split]
        block = log_rets.iloc[start:end]

        # run_backtest uses only the first train_days rows of the block as history,
        # so the test days never influence the weights traded on them.
        fold_result = run_backtest(
            block,
            weight_fn,
            lookback=train_days,
            rebalance_every=test_days,
            cost_bps=cost_bps,
        )
        out_pieces.append(fold_result)

        # In-sample: the weights fitted on the training window.
        fitted = np.asarray(weight_fn(train), dtype=float)
        row = {
            "train_start": train.index[0],
            "train_end": train.index[-1],
            "test_start": log_rets.index[split],
            "test_end": log_rets.index[end - 1],
        }
        row.update(dict(zip(log_rets.columns, fitted)))
        weight_rows.append(row)

    out_of_sample = pd.concat(out_pieces)

    # Each fold starts from cash, so run_backtest restarts the value at 1 every fold.
    # Chain the daily returns so the value carries forward across folds.
    out_of_sample["portfolio_value"] = (1.0 + out_of_sample["portfolio_return"]).cumprod()

    return out_of_sample, pd.DataFrame(weight_rows)