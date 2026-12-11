from pathlib import Path

from portfolio_lab.data import load_prices_csv
from portfolio_lab.returns import log_returns
from portfolio_lab.validate import split_by_date

SPLIT_DATE = "2021-12-31"  # the date you logged before running this

prices = load_prices_csv(Path("data/raw/indian_etf_prices_after_split_fix.csv"))
rets = log_returns(prices)

train, test = split_by_date(rets, SPLIT_DATE)

print("Training:", train.index.min().date(), "to", train.index.max().date(), len(train), "days")
print("Test:    ", test.index.min().date(), "to", test.index.max().date(), len(test), "days")
print("Overlap:", len(train.index.intersection(test.index)))