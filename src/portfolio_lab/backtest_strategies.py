
"""Portfolio allocation strategies for historical backtesting."""

import numpy as np
import pandas as pd

from portfolio_lab.covariance import shrunk_cov
from portfolio_lab.optimize import equal_weight, min_variance, max_sharpe
from portfolio_lab.returns import TRADING_DAYS, annualized_mean


MAX_WEIGHT = 0.50
RISK_FREE_RATE = 0.0

# SLSQP can leave a tiny numerical residual in its sum-to-one constraint.
# This tolerance is only for correcting that floating-point residual.
WEIGHT_TOLERANCE = 1e-6


def _validate_history(history: pd.DataFrame) -> pd.DataFrame:
    """Validate the historical returns supplied to a strategy."""

    if not isinstance(history, pd.DataFrame):
        raise TypeError("history must be a pandas DataFrame.")

    if history.empty or history.shape[1] == 0:
        raise ValueError("history must contain returns for at least one asset.")

    if not history.columns.is_unique:
        raise ValueError("Asset names must be unique.")

    if len(history) < 2:
        raise ValueError("At least two historical observations are required.")

    try:
        values = history.to_numpy(dtype=float)
    except (TypeError, ValueError) as error:
        raise ValueError("Historical returns must be numeric.") from error

    if not np.isfinite(values).all():
        raise ValueError("Historical returns must be finite.")

    return history.astype(float)


def _to_series(
    weights: np.ndarray,
    columns: pd.Index,
) -> pd.Series:
    """Validate and correct tiny optimizer rounding errors."""

    values = np.asarray(weights, dtype=float).copy()

    if values.ndim != 1 or len(values) != len(columns):
        raise ValueError("Optimizer returned an invalid number of weights.")

    if not np.isfinite(values).all():
        raise ValueError("Optimizer returned non-finite weights.")

    if (values < -WEIGHT_TOLERANCE).any():
        raise ValueError("Optimizer returned negative weights.")

    if (values > MAX_WEIGHT + WEIGHT_TOLERANCE).any():
        raise ValueError("Optimizer exceeded the maximum weight.")

    # Remove only tiny numerical violations of the permitted bounds.
    values = np.clip(values, 0.0, MAX_WEIGHT)

    residual = 1.0 - float(values.sum())

    if abs(residual) > WEIGHT_TOLERANCE:
        raise ValueError(
            "Optimizer weights do not sum sufficiently close to 1. "
            f"Current sum: {values.sum():.12f}"
        )

    if residual > 0:
        # Add the tiny missing amount to an asset with available headroom.
        for index in np.argsort(MAX_WEIGHT - values)[::-1]:
            adjustment = min(residual, MAX_WEIGHT - values[index])
            values[index] += adjustment
            residual -= adjustment

            if residual <= 1e-12:
                break

    elif residual < 0:
        # Remove the tiny excess from an asset with sufficient weight.
        residual = -residual

        for index in np.argsort(values)[::-1]:
            adjustment = min(residual, values[index])
            values[index] -= adjustment
            residual -= adjustment

            if residual <= 1e-12:
                break

    if not np.isclose(values.sum(), 1.0, rtol=0.0, atol=1e-8):
        raise ValueError("Could not correct optimizer weight rounding.")

    if (values < 0).any() or (values > MAX_WEIGHT + 1e-12).any():
        raise ValueError("Corrected weights violate portfolio constraints.")

    return pd.Series(values, index=columns, dtype=float)


def equal_weight_rule(history: pd.DataFrame) -> pd.Series:
    """Allocate equally across all assets."""

    history = _validate_history(history)
    weights = equal_weight(len(history.columns))
    return _to_series(weights, history.columns)


def min_variance_rule(history: pd.DataFrame) -> pd.Series:
    """Allocate to the minimum-variance portfolio."""

    history = _validate_history(history)

    covariance = shrunk_cov(history) * TRADING_DAYS

    weights = min_variance(
        covariance.to_numpy(),
        max_weight=MAX_WEIGHT,
    )

    return _to_series(weights, history.columns)


def max_sharpe_rule(history: pd.DataFrame) -> pd.Series:
    """Allocate to the maximum-Sharpe portfolio."""

    history = _validate_history(history)

    mean_returns = annualized_mean(history)
    covariance = shrunk_cov(history) * TRADING_DAYS

    weights = max_sharpe(
        mean_returns.to_numpy(),
        covariance.to_numpy(),
        risk_free=RISK_FREE_RATE,
        max_weight=MAX_WEIGHT,
    )

    return _to_series(weights, history.columns)
