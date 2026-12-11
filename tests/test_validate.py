import pandas as pd
import pytest

from portfolio_lab.validate import (
    split_by_date,
    walk_forward_backtest,
    walk_forward_folds,
)


def ten_day_returns():
    """Ten business days of made-up returns, one column."""
    dates = pd.bdate_range("2024-01-01", periods=10)
    return pd.DataFrame({"AAA": [0.01] * 10}, index=dates)


def two_asset_returns(n: int = 12) -> pd.DataFrame:
    """Made-up daily returns for two assets over n business days."""
    dates = pd.bdate_range("2024-01-01", periods=n)
    return pd.DataFrame(
        {"AAA": [0.001, -0.002] * (n // 2), "BBB": [0.002, 0.001] * (n // 2)},
        index=dates,
    )


def equal_rule(history: pd.DataFrame) -> pd.Series:
    """A simple test strategy: equal weights, ignoring the history."""
    return pd.Series(1.0 / history.shape[1], index=history.columns)


def test_split_puts_dates_on_the_right_side():
    returns = ten_day_returns()
    split_day = returns.index[4]

    train, test = split_by_date(returns, split_day)

    assert len(train) == 5
    assert len(test) == 5
    assert train.index.max() == split_day
    assert test.index.min() > split_day


def test_no_test_date_appears_in_training():
    returns = ten_day_returns()
    train, test = split_by_date(returns, returns.index[4])

    assert len(train.index.intersection(test.index)) == 0


def test_split_keeps_every_row():
    returns = ten_day_returns()
    train, test = split_by_date(returns, returns.index[4])

    assert len(train) + len(test) == len(returns)


def test_split_rejects_empty_side():
    returns = ten_day_returns()
    too_early = returns.index[0] - pd.Timedelta(days=30)

    with pytest.raises(ValueError):
        split_by_date(returns, too_early)


def test_folds_step_forward_by_test_days():
    folds = walk_forward_folds(12, train_days=4, test_days=2)

    assert folds == [(0, 4, 6), (2, 6, 8), (4, 8, 10), (6, 10, 12)]


def test_folds_reject_too_little_data():
    with pytest.raises(ValueError):
        walk_forward_folds(5, train_days=4, test_days=2)


def test_each_training_window_ends_before_its_test_block():
    _, fitted = walk_forward_backtest(
        two_asset_returns(12), equal_rule, train_days=4, test_days=2
    )

    assert (fitted["train_end"] < fitted["test_start"]).all()


def test_out_of_sample_days_never_overlap_and_are_complete():
    out, _ = walk_forward_backtest(
        two_asset_returns(12), equal_rule, train_days=4, test_days=2
    )

    assert out.index.is_unique
    assert len(out) == 4 * 2  # four folds, two test days each