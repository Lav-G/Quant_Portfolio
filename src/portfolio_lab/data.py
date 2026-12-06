"""Load and validate portfolio price data."""

from pathlib import Path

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
    return check_prices(prices)
