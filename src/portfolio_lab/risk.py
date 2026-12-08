"""Historical risk measures calculated from return and price observations."""

import numpy as np
import pandas as pd

from portfolio_lab.data import check_prices


def _validate_returns(log_returns: pd.DataFrame) -> pd.DataFrame:
    """Check and return a non-empty table of finite numeric returns."""
    if not isinstance(log_returns, pd.DataFrame):
        raise TypeError("Returns must be a pandas DataFrame.")

    if log_returns.empty or len(log_returns.columns) == 0:
        raise ValueError("Returns must contain data.")

    if not all(
        pd.api.types.is_numeric_dtype(dtype)
        for dtype in log_returns.dtypes
    ):
        raise ValueError("All returns must be numeric.")

    values = log_returns.to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("Returns must not contain missing or infinite values.")

    return log_returns.astype(float)


def _validate_confidence(confidence: float) -> float:
    """Return confidence as a float if it is strictly between zero and one."""
    try:
        confidence = float(confidence)
    except (TypeError, ValueError):
        raise ValueError(
            "confidence must be a number between 0 and 1."
        ) from None

    if not np.isfinite(confidence) or not 0 < confidence < 1:
        raise ValueError("confidence must be a number between 0 and 1.")

    return confidence


def historical_var(
    log_returns: pd.DataFrame,
    confidence: float = 0.95,
) -> pd.Series:
    """Return historical VaR as a positive loss amount for each asset.

    confidence=0.95 measures the 5% worst-loss tail.
    confidence=0.99 measures the 1% worst-loss tail.
    """
    returns = _validate_returns(log_returns)
    confidence = _validate_confidence(confidence)

    losses = -returns
    var = losses.quantile(confidence).clip(lower=0.0)
    var.name = f"VaR_{confidence:.0%}"

    return var


def expected_shortfall(
    log_returns: pd.DataFrame,
    confidence: float = 0.95,
) -> pd.Series:
    """Return the average loss in the tail at or beyond historical VaR."""
    returns = _validate_returns(log_returns)
    confidence = _validate_confidence(confidence)

    losses = -returns
    var = historical_var(returns, confidence=confidence)

    expected_losses = {}
    for asset in losses.columns:
        tail_losses = losses.loc[losses[asset] >= var[asset], asset]

        if tail_losses.empty:
            expected_losses[asset] = var[asset]
        else:
            expected_losses[asset] = tail_losses.mean()

    result = pd.Series(expected_losses, dtype=float)
    result.name = f"ES_{confidence:.0%}"

    return result


def drawdown_series(prices: pd.DataFrame) -> pd.DataFrame:
    """Return each price's change from its running peak."""
    checked = check_prices(prices)
    running_peak = checked.cummax()

    return checked / running_peak - 1.0


def max_drawdown(prices: pd.DataFrame) -> pd.Series:
    """Return the worst peak-to-trough drawdown for each asset."""
    drawdowns = drawdown_series(prices)

    # Each price is at most its running peak, so every drawdown is <= 0.
    return drawdowns.min()
