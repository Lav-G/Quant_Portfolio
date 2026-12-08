import numpy as np
import pandas as pd
import pytest

from portfolio_lab.risk import (
    drawdown_series,
    expected_shortfall,
    historical_var,
    max_drawdown,
)


def make_normal_returns():
    """Create reproducible daily returns with a known 2% volatility."""
    rng = np.random.default_rng(2026)
    values = rng.normal(loc=0.0, scale=0.02, size=200_000)
    return pd.DataFrame({"ETF": values})


def test_historical_var_matches_normal_5_percent_theory():
    returns = make_normal_returns()

    var = historical_var(returns, confidence=0.95)

    # For normal returns, 95% VaR is about 1.645 standard deviations.
    expected_var = 1.645 * 0.02
    assert var["ETF"] == pytest.approx(expected_var, abs=0.0005)
    assert var["ETF"] > 0


def test_expected_shortfall_is_not_smaller_than_var():
    returns = make_normal_returns()

    var = historical_var(returns, confidence=0.95)
    es = expected_shortfall(returns, confidence=0.95)

    assert es["ETF"] >= var["ETF"]
    assert es["ETF"] > 0


def test_one_percent_tail_risk_is_larger_than_five_percent_tail_risk():
    returns = make_normal_returns()

    var_95 = historical_var(returns, confidence=0.95)
    es_95 = expected_shortfall(returns, confidence=0.95)
    var_99 = historical_var(returns, confidence=0.99)
    es_99 = expected_shortfall(returns, confidence=0.99)

    assert var_99["ETF"] > var_95["ETF"]
    assert es_99["ETF"] > es_95["ETF"]


@pytest.mark.parametrize("confidence", [0.0, 1.0, -0.1, 1.1])
def test_var_rejects_invalid_confidence(confidence):
    returns = make_normal_returns()

    with pytest.raises(ValueError):
        historical_var(returns, confidence=confidence)


def test_max_drawdown_matches_hand_calculation():
    dates = pd.bdate_range("2024-01-01", periods=4, name="Date")
    prices = pd.DataFrame(
        {"ETF": [100.0, 120.0, 90.0, 110.0]},
        index=dates,
    )

    result = max_drawdown(prices)

    assert result["ETF"] == pytest.approx(90.0 / 120.0 - 1.0)


def test_drawdown_series_never_goes_above_zero():
    dates = pd.bdate_range("2024-01-01", periods=4, name="Date")
    prices = pd.DataFrame(
        {"ETF": [100.0, 120.0, 90.0, 125.0]},
        index=dates,
    )

    result = drawdown_series(prices)

    assert (result <= 0).all().all()
    assert result["ETF"].iloc[-1] == pytest.approx(0.0)
