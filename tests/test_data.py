import pandas as pd
import pytest

from portfolio_lab.data import check_prices, load_prices_csv


def make_valid_prices():
    dates = pd.date_range("2024-01-01", periods=3, name="Date")
    return pd.DataFrame(
        {
            "AAA": [100.0, 101.0, 102.0],
            "BBB": [50.0, 51.0, 52.0],
        },
        index=dates,
    )


def test_check_prices_accepts_valid_prices():
    prices = make_valid_prices()

    result = check_prices(prices)

    pd.testing.assert_frame_equal(result, prices)


def test_valid_prices_pass_and_load_from_csv(tmp_path):
    prices = make_valid_prices()
    check_prices(prices)

    csv_path = tmp_path / "prices.csv"
    prices.to_csv(csv_path, index_label="Date")
    loaded = load_prices_csv(csv_path)

    pd.testing.assert_frame_equal(loaded, prices, check_freq=False)


def test_check_prices_rejects_unsorted_dates():
    prices = make_valid_prices().iloc[[1, 0, 2]]

    with pytest.raises(ValueError):
        check_prices(prices)


def test_check_prices_rejects_missing_price():
    prices = make_valid_prices()
    prices.loc[prices.index[0], "AAA"] = float("nan")

    with pytest.raises(ValueError):
        check_prices(prices)


def test_check_prices_rejects_non_positive_price():
    prices = make_valid_prices()
    prices.loc[prices.index[0], "AAA"] = 0.0

    with pytest.raises(ValueError):
        check_prices(prices)


def test_check_prices_rejects_non_date_index():
    prices = make_valid_prices()
    prices.index = [0, 1, 2]

    with pytest.raises(TypeError):
        check_prices(prices)
