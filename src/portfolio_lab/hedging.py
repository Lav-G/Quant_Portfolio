
"""Protective put hedging for portfolio backtest results.

The portfolio NAV is treated as the underlying index level. A theoretical
European put is purchased at a fixed percentage below NAV and periodically
rolled. Options are marked to market using Black-Scholes.

This is a research simulation, not an execution or exchange-trading model.
"""

from numbers import Integral

import numpy as np
import pandas as pd

from portfolio_lab.options import black_scholes_price
from portfolio_lab.returns import TRADING_DAYS


def apply_protective_put_hedge(
    results: pd.DataFrame,
    risk_free_rate: float,
    volatility_lookback: int = 252,
    maturity_days: int = 63,
    roll_days: int = 21,
    strike_moneyness: float = 0.95,
    hedge_fraction: float = 1.0,
) -> pd.DataFrame:
    """Apply a rolling protective-put overlay to portfolio backtest results.

    The hedge is initiated only after sufficient historical portfolio returns
    are available. Volatility is estimated from trailing daily returns and
    remains fixed for each individual option until that option is rolled.

    The option premium is deducted from a cash account. The option is also
    included at its theoretical mark-to-market value, so buying an option at
    fair value does not create an artificial immediate loss.

    Args:
        results: Backtest DataFrame containing portfolio_return,
            portfolio_value, and turnover.
        risk_free_rate: Annual continuously compounded rate used by
            Black-Scholes and the hedge cash account.
        volatility_lookback: Number of trailing daily returns used to
            estimate annualized volatility.
        maturity_days: Option maturity in trading days.
        roll_days: Number of trading days between hedge renewals.
        strike_moneyness: Put strike as a fraction of NAV at purchase.
            For example, 0.95 means a strike 5% below NAV.
        hedge_fraction: Fraction of portfolio exposure protected, from
            greater than zero up to 1.0.

    Returns:
        A copy of the backtest results with additional hedge and hedged
        portfolio columns.
    """

    required_columns = {
        "portfolio_return",
        "portfolio_value",
        "turnover",
    }

    if not isinstance(results, pd.DataFrame):
        raise TypeError("results must be a pandas DataFrame.")

    missing = required_columns.difference(results.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}"
        )

    if results.empty:
        raise ValueError("results must contain at least one row.")

    if not isinstance(results.index, pd.DatetimeIndex):
        raise TypeError("results must have a DatetimeIndex.")

    if not results.index.is_unique:
        raise ValueError("Result dates must be unique.")

    if not results.index.is_monotonic_increasing:
        raise ValueError(
            "Result dates must be sorted in increasing order."
        )

    if isinstance(volatility_lookback, bool) or not isinstance(
        volatility_lookback, Integral
    ):
        raise TypeError("volatility_lookback must be a whole number.")

    if isinstance(maturity_days, bool) or not isinstance(
        maturity_days, Integral
    ):
        raise TypeError("maturity_days must be a whole number.")

    if isinstance(roll_days, bool) or not isinstance(
        roll_days, Integral
    ):
        raise TypeError("roll_days must be a whole number.")

    if volatility_lookback < 2:
        raise ValueError("volatility_lookback must be at least 2.")

    if maturity_days < 2:
        raise ValueError("maturity_days must be at least 2.")

    if roll_days < 1:
        raise ValueError("roll_days must be at least 1.")

    if roll_days >= maturity_days:
        raise ValueError(
            "roll_days must be shorter than maturity_days."
        )

    if not np.isfinite(risk_free_rate):
        raise ValueError("risk_free_rate must be finite.")

    if risk_free_rate <= -1.0:
        raise ValueError("risk_free_rate must be greater than -1.")

    if not np.isfinite(strike_moneyness):
        raise ValueError("strike_moneyness must be finite.")

    if not 0.0 < strike_moneyness <= 1.0:
        raise ValueError(
            "strike_moneyness must be greater than 0 and at most 1."
        )

    if not np.isfinite(hedge_fraction):
        raise ValueError("hedge_fraction must be finite.")

    if not 0.0 < hedge_fraction <= 1.0:
        raise ValueError(
            "hedge_fraction must be greater than 0 and at most 1."
        )

    try:
        values = results[
            ["portfolio_return", "portfolio_value", "turnover"]
        ].to_numpy(dtype=float)
    except (TypeError, ValueError) as error:
        raise ValueError("Backtest columns must be numeric.") from error

    if not np.isfinite(values).all():
        raise ValueError("Backtest columns must contain finite values.")

    daily_returns = results["portfolio_return"].to_numpy(dtype=float)
    portfolio_values = results["portfolio_value"].to_numpy(dtype=float)

    if (daily_returns <= -1.0).any():
        raise ValueError("Daily portfolio returns must be greater than -1.")

    if (portfolio_values <= 0.0).any():
        raise ValueError("Portfolio values must be positive.")

    if (results["turnover"].to_numpy(dtype=float) < 0.0).any():
        raise ValueError("Turnover cannot be negative.")

    if len(results) < volatility_lookback:
        raise ValueError(
            "Not enough observations for the volatility lookback."
        )

    number_of_rows = len(results)

    option_values = np.zeros(number_of_rows, dtype=float)
    cash_values = np.zeros(number_of_rows, dtype=float)
    hedged_values = np.zeros(number_of_rows, dtype=float)
    hedged_returns = np.zeros(number_of_rows, dtype=float)

    strikes = np.full(number_of_rows, np.nan, dtype=float)
    option_volatilities = np.full(number_of_rows, np.nan, dtype=float)

    hedge_active = np.zeros(number_of_rows, dtype=bool)
    hedge_entries = np.zeros(number_of_rows, dtype=bool)

    cash_balance = 0.0
    position = None

    daily_cash_growth = np.exp(
        risk_free_rate / TRADING_DAYS
    )

    def option_market_value(
        spot: float,
        strike: float,
        remaining_days: int,
        volatility: float,
    ) -> float:
        """Return the theoretical value of one portfolio-index put."""

        if remaining_days <= 0:
            return float(max(strike - spot, 0.0))

        return black_scholes_price(
            spot=spot,
            strike=strike,
            maturity=remaining_days / TRADING_DAYS,
            rate=risk_free_rate,
            volatility=volatility,
            option_type="put",
        )

    first_hedge_day = volatility_lookback - 1

    for row_number in range(number_of_rows):
        # Cash from the previous close earns the configured risk-free rate.
        if row_number > 0:
            cash_balance *= daily_cash_growth

        spot = float(portfolio_values[row_number])

        # No hedge is opened until a full volatility history is available.
        if row_number >= first_hedge_day:

            # Sell the existing option and purchase a new one on roll days.
            if (
                position is not None
                and row_number - position["entry_index"] >= roll_days
            ):
                old_remaining_days = (
                    maturity_days
                    - (row_number - position["entry_index"])
                )

                old_option_price = option_market_value(
                    spot=spot,
                    strike=position["strike"],
                    remaining_days=old_remaining_days,
                    volatility=position["volatility"],
                )

                cash_balance += (
                    hedge_fraction * old_option_price
                )

                position = None

            # Open a new protective put when no option is held.
            if position is None:
                history_start = (
                    row_number - volatility_lookback + 1
                )

                trailing_returns = daily_returns[
                    history_start:row_number + 1
                ]

                annualized_volatility = float(
                    np.std(trailing_returns, ddof=1)
                    * np.sqrt(TRADING_DAYS)
                )

                strike = spot * strike_moneyness

                premium = option_market_value(
                    spot=spot,
                    strike=strike,
                    remaining_days=maturity_days,
                    volatility=annualized_volatility,
                )

                cash_balance -= hedge_fraction * premium

                position = {
                    "entry_index": row_number,
                    "strike": strike,
                    "volatility": annualized_volatility,
                }

                hedge_entries[row_number] = True

            # Mark the currently held option to market.
            elapsed_days = (
                row_number - position["entry_index"]
            )

            remaining_days = maturity_days - elapsed_days

            current_option_price = option_market_value(
                spot=spot,
                strike=position["strike"],
                remaining_days=remaining_days,
                volatility=position["volatility"],
            )

            option_values[row_number] = (
                hedge_fraction * current_option_price
            )

            strikes[row_number] = position["strike"]
            option_volatilities[row_number] = position["volatility"]
            hedge_active[row_number] = True

        cash_values[row_number] = cash_balance

        hedged_values[row_number] = (
            spot
            + cash_balance
            + option_values[row_number]
        )

        if hedged_values[row_number] <= 0.0 or not np.isfinite(
            hedged_values[row_number]
        ):
            raise ValueError(
                "Hedged portfolio value became non-positive or non-finite."
            )

        if row_number == 0:
            hedged_returns[row_number] = daily_returns[row_number]
        else:
            hedged_returns[row_number] = (
                hedged_values[row_number]
                / hedged_values[row_number - 1]
                - 1.0
            )

    hedged_results = results.copy()

    hedged_results["unhedged_portfolio_value"] = portfolio_values
    hedged_results["hedge_option_value"] = option_values
    hedged_results["hedge_cash"] = cash_values
    hedged_results["hedged_portfolio_value"] = hedged_values
    hedged_results["hedged_portfolio_return"] = hedged_returns
    hedged_results["hedge_strike"] = strikes
    hedged_results["hedge_volatility"] = option_volatilities
    hedged_results["hedge_active"] = hedge_active
    hedged_results["hedge_entry"] = hedge_entries

    hedged_results.attrs.update(results.attrs)
    hedged_results.attrs["hedge_parameters"] = {
        "risk_free_rate": float(risk_free_rate),
        "volatility_lookback": int(volatility_lookback),
        "maturity_days": int(maturity_days),
        "roll_days": int(roll_days),
        "strike_moneyness": float(strike_moneyness),
        "hedge_fraction": float(hedge_fraction),
    }

    return hedged_results
