"""Block bootstrap for the Sharpe ratio difference between two strategies."""

import numpy as np

from portfolio_lab.returns import TRADING_DAYS


def sharpe_ratio(daily_returns) -> float:
    """Annualized Sharpe ratio with a zero risk-free rate, as in backtest_metrics."""
    returns = np.asarray(daily_returns, dtype=float)
    volatility = returns.std(ddof=1)

    if volatility == 0:
        raise ValueError("Sharpe ratio is undefined when volatility is zero.")

    return float(returns.mean() / volatility * np.sqrt(TRADING_DAYS))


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
) -> np.ndarray:
    """Sharpe(a) minus Sharpe(b) on each resample.

    The same day positions are used for both strategies in each resample,
    so the two series stay matched on the same dates.
    """
    a = np.asarray(returns_a, dtype=float)
    b = np.asarray(returns_b, dtype=float)

    if a.shape != b.shape:
        raise ValueError("Both return series must cover the same days.")

    rng = np.random.default_rng(seed)
    diffs = np.empty(n_resamples)

    for i in range(n_resamples):
        idx = block_bootstrap_indices(len(a), block_length, rng)
        diffs[i] = sharpe_ratio(a[idx]) - sharpe_ratio(b[idx])

    return diffs


def interval(diffs, lower: float = 5.0, upper: float = 95.0) -> tuple[float, float]:
    """Percentile interval, by default the 5th to 95th percentile."""
    low, high = np.percentile(np.asarray(diffs, dtype=float), [lower, upper])
    return float(low), float(high)