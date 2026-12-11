
"""Sensitivity analysis on the configured Indian ETF dataset."""

from pathlib import Path

from portfolio_lab.config import load_config
from portfolio_lab.data import load_prices_csv
from portfolio_lab.returns import log_returns
from portfolio_lab.sensitivity import conclusion_table, sensitivity_grid


ROOT = Path(__file__).resolve().parents[1]
CONFIG = load_config()

PRICE_FILE = ROOT / CONFIG["data"]["price_file"]
OUTPUT_DIR = ROOT / "reports" / "output"

BACKTEST_CONFIG = CONFIG["backtest"]
SENSITIVITY_CONFIG = CONFIG["sensitivity"]

LOOKBACKS = list(SENSITIVITY_CONFIG["lookbacks"])
COSTS_BPS = list(SENSITIVITY_CONFIG["costs_bps"])
CAPS = list(SENSITIVITY_CONFIG["caps"])
REBALANCE_EVERY = int(
    SENSITIVITY_CONFIG["rebalance_days"]
)

CONCLUSIONS = [
    "max_sharpe_beats_equal_weight",
    "min_variance_shallower_drawdown",
]


def main() -> None:
    """Run the configured sensitivity experiment."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    prices = load_prices_csv(PRICE_FILE)
    returns = log_returns(prices)

    print("PORTFOLIO SENSITIVITY ANALYSIS")
    print("=" * 60)
    print(f"Price data: {PRICE_FILE.name}")
    print(f"ETF universe: {len(prices.columns)}")
    print(f"Return observations: {len(returns)}")
    print(f"Lookbacks: {LOOKBACKS}")
    print(f"Transaction costs: {COSTS_BPS}")
    print(f"Maximum weight caps: {CAPS}")
    print(f"Rebalance interval: {REBALANCE_EVERY}")
    print("=" * 60)

    grid = sensitivity_grid(
        returns,
        LOOKBACKS,
        COSTS_BPS,
        CAPS,
        rebalance_every=REBALANCE_EVERY,
    )

    grid_path = OUTPUT_DIR / "sensitivity_grid.csv"
    grid.to_csv(grid_path, index=False)

    conclusions = conclusion_table(grid)

    conclusions_path = (
        OUTPUT_DIR / "sensitivity_conclusions.csv"
    )
    conclusions.to_csv(conclusions_path, index=False)

    print(f"\nSettings tested: {len(conclusions)}")

    for column in CONCLUSIONS:
        if column not in conclusions.columns:
            raise KeyError(
                f"Expected conclusion column is missing: {column}"
            )

        holds = int(conclusions[column].sum())

        print(
            f"\n{column}: holds in {holds} "
            f"of {len(conclusions)} settings"
        )

        fragile = conclusions.loc[~conclusions[column]]

        if not fragile.empty:
            print("Fragile settings (conclusion fails):")
            print(
                fragile[
                    ["lookback", "cap", "cost_bps"]
                ].to_string(index=False)
            )

    print(f"\nSaved grid to {grid_path}")
    print(f"Saved conclusions to {conclusions_path}")


if __name__ == "__main__":
    main()
