from pathlib import Path

import pandas as pd

from portfolio_lab.covariance import shrunk_cov
from portfolio_lab.data import load_prices_csv
from portfolio_lab.optimize import max_sharpe, min_variance, portfolio_sharpe
from portfolio_lab.returns import annualized_mean, log_returns

RISK_FREE = 0.0  # Replace with a documented rate before final results.
TRADING_DAYS = 252

prices = load_prices_csv(Path("data/raw/indian_etf_prices_after_split_fix.csv"))
rets = log_returns(prices)
names = rets.columns

mean = annualized_mean(rets).to_numpy()
cov = shrunk_cov(rets).to_numpy() * TRADING_DAYS

best = max_sharpe(mean, cov, RISK_FREE, max_weight=0.5)
low_risk = min_variance(cov, max_weight=0.5)

table = pd.DataFrame(
    {"max_sharpe": best, "min_variance": low_risk},
    index=names,
).round(4)
print(table)
print("Sum max_sharpe:", round(best.sum(), 6))
print("Max Sharpe ratio:", round(portfolio_sharpe(best, mean, cov, RISK_FREE), 4))
print("Min-variance Sharpe ratio:", round(portfolio_sharpe(low_risk, mean, cov, RISK_FREE), 4))