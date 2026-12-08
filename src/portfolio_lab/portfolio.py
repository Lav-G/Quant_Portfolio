"""Portfolio volatility and component risk contributions."""

import numpy as np
import pandas as pd


def _validate_covariance(covariance: pd.DataFrame) -> pd.DataFrame:
    """Check and return a finite, symmetric covariance matrix."""
    if not isinstance(covariance, pd.DataFrame):
        raise TypeError("Covariance must be a pandas DataFrame.")

    if covariance.empty or covariance.shape[0] != covariance.shape[1]:
        raise ValueError("Covariance must be a non-empty square matrix.")

    if not covariance.index.is_unique or not covariance.columns.is_unique:
        raise ValueError("Covariance row and column labels must be unique.")

    if set(covariance.index) != set(covariance.columns):
        raise ValueError("Covariance row and column labels must match.")

    covariance = covariance.loc[covariance.index, covariance.index]

    if not all(
        pd.api.types.is_numeric_dtype(dtype)
        for dtype in covariance.dtypes
    ):
        raise ValueError("Covariance values must be numeric.")

    values = covariance.to_numpy(dtype=float)

    if not np.isfinite(values).all():
        raise ValueError("Covariance must not contain missing or infinite values.")

    if not np.allclose(values, values.T):
        raise ValueError("Covariance must be symmetric.")

    if np.linalg.eigvalsh(values).min() < -1e-10:
        raise ValueError("Covariance must be positive semidefinite.")

    return covariance.astype(float)


def _validate_weights(weights, asset_names: pd.Index) -> np.ndarray:
    """Check and align weights with covariance-matrix asset order."""
    if isinstance(weights, pd.Series):
        if not weights.index.is_unique:
            raise ValueError("Weight labels must be unique.")

        if set(weights.index) != set(asset_names):
            raise ValueError("Weights must have one entry for each asset.")

        values = weights.reindex(asset_names).to_numpy(dtype=float)
    else:
        values = np.asarray(weights, dtype=float)

    if values.ndim != 1 or len(values) != len(asset_names):
        raise ValueError("There must be one weight for each asset.")

    if not np.isfinite(values).all():
        raise ValueError("Weights must be finite numbers.")

    return values


def portfolio_vol(
    weights,
    covariance: pd.DataFrame,
) -> float:
    """Return portfolio volatility from weights and a covariance matrix."""
    checked_covariance = _validate_covariance(covariance)
    weight_values = _validate_weights(weights, checked_covariance.index)
    covariance_values = checked_covariance.to_numpy()

    variance = float(
        weight_values @ covariance_values @ weight_values
    )

    if variance < -1e-12:
        raise ValueError("Portfolio variance cannot be negative.")

    return float(np.sqrt(max(variance, 0.0)))


def risk_contributions(
    weights,
    covariance: pd.DataFrame,
) -> pd.Series:
    """Return each asset's component contribution to portfolio volatility."""
    checked_covariance = _validate_covariance(covariance)
    weight_values = _validate_weights(weights, checked_covariance.index)
    covariance_values = checked_covariance.to_numpy()

    volatility = portfolio_vol(weights, checked_covariance)

    if volatility == 0.0:
        return pd.Series(
            0.0,
            index=checked_covariance.index,
            name="risk_contribution",
        )

    contributions = (
        weight_values
        * (covariance_values @ weight_values)
        / volatility
    )

    return pd.Series(
        contributions,
        index=checked_covariance.index,
        name="risk_contribution",
    )