import numpy as np
import pandas as pd
import pytest

from portfolio_lab.data import make_synthetic_prices
from portfolio_lab.returns import (
    annualized_mean,
    annualized_vol,
    growth_index,
    log_returns,
    simple_returns,
    summary_table,
)


def hand_prices():
    """Prices 100 -> 110 -> 99. The expected answers are worked out by hand in the tests."""
    dates = pd.bdate_range("2024-01-01", periods=3)
    return pd.DataFrame({"AAA": [100.0, 110.0, 99.0]}, index=dates)


def test_log_returns_match_hand_calculation():
    result = log_returns(hand_prices())

    assert len(result) == 2
    assert result["AAA"].iloc[0] == pytest.approx(np.log(1.1))
    assert result["AAA"].iloc[1] == pytest.approx(np.log(0.9))


def test_log_returns_sum_equals_log_of_total_change():
    result = log_returns(hand_prices())

    assert result["AAA"].sum() == pytest.approx(np.log(0.99))


def test_log_returns_rejects_zero_price():
    prices = hand_prices()
    prices.iloc[1, 0] = 0.0

    with pytest.raises(ValueError):
        log_returns(prices)


def test_simple_returns_match_hand_calculation():
    simple = simple_returns(log_returns(hand_prices()))

    assert simple["AAA"].iloc[0] == pytest.approx(0.10)
    assert simple["AAA"].iloc[1] == pytest.approx(-0.10)


def test_compounding_simple_returns_recovers_final_price():
    simple = simple_returns(log_returns(hand_prices()))

    final = 100.0 * (1 + simple["AAA"]).prod()

    assert final == pytest.approx(99.0)


def test_annualized_mean_scales_by_252():
    dates = pd.bdate_range("2024-01-01", periods=10)
    constant = pd.DataFrame({"AAA": [0.001] * 10}, index=dates)

    assert annualized_mean(constant)["AAA"] == pytest.approx(0.252)


def test_annualized_vol_uses_square_root_of_252():
    dates = pd.bdate_range("2024-01-01", periods=2)
    alternating = pd.DataFrame({"AAA": [0.01, -0.01]}, index=dates)

    # Two values of +/-0.01 have sample standard deviation sqrt(0.0002).
    expected = 0.01 * np.sqrt(2) * np.sqrt(252)
    assert annualized_vol(alternating)["AAA"] == pytest.approx(expected)


def test_growth_index_matches_final_price_ratio():
    growth = growth_index(log_returns(hand_prices()))

    assert growth["AAA"].iloc[-1] == pytest.approx(0.99)


def test_summary_table_has_one_row_per_asset():
    prices = make_synthetic_prices(n_days=300, n_assets=4, seed=42)
    table = summary_table(log_returns(prices))

    assert len(table) == 4
    assert list(table.columns) == ["annual_mean", "annual_vol"]


def test_correlation_matrix_has_unit_diagonal_and_is_symmetric():
    prices = make_synthetic_prices(n_days=500, n_assets=4, seed=42)
    corr = log_returns(prices).corr().to_numpy()

    assert np.allclose(np.diag(corr), 1.0)
    assert np.allclose(corr, corr.T)