
"""Black-Scholes pricing for European call and put options."""

import numpy as np
from scipy.stats import norm


def black_scholes_price(
    spot: float,
    strike: float,
    maturity: float,
    rate: float,
    volatility: float,
    option_type: str = "call",
    dividend_yield: float = 0.0,
) -> float:
    """Calculate the theoretical price of a European option.

    Args:
        spot: Current underlying asset price.
        strike: Option strike price.
        maturity: Time to expiry in years.
        rate: Continuously compounded annual risk-free rate.
        volatility: Annualized volatility as a decimal.
        option_type: "call" or "put".
        dividend_yield: Continuously compounded annual dividend yield.

    Returns:
        The theoretical option premium.
    """

    values = {
        "spot": spot,
        "strike": strike,
        "maturity": maturity,
        "rate": rate,
        "volatility": volatility,
        "dividend_yield": dividend_yield,
    }

    for name, value in values.items():
        if not np.isfinite(value):
            raise ValueError(f"{name} must be finite.")

    if spot <= 0:
        raise ValueError("spot must be positive.")

    if strike <= 0:
        raise ValueError("strike must be positive.")

    if maturity < 0:
        raise ValueError("maturity cannot be negative.")

    if volatility < 0:
        raise ValueError("volatility cannot be negative.")

    if option_type not in {"call", "put"}:
        raise ValueError("option_type must be 'call' or 'put'.")

    # At expiry, the option is worth its intrinsic value.
    if maturity == 0:
        if option_type == "call":
            return float(max(spot - strike, 0.0))

        return float(max(strike - spot, 0.0))

    # With zero volatility, the future asset price is deterministic.
    if volatility == 0:
        forward_spot = spot * np.exp(
            (rate - dividend_yield) * maturity
        )

        discounted_payoff = (
            max(forward_spot - strike, 0.0)
            if option_type == "call"
            else max(strike - forward_spot, 0.0)
        )

        return float(
            np.exp(-rate * maturity) * discounted_payoff
        )

    sqrt_time = np.sqrt(maturity)

    d1 = (
        np.log(spot / strike)
        + (
            rate
            - dividend_yield
            + 0.5 * volatility**2
        ) * maturity
    ) / (volatility * sqrt_time)

    d2 = d1 - volatility * sqrt_time

    discounted_spot = spot * np.exp(-dividend_yield * maturity)
    discounted_strike = strike * np.exp(-rate * maturity)

    if option_type == "call":
        price = (
            discounted_spot * norm.cdf(d1)
            - discounted_strike * norm.cdf(d2)
        )
    else:
        price = (
            discounted_strike * norm.cdf(-d2)
            - discounted_spot * norm.cdf(-d1)
        )

    return float(price)
