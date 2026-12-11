"""Sensitivity analysis on the real ETF data."""

from pathlib import Path

from portfolio_lab.data import load_prices_csv
from portfolio_lab.returns import log_returns
from portfolio_lab.sensitivity import conclusion_table, sensitivity_grid

PRICE_FILE = Path("data/raw/indian_etf_prices_after_split_fix.csv")
OUTPUT_DIR = Path("reports/output")
LOOKBACKS = [126, 252, 504]
COSTS_BPS = [0.0, 10.0, 50.0]
CAPS = [0.25, 0.50, 0.75]
REBALANCE_EVERY = 21

CONCLUSIONS = [
    "max_sharpe_beats_equal_weight",
    "min_variance_shallower_drawdown",
]


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    rets = log_returns(load_prices_csv(PRICE_FILE))

    grid = sensitivity_grid(
        rets,
        LOOKBACKS,
        COSTS_BPS,
        CAPS,
        rebalance_every=REBALANCE_EVERY,
    )
    grid.to_csv(OUTPUT_DIR / "sensitivity_grid.csv", index=False)

    conclusions = conclusion_table(grid)
    conclusions.to_csv(OUTPUT_DIR / "sensitivity_conclusions.csv", index=False)

    print(f"Settings tested: {len(conclusions)}")
    for column in CONCLUSIONS:
        holds = int(conclusions[column].sum())
        print(f"\n{column}: holds in {holds} of {len(conclusions)} settings")
        fragile = conclusions.loc[~conclusions[column]]
        if not fragile.empty:
            print("Fragile settings (conclusion fails):")
            print(fragile[["lookback", "cap", "cost_bps"]].to_string(index=False))

    print(f"\nSaved grid to {OUTPUT_DIR / 'sensitivity_grid.csv'}")


if __name__ == "__main__":
    main()