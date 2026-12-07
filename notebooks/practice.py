import numpy as np
import pandas as pd


# Reproducible random generator
rng1 = np.random.default_rng(42)
rng2 = np.random.default_rng(42)

print(rng1.standard_normal(3))
print(rng2.standard_normal(3))


# Correlated draws
mean = np.array([0.0, 0.0])
cov = np.array(
    [
        [1.0, 0.5],
        [0.5, 1.0],
    ]
)

rng = np.random.default_rng(0)
samples = rng.multivariate_normal(mean, cov, size=10_000)

print(np.corrcoef(samples[:, 0], samples[:, 1]))


# Covariance from volatilities and correlation
v1 = 0.01
v2 = 0.02
rho = 0.3

covariance = np.array(
    [
        [v1**2, v1 * v2 * rho],
        [v1 * v2 * rho, v2**2],
    ]
)

print(covariance)


# Turn log returns into prices
start_price = 100.0
log_rets = np.array([0.01, -0.02, 0.005])
prices = start_price * np.exp(np.cumsum(log_rets))

print(prices)


# Business-day dates
idx = pd.bdate_range("2015-01-01", periods=5)

print(idx)
