"""Turn price tables into returns and annual summaries."""

import numpy as np
import pandas as pd

from portfolio_lab.data import check_prices

TRADING_DAYS = 252


def log_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Daily log returns. The first row is dropped because it has no previous day."""
    checked = check_prices(prices)
    returns = np.log(checked / checked.shift(1))
    return returns.iloc[1:]


def simple_returns(log_rets: pd.DataFrame) -> pd.DataFrame:
    """Convert log returns to simple returns: exp(r) - 1."""
    return np.expm1(log_rets)


def annualized_mean(log_rets: pd.DataFrame) -> pd.Series:
    """Average daily log return scaled to one year."""
    return log_rets.mean() * TRADING_DAYS


def annualized_vol(log_rets: pd.DataFrame) -> pd.Series:
    """Daily volatility scaled by the square root of the number of trading days."""
    return log_rets.std(ddof=1) * np.sqrt(TRADING_DAYS)


def growth_index(log_rets: pd.DataFrame) -> pd.DataFrame:
    """Growth of 1 unit invested at the start, from cumulative log returns."""
    return np.exp(log_rets.cumsum())


def summary_table(log_rets: pd.DataFrame) -> pd.DataFrame:
    """One row per asset: annualized mean and volatility."""
    return pd.DataFrame(
        {
            "annual_mean": annualized_mean(log_rets),
            "annual_vol": annualized_vol(log_rets),
        }
    )