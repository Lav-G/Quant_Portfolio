
"""Walk-forward validation using 2022 onward as the primary holdout."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from portfolio_lab.backtest_metrics import calculate_metrics
from portfolio_lab.backtest_strategies import (
    equal_weight_rule,
    max_sharpe_rule,
    min_variance_rule,
)
from portfolio_lab.config import load_config
from portfolio_lab.data import load_prices_csv
from portfolio_lab.returns import log_returns
from portfolio_lab.validate import walk_forward_backtest


ROOT = Path(__file__).resolve().parents[1]
CONFIG = load_config()

PRICE_FILE = ROOT / CONFIG["data"]["price_file"]
OUTPUT_DIR = ROOT / "reports" / "output"

BACKTEST_CONFIG = CONFIG["backtest"]
VALIDATION_CONFIG = CONFIG["validation"]
RISK_CONFIG = CONFIG["risk"]

TRAIN_DAYS = int(VALIDATION_CONFIG["train_days"])
TEST_DAYS = int(VALIDATION_CONFIG["test_days"])
SPLIT_DATE = pd.Timestamp(VALIDATION_CONFIG["split_date"])

COST_BPS = float(BACKTEST_CONFIG["transaction_cost_bps"])
RISK_FREE_RATE = float(RISK_CONFIG["risk_free_rate"])

STRATEGIES = {
    "Equal weight": equal_weight_rule,
    "Min variance": min_variance_rule,
    "Max Sharpe": max_sharpe_rule,
}


def prepare_holdout_returns(
    returns: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.Timestamp, int]:
    """Keep the final training window before the split and all later returns."""

    pre_split = returns.loc[returns.index <= SPLIT_DATE]
    holdout = returns.loc[returns.index > SPLIT_DATE]

    if len(pre_split) < TRAIN_DAYS:
        raise ValueError(
            f"Only {len(pre_split)} pre-split observations are available; "
            f"{TRAIN_DAYS} are required."
        )

    if len(holdout) < TEST_DAYS:
        raise ValueError(
            f"Only {len(holdout)} holdout observations are available; "
            f"at least {TEST_DAYS} are required."
        )

    training_history = pre_split.tail(TRAIN_DAYS)
    selected_returns = pd.concat([training_history, holdout])

    if not selected_returns.index.is_unique:
        raise ValueError("Selected return dates are not unique.")

    return (
        selected_returns,
        holdout.index[0],
        len(holdout),
    )


def main() -> None:
    """Run continuous walk-forward tests on the 2022-onward holdout."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    prices = load_prices_csv(PRICE_FILE)
    all_returns = log_returns(prices)

    returns, actual_holdout_start, holdout_observations = (
        prepare_holdout_returns(all_returns)
    )

    complete_test_blocks = holdout_observations // TEST_DAYS
    used_test_observations = complete_test_blocks * TEST_DAYS
    unused_observations = (
        holdout_observations - used_test_observations
    )

    if complete_test_blocks == 0:
        raise ValueError(
            "The holdout does not contain one complete test block."
        )

    print("2022-ONWARD WALK-FORWARD VALIDATION")
    print("=" * 65)
    print(f"Price data: {PRICE_FILE.name}")
    print(f"Configured split date: {SPLIT_DATE.date()}")
    print(f"Actual first holdout return: {actual_holdout_start.date()}")
    print(f"Training window: {TRAIN_DAYS} trading days")
    print(f"Test window: {TEST_DAYS} trading days")
    print(f"Transaction cost: {COST_BPS:g} bps")
    print(f"Risk-free rate: {RISK_FREE_RATE:.4%}")
    print(f"Holdout observations: {holdout_observations}")
    print(f"Complete test blocks: {complete_test_blocks}")
    print(f"Observations used in test blocks: {used_test_observations}")
    print(f"Unused final observations: {unused_observations}")
    print("=" * 65)

    fig, ax = plt.subplots(figsize=(10, 6))
    metrics = {}

    for label, rule in STRATEGIES.items():
        slug = label.lower().replace(" ", "_")

        out, fitted = walk_forward_backtest(
            returns,
            rule,
            TRAIN_DAYS,
            TEST_DAYS,
            COST_BPS,
        )

        out.to_csv(
            OUTPUT_DIR / f"walk_forward_{slug}.csv"
        )

        fitted.to_csv(
            OUTPUT_DIR / f"walk_forward_fitted_{slug}.csv",
            index=False,
        )

        metrics[label] = calculate_metrics(
            out,
            risk_free_rate=RISK_FREE_RATE,
        )

        ax.plot(
            out.index,
            out["portfolio_value"],
            label=label,
        )

        print(
            f"{label}: test period "
            f"{out.index[0].date()} to {out.index[-1].date()}"
        )

    ax.set_title(
        "2022-Onward Out-of-Sample Walk-Forward Performance"
    )
    ax.set_xlabel("Date")
    ax.set_ylabel("Portfolio value (starts at 1)")
    ax.legend()
    ax.grid(alpha=0.3)

    fig.tight_layout()
    chart_path = OUTPUT_DIR / "walk_forward_growth.png"
    fig.savefig(chart_path, dpi=150)
    plt.close(fig)

    table = pd.DataFrame(metrics).T
    metrics_path = OUTPUT_DIR / "walk_forward_metrics.csv"
    table.to_csv(metrics_path)

    print("\nOUT-OF-SAMPLE PERFORMANCE")
    print(table.round(4).to_string())

    print(f"\nSaved metrics to {metrics_path}")
    print(f"Saved chart to {chart_path}")


if __name__ == "__main__":
    main()
