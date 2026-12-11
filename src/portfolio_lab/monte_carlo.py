
"""Monte Carlo pricing for European options under geometric Brownian motion."""

import numpy as np


def monte_carlo_price(
    spot: float,
    strike: float,
    maturity: float,
    rate: float,
    volatility: float,
    n_paths: int = 100_000,
    option_type: str = "call",
    dividend_yield: float = 0.0,
    seed: int | None = 42,
) -> dict[str, float | int]:
    """Estimate a European option price using risk-neutral Monte Carlo.

    Returns the estimated price, standard error, 95% confidence interval,
    and number of simulation paths.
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
        raise ValueError("volatility must be non-negative.")

    if isinstance(n_paths, (bool, np.bool_)) or not isinstance(
        n_paths, (int, np.integer)
    ):
        raise ValueError("n_paths must be an integer.")

    n_paths = int(n_paths)

    if n_paths < 2:
        raise ValueError("n_paths must be at least 2.")

    if option_type not in {"call", "put"}:
        raise ValueError("option_type must be 'call' or 'put'.")

    if maturity == 0:
        payoff = (
            max(spot - strike, 0.0)
            if option_type == "call"
            else max(strike - spot, 0.0)
        )

        return {
            "price": float(payoff),
            "standard_error": 0.0,
            "confidence_interval_low": float(payoff),
            "confidence_interval_high": float(payoff),
            "paths": n_paths,
        }

    if volatility == 0:
        forward_price = spot * np.exp(
            (rate - dividend_yield) * maturity
        )

        payoff = (
            max(forward_price - strike, 0.0)
            if option_type == "call"
            else max(strike - forward_price, 0.0)
        )

        price = float(np.exp(-rate * maturity) * payoff)

        return {
            "price": price,
            "standard_error": 0.0,
            "confidence_interval_low": price,
            "confidence_interval_high": price,
            "paths": n_paths,
        }

    rng = np.random.default_rng(seed)

    random_shocks = rng.standard_normal(n_paths)

    terminal_prices = spot * np.exp(
        (
            rate
            - dividend_yield
            - 0.5 * volatility**2
        ) * maturity
        + volatility * np.sqrt(maturity) * random_shocks
    )

    if option_type == "call":
        payoffs = np.maximum(terminal_prices - strike, 0.0)
    else:
        payoffs = np.maximum(strike - terminal_prices, 0.0)

    discounted_payoffs = np.exp(-rate * maturity) * payoffs

    estimated_price = float(np.mean(discounted_payoffs))

    standard_error = float(
        np.std(discounted_payoffs, ddof=1) / np.sqrt(n_paths)
    )

    confidence_interval_low = estimated_price - 1.96 * standard_error
    confidence_interval_high = estimated_price + 1.96 * standard_error

    return {
        "price": estimated_price,
        "standard_error": standard_error,
        "confidence_interval_low": float(confidence_interval_low),
        "confidence_interval_high": float(confidence_interval_high),
        "paths": n_paths,
    }
