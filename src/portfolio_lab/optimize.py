"""Portfolio optimizers: equal weight and a shared constrained solver."""

import numpy as np
import pandas as pd
from scipy.optimize import minimize


def equal_weight(n: int) -> np.ndarray:
    """Return n equal weights that sum to 1. This is the benchmark portfolio."""
    if n < 1:
        raise ValueError("Need at least one asset.")
    return np.full(n, 1.0 / n)


def solve_weights(
    objective,
    n: int,
    max_weight: float,
    ftol: float = 1e-6,
    extra_constraints=None,
) -> np.ndarray:
    """Minimize objective(w) with each weight in [0, max_weight] and weights summing to 1.

    ftol sets how precisely the solver must converge. The default suits objectives
    of order one. Tiny objectives need a tighter value.
    extra_constraints is an optional list of extra SciPy constraint dictionaries.

    Raises ValueError if the problem cannot be stated, and RuntimeError if the
    solver reports failure. Never returns unchecked weights.
    """
    if n < 1:
        raise ValueError("Need at least one asset.")
    if not 0 < max_weight <= 1:
        raise ValueError("max_weight must be greater than 0 and at most 1.")
    if max_weight * n < 1 - 1e-12:
        raise ValueError(
            f"Cap {max_weight} is too small: {n} assets with this cap "
            "cannot add up to 1."
        )

    start = equal_weight(n)
    bounds = [(0.0, max_weight)] * n
    constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - 1.0}]
    constraints.extend(extra_constraints or [])

    result = minimize(
        objective,
        start,
        method="SLSQP",
        bounds=bounds,
        constraints=constraints,
        options={"ftol": ftol},
    )

    if not result.success:
        raise RuntimeError(f"Solver failed: {result.message}")

    return result.x
def min_variance(cov, max_weight: float) -> np.ndarray:
    """Lowest-risk weights under a per-asset cap. Needs no return forecasts."""
    cov_values = np.asarray(cov, dtype=float)
    n = cov_values.shape[0]

    # Scaling fix: daily variances are about 0.0001, so the raw objective is tiny.
    # The solver can then stop almost at once, thinking it has found the minimum
    # when it has barely moved. Dividing by the largest variance makes the numbers
    # close to 1. The best weights do not change, only the size of the numbers.
    # Explain this in your own words in the lines of your comment.
    scale = np.max(np.diag(cov_values))

    def objective(w):
        return (w @ cov_values @ w) / scale

    return solve_weights(objective, n, max_weight, ftol=1e-12)



def portfolio_sharpe(w, mean, cov, risk_free: float) -> float:
    """Sharpe ratio: (expected return - risk-free rate) / volatility.

    Use annual mean and annual covariance together. Mixing units gives a wrong answer.
    """
    w = np.asarray(w, dtype=float)
    mean_values = np.asarray(mean, dtype=float)
    cov_values = np.asarray(cov, dtype=float)

    volatility = np.sqrt(w @ cov_values @ w)
    return (w @ mean_values - risk_free) / volatility


def max_sharpe(mean, cov, risk_free: float, max_weight: float) -> np.ndarray:
    """Weights with the highest Sharpe ratio under a per-asset cap. Use annual units."""
    mean_values = np.asarray(mean, dtype=float)
    cov_values = np.asarray(cov, dtype=float)
    n = len(mean_values)

    def negative_sharpe(w):
        # Solvers minimize, so we minimize the negative Sharpe ratio.
        # Sharpe values are already around 1, so the tiny-number scaling used in
        # min_variance is not needed. The default tolerance (1e-6) is looser on purpose.
        # Explain this in your own words in the comment above.
        volatility = max(np.sqrt(w @ cov_values @ w), 1e-12)
        return -(w @ mean_values - risk_free) / volatility

    return solve_weights(negative_sharpe, n, max_weight)



def min_variance_for_return(
    mean, cov, target_return: float, max_weight: float
) -> np.ndarray:
    """Lowest-risk weights that reach target_return under the cap."""
    mean_values = np.asarray(mean, dtype=float)
    cov_values = np.asarray(cov, dtype=float)
    n = len(mean_values)

    # Same scaling fix as min_variance: keep the objective close to order one.
    scale = np.max(np.diag(cov_values))

    return_constraint = {
        "type": "eq",
        "fun": lambda w: w @ mean_values - target_return,
    }

    def objective(w):
        return (w @ cov_values @ w) / scale

    return solve_weights(
        objective,
        n,
        max_weight,
        ftol=1e-12,
        extra_constraints=[return_constraint],
    )


def efficient_frontier(mean, cov, max_weight: float, points: int = 15) -> pd.DataFrame:
    """Frontier points from the minimum-variance return up to the highest return the cap allows."""
    mean_values = np.asarray(mean, dtype=float)
    cov_values = np.asarray(cov, dtype=float)
    n = len(mean_values)

    lowest_risk = min_variance(cov_values, max_weight)
    lowest_return = lowest_risk @ mean_values

    highest_return_weights = solve_weights(
        lambda w: -(w @ mean_values), n, max_weight
    )
    highest_return = highest_return_weights @ mean_values

    rows = []
    for target in np.linspace(lowest_return, highest_return, points):
        weights = min_variance_for_return(mean_values, cov_values, target, max_weight)
        rows.append(
            {
                "target_return": target,
                "return": weights @ mean_values,
                "volatility": np.sqrt(weights @ cov_values @ weights),
            }
        )

    return pd.DataFrame(rows)