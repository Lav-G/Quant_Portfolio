import numpy as np
import pytest

from portfolio_lab.optimize import (
    efficient_frontier,
    equal_weight,
    max_sharpe,
    min_variance,
    min_variance_for_return,
    portfolio_sharpe,
    solve_weights,
)


def test_equal_weight_entries_are_one_over_n():
    weights = equal_weight(8)

    assert np.allclose(weights, 1 / 8)
    assert weights.sum() == pytest.approx(1.0)


def test_equal_weight_rejects_zero_assets():
    with pytest.raises(ValueError):
        equal_weight(0)


def test_impossible_cap_raises():
    # 8 assets with a 10% cap can hold at most 80% in total,
    # so they can never add up to 100%.
    with pytest.raises(ValueError):
        solve_weights(lambda w: 0.0, n=8, max_weight=0.10)


def test_minimizing_sum_of_squares_gives_equal_weights():
    # Minimizing the sum of squared weights, with weights summing to 1,
    # has one answer: equal weights.
    weights = solve_weights(lambda w: np.sum(w**2), n=4, max_weight=0.5)

    assert np.allclose(weights, 0.25, atol=1e-6)


def test_solver_result_sums_to_one_and_respects_cap():
    # The target is not allowed (one weight is 0.7 but the cap is 0.5),
    # so the solver must move as close as it can within the limits.
    target = np.array([0.7, 0.1, 0.1, 0.1])
    weights = solve_weights(lambda w: np.sum((w - target) ** 2), n=4, max_weight=0.5)

    assert weights.sum() == pytest.approx(1.0, abs=1e-6)
    assert np.all(weights >= -1e-9)
    assert np.all(weights <= 0.5 + 1e-9)


# Two uncorrelated assets with daily-scale variances.
TWO_ASSET_COV = np.array([[0.0001, 0.0], [0.0, 0.0004]])

# Three correlated assets, to test the cap on a non-trivial matrix.
THREE_ASSET_COV = np.array(
    [
        [0.0004, 0.0001, 0.0],
        [0.0001, 0.0002, 0.0],
        [0.0, 0.0, 0.0009],
    ]
)


def test_min_variance_two_asset_closed_form():
    # Uncorrelated assets: weight on asset 1 = var2 / (var1 + var2)
    # = 0.0004 / (0.0001 + 0.0004) = 0.8
    weights = min_variance(TWO_ASSET_COV, max_weight=1.0)

    assert weights[0] == pytest.approx(0.8, abs=1e-6)
    assert weights[1] == pytest.approx(0.2, abs=1e-6)


def test_min_variance_respects_cap_and_sums_to_one():
    weights = min_variance(THREE_ASSET_COV, max_weight=0.5)

    assert weights.sum() == pytest.approx(1.0, abs=1e-6)
    assert np.all(weights >= -1e-9)
    assert np.all(weights <= 0.5 + 1e-9)


def test_min_variance_is_no_riskier_than_equal_weight():
    weights = min_variance(THREE_ASSET_COV, max_weight=0.5)
    equal = equal_weight(3)

    risk_min = weights @ THREE_ASSET_COV @ weights
    risk_equal = equal @ THREE_ASSET_COV @ equal

    assert risk_min <= risk_equal + 1e-12




# Three uncorrelated assets with annual-scale numbers.
THREE_MEAN_ANNUAL = np.array([0.10, 0.05, 0.05])
THREE_COV_ANNUAL = np.diag([0.04, 0.04, 0.04])


def test_max_sharpe_gives_most_weight_to_higher_return_asset():
    # Asset 1 has the highest return and the same risk, so it should get the most weight.
    weights = max_sharpe(THREE_MEAN_ANNUAL, THREE_COV_ANNUAL, risk_free=0.0, max_weight=0.5)

    assert weights.sum() == pytest.approx(1.0, abs=1e-6)
    assert weights[0] > weights[1] + 0.1
    assert weights[0] > weights[2] + 0.1


def test_sharpe_unit_mismatch_is_off_by_sqrt_252():
    # Correct: annual mean with annual covariance.
    # Wrong: annual mean with daily covariance (annual covariance / 252).
    weights = equal_weight(3)
    daily_cov = THREE_COV_ANNUAL / 252

    correct = portfolio_sharpe(weights, THREE_MEAN_ANNUAL, THREE_COV_ANNUAL, 0.0)
    wrong = portfolio_sharpe(weights, THREE_MEAN_ANNUAL, daily_cov, 0.0)

    assert wrong / correct == pytest.approx(np.sqrt(252))

    # Three correlated assets with annual-scale numbers, for frontier tests.
FRONTIER_MEAN = np.array([0.10, 0.07, 0.12])
FRONTIER_COV = np.array(
    [
        [0.04, 0.01, 0.00],
        [0.01, 0.09, 0.02],
        [0.00, 0.02, 0.16],
    ]
)


def test_frontier_volatility_never_below_min_variance():
    frontier = efficient_frontier(FRONTIER_MEAN, FRONTIER_COV, max_weight=0.6, points=5)

    lowest = min_variance(FRONTIER_COV, 0.6)
    lowest_vol = np.sqrt(lowest @ FRONTIER_COV @ lowest)

    assert len(frontier) == 5
    assert np.all(frontier["volatility"].to_numpy() >= lowest_vol - 1e-6)


def test_frontier_points_hit_their_target_returns():
    frontier = efficient_frontier(FRONTIER_MEAN, FRONTIER_COV, max_weight=0.6, points=5)

    assert np.allclose(
        frontier["return"].to_numpy(),
        frontier["target_return"].to_numpy(),
        atol=1e-5,
    )


def test_min_variance_for_return_meets_target():
    target = 0.09
    weights = min_variance_for_return(FRONTIER_MEAN, FRONTIER_COV, target, max_weight=0.6)

    assert weights @ FRONTIER_MEAN == pytest.approx(target, abs=1e-5)
    assert weights.sum() == pytest.approx(1.0, abs=1e-6)