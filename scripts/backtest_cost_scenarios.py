"""Compare transaction costs and rebalance schedules on the ETF data."""

from pathlib import Path

import pandas as pd

from portfolio_lab.backtest import run_backtest
from portfolio_lab.data import load_prices_csv
from portfolio_lab.returns import log_returns


ROOT = Path(__file__).resolve().parents[1]
PRICE_FILE = ROOT / "data" / "raw" / "indian_etf_prices_after_split_fix.csv"
OUTPUT_FILE = ROOT / "reports" / "output" / "backtest_cost_scenarios.csv"

LOOKBACK = 252
BASE_COST_BPS = 10
BASE_REBALANCE_DAYS = 21


def equal_weight_rule(history: pd.DataFrame) -> pd.Series:
    """Give every ETF the same target portfolio weight."""
    return pd.Series(
        1.0 / len(history.columns),
        index=history.columns,
    )


def main() -> None:
    prices = load_prices_csv(PRICE_FILE)
    daily_log_returns = log_returns(prices)

    # Compare costs at the default monthly schedule, then compare schedules
    # using the base 10-basis-point cost.
    scenarios = [
        ("21 days, 0 bps", 0, 21),
        ("21 days, 10 bps", 10, 21),
        ("21 days, 50 bps", 50, 21),
        ("5 days, 10 bps", BASE_COST_BPS, 5),
        ("63 days, 10 bps", BASE_COST_BPS, 63),
    ]

    rows = []

    for label, cost_bps, rebalance_days in scenarios:
        result = run_backtest(
            log_rets=daily_log_returns,
            weight_fn=equal_weight_rule,
            lookback=LOOKBACK,
            rebalance_every=rebalance_days,
            cost_bps=cost_bps,
        )

        final_value = float(result["portfolio_value"].iloc[-1])

        rows.append(
            {
                "scenario": label,
                "cost_bps": cost_bps,
                "rebalance_every_days": rebalance_days,
                "observations": len(result),
                "final_value_from_1": final_value,
                "total_return": final_value - 1.0,
                "total_turnover": float(result["turnover"].sum()),
            }
        )

    summary = pd.DataFrame(rows)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(OUTPUT_FILE, index=False)

    print(summary.to_string(index=False, float_format=lambda value: f"{value:.6f}"))
    print(f"\nSaved results to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()