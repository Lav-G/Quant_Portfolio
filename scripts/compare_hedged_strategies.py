
"""Compare hedged and unhedged portfolio allocation strategies."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from portfolio_lab.backtest import run_backtest
from portfolio_lab.backtest_metrics import calculate_metrics
from portfolio_lab.backtest_strategies import (
    equal_weight_rule,
    min_variance_rule,
    max_sharpe_rule,
)
from portfolio_lab.config import load_config, risk_free_rate
from portfolio_lab.data import load_prices_csv
from portfolio_lab.hedging import apply_protective_put_hedge
from portfolio_lab.returns import log_returns


ROOT = Path(__file__).resolve().parents[1]
CONFIG = load_config()

PRICE_FILE = ROOT / CONFIG["data"]["price_file"]

OUTPUT_DIR = ROOT / "reports" / "output"

SUMMARY_FILE = OUTPUT_DIR / "hedged_strategy_comparison.csv"
GROWTH_CHART_FILE = OUTPUT_DIR / "hedged_strategy_growth.png"
DRAWDOWN_CHART_FILE = OUTPUT_DIR / "hedged_strategy_drawdowns.png"

LOOKBACK = int(CONFIG["backtest"]["lookback_days"])
REBALANCE_DAYS = int(CONFIG["backtest"]["rebalance_days"])
TRANSACTION_COST_BPS = float(
    CONFIG["backtest"]["transaction_cost_bps"]
)

RISK_FREE_RATE = risk_free_rate()

HEDGE_CONFIG = CONFIG["options"]

HEDGE_MATURITY_DAYS = int(
    HEDGE_CONFIG["hedge_maturity_trading_days"]
)

HEDGE_ROLL_DAYS = int(
    HEDGE_CONFIG["hedge_roll_trading_days"]
)

STRATEGIES = {
    "Equal Weight": equal_weight_rule,
    "Minimum Variance": min_variance_rule,
    "Maximum Sharpe": max_sharpe_rule,
}


def calculate_drawdowns(values: pd.Series) -> pd.Series:
    """Calculate drawdowns, including the initial portfolio value."""

    initial_date = values.index[0] - pd.Timedelta(days=1)

    values_with_initial = pd.concat(
        [
            pd.Series([1.0], index=[initial_date]),
            values,
        ]
    )

    running_peak = values_with_initial.cummax()
    drawdowns = values_with_initial / running_peak - 1.0

    return drawdowns.iloc[1:]


def main() -> None:
    """Compare hedged and unhedged portfolio strategies."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    prices = load_prices_csv(PRICE_FILE)
    daily_log_returns = log_returns(prices)

    if len(daily_log_returns) <= LOOKBACK:
        raise ValueError(
            f"Not enough return observations. Need more than {LOOKBACK}."
        )

    print("HEDGED VS. UNHEDGED PORTFOLIO COMPARISON")
    print("=" * 75)
    print(f"Price data: {PRICE_FILE.name}")
    print(f"Number of ETFs: {len(daily_log_returns.columns)}")
    print(f"Return observations: {len(daily_log_returns)}")
    print(f"Lookback: {LOOKBACK} trading days")
    print(f"Rebalancing: every {REBALANCE_DAYS} trading days")
    print(f"Transaction cost: {TRANSACTION_COST_BPS:g} bps")
    print(f"Annual risk-free rate: {RISK_FREE_RATE:.2%}")
    print(f"Put maturity: {HEDGE_MATURITY_DAYS} trading days")
    print(f"Put roll interval: {HEDGE_ROLL_DAYS} trading days")
    print("=" * 75)

    metric_rows = []
    growth_series = {}
    drawdown_series = {}

    for strategy_name, strategy_function in STRATEGIES.items():
        print(f"\nRunning {strategy_name}...")

        unhedged = run_backtest(
            log_rets=daily_log_returns,
            weight_fn=strategy_function,
            lookback=LOOKBACK,
            rebalance_every=REBALANCE_DAYS,
            cost_bps=TRANSACTION_COST_BPS,
        )

        hedged = apply_protective_put_hedge(
            results=unhedged,
            risk_free_rate=RISK_FREE_RATE,
            volatility_lookback=LOOKBACK,
            maturity_days=HEDGE_MATURITY_DAYS,
            roll_days=HEDGE_ROLL_DAYS,
        )

        unhedged_metrics = calculate_metrics(
            unhedged,
            risk_free_rate=RISK_FREE_RATE,
        )

        hedged_metrics_input = pd.DataFrame(
            {
                "portfolio_return": hedged["hedged_portfolio_return"],
                "portfolio_value": hedged["hedged_portfolio_value"],
                "turnover": unhedged["turnover"],
            },
            index=hedged.index,
        )

        hedged_metrics = calculate_metrics(
            hedged_metrics_input,
            risk_free_rate=RISK_FREE_RATE,
        )

        unhedged_value = float(
            unhedged["portfolio_value"].iloc[-1]
        )

        hedged_value = float(
            hedged["hedged_portfolio_value"].iloc[-1]
        )

        for hedge_status, metrics, final_value in [
            ("Unhedged", unhedged_metrics, unhedged_value),
            ("Protective Put", hedged_metrics, hedged_value),
        ]:
            row = dict(metrics)

            row["Strategy"] = strategy_name
            row["Portfolio"] = hedge_status
            row["Final Portfolio Value"] = final_value
            row["Total Return"] = final_value - 1.0
            row["Observations"] = len(unhedged)

            metric_rows.append(row)

        growth_series[f"{strategy_name} — Unhedged"] = (
            unhedged["portfolio_value"]
        )

        growth_series[f"{strategy_name} — Protective Put"] = (
            hedged["hedged_portfolio_value"]
        )

        drawdown_series[f"{strategy_name} — Unhedged"] = (
            calculate_drawdowns(unhedged["portfolio_value"])
        )

        drawdown_series[f"{strategy_name} — Protective Put"] = (
            calculate_drawdowns(hedged["hedged_portfolio_value"])
        )

    comparison = pd.DataFrame(metric_rows)

    comparison = comparison.set_index(
        ["Strategy", "Portfolio"]
    )

    column_order = [
        "Final Portfolio Value",
        "Total Return",
        "CAGR",
        "Annualized Volatility",
        "Sharpe Ratio",
        "Maximum Drawdown",
        "Total Turnover",
        "Observations",
    ]

    comparison = comparison[column_order]
    comparison.to_csv(SUMMARY_FILE)

    growth = pd.DataFrame(growth_series)

    ax = growth.plot(
        figsize=(14, 8),
        linewidth=1.4,
    )

    ax.set_title(
        "Portfolio Growth: Unhedged vs. Protective Put"
    )
    ax.set_xlabel("Date")
    ax.set_ylabel("Portfolio Value (Initial Capital = 1)")
    ax.grid(True, alpha=0.3)
    ax.legend(title="Strategy and Hedge", fontsize=8)

    plt.tight_layout()
    plt.savefig(GROWTH_CHART_FILE, dpi=150)
    plt.close()

    drawdowns = pd.DataFrame(drawdown_series)

    ax = drawdowns.plot(
        figsize=(14, 8),
        linewidth=1.2,
    )

    ax.set_title(
        "Portfolio Drawdowns: Unhedged vs. Protective Put"
    )
    ax.set_xlabel("Date")
    ax.set_ylabel("Drawdown")
    ax.grid(True, alpha=0.3)
    ax.legend(title="Strategy and Hedge", fontsize=8)

    plt.tight_layout()
    plt.savefig(DRAWDOWN_CHART_FILE, dpi=150)
    plt.close()

    print("\n\nHEDGED VS. UNHEDGED PERFORMANCE")
    print("=" * 110)
    print(
        comparison.to_string(
            float_format=lambda value: f"{value:,.4f}"
        )
    )

    print("\nSaved comparison table:")
    print(SUMMARY_FILE)

    print("\nSaved portfolio growth chart:")
    print(GROWTH_CHART_FILE)

    print("\nSaved drawdown comparison chart:")
    print(DRAWDOWN_CHART_FILE)


if __name__ == "__main__":
    main()
