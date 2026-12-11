
"""Calculate equal-weight portfolio risk contributions."""

from pathlib import Path

import pandas as pd

from portfolio_lab.config import load_config
from portfolio_lab.covariance import shrunk_cov
from portfolio_lab.data import load_prices_csv
from portfolio_lab.portfolio import (
    portfolio_vol,
    risk_contributions,
)
from portfolio_lab.returns import log_returns


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG = load_config()

PRICE_FILE = PROJECT_ROOT / CONFIG["data"]["price_file"]
OUTPUT_FILE = (
    PROJECT_ROOT
    / "reports"
    / "output"
    / "equal_weight_risk_contributions.csv"
)


def main() -> None:
    prices = load_prices_csv(PRICE_FILE)
    returns = log_returns(prices)
    covariance = shrunk_cov(returns)

    assets = covariance.columns
    weights = pd.Series(
        1.0 / len(assets),
        index=assets,
        name="weight",
    )

    volatility = portfolio_vol(weights, covariance)
    contributions = risk_contributions(weights, covariance)
    risk_shares = contributions / volatility

    results = pd.DataFrame(
        {
            "weight_pct": weights * 100,
            "risk_contribution": contributions,
            "risk_share_pct": risk_shares * 100,
            "excess_risk_share_pp": (risk_shares - weights) * 100,
            "risk_share_multiple_of_weight": risk_shares / weights,
        }
    ).sort_values("excess_risk_share_pp", ascending=False)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(OUTPUT_FILE)

    top_asset = results.index[0]

    print(f"Price data: {PRICE_FILE.name}")
    print(f"Equal-weight portfolio volatility: {volatility:.2%}")
    print("\nRisk contributions, sorted by risk share above portfolio weight:")
    print(results.round(4).to_string())
    print(
        f"\nLargest risk share relative to weight: {top_asset} "
        f"({results.loc[top_asset, 'risk_share_pct']:.2f}% of risk "
        f"from a {results.loc[top_asset, 'weight_pct']:.2f}% weight)"
    )
    print(f"\nSaved results to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
