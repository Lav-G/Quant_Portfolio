"""Walk-forward test of three strategies on the real ETF data."""

from pathlib import Path

import matplotlib
import pandas as pd

from portfolio_lab.backtest_metrics import calculate_metrics
from portfolio_lab.backtest_strategies import (
    equal_weight_rule,
    max_sharpe_rule,
    min_variance_rule,
)
from portfolio_lab.data import load_prices_csv
from portfolio_lab.returns import log_returns
from portfolio_lab.validate import walk_forward_backtest

matplotlib.use("Agg")

import matplotlib.pyplot as plt

PRICE_FILE = Path("data/raw/indian_etf_prices_after_split_fix.csv")
OUTPUT_DIR = Path("reports/output")
TRAIN_DAYS = 504  # about 2 years of trading days
TEST_DAYS = 126  # about 6 months of trading days
COST_BPS = 10.0  # confirm this matches the cost used in Module 5 comparisons

STRATEGIES = {
    "Equal weight": equal_weight_rule,
    "Min variance": min_variance_rule,
    "Max Sharpe": max_sharpe_rule,
}


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    rets = log_returns(load_prices_csv(PRICE_FILE))

    fig, ax = plt.subplots(figsize=(10, 6))
    metrics = {}

    for label, rule in STRATEGIES.items():
        slug = label.lower().replace(" ", "_")
        out, fitted = walk_forward_backtest(rets, rule, TRAIN_DAYS, TEST_DAYS, COST_BPS)

        out.to_csv(OUTPUT_DIR / f"walk_forward_{slug}.csv")
        fitted.to_csv(OUTPUT_DIR / f"walk_forward_fitted_{slug}.csv", index=False)

        metrics[label] = calculate_metrics(out, risk_free_rate=0.0)
        ax.plot(out.index, out["portfolio_value"], label=label)

    ax.set_title("Walk-forward out-of-sample value by strategy (504-day train, 126-day test)")
    ax.set_xlabel("Date")
    ax.set_ylabel("Portfolio value (starts at 1)")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "walk_forward_growth.png", dpi=120)

    table = pd.DataFrame(metrics).T
    table.to_csv(OUTPUT_DIR / "walk_forward_metrics.csv")
    print(table.round(4))
    print(f"Saved chart to {OUTPUT_DIR / 'walk_forward_growth.png'}")


if __name__ == "__main__":
    main()