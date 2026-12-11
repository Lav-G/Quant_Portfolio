import numpy as np
import pytest

from portfolio_lab.data import make_synthetic_prices
from portfolio_lab.returns import log_returns
from portfolio_lab.sensitivity import conclusion_table, make_rule, sensitivity_grid


def small_log_returns():
    """A small made-up price history with three assets."""
    prices = make_synthetic_prices(n_days=60, n_assets=3, seed=1)
    return log_returns(prices)


def test_equal_weight_rule_gives_one_over_n():
    weights = make_rule("equal_weight", max_weight=0.5)(small_log_returns())

    assert np.allclose(weights, 1 / 3)


def test_optimizer_rules_respect_cap_and_sum_to_one():
    rets = small_log_returns()

    for name in ["min_variance", "max_sharpe"]:
        weights = make_rule(name, max_weight=0.5)(rets)

        assert weights.sum() == pytest.approx(1.0, abs=1e-9)
        assert np.all(weights >= 0)
        assert np.all(weights <= 0.5 + 1e-9)


def test_unknown_strategy_raises():
    with pytest.raises(ValueError):
        make_rule("magic", max_weight=0.5)


def test_grid_has_one_row_per_combination():
    grid = sensitivity_grid(
        small_log_returns(),
        lookbacks=[10],
        costs_bps=[0.0, 10.0],
        caps=[0.5],
        strategies=["equal_weight", "min_variance"],
    )

    assert len(grid) == 1 * 2 * 1 * 2


def test_higher_cost_lowers_equal_weight_growth():
    grid = sensitivity_grid(
        small_log_returns(),
        lookbacks=[10],
        costs_bps=[0.0, 50.0],
        caps=[0.5],
        strategies=["equal_weight"],
    )
    cagr = grid.set_index("cost_bps")["CAGR"]

    assert cagr[50.0] < cagr[0.0]


def test_conclusion_table_has_one_row_per_setting():
    grid = sensitivity_grid(
        small_log_returns(),
        lookbacks=[10],
        costs_bps=[10.0],
        caps=[0.5],
        strategies=["equal_weight", "min_variance", "max_sharpe"],
    )
    table = conclusion_table(grid)

    assert len(table) == 1
    assert "max_sharpe_beats_equal_weight" in table.columns
    assert "min_variance_shallower_drawdown" in table.columns