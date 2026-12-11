
"""Run a daily portfolio backtest with periodic rebalancing."""

from collections.abc import Callable
from numbers import Integral

import numpy as np
import pandas as pd


def run_backtest(
    log_rets: pd.DataFrame,
    weight_fn: Callable[[pd.DataFrame], pd.Series | np.ndarray],
    lookback: int,
    rebalance_every: int,
    cost_bps: float,
    initial_weights: pd.Series | np.ndarray | None = None,
    initial_value: float = 1.0,
) -> pd.DataFrame:
    """Simulate a long-only portfolio using only past returns for each decision.

    The result has one row per day after the initial lookback period, with
    the portfolio's net daily return, cumulative value, and traded turnover.
    """
    if not isinstance(log_rets, pd.DataFrame):
        raise TypeError("log_rets must be a pandas DataFrame.")

    if log_rets.empty or log_rets.shape[1] == 0:
        raise ValueError("log_rets must contain returns for at least one asset.")

    if not isinstance(log_rets.index, pd.DatetimeIndex):
        raise TypeError("log_rets must have a DatetimeIndex.")

    if not log_rets.index.is_unique:
        raise ValueError("Return dates must be unique.")

    if not log_rets.index.is_monotonic_increasing:
        raise ValueError("Return dates must be sorted in increasing order.")

    if not log_rets.columns.is_unique:
        raise ValueError("Asset names must be unique.")

    if isinstance(lookback, bool) or not isinstance(lookback, Integral):
        raise TypeError("lookback must be a whole number of days.")

    if isinstance(rebalance_every, bool) or not isinstance(
        rebalance_every, Integral
    ):
        raise TypeError("rebalance_every must be a whole number of days.")

    if lookback < 1:
        raise ValueError("lookback must be at least 1.")

    if rebalance_every < 1:
        raise ValueError("rebalance_every must be at least 1.")

    if len(log_rets) <= lookback:
        raise ValueError("There must be at least one return day after lookback.")

    if not callable(weight_fn):
        raise TypeError("weight_fn must be a callable function.")

    try:
        cost_bps = float(cost_bps)
    except (TypeError, ValueError) as error:
        raise TypeError("cost_bps must be a number.") from error

    if not np.isfinite(cost_bps) or cost_bps < 0:
        raise ValueError("cost_bps must be finite and non-negative.")

    try:
        log_return_values = log_rets.to_numpy(dtype=float)
    except (TypeError, ValueError) as error:
        raise ValueError("All log returns must be numeric.") from error

    if not np.isfinite(log_return_values).all():
        raise ValueError("Log returns must not contain missing or infinite values.")

    with np.errstate(over="ignore", invalid="ignore"):
        asset_returns = np.expm1(log_return_values)

    if not np.isfinite(asset_returns).all():
        raise ValueError("Log returns produce non-finite simple returns.")

    asset_names = log_rets.columns
    number_of_assets = len(asset_names)

    # A normal backtest begins in cash. Walk-forward folds can pass the
    # previous fold's ending holdings and NAV to avoid fictitious re-entry.
    if initial_weights is None:
        current_weights = np.zeros(number_of_assets, dtype=float)
    elif isinstance(initial_weights, pd.Series):
        if (
            not initial_weights.index.is_unique
            or set(initial_weights.index) != set(asset_names)
        ):
            raise ValueError(
                "Initial weights must match the return columns exactly."
            )
        current_weights = initial_weights.reindex(asset_names).to_numpy(
            dtype=float
        )
    else:
        current_weights = np.asarray(initial_weights, dtype=float).copy()

    if current_weights.ndim != 1 or len(current_weights) != number_of_assets:
        raise ValueError("Initial weights must have one value per asset.")

    if not np.isfinite(current_weights).all() or (current_weights < 0).any():
        raise ValueError("Initial weights must be finite and non-negative.")

    if initial_weights is not None and not np.isclose(
        current_weights.sum(), 1.0, atol=1e-8
    ):
        raise ValueError("Invested initial weights must sum to 1.")

    try:
        portfolio_value = float(initial_value)
    except (TypeError, ValueError) as error:
        raise TypeError("initial_value must be numeric.") from error

    if not np.isfinite(portfolio_value) or portfolio_value <= 0:
        raise ValueError("initial_value must be finite and positive.")

    cost_rate = cost_bps / 10_000.0
    results = []

    for day_number, row_number in enumerate(range(lookback, len(log_rets))):
        turnover = 0.0

        # Rebalance on the first eligible day, then every rebalance_every days.
        if day_number % rebalance_every == 0:
            history_start = row_number - lookback
            history = log_rets.iloc[history_start:row_number].copy()

            # This function receives only data ending on the previous day.
            proposed_weights = weight_fn(history)

            if isinstance(proposed_weights, pd.Series):
                if not proposed_weights.index.is_unique:
                    raise ValueError("Weight labels must be unique.")

                if set(proposed_weights.index) != set(asset_names):
                    raise ValueError(
                        "Weights must have one entry for each return column."
                    )

                weights = proposed_weights.reindex(asset_names).to_numpy(
                    dtype=float
                )
            else:
                try:
                    weights = np.asarray(proposed_weights, dtype=float)
                except (TypeError, ValueError) as error:
                    raise ValueError("Weights must be numeric.") from error

            if weights.ndim != 1 or len(weights) != number_of_assets:
                raise ValueError("There must be one weight for each asset.")

            if not np.isfinite(weights).all():
                raise ValueError("Weights must be finite.")

            if (weights < 0).any():
                raise ValueError("Weights must be non-negative.")

            if not np.isclose(weights.sum(), 1.0, rtol=0.0, atol=1e-8):
                raise ValueError("Weights must sum to 1.")

            turnover = float(np.abs(weights - current_weights).sum())
            current_weights = weights

        daily_asset_returns = asset_returns[row_number]
        gross_portfolio_return = float(
            current_weights @ daily_asset_returns
        )

        # Transaction costs reduce the day's portfolio value on rebalance days.
        cost_fraction = turnover * cost_rate

        if cost_fraction >= 1.0:
            raise ValueError(
                "Transaction costs cannot consume the whole portfolio."
            )

        net_portfolio_return = (
            (1.0 - cost_fraction) * (1.0 + gross_portfolio_return) - 1.0
        )
        portfolio_value *= 1.0 + net_portfolio_return

        if not np.isfinite(portfolio_value) or portfolio_value <= 0:
            raise ValueError(
                "Portfolio value became non-positive or non-finite."
            )

        results.append(
            {
                "portfolio_return": net_portfolio_return,
                "portfolio_value": portfolio_value,
                "turnover": turnover,
            }
        )

        # Returns change the holdings' relative sizes, so weights drift daily.
        current_weights = (
            current_weights * (1.0 + daily_asset_returns)
        ) / (1.0 + gross_portfolio_return)

    result = pd.DataFrame(
        results,
        index=log_rets.index[lookback:],
    )
    result.index.name = log_rets.index.name

    result.attrs["ending_weights"] = tuple(
        float(value) for value in current_weights
    )
    result.attrs["ending_value"] = float(portfolio_value)

    return result
