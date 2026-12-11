"""Bootstrap the out-of-sample Sharpe difference: max Sharpe minus equal weight."""

from pathlib import Path

import numpy as np
import pandas as pd

from portfolio_lab.bootstrap import bootstrap_sharpe_difference, interval, sharpe_ratio
from portfolio_lab.data import load_prices_csv
from portfolio_lab.returns import log_returns
from portfolio_lab.sensitivity import make_rule
from portfolio_lab.validate import walk_forward_backtest

PRICE_FILE = Path("data/raw/indian_etf_prices_after_split_fix.csv")
OUTPUT_DIR = Path("reports/output")
TRAIN_DAYS = 504
TEST_DAYS = 126
COST_BPS = 10.0
CAP = 0.50
BLOCK_LENGTH = 21
N_RESAMPLES = 1000
SEED = 42  # Person A reruns with a different seed as a stability check.


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    rets = log_returns(load_prices_csv(PRICE_FILE))

    max_out, _ = walk_forward_backtest(
        rets, make_rule("max_sharpe", CAP), TRAIN_DAYS, TEST_DAYS, COST_BPS
    )
    eq_out, _ = walk_forward_backtest(
        rets, make_rule("equal_weight", CAP), TRAIN_DAYS, TEST_DAYS, COST_BPS
    )

    a = max_out["portfolio_return"].to_numpy()
    b = eq_out["portfolio_return"].to_numpy()

    observed = sharpe_ratio(a) - sharpe_ratio(b)
    diffs = bootstrap_sharpe_difference(a, b, BLOCK_LENGTH, N_RESAMPLES, SEED)
    low, high = interval(diffs)

    pd.DataFrame({"resample_difference": diffs}).to_csv(
        OUTPUT_DIR / "bootstrap_sharpe_diffs.csv", index=False
    )

    print(f"Out-of-sample days: {len(a)}")
    print(f"Observed Sharpe difference (max Sharpe minus equal weight): {observed:.3f}")
    print(f"90% interval (5th to 95th percentile): [{low:.3f}, {high:.3f}]")
    print(f"Zero inside interval: {'Yes' if low <= 0 <= high else 'No'}")
    print(f"Seed: {SEED}")


if __name__ == "__main__":
    main()