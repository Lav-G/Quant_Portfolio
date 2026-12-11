
"""Plot the efficient frontier, with equal weight and max Sharpe marked."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from portfolio_lab.config import load_config, risk_free_rate
from portfolio_lab.covariance import shrunk_cov
from portfolio_lab.data import load_prices_csv
from portfolio_lab.optimize import (
    efficient_frontier,
    equal_weight,
    max_sharpe,
    portfolio_sharpe,
)
from portfolio_lab.returns import annualized_mean, log_returns


ROOT = Path(__file__).resolve().parents[1]
CONFIG = load_config()

PRICE_FILE = ROOT / CONFIG["data"]["price_file"]
OUTPUT_DIR = ROOT / "reports" / "output"

MAX_WEIGHT = float(CONFIG["backtest"]["max_weight"])
RISK_FREE_RATE = risk_free_rate()
TRADING_DAYS = int(CONFIG["backtest"]["trading_days"])


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    prices = load_prices_csv(PRICE_FILE)
    rets = log_returns(prices)
    names = rets.columns

    # Annual units: annual mean and annual covariance.
    mean = annualized_mean(rets).to_numpy()
    cov = shrunk_cov(rets).to_numpy() * TRADING_DAYS

    frontier = efficient_frontier(mean, cov, MAX_WEIGHT, points=15)
    frontier.to_csv(OUTPUT_DIR / "efficient_frontier.csv", index=False)

    equal = equal_weight(len(mean))
    equal_return = equal @ mean
    equal_vol = np.sqrt(equal @ cov @ equal)

    best = max_sharpe(mean, cov, RISK_FREE_RATE, MAX_WEIGHT)
    best_return = best @ mean
    best_vol = np.sqrt(best @ cov @ best)
    best_sharpe = portfolio_sharpe(best, mean, cov, RISK_FREE_RATE)

    print("EFFICIENT FRONTIER")
    print("=" * 60)
    print(f"Annual risk-free rate: {RISK_FREE_RATE:.2%}")
    print(f"Maximum weight per ETF: {MAX_WEIGHT:.0%}")
    print("\nMax Sharpe weights:")
    print(pd.Series(best, index=names).round(3))
    print(f"\nMax Sharpe ratio: {best_sharpe:.3f}")

    fig, ax = plt.subplots(figsize=(9, 6))

    ax.plot(
        frontier["volatility"],
        frontier["return"],
        marker="o",
        label="Efficient frontier",
    )
    ax.scatter(
        [equal_vol],
        [equal_return],
        s=90,
        marker="s",
        label="Equal weight",
        zorder=3,
    )
    ax.scatter(
        [best_vol],
        [best_return],
        s=160,
        marker="*",
        label="Max Sharpe",
        zorder=3,
    )

    ax.set_title(
        f"Efficient Frontier of India ETFs ({MAX_WEIGHT:.0%} Weight Cap)"
    )
    ax.set_xlabel("Annual volatility (risk)")
    ax.set_ylabel("Annual expected return")
    ax.legend()
    ax.grid(alpha=0.3)

    fig.tight_layout()
    chart_file = OUTPUT_DIR / "efficient_frontier.png"
    fig.savefig(chart_file, dpi=120)
    plt.close(fig)

    print(f"\nSaved frontier data to {OUTPUT_DIR / 'efficient_frontier.csv'}")
    print(f"Saved chart to {chart_file}")


if __name__ == "__main__":
    main()
