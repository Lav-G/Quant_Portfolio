
"""Sample and Ledoit-Wolf shrinkage covariance estimates."""

import numpy as np
import pandas as pd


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
        raise ValueError(
            "Returns must not contain missing or infinite values."
        )

    return log_returns.astype(float)


def sample_cov(log_returns: pd.DataFrame) -> pd.DataFrame:
    """Estimate covariance using the sample covariance formula."""

    returns = _validate_returns(log_returns)

    return returns.cov()


def shrunk_cov(log_returns: pd.DataFrame) -> pd.DataFrame:
    """Estimate covariance using the Ledoit-Wolf shrinkage estimator.

    This is a NumPy implementation of the Ledoit-Wolf estimator.
    It avoids importing scikit-learn and its compiled dependencies.
    """

    returns = _validate_returns(log_returns)

    # Convert returns to a NumPy array.
    X = returns.to_numpy(dtype=float)

    n_samples, n_features = X.shape

    if n_samples < 2:
        raise ValueError(
            "At least two observations are required for covariance."
        )

    # Center each asset's returns around its historical mean.
    X = X - np.mean(X, axis=0)

    # Empirical covariance using the maximum-likelihood divisor n.
    empirical_cov = (X.T @ X) / n_samples

    # Average variance across all assets.
    mu = np.trace(empirical_cov) / n_features

    # Target covariance: scaled identity matrix.
    target = mu * np.eye(n_features)

    # Calculate beta, the estimated sampling variation.
    X_squared = X ** 2

    empirical_cov_trace = np.sum(X_squared, axis=0) / n_samples

    beta = (
        np.sum(
            (X_squared.T @ X_squared) / n_samples
            - empirical_cov_trace ** 2
        )
        / (n_features * n_samples)
    )

    # Calculate delta, the distance from the target covariance.
    delta = (
        np.sum(empirical_cov ** 2) / n_features
        - mu ** 2
    )

    # Protect against tiny floating-point errors.
    beta = max(float(beta), 0.0)
    delta = max(float(delta), 0.0)

    if delta <= np.finfo(float).eps:
        shrinkage = 1.0
    else:
        shrinkage = min(beta, delta) / delta

    # Blend empirical covariance with the scaled identity target.
    covariance = (
        (1.0 - shrinkage) * empirical_cov
        + shrinkage * target
    )

    # Remove minor floating-point asymmetry.
    covariance = (covariance + covariance.T) / 2.0

    return pd.DataFrame(
        covariance,
        index=returns.columns,
        columns=returns.columns,
    )
