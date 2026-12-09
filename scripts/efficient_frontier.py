"""Plot the efficient frontier, with equal weight and max Sharpe marked."""

from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

from portfolio_lab.covariance import shrunk_cov
from portfolio_lab.data import load_prices_csv
from portfolio_lab.optimize import (
    efficient_frontier,
    equal_weight,
    max_sharpe,
    portfolio_sharpe,
)
from portfolio_lab.returns import annualized_mean, log_returns

matplotlib.use("Agg")

import matplotlib.pyplot as plt

PRICE_FILE = Path("data/raw/indian_etf_prices_after_split_fix.csv")
OUTPUT_DIR = Path("reports/output")
MAX_WEIGHT = 0.50
RISK_FREE = 0.0  # Replace with a documented rate before final results.
TRADING_DAYS = 252


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    prices = load_prices_csv(PRICE_FILE)
    rets = log_returns(prices)
    names = rets.columns

    # Annual units: annual mean and annual covariance (daily covariance x 252).
    mean = annualized_mean(rets).to_numpy()
    cov = shrunk_cov(rets).to_numpy() * TRADING_DAYS

    frontier = efficient_frontier(mean, cov, MAX_WEIGHT, points=15)
    frontier.to_csv(OUTPUT_DIR / "efficient_frontier.csv", index=False)

    equal = equal_weight(len(mean))
    equal_return = equal @ mean
    equal_vol = np.sqrt(equal @ cov @ equal)

    best = max_sharpe(mean, cov, RISK_FREE, MAX_WEIGHT)
    best_return = best @ mean
    best_vol = np.sqrt(best @ cov @ best)
    best_sharpe = portfolio_sharpe(best, mean, cov, RISK_FREE)

    print("Max Sharpe weights:")
    print(pd.Series(best, index=names).round(3))
    print(f"Max Sharpe ratio: {best_sharpe:.3f}")

    fig, ax = plt.subplots(figsize=(9, 6))
    ax.plot(
        frontier["volatility"],
        frontier["return"],
        marker="o",
        label="Efficient frontier",
    )
    ax.scatter(
        [equal_vol], [equal_return], s=90, marker="s", label="Equal weight", zorder=3
    )
    ax.scatter(
        [best_vol], [best_return], s=160, marker="*", label="Max Sharpe", zorder=3
    )
    ax.set_title("Efficient frontier of the eight India ETFs (50% cap)")
    ax.set_xlabel("Annual volatility (risk)")
    ax.set_ylabel("Annual expected return")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "efficient_frontier.png", dpi=120)

    print(f"Saved chart to {OUTPUT_DIR / 'efficient_frontier.png'}")


if __name__ == "__main__":
    main()