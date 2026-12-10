
"""Performance metrics for portfolio backtest results."""

import numpy as np
import pandas as pd

from portfolio_lab.returns import TRADING_DAYS


def calculate_metrics(
    results: pd.DataFrame,
    risk_free_rate: float = 0.0,
) -> dict[str, float]:
    """Calculate annualized performance and trading metrics.

    Expected columns:
        portfolio_return: daily net simple returns
        portfolio_value: cumulative portfolio value
        turnover: daily portfolio turnover
    """
    required_columns = {
        "portfolio_return",
        "portfolio_value",
        "turnover",
    }

    if not isinstance(results, pd.DataFrame):
        raise TypeError("results must be a pandas DataFrame.")

    missing = required_columns.difference(results.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    if results.empty:
        raise ValueError("results must contain at least one row.")

    values = results[list(required_columns)].to_numpy(dtype=float)

    if not np.isfinite(values).all():
        raise ValueError("Backtest results must contain finite values.")

    daily_returns = results["portfolio_return"].to_numpy(dtype=float)
    portfolio_values = results["portfolio_value"].to_numpy(dtype=float)
    turnover = results["turnover"].to_numpy(dtype=float)

    if (portfolio_values <= 0).any():
        raise ValueError("Portfolio values must be positive.")

    if (turnover < 0).any():
        raise ValueError("Turnover cannot be negative.")

    if not np.isfinite(risk_free_rate):
        raise ValueError("risk_free_rate must be finite.")

    # Compound annual growth rate.
    cagr = portfolio_values[-1] ** (
        TRADING_DAYS / len(results)
    ) - 1.0

    # Annualized volatility of daily portfolio returns.
    daily_volatility = np.std(daily_returns, ddof=1) if len(results) > 1 else 0.0
    annualized_volatility = daily_volatility * np.sqrt(TRADING_DAYS)

    # Sharpe ratio using the annual risk-free rate.
    daily_risk_free_rate = (1.0 + risk_free_rate) ** (
        1.0 / TRADING_DAYS
    ) - 1.0

    excess_returns = daily_returns - daily_risk_free_rate
    excess_volatility = (
        np.std(excess_returns, ddof=1) if len(results) > 1 else 0.0
    )

    sharpe_ratio = (
        np.mean(excess_returns) / excess_volatility * np.sqrt(TRADING_DAYS)
        if excess_volatility > 0
        else 0.0
    )

     # Include initial capital (1.0) when calculating drawdown.
    values_with_initial = np.insert(portfolio_values, 0, 1.0)
    running_peak = np.maximum.accumulate(values_with_initial)
    drawdowns = values_with_initial / running_peak - 1.0
    max_drawdown = float(np.min(drawdowns))

    return {
        "CAGR": float(cagr),
        "Annualized Volatility": float(annualized_volatility),
        "Sharpe Ratio": float(sharpe_ratio),
        "Maximum Drawdown": max_drawdown,
        "Total Turnover": float(np.sum(turnover)),
    }