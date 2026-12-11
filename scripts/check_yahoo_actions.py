"""Inspect Yahoo Finance prices and corporate actions around the December 2019 ETF splits."""

import yfinance as yf

TICKERS = [
    "NIFTYBEES.NS",
    "BANKBEES.NS",
    "PSUBNKBEES.NS",
    "GOLDBEES.NS",
]

for ticker in TICKERS:
    print(f"\n{'=' * 70}")
    print(ticker)

    history = yf.Ticker(ticker).history(
        start="2019-12-18",
        end="2019-12-24",
        auto_adjust=False,
        actions=True,
    )

    if history.empty:
        print("No Yahoo history returned for this date range.")
        continue

    columns_to_show = [
        name
        for name in ["Close", "Adj Close", "Stock Splits", "Dividends"]
        if name in history.columns
    ]
    print(history[columns_to_show].to_string())

    if "Stock Splits" in history.columns:
        splits = history.loc[history["Stock Splits"] != 0, "Stock Splits"]
        print("\nYahoo split records in this date range:")
        print(splits.to_string() if not splits.empty else "None")

    if "Dividends" in history.columns:
        dividends = history.loc[history["Dividends"] != 0, "Dividends"]
        print("\nYahoo dividend records in this date range:")
        print(dividends.to_string() if not dividends.empty else "None")