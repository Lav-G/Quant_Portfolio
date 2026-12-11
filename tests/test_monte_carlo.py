
"""Tests for Monte Carlo European option pricing."""

import pytest

from portfolio_lab.monte_carlo import monte_carlo_price
from portfolio_lab.options import black_scholes_price


def test_monte_carlo_is_reproducible():
    first = monte_carlo_price(
        spot=100,
        strike=100,
        maturity=1,
        rate=0.05,
        volatility=0.20,
        n_paths=20_000,
        seed=42,
    )

    second = monte_carlo_price(
        spot=100,
        strike=100,
        maturity=1,
        rate=0.05,
        volatility=0.20,
        n_paths=20_000,
        seed=42,
    )

    assert first == second


def test_monte_carlo_call_price_is_close_to_black_scholes():
    parameters = {
        "spot": 100,
        "strike": 100,
        "maturity": 1,
        "rate": 0.05,
        "volatility": 0.20,
    }

    result = monte_carlo_price(
        **parameters,
        n_paths=250_000,
        option_type="call",
        seed=42,
    )

    reference_price = black_scholes_price(
        **parameters,
        option_type="call",
    )

    assert abs(result["price"] - reference_price) <= (
        4.5 * result["standard_error"]
    )


def test_monte_carlo_put_price_is_close_to_black_scholes():
    parameters = {
        "spot": 100,
        "strike": 100,
        "maturity": 1,
        "rate": 0.05,
        "volatility": 0.20,
    }

    result = monte_carlo_price(
        **parameters,
        n_paths=250_000,
        option_type="put",
        seed=42,
    )

    reference_price = black_scholes_price(
        **parameters,
        option_type="put",
    )

    assert abs(result["price"] - reference_price) <= (
        4.5 * result["standard_error"]
    )


def test_monte_carlo_returns_confidence_interval():
    result = monte_carlo_price(
        spot=100,
        strike=100,
        maturity=1,
        rate=0.05,
        volatility=0.20,
        n_paths=10_000,
    )

    assert result["confidence_interval_low"] < result["price"]
    assert result["confidence_interval_high"] > result["price"]


def test_monte_carlo_standard_error_is_positive():
    result = monte_carlo_price(
        spot=100,
        strike=100,
        maturity=1,
        rate=0.05,
        volatility=0.20,
        n_paths=10_000,
    )

    assert result["standard_error"] > 0


def test_monte_carlo_records_path_count():
    result = monte_carlo_price(
        spot=100,
        strike=100,
        maturity=1,
        rate=0.05,
        volatility=0.20,
        n_paths=5_000,
    )

    assert result["paths"] == 5_000


@pytest.mark.parametrize(
    "option_type, expected",
    [
        ("call", 0.0),
        ("put", 0.0),
    ],
)
def test_monte_carlo_at_expiry(option_type, expected):
    result = monte_carlo_price(
        spot=100,
        strike=100,
        maturity=0,
        rate=0.05,
        volatility=0.20,
        n_paths=1_000,
        option_type=option_type,
    )

    assert result["price"] == expected
    assert result["standard_error"] == 0


def test_monte_carlo_zero_volatility_call():
    result = monte_carlo_price(
        spot=100,
        strike=100,
        maturity=1,
        rate=0.05,
        volatility=0,
        n_paths=1_000,
        option_type="call",
    )

    reference = black_scholes_price(
        spot=100,
        strike=100,
        maturity=1,
        rate=0.05,
        volatility=0,
        option_type="call",
    )

    assert result["price"] == pytest.approx(reference)
    assert result["standard_error"] == 0


def test_monte_carlo_zero_volatility_put():
    result = monte_carlo_price(
        spot=100,
        strike=100,
        maturity=1,
        rate=0.05,
        volatility=0,
        n_paths=1_000,
        option_type="put",
    )

    reference = black_scholes_price(
        spot=100,
        strike=100,
        maturity=1,
        rate=0.05,
        volatility=0,
        option_type="put",
    )

    assert result["price"] == pytest.approx(reference)
    assert result["standard_error"] == 0


@pytest.mark.parametrize(
    "parameters",
    [
        {"spot": -100},
        {"strike": 0},
        {"maturity": -1},
        {"volatility": -0.2},
        {"rate": float("nan")},
        {"dividend_yield": float("inf")},
    ],
)
def test_monte_carlo_rejects_invalid_inputs(parameters):
    arguments = {
        "spot": 100,
        "strike": 100,
        "maturity": 1,
        "rate": 0.05,
        "volatility": 0.20,
        "n_paths": 1_000,
    }

    arguments.update(parameters)

    with pytest.raises(ValueError):
        monte_carlo_price(**arguments)


@pytest.mark.parametrize("n_paths", [0, 1, 2.5, True])
def test_monte_carlo_rejects_invalid_path_counts(n_paths):
    with pytest.raises(ValueError):
        monte_carlo_price(
            spot=100,
            strike=100,
            maturity=1,
            rate=0.05,
            volatility=0.20,
            n_paths=n_paths,
        )


def test_monte_carlo_rejects_invalid_option_type():
    with pytest.raises(ValueError):
        monte_carlo_price(
            spot=100,
            strike=100,
            maturity=1,
            rate=0.05,
            volatility=0.20,
            option_type="invalid",
        )
