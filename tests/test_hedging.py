
"""Tests for the protective put portfolio hedge."""

import numpy as np
import pandas as pd
import pytest

from portfolio_lab.hedging import apply_protective_put_hedge


def make_backtest_results(
    number_of_days: int = 320,
    daily_return: float = 0.0005,
) -> pd.DataFrame:
    """Create deterministic synthetic backtest results with volatility."""

    day_numbers = np.arange(number_of_days)

    # Introduce deterministic daily fluctuations so the portfolio has
    # non-zero historical volatility and the put has a meaningful premium.
    returns = (
        daily_return
        + 0.008 * np.sin(day_numbers * 0.35)
        + 0.004 * np.cos(day_numbers * 0.17)
    )

    portfolio_values = np.cumprod(1.0 + returns)

    return pd.DataFrame(
        {
            "portfolio_return": returns,
            "portfolio_value": portfolio_values,
            "turnover": np.zeros(number_of_days),
        },
        index=pd.bdate_range(
            "2024-01-01",
            periods=number_of_days,
        ),
    )


def run_hedge(results: pd.DataFrame) -> pd.DataFrame:
    """Run the hedge with the project's default research assumptions."""

    return apply_protective_put_hedge(
        results=results,
        risk_free_rate=0.0831,
        volatility_lookback=252,
        maturity_days=63,
        roll_days=21,
        strike_moneyness=0.95,
        hedge_fraction=1.0,
    )


def test_hedge_preserves_original_backtest_columns():
    results = make_backtest_results()

    hedged = run_hedge(results)

    for column in results.columns:
        pd.testing.assert_series_equal(
            hedged[column],
            results[column],
        )


def test_hedge_adds_expected_columns():
    results = make_backtest_results()

    hedged = run_hedge(results)

    expected_columns = {
        "unhedged_portfolio_value",
        "hedge_option_value",
        "hedge_cash",
        "hedged_portfolio_value",
        "hedged_portfolio_return",
        "hedge_strike",
        "hedge_volatility",
        "hedge_active",
        "hedge_entry",
    }

    assert expected_columns.issubset(hedged.columns)


def test_hedge_waits_for_full_volatility_history():
    results = make_backtest_results()

    hedged = run_hedge(results)

    assert not hedged["hedge_active"].iloc[:251].any()
    assert hedged["hedge_active"].iloc[251]


def test_hedge_is_initially_value_neutral():
    results = make_backtest_results()

    hedged = run_hedge(results)

    first_entry = hedged.index[hedged["hedge_entry"]][0]
    row = hedged.loc[first_entry]

    assert row["hedge_active"]
    assert row["hedge_option_value"] > 0.0

    assert row["hedge_cash"] + row["hedge_option_value"] == pytest.approx(
        0.0,
        abs=1e-10,
    )

    assert row["hedged_portfolio_value"] == pytest.approx(
        row["unhedged_portfolio_value"],
        rel=1e-10,
    )


def test_hedge_uses_configured_strike_moneyness():
    results = make_backtest_results()

    hedged = run_hedge(results)

    first_entry = hedged.index[hedged["hedge_entry"]][0]
    row = hedged.loc[first_entry]

    expected_strike = (
        row["unhedged_portfolio_value"] * 0.95
    )

    assert row["hedge_strike"] == pytest.approx(expected_strike)


def test_hedge_rolls_at_configured_interval():
    results = make_backtest_results()

    hedged = run_hedge(results)

    entry_positions = np.flatnonzero(
        hedged["hedge_entry"].to_numpy()
    )

    assert len(entry_positions) >= 3

    np.testing.assert_array_equal(
        np.diff(entry_positions),
        np.full(
            len(entry_positions) - 1,
            21,
        ),
    )


def test_option_values_are_never_negative():
    results = make_backtest_results()

    hedged = run_hedge(results)

    assert (hedged["hedge_option_value"] >= 0.0).all()


def test_hedged_values_are_positive_and_finite():
    results = make_backtest_results()

    hedged = run_hedge(results)

    assert np.isfinite(
        hedged["hedged_portfolio_value"]
    ).all()

    assert (hedged["hedged_portfolio_value"] > 0.0).all()


def test_hedged_returns_are_finite():
    results = make_backtest_results()

    hedged = run_hedge(results)

    assert np.isfinite(
        hedged["hedged_portfolio_return"]
    ).all()


def test_hedge_parameters_are_recorded():
    results = make_backtest_results()

    hedged = run_hedge(results)

    parameters = hedged.attrs["hedge_parameters"]

    assert parameters["risk_free_rate"] == pytest.approx(0.0831)
    assert parameters["volatility_lookback"] == 252
    assert parameters["maturity_days"] == 63
    assert parameters["roll_days"] == 21
    assert parameters["strike_moneyness"] == pytest.approx(0.95)
    assert parameters["hedge_fraction"] == pytest.approx(1.0)


def test_hedge_rejects_missing_columns():
    results = make_backtest_results().drop(
        columns=["portfolio_value"]
    )

    with pytest.raises(ValueError, match="Missing required columns"):
        run_hedge(results)


def test_hedge_rejects_empty_results():
    results = make_backtest_results().iloc[0:0]

    with pytest.raises(ValueError, match="at least one row"):
        run_hedge(results)


def test_hedge_rejects_insufficient_history():
    results = make_backtest_results(number_of_days=100)

    with pytest.raises(ValueError, match="Not enough observations"):
        run_hedge(results)


@pytest.mark.parametrize(
    "parameter,value",
    [
        ("volatility_lookback", 1),
        ("maturity_days", 1),
        ("roll_days", 0),
        ("roll_days", 63),
        ("strike_moneyness", 0.0),
        ("strike_moneyness", 1.1),
        ("hedge_fraction", 0.0),
        ("hedge_fraction", 1.1),
        ("risk_free_rate", np.nan),
    ],
)
def test_hedge_rejects_invalid_parameters(parameter, value):
    results = make_backtest_results()

    parameters = {
        "results": results,
        "risk_free_rate": 0.0831,
        "volatility_lookback": 252,
        "maturity_days": 63,
        "roll_days": 21,
        "strike_moneyness": 0.95,
        "hedge_fraction": 1.0,
    }

    parameters[parameter] = value

    with pytest.raises((ValueError, TypeError)):
        apply_protective_put_hedge(**parameters)


def test_hedge_rejects_non_datetime_index():
    results = make_backtest_results()
    results.index = range(len(results))

    with pytest.raises(TypeError, match="DatetimeIndex"):
        run_hedge(results)


def test_hedge_rejects_unsorted_dates():
    results = make_backtest_results()
    results = results.iloc[::-1]

    with pytest.raises(ValueError, match="sorted"):
        run_hedge(results)
