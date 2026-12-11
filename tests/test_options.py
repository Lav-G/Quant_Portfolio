
import pytest

from portfolio_lab.options import black_scholes_price


def test_standard_call_price():
    price = black_scholes_price(
        spot=100,
        strike=100,
        maturity=1,
        rate=0.05,
        volatility=0.20,
        option_type="call",
    )

    assert price == pytest.approx(10.4506, abs=0.001)


def test_standard_put_price():
    price = black_scholes_price(
        spot=100,
        strike=100,
        maturity=1,
        rate=0.05,
        volatility=0.20,
        option_type="put",
    )

    assert price == pytest.approx(5.5735, abs=0.001)


def test_put_call_parity():
    spot = 100
    strike = 100
    maturity = 1
    rate = 0.05
    volatility = 0.20

    call = black_scholes_price(
        spot, strike, maturity, rate, volatility, "call"
    )

    put = black_scholes_price(
        spot, strike, maturity, rate, volatility, "put"
    )

    expected_difference = spot - strike * __import__("math").exp(-rate * maturity)

    assert call - put == pytest.approx(expected_difference, abs=1e-10)


def test_call_at_expiry():
    assert black_scholes_price(
        110, 100, 0, 0.05, 0.20, "call"
    ) == pytest.approx(10)


def test_put_at_expiry():
    assert black_scholes_price(
        90, 100, 0, 0.05, 0.20, "put"
    ) == pytest.approx(10)


def test_out_of_money_call_at_expiry():
    assert black_scholes_price(
        90, 100, 0, 0.05, 0.20, "call"
    ) == pytest.approx(0)


def test_zero_volatility_call():
    price = black_scholes_price(
        100, 100, 1, 0.05, 0, "call"
    )

    assert price == pytest.approx(
        100 - 100 * __import__("math").exp(-0.05)
    )


def test_zero_volatility_put():
    price = black_scholes_price(
        100, 110, 1, 0.05, 0, "put"
    )

    assert price > 0


def test_dividend_yield_reduces_call_price():
    without_dividend = black_scholes_price(
        100, 100, 1, 0.05, 0.20, "call"
    )

    with_dividend = black_scholes_price(
        100, 100, 1, 0.05, 0.20, "call",
        dividend_yield=0.03,
    )

    assert with_dividend < without_dividend


@pytest.mark.parametrize(
    "arguments",
    [
        {"spot": -100},
        {"strike": 0},
        {"maturity": -1},
        {"volatility": -0.2},
        {"rate": float("nan")},
        {"dividend_yield": float("inf")},
    ],
)
def test_invalid_inputs_raise_error(arguments):
    values = {
        "spot": 100,
        "strike": 100,
        "maturity": 1,
        "rate": 0.05,
        "volatility": 0.20,
        "option_type": "call",
    }

    values.update(arguments)

    with pytest.raises(ValueError):
        black_scholes_price(**values)


def test_invalid_option_type():
    with pytest.raises(ValueError):
        black_scholes_price(
            100, 100, 1, 0.05, 0.20, "invalid"
        )
