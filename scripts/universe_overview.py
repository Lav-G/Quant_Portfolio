"""Summarize the ETF universe: risk, growth, and correlation."""

from pathlib import Path

import matplotlib

from portfolio_lab.data import load_prices_csv
from portfolio_lab.returns import growth_index, log_returns, summary_table

matplotlib.use("Agg")

import matplotlib.pyplot as plt

PRICE_FILE = Path("data/raw/indian_etf_prices_after_split_fix.csv")
OUTPUT_DIR = Path("reports/output")


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    prices = load_prices_csv(PRICE_FILE)
    rets = log_returns(prices)

    table = summary_table(rets)
    table.to_csv(OUTPUT_DIR / "summary_table.csv")
    print(table.round(4))

    print("\nCorrelation of daily log returns:")
    print(rets.corr().round(2))

    ax = growth_index(rets).plot(figsize=(10, 6))
    ax.set_title("Growth of 1 unit by ETF")
    ax.set_xlabel("Date")
    ax.set_ylabel("Growth multiple")
    ax.legend(loc="upper left", fontsize=8)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "growth.png", dpi=120)
    print(f"\nSaved chart to {OUTPUT_DIR / 'growth.png'}")


if __name__ == "__main__":
    main()