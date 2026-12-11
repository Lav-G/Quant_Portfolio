
"""Block bootstrap for the Sharpe ratio difference between two strategies."""

import numpy as np

from portfolio_lab.returns import TRADING_DAYS


def sharpe_ratio(
    daily_returns,
    risk_free_rate: float = 0.0,
) -> float:
    """Calculate annualized Sharpe using an annual risk-free rate."""

    returns = np.asarray(daily_returns, dtype=float)

    if returns.ndim != 1 or len(returns) < 2:
        raise ValueError("At least two daily returns are required.")

    if not np.isfinite(returns).all():
        raise ValueError("Daily returns must contain only finite values.")

    if not np.isfinite(risk_free_rate) or risk_free_rate <= -1.0:
        raise ValueError("risk_free_rate must be finite and greater than -1.")

    daily_risk_free_rate = (
        (1.0 + risk_free_rate) ** (1.0 / TRADING_DAYS) - 1.0
    )

    excess_returns = returns - daily_risk_free_rate
    volatility = excess_returns.std(ddof=1)

    if volatility == 0:
        raise ValueError("Sharpe ratio is undefined when volatility is zero.")

    return float(
        excess_returns.mean() / volatility * np.sqrt(TRADING_DAYS)
    )


def block_bootstrap_indices(n: int, block_length: int, rng) -> np.ndarray:
    """Row positions for one resample, built from consecutive blocks of days."""

    if block_length < 1 or block_length > n:
        raise ValueError("block_length must be between 1 and the number of days.")

    n_blocks = int(np.ceil(n / block_length))
    starts = rng.integers(0, n - block_length + 1, size=n_blocks)
    indices = (starts[:, None] + np.arange(block_length)[None, :]).ravel()

    return indices[:n]


def bootstrap_sharpe_difference(
    returns_a,
    returns_b,
    block_length: int = 21,
    n_resamples: int = 1000,
    seed: int = 0,
    risk_free_rate: float = 0.0,
) -> np.ndarray:
    """Bootstrap Sharpe(a) minus Sharpe(b), using matched day positions."""

    a = np.asarray(returns_a, dtype=float)
    b = np.asarray(returns_b, dtype=float)

    if a.ndim != 1 or b.ndim != 1:
        raise ValueError("Both return series must be one-dimensional.")

    if a.shape != b.shape:
        raise ValueError("Both return series must cover the same days.")

    if len(a) < 2:
        raise ValueError("At least two daily observations are required.")

    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("Return series must contain only finite values.")

    if n_resamples < 1:
        raise ValueError("n_resamples must be at least 1.")

    if not np.isfinite(risk_free_rate) or risk_free_rate <= -1.0:
        raise ValueError("risk_free_rate must be finite and greater than -1.")

    rng = np.random.default_rng(seed)
    differences = np.empty(n_resamples)

    for i in range(n_resamples):
        indices = block_bootstrap_indices(len(a), block_length, rng)

        differences[i] = (
            sharpe_ratio(a[indices], risk_free_rate)
            - sharpe_ratio(b[indices], risk_free_rate)
        )

    return differences


def interval(
    diffs,
    lower: float = 5.0,
    upper: float = 95.0,
) -> tuple[float, float]:
    """Return a percentile interval, defaulting to the 5th–95th percentiles."""

    values = np.asarray(diffs, dtype=float)

    if values.ndim != 1 or len(values) == 0:
        raise ValueError("At least one bootstrap difference is required.")

    if not np.isfinite(values).all():
        raise ValueError("Bootstrap differences must be finite.")

    if not 0 <= lower < upper <= 100:
        raise ValueError("Percentiles must satisfy 0 <= lower < upper <= 100.")

    low, high = np.percentile(values, [lower, upper])

    return float(low), float(high)
