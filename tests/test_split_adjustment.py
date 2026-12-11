import pandas as pd

from portfolio_lab.data import correct_known_split_anomalies


def make_split_prices():
    dates = pd.DatetimeIndex(
        ["2019-12-18", "2019-12-19", "2019-12-20", "2019-12-23"],
        name="Date",
    )
    return pd.DataFrame(
        {
            "NIFTYBEES.NS": [129.254, 13.020, 13.034, 129.930],
            "BANKBEES.NS": [328.695, 32.951, 33.091, 330.710],
            "PSUBNKBEES.NS": [27.632, 2.772, 2.830, 27.820],
            "GOLDBEES.NS": [33.596, 0.3355, 0.3365, 33.650],
            "JUNIORBEES.NS": [100.0, 101.0, 102.0, 103.0],
        },
        index=dates,
    )


def test_correct_known_split_anomalies_changes_only_two_dates():
    prices = make_split_prices()
    dates = prices.index
    original = prices.copy()

    corrected = correct_known_split_anomalies(prices)

    expected = prices.copy()
    expected.loc[dates[1:3], "NIFTYBEES.NS"] *= 10
    expected.loc[dates[1:3], "BANKBEES.NS"] *= 10
    expected.loc[dates[1:3], "PSUBNKBEES.NS"] *= 10
    expected.loc[dates[1:3], "GOLDBEES.NS"] *= 100

    pd.testing.assert_frame_equal(corrected, expected)
    pd.testing.assert_frame_equal(prices, original)


def test_correct_known_split_anomalies_is_safe_to_call_twice():
    prices = make_split_prices()

    corrected_once = correct_known_split_anomalies(prices)
    corrected_twice = correct_known_split_anomalies(corrected_once)

    pd.testing.assert_frame_equal(corrected_twice, corrected_once)
