import numpy as np
import pytest

from portfolio_lab.bootstrap import (
    block_bootstrap_indices,
    bootstrap_sharpe_difference,
    interval,
    sharpe_ratio,
)


def test_sharpe_ratio_matches_hand_calculation():
    # Returns 0.01 and 0.03: mean 0.02, sample standard deviation sqrt(0.0002).
    expected = 0.02 / np.sqrt(0.0002) * np.sqrt(252)

    assert sharpe_ratio([0.01, 0.03]) == pytest.approx(expected)


def test_block_indices_stay_in_range():
    rng = np.random.default_rng(0)
    idx = block_bootstrap_indices(10, 3, rng)

    assert len(idx) == 10
    assert idx.min() >= 0
    assert idx.max() < 10


def test_blocks_are_consecutive_days():
    rng = np.random.default_rng(0)
    idx = block_bootstrap_indices(10, 3, rng)

    for start in (0, 3, 6):
        assert np.all(np.diff(idx[start : start + 3]) == 1)


def test_block_length_must_fit_the_data():
    rng = np.random.default_rng(0)

    with pytest.raises(ValueError):
        block_bootstrap_indices(10, 0, rng)
    with pytest.raises(ValueError):
        block_bootstrap_indices(10, 11, rng)


def test_identical_strategies_have_zero_difference():
    returns = np.array([0.01, -0.005, 0.002, 0.007, -0.003] * 10)

    diffs = bootstrap_sharpe_difference(
        returns, returns, block_length=5, n_resamples=50, seed=1
    )

    assert np.allclose(diffs, 0.0)


def test_same_seed_gives_same_results():
    a = np.array([0.01, -0.005, 0.002, 0.007, -0.003] * 10)
    b = np.array([0.004, 0.001, -0.002, 0.003, 0.000] * 10)

    first = bootstrap_sharpe_difference(a, b, block_length=5, n_resamples=50, seed=3)
    second = bootstrap_sharpe_difference(a, b, block_length=5, n_resamples=50, seed=3)

    assert np.array_equal(first, second)


def test_interval_of_zeros_is_zero():
    assert interval(np.zeros(50)) == (0.0, 0.0)