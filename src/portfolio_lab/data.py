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
