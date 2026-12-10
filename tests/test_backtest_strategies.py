
import numpy as np
import pandas as pd
import pytest

from portfolio_lab.backtest_strategies import (
    equal_weight_rule,
    min_variance_rule,
    max_sharpe_rule,
)


@pytest.fixture
def historical_returns():
    rng = np.random.default_rng(42)
    dates = pd.bdate_range("2023-01-01", periods=252)

    return pd.DataFrame(
        {
            "AAA": rng.normal(0.0008, 0.01, 252),
            "BBB": rng.normal(0.0004, 0.015, 252),
            "CCC": rng.normal(0.0006, 0.008, 252),
        },
        index=dates,
    )


@pytest.mark.parametrize(
    "strategy",
    [
        equal_weight_rule,
        min_variance_rule,
        max_sharpe_rule,
    ],
)
def test_strategy_weights_are_valid(strategy, historical_returns):
    weights = strategy(historical_returns)

    assert isinstance(weights, pd.Series)
    assert set(weights.index) == set(historical_returns.columns)
    assert np.isfinite(weights.to_numpy()).all()
    assert (weights >= 0).all()
    assert (weights <= 0.50 + 1e-8).all()
    assert weights.sum() == pytest.approx(1.0)
