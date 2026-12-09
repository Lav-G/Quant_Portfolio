from pathlib import Path

from portfolio_lab.covariance import shrunk_cov
from portfolio_lab.data import load_prices_csv
from portfolio_lab.optimize import min_variance
from portfolio_lab.returns import log_returns

prices = load_prices_csv(Path("data/raw/indian_etf_prices_after_split_fix.csv"))
rets = log_returns(prices)
cov = shrunk_cov(rets)

weights = min_variance(cov.to_numpy(), max_weight=0.5)

print(dict(zip(cov.columns, weights.round(4))))
print("Sum:", weights.sum().round(6))
print("Min:", weights.min().round(6), "Max:", weights.max().round(6))