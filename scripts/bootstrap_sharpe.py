
"""Bootstrap the out-of-sample Sharpe difference: max Sharpe minus equal weight."""

from pathlib import Path
from typing import cast

import pandas as pd

from portfolio_lab.bootstrap import (
    bootstrap_sharpe_difference,
    interval,
    sharpe_ratio,
)
from portfolio_lab.config import load_config, risk_free_rate
from portfolio_lab.data import load_prices_csv
from portfolio_lab.returns import log_returns
from portfolio_lab.sensitivity import make_rule
from portfolio_lab.validate import walk_forward_backtest


ROOT = Path(__file__).resolve().parents[1]
CONFIG = load_config()

PRICE_FILE = ROOT / CONFIG["data"]["price_file"]
OUTPUT_DIR = ROOT / "reports" / "output"

TRAIN_DAYS = int(CONFIG["validation"]["train_days"])
TEST_DAYS = int(CONFIG["validation"]["test_days"])
COST_BPS = float(CONFIG["backtest"]["transaction_cost_bps"])
CAP = float(CONFIG["backtest"]["max_weight"])

BLOCK_LENGTH = int(CONFIG["bootstrap"]["block_length"])
N_RESAMPLES = int(CONFIG["bootstrap"]["n_resamples"])
SEED = int(CONFIG["bootstrap"]["seed"])

RISK_FREE_RATE = risk_free_rate()


def main() -> None:
    """Run walk-forward backtests and bootstrap their Sharpe difference."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    rets = log_returns(load_prices_csv(PRICE_FILE))

    max_out, _ = walk_forward_backtest(
        rets,
        make_rule("max_sharpe", CAP),
        TRAIN_DAYS,
        TEST_DAYS,
        COST_BPS,
    )

    eq_out, _ = walk_forward_backtest(
        rets,
        make_rule("equal_weight", CAP),
        TRAIN_DAYS,
        TEST_DAYS,
        COST_BPS,
    )

    a = max_out["portfolio_return"].to_numpy()
    b = eq_out["portfolio_return"].to_numpy()

    if len(a) != len(b):
        raise ValueError("The two strategies must cover the same out-of-sample days.")

    observed = (
        sharpe_ratio(a, RISK_FREE_RATE)
        - sharpe_ratio(b, RISK_FREE_RATE)
    )

    differences = bootstrap_sharpe_difference(
        a,
        b,
        block_length=BLOCK_LENGTH,
        n_resamples=N_RESAMPLES,
        seed=SEED,
        risk_free_rate=RISK_FREE_RATE,
    )

    low, high = interval(differences)

    output_file = OUTPUT_DIR / "bootstrap_sharpe_diffs.csv"

    pd.DataFrame(
        {"resample_difference": differences}
    ).to_csv(output_file, index=False)

    print("OUT-OF-SAMPLE SHARPE BOOTSTRAP")
    print("=" * 65)
    print(f"Out-of-sample days: {len(a)}")
    print(f"Annual risk-free rate: {RISK_FREE_RATE:.2%}")
    print(f"Observed Sharpe difference: {observed:.3f}")
    print(f"90% interval (5th to 95th percentile): [{low:.3f}, {high:.3f}]")
    print(f"Zero inside interval: {'Yes' if low <= 0 <= high else 'No'}")
    print(f"Block length: {BLOCK_LENGTH} trading days")
    print(f"Bootstrap resamples: {N_RESAMPLES}")
    print(f"Seed: {SEED}")
    print(f"\nSaved bootstrap results to: {output_file}")


if __name__ == "__main__":
    main()
