
import numpy as np
import pandas as pd
import pytest

from portfolio_lab.backtest_metrics import calculate_metrics


def test_metrics_for_known_portfolio_values():
    dates = pd.bdate_range("2024-01-01", periods=4)

    result = pd.DataFrame(
        {
            "portfolio_return": [0.10, -0.05, 0.02, 0.03],
            "portfolio_value": [1.10, 1.045, 1.0659, 1.097877],
            "turnover": [1.0, 0.0, 0.2, 0.0],
        },
        index=dates,
    )

    metrics = calculate_metrics(result)

    expected_cagr = result["portfolio_value"].iloc[-1] ** (252 / 4) - 1
    expected_volatility = (
        result["portfolio_return"].std(ddof=1) * np.sqrt(252)
    )
    expected_sharpe = (
        result["portfolio_return"].mean()
        / result["portfolio_return"].std(ddof=1)
        * np.sqrt(252)
    )

    assert metrics["CAGR"] == pytest.approx(expected_cagr)
    assert metrics["Annualized Volatility"] == pytest.approx(
        expected_volatility
    )
    assert metrics["Sharpe Ratio"] == pytest.approx(expected_sharpe)
    assert metrics["Total Turnover"] == pytest.approx(1.2)


def test_metrics_include_initial_capital_in_drawdown():
    dates = pd.bdate_range("2024-01-01", periods=2)

    result = pd.DataFrame(
        {
            "portfolio_return": [-0.10, 0.05],
            "portfolio_value": [0.90, 0.945],
            "turnover": [1.0, 0.0],
        },
        index=dates,
    )

    metrics = calculate_metrics(result)

    assert metrics["Maximum Drawdown"] == pytest.approx(-0.10)
