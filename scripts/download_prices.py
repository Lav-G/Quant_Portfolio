"""Download, clean, validate, and cache Indian ETF closing prices."""

from pathlib import Path

import pandas as pd

from portfolio_lab.data import (
    check_prices,
    correct_known_split_anomalies,
    load_prices_csv,
)

TICKERS = [
    "NIFTYBEES.NS",
    "JUNIORBEES.NS",
    "BANKBEES.NS",
    "PSUBNKBEES.NS",
    "CPSEETF.NS",
    "GOLDBEES.NS",
    "LIQUIDBEES.NS",
    "CONSUMBEES.NS",
]
START_DATE = "2015-01-01"
END_DATE = "2025-01-01"  # yfinance treats the end date as exclusive.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
CACHE_PATH = PROJECT_ROOT / "data" / "raw" / "indian_etf_prices.csv"


def download_raw_prices(
    tickers: list[str] = TICKERS,
    start: str = START_DATE,
    end: str = END_DATE,
) -> pd.DataFrame:
    """Download daily, adjusted price data from Yahoo Finance via yfinance."""
    import yfinance as yf

    return yf.download(
        tickers=tickers,
        start=start,
        end=end,
        auto_adjust=True,
        group_by="column",
        progress=False,
    )


def select_close_prices(raw: pd.DataFrame) -> pd.DataFrame:
    """Select the Close field regardless of MultiIndex level order."""
    if not isinstance(raw.columns, pd.MultiIndex):
        if "Close" not in raw.columns:
            raise ValueError("Downloaded data does not contain a Close field.")
        if len(TICKERS) != 1:
            raise ValueError("Expected separate columns for each requested ticker.")
        return raw.loc[:, ["Close"]].rename(columns={"Close": TICKERS[0]})

    close_level = None
    for level in range(raw.columns.nlevels):
        if "Close" in raw.columns.get_level_values(level):
            close_level = level
            break

    if close_level is None:
        raise ValueError("Downloaded data does not contain a Close field.")

    prices = raw.xs("Close", axis=1, level=close_level)
    missing_tickers = [ticker for ticker in TICKERS if ticker not in prices.columns]
    if missing_tickers:
        raise ValueError(f"Downloaded data is missing tickers: {missing_tickers}")

    return prices.loc[:, TICKERS]


def get_prices(
    cache_path: str | Path = CACHE_PATH,
    tickers: list[str] = TICKERS,
    start: str = START_DATE,
    end: str = END_DATE,
    force_download: bool = False,
) -> pd.DataFrame:
    """Load the cache or download, clean, validate, and save prices."""
    cache_path = Path(cache_path)
    if cache_path.exists() and not force_download:
        print(f"Loading cached prices from {cache_path}")
        return load_prices_csv(cache_path)

    raw = download_raw_prices(tickers=tickers, start=start, end=end)
    if raw.empty:
        raise ValueError("The price download returned no rows.")

    print("Column level names:", raw.columns.names)
    if isinstance(raw.columns, pd.MultiIndex):
        print("Values in column level 0:", raw.columns.get_level_values(0).unique())
    else:
        print("Values in column level 0:", raw.columns.unique())
    print("First five index values:", raw.index[:5])
    print("Index type:", type(raw.index))

    prices = select_close_prices(raw).sort_index()

    missing_by_ticker = prices.isna().sum()
    rows_to_drop = int(prices.isna().any(axis=1).sum())
    forward_filled = prices.ffill()
    cells_forward_fill_would_fill = int(
        (prices.isna() & forward_filled.notna()).sum().sum()
    )
    print("Missing values by ticker:")
    print(missing_by_ticker.to_string())
    print("Rows dropped by the complete-row policy:", rows_to_drop)
    print("Missing cells forward-fill could fill:", cells_forward_fill_would_fill)

    # Drop incomplete rows before validation and split correction.
    prices = prices.dropna(how="any")

    # Correct the verified Yahoo scaling issue on Dec 19–20, 2019.
    prices = correct_known_split_anomalies(prices)

    prices.index.name = "Date"
    prices.columns.name = None
    check_prices(prices)

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    prices.to_csv(cache_path, index_label="Date")
    print("Cleaned price shape:", prices.shape)
    print("Saved validated prices to", cache_path)
    return prices


if __name__ == "__main__":
    result = get_prices()
    print(result.head())
    print("Final shape:", result.shape)
