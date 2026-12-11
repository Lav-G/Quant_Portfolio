"""Sensitivity analysis: rerun the strategies across lookbacks, costs, and caps."""

import numpy as np
import pandas as pd

from portfolio_lab.backtest import run_backtest
from portfolio_lab.backtest_metrics import calculate_metrics
from portfolio_lab.covariance import shrunk_cov
from portfolio_lab.optimize import equal_weight, max_sharpe, min_variance
from portfolio_lab.returns import TRADING_DAYS, annualized_mean

STRATEGIES = ("equal_weight", "min_variance", "max_sharpe")


def _clean(weights) -> np.ndarray:
    """Remove tiny solver noise: negative rounding and sums slightly off 1."""
    values = np.clip(np.asarray(weights, dtype=float), 0.0, None)
    return values / values.sum()


def make_rule(strategy: str, max_weight: float):
    """Return a weight function for run_backtest, with the cap set explicitly."""
    if strategy == "equal_weight":

        def rule(history):
            return equal_weight(history.shape[1])

    elif strategy == "min_variance":

        def rule(history):
            cov = shrunk_cov(history) * TRADING_DAYS
            return _clean(min_variance(cov.to_numpy(), max_weight=max_weight))

    elif strategy == "max_sharpe":

        def rule(history):
            mean = annualized_mean(history).to_numpy()
            cov = shrunk_cov(history) * TRADING_DAYS
            return _clean(
                max_sharpe(mean, cov.to_numpy(), risk_free=0.0, max_weight=max_weight)
            )

    else:
        raise ValueError(f"Unknown strategy: {strategy}")

    return rule


def sensitivity_grid(
    log_rets: pd.DataFrame,
    lookbacks,
    costs_bps,
    caps,
    strategies=STRATEGIES,
    rebalance_every: int = 21,
) -> pd.DataFrame:
    """Run every combination and return one row of metrics per run."""
    rows = []

    for lookback in lookbacks:
        for cap in caps:
            for strategy in strategies:
                rule = make_rule(strategy, cap)
                for cost in costs_bps:
                    result = run_backtest(
                        log_rets,
                        rule,
                        lookback=lookback,
                        rebalance_every=rebalance_every,
                        cost_bps=cost,
                    )
                    metrics = calculate_metrics(result, risk_free_rate=0.0)
                    rows.append(
                        {
                            "strategy": strategy,
                            "lookback": lookback,
                            "cap": cap,
                            "cost_bps": cost,
                            **metrics,
                        }
                    )

    return pd.DataFrame(rows)


def conclusion_table(grid: pd.DataFrame) -> pd.DataFrame:
    """For each setting, say whether each conclusion holds."""
    keys = ["lookback", "cap", "cost_bps"]
    sharpe = grid.pivot_table(index=keys, columns="strategy", values="Sharpe Ratio")
    drawdown = grid.pivot_table(index=keys, columns="strategy", values="Maximum Drawdown")

    out = pd.DataFrame(index=sharpe.index)
    out["max_sharpe_beats_equal_weight"] = sharpe["max_sharpe"] > sharpe["equal_weight"]
    # Drawdowns are negative, so a shallower drawdown is a larger number.
    out["min_variance_shallower_drawdown"] = (
        drawdown["min_variance"] > drawdown["equal_weight"]
    )
    return out.reset_index()