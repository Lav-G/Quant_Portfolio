import numpy as np
import pandas as pd
import pytest

from portfolio_lab.backtest import run_backtest


def equal_weight_rule(history: pd.DataFrame) -> pd.Series:
    """Give every asset an equal target weight."""
    return pd.Series(
        1.0 / len(history.columns),
        index=history.columns,
    )


def alternating_weight_rule():
    """Switch all investment between assets on each call."""
    calls = 0

    def choose_weights(history: pd.DataFrame) -> pd.Series:
        nonlocal calls
        selected_asset = calls % len(history.columns)
        calls += 1

        weights = np.zeros(len(history.columns))
        weights[selected_asset] = 1.0

        return pd.Series(weights, index=history.columns)

    return choose_weights


def first_decision_for(log_rets: pd.DataFrame) -> pd.Series:
    """Run a backtest and return the first target weights it chooses."""
    decisions = []

    def mean_based_rule(history: pd.DataFrame) -> pd.Series:
        average_aaa_return = float(history["AAA"].mean())
        aaa_weight = 0.8 if average_aaa_return > 0 else 0.2

        weights = pd.Series(
            {
                "AAA": aaa_weight,
                "BBB": 1.0 - aaa_weight,
            }
        )
        decisions.append(weights)
        return weights

    run_backtest(
        log_rets=log_rets,
        weight_fn=mean_based_rule,
        lookback=3,
        rebalance_every=1,
        cost_bps=0,
    )

    return decisions[0]


def test_backtest_matches_hand_calculation_for_two_assets():
    dates = pd.bdate_range("2024-01-01", periods=4, name="Date")
    log_rets = pd.DataFrame(
        {
            "AAA": [0.0, 0.0, np.log1p(0.10), 0.0],
            "BBB": [0.0, 0.0, 0.0, 0.0],
        },
        index=dates,
    )

    result = run_backtest(
        log_rets=log_rets,
        weight_fn=equal_weight_rule,
        lookback=2,
        rebalance_every=21,
        cost_bps=0,
    )

    assert result.index.equals(dates[2:])
    assert len(result) == 2
    assert result.loc[dates[2], "portfolio_return"] == pytest.approx(0.05)
    assert result.loc[dates[2], "portfolio_value"] == pytest.approx(1.05)
    assert result.loc[dates[2], "turnover"] == pytest.approx(1.0)
    assert result.loc[dates[3], "portfolio_value"] == pytest.approx(1.05)
    assert result.loc[dates[3], "turnover"] == pytest.approx(0.0)


def test_weights_drift_between_rebalances():
    dates = pd.bdate_range("2024-01-01", periods=4, name="Date")
    log_rets = pd.DataFrame(
        {
            "AAA": [0.0, np.log1p(0.10), 0.0, 0.0],
            "BBB": [0.0, 0.0, 0.0, 0.0],
        },
        index=dates,
    )

    result = run_backtest(
        log_rets=log_rets,
        weight_fn=equal_weight_rule,
        lookback=1,
        rebalance_every=2,
        cost_bps=0,
    )

    assert result.index.equals(dates[1:])
    assert len(result) == 3
    assert result.loc[dates[1], "portfolio_value"] == pytest.approx(1.05)
    assert result.loc[dates[2], "portfolio_value"] == pytest.approx(1.05)
    assert result.loc[dates[2], "turnover"] == pytest.approx(0.0)
    assert result.loc[dates[3], "turnover"] == pytest.approx(1.0 / 21.0)
    assert result.loc[dates[3], "portfolio_value"] == pytest.approx(1.05)


def test_higher_transaction_cost_lowers_final_value():
    dates = pd.bdate_range("2024-01-01", periods=4, name="Date")
    log_rets = pd.DataFrame(
        {
            "AAA": [0.0, 0.0, 0.0, 0.0],
            "BBB": [0.0, 0.0, 0.0, 0.0],
        },
        index=dates,
    )

    results = {
        cost_bps: run_backtest(
            log_rets=log_rets,
            weight_fn=alternating_weight_rule(),
            lookback=1,
            rebalance_every=1,
            cost_bps=cost_bps,
        )
        for cost_bps in [0, 10, 50]
    }

    final_values = {
        cost_bps: result["portfolio_value"].iloc[-1]
        for cost_bps, result in results.items()
    }

    assert final_values[0] > final_values[10] > final_values[50]
    np.testing.assert_allclose(
        results[10]["turnover"].to_numpy(),
        [1.0, 2.0, 2.0],
    )


def test_weight_function_only_receives_dates_before_each_decision():
    dates = pd.bdate_range("2024-01-01", periods=8, name="Date")
    log_rets = pd.DataFrame(
        0.0,
        index=dates,
        columns=["AAA", "BBB"],
    )
    observed_last_history_dates = []

    def record_history_date(history: pd.DataFrame) -> pd.Series:
        observed_last_history_dates.append(history.index[-1])
        return equal_weight_rule(history)

    run_backtest(
        log_rets=log_rets,
        weight_fn=record_history_date,
        lookback=3,
        rebalance_every=2,
        cost_bps=0,
    )

    # Decisions are made on dates 3, 5, and 7, using data through the prior day.
    assert observed_last_history_dates == [
        dates[2],
        dates[4],
        dates[6],
    ]


def test_changing_future_returns_does_not_change_first_decision():
    dates = pd.bdate_range("2024-01-01", periods=10, name="Date")
    original = pd.DataFrame(
        {
            "AAA": [0.0, 0.0, 0.03, 0.01, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "BBB": [0.0] * 10,
        },
        index=dates,
    )

    changed_future = original.copy()
    first_decision_day = dates[3]
    changed_future.loc[dates[4]:, "AAA"] = -0.5

    original_first_decision = first_decision_for(original)
    changed_first_decision = first_decision_for(changed_future)

    pd.testing.assert_series_equal(
        original_first_decision,
        changed_first_decision,
    )

def test_future_returns_do_not_change_a_later_decision():
    dates = pd.bdate_range("2024-01-01", periods=10, name="Date")

    original = pd.DataFrame(
        {
            "AAA": [0.01, 0.02, -0.01, 0.01, 0.02,
                    0.01, 0.02, -0.01, 0.01, 0.02],
            "BBB": [0.0] * 10,
        },
        index=dates,
    )

    changed_future = original.copy()

    # Change returns from the sixth date onward.
    changed_future.loc[dates[5]:, "AAA"] = -0.5

    def collect_decisions(data):
        decisions = {}

        def rule(history):
            average = history["AAA"].mean()
            aaa_weight = 0.8 if average > 0 else 0.2

            weights = pd.Series(
                {
                    "AAA": aaa_weight,
                    "BBB": 1.0 - aaa_weight,
                }
            )

            decisions[history.index[-1]] = weights
            return weights

        run_backtest(
            log_rets=data,
            weight_fn=rule,
            lookback=3,
            rebalance_every=2,
            cost_bps=0,
        )

        return decisions

    original_decisions = collect_decisions(original)
    changed_decisions = collect_decisions(changed_future)

    # The second decision uses history only through the fifth date.
    pd.testing.assert_series_equal(
        original_decisions[dates[4]],
        changed_decisions[dates[4]],
    )
