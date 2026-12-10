import numpy as np
import pandas as pd
import pytest

from portfolio_lab.covariance import sample_cov, shrunk_cov


def make_returns():
    """Create reproducible returns for four independent sample assets."""
    rng = np.random.default_rng(2026)
    values = rng.normal(loc=0.0, scale=0.01, size=(1000, 4))

    return pd.DataFrame(
        values,
        columns=["AAA", "BBB", "CCC", "DDD"],
    )


@pytest.mark.parametrize("covariance_function", [sample_cov, shrunk_cov])
def test_covariance_is_symmetric_and_positive_definite(covariance_function):
    returns = make_returns()

    covariance = covariance_function(returns)

    assert covariance.index.tolist() == returns.columns.tolist()
    assert covariance.columns.tolist() == returns.columns.tolist()
    assert np.allclose(covariance.to_numpy(), covariance.to_numpy().T)

    eigenvalues = np.linalg.eigvalsh(covariance.to_numpy())
    assert (eigenvalues > 0).all()
