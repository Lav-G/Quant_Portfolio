"""Sample and shrinkage covariance estimates for asset returns."""

import numpy as np
import pandas as pd
from sklearn.covariance import LedoitWolf


def _validate_returns(log_returns: pd.DataFrame) -> pd.DataFrame:
    """Check and return a non-empty table of finite numeric returns."""
    if not isinstance(log_returns, pd.DataFrame):
        raise TypeError("Returns must be a pandas DataFrame.")

    if log_returns.empty or len(log_returns.columns) == 0:
        raise ValueError("Returns must contain data.")

    if not all(
        pd.api.types.is_numeric_dtype(dtype)
        for dtype in log_returns.dtypes
    ):
        raise ValueError("All returns must be numeric.")

    values = log_returns.to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("Returns must not contain missing or infinite values.")

    return log_returns.astype(float)


def sample_cov(log_returns: pd.DataFrame) -> pd.DataFrame:
    """Estimate covariance using the sample covariance formula."""
    returns = _validate_returns(log_returns)
    return returns.cov()


def shrunk_cov(log_returns: pd.DataFrame) -> pd.DataFrame:
    """Estimate covariance using scikit-learn's Ledoit-Wolf shrinkage."""
    returns = _validate_returns(log_returns)

    estimator = LedoitWolf()
    estimator.fit(returns.to_numpy())

    return pd.DataFrame(
        estimator.covariance_,
        index=returns.columns,
        columns=returns.columns,
    )