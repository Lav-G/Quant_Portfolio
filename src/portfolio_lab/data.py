"""Load, validate, and generate portfolio price data."""

from pathlib import Path

import numpy as np
import pandas as pd


def check_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Return prices if valid. Raise an error if not."""
    if not isinstance(prices, pd.DataFrame):
        raise TypeError("Prices must be a pandas DataFrame.")

    if not isinstance(prices.index, pd.DatetimeIndex):
        raise TypeError("The index must contain dates.")

    if not prices.index.is_monotonic_increasing:
        raise ValueError("Dates must be sorted from earliest to latest.")

    if prices.empty or len(prices.columns) == 0:
        raise ValueError("Prices must contain data.")

    if prices.isna().any().any():
        raise ValueError("Prices must not contain missing values.")

    if not all(
        pd.api.types.is_numeric_dtype(dtype)
        for dtype in prices.dtypes
    ):
        raise ValueError("All prices must be numeric.")

    if (prices <= 0).any().any():
        raise ValueError("All prices must be positive.")

    return prices


def correct_known_split_anomalies(
    prices: pd.DataFrame,
) -> pd.DataFrame:
    """Correct Yahoo's under-scaled closes on Dec 19–20, 2019."""
    split_factors = {
        "NIFTYBEES.NS": 10,
        "BANKBEES.NS": 10,
        "PSUBNKBEES.NS": 10,
        "GOLDBEES.NS": 100,
    }
    correction_dates = pd.to_datetime(
        ["2019-12-19", "2019-12-20"]
    )
    reference_dates = pd.to_datetime(
        ["2019-12-18", "2019-12-23"]
    )

    check_prices(prices)
    corrected = prices.copy()
    dates_to_correct = correction_dates.intersection(corrected.index)

    # Data covering other dates does not need this specific correction.
    if dates_to_correct.empty:
        return check_prices(corrected)

    missing_tickers = [
        ticker
        for ticker in split_factors
        if ticker not in corrected.columns
    ]
    if missing_tickers:
        raise ValueError(
            f"Prices are missing split-affected tickers: {missing_tickers}"
        )

    missing_reference_dates = [
        date.date().isoformat()
        for date in reference_dates
        if date not in corrected.index
    ]
    if missing_reference_dates:
        raise ValueError(
            "Split correction requires the Dec 18 and Dec 23, 2019 "
            f"reference prices; missing: {missing_reference_dates}"
        )

    for ticker, factor in split_factors.items():
        # The geometric mean of the clean prices before and after the event
        # gives a scale reference. Only multiply values that are still near
        # 1/factor of that reference, so calling this on corrected data is safe.
        reference_price = np.sqrt(
            corrected.loc[reference_dates[0], ticker]
            * corrected.loc[reference_dates[1], ticker]
        )
        for date in dates_to_correct:
            scale_ratio = corrected.loc[date, ticker] / reference_price
            if scale_ratio <= 2.0 / factor:
                corrected.loc[date, ticker] *= factor
            elif scale_ratio < 0.5:
                raise ValueError(
                    f"Ambiguous split scale for {ticker} on {date.date()}: "
                    f"price is {scale_ratio:.3f} of nearby reference."
                )

    return check_prices(corrected)


def load_prices_csv(path: str | Path) -> pd.DataFrame:
    """Load a date-indexed price table from a CSV file."""
    prices = pd.read_csv(path, index_col=0, parse_dates=True)
    prices = prices.sort_index()
    return check_prices(prices)


def build_covariance(
    volatilities: np.ndarray,
    correlation: float,
) -> np.ndarray:
    """Build a covariance matrix from volatilities and shared correlation."""
    volatilities = np.asarray(volatilities, dtype=float)

    correlation_matrix = np.full(
        (volatilities.size, volatilities.size),
        correlation,
    )
    np.fill_diagonal(correlation_matrix, 1.0)

    return np.outer(volatilities, volatilities) * correlation_matrix


def make_synthetic_prices(
    n_days: int = 252,
    n_assets: int = 4,
    seed: int = 42,
    start: str = "2020-01-01",
) -> pd.DataFrame:
    """Generate reproducible prices from correlated daily log returns."""
    if n_days < 1:
        raise ValueError("n_days must be at least 1.")

    if n_assets < 1:
        raise ValueError("n_assets must be at least 1.")

    rng = np.random.default_rng(seed)

    volatilities = np.linspace(0.01, 0.03, n_assets)
    target_correlation = 0.3
    covariance_matrix = build_covariance(
        volatilities,
        target_correlation,
    )

    mean_log_returns = np.full(n_assets, 0.0002)

    log_returns = rng.multivariate_normal(
        mean=mean_log_returns,
        cov=covariance_matrix,
        size=n_days,
    )

    starting_price = 100.0
    price_values = starting_price * np.exp(
        np.cumsum(log_returns, axis=0)
    )

    dates = pd.bdate_range(start, periods=n_days)
    columns = [f"Asset_{number}" for number in range(1, n_assets + 1)]

    prices = pd.DataFrame(
        price_values,
        index=dates,
        columns=columns,
    )

    return check_prices(prices)


def flag_large_moves(
    prices: pd.DataFrame,
    threshold: float = 0.20,
) -> pd.DataFrame:
    """List daily log returns whose absolute size exceeds the threshold."""
    check_prices(prices)

    if not np.isfinite(threshold) or threshold <= 0:
        raise ValueError("threshold must be a finite positive number.")

    log_returns = np.log(prices / prices.shift(1))
    is_large = log_returns.abs() > threshold
    row_positions, column_positions = np.where(is_large.to_numpy())
    return_values = log_returns.to_numpy()

    return pd.DataFrame(
        {
            "Date": prices.index.take(row_positions),
            "Ticker": prices.columns.take(column_positions),
            "Log_Return": return_values[row_positions, column_positions],
        }
    )
