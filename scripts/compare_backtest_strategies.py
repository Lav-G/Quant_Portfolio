
"""Compare equal-weight, minimum-variance, and maximum-Sharpe strategies."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from portfolio_lab.backtest import run_backtest
from portfolio_lab.backtest_metrics import calculate_metrics
from portfolio_lab.backtest_strategies import (
    equal_weight_rule,
    min_variance_rule,
    max_sharpe_rule,
)
from portfolio_lab.data import load_prices_csv
from portfolio_lab.returns import log_returns


ROOT = Path(__file__).resolve().parents[1]

PRICE_FILE = (
    ROOT
    / "data"
    / "raw"
    / "indian_etf_prices_after_split_fix.csv"
)

OUTPUT_DIR = ROOT / "reports" / "output"
SUMMARY_FILE = OUTPUT_DIR / "backtest_strategy_comparison.csv"
CHART_FILE = OUTPUT_DIR / "backtest_strategy_growth.png"

LOOKBACK = 252
REBALANCE_DAYS = 21
TRANSACTION_COST_BPS = 10
RISK_FREE_RATE = 0.0


STRATEGIES = {
    "Equal Weight": equal_weight_rule,
    "Minimum Variance": min_variance_rule,
    "Maximum Sharpe": max_sharpe_rule,
}


def main() -> None:
    """Run and compare all portfolio allocation strategies."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Load the cleaned ETF prices and calculate daily log returns.
    prices = load_prices_csv(PRICE_FILE)
    daily_log_returns = log_returns(prices)

    if len(daily_log_returns) <= LOOKBACK:
        raise ValueError(
            f"Not enough return observations. Need more than {LOOKBACK}."
        )

    print("PORTFOLIO BACKTEST COMPARISON")
    print("=" * 65)
    print(f"Price data: {PRICE_FILE.name}")
    print(f"Number of ETFs: {len(daily_log_returns.columns)}")
    print(f"Return observations: {len(daily_log_returns)}")
    print(f"Lookback: {LOOKBACK} trading days")
    print(f"Rebalancing: every {REBALANCE_DAYS} trading days")
    print(f"Transaction cost: {TRANSACTION_COST_BPS} bps")
    print(f"Risk-free rate assumption: {RISK_FREE_RATE:.2%}")
    print("=" * 65)

    metric_rows = []
    portfolio_values = {}

    for strategy_name, strategy_function in STRATEGIES.items():
        print(f"\nRunning {strategy_name}...")

        result = run_backtest(
            log_rets=daily_log_returns,
            weight_fn=strategy_function,
            lookback=LOOKBACK,
            rebalance_every=REBALANCE_DAYS,
            cost_bps=TRANSACTION_COST_BPS,
        )

        metrics = calculate_metrics(
            result,
            risk_free_rate=RISK_FREE_RATE,
        )

        final_value = float(result["portfolio_value"].iloc[-1])

        metrics["Strategy"] = strategy_name
        metrics["Final Portfolio Value"] = final_value
        metrics["Total Return"] = final_value - 1.0
        metrics["Observations"] = len(result)

        metric_rows.append(metrics)

        portfolio_values[strategy_name] = result["portfolio_value"]

    # Build one comparison table for all strategies.
    comparison = pd.DataFrame(metric_rows)
    comparison = comparison.set_index("Strategy")

    column_order = [
        "Final Portfolio Value",
        "Total Return",
        "CAGR",
        "Annualized Volatility",
        "Sharpe Ratio",
        "Maximum Drawdown",
        "Total Turnover",
        "Observations",
    ]

    comparison = comparison[column_order]

    comparison.to_csv(SUMMARY_FILE)

    # Plot cumulative portfolio value for all three strategies.
    growth = pd.DataFrame(portfolio_values)

    ax = growth.plot(figsize=(12, 7), linewidth=1.5)
    ax.set_title("Backtest Comparison: Portfolio Growth")
    ax.set_xlabel("Date")
    ax.set_ylabel("Portfolio Value (Initial Capital = 1)")
    ax.grid(True, alpha=0.3)
    ax.legend(title="Strategy")

    plt.tight_layout()
    plt.savefig(CHART_FILE, dpi=150)
    plt.close()

    # Display the results.
    print("\n\nSTRATEGY PERFORMANCE SUMMARY")
    print("=" * 100)
    print(
        comparison.to_string(
            float_format=lambda value: f"{value:,.4f}"
        )
    )

    print("\nSaved comparison table:")
    print(SUMMARY_FILE)

    print("\nSaved portfolio growth chart:")
    print(CHART_FILE)


if __name__ == "__main__":
    main()
