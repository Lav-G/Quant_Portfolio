
"""Summarize the configured ETF universe: risk, growth, and correlation."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from portfolio_lab.config import load_config
from portfolio_lab.data import load_prices_csv
from portfolio_lab.returns import (
    growth_index,
    log_returns,
    summary_table,
)


ROOT = Path(__file__).resolve().parents[1]
CONFIG = load_config()

PRICE_FILE = ROOT / CONFIG["data"]["price_file"]
OUTPUT_DIR = ROOT / "reports" / "output"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    prices = load_prices_csv(PRICE_FILE)
    rets = log_returns(prices)

    table = summary_table(rets)
    table.to_csv(OUTPUT_DIR / "summary_table.csv")

    print(f"Price data: {PRICE_FILE.name}")
    print("\nETF summary:")
    print(table.round(4))

    print("\nCorrelation of daily log returns:")
    print(rets.corr().round(2))

    ax = growth_index(rets).plot(figsize=(10, 6))
    ax.set_title("Growth of 1 Unit by Indian ETF (2015–2024)")
    ax.set_xlabel("Date")
    ax.set_ylabel("Growth multiple")
    ax.legend(loc="upper left", fontsize=8)
    ax.grid(alpha=0.3)

    plt.tight_layout()

    chart_path = OUTPUT_DIR / "growth.png"
    plt.savefig(chart_path, dpi=150)
    plt.close()

    print(f"\nSaved summary to {OUTPUT_DIR / 'summary_table.csv'}")
    print(f"Saved chart to {chart_path}")


if __name__ == "__main__":
    main()
