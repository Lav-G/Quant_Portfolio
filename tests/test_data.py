import numpy as np
import pandas as pd
import pytest

from portfolio_lab.data import (
    build_covariance,
    check_prices,
    load_prices_csv,
    make_synthetic_prices,
)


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


def test_load_prices_csv_sorts_dates(tmp_path):
    prices = make_valid_prices().iloc[[1, 0, 2]]

    csv_path = tmp_path / "unsorted_prices.csv"
    prices.to_csv(csv_path, index_label="Date")
    loaded = load_prices_csv(csv_path)

    pd.testing.assert_frame_equal(
        loaded,
        make_valid_prices(),
        check_freq=False,
    )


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


def test_check_prices_rejects_text_price():
    prices = make_valid_prices()
    prices["AAA"] = prices["AAA"].astype(object)
    prices.loc[prices.index[0], "AAA"] = "not a price"

    with pytest.raises(ValueError):
        check_prices(prices)


def test_build_covariance_has_expected_off_diagonal_entries():
    volatilities = np.array([0.01, 0.02])

    covariance = build_covariance(
        volatilities,
        correlation=0.3,
    )

    assert covariance[0, 1] == pytest.approx(0.00006, abs=1e-12)
    assert covariance[1, 0] == pytest.approx(0.00006, abs=1e-12)


def test_synthetic_prices_same_seed_gives_same_output():
    first = make_synthetic_prices(n_days=30, n_assets=3, seed=42)
    second = make_synthetic_prices(n_days=30, n_assets=3, seed=42)

    pd.testing.assert_frame_equal(first, second)


def test_synthetic_prices_different_seeds_give_different_output():
    first = make_synthetic_prices(n_days=30, n_assets=3, seed=42)
    second = make_synthetic_prices(n_days=30, n_assets=3, seed=7)

    assert not first.equals(second)


def test_synthetic_prices_has_requested_shape():
    prices = make_synthetic_prices(n_days=30, n_assets=4, seed=42)

    assert prices.shape == (30, 4)


def test_synthetic_prices_uses_business_day_index():
    prices = make_synthetic_prices(
        n_days=30,
        n_assets=3,
        seed=42,
        start="2020-01-01",
    )
    expected_dates = pd.bdate_range("2020-01-01", periods=30)

    assert isinstance(prices.index, pd.DatetimeIndex)
    assert prices.index.equals(expected_dates)


def test_synthetic_prices_are_positive():
    prices = make_synthetic_prices(n_days=30, n_assets=3, seed=42)

    assert (prices > 0).all().all()


def test_synthetic_prices_pass_price_validation():
    prices = make_synthetic_prices(n_days=30, n_assets=3, seed=42)

    check_prices(prices)


def test_synthetic_return_correlation_is_close_to_target():
    prices = make_synthetic_prices(n_days=10_000, n_assets=2, seed=42)
    log_returns = np.log(prices).diff().dropna()
    sample_correlation = log_returns.iloc[:, 0].corr(log_returns.iloc[:, 1])

    assert sample_correlation == pytest.approx(0.3, abs=0.04)