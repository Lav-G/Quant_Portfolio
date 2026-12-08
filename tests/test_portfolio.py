import numpy as np
import pandas as pd
import pytest

from portfolio_lab.portfolio import portfolio_vol, risk_contributions


def make_two_asset_covariance():
    return pd.DataFrame(
        [
            [0.04, 0.01],
            [0.01, 0.09],
        ],
        index=["AAA", "BBB"],
        columns=["AAA", "BBB"],
    )


def make_equal_weights():
    return pd.Series(
        [0.5, 0.5],
        index=["AAA", "BBB"],
    )


def test_portfolio_vol_matches_hand_calculation():
    covariance = make_two_asset_covariance()
    weights = make_equal_weights()

    # Variance = .5²*.04 + 2*.5*.5*.01 + .5²*.09 = .0375.
    expected_volatility = np.sqrt(0.0375)

    result = portfolio_vol(weights, covariance)

    assert result == pytest.approx(expected_volatility)


def test_risk_contributions_match_hand_calculation_and_sum_to_volatility():
    covariance = make_two_asset_covariance()
    weights = make_equal_weights()
    expected_volatility = np.sqrt(0.0375)

    contributions = risk_contributions(weights, covariance)

    expected_aaa = 0.0125 / expected_volatility
    expected_bbb = 0.0250 / expected_volatility

    assert contributions["AAA"] == pytest.approx(expected_aaa)
    assert contributions["BBB"] == pytest.approx(expected_bbb)
    assert contributions.sum() == pytest.approx(expected_volatility)
    assert contributions.sum() == pytest.approx(
        portfolio_vol(weights, covariance)
    )