
"""Plot the drawdown history for the configured reference ETF."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

from portfolio_lab.config import load_config
from portfolio_lab.data import load_prices_csv
from portfolio_lab.risk import drawdown_series, max_drawdown


ROOT = Path(__file__).resolve().parents[1]
CONFIG = load_config()

PRICE_FILE = ROOT / CONFIG["data"]["price_file"]
OUTPUT_FILE = ROOT / "reports" / "output" / "niftybees_drawdown.png"

TICKER = "NIFTYBEES.NS"


def main() -> None:
    prices = load_prices_csv(PRICE_FILE)

    if TICKER not in prices.columns:
        raise ValueError(
            f"{TICKER} is not present in the configured price dataset."
        )

    selected_prices = prices[[TICKER]]
    drawdowns = drawdown_series(selected_prices)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    ax = drawdowns[TICKER].plot(
        figsize=(10, 5),
        color="darkred",
        linewidth=1,
    )

    ax.axhline(0, color="black", linewidth=0.8)

    ax.fill_between(
        drawdowns.index,
        drawdowns[TICKER].to_numpy(),
        0,
        color="red",
        alpha=0.2,
    )

    ax.yaxis.set_major_formatter(PercentFormatter(1.0))
    ax.set_title(
        f"{TICKER} Drawdown from Previous Peak (2015–2024)"
    )
    ax.set_xlabel("Date")
    ax.set_ylabel("Drawdown")
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(OUTPUT_FILE, dpi=150)
    plt.close()

    worst = max_drawdown(selected_prices)[TICKER]

    print(f"Price data: {PRICE_FILE.name}")
    print(f"ETF: {TICKER}")
    print(f"Maximum drawdown: {worst:.2%}")
    print(f"Saved chart to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
